import json

def count_total_triples(file_path):
    total_triples = 0
    sentence_count = 0

    with open(file_path, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
                spo_list = data.get("spo_list", [])
                total_triples += len(spo_list)
                sentence_count += 1
            except json.JSONDecodeError:
                print(f"⚠️ 第 {line_num} 行 JSON 解析失败: {line[:100]}...")

    print(f"📂 文件: {file_path}")
    print(f"📊 句子总数: {sentence_count}")
    print(f"🧩 三元组总数: {total_triples}")
    print(f"📈 平均每句三元组数: {total_triples / sentence_count:.2f}")

    return sentence_count, total_triples


# 使用示例
# file_path = r"E:\pycharm_projects\yl_thesis\datasets\DuIE\train_data.json"
file_path = r"E:\pycharm_projects\yl_thesis\datasets\DuIE\dev_data.json"

# file_path = r"E:\pycharm_projects\yl_thesis\datasets\DuEE_DuIE_data\data_DuIE\train_data.json"
# file_path = r"E:\pycharm_projects\yl_thesis\datasets\DuEE_DuIE_data\data_DuIE\dev_data.json"
# file_path = r"E:\pycharm_projects\yl_thesis\datasets\DuEE_DuIE_data\data_DuIE\test_data.json"
count_total_triples(file_path)
