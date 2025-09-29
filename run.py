#! -*- coding:utf-8 -*-

# 模块导入和环境设置:
from data_loader import data_generator, load_data
from model import E2EModel, Evaluate
from utils import extract_items, get_tokenizer, metric
import os, argparse
import tensorflow as tf  # 引入 TensorFlow 2.x

# 设置 GPU 内存增长（替换了 TF 1.x 的 set_session 逻辑）
gpus = tf.config.experimental.list_physical_devices('GPU')
if gpus:
    try:
        # 确保 GPU 内存按需增长
        for gpu in gpus:
            tf.config.experimental.set_memory_growth(gpu, True)
        logical_gpus = tf.config.experimental.list_logical_devices('GPU')
        print(len(gpus), "Physical GPUs,", len(logical_gpus), "Logical GPUs")
    except RuntimeError as e:
        # 内存增长必须在启动前设置
        print(e)

os.environ["CUDA_VISIBLE_DEVICES"] = "1"
# 删除了 TF 1.x 专用的 set_session 和 Keras 后端判断代码
# tf.keras 在 TF 2.x 中是默认的，无需手动配置 Session


#  2 .使用 argparse 模块定义了两个命令行参数
parser = argparse.ArgumentParser(description='Model Controller')
parser.add_argument('--train', default=False, type=bool, help='to train the HBT model, python run.py --train=True')
parser.add_argument('--dataset', default='WebNLG', type=str,
                    help='specify the dataset from ["NYT","WebNLG","ACE04","NYT10-HRL","NYT11-HRL","Wiki-KBP"]')
args = parser.parse_args()


#  3. 主要逻辑
if __name__ == '__main__':
    # pre-trained bert model config
    bert_model = 'bert-base-chinese'  # 指定使用的 BERT 模型版本
    bert_config_path = 'pretrained_bert_models/' + bert_model + '/config.json'  # BERT 模型的配置文件路径
    bert_vocab_path = 'pretrained_bert_models/' + bert_model + '/vocab.txt'  # BERT 模型的词汇表文件路径
    bert_checkpoint_path = 'pretrained_bert_models/' + bert_model + '/bert_model.ckpt'  # BERT 模型的检查点（权重）文件路径

    dataset = args.dataset  # 获取命令行指定的数据集
    train_path = 'data/' + dataset + '/train_triples.json'  # 训练数据路径
    dev_path = 'data/' + dataset + '/dev_triples.json'  # 验证数据路径
    # test_path = 'data/' + dataset + '/test_split_by_num/test_triples_5.json' # ['1','2','3','4','5']
    # test_path = 'data/' + dataset + '/test_split_by_type/test_triples_seo.json' # ['normal', 'seo', 'epo']
    # test_path = 'data/' + dataset + '/test_triples.json' # overall test
    rel_dict_path = 'data/' + dataset + '/rel2id.json'  # 关系到 ID 的映射文件路径
    save_weights_path = 'saved_weights/' + dataset + '/best_model.weights'

    LR = 1e-5  # 学习率
    tokenizer = get_tokenizer(bert_vocab_path)
    # 注意：这里我们假设 test_path 在运行前已经设置或注释掉。
    # 保持原样以避免改变您的数据加载逻辑。
    test_path = 'data/' + dataset + '/test_triples.json'
    train_data, dev_data, test_data, id2rel, rel2id, num_rels = load_data(train_path, dev_path, test_path,
                                                                          rel_dict_path)
    # 创建模型（subject_model, object_model, hbt_model 是同一个模型的不同部分/接口）
    subject_model, object_model, hbt_model = E2EModel(bert_config_path, bert_checkpoint_path, LR, num_rels)


#  4. 训练逻辑
    if args.train:
        BATCH_SIZE = 6
        EPOCH = 100
        MAX_LEN = 100
        STEPS = len(train_data) // BATCH_SIZE
        data_manager = data_generator(train_data, tokenizer, rel2id, num_rels, MAX_LEN, BATCH_SIZE)
        evaluator = Evaluate(subject_model, object_model, tokenizer, id2rel, dev_data, save_weights_path)
        # 开始训练模型
        # hbt_model.fit_generator 已被弃用，替换为 hbt_model.fit
        hbt_model.fit(data_manager,
                      steps_per_epoch=STEPS,
                      epochs=EPOCH,
                      callbacks=[evaluator]
                      )


#  5. 推理/评估逻辑 当没有 --train=True 参数时执行此部分
    else:
        hbt_model.load_weights(save_weights_path)
        test_result_path = 'results/' + dataset + '/test_result.json'
        isExactMatch = True if dataset == 'Wiki-KBP' else False
        if isExactMatch:
            print("Exact Match")
        else:
            print("Partial Match")
        precision, recall, f1_score = metric(subject_model, object_model, test_data, id2rel, tokenizer, isExactMatch,
                                             test_result_path)
        print(f'{precision}\t{recall}\t{f1_score}')