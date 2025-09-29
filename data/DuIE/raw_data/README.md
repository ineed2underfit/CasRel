---
license: CC BY
technical_domain:
  - Knowledge Extraction
---

<div>DuIE数据集是一个大规模的人工标注数据集，在21万多个真实汉语句子中有45万多个SPO三元组，由一个预先指定的模式和49种谓词组成。DuIE数据集中的所有句子都是从百度百科和百度新闻源中提取出来的。DuIE数据集是评价基于模式的知识抽取算法。<br/>DuIE中的每个样本包含一个句子和一组从该句子中推断出的相关SPOs。SPOs的表达形式为（主语、谓语、宾语、主语类型、宾语类型），其中谓语是一种关系或属性，主语和宾语是谓语的两个参数，subject_type是主语的模式类型，object_type是客体的模式类型。<br/>有两种模式类型：基元类型和实体类型。基元类型用于数字和日期等基本数据类型。实体类型，也称为类，是在模式中定义的表示实体类型的实体类型，如人员、位置、组织等。在我们的数据集中，主题类型始终是类，对象类型可以是类或基元类型。</div>
<div>&nbsp;</div>
<div><span style="color: #e03e2d;"><strong><span style="font-size: 18px;">Data Example</span></strong></span></div>
<div>{<br/>&nbsp; &nbsp; "text": "《新駌鸯蝴蝶梦》是黄安的音乐作品，收录在《流金十载全记录》专辑中",<br/>&nbsp; &nbsp; "spo_list": [<br/>&nbsp; &nbsp; &nbsp; &nbsp; {<br/>&nbsp; &nbsp; &nbsp; &nbsp; &nbsp; &nbsp; "subject": "新駌鸯蝴蝶梦",<br/>&nbsp; &nbsp; &nbsp; &nbsp; &nbsp; &nbsp; "predicate": "所属专辑",<br/>&nbsp; &nbsp; &nbsp; &nbsp; &nbsp; &nbsp; "object": "流金十载全记录",<br/>&nbsp; &nbsp; &nbsp; &nbsp; &nbsp; &nbsp; "subject_type": "歌曲",<br/>&nbsp; &nbsp; &nbsp; &nbsp; &nbsp; &nbsp; "object_type": "音乐专辑"<br/>&nbsp; &nbsp; &nbsp; &nbsp; },<br/>&nbsp; &nbsp; &nbsp; &nbsp; {<br/>&nbsp; &nbsp; &nbsp; &nbsp; &nbsp; &nbsp; "subject": "新駌鸯蝴蝶梦",<br/>&nbsp; &nbsp; &nbsp; &nbsp; &nbsp; &nbsp; "predicate": "歌手",<br/>&nbsp; &nbsp; &nbsp; &nbsp; &nbsp; &nbsp; "object": "黄安",<br/>&nbsp; &nbsp; &nbsp; &nbsp; &nbsp; &nbsp; "subject_type": "歌曲",<br/>&nbsp; &nbsp; &nbsp; &nbsp; &nbsp; &nbsp; "object_type": "人物"<br/>&nbsp; &nbsp; &nbsp; &nbsp; }<br/>&nbsp; &nbsp; ]<br/>}</div>