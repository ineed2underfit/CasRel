# convert_duie_to_casrel.py
import json
import os


def convert_file(input_path, output_path, rel_set):
    """把 DuIE 格式的 jsonl 转换为 CasRel 格式的 json，同时统计三元组信息"""
    data = []
    total_triples = 0

    with open(input_path, "r", encoding="utf-8") as f:
        for line in f:
            sample = json.loads(line)
            text = sample.get("text", "")
            spo_list = sample.get("spo_list", [])

            triple_list = []
            for spo in spo_list:
                subj = spo.get("subject", "")
                pred = spo.get("predicate", "")
                obj = spo.get("object", "")
                if subj and pred and obj:
                    triple_list.append([subj, pred, obj])
                    rel_set.add(pred)
            total_triples += len(triple_list)

            data.append({
                "text": text,
                "triple_list": triple_list
            })

    # 保存为 json list
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    # 输出统计
    num_sentences = len(data)
    avg_triples = total_triples / num_sentences if num_sentences > 0 else 0
    print(f"📊 {os.path.basename(output_path)} 统计:")
    print(f"  句子数: {num_sentences}")
    print(f"  三元组总数: {total_triples}")
    print(f"  平均每句三元组: {avg_triples:.2f}\n")


def main():
    input_dir = "./"  # 你存放 jsonl 的目录
    output_dir = "./"  # 输出到同目录（你可以改成 data/DuIE/）
    os.makedirs(output_dir, exist_ok=True)

    rel_set = set()

    files = {
        "train.jsonl": "train_triples.json",
        "dev.jsonl": "dev_triples.json",
        "test.jsonl": "test_triples.json"
    }

    for in_file, out_file in files.items():
        in_path = os.path.join(input_dir, in_file)
        out_path = os.path.join(output_dir, out_file)
        if os.path.exists(in_path):
            print(f"🔄 Converting {in_file} -> {out_file}")
            convert_file(in_path, out_path, rel_set)
        else:
            print(f"⚠️ {in_file} not found, skipped.")

    # 保存 rel2id.json (CasRel 需要的是 [id2rel, rel2id])
    rel2id = {rel: idx for idx, rel in enumerate(sorted(rel_set))}
    id2rel = {idx: rel for rel, idx in rel2id.items()}

    with open(os.path.join(output_dir, "rel2id.json"), "w", encoding="utf-8") as f:
        json.dump([id2rel, rel2id], f, ensure_ascii=False, indent=2)

    print("✅ 转换完成！输出文件：")
    for out_file in files.values():
        print(" -", out_file)
    print(" - rel2id.json")


if __name__ == "__main__":
    main()
