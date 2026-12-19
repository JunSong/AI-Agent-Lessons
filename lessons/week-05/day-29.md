---
lesson: 29
week: 5
day: 1
title: "Embedding：计算机如何理解文本的语义？"
duration: "65分钟"
license: CC-BY-NC-SA-4.0
---
# 第 29 课：Embedding：计算机如何理解文本的语义？
```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">W5 · Day1｜企业知识库与 RAG</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计学习时间：65分钟</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>29 / 84</strong></p></div>
```

34.5% · 正式进入企业知识库技术

从今天开始，我们将进入 AI Agent 开发中非常重要的一个领域：RAG（检索增强生成）。

在正式学习 RAG 之前，我们需要解决一个基础问题：**计算机如何判断两段文字表达的意思是否相近？**

Embedding 是解决这个问题的核心技术之一。它不仅应用于企业知识库，还广泛应用于推荐系统、语义搜索、图片检索、Agent 记忆检索等场景。

---

## 一、学习目标

- 理解 Embedding 的产生背景、底层原理及其训练过程。
- 理解文本、Token、向量、Embedding 模型和大语言模型之间的关系。
- 使用 Python 实现一个最小语义检索系统，理解其在企业知识库中的应用及局限性。

| 学习环节 | 时间 |
|---|---|
| 产生背景与核心概念 | 15分钟 |
| 底层原理与训练机制 | 20分钟 |
| 企业案例 | 5分钟 |
| 代码实践 | 15分钟 |
| 作业与自测 | 10分钟 |

## 二、为什么需要 Embedding？

### 2.1 传统搜索的局限性

假设公司的内部知识库有以下四篇文档。

| 文档编号 | 文档标题 |
|---|---|
| DOC-001 | 办公设备维修申请流程 |
| DOC-002 | 员工年度休假管理制度 |
| DOC-003 | 企业 VPN 连接配置指南 |
| DOC-004 | 差旅费用报销规范 |

现在，一名员工在搜索框中输入：

**我的笔记本电脑坏了怎么办？**

如果我们使用传统的 SQL 查询：

```sql
SELECT *
FROM documents
WHERE title LIKE '%笔记本电脑坏了%';
```

很可能一条记录都查询不到。

但作为人类，我们很容易判断出 DOC-001 与员工的问题最相关。

因为我们理解：

- 笔记本电脑属于办公设备。
- 电脑坏了意味着可能需要维修。
- 询问怎么办，意味着需要了解处理流程。

传统的精确字符串匹配并不具备这种语义关联能力。当然，传统全文检索还可以通过分词、同义词词典和 BM25 等技术改善搜索效果，并非只能使用 SQL LIKE。

Embedding 提供了另一种解决思路：将文本映射到数值向量空间中，通过计算向量之间的关系来衡量文本的相关性。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><div class="d-caption">员工搜索</div><p class="d-p"><strong>我的笔记本电脑坏了怎么办？</strong></p></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-box" style="">
        <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <strong>精确关键词搜索</strong>
          <div class="d-caption">比较文字是否匹配</div>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
        <div class="d-box d-center" style="background:#dc26260c;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
          <span class="d-icon" style="color:#dc2626;">🔍</span>
          <strong>未找到匹配文档</strong>
        </div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box" style="">
        <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <strong>Embedding 检索</strong>
          <div class="d-caption">比较向量语义关系</div>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
        <div class="d-box d-center" style="background:#16a34a0c;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
          <span class="d-icon" style="color:#16a34a;">📄</span>
          <strong>办公设备维修申请流程</strong>
        </div>
      </div>
    </div></div><div class="d-caption">原理示意：实际检索结果取决于模型、文档内容及检索策略。</div></div>
```

### 2.2 什么是 Embedding？

Embedding 通常翻译为**嵌入**或**向量嵌入**。

它是将离散对象映射到连续数值向量空间中的一种表示方法。

这些对象可以是文字、图片、音频、用户、商品，甚至是一段源代码。

例如，假设某个文本 Embedding 模型输出以下向量：

| 输入文本 | 输出向量（教学示例） |
|---|---|
| 苹果 | [0.91, 0.12, 0.23] |
| 香蕉 | [0.87, 0.15, 0.25] |
| 汽车 | [0.11, 0.92, 0.18] |
| 卡车 | [0.13, 0.89, 0.21] |

这里每个向量包含三个数值，因此称为三维向量。

实际的文本 Embedding 模型通常使用数百或数千维的向量，具体维度取决于模型设计。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">语义向量空间</div><svg viewBox="0 0 340 290" width="100%">

      <path d="M35 50 H320 M65 20 V250" stroke="currentColor" opacity=".07"></path>

      <path d="M35 90 H320 M105 20 V250" stroke="currentColor" opacity=".07"></path>

      <path d="M35 130 H320 M145 20 V250" stroke="currentColor" opacity=".07"></path>

      <path d="M35 170 H320 M185 20 V250" stroke="currentColor" opacity=".07"></path>

      <path d="M35 210 H320 M225 20 V250" stroke="currentColor" opacity=".07"></path>

      <path d="M35 250 H320 M265 20 V250" stroke="currentColor" opacity=".07"></path>

    <path d="M35 20 V250 H325 M31 27 L35 20 L39 27 M318 246 L325 250 L318 254" stroke="currentColor" stroke-width="1.3" fill="none"></path>
    <ellipse cx="105" cy="75" rx="64" ry="49" fill="#16a34a0d" stroke="#16a34a" stroke-dasharray="4 4"></ellipse>
    <ellipse cx="249" cy="181" rx="65" ry="50" fill="#2563eb0d" stroke="#2563eb" stroke-dasharray="4 4"></ellipse>
    <ellipse cx="105" cy="203" rx="55" ry="40" fill="#d977060d" stroke="#d97706" stroke-dasharray="4 4"></ellipse>

      <circle cx="75" cy="58" r="4.5" fill="#16a34a"></circle>
      <text x="83" y="51" font-size="11" fill="currentColor">苹果</text>

      <circle cx="124" cy="83" r="4.5" fill="#16a34a"></circle>
      <text x="132" y="76" font-size="11" fill="currentColor">香蕉</text>

      <circle cx="92" cy="106" r="4.5" fill="#16a34a"></circle>
      <text x="100" y="99" font-size="11" fill="currentColor">橘子</text>

      <circle cx="230" cy="158" r="4.5" fill="#2563eb"></circle>
      <text x="238" y="151" font-size="11" fill="currentColor">汽车</text>

      <circle cx="266" cy="192" r="4.5" fill="#2563eb"></circle>
      <text x="274" y="185" font-size="11" fill="currentColor">卡车</text>

      <circle cx="224" cy="214" r="4.5" fill="#2563eb"></circle>
      <text x="232" y="207" font-size="11" fill="currentColor">公交车</text>

      <circle cx="77" cy="190" r="4.5" fill="#d97706"></circle>
      <text x="85" y="183" font-size="11" fill="currentColor">电脑</text>

      <circle cx="115" cy="217" r="4.5" fill="#d97706"></circle>
      <text x="123" y="210" font-size="11" fill="currentColor">键盘</text>

    <text x="105" y="17" font-size="12" fill="#16a34a" text-anchor="middle">水果</text>
    <text x="250" y="122" font-size="12" fill="#2563eb" text-anchor="middle">交通工具</text>
    <text x="105" y="155" font-size="12" fill="#d97706" text-anchor="middle">电子设备</text>
    <text x="318" y="270" font-size="10" fill="currentColor" text-anchor="end">维度 1</text>
    <text x="24" y="15" font-size="10" fill="currentColor">维度 2</text>
  </svg><div class="d-caption">人为构造的二维语义空间示意图，并非真实模型输出或降维实验结果。</div></div>
```

如果模型训练得当，语义相关的文本通常会在向量空间中具有较高的相似度。

但不要误以为向量的第一维代表水果、第二维代表交通工具。真实模型中的语义信息通常分布在多个维度上，很难为每个维度赋予独立的人类含义。

---

## 三、Embedding 技术是如何发展起来的？

理解技术的发展过程，有助于我们理解为什么现代 Embedding 模型采用现在的架构。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-center" style="width:65px;padding:0;margin:0;text-align:center;"><div class="d-caption">早期方法</div><div class="d-box d-dot" style="background:#64748b;width:12px;height:12px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;"></div><div class="d-box d-bar" style="background:#88888845;width:1px;height:38px;"></div></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>One-hot Encoding</strong></p><span style="font-size:.86em;">使用独立编号表示词语，无法直接体现语义关系。</span></div></div><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-center" style="width:65px;padding:0;margin:0;text-align:center;"><div class="d-caption">2013</div><div class="d-box d-dot" style="background:#64748b;width:12px;height:12px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;"></div><div class="d-box d-bar" style="background:#88888845;width:1px;height:38px;"></div></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Word2Vec</strong></p><span style="font-size:.86em;">通过上下文预测学习词语的稠密向量。</span></div></div><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-center" style="width:65px;padding:0;margin:0;text-align:center;"><div class="d-caption">2014</div><div class="d-box d-dot" style="background:#64748b;width:12px;height:12px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;"></div><div class="d-box d-bar" style="background:#88888845;width:1px;height:38px;"></div></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>GloVe</strong></p><span style="font-size:.86em;">利用全局词语共现统计学习词向量。</span></div></div><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-center" style="width:65px;padding:0;margin:0;text-align:center;"><div class="d-caption">2018</div><div class="d-box d-dot" style="background:#64748b;width:12px;height:12px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;"></div><div class="d-box d-bar" style="background:#88888845;width:1px;height:38px;"></div></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>BERT</strong></p><span style="font-size:.86em;">利用上下文生成动态的 Token 表示。</span></div></div><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-center" style="width:65px;padding:0;margin:0;text-align:center;"><div class="d-caption">2019</div><div class="d-box d-dot" style="background:#64748b;width:12px;height:12px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;"></div><div class="d-box d-bar" style="background:#88888845;width:1px;height:38px;"></div></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Sentence-BERT</strong></p><span style="font-size:.86em;">针对句子级语义相似度和检索任务优化。</span></div></div><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-center" style="width:65px;padding:0;margin:0;text-align:center;"><div class="d-caption">现代应用</div><div class="d-box d-dot" style="background:#64748b;width:12px;height:12px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;"></div></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>文本与多模态 Embedding</strong></p><span style="font-size:.86em;">支持文档、代码、图片及跨语言检索等任务。</span></div></div></div>
```

### 3.1 One-hot Encoding：让计算机认识文字

计算机无法直接使用自然语言进行矩阵运算，因此需要先将文字转换为数字。

假设词表中只有五个词：

| 词语 | One-hot 向量 |
|---|---|
| 苹果 | [1, 0, 0, 0, 0] |
| 香蕉 | [0, 1, 0, 0, 0] |
| 汽车 | [0, 0, 1, 0, 0] |
| 卡车 | [0, 0, 0, 1, 0] |
| 电脑 | [0, 0, 0, 0, 1] |

这种方法有两个明显的问题。

第一，假如词表包含10万个词，每个词的 One-hot 向量就需要10万个维度，表示十分稀疏。

第二，任意两个不同的 One-hot 向量都是正交的。苹果与香蕉的余弦相似度是0，苹果与汽车的余弦相似度也是0。

它解决了文字的数值表示问题，却没有解决语义表示问题。

### 3.2 Word2Vec：从上下文中学习语义

2013年，Google 的研究人员提出了 Word2Vec 中的 CBOW 和 Skip-gram 模型。

其核心思想与分布假设密切相关：出现在相似语言环境中的词语，往往具有某种语义或功能关联。

例如：

```text
我今天吃了一个苹果。
我今天吃了一根香蕉。
我今天吃了一个橘子。

我今天驾驶一辆汽车。
我今天驾驶一辆卡车。
```

苹果、香蕉和橘子经常出现在类似的上下文中，而汽车和卡车也经常出现在类似的上下文中。

通过大量文本训练，模型可以学习到这些词语之间的关系。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Word2Vec 两种经典训练方式</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <strong>CBOW</strong>
        <div class="d-caption">通过上下文预测中心词</div>
        <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">我 · 吃了 · 一个</div>
        <span class="d-icon">↓</span>
        <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">神经网络</div>
        <span class="d-icon">↓</span>
        <div class="d-box d-center" style="background:#16a34a15;width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">苹果</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <strong>Skip-gram</strong>
        <div class="d-caption">通过中心词预测上下文</div>
        <div class="d-box d-center" style="background:#2563eb15;width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">苹果</div>
        <span class="d-icon">↓</span>
        <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">神经网络</div>
        <span class="d-icon">↓</span>
        <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">我 · 吃了 · 一个</div>
      </div>
    </div></div><div class="d-caption">通过预测任务不断更新模型参数，训练过程中产生可用于表示词语的向量。</div></div>
```

Word2Vec 的重要意义在于：开发者不再需要手动为每个词定义语义特征，模型能够从数据中学习这些特征。

### 3.3 静态词向量的问题

Word2Vec 通常为词表中的每个词提供一个固定向量。

但是自然语言存在大量一词多义现象。

例如：

| 句子 | 苹果的含义 |
|---|---|
| 我今天吃了一个苹果 | 水果 |
| 苹果发布了新款手机 | 科技公司 |
| 我购买了苹果公司的股票 | 上市公司 |

如果使用固定词向量，这三个句子中的“苹果”通常会使用相同的词向量。

但它们在不同上下文中的含义明显不同。

这就需要能够根据上下文生成表示的模型。

### 3.4 Transformer 与上下文相关表示

Transformer 的注意力机制允许一个 Token 的内部表示结合其他 Token 的信息进行更新。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">相同文字，不同上下文表示</div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="justify-content:center;gap:calc(var(--d-unit)*2);"><div class="d-box d-col d-center" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">我</p></div><div class="d-box d-col d-center" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">吃了</p></div><div class="d-box d-col d-center" style="background:#16a34a20;border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">苹果</p></div></div><svg viewBox="0 0 300 45" width="100%">

          <path d="M50 0 Q50 22 250 40" stroke="#16a34a" stroke-width="1.5" fill="none" opacity=".7"></path>

          <path d="M150 0 Q150 22 250 40" stroke="#16a34a" stroke-width="1.5" fill="none" opacity=".7"></path>

          <path d="M250 0 Q250 22 250 40" stroke="#16a34a" stroke-width="1.5" fill="none" opacity=".7"></path>

      </svg><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">Transformer 上下文编码</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#16a34a12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>水果相关表示</strong></p><span style="font-size:.86em;">[0.82, 0.15, …]</span></div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="justify-content:center;gap:calc(var(--d-unit)*2);"><div class="d-box d-col d-center" style="background:#2563eb20;border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">苹果</p></div><div class="d-box d-col d-center" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">发布</p></div><div class="d-box d-col d-center" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">手机</p></div></div><svg viewBox="0 0 300 45" width="100%">

          <path d="M50 0 Q50 22 50 40" stroke="#2563eb" stroke-width="1.5" fill="none" opacity=".7"></path>

          <path d="M150 0 Q150 22 50 40" stroke="#2563eb" stroke-width="1.5" fill="none" opacity=".7"></path>

          <path d="M250 0 Q250 22 50 40" stroke="#2563eb" stroke-width="1.5" fill="none" opacity=".7"></path>

      </svg><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">Transformer 上下文编码</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#2563eb12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>科技公司相关表示</strong></p><span style="font-size:.86em;">[0.21, 0.89, …]</span></div></div><div class="d-caption">向量为教学示意。真实上下文表示由训练后的模型计算产生。</div></div>
```

这就是上下文相关表示与传统静态词向量之间的重要区别。

不过，能够生成上下文相关的 Token 表示，并不意味着模型天然就能提供高质量的句子检索向量。句子级表示通常还需要合适的聚合方式和针对检索任务的训练。

---

## 四、现代 Embedding 模型的底层原理

### 4.1 一段文本如何变成一个向量？

以常见的 Transformer 编码器型文本 Embedding 模型为例，其推理过程可以分为以下几个阶段。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">文本 Embedding 推理流程</div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><div class="d-caption">01 · 原始文本</div><p class="d-p"><strong>笔记本电脑坏了怎么办</strong></p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">02 · Tokenizer 分词与编码</div><div class="d-row" style="flex-wrap:wrap;justify-content:center;"><div class="d-box" style="background:#2563eb18;border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">笔记本</span></div><div class="d-box" style="background:#2563eb18;border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">电脑</span></div><div class="d-box" style="background:#2563eb18;border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">坏了</span></div><div class="d-box" style="background:#2563eb18;border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">怎么办</span></div></div><div class="d-caption">示意 Token IDs：[1024, 2087, 516, 892]</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">03 · 初始 Token Embedding</div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.2);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.8);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.3);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.6);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.1);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.5);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.9);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.4);height:17px;border-radius:4px;flex:1 1 0%;"></div></div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.8);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.2);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.6);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.3);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.7);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.1);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.4);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.9);height:17px;border-radius:4px;flex:1 1 0%;"></div></div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.4);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.6);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.2);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.8);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.3);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.9);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.1);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.5);height:17px;border-radius:4px;flex:1 1 0%;"></div></div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.7);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.3);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.9);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.2);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.5);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.4);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.8);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.1);height:17px;border-radius:4px;flex:1 1 0%;"></div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="background:#9333ea12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>04 · Transformer 编码器</strong></p><div class="d-caption">注意力机制 · 前馈网络 · 上下文特征</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">05 · 上下文相关的 Token 表示</div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.8);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.6);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.3);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.7);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.4);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.5);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.9);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.2);height:17px;border-radius:4px;flex:1 1 0%;"></div></div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.7);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.8);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.5);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.6);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.3);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.4);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.8);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.3);height:17px;border-radius:4px;flex:1 1 0%;"></div></div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.6);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.7);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.4);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.8);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.2);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.6);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.7);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.5);height:17px;border-radius:4px;flex:1 1 0%;"></div></div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.8);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.5);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.6);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.7);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.3);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.7);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.9);height:17px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(147,51,234,0.4);height:17px;border-radius:4px;flex:1 1 0%;"></div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>06 · Pooling 聚合</strong></p><div class="d-caption">将多个 Token 表示转换为一个文本表示</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box" style="background:#16a34a12;border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">07 · 输出向量（可选归一化）</div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-col d-bar" style="background:rgba(22,163,74,0.8);height:24px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(22,163,74,0.6);height:24px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(22,163,74,0.4);height:24px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(22,163,74,0.7);height:24px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(22,163,74,0.3);height:24px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(22,163,74,0.5);height:24px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(22,163,74,0.8);height:24px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(22,163,74,0.4);height:24px;border-radius:4px;flex:1 1 0%;"></div></div><span style="font-size:.86em;">[0.32, -0.18, 0.56, …]</span></div><div class="d-caption">以上为一种典型架构，并非所有 Embedding 模型都使用相同的编码器、Pooling 或归一化方式。</div></div>
```

这里有两个容易混淆的概念。

**Token Embedding** 是模型内部用于表示 Token 的向量，通常是模型输入阶段的一部分。

**Text Embedding** 是面向整段文本的向量表示，通常用于搜索、聚类、推荐等任务。

二者有关联，但不能简单地画等号。

### 4.2 Embedding 矩阵是什么？

假设一个模型的词表包含5个 Token，每个 Token 使用4维向量表示。

那么初始 Embedding 矩阵可以写成：

$$
E=
\begin{bmatrix}
0.1&0.3&0.8&0.2\\
0.4&0.2&0.1&0.9\\
0.7&0.5&0.2&0.3\\
0.2&0.8&0.4&0.1\\
0.6&0.3&0.7&0.5
\end{bmatrix}
$$

矩阵形状为：

$$
E\in\mathbb{R}^{V\times d}
$$

其中 $V$是词表大小，$d$是向量维度。

假设某个 Token 的 ID 是2，采用从0开始的索引方式，就可以取出矩阵中的第三行：

$$
E[2]=[0.7,0.5,0.2,0.3]
$$

从软件开发的角度看，这个过程类似数组索引查询。

不同之处在于，矩阵中的数值通常是通过模型训练学习得到的，而不是由程序员手工配置的。

### 4.3 Pooling 是什么？

Transformer 编码后，一段文本中的多个 Token 通常分别拥有自己的向量。

但企业知识库检索通常需要每个文档片段对应一个固定维度的向量。

因此，我们需要某种聚合机制。

例如，假设三个 Token 的上下文表示分别是：

$$
h_1=[0.2,0.4,0.6]
$$

$$
h_2=[0.4,0.6,0.8]
$$

$$
h_3=[0.6,0.8,1.0]
$$

采用 Mean Pooling（平均池化）：

$$
v=\frac{h_1+h_2+h_3}{3}
$$

最终得到：

$$
v=[0.4,0.6,0.8]
$$

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Mean Pooling 计算示意</div><div class="d-row" style="align-items:center;"><div class="d-caption">Token 1</div><div class="d-box d-col d-center" style="background:rgba(37,99,235,0.09000000000000001);border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">0.2</p></div><div class="d-box d-col d-center" style="background:rgba(37,99,235,0.18000000000000002);border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">0.4</p></div><div class="d-box d-col d-center" style="background:rgba(37,99,235,0.27);border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">0.6</p></div></div><div class="d-row" style="align-items:center;"><div class="d-caption">Token 2</div><div class="d-box d-col d-center" style="background:rgba(37,99,235,0.18000000000000002);border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">0.4</p></div><div class="d-box d-col d-center" style="background:rgba(37,99,235,0.27);border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">0.6</p></div><div class="d-box d-col d-center" style="background:rgba(37,99,235,0.36000000000000004);border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">0.8</p></div></div><div class="d-row" style="align-items:center;"><div class="d-caption">Token 3</div><div class="d-box d-col d-center" style="background:rgba(37,99,235,0.27);border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">0.6</p></div><div class="d-box d-col d-center" style="background:rgba(37,99,235,0.36000000000000004);border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">0.8</p></div><div class="d-box d-col d-center" style="background:rgba(37,99,235,0.45);border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">1.0</p></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-caption">分别计算每一列的平均值</div><div class="d-row" style="align-items:center;"><div class="d-caption">文本向量</div><div class="d-box d-col d-center" style="background:rgba(22,163,74,0.18000000000000002);border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>0.4</strong></p></div><div class="d-box d-col d-center" style="background:rgba(22,163,74,0.27);border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>0.6</strong></p></div><div class="d-box d-col d-center" style="background:rgba(22,163,74,0.36000000000000004);border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>0.8</strong></p></div></div></div>
```

真实模型还可能使用 CLS Token Pooling、Last Token Pooling、加权池化等方法。平均池化时通常还需要利用 Attention Mask 排除填充 Token。

实际开发中，应当遵循模型规定的 Pooling 方法，而不是随意选择。

---

## 五、Embedding 模型是如何训练的？

这是今天最重要的知识点之一。

如果只是把文字转换成一组数字，那么随机生成向量也能做到。

真正的问题是：**怎样让语义相关的文本在向量空间中具有较高的相似度？**

### 5.1 构造训练样本

假设我们需要训练一个企业知识库检索模型。

可以构造以下训练数据：

| 样本类型 | 内容 |
|---|---|
| Query 查询 | 笔记本电脑坏了怎么办 |
| Positive 正样本 | 办公设备维修申请流程 |
| Negative 负样本 | 员工年度休假管理制度 |
| Hard Negative 困难负样本 | 办公电脑采购申请流程 |

困难负样本尤其重要。

“办公电脑采购申请流程”和“办公设备维修申请流程”在文字和主题上都很相似，但前者不能真正解决电脑故障问题。

模型不仅要学习主题是否相关，还需要学习查询与文档之间是否存在符合任务目标的匹配关系。

### 5.2 对比学习

许多现代检索 Embedding 模型采用对比学习或相关的排序训练方法。

其基本思想是：

让查询向量与正样本向量更加接近，同时降低查询向量与负样本向量的相似度。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">对比学习的目标</div><svg viewBox="0 0 340 220" width="100%">
    <defs>
      <marker id="arr29" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6 Z" fill="#16a34a"></path></marker>
      <marker id="neg29" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6 Z" fill="#dc2626"></path></marker>
    </defs>
    <circle cx="170" cy="106" r="17" fill="#2563eb"></circle>
    <text x="170" y="79" text-anchor="middle" font-size="11" fill="currentColor">查询 Query</text>
    <circle cx="65" cy="44" r="12" fill="#16a34a"></circle>
    <text x="65" y="22" text-anchor="middle" font-size="11" fill="currentColor">正样本</text>
    <path d="M78 52 L149 94" stroke="#16a34a" stroke-width="2" marker-end="url(#arr29)"></path>
    <text x="105" y="58" font-size="11" fill="#16a34a">拉近</text>
    <circle cx="265" cy="47" r="12" fill="#dc2626"></circle>
    <text x="265" y="25" text-anchor="middle" font-size="11" fill="currentColor">负样本</text>
    <path d="M187 94 L251 55" stroke="#dc2626" stroke-width="2" marker-end="url(#neg29)"></path>
    <text x="232" y="90" font-size="11" fill="#dc2626">推远</text>
    <circle cx="222" cy="169" r="12" fill="#d97706"></circle>
    <path d="M183 122 L211 155" stroke="#dc2626" stroke-width="2" marker-end="url(#neg29)"></path>
    <text x="222" y="195" text-anchor="middle" font-size="11" fill="currentColor">困难负样本</text>
  </svg><div class="d-caption">拉近和推远是对训练目标的直观描述。实际训练通过损失函数、反向传播和参数更新实现。</div></div>
```

### 5.3 损失函数如何发挥作用？

一种常见的对比学习目标可以简化表示为：

$$
L=-\log
\frac{e^{s(q,p)/\tau}}
{e^{s(q,p)/\tau}+\sum_j e^{s(q,n_j)/\tau}}
$$

其中：

| 符号 | 含义 |
|---|---|
| \(q\) | 查询向量 |
| \(p\) | 正样本向量 |
| \(n_j\) | 第 j 个负样本向量 |
| \(s\) | 相似度函数 |
| \(\tau\) | 温度参数 |
| \(L\) | 损失值 |

暂时不需要背诵公式，只需要理解：当模型给正样本分配更高的相似度，并给负样本分配更低的相似度时，损失通常会降低。

训练程序通过反向传播计算梯度，再由优化器更新模型参数。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">交互实验：理解对比学习损失</div><div class="d-caption">调整模型为不同样本计算出的相似度，观察损失值变化。</div><div class="d-row" style=""><span class="d-label">正样本相似度</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-weight:600;">0.70</span></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">0.7</span></div><input type="range" class="d-slider-input" min="-1" max="1" step="0.05" value="0.7" style="--fill:85.00%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">普通负样本相似度</span><div style="flex:1;min-width:4px"></div><p class="d-p">0.30</p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">0.3</span></div><input type="range" class="d-slider-input" min="-1" max="1" step="0.05" value="0.3" style="--fill:65.00%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">困难负样本相似度</span><div style="flex:1;min-width:4px"></div><p class="d-p">0.60</p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">0.6</span></div><input type="range" class="d-slider-input" min="-1" max="1" step="0.05" value="0.6" style="--fill:80.00%" data-sid="c3" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">温度参数</span><div style="flex:1;min-width:4px"></div><p class="d-p">0.20</p></div><div class="d-slider-wrap" data-slider="c4"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c4">0.2</span></div><input type="range" class="d-slider-input" min="0.05" max="1" step="0.05" value="0.2" style="--fill:15.79%" data-sid="c4" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">正样本</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">57.4%</span></div><div class="d-box d-bar" style="background:var(--d-track);height:13px;border-radius:4px;"><div class="d-box d-bar" style="background:#16a34a;width:57.40969929676945%;height:13px;border-radius:4px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">普通负样本</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">7.8%</span></div><div class="d-box d-bar" style="background:var(--d-track);height:13px;border-radius:4px;"><div class="d-box d-bar" style="background:#dc2626;width:7.76955791485706%;height:13px;border-radius:4px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">困难负样本</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">34.8%</span></div><div class="d-box d-bar" style="background:var(--d-track);height:13px;border-radius:4px;"><div class="d-box d-bar" style="background:#d97706;width:34.82074278837349%;height:13px;border-radius:4px;"></div></div></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">对比学习损失</div>
      <div class="d-title" style="font-size:1.55em">0.5550</div>
    </div><div class="d-grid-item">
      <div class="d-caption">正样本 Softmax 权重</div>
      <div class="d-title" style="font-size:1.55em">57.4%</div>
    </div></div><button class="d-btn d-btn-outline d-btn-block" type="button"  data-bsid="b5">重置实验</button><div class="d-caption">Softmax 权重是此训练目标中的相对权重，不代表文档实际正确的概率。</div></div>
```

你可以尝试提高正样本相似度，再降低困难负样本相似度，观察损失如何变化。

通过这个实验，你应该能够理解：Embedding 的语义能力并不是人为赋予的，而是由训练数据、模型结构和优化目标共同塑造的。

---

## 六、Embedding 模型与 LLM 有什么区别？

虽然两者都可以采用 Transformer 架构，但它们的主要任务不同。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>Embedding 模型</strong>
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">输入文本</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-center" style="background:#2563eb15;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">语义编码</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-row" style="gap:calc(var(--d-unit)*1);">
        <div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.3);height:28px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.7);height:28px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.4);height:28px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.9);height:28px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.2);height:28px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:rgba(37,99,235,0.6);height:28px;border-radius:4px;flex:1 1 0%;"></div>
      </div>
      <div class="d-caption">输出数值向量</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>生成式 LLM</strong>
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">输入文本</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-center" style="background:#9333ea15;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">生成 Token</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">请提交设备维修工单。</span></div>
      <div class="d-caption">输出生成内容</div>
    </div>
  </div></div>
```

| 对比维度 | Embedding 模型 | 生成式 LLM |
|---|---|---|
| 主要任务 | 表示输入信息 | 生成内容 |
| 典型输出 | 固定维度向量 | Token 序列 |
| 训练目标 | 语义表示、检索等 | 下一 Token 预测等 |
| 常见应用 | 搜索、推荐、聚类 | 问答、写作、推理 |
| 能否直接回答问题 | 通常不能 | 可以生成答案 |
| 能否保证事实正确 | 不能 | 不能 |

在 RAG 系统中，Embedding 模型负责辅助寻找相关资料，LLM 负责结合资料组织答案。

这两种模型是协作关系，而不是替代关系。

## 七、企业案例：内部 IT 知识库助手

继续使用上一课的企业 IT 工作助手场景。

企业希望员工不需要记住具体文档名称，只需要描述自己遇到的问题，就能找到相关资料。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">企业知识库的两个处理阶段</div><div class="d-caption">阶段一：离线建立索引</div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">企业内部文档</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">文本清洗与分块</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#2563eb12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">Embedding 模型</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#16a34a12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><span class="d-icon" style="font-size:1.5em;">🗄️</span><p class="d-p"><strong>向量索引</strong></p><div class="d-caption">向量 + 文档ID + 权限元数据</div></div><hr class="d-divider"/><div class="d-caption">阶段二：在线查询</div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">员工提出问题</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#2563eb12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">兼容的 Embedding 编码</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">授权范围内的向量检索</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#9333ea12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">LLM 根据检索资料生成回答</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">回答员工问题并附资料来源</p></div></div>
```

在这个系统中，Agent 可以负责理解任务、选择检索工具、组织结果以及判断是否需要进一步查询。

但是 Agent 不应该绕过文档访问权限、擅自修改企业制度、将检索分数当成事实正确率，或者在没有找到依据时编造公司政策。

尤其要注意：**向量检索并不是一种权限控制机制。** 企业系统仍然需要独立的身份认证和文档授权机制。

---

## 八、动手实践：实现最小语义检索系统

今天先不引入向量数据库，也不使用 Agent 框架。

我们将通过一个可解释的 Mock Embedding 模型，理解整个检索过程。后续只需要替换模型实现，就可以逐步接入真实 Embedding 模型。

### 8.1 环境要求

Python 3.11 或以上版本，仅使用 Python 标准库，无需安装第三方依赖，无需 API Key，也无需网络连接。

创建文件：

```text
day29/
├── embedding_demo.py
└── test_embedding.py
```

### 8.2 实现 Embedding 与检索模块

文件：`embedding_demo.py`

```python
import math
from typing import Protocol

class EmbeddingModel(Protocol):

    def encode(self, text: str) -> list[float]:
        ...

class MockEmbedding:

    # 人工定义的语义特征
    FEATURES = [
        ("电脑", "笔记本", "设备", "计算机"),
        ("维修", "坏了", "故障", "损坏"),
        ("休假", "年假", "请假"),
        ("VPN", "远程", "内网"),
        ("报销", "差旅", "发票"),
        ("采购", "购买", "购置"),
    ]

    def encode(self, text: str) -> list[float]:
        text = text.upper()

        vector = [
            float(any(
                word.upper() in text
                for word in group
            ))
            for group in self.FEATURES
        ]

        return vector

def cosine(a: list[float], b: list[float]) -> float:

    if len(a) != len(b):
        raise ValueError("向量维度不一致")

    norm_a = math.sqrt(sum(x*x for x in a))
    norm_b = math.sqrt(sum(x*x for x in b))

    if norm_a == 0 or norm_b == 0:
        return 0.0

    dot = sum(x*y for x, y in zip(a, b))

    return dot / (norm_a * norm_b)

DOCUMENTS = [
    ("DOC-001", "办公设备维修申请流程"),
    ("DOC-002", "员工年度休假管理制度"),
    ("DOC-003", "企业VPN远程连接配置指南"),
    ("DOC-004", "差旅费用报销规范"),
    ("DOC-005", "办公电脑采购申请流程"),
]

class VectorSearch:

    def __init__(
        self,
        model: EmbeddingModel,
        documents: list[tuple[str, str]]
    ):
        self.model = model

        self.index = [
            (doc_id, text, model.encode(text))
            for doc_id, text in documents
        ]

    def search(
        self,
        query: str,
        top_k: int = 3
    ) -> list[dict]:

        if top_k <= 0:
            raise ValueError("top_k必须大于0")

        query_vector = self.model.encode(query)

        if not any(query_vector):
            return []

        results = []

        for doc_id, text, vector in self.index:
            score = cosine(query_vector, vector)

            if score > 0:
                results.append({
                    "id": doc_id,
                    "text": text,
                    "score": score
                })

        results.sort(
            key=lambda x: x["score"],
            reverse=True
        )

        return results[:top_k]

if __name__ == "__main__":

    model = MockEmbedding()
    search = VectorSearch(model, DOCUMENTS)

    query = "我的笔记本电脑坏了怎么办"

    print("查询:", query)
    print("查询向量:", model.encode(query))

    for item in search.search(query):
        print(
            item["id"],
            item["text"],
            round(item["score"], 4)
        )
```

运行：

```bash
python3 embedding_demo.py
```

根据代码逻辑，预期输出：

```text
查询: 我的笔记本电脑坏了怎么办
查询向量: [1.0, 1.0, 0.0, 0.0, 0.0, 0.0]
DOC-001 办公设备维修申请流程 1.0
DOC-005 办公电脑采购申请流程 0.5
```

注意，这里的 MockEmbedding 实际上是一个基于人工词典的特征编码器，并不是真正经过神经网络训练的 Embedding 模型。

它只能用于理解检索流程和验证程序逻辑，不能代表真实模型的语义理解能力。

### 8.3 交互实验：亲自体验向量检索

下面的实验复现了上面 Python 代码的主要逻辑。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">企业知识库语义检索实验室</div><span class="d-label">输入你的问题</span><input class="d-field d-input" type="text" data-sid="c1" value="我的笔记本电脑坏了怎么办" placeholder="输入员工遇到的问题"/><div class="d-row" style="flex-wrap:wrap;gap:calc(var(--d-unit)*1);"><button class="d-btn d-btn-outline" type="button"  data-bsid="b2">电脑坏了</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b3">我想请假</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b4">VPN连不上</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b5">差旅报销</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b6">购买电脑</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b7">天气怎么样</button></div><div class="d-box" style=""><div class="d-caption">查询文本的六维特征向量</div><div class="d-grid" style="grid-template-columns:repeat(6,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item">
          <div class="d-box d-center" style="background:#2563eb25;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <div class="d-caption">设备</div>
            <div class="d-title" style="font-size:1.14em">1</div>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:#2563eb25;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <div class="d-caption">维修</div>
            <div class="d-title" style="font-size:1.14em">1</div>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <div class="d-caption">休假</div>
            <div class="d-title" style="font-size:1.14em">0</div>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <div class="d-caption">网络</div>
            <div class="d-title" style="font-size:1.14em">0</div>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <div class="d-caption">报销</div>
            <div class="d-title" style="font-size:1.14em">0</div>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <div class="d-caption">采购</div>
            <div class="d-title" style="font-size:1.14em">0</div>
          </div>
        </div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><p class="d-p"><strong>检索结果</strong></p><div style="flex:1;min-width:4px"></div><select class="d-select" data-sid="c8" data-size="sm"><option value="1">Top 1</option><option value="3" selected>Top 3</option><option value="5">Top 5</option></select></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">#1 · DOC-001</div><p class="d-p"><strong>办公设备维修申请流程</strong></p></div><div class="d-title" style="font-size:1.14em">1.000</div></div><div class="d-box d-bar" style="background:var(--d-track);height:10px;border-radius:4px;"><div class="d-box d-bar" style="background:#16a34a;width:99.99999999999997%;height:10px;border-radius:4px;"></div></div><div class="d-caption">文档向量：[1, 1, 0, 0, 0, 0]</div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">#2 · DOC-005</div><p class="d-p"><strong>办公电脑采购申请流程</strong></p></div><div class="d-title" style="font-size:1.14em">0.500</div></div><div class="d-box d-bar" style="background:var(--d-track);height:10px;border-radius:4px;"><div class="d-box d-bar" style="background:#64748b;width:49.999999999999986%;height:10px;border-radius:4px;"></div></div><div class="d-caption">文档向量：[1, 0, 0, 0, 0, 1]</div></div><div class="d-caption">本实验使用人工定义的六维特征与余弦相似度，不调用真实模型。相似度不是正确率。</div></div>
```

建议你输入“我的机器不能开机了”。

你会发现，即使人类能够理解这个问题，当前模型也可能无法返回正确文档。

原因在于我们的人工特征词典中没有包含“机器”和“不能开机”。

这恰好说明了为什么真实 Embedding 模型需要从大量数据中学习语言表示，而不是依赖程序员不断维护同义词列表。

### 8.4 编写自动化测试

文件：`test_embedding.py`

```python
import unittest

from embedding_demo import (
    MockEmbedding,
    VectorSearch,
    DOCUMENTS,
    cosine
)

class EmbeddingTest(unittest.TestCase):

    def setUp(self):
        self.model = MockEmbedding()
        self.search = VectorSearch(
            self.model,
            DOCUMENTS
        )

    def test_vector_dimension(self):
        vector = self.model.encode("电脑坏了")
        self.assertEqual(len(vector), 6)

    def test_same_vector(self):
        self.assertAlmostEqual(
            cosine([1, 1], [1, 1]),
            1.0
        )

    def test_unrelated_vector(self):
        self.assertEqual(
            cosine([1, 0], [0, 1]),
            0.0
        )

    def test_zero_vector(self):
        self.assertEqual(
            cosine([0, 0], [1, 1]),
            0.0
        )

    def test_repair_search(self):
        results = self.search.search(
            "笔记本电脑坏了"
        )

        self.assertEqual(
            results[0]["id"],
            "DOC-001"
        )

    def test_unknown_query(self):
        self.assertEqual(
            self.search.search("今天的天气"),
            []
        )

    def test_dimension_mismatch(self):
        with self.assertRaises(ValueError):
            cosine([1, 2], [1, 2, 3])

    def test_top_k(self):
        results = self.search.search(
            "电脑坏了",
            top_k=1
        )
        self.assertEqual(len(results), 1)

if __name__ == "__main__":
    unittest.main()
```

执行：

```bash
python3 -m unittest -v
```

预期结果：

```text
Ran 8 tests

OK
```

以上是根据源码逻辑给出的预期结果，本次未实际执行这八项测试，不将其标记为测试通过。

---

## 九、如何选择真实的 Embedding 模型？

未来开发企业知识库时，不能仅凭模型向量维度或参数量选择模型。

| 评估维度 | 需要考虑的问题 |
|---|---|
| 中文能力 | 能否理解中文业务术语和口语表达 |
| 检索质量 | 能否将正确文档排在前面 |
| 输入长度 | 能处理多长的文档片段 |
| 向量维度 | 对存储和检索资源有什么影响 |
| 推理速度 | 是否满足在线查询延迟要求 |
| 部署方式 | 云端 API 还是企业本地部署 |
| 数据安全 | 企业文档是否允许发送给外部服务 |
| 模型许可 | 是否允许预期的商业使用方式 |
| 版本管理 | 模型升级后是否需要重建索引 |

可以进一步研究的模型和工具包括：

| 模型或工具 | 类型 |
|---|---|
| [BGE / FlagEmbedding](https://github.com/FlagOpen/FlagEmbedding) | Embedding 与检索模型生态 |
| [Sentence Transformers](https://www.sbert.net/) | 文本向量模型开发工具 |
| [E5](https://github.com/microsoft/unilm/tree/master/e5) | 文本 Embedding 模型系列 |
| [OpenAI Embeddings](https://platform.openai.com/docs/guides/embeddings) | 云端 Embedding API |
| [MTEB](https://github.com/embeddings-benchmark/mteb) | Embedding 评测体系 |

这些是学习和研究入口，不是截至今日的模型性能排行榜。本次未在线核查其最新版本，因此不提供未经验证的版本号、价格或排名。

### 9.1 向量维度越高越好吗？

不一定。

向量维度越高，理论上可以容纳更多表示信息，但并不保证模型在特定业务任务中的检索效果更好。

与此同时，更高维度也意味着更多存储空间和计算开销。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">企业向量存储成本计算器</div><span class="d-label">文档片段数量</span><input class="d-field d-input" type="number" data-sid="c1" value="1000000" placeholder=""/><span class="d-label">向量维度</span><div class="d-radiogroup" data-rgid="c2" data-value="768" style="display:flex;flex-direction:row;gap:8px;flex-wrap:wrap;"><label class="d-choice d-radio" data-rval="384"><span class="d-radio-dot"></span><span>384</span></label><label class="d-choice d-radio" data-rval="768"><span class="d-radio-dot"></span><span>768</span></label><label class="d-choice d-radio" data-rval="1536"><span class="d-radio-dot"></span><span>1536</span></label><label class="d-choice d-radio" data-rval="3072"><span class="d-radio-dot"></span><span>3072</span></label></div><span class="d-label">数值精度</span><div class="d-radiogroup" data-rgid="c3" data-value="4" style="display:flex;flex-direction:row;gap:8px;flex-wrap:wrap;"><label class="d-choice d-radio" data-rval="4"><span class="d-radio-dot"></span><span>Float32</span></label><label class="d-choice d-radio" data-rval="2"><span class="d-radio-dot"></span><span>Float16</span></label><label class="d-choice d-radio" data-rval="1"><span class="d-radio-dot"></span><span>Int8</span></label></div><hr class="d-divider"/><div class="d-caption">原始向量数据占用空间</div><div class="d-title" style="font-size:1.55em">2.86 GiB</div><span style="font-size:.86em;">3.072 GB · 每条向量 3072 字节</span><div class="d-row" style="align-items:center;"><div class="d-caption">384维</div><div class="d-box d-col d-bar" style="background:var(--d-track);height:13px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#64748b;width:12.5%;height:13px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">1.43 GiB</span></div><div class="d-row" style="align-items:center;"><div class="d-caption">768维</div><div class="d-box d-col d-bar" style="background:var(--d-track);height:13px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#16a34a;width:25%;height:13px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">2.86 GiB</span></div><div class="d-row" style="align-items:center;"><div class="d-caption">1536维</div><div class="d-box d-col d-bar" style="background:var(--d-track);height:13px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#64748b;width:50%;height:13px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">5.72 GiB</span></div><div class="d-row" style="align-items:center;"><div class="d-caption">3072维</div><div class="d-box d-col d-bar" style="background:var(--d-track);height:13px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#64748b;width:100%;height:13px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">11.44 GiB</span></div><div class="d-caption">仅计算原始向量大小，不包含索引、元数据、数据库开销、副本和量化辅助数据。</div></div>
```

这也是为什么企业级 Agent 开发不仅需要了解 AI 原理，还需要掌握传统软件工程、存储系统和性能优化知识。

## 十、Embedding 的常见失败场景

Embedding 并不是万能的。

| 失败场景 | 示例 | 改进方向 |
|---|---|---|
| 精确编号查询 | 工单1001与工单1002 | 精确匹配、元数据过滤 |
| 否定语义 | 允许报销与不允许报销 | 重排序、规则校验 |
| 专业术语 | 企业内部自定义缩写 | 领域数据、混合检索 |
| 超长文本 | 一整本员工手册 | 文档分块 |
| 多条件查询 | 去年上海部门的报销记录 | SQL与结构化过滤 |
| 模型版本不一致 | 新模型查询旧模型向量 | 版本管理、重新编码 |
| 权限泄露 | 检索到其他部门机密 | 文档级访问控制 |

特别是模型版本不一致的问题。

假设我们使用模型 A 为100万条文档生成了向量，后来将在线查询模型切换成模型 B。

即使两个模型输出的向量都是768维，也不能因此认定它们处于相同的语义空间。

除非模型明确保证兼容，否则通常需要使用新模型重新生成文档向量，并进行检索质量评测后再切换索引。

生产环境可以考虑保留新旧索引，在验证新索引后进行灰度切换，同时保留回滚能力。

---

## 十一、今日知识结构图

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:#2563eb15;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Embedding</div><div class="d-caption">将对象映射为数值向量表示</div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style=""><div class="d-box d-bar" style="background:#2563eb;width:4px;height:20px;border-radius:999px;"></div><p class="d-p"><strong>表示方法</strong></p></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item"><div class="d-box d-center" style="background:#2563eb10;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">One-hot</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:#2563eb10;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">静态词向量</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:#2563eb10;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">上下文向量</span></div></div></div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style=""><div class="d-box d-bar" style="background:#9333ea;width:4px;height:20px;border-radius:999px;"></div><p class="d-p"><strong>模型原理</strong></p></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item"><div class="d-box d-center" style="background:#9333ea10;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Tokenizer</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:#9333ea10;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Transformer</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:#9333ea10;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Pooling</span></div></div></div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style=""><div class="d-box d-bar" style="background:#d97706;width:4px;height:20px;border-radius:999px;"></div><p class="d-p"><strong>训练机制</strong></p></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item"><div class="d-box d-center" style="background:#d9770610;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">正负样本</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:#d9770610;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">对比学习</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:#d9770610;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">损失函数</span></div></div></div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style=""><div class="d-box d-bar" style="background:#16a34a;width:4px;height:20px;border-radius:999px;"></div><p class="d-p"><strong>企业应用</strong></p></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item"><div class="d-box d-center" style="background:#16a34a10;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">语义检索</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:#16a34a10;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">RAG</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:#16a34a10;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Agent记忆</span></div></div></div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style=""><div class="d-box d-bar" style="background:#64748b;width:4px;height:20px;border-radius:999px;"></div><p class="d-p"><strong>工程约束</strong></p></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item"><div class="d-box d-center" style="background:#64748b10;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">权限控制</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:#64748b10;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">版本管理</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:#64748b10;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">成本评测</span></div></div></div></div></div>
```

今天最重要的认知是：Embedding 模型不是把文本简单地翻译成数字，而是学习一种适合特定任务的数值表示方式。

## 十二、课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第29课作业验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/7</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：完成基础程序**
      <div class="d-caption">运行 embedding_demo.py，维修文档排名第一。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行自动化测试**
      <div class="d-caption">8项测试全部通过，保留测试日志。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：扩充知识库**
      <div class="d-caption">新增至少5篇企业文档和2组人工语义特征。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：构造检索评测集**
      <div class="d-caption">至少10条查询，记录期望文档、实际Top1结果及错误原因。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：分析困难负样本**
      <div class="d-caption">构造至少2组主题相似但不能解决相同问题的文档。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：接入真实Embedding模型**
      <div class="d-caption">使用相同评测集比较真实模型与Mock模型，记录Top1命中率。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c7" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：计算存储成本**
      <div class="d-caption">计算100万条384维、768维和1536维Float32向量的存储空间。</div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-copy-text="第29课作业记录
- [ ] 完成基础程序：运行 embedding_demo.py，维修文档排名第一。
- [ ] 运行自动化测试：8项测试全部通过，保留测试日志。
- [ ] 扩充知识库：新增至少5篇企业文档和2组人工语义特征。
- [ ] 构造检索评测集：至少10条查询，记录期望文档、实际Top1结果及错误原因。
- [ ] 分析困难负样本：构造至少2组主题相似但不能解决相同问题的文档。
- [ ] 接入真实Embedding模型：使用相同评测集比较真实模型与Mock模型，记录Top1命中率。
- [ ] 计算存储成本：计算100万条384维、768维和1536维Float32向量的存储空间。">复制作业记录</button></div>
```

其中，构造检索评测集非常重要。

不要只测试几个成功的例子，就认为模型已经满足企业业务要求。后续第10周我们还会系统学习如何建立评测数据集和回归评测流水线。

## 十三、课后自测

提交自测

## 十四、参考论文与学习资料

以下资料用于追溯本课涉及的核心技术原理。

| 资料 | 年份 | 学习重点 |
|---|---|---|
| [Efficient Estimation of Word Representations in Vector Space](https://arxiv.org/abs/1301.3781) | 2013 | Word2Vec |
| [GloVe: Global Vectors for Word Representation](https://aclanthology.org/D14-1162/) | 2014 | 全局共现统计 |
| [Attention Is All You Need](https://arxiv.org/abs/1706.03762) | 2017 | Transformer |
| [BERT](https://arxiv.org/abs/1810.04805) | 2018 | 上下文相关表示 |
| [Sentence-BERT](https://arxiv.org/abs/1908.10084) | 2019 | 句子级向量表示 |
| [Text Embeddings by Weakly-Supervised Contrastive Pre-training](https://arxiv.org/abs/2212.03533) | 2022 | E5与对比学习 |
| [MTEB: Massive Text Embedding Benchmark](https://arxiv.org/abs/2210.07316) | 2022 | 向量模型评测 |

本课依据上述经典技术原理组织讲解，未在本次运行中逐篇在线复核论文全文。实践部分刻意采用稳定的 Python 标准库，不依赖未经核实的第三方 SDK 接口。

## 参考答案

| 题号 | 答案 | 知识点 |
|---|---|---|
| 1 | B | One-hot 表示的局限性 |
| 2 | C | Pooling 与文本表示 |
| 3 | A | 对比学习训练目标 |
| 4 | D | 向量空间兼容性 |
| 5 | B | 企业数据访问控制 |
