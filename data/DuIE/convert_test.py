# -*- coding: utf-8 -*-
"""
convert_duie_to_casrel.py
读取： <this_script_dir>/splited_811/{train.jsonl,dev.jsonl,test.jsonl}
输出： <this_script_dir>/{train_triples.json, dev_triples.json, test_triples.json, rel2id.json}

- 自动兼容 jsonl（每行一个 JSON）或 JSON array（整个文件是一个 list）
- 支持 spo 字段为 dict 包含 "@value" 的情况
- 若输出文件已存在，会自动备份为 .bak.YYYYMMDD_HHMMSS
"""
import json
import os
import shutil
from datetime import datetime
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_DIR = os.path.join(BASE_DIR, "splited_811")   # 你的 train.jsonl 等所在目录
OUTPUT_DIR = BASE_DIR                                # 输出到 DuIE 根目录（你要求的）
FILES = {
    "train.jsonl": "train_triples.json",
    "dev.jsonl": "dev_triples.json",
    "test.jsonl": "test_triples.json"
}


def ensure_backup(path):
    """若文件存在，移动为 .bak.YYYYMMDD_HHMMSS 后缀并返回备份路径"""
    if os.path.exists(path):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        bak = f"{path}.bak.{ts}"
        shutil.move(path, bak)
        print(f"⚠️ 已备份旧文件：{path} -> {bak}")
        return bak
    return None


def load_jsonl_or_array(path):
    """
    如果文件以 '[' 开头，作为 JSON array 读取并返回 list；
    否则逐行解析（jsonl），返回 list。
    跳过空行或解析失败的行（并打印警告）。
    """
    objs = []
    with open(path, "r", encoding="utf-8") as f:
        # 读取第一个非空字符判断文件类型（并回到开头）
        first_char = None
        while True:
            ch = f.read(1)
            if not ch:
                break
            if not ch.isspace():
                first_char = ch
                break
        f.seek(0)
        text = f.read().lstrip()
        if not text:
            return []
        if first_char == '[':
            # 全部当作 JSON array
            try:
                arr = json.loads(text)
                if isinstance(arr, list):
                    return arr
                else:
                    print(f"⚠️ 文件 {path} 解析为非 list，结果类型：{type(arr)}，将尝试按行解析。")
            except json.JSONDecodeError as e:
                print(f"⚠️ 作为 array 解析失败 ({path})，将按行解析。错误：{e}")
        # 按行解析
        with open(path, "r", encoding="utf-8") as fh:
            for i, line in enumerate(fh, 1):
                s = line.strip()
                if not s:
                    continue
                try:
                    objs.append(json.loads(s))
                except json.JSONDecodeError:
                    # 尝试去掉尾逗号
                    try:
                        objs.append(json.loads(s.rstrip(',')))
                    except Exception as e:
                        print(f"⚠️ {os.path.basename(path)} 第 {i} 行解析失败，已跳过。示例：{s[:120]}")
    return objs


def extract_text_field(x):
    """
    兼容 subject/object 可能是字符串，也可能是 dict 包含 '@value' 等情况。
    返回字符串或空字符串（找不到则返回 "").
    """
    if isinstance(x, str):
        return x
    if isinstance(x, dict):
        if "@value" in x and isinstance(x["@value"], str):
            return x["@value"]
        # 常见备用键
        for k in ("value", "text", "object", "subject"):
            if k in x and isinstance(x[k], str):
                return x[k]
        # 取第一个字符串值
        for v in x.values():
            if isinstance(v, str):
                return v
    return ""


def convert_one_list(samples, rel_set):
    """
    把样本列表（每个样本为 dict）中的 spo_list -> triple_list，
    返回转换后的样本列表以及统计信息。
    """
    converted = []
    total_triples = 0
    skip_count = 0
    for sample in samples:
        text = sample.get("text", "")
        spo_list = sample.get("spo_list", []) or sample.get("spo", []) or []
        triple_list = []
        for spo in spo_list:
            # spo 可能是 dict 或者已经是三元组 list
            if isinstance(spo, dict):
                subj = extract_text_field(spo.get("subject", ""))
                pred = spo.get("predicate", "") or spo.get("relation", "") or ""
                obj = extract_text_field(spo.get("object", ""))
            elif isinstance(spo, (list, tuple)) and len(spo) >= 3:
                subj, pred, obj = spo[0], spo[1], spo[2]
            else:
                subj = pred = obj = ""
            if subj and pred and obj:
                triple_list.append([subj, pred, obj])
                rel_set.add(pred)
            else:
                # skip malformed spo
                skip_count += 1
        total_triples += len(triple_list)
        converted.append({"text": text, "triple_list": triple_list})
    return converted, total_triples, skip_count


def save_json_list(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def main():
    os.makedirs(INPUT_DIR, exist_ok=True)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    rel_set = set()
    overall_stats = {}

    for in_name, out_name in FILES.items():
        in_path = os.path.join(INPUT_DIR, in_name)
        out_path = os.path.join(OUTPUT_DIR, out_name)
        if not os.path.exists(in_path):
            print(f"⚠️ 文件不存在，跳过：{in_path}")
            continue
        print(f"🔄 正在转换：{in_path} -> {out_path}")
        samples = load_jsonl_or_array(in_path)
        converted, total_triples, skip_count = convert_one_list(samples, rel_set)

        # 若目标文件已存在，先备份
        ensure_backup(out_path)

        save_json_list(out_path, converted)
        overall_stats[out_name] = {
            "num_sent": len(converted),
            "num_triples": total_triples,
            "skipped_spo_items": skip_count
        }
        print(f"  已保存 {out_path} （句子 {len(converted)}，三元组 {total_triples}，跳过 malformed spo {skip_count}）")

    # 生成 rel2id.json（CasRel 需要 [id2rel, rel2id]）
    if rel_set:
        rel2id = {rel: idx for idx, rel in enumerate(sorted(rel_set))}
        id2rel = {str(idx): rel for rel, idx in rel2id.items()}
    else:
        rel2id = {}
        id2rel = {}

    rel_path = os.path.join(OUTPUT_DIR, "rel2id.json")
    ensure_backup(rel_path)
    with open(rel_path, "w", encoding="utf-8") as f:
        json.dump([id2rel, rel2id], f, ensure_ascii=False, indent=2)

    print("\n📊 转换后的统计：")
    for out, st in overall_stats.items():
        avg = st["num_triples"] / st["num_sent"] if st["num_sent"] else 0
        print(f" - {out}: 句子 {st['num_sent']}, 三元组 {st['num_triples']}, 平均 {avg:.2f}, 跳过 malformed spo {st['skipped_spo_items']}")
    print(f" - rel2id.json: {len(rel2id)} 个关系")
    print("\n✅ 全部完成！输出文件位于：", OUTPUT_DIR)
    print("（若输出文件已存在，旧文件被自动备份为 *.bak.YYYYMMDD_HHMMSS）")


if __name__ == "__main__":
    main()
