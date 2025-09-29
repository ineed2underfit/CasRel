import json
from collections import Counter
import matplotlib.pyplot as plt

def plot_triple_distribution(file_path):
    triple_counts = []

    # 读取文件
    with open(file_path, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
                spo_list = data.get("spo_list", [])
                triple_counts.append(len(spo_list))
            except json.JSONDecodeError:
                print(f"⚠️ 第 {line_num} 行 JSON 解析失败: {line[:100]}...")

    # 统计分布
    counter = Counter(triple_counts)
    print("三元组数量分布（句子数）:")
    for k in sorted(counter):
        print(f"{k} 个三元组: {counter[k]} 句")

    # 绘制直方图
    plt.figure(figsize=(8,5))
    plt.bar(counter.keys(), counter.values(), color='skyblue')
    plt.xlabel("每句三元组数")
    plt.ylabel("句子数量")
    plt.title("DuIE 数据集每句三元组数分布")
    plt.xticks(range(max(counter.keys())+1))
    plt.show()

# 使用示例
file_path = r"E:\pycharm_projects\yl_thesis\datasets\DuIE\train_data.json"
plot_triple_distribution(file_path)
