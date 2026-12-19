---
lesson: 3
week: 1
day: 3
title: "Token、Tokenizer 与上下文窗口"
license: CC-BY-NC-SA-4.0
---
# 第 03 课：Token、Tokenizer 与上下文窗口
```widget
<div class="d-row" style="align-items:center;"><span class="d-badge">W1 · Day 3</span><div class="d-caption">2026 年 12 月 12 日 · 大模型基础篇</div></div>
```

```widget
<div class="d-row" style="align-items:center;justify-content:between;"><div class="d-caption">课程推送进度（非学习完成进度）</div><p class="d-p"><strong>3 / 84</strong></p></div>
```

```widget
<div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">预计学习时间</div>
      <strong>75 分钟</strong>
    </div><div class="d-grid-item">
      <div class="d-caption">实践语言</div>
      <strong>Python 3.11+</strong>
    </div><div class="d-grid-item">
      <div class="d-caption">API 费用</div>
      <strong>0 元</strong>
    </div></div>
```

上一节课，我们从零实现了一个 Bigram 语言模型，理解了大语言模型如何通过预测下一个 Token 生成文本。

但是，我们在上一课中留下了一个问题：模型究竟是如何将人类使用的文字转换成自己能够处理的数据的？

今天就来解决这个问题。这节课的知识也是未来开发模型网关、上下文管理、RAG、Agent Memory 和成本控制的基础。

---

## 一、学习目标

- 理解字符、字节、Token、Token ID、Tokenizer 和 Embedding 之间的关系。
- 掌握 BPE 分词算法的基本原理，能够独立实现一个简化的字节级 Tokenizer。
- 理解上下文窗口的资源限制，实现企业 Agent 的 Token 预算管理模块。

建议理论学习 30 分钟，代码实践 30 分钟，作业与自测 15 分钟。

## 二、为什么大模型需要 Token？

### 2.1 计算机能处理字符串，为什么大模型不能直接使用字符串？

作为软件开发者，你应该非常熟悉这样的代码：

```python
text = "请帮我重置密码"
```

但对于神经网络而言，其内部主要执行的是矩阵乘法、向量运算、非线性变换等数学计算。

字符串需要经过编码和向量化，才能参与这些计算。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 390" width="100%">

      <rect x="25" y="5" width="290" height="57" rx="9" fill="#64748b" fill-opacity=".08" stroke="#64748b"></rect>
      <text x="170" y="26" text-anchor="middle" font-size="14" font-weight="bold" fill="#64748b">原始文本</text>
      <text x="170" y="46" text-anchor="middle" font-size="12" fill="currentColor">请帮我重置密码</text>

      <rect x="25" y="81" width="290" height="57" rx="9" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="170" y="102" text-anchor="middle" font-size="14" font-weight="bold" fill="#2563eb">Tokenizer 分词</text>
      <text x="170" y="122" text-anchor="middle" font-size="12" fill="currentColor">请 | 帮我 | 重置 | 密码</text>

      <rect x="25" y="157" width="290" height="57" rx="9" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
      <text x="170" y="178" text-anchor="middle" font-size="14" font-weight="bold" fill="#7c3aed">Token ID 序列</text>
      <text x="170" y="198" text-anchor="middle" font-size="12" fill="currentColor">[105, 206, 307, 408]</text>

      <rect x="25" y="233" width="290" height="57" rx="9" fill="#0d9488" fill-opacity=".08" stroke="#0d9488"></rect>
      <text x="170" y="254" text-anchor="middle" font-size="14" font-weight="bold" fill="#0d9488">Embedding 向量</text>
      <text x="170" y="274" text-anchor="middle" font-size="12" fill="currentColor">每个 ID 映射为一个向量</text>

      <rect x="25" y="309" width="290" height="57" rx="9" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
      <text x="170" y="330" text-anchor="middle" font-size="14" font-weight="bold" fill="#d97706">Transformer</text>
      <text x="170" y="350" text-anchor="middle" font-size="12" fill="currentColor">注意力机制与神经网络计算</text>

      <path d="M170 62 V81 M165 76 L170 81 L175 76" fill="none" stroke="#94a3b8" stroke-width="1.5"></path>

      <path d="M170 138 V157 M165 152 L170 157 L175 152" fill="none" stroke="#94a3b8" stroke-width="1.5"></path>

      <path d="M170 214 V233 M165 228 L170 233 L175 228" fill="none" stroke="#94a3b8" stroke-width="1.5"></path>

      <path d="M170 290 V309 M165 304 L170 309 L175 304" fill="none" stroke="#94a3b8" stroke-width="1.5"></path>

    <text x="170" y="383" font-size="10" text-anchor="middle" fill="currentColor">分词结果及 ID 均为教学模拟</text>
  </svg><div class="d-caption">图 2-1：文本进入大语言模型之前的转换过程。</div></div>
```

这里有几个非常容易混淆的概念。

| 概念 | 含义 | 示例 |
|---|---|---|
| Character | 字符 | 密 |
| Byte | 字节 | UTF-8 编码中的一个字节 |
| Token | 分词后的基本处理单元 | 密码 |
| Token ID | Token 在词表中的编号 | 408 |
| Tokenizer | 文本与 Token ID 之间的转换器 | BPE Tokenizer |
| Vocabulary | 模型使用的 Token 词表 | Token 与 ID 的映射 |
| Embedding | Token 对应的向量表示 | [0.12, -0.35, …] |

注意：Token ID 只是索引编号，并不直接表达语义。

例如，Token ID 为 100 和 101 的两个 Token，不一定比 ID 为 100 和 9000 的两个 Token 在语义上更接近。

### 2.2 Token、字符和字节有什么区别？

以 Python 中的字符串为例：

```python
text = "你好AI"

print(len(text))
print(len(text.encode("utf-8")))
```

输出：

```text
4
8
```

原因是：

- 「你」占 3 个 UTF-8 字节。
- 「好」占 3 个 UTF-8 字节。
- A 和 I 分别占 1 个字节。

但是，这段文字到底占用多少 Token？

答案取决于具体的 Tokenizer。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>同一段文本的三种表示方式</strong></p><div class="d-caption">原始文本：你好AI</div><span style="font-size:.86em;font-weight:600;">Unicode 字符 · 4 个</span><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">你</p></div><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">好</p></div><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">A</p></div><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">I</p></div></div><span style="font-size:.86em;font-weight:600;">UTF-8 字节 · 8 个</span><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-col d-center" style="background:#2563eb20;border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">E4</span></div><div class="d-box d-col d-center" style="background:#2563eb20;border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">BD</span></div><div class="d-box d-col d-center" style="background:#2563eb20;border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">A0</span></div><div class="d-box d-col d-center" style="background:#0d948820;border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">E5</span></div><div class="d-box d-col d-center" style="background:#0d948820;border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">A5</span></div><div class="d-box d-col d-center" style="background:#0d948820;border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">BD</span></div><div class="d-box d-col d-center" style="background:#d9770620;border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">41</span></div><div class="d-box d-col d-center" style="background:#d9770620;border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">49</span></div></div><span style="font-size:.86em;font-weight:600;">一种可能的 Token 切分 · 2 个</span><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-col d-center" style="background:#2563eb20;border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">你好</p></div><div class="d-box d-col d-center" style="background:#0d948820;border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">AI</p></div></div><div class="d-caption">最后一行为假设的分词结果，不代表某个真实模型的实测数据。</div></div>
```

因此，以下三个等式都不能普遍成立：

```text
1 个汉字 = 1 个 Token
1 个英文单词 = 1 个 Token
1 个 Token = 4 个字符
```

Token 数量与语言、训练语料、词表设计、分词算法以及模型使用的编码方式有关。

OpenAI 的开源 Tokenizer 项目 tiktoken 就采用了 BPE 编码，并支持将文本转换为 Token ID 序列。

---

## 三、为什么不直接按字或者单词分词？

在现代分词算法出现之前，有两种比较直观的方案。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>三种分词方案对比</strong></p><div class="d-caption">示例文本：unhappiness</div><span style="font-size:.86em;font-weight:600;">方案 A：单词级分词</span><div class="d-row" style=""><div class="d-box d-border" style="background:#2563eb18;border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">unhappiness</p></div></div><div class="d-caption">序列短，但需要处理大量不同单词。</div><hr class="d-divider"/><span style="font-size:.86em;font-weight:600;">方案 B：字符级分词</span><div class="d-row" style="flex-wrap:wrap;gap:calc(var(--d-unit)*1);"><div class="d-box d-border" style="border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">u</p></div><div class="d-box d-border" style="border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">n</p></div><div class="d-box d-border" style="border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">h</p></div><div class="d-box d-border" style="border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">a</p></div><div class="d-box d-border" style="border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">p</p></div><div class="d-box d-border" style="border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">p</p></div><div class="d-box d-border" style="border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">i</p></div><div class="d-box d-border" style="border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">n</p></div><div class="d-box d-border" style="border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">e</p></div><div class="d-box d-border" style="border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">s</p></div><div class="d-box d-border" style="border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">s</p></div></div><div class="d-caption">基础词表较小，但输入序列变长。</div><hr class="d-divider"/><span style="font-size:.86em;font-weight:600;">方案 C：子词级分词</span><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-border" style="background:#0d948820;border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">un</p></div><div class="d-box d-border" style="background:#0d948820;border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">happi</p></div><div class="d-box d-border" style="background:#0d948820;border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">ness</p></div></div><div class="d-caption">在词表规模和序列长度之间寻找平衡。此切分为示意。</div></div>
```

| 分词方式 | 优点 | 缺点 |
|---|---|---|
| 单词级 | 序列相对较短 | 生僻词、未知词处理困难 |
| 字符级 | 基础词表相对较小 | 序列长，计算负担增加 |
| 子词级 | 兼顾常见词与生僻词 | 需要训练词表及分词规则 |
| 字节级 BPE | 可处理任意有效 UTF-8 文本 | 不同语言的编码效率可能不同 |

现代 Tokenizer 往往采用数据驱动的子词切分方法。常见算法包括 BPE、WordPiece 和 Unigram。

它们的共同目的不是按照人类语法完美分词，而是为模型构造一套实用的文本表示方式。

---

## 四、BPE 分词算法详解

### 4.1 BPE 是什么？

BPE 的全称是 Byte Pair Encoding，最初来自数据压缩领域，后来被应用于自然语言处理中的子词分词。

它的核心思想是：

**不断合并训练语料中频繁相邻出现的符号，形成新的 Token。**

BPE 包含两个相互独立的阶段：

- 训练阶段：学习词表和合并规则。
- 编码阶段：使用已经学好的规则处理新文本。

### 4.2 手动推演一次 BPE 训练

假设我们有以下训练语料：

| 单词 | 出现次数 |
|---|---|
| low | 5 |
| lower | 2 |
| new | 3 |

初始状态下，将单词拆成字符：

```text
l o w       × 5
l o w e r   × 2
n e w       × 3
```

统计所有相邻字符组合。

```chart
{"chartType":"bar","xKey":"pair","series":[{"dataKey":"count","label":"出现次数","axisLabel":"次"}],"data":[{"pair":"l + o","count":7},{"pair":"o + w","count":7},{"pair":"n + e","count":3},{"pair":"e + w","count":3},{"pair":"w + e","count":2},{"pair":"e + r","count":2}]}
```

出现次数最多的是 `l + o` 和 `o + w`，均为 7 次。假设我们使用固定的字典序规则处理并列情况，那么先合并 `l + o`。

```widget
<div class="d-row" style="align-items:center;justify-content:between;"><p class="d-p"><strong>BPE 训练过程模拟器</strong></p><div class="d-caption"> / 4 次合并</div></div>
```

```widget
<div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">已经学习的合并规则（按优先级排序）</div></div>
```

```widget
<div class="d-row" style=""><button class="d-btn d-btn-outline" type="button"  data-bsid="b1">上一步</button><button class="d-btn d-btn-block" type="button"  data-bsid="b2"></button></div>
```

经过四次合并，我们得到四条新的合并规则。

初始词表仍然保留原有字符，新的合并结果则作为额外 Token 加入词表。

这种通过反复统计相邻符号、学习合并规则的机制，是 BPE 的核心。

### 4.3 BPE 如何处理从未见过的单词？

假设模型训练时没有出现过 `lowest`。

编码时，不需要重新训练 Tokenizer，而是应用已经学到的合并规则。

```text
l o w e s t

应用 l + o → lo
lo w e s t

应用 lo + w → low
low e s t
```

最终得到：

```text
[low] [e] [s] [t]
```

这个字符级教学例子假设 `s` 和 `t` 已经存在于基础词表。对于后面要实现的字节级 BPE，则可以回退到 256 个基础字节，不需要这个假设。

### 4.4 为什么合并规则的顺序很重要？

假设存在以下规则：

```text
规则 1：a + b → ab
规则 2：b + c → bc
规则 3：ab + c → abc
```

对于 `abc`，如果按照学习到的优先级执行：

```text
a b c → ab c → abc
```

如果错误地先执行规则 2：

```text
a b c → a bc
```

就可能得到不同的 Token 序列。

因此，BPE 编码并不是简单地寻找最长字符串，而是按照学习到的合并优先级处理相邻符号。

### 4.5 现代字节级 BPE 有什么改进？

字符级 BPE 如果遇到基础词表中不存在的字符，仍可能出现未知字符问题。

字节级 BPE 则从 0～255 的全部字节值开始构建词表。

任何有效 UTF-8 文本都可以表示为字节序列，因此即使遇到训练时没有见过的汉字或 Emoji，也可以回退到基础字节进行编码。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 290" width="100%">
    <rect x="20" y="5" width="300" height="43" rx="8" fill="#64748b" fill-opacity=".08" stroke="#64748b"></rect>
    <text x="170" y="31" font-size="14" text-anchor="middle" fill="currentColor">原始文本：你好</text>
    <path d="M170 48 V69" stroke="#64748b"></path>
    <text x="183" y="63" font-size="10" fill="currentColor">UTF-8</text>

      <rect x="9" y="70" width="48" height="35" rx="5" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="33" y="92" text-anchor="middle" font-size="12" fill="currentColor">E4</text>

      <rect x="64" y="70" width="48" height="35" rx="5" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="88" y="92" text-anchor="middle" font-size="12" fill="currentColor">BD</text>

      <rect x="119" y="70" width="48" height="35" rx="5" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="143" y="92" text-anchor="middle" font-size="12" fill="currentColor">A0</text>

      <rect x="174" y="70" width="48" height="35" rx="5" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="198" y="92" text-anchor="middle" font-size="12" fill="currentColor">E5</text>

      <rect x="229" y="70" width="48" height="35" rx="5" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="253" y="92" text-anchor="middle" font-size="12" fill="currentColor">A5</text>

      <rect x="284" y="70" width="48" height="35" rx="5" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="308" y="92" text-anchor="middle" font-size="12" fill="currentColor">BD</text>

    <path d="M170 105 V145" stroke="#64748b"></path>
    <text x="181" y="129" font-size="10" fill="currentColor">应用合并规则</text>
    <rect x="10" y="146" width="155" height="40" rx="7" fill="#0d9488" fill-opacity=".1" stroke="#0d9488"></rect>
    <rect x="175" y="146" width="155" height="40" rx="7" fill="#0d9488" fill-opacity=".1" stroke="#0d9488"></rect>
    <text x="87" y="171" text-anchor="middle" font-size="13" fill="currentColor">E4 BD A0</text>
    <text x="252" y="171" text-anchor="middle" font-size="13" fill="currentColor">E5 A5 BD</text>
    <path d="M87 186 V215 M252 186 V215" stroke="#64748b"></path>
    <rect x="10" y="215" width="155" height="40" rx="7" fill="#7c3aed" fill-opacity=".1" stroke="#7c3aed"></rect>
    <rect x="175" y="215" width="155" height="40" rx="7" fill="#7c3aed" fill-opacity=".1" stroke="#7c3aed"></rect>
    <text x="87" y="240" text-anchor="middle" font-size="13" fill="currentColor">Token ID 300</text>
    <text x="252" y="240" text-anchor="middle" font-size="13" fill="currentColor">Token ID 301</text>
    <text x="170" y="281" text-anchor="middle" font-size="10" fill="currentColor">合并结果与编号为教学模拟</text>
  </svg><div class="d-caption">图 4-1：字节级 BPE 编码过程示意。</div></div>
```

需要注意，一个 Token 对应的字节序列不一定能够独立解码为完整字符。正确做法通常是先拼接全部 Token 对应的字节，再进行 UTF-8 解码。

OpenAI 的 tiktoken 教学实现也展示了基础字节词表、相邻字节合并以及解码过程。

---

## 五、上下文窗口是什么？

### 5.1 从软件开发的角度理解

你可以把一次模型推理理解为一次函数调用：

```python
response = llm(
    system_prompt,
    conversation_history,
    user_message,
    retrieved_documents,
    tool_results,
)
```

这些内容经过模型规定的消息序列化与 Tokenizer 编码后，会形成输入序列。

上下文窗口（Context Window）限制模型一次推理能够处理的上下文规模，通常以 Token 为单位。

它不是聊天记录的数据库容量，也不是模型永久记忆的大小。

### 5.2 上下文窗口里面都有什么？

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>企业 Agent 的上下文组成</strong></p><svg viewBox="0 0 340 310" width="100%">
    <rect x="5" y="5" width="330" height="295" rx="12" fill="none" stroke="#64748b" stroke-width="1.5" stroke-dasharray="5 3"></rect>
    <text x="170" y="26" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">上下文窗口</text>

      <rect x="19" y="39" width="302" height="30" rx="5" fill="#2563eb" fill-opacity=".13" stroke="#2563eb"></rect>
      <text x="170" y="58" font-size="12" text-anchor="middle" fill="currentColor">系统指令 System Prompt</text>

      <rect x="19" y="73" width="302" height="40" rx="5" fill="#7c3aed" fill-opacity=".13" stroke="#7c3aed"></rect>
      <text x="170" y="97" font-size="12" text-anchor="middle" fill="currentColor">历史对话 Conversation History</text>

      <rect x="19" y="117" width="302" height="30" rx="5" fill="#0d9488" fill-opacity=".13" stroke="#0d9488"></rect>
      <text x="170" y="136" font-size="12" text-anchor="middle" fill="currentColor">当前用户问题</text>

      <rect x="19" y="151" width="302" height="45" rx="5" fill="#d97706" fill-opacity=".13" stroke="#d97706"></rect>
      <text x="170" y="177.5" font-size="12" text-anchor="middle" fill="currentColor">检索文档 RAG Context</text>

      <rect x="19" y="200" width="302" height="30" rx="5" fill="#64748b" fill-opacity=".13" stroke="#64748b"></rect>
      <text x="170" y="219" font-size="12" text-anchor="middle" fill="currentColor">工具定义与执行结果</text>

      <rect x="19" y="234" width="302" height="48" rx="5" fill="#16a34a" fill-opacity=".13" stroke="#16a34a"></rect>
      <text x="170" y="262" font-size="12" text-anchor="middle" fill="currentColor">预留模型输出空间</text>

  </svg><div class="d-caption">图 5-1：典型上下文预算组成。不同模型及 API 的具体计量方式可能不同。</div></div>
```

未来开发 Agent 时，工具定义本身也可能占用大量 Token。

例如，你给 Agent 注册了 100 个工具，每个工具的名称、参数定义、JSON Schema 和描述都有一定长度。这些信息可能会消耗上下文预算，即使 Agent 最终只调用了其中一个工具。

### 5.3 上下文窗口与最大输出长度

这两个参数不能混为一谈。

| 参数 | 含义 |
|---|---|
| Context Window | 模型允许的上下文规模 |
| Input Tokens | 本次请求实际使用的输入 Token |
| Max Output Tokens | 本次允许生成的最大输出 Token |
| Output Tokens | 本次实际生成的 Token |

对于采用输入与输出共享总窗口的模型，可以用下面的公式做初步预算：

$$
T_{\text{input}}+T_{\text{output reserve}}
\leq C
$$

其中 $C$是上下文窗口容量。

此外，模型还可能具有独立的输入上限、输出上限和推理 Token 计量规则。生产环境必须按照具体模型的官方接口规范处理。

### 5.4 上下文预算实验室

假设我们使用一个具有 32,768 Token 上下文窗口的教学模型。你可以调整各项输入内容，观察预算变化。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">上下文窗口预算计算器</div><span class="d-label">模型上下文容量（假设值）</span><div class="d-seg" data-sid="c1"><button class="d-seg-btn" type="button" data-sid="c1" data-val="8192">8K</button><button class="d-seg-btn sel" type="button" data-sid="c1" data-val="32768">32K</button><button class="d-seg-btn" type="button" data-sid="c1" data-val="131072">128K</button></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">总预算需求</div>
      <div class="d-title" style="font-size:1.55em">27,096</div>
    </div><div class="d-grid-item">
      <div class="d-caption">剩余空间</div>
      <div class="d-title" style="font-size:1.55em">5,672</div>
    </div></div><div class="d-box d-bar" style="background:var(--d-track);height:24px;border-radius:6px;display:flex;flex-direction:row;overflow:hidden;"><div class="d-box d-bar" style="background:#2563eb;width:4.57763671875%;height:24px;"></div><div class="d-box d-bar" style="background:#8b5cf6;width:24.4140625%;height:24px;"></div><div class="d-box d-bar" style="background:#0d9488;width:1.52587890625%;height:24px;"></div><div class="d-box d-bar" style="background:#d97706;width:30.517578125%;height:24px;"></div><div class="d-box d-bar" style="background:#64748b;width:9.1552734375%;height:24px;"></div><div class="d-box d-bar" style="background:#16a34a;width:12.5%;height:24px;"></div></div><div class="d-row" style="flex-wrap:wrap;gap:calc(var(--d-unit)*2);"><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#2563eb;width:8px;height:8px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">系统指令</div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#8b5cf6;width:8px;height:8px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">历史对话</div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#0d9488;width:8px;height:8px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">用户问题</div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#d97706;width:8px;height:8px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">检索文档</div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#64748b;width:8px;height:8px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">工具信息</div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#16a34a;width:8px;height:8px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">输出预留</div></div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;justify-content:between;"><span class="d-label">系统指令</span><span style="font-size:.86em;font-variant-numeric:tabular-nums;">1,500</span></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">1500</span></div><input type="range" class="d-slider-input" min="0" max="10000" step="100" value="1500" style="--fill:15.00%" data-sid="c2" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;justify-content:between;"><span class="d-label">历史对话</span><span style="font-size:.86em;font-variant-numeric:tabular-nums;">8,000</span></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">8000</span></div><input type="range" class="d-slider-input" min="0" max="40000" step="100" value="8000" style="--fill:20.00%" data-sid="c3" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;justify-content:between;"><span class="d-label">检索文档</span><span style="font-size:.86em;font-variant-numeric:tabular-nums;">10,000</span></div><div class="d-slider-wrap" data-slider="c4"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c4">10000</span></div><input type="range" class="d-slider-input" min="0" max="40000" step="100" value="10000" style="--fill:25.00%" data-sid="c4" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;justify-content:between;"><span class="d-label">工具信息</span><span style="font-size:.86em;font-variant-numeric:tabular-nums;">3,000</span></div><div class="d-slider-wrap" data-slider="c5"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c5">3000</span></div><input type="range" class="d-slider-input" min="0" max="10000" step="100" value="3000" style="--fill:30.00%" data-sid="c5" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;justify-content:between;"><span class="d-label">输出预留</span><span style="font-size:.86em;font-variant-numeric:tabular-nums;">4,096</span></div><div class="d-slider-wrap" data-slider="c6"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c6">4096</span></div><input type="range" class="d-slider-input" min="0" max="16000" step="100" value="4096" style="--fill:25.60%" data-sid="c6" aria-label="滑块"/></div></div><div class="d-caption">当前用户问题固定占用 500 Token。</div><span style="color:#16a34a;font-weight:600;">当前预算符合假设的上下文容量限制。</span><button class="d-btn d-btn-outline d-btn-block" type="button"  data-bsid="b7">恢复默认实验参数</button></div>
```

### 5.5 超过上下文窗口会发生什么？

不同服务可能采取不同策略：

- 拒绝请求并返回上下文超限错误。
- 按照服务端配置截断部分历史内容。
- 通过产品层的上下文压缩机制减少输入。
- 限制能够生成的输出长度。

不能假设所有模型服务都会自动、安全地处理超长上下文。

在企业 Agent 中，我们应当在请求发出之前主动进行预算检查。

---

## 六、为什么上下文越长，计算成本通常越高？

### 6.1 Attention 的计算开销

上一节课介绍了 Transformer 中的注意力机制。

在标准全注意力机制中，序列里的不同位置需要计算相互之间的关联。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <svg viewBox="0 0 150 150" width="100%">

              <rect x="15" y="15" width="27" height="27" rx="3" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="45" y="15" width="27" height="27" rx="3" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="75" y="15" width="27" height="27" rx="3" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="105" y="15" width="27" height="27" rx="3" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="15" y="45" width="27" height="27" rx="3" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="45" y="45" width="27" height="27" rx="3" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="75" y="45" width="27" height="27" rx="3" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="105" y="45" width="27" height="27" rx="3" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="15" y="75" width="27" height="27" rx="3" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="45" y="75" width="27" height="27" rx="3" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="75" y="75" width="27" height="27" rx="3" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="105" y="75" width="27" height="27" rx="3" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="15" y="105" width="27" height="27" rx="3" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="45" y="105" width="27" height="27" rx="3" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="75" y="105" width="27" height="27" rx="3" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="105" y="105" width="27" height="27" rx="3" fill="#2563eb" fill-opacity="0.65"></rect>

        </svg>
        <strong>4 个 Token</strong>
        <div class="d-caption">10 个因果注意力位置对</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <svg viewBox="0 0 150 150" width="100%">

              <rect x="15" y="15" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="30" y="15" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="45" y="15" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="60" y="15" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="75" y="15" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="90" y="15" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="105" y="15" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="120" y="15" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="15" y="30" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="30" y="30" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="45" y="30" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="60" y="30" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="75" y="30" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="90" y="30" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="105" y="30" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="120" y="30" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="15" y="45" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="30" y="45" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="45" y="45" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="60" y="45" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="75" y="45" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="90" y="45" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="105" y="45" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="120" y="45" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="15" y="60" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="30" y="60" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="45" y="60" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="60" y="60" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="75" y="60" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="90" y="60" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="105" y="60" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="120" y="60" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="15" y="75" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="30" y="75" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="45" y="75" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="60" y="75" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="75" y="75" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="90" y="75" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="105" y="75" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="120" y="75" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="15" y="90" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="30" y="90" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="45" y="90" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="60" y="90" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="75" y="90" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="90" y="90" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="105" y="90" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="120" y="90" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="15" y="105" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="30" y="105" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="45" y="105" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="60" y="105" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="75" y="105" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="90" y="105" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="105" y="105" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="120" y="105" width="13" height="13" rx="1.5" fill="#94a3b8" fill-opacity="0.12"></rect>

              <rect x="15" y="120" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="30" y="120" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="45" y="120" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="60" y="120" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="75" y="120" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="90" y="120" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="105" y="120" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

              <rect x="120" y="120" width="13" height="13" rx="1.5" fill="#2563eb" fill-opacity="0.65"></rect>

        </svg>
        <strong>8 个 Token</strong>
        <div class="d-caption">36 个因果注意力位置对</div>
      </div>
    </div></div><div class="d-caption">图 6-1：标准因果全注意力的有效位置对。灰色区域表示被因果掩码屏蔽的位置。</div></div>
```

标准因果全注意力中，有效位置对的数量为：

$$
\frac{n(n+1)}{2}
$$

当序列长度增大时，标准全注意力在预填充阶段的注意力计算量具有二次增长的特征。

但不能由此断言所有模型的整体推理成本都严格按照平方增长。不同模型可能采用滑动窗口注意力、稀疏注意力或其他优化方式。

### 6.2 什么是 KV Cache？

上一课我们知道，模型每生成一个 Token，就会将其加入上下文，再预测下一个 Token。

如果每次都重新计算所有历史 Token 的 Key 和 Value，会产生大量重复计算。

KV Cache 的作用，就是缓存历史 Token 在注意力层中的 Key 和 Value。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>不使用 KV Cache（概念示意）</strong></p><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box" style="width:55px;padding:0;margin:0;"><div class="d-caption">第 1 轮</div></div><div class="d-box d-dot d-center" style="background:#d9770630;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">1</span></div><div class="d-box d-dot d-center" style="background:#d9770630;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">2</span></div><div class="d-box d-dot d-center" style="background:#d9770630;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">3</span></div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box" style="width:55px;padding:0;margin:0;"><div class="d-caption">第 2 轮</div></div><div class="d-box d-dot d-center" style="background:#d9770630;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">1</span></div><div class="d-box d-dot d-center" style="background:#d9770630;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">2</span></div><div class="d-box d-dot d-center" style="background:#d9770630;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">3</span></div><div class="d-box d-dot d-center" style="background:#d9770630;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">4</span></div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box" style="width:55px;padding:0;margin:0;"><div class="d-caption">第 3 轮</div></div><div class="d-box d-dot d-center" style="background:#d9770630;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">1</span></div><div class="d-box d-dot d-center" style="background:#d9770630;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">2</span></div><div class="d-box d-dot d-center" style="background:#d9770630;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">3</span></div><div class="d-box d-dot d-center" style="background:#d9770630;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">4</span></div><div class="d-box d-dot d-center" style="background:#d9770630;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">5</span></div></div><div class="d-caption">橙色：重新计算对应位置的 K/V。</div><hr class="d-divider"/><p class="d-p"><strong>使用 KV Cache（概念示意）</strong></p><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box" style="width:55px;padding:0;margin:0;"><div class="d-caption">第 1 轮</div></div><div class="d-box d-dot d-center" style="background:#d9770630;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">1</span></div><div class="d-box d-dot d-center" style="background:#d9770630;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">2</span></div><div class="d-box d-dot d-center" style="background:#d9770630;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">3</span></div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box" style="width:55px;padding:0;margin:0;"><div class="d-caption">第 2 轮</div></div><div class="d-box d-dot d-center" style="background:#0d948825;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">1</span></div><div class="d-box d-dot d-center" style="background:#0d948825;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">2</span></div><div class="d-box d-dot d-center" style="background:#0d948825;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">3</span></div><div class="d-box d-dot d-center" style="background:#d9770630;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">4</span></div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box" style="width:55px;padding:0;margin:0;"><div class="d-caption">第 3 轮</div></div><div class="d-box d-dot d-center" style="background:#0d948825;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">1</span></div><div class="d-box d-dot d-center" style="background:#0d948825;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">2</span></div><div class="d-box d-dot d-center" style="background:#0d948825;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">3</span></div><div class="d-box d-dot d-center" style="background:#0d948825;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">4</span></div><div class="d-box d-dot d-center" style="background:#d9770630;width:29px;height:29px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;text-align:center;"><span style="font-size:.86em;">5</span></div></div><div class="d-caption">绿色：复用历史 K/V。新 Token 仍需要与相关历史位置进行注意力计算。</div></div>
```

KV Cache 可以减少重复计算，但也需要占用内存或显存。

一个简化的 KV Cache 容量估算公式为：

$$
M=2\times L\times N\times H_{kv}\times D\times B
$$

其中：

| 符号 | 含义 |
|---|---|
| 2 | Key 和 Value 两类缓存 |
| L | Transformer 层数 |
| N | 缓存的序列长度 |
| Hkv | KV 注意力头数量 |
| D | 每个注意力头的维度 |
| B | 每个数值占用的字节数 |

**KV Cache 显存估算器**
单条序列，假设每个注意力头维度为 128。
GiB

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <span class="d-label">序列长度</span>
      <select class="d-select" data-sid="c1"><option value="4096">4,096</option><option value="8192">8,192</option><option value="32768">32,768</option><option value="131072">131,072</option></select>
    </div><div class="d-grid-item">
      <span class="d-label">模型层数</span>
      <select class="d-select" data-sid="c2"><option value="16">16 层</option><option value="32">32 层</option><option value="64">64 层</option></select>
    </div><div class="d-grid-item">
      <span class="d-label">KV 注意力头</span>
      <select class="d-select" data-sid="c3"><option value="1">1</option><option value="8">8</option><option value="32">32</option></select>
    </div><div class="d-grid-item">
      <span class="d-label">缓存精度</span>
      <select class="d-select" data-sid="c4"><option value="1">8-bit</option><option value="2">16-bit</option><option value="4">32-bit</option></select>
    </div></div>
```

理论估算，不包含模型权重、临时张量、量化元数据、内存分配开销等，也不代表具体模型的实测显存。

这就是为什么在本地部署模型时，即使模型权重能够装进内存，也可能因为上下文太长而发生内存不足。

---

## 七、Token 与模型网关成本控制

这部分也与模型网关的工程设计直接相关。

假设一个模型服务按输入和输出 Token 分别计费：

$$
\text{Cost}=
\frac{T_{\text{in}}}{10^6}P_{\text{in}}
+
\frac{T_{\text{out}}}{10^6}P_{\text{out}}
$$

其中价格以每百万 Token 为单位。

```widget
<div class="d-box d-card" style=""><p class="d-p"><strong>模型 API 成本模拟器</strong></p><div class="d-caption">人民币计价，所有默认价格均为教学假设，不是实际供应商报价。</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <span class="d-label">每次输入 Token</span>
      <input class="d-field d-input" type="number" data-sid="c1" value="12000" placeholder=""/>
    </div><div class="d-grid-item">
      <span class="d-label">每次输出 Token</span>
      <input class="d-field d-input" type="number" data-sid="c2" value="1500" placeholder=""/>
    </div><div class="d-grid-item">
      <span class="d-label">输入价格（元/百万）</span>
      <input class="d-field d-input" type="number" data-sid="c3" value="2" placeholder=""/>
    </div><div class="d-grid-item">
      <span class="d-label">输出价格（元/百万）</span>
      <input class="d-field d-input" type="number" data-sid="c4" value="8" placeholder=""/>
    </div></div><span class="d-label">每月请求次数</span><input class="d-field d-input" type="number" data-sid="c5" value="10000" placeholder=""/><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
        <div class="d-caption">单次请求成本</div>
        <div class="d-title" style="font-size:1.28em">¥0.0360</div>
      </div><div class="d-grid-item">
        <div class="d-caption">预计月度成本</div>
        <div class="d-title" style="font-size:1.55em">¥360.00</div>
      </div></div><div class="d-box d-bar" style="background:var(--d-track);height:18px;border-radius:4px;display:flex;flex-direction:row;overflow:hidden;"><div class="d-box" style="background:#2563eb;width:66.66666666666666%;"></div><div class="d-box" style="background:#0d9488;width:33.33333333333333%;"></div></div><div class="d-row" style="justify-content:between;"><div class="d-caption">输入成本 ¥240.00</div><div class="d-caption">输出成本 ¥120.00</div></div><div class="d-caption">不包含缓存折扣、推理 Token 特殊计费、工具调用费用及其他服务费用。</div></div>
```

在企业模型网关中，需要区分三个不同的指标：

| 指标 | 用途 |
|---|---|
| 预估 Token | 请求前预算检查、限额判断 |
| 实际 Token | 请求后用量统计、额度结算 |
| 实际金额 | 根据供应商计费规则进行成本核算 |

本地 Tokenizer 适合做请求前估算，但正式结算通常应依据模型供应商返回的实际用量数据及相应计费规则。

---

## 八、企业案例：IT 工单 Agent 的上下文管理

### 8.1 业务背景

继续前两节课的 IT 工单系统。

假设公司准备增加知识库问答能力，员工提出以下问题：

> 我忘记了 VPN 登录密码，应该怎么处理？

系统需要结合员工的问题、历史对话、公司 IT 制度和工具信息生成建议。

假设当前模型的上下文容量为 8192 Token。

| 内容 | Token 数量（模拟） |
|---|---|
| 系统指令 | 600 |
| 用户问题 | 100 |
| 历史对话 | 3000 |
| 检索文档 | 4500 |
| 工具定义 | 1000 |
| 输出预留 | 1000 |
| **合计** | **10200** |

超出容量 2008 Token。

如果直接发送请求，就可能导致模型服务拒绝请求。

### 8.2 正确的处理方式

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 405" width="100%">

      <rect x="20" y="5" width="300" height="46" rx="8" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="170" y="23" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">组装模型输入</text>
      <text x="170" y="39" text-anchor="middle" font-size="10" fill="currentColor">系统指令、用户问题、历史、文档、工具</text>

      <rect x="20" y="67" width="300" height="46" rx="8" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="170" y="85" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">Tokenizer / 用量估算</text>
      <text x="170" y="101" text-anchor="middle" font-size="10" fill="currentColor">计算各部分的 Token 预算</text>

    <path d="M170 51 V67 M170 113 V129" stroke="#64748b"></path>
    <path d="M170 129 L275 165 L170 201 L65 165 Z" fill="#d97706" fill-opacity=".08" stroke="#d97706"></path>
    <text x="170" y="169" text-anchor="middle" font-size="12" fill="currentColor">是否符合预算？</text>
    <path d="M65 165 H37 V221 M275 165 H305 V221" fill="none" stroke="#64748b"></path>
    <text x="40" y="155" font-size="11" fill="#16a34a">是</text>
    <text x="299" y="155" font-size="11" fill="#d97706">否</text>
    <rect x="5" y="221" width="150" height="55" rx="7" fill="#16a34a" fill-opacity=".08" stroke="#16a34a"></rect>
    <text x="80" y="243" text-anchor="middle" font-size="12" fill="currentColor">调用模型</text>
    <text x="80" y="260" text-anchor="middle" font-size="10" fill="currentColor">记录实际 Token 用量</text>
    <rect x="185" y="221" width="150" height="55" rx="7" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
    <text x="260" y="242" text-anchor="middle" font-size="12" fill="currentColor">调整可选上下文</text>
    <text x="260" y="260" text-anchor="middle" font-size="10" fill="currentColor">历史裁剪、文档筛选</text>
    <path d="M260 276 V293" stroke="#64748b"></path>
    <rect x="185" y="293" width="150" height="43" rx="7" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
    <text x="260" y="319" text-anchor="middle" font-size="12" fill="currentColor">重新计算预算</text>
    <path d="M335 314 H339 V165 H275" fill="none" stroke="#64748b" stroke-dasharray="3 3"></path>
    <path d="M260 336 V353" stroke="#64748b"></path>
    <rect x="185" y="353" width="150" height="43" rx="7" fill="#dc2626" fill-opacity=".06" stroke="#dc2626"></rect>
    <text x="260" y="370" text-anchor="middle" font-size="11" fill="currentColor">必要内容仍超限</text>
    <text x="260" y="385" text-anchor="middle" font-size="11" fill="currentColor">拒绝或转人工处理</text>
  </svg><div class="d-caption">图 8-1：企业 Agent 的上下文预算控制流程。</div></div>
```

我们可以设计如下优先级：

| 内容 | 保留策略 |
|---|---|
| 系统安全指令 | 必须保留 |
| 当前用户问题 | 必须保留 |
| 必需工具定义 | 必须保留 |
| 输出预留 | 必须满足 |
| 历史对话 | 按任务相关性筛选 |
| 检索文档 | 按相关性和证据完整性筛选 |

尤其不能因为 Token 不够，就直接删除安全指令或权限约束。

Agent 可以帮助选择相关信息、生成工单处理建议，但不能因为上下文压缩而获得额外权限，也不能直接执行密码重置等未经授权的操作。

---

## 九、动手实践：从零实现字节级 BPE

### 9.1 项目结构

今天的代码将作为前两节课项目的新增模块。

```text
ai-agent-course/
├── day01/
├── day02/
└── day03/
    ├── tokenizer.py
    ├── context_budget.py
    ├── demo.py
    └── test_day03.py
```

环境要求：Python 3.11+，仅使用标准库，无第三方依赖，无需 API Key，也不需要 GPU。

### 9.2 实现 Tokenizer

文件：`tokenizer.py`

```python
from collections import Counter

def merge_pair(ids, pair, new_id):
    """从左到右合并不重叠的相邻符号。"""
    result = []
    i = 0

    while i < len(ids):
        if (
            i + 1 < len(ids)
            and (ids[i], ids[i + 1]) == pair
        ):
            result.append(new_id)
            i += 2
        else:
            result.append(ids[i])
            i += 1

    return result

class ByteBPETokenizer:
    def __init__(self):
        self.merges = {}
        self.vocab = {
            i: bytes([i])
            for i in range(256)
        }

    def fit(self, corpus, num_merges=20):
        if num_merges < 0:
            raise ValueError("合并次数不能为负数")

        self.__init__()

        sequences = [
            list(text.encode("utf-8"))
            for text in corpus
        ]

        for _ in range(num_merges):
            counts = Counter()

            for ids in sequences:
                counts.update(
                    zip(ids, ids[1:])
                )

            if not counts:
                break

            # 频率最高优先；
            # 并列时选择 ID 字典序最小的组合。
            pair = min(
                counts,
                key=lambda p: (-counts[p], p),
            )

            if counts[pair] < 2:
                break

            new_id = len(self.vocab)
            self.merges[pair] = new_id

            self.vocab[new_id] = (
                self.vocab[pair[0]]
                + self.vocab[pair[1]]
            )

            sequences = [
                merge_pair(ids, pair, new_id)
                for ids in sequences
            ]

        return self

    def encode(self, text):
        ids = list(text.encode("utf-8"))

        while len(ids) > 1:
            pairs = zip(ids, ids[1:])

            candidates = [
                pair for pair in pairs
                if pair in self.merges
            ]

            if not candidates:
                break

            pair = min(
                candidates,
                key=self.merges.__getitem__,
            )

            ids = merge_pair(
                ids,
                pair,
                self.merges[pair],
            )

        return ids

    def decode(self, ids):
        raw = b"".join(
            self.vocab[i] for i in ids
        )

        return raw.decode("utf-8")

    def count(self, text):
        return len(self.encode(text))
```

### 9.3 关键代码解析

这段代码包含四个核心能力。

**第一，初始化基础词表。**

```python
self.vocab = {
    i: bytes([i])
    for i in range(256)
}
```

词表初始包含全部 256 个字节值。这使它能够编码有效 UTF-8 文本，而不依赖训练语料是否包含某个字符。

**第二，学习合并规则。**

```python
counts.update(zip(ids, ids[1:]))
```

例如：

```python
ids = [108, 111, 119]
```

相邻组合就是：

```text
(108, 111)
(111, 119)
```

Counter 用于统计这些组合的出现频率。

**第三，使用合并优先级进行编码。**

```python
pair = min(
    candidates,
    key=self.merges.__getitem__,
)
```

这里的新 Token ID 随训练顺序递增，因此也可以用来表示合并优先级。

**第四，还原原始文本。**

```python
raw = b"".join(self.vocab[i] for i in ids)
return raw.decode("utf-8")
```

我们先恢复完整字节序列，再执行 UTF-8 解码。

这个实现属于教学版字节级 BPE。它没有实现真实 Tokenizer 的正则预分词、特殊 Token、持久化格式和高性能优化，不能直接替代真实模型的 Tokenizer。

---

## 十、动手实践：实现上下文预算管理器

现在，我们把 Tokenizer 用于实际的企业软件工程问题。

文件：`context_budget.py`

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class ContextItem:
    name: str
    text: str
    required: bool = False
    priority: int = 0

class ContextOverflowError(Exception):
    pass

class ContextBudget:
    def __init__(
        self,
        tokenizer,
        context_window,
        output_reserve,
    ):
        if context_window <= 0:
            raise ValueError("上下文容量必须大于0")

        if not 0 <= output_reserve <= context_window:
            raise ValueError("输出预留不合法")

        self.tokenizer = tokenizer
        self.context_window = context_window
        self.output_reserve = output_reserve

    def build(self, items):
        limit = (
            self.context_window
            - self.output_reserve
        )

        required = [
            i for i in items if i.required
        ]

        optional = sorted(
            [i for i in items if not i.required],
            key=lambda i: i.priority,
            reverse=True,
        )

        selected = required.copy()
        dropped = []

        # 以实际组装后的完整字符串计算。
        def render(parts):
            return "\n\n".join(
                f"[{i.name}]\n{i.text}"
                for i in parts
            )

        used = self.tokenizer.count(
            render(selected)
        )

        if used > limit:
            raise ContextOverflowError(
                f"必要内容超限：{used} > {limit}"
            )

        for item in optional:
            candidate = selected + [item]

            cost = self.tokenizer.count(
                render(candidate)
            )

            if cost <= limit:
                selected.append(item)
                used = cost
            else:
                dropped.append(item)

        return {
            "prompt": render(selected),
            "input_tokens": used,
            "output_reserve": self.output_reserve,
            "remaining": limit - used,
            "selected": [
                i.name for i in selected
            ],
            "dropped": [
                i.name for i in dropped
            ],
        }
```

这个模块有两个重要设计。

一是将必要内容与可选内容分开。系统安全指令、当前用户问题等不会因为普通历史记录过长而被自动删除。

二是每次计算完整组装文本的 Token 数量，而不是简单地将各段 Token 数量相加。因为文本拼接可能改变边界处的分词结果。

这里使用的是教学版文本组装格式。未来接入真实模型时，需要替换为相应的消息模板和真实 Tokenizer。

### 10.1 编写演示程序

文件：`demo.py`

```python
from tokenizer import ByteBPETokenizer
from context_budget import (
    ContextBudget,
    ContextItem,
)

corpus = (
    ["请 重置 密码"] * 10
    + ["请 检查 网络"] * 10
    + ["VPN 登录 失败"] * 5
)

tokenizer = ByteBPETokenizer().fit(
    corpus,
    num_merges=20,
)

if __name__ == "__main__":
    print("词表大小:", len(tokenizer.vocab))

    for text in [
        "请 重置 密码",
        "VPN 登录 失败",
        "新的设备🚀",
    ]:
        ids = tokenizer.encode(text)

        print("\n原文:", text)
        print("Token ID:", ids)
        print("Token 数量:", len(ids))
        print("解码:", tokenizer.decode(ids))

    items = [
        ContextItem(
            "system",
            "只提供IT建议，不执行账号操作。",
            required=True,
        ),
        ContextItem(
            "user",
            "VPN密码忘记了怎么办？",
            required=True,
        ),
        ContextItem(
            "policy",
            "员工应通过官方渠道重置密码。",
            priority=100,
        ),
        ContextItem(
            "history",
            "历史工单记录。" * 100,
            priority=10,
        ),
    ]

    budget = ContextBudget(
        tokenizer,
        context_window=240,
        output_reserve=40,
    )

    result = budget.build(items)

    print("\n上下文预算结果:")
    print(result)
```

运行：

```bash
python3 demo.py
```

预期观察到以下现象：

- 中文、英文和 Emoji 都可以被编码。
- 编码后再解码，能够恢复原始文本。
- 必要的系统指令与用户问题得到保留。
- 高优先级的制度内容优先进入上下文。
- 超长的低优先级历史记录被排除。
- 最终输入预算不会超过 200 Token。

具体 Token ID 由实际训练得到的合并规则决定。

---

## 十一、编写自动化测试

文件：`test_day03.py`

```python
import unittest

from tokenizer import (
    ByteBPETokenizer,
    merge_pair,
)

from context_budget import (
    ContextBudget,
    ContextItem,
    ContextOverflowError,
)

class TokenizerTest(unittest.TestCase):

    def setUp(self):
        self.model = ByteBPETokenizer().fit(
            ["hello hello"] * 10,
            num_merges=10,
        )

    def test_roundtrip(self):
        for text in [
            "hello",
            "你好",
            "🚀",
            "hello  world\n",
            "",
        ]:
            with self.subTest(text=text):
                self.assertEqual(
                    self.model.decode(
                        self.model.encode(text)
                    ),
                    text,
                )

    def test_base_vocab(self):
        model = ByteBPETokenizer()
        self.assertEqual(len(model.vocab), 256)

    def test_compression(self):
        self.assertLess(
            self.model.count("hello"),
            len("hello".encode("utf-8")),
        )

    def test_deterministic_training(self):
        a = ByteBPETokenizer().fit(["abab"] * 5)
        b = ByteBPETokenizer().fit(["abab"] * 5)
        self.assertEqual(a.merges, b.merges)

    def test_non_overlapping_merge(self):
        self.assertEqual(
            merge_pair([1, 1, 1], (1, 1), 256),
            [256, 1],
        )

    def test_empty_corpus(self):
        model = ByteBPETokenizer().fit([])
        self.assertEqual(len(model.vocab), 256)

class BudgetTest(unittest.TestCase):

    def setUp(self):
        self.tokenizer = ByteBPETokenizer()

    def test_budget(self):
        budget = ContextBudget(
            self.tokenizer, 100, 20
        )

        result = budget.build([
            ContextItem("system", "safe", True),
            ContextItem("user", "hello", True),
            ContextItem("history", "x" * 200),
        ])

        self.assertLessEqual(
            result["input_tokens"] + 20,
            100,
        )

        self.assertIn(
            "system", result["selected"]
        )

        self.assertIn(
            "history", result["dropped"]
        )

    def test_required_overflow(self):
        budget = ContextBudget(
            self.tokenizer, 20, 10
        )

        with self.assertRaises(
            ContextOverflowError
        ):
            budget.build([
                ContextItem(
                    "system", "x" * 100, True
                )
            ])

    def test_priority(self):
        budget = ContextBudget(
            self.tokenizer, 40, 10
        )

        result = budget.build([
            ContextItem("low", "a" * 12, False, 1),
            ContextItem("high", "b" * 12, False, 10),
        ])

        self.assertIn("high", result["selected"])
        self.assertIn("low", result["dropped"])

    def test_invalid_reserve(self):
        with self.assertRaises(ValueError):
            ContextBudget(
                self.tokenizer, 100, 200
            )

if __name__ == "__main__":
    unittest.main()
```

运行：

```bash
python3 -m unittest -v
```

预期结果：

```text
Ran 10 tests

OK
```

本次代码尚未实际执行，因此这里是预期测试结果，而不是已经通过的测试报告。

---

## 十二、失败实验：理解 Tokenizer 的边界

### 实验 A：训练语料的语言偏差

```python
from tokenizer import ByteBPETokenizer

model = ByteBPETokenizer().fit(
    ["hello world"] * 100,
    num_merges=20,
)

for text in ["hello world", "你好世界"]:
    print(
        text,
        len(text.encode("utf-8")),
        model.count(text),
    )
```

预期现象：

英文训练语料中的常见组合能够被合并，而没有出现在训练语料中的中文仍然需要使用基础字节表示。

在这个教学模型中，`你好世界` 将占用 12 个基础字节 Token。

这说明 Tokenizer 的训练语料分布会影响不同语言的编码效率。

### 实验 B：错误地单独解码一个 Token

```python
model = ByteBPETokenizer()

ids = model.encode("你")

print(ids)
print(model.decode(ids[:1]))
```

预期错误：

```text
UnicodeDecodeError
```

因为「你」的 UTF-8 编码由三个字节组成，只取第一个字节无法构成完整字符。

正确做法是：

```python
print(model.decode(ids))
```

在流式输出系统中，也需要注意字节边界与字符边界之间的差异。

### 实验 C：必要内容超过上下文窗口

```python
from context_budget import (
    ContextBudget,
    ContextItem,
)

budget = ContextBudget(
    ByteBPETokenizer(),
    context_window=20,
    output_reserve=10,
)

budget.build([
    ContextItem(
        "system",
        "必须遵守公司的权限控制规则",
        required=True,
    )
])
```

预期抛出：

```text
ContextOverflowError
```

正确的处理方式不是删除权限控制规则，而是拒绝请求、重新设计输入，或者选择能够满足需求的模型。

---

## 十三、如何接入上一课的语言模型？

上一课的 Bigram 模型使用：

```python
sentence.split()
```

这种方式实际上是一个非常简单的空格分词器。

现在可以将语言模型的数据流升级为：

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 230" width="100%">

      <rect x="20" y="5" width="300" height="33" rx="6" fill="#64748b" fill-opacity=".09" stroke="#64748b"></rect>
      <text x="170" y="26" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">原始训练文本</text>

      <rect x="20" y="50" width="300" height="33" rx="6" fill="#2563eb" fill-opacity=".09" stroke="#2563eb"></rect>
      <text x="170" y="71" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Day 03：ByteBPETokenizer</text>

      <rect x="20" y="95" width="300" height="33" rx="6" fill="#7c3aed" fill-opacity=".09" stroke="#7c3aed"></rect>
      <text x="170" y="116" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Day 02：Bigram 概率模型</text>

      <rect x="20" y="140" width="300" height="33" rx="6" fill="#0d9488" fill-opacity=".09" stroke="#0d9488"></rect>
      <text x="170" y="161" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">生成新的 Token ID 序列</text>

      <rect x="20" y="185" width="300" height="33" rx="6" fill="#16a34a" fill-opacity=".09" stroke="#16a34a"></rect>
      <text x="170" y="206" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Tokenizer.decode() 恢复文本</text>

      <path d="M170 38 V50" stroke="#64748b" stroke-width="1.5"></path>

      <path d="M170 83 V95" stroke="#64748b" stroke-width="1.5"></path>

      <path d="M170 128 V140" stroke="#64748b" stroke-width="1.5"></path>

      <path d="M170 173 V185" stroke="#64748b" stroke-width="1.5"></path>

  </svg><div class="d-caption">图 13-1：将 Day 02 的语言模型升级为 Token ID 驱动的模型。</div></div>
```

为了不修改上一课的原始代码，可以先实现一个适配器。

```python
from language_model import BigramLanguageModel

class TokenizedBigram:
    def __init__(self, tokenizer):
        self.tokenizer = tokenizer
        self.model = BigramLanguageModel()

    def fit(self, corpus):
        encoded = [
            " ".join(
                map(str, self.tokenizer.encode(text))
            )
            for text in corpus
        ]

        self.model.fit(encoded)
        return self

    def generate(self, prefix="", **kwargs):
        encoded_prefix = " ".join(
            map(str, self.tokenizer.encode(prefix))
        )

        generated = self.model.generate(
            prefix=encoded_prefix,
            **kwargs,
        )

        ids = [
            int(token)
            for token in generated.split()
        ]

        return self.tokenizer.decode(ids)
```

使用时，需要让 Python 能够导入上一课的 `language_model.py`。

这里还存在一个值得你思考的问题：Bigram 模型随机生成的 Token ID 序列可能无法组成合法 UTF-8 文本。

这个问题不能靠 Tokenizer 的可逆性保证解决，因为可逆性针对的是原始文本编码后的合法序列，而不是任意生成的 ID 序列。

因此，这个适配器是用于理解模块之间关系的参考实现，并非健壮的生产级生成器。

---

## 十四、今日课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;justify-content:between;"><p class="d-p"><strong>必做作业</strong></p><div class="d-caption">0 / 4</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **实现并测试字节级 BPE**

      <span style="font-size:.86em;">创建四个 Python 文件，运行演示程序和全部测试。</span>

      <div class="d-caption">验收标准：10 个测试通过，中文、英文、Emoji 编解码一致。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **比较不同语言的 Token 消耗**

      <span style="font-size:.86em;">准备中文、英文、Python 代码、JSON 各一段，记录字符数、字节数和 Token 数。</span>

      <div class="d-caption">验收标准：完成四组实际数据，并解释差异。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **实现上下文预算控制**

      <span style="font-size:.86em;">构造一个超限工单请求，观察高优先级内容和必要内容的保留情况。</span>

      <div class="d-caption">验收标准：必要内容不丢失，总预算不超限。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **完成三个失败实验**

      <span style="font-size:.86em;">记录实际输出和异常信息。</span>

      <div class="d-caption">验收标准：能够独立解释每个实验失败的原因。</div>
    </span></label><hr class="d-divider"/><p class="d-p"><strong>选做作业</strong></p><p class="d-p">实现 Tokenizer 词表与合并规则的 JSON 持久化功能。程序重启后能够加载原有规则，并得到完全一致的编码结果。</p></div>
```

### 作业数据记录表

文本类型
字符数
字节数
Token 数

中文

英文

Python

JSON

复制实验记录

### 选做作业参考实现

由于 `bytes` 不能直接序列化为普通 JSON 字符串，我们可以将字节序列转换为十六进制字符串。

```python
import json

data = {
    "vocab": {
        str(k): v.hex()
        for k, v in tokenizer.vocab.items()
    },
    "merges": [
        [a, b, new_id]
        for (a, b), new_id
        in tokenizer.merges.items()
    ],
}

with open("tokenizer.json", "w") as f:
    json.dump(data, f)
```

加载时可以使用 `bytes.fromhex()` 恢复字节内容，并重建合并规则字典。

验收标准是保存前后的 `encode()` 结果完全一致。

---

## 十五、课后知识自测

提交并查看答案

---

## 十六、本节知识全景图

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 2);"><svg viewBox="0 0 340 465" width="100%">
    <rect x="65" y="5" width="210" height="40" rx="8" fill="#64748b" fill-opacity=".09" stroke="#64748b"></rect>
    <text x="170" y="30" text-anchor="middle" font-size="14" font-weight="bold" fill="currentColor">Token 与上下文窗口</text>
    <path d="M170 45 V60 H83 V75 M170 60 H257 V75" fill="none" stroke="#64748b"></path>

      <rect x="5" y="75" width="156" height="37" rx="6" fill="#2563eb" fill-opacity=".13" stroke="#2563eb"></rect>
      <text x="83" y="98" text-anchor="middle" font-size="13" font-weight="bold" fill="#2563eb">文本表示</text>

      <rect x="179" y="75" width="156" height="37" rx="6" fill="#0d9488" fill-opacity=".13" stroke="#0d9488"></rect>
      <text x="257" y="98" text-anchor="middle" font-size="13" font-weight="bold" fill="#0d9488">资源管理</text>

      <rect x="5" y="127" width="156" height="48" rx="7" fill="#2563eb" fill-opacity=".06" stroke="#2563eb"></rect>
      <text x="83" y="146" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">字符与 UTF-8</text>
      <text x="83" y="162" text-anchor="middle" font-size="10" fill="currentColor">字符串转换为字节</text>

      <rect x="5" y="190" width="156" height="48" rx="7" fill="#2563eb" fill-opacity=".06" stroke="#2563eb"></rect>
      <text x="83" y="209" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">BPE 训练</text>
      <text x="83" y="225" text-anchor="middle" font-size="10" fill="currentColor">统计频率、学习合并</text>

      <rect x="5" y="253" width="156" height="48" rx="7" fill="#2563eb" fill-opacity=".06" stroke="#2563eb"></rect>
      <text x="83" y="272" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">BPE 编码</text>
      <text x="83" y="288" text-anchor="middle" font-size="10" fill="currentColor">应用规则、生成 ID</text>

      <rect x="5" y="316" width="156" height="48" rx="7" fill="#2563eb" fill-opacity=".06" stroke="#2563eb"></rect>
      <text x="83" y="335" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Embedding</text>
      <text x="83" y="351" text-anchor="middle" font-size="10" fill="currentColor">ID 转换为向量</text>

      <rect x="179" y="127" width="156" height="48" rx="7" fill="#0d9488" fill-opacity=".06" stroke="#0d9488"></rect>
      <text x="257" y="146" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">上下文窗口</text>
      <text x="257" y="162" text-anchor="middle" font-size="10" fill="currentColor">输入与输出容量</text>

      <rect x="179" y="190" width="156" height="48" rx="7" fill="#0d9488" fill-opacity=".06" stroke="#0d9488"></rect>
      <text x="257" y="209" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">注意力计算</text>
      <text x="257" y="225" text-anchor="middle" font-size="10" fill="currentColor">序列长度影响开销</text>

      <rect x="179" y="253" width="156" height="48" rx="7" fill="#0d9488" fill-opacity=".06" stroke="#0d9488"></rect>
      <text x="257" y="272" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">KV Cache</text>
      <text x="257" y="288" text-anchor="middle" font-size="10" fill="currentColor">复用计算、占用内存</text>

      <rect x="179" y="316" width="156" height="48" rx="7" fill="#0d9488" fill-opacity=".06" stroke="#0d9488"></rect>
      <text x="257" y="335" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Token 预算</text>
      <text x="257" y="351" text-anchor="middle" font-size="10" fill="currentColor">裁剪、限额、成本</text>

      <path d="M83 112 V127 M257 112 V127" stroke="#64748b"></path>

      <path d="M83 175 V190 M257 175 V190" stroke="#64748b"></path>

      <path d="M83 238 V253 M257 238 V253" stroke="#64748b"></path>

      <path d="M83 301 V316 M257 301 V316" stroke="#64748b"></path>

    <path d="M83 364 V383 H170 V395 M257 364 V383 H170" fill="none" stroke="#64748b"></path>
    <rect x="15" y="395" width="310" height="58" rx="8" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
    <text x="170" y="416" text-anchor="middle" font-size="13" font-weight="bold" fill="#d97706">企业 Agent 工程能力</text>
    <text x="170" y="433" text-anchor="middle" font-size="11" fill="currentColor">上下文管理 · 模型网关 · 成本控制</text>
    <text x="170" y="446" text-anchor="middle" font-size="10" fill="currentColor">保留安全约束与必要业务信息</text>
  </svg><div class="d-caption">Day 03 知识结构总览。</div></div>
```

今天最重要的三个认知是：Token 是模型处理文本的基本单元；Tokenizer 决定文本如何被编码；上下文窗口是有限的推理资源，需要通过软件工程手段主动管理。

## 十七、参考资料

本次已检索 Stanford 教材与 OpenAI tiktoken 官方仓库中的相关资料，检索日期为 2026 年 12 月 12 日。

| 资料 | 学习重点 |
|---|---|
| [Speech and Language Processing — Stanford](https://web.stanford.edu/~jurafsky/slp3/) | 子词分词与 BPE |
| [OpenAI tiktoken](https://github.com/openai/tiktoken) | 字节级 BPE 与词表 |
| [tiktoken 官方教学源码](https://github.com/openai/tiktoken/blob/main/tiktoken/_educational.py) | BPE 训练、编码与解码 |
| [Neural Machine Translation of Rare Words with Subword Units（2016）](https://aclanthology.org/P16-1162/) | BPE 在自然语言处理中的应用，延伸阅读 |
| [Attention Is All You Need（2017）](https://arxiv.org/abs/1706.03762) | 注意力机制，延伸阅读 |

后两篇论文作为延伸阅读提供，本次未重新核验全文。本节实践不依赖第三方 SDK，因此不存在 SDK 版本兼容要求。

---

## 参考答案

1.B、2.C、3.D、4.A、5.C。
