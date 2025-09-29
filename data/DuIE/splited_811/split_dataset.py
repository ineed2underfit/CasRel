import json
import random
from collections import Counter

# ========================
# 配置
# ========================
input_file = r"E:\pycharm_projects\CasRel\data\DuIE\merged_data.json"
train_file = r"E:\pycharm_projects\CasRel\data\DuIE\train.jsonl"
dev_file = r"E:\pycharm_projects\CasRel\data\DuIE\dev.jsonl"
test_file = r"E:\pycharm_projects\CasRel\data\DuIE\test.jsonl"
split_ratio = [0.8, 0.1, 0.1]  # train/dev/test

# ========================
# 读取数据
# ========================
data = []
with open(input_file, "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line:
            data.append(json.loads(line))

print(f"🔎 总样本数: {len(data)}")

# ========================
# 打乱数据
# ========================
random.shuffle(data)

# ========================
# 划分
# ========================
n = len(data)
n_train = int(split_ratio[0] * n)
n_dev = int(split_ratio[1] * n)
n_test = n - n_train - n_dev

train = data[:n_train]
dev = data[n_train:n_train + n_dev]
test = data[n_train + n_dev:]


# ========================
# 统计函数
# ========================
def print_stats(split_name, data):
    total_triples = sum(len(d.get("spo_list", [])) for d in data)
    avg_triples = total_triples / len(data) if data else 0
    bucket_counter = Counter(len(d.get("spo_list", [])) for d in data)

    print(f"\n📊 {split_name} 集合统计:")
    print(f"  句子数: {len(data)}")
    print(f"  三元组总数: {total_triples}")
    print(f"  平均每句三元组: {avg_triples:.2f}")
    print(f"  三元组桶分布: {dict(bucket_counter)}")


# ========================
# 打印统计
# ========================
print_stats("Train", train)
print_stats("Dev", dev)
print_stats("Test", test)


# ========================
# 保存 JSONL
# ========================
def save_jsonl(filename, data):
    with open(filename, "w", encoding="utf-8") as f:
        for d in data:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")


save_jsonl(train_file, train)
save_jsonl(dev_file, dev)
save_jsonl(test_file, test)

print("\n✅ 数据集已按 8:1:1 划分并保存为 JSONL 格式！")
