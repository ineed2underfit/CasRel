# gen_train.py
import json
import numpy as np
import os

def is_normal_triple(triples, is_relation_first=False):
    entities = set()
    for i, e in enumerate(triples):
        key = 0 if is_relation_first else 2
        if i % 3 != key:
            entities.add(e)
    return len(entities) == 2 * int(len(triples) / 3)

def is_multi_label(triples, is_relation_first=False):
    if is_normal_triple(triples, is_relation_first):
        return False
    if is_relation_first:
        entity_pair = [tuple(triples[3 * i + 1: 3 * i + 3]) for i in range(int(len(triples) / 3))]
    else:
        entity_pair = [tuple(triples[3 * i: 3 * i + 2]) for i in range(int(len(triples) / 3))]
    return len(entity_pair) != len(set(entity_pair))

def is_over_lapping(triples, is_relation_first=False):
    if is_normal_triple(triples, is_relation_first):
        return False
    if is_relation_first:
        entity_pair = [tuple(triples[3 * i + 1: 3 * i + 3]) for i in range(int(len(triples) / 3))]
    else:
        entity_pair = [tuple(triples[3 * i: 3 * i + 2]) for i in range(int(len(triples) / 3))]
    entity_pair = set(entity_pair)
    entities = []
    for pair in entity_pair:
        entities.extend(pair)
    entities = set(entities)
    return len(entities) != 2 * len(entity_pair)

def load_data(in_file, word_dict, rel_dict, out_dir, prefix):
    # 构建输出路径
    out_file = os.path.join(out_dir, f"{prefix}.json")
    normal_file = os.path.join(out_dir, f"{prefix}_normal.json")
    epo_file = os.path.join(out_dir, f"{prefix}_epo.json")
    seo_file = os.path.join(out_dir, f"{prefix}_seo.json")

    with open(in_file, 'r') as f1, \
         open(out_file, 'w') as f2, \
         open(normal_file, 'w') as f3, \
         open(epo_file, 'w') as f4, \
         open(seo_file, 'w') as f5:

        lines = f1.readlines()
        for line in lines:
            line = json.loads(line)
            lengths, sents, spos = line[0], line[1], line[2]
            for i in range(len(sents)):
                new_line = dict()
                tokens = [word_dict[idx] for idx in sents[i]]
                sent = ' '.join(tokens)
                new_line['sentText'] = sent

                triples = np.reshape(spos[i], (-1, 3))
                relationMentions = []
                for triple in triples:
                    rel = {
                        'em1Text': tokens[triple[0]],
                        'em2Text': tokens[triple[1]],
                        'label': rel_dict[triple[2]]
                    }
                    relationMentions.append(rel)
                new_line['relationMentions'] = relationMentions

                f2.write(json.dumps(new_line) + '\n')
                if is_normal_triple(spos[i]):
                    f3.write(json.dumps(new_line) + '\n')
                if is_multi_label(spos[i]):
                    f4.write(json.dumps(new_line) + '\n')
                if is_over_lapping(spos[i]):
                    f5.write(json.dumps(new_line) + '\n')

if __name__ == '__main__':
    # 配置
    input_file = 'valid.json'
    output_dir = 'processed/valid'
    prefix = 'new_valid'

    # 加载词典
    with open('relations2id.json', 'r') as f1, open('words2id.json', 'r') as f2:
        rel2id = json.load(f1)
        words2id = json.load(f2)
    rel_dict = {idx: rel for rel, idx in rel2id.items()}
    word_dict = {idx: word for word, idx in words2id.items()}

    # 确保输出目录存在
    os.makedirs(output_dir, exist_ok=True)

    # 处理
    load_data(input_file, word_dict, rel_dict, output_dir, prefix)
    print(f"✅ Done! Output saved to {output_dir}/")