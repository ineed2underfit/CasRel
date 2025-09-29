# -*- coding: utf-8 -*-
import json
import os
from tqdm import tqdm
import codecs

# 定义 processed 数据路径（相对于当前脚本位置）
PROCESSED_DIR = "raw_NYT/processed"


def load_triples(file_path):
    """从 new_*.json 加载数据，转换为 (text, triple_list) 格式"""
    data = []
    rel_set = set()
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在: {file_path}")

    with open(file_path, 'r', encoding='utf-8') as f:
        for line in tqdm(f, desc=f"Loading {os.path.basename(file_path)}"):
            a = json.loads(line)
            if not a.get('relationMentions'):
                continue
            # 构建 (subject, predicate, object) 三元组
            triples = [
                (i['em1Text'], i['label'], i['em2Text'])
                for i in a['relationMentions']
                if i['label'] != 'None'  # 过滤无关系样本
            ]
            if not triples:
                continue
            # 清理文本（移除首尾引号等）
            text = a['sentText'].strip('\"').strip('\r\n').strip()
            data.append({
                'text': text,
                'triple_list': triples
            })
            # 收集所有关系类型
            for _, pred, _ in triples:
                rel_set.add(pred)
    return data, rel_set


if __name__ == '__main__':
    # 1. 加载 train / valid / test
    print("🔄 正在加载训练集...")
    train_data, train_rels = load_triples(os.path.join(PROCESSED_DIR, "train", "new_train.json"))

    print("🔄 正在加载验证集...")
    dev_data, dev_rels = load_triples(os.path.join(PROCESSED_DIR, "valid", "new_valid.json"))

    print("🔄 正在加载测试集...")
    test_data, test_rels = load_triples(os.path.join(PROCESSED_DIR, "test", "new_test.json"))

    # 2. 合并所有关系类型
    all_rels = train_rels | dev_rels | test_rels
    id2predicate = {i: p for i, p in enumerate(sorted(all_rels))}
    predicate2id = {p: i for i, p in id2predicate.items()}

    # 3. 保存最终数据集
    output_files = [
        ('train_triples.json', train_data),
        ('dev_triples.json', dev_data),
        ('test_triples.json', test_data)
    ]

    for filename, data in output_files:
        with codecs.open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f"✅ 已保存: {filename} ({len(data)} 条样本)")

    # 4. 保存关系映射
    with codecs.open('rel2id.json', 'w', encoding='utf-8') as f:
        json.dump([id2predicate, predicate2id], f, indent=4, ensure_ascii=False)
    print(f"✅ 已保存关系映射: rel2id.json ({len(all_rels)} 种关系)")

    # 5. 打印统计信息
    total_triples = sum(len(item['triple_list']) for item in train_data)
    print(f"\n📊 训练集总三元组数: {total_triples}")
    print(f"📊 验证集样本数: {len(dev_data)}")
    print(f"📊 测试集样本数: {len(test_data)}")