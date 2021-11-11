## (一）NER识别
###方案一
#### 思想
    【字典识别】，采用用户自定义的实体字典识别，有就有，没有就没有
#### 训练
    无需训练
#### 预测
    字典识别预测程序为：cube_app\cube_algorithm\algorithm\ner\predict_ner_dict_model.py
    需要数据路径：cube_app\cube_algorithm\algorithm\ner\data\predict_ner_dict_model
    
###方案二
#### 思想
    【lstm_crf_wlf】
#### 训练
    模型训练程序：cube_app\cube_algorithm\train_algorithm\ner\lstm_crf_wlf\train_multitask_lstm_wlf.py
    训练所需数据：
#### 预测
    1.模型预测程序：cube_app\cube_algorithm\algorithm\ner\predict_lstm_crf_wlf_model.py
    2.所需数据：cube_app\cube_algorithm\algorithm\ner\data\predict_lstm_crf_wlf_model


    
## (二)分词
### 思想
    分词功能包含【jieba分词】、【实体识别】和【新词发现】，又这三个功能组成分词功能
#### 注意点
    1.jieba分词的自定义词典包含【用户自定义分词词典】和【用户自定义实体字典】
    2.实体识别包含(一)中的ner识别的字典识别和lstm_crf_wlf识别
    3.新词发现使用的的是(一)中的lstm_crf_wlf
#### 训练
    1.因为该分词功能用到新词发现，因此新词发现需要训练模型，这里用到的时ner功能的的lstm_crf_wlf识别
      详见ner识别
#### 预测
    1.分词功能的预测程序：cube_app\cube_algorithm\algorithm\segmentation\segment.py
    2。jieba分词使用到的字典：cube_app\cube_algorithm\algorithm\segmentation\data\segment
        实体识别和新词发现用到的数据：和(一)NER识别中所需数据一样


## (三)碎片化
###方案一
#### 思想
    包含文本、表格和图片的提取，利用第三方工具python-docx
#### 注意点
    目前本方案只支持docx文档
#### 训练
    目前碎片化功能只加工docx，利用python-docx第三方库进行加工，不需要进行训练
#### 预测
    不需要提供任何字典和模型数据
    
    
## (四)关键词
### 方案一
#### 思想
    求解句子和词语的相似性，相似性高的作为关键词
#### 注意点
    1.句子向量化和词语向量化采用bert-serving-server和bert-serving-client第三方服务
    2.工程内置停用词字典（cube_app\cube_algorithm\utils\stop_words\stopword.txt）
    和tensorflow版预训练bert模型（cube_app\cube_algorithm\utils\tf_bert_pretrained_model）
    因为这两部分和业务无关，是通用的
    3.因为该功能需要用到句子向量化服务，因此，在使用该功能前，需要提前启动bert向量化服务
    nohup bert-serving-start -model_dir bert_model -num_worker 1 > bert-serving-server.log 2>&1 &
#### 训练
    无需训练
#### 预测
    预测时，需要用户提供领域的【分词字典】，在前端页面上传即可
    cube_app\cube_algorithm\algorithm\key_word\data


## (五)属性卡片化
###方案一
####思想
    利用正则和文本分割，对文本属性进行提取
    本方案不需要
####注意点    
    输入文本要保持原文本格式----包含换行符 
    观察数据，对于使用正则好抽取的属性，制定正则表达式字典
    对于提取整段的属性，制定文本段落切割字典，即把文章中的小标题加入字典中，根据小标题进行文本切割
####训练
    无需训练

####预测
    预测所需数据：1.属性正则字典  2.文本分段字典
    cube\cube_api\cardization\data
 

## (六)分类
### 方案一
#### 思想
    利用bert进行分类,多标签分类
#### 训练
    训练程序：cube\cube_algorithm\train_algorithm\classify\bert\bert_finetune.py
    训练时需要准备的数据：cube\cube_algorithm\train_algorithm\classify\bert\data
#### 预测
    预测程序：cube\cube_api\classify\views.py
    预测时需要准备的数据：cube\cube_algorithm\algorithm\classify\data
 
    
 
  