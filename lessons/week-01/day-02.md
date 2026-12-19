---
lesson: 2
week: 1
day: 2
title: "大语言模型究竟是如何生成文字的？"
license: CC-BY-NC-SA-4.0
---
# 第 02 课：大语言模型究竟是如何生成文字的？
```widget
<div class="d-row" style="align-items:center;"><span class="d-badge">W1 · Day 2</span><div class="d-caption">2026 年 12 月 12 日 · 大模型基础篇</div></div>
```

```widget
<div class="d-row" style="align-items:center;justify-content:between;"><div class="d-caption">课程推送进度</div><span style="font-size:.86em;font-weight:600;">2 / 84（2.38%）</span></div>
```

```widget
<div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">预计学习时间</div>
      <strong>75 分钟</strong>
    </div><div class="d-grid-item">
      <div class="d-caption">学习难度</div>
      <strong>基础进阶</strong>
    </div><div class="d-grid-item">
      <div class="d-caption">API 费用</div>
      <strong>0 元</strong>
    </div></div>
```

上一节课，我们认识了人工智能、机器学习、深度学习、大语言模型以及 Agent 之间的关系。

今天，我们开始深入大语言模型的内部工作原理。

作为一名软件开发者，你可能会好奇：为什么大语言模型能够回答几乎任何领域的问题？为什么它有时能写出正确的代码，有时却会编造一个根本不存在的 API？为什么同样的问题，问两次会得到不同的答案？

这些现象都与大语言模型的生成机制密切相关。

---

## 一、学习目标

完成本节课后，你应该能够：

- 理解大语言模型的训练目标、Next Token Prediction、自回归生成和 Transformer 的基本工作机制。
- 理解 Logits、Softmax、Temperature、Top-K、Top-P 之间的关系，以及它们如何影响生成结果。
- 使用 Python 从零实现一个简单的统计语言模型，完成训练、概率计算、采样、文本生成和自动化测试。

本节课不依赖任何第三方 AI 框架。我们先理解模型，再学习如何调用模型。

---

## 二、核心理论

### 2.1 为什么需要语言模型？

人类语言并不是随机排列的文字，而是存在大量可以学习的规律。

例如，当你看到下面这句话：

> 员工忘记了登录密码，需要重新……

即使句子没有写完，你也很容易想到「设置」「输入」「重置」等词语。

但是，你通常不会想到「香蕉」「飞机」或者「水泥」。

这是因为你已经通过长期的语言学习，掌握了文字之间的关联关系。

语言模型的核心任务之一，就是对这种语言规律进行数学建模。

假设我们有一段文本：

```text
员工 需要 重置 密码
```

语言模型可以将整段文本出现的概率分解为：

$$
\begin{aligned}
P(x_1,x_2,x_3,x_4)={}&P(x_1)\\
&\times P(x_2|x_1)\\
&\times P(x_3|x_1,x_2)\\
&\times P(x_4|x_1,x_2,x_3)
\end{aligned}
$$

其中，$P(x_3|x_1,x_2)$表示在已经知道前两个 Token 的情况下，第三个 Token 出现的条件概率。

这个概率分解是概率论中的链式法则，也是理解自回归语言模型的重要基础。

### 2.2 从统计语言模型到大语言模型

语言模型并不是 ChatGPT 出现之后才诞生的。它经历了长期的发展。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 385" width="100%">

      <rect x="15" y="5" width="310" height="57" rx="9" fill="#64748b" fill-opacity=".09" stroke="#64748b"></rect>
      <text x="170" y="28" text-anchor="middle" font-size="14" font-weight="bold" fill="#64748b">统计语言模型 N-gram</text>
      <text x="170" y="47" text-anchor="middle" font-size="11" fill="currentColor">通过统计词语组合的频率预测后续内容</text>

      <rect x="15" y="85" width="310" height="57" rx="9" fill="#2563eb" fill-opacity=".09" stroke="#2563eb"></rect>
      <text x="170" y="108" text-anchor="middle" font-size="14" font-weight="bold" fill="#2563eb">神经概率语言模型</text>
      <text x="170" y="127" text-anchor="middle" font-size="11" fill="currentColor">使用神经网络学习词语表示与概率</text>

      <rect x="15" y="165" width="310" height="57" rx="9" fill="#7c3aed" fill-opacity=".09" stroke="#7c3aed"></rect>
      <text x="170" y="188" text-anchor="middle" font-size="14" font-weight="bold" fill="#7c3aed">RNN / LSTM 语言模型</text>
      <text x="170" y="207" text-anchor="middle" font-size="11" fill="currentColor">通过循环状态处理序列上下文</text>

      <rect x="15" y="245" width="310" height="57" rx="9" fill="#0d9488" fill-opacity=".09" stroke="#0d9488"></rect>
      <text x="170" y="268" text-anchor="middle" font-size="14" font-weight="bold" fill="#0d9488">Transformer 语言模型</text>
      <text x="170" y="287" text-anchor="middle" font-size="11" fill="currentColor">利用注意力机制建立上下文关联</text>

      <path d="M170 62 V82 M165 77 L170 82 L175 77" fill="none" stroke="#94a3b8" stroke-width="1.5"></path>

      <path d="M170 142 V162 M165 157 L170 162 L175 157" fill="none" stroke="#94a3b8" stroke-width="1.5"></path>

      <path d="M170 222 V242 M165 237 L170 242 L175 237" fill="none" stroke="#94a3b8" stroke-width="1.5"></path>

      <path d="M170 302 V322 M165 317 L170 322 L175 317" fill="none" stroke="#94a3b8" stroke-width="1.5"></path>

    <rect x="15" y="325" width="310" height="55" rx="9" fill="#d97706" fill-opacity=".1" stroke="#d97706"></rect>
    <text x="170" y="347" text-anchor="middle" font-size="14" font-weight="bold" fill="#d97706">现代大语言模型 LLM</text>
    <text x="170" y="365" text-anchor="middle" font-size="11" fill="currentColor">大规模数据、模型参数与训练计算</text>
  </svg><div class="d-caption">图 2-1：语言模型的主要技术演进路线，非唯一发展路径。</div></div>
```

| 模型类型 | 核心思想 | 主要局限 |
|---|---|---|
| N-gram | 统计相邻词语出现频率 | 难以理解长距离关联 |
| 神经概率语言模型 | 学习词语的向量表示 | 早期模型上下文有限 |
| RNN | 循环传递历史信息 | 长序列学习困难 |
| LSTM | 使用门控机制改善记忆 | 序列计算并行能力有限 |
| Transformer | 使用注意力机制处理上下文 | 长上下文计算和内存成本较高 |

今天的实践会从最简单的 N-gram 模型入手，因为它能够帮助你理解语言模型的概率生成原理，而不需要先掌握复杂的线性代数。

### 2.3 Next Token Prediction：预测下一个 Token

这是本节课最重要的概念。

对于 GPT 一类自回归语言模型，预训练阶段的重要目标就是：根据已经出现的 Token，预测下一个 Token。

Token 可以暂时理解为模型处理文字的基本单位，它可能是一个字、一个词、词语的一部分，或者其他符号。下一节课会专门讲解 Tokenizer。

假设模型接收到以下内容：

```text
员工 需要 重置
```

模型可能产生这样的概率分布：

```widget
<div class="d-box d-card" style=""><p class="d-p"><strong>下一个 Token 的概率分布</strong></p><div class="d-caption">输入：员工 需要 重置……</div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:45px;padding:0;margin:0;"><span style="font-size:.86em;">密码</span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:22px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:65%;height:22px;border-radius:4px;"></div></div><div class="d-box" style="width:40px;padding:0;margin:0;text-align:right;"><span style="font-size:.86em;font-variant-numeric:tabular-nums;">65%</span></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:45px;padding:0;margin:0;"><span style="font-size:.86em;">账号</span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:22px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#94a3b8;width:18%;height:22px;border-radius:4px;"></div></div><div class="d-box" style="width:40px;padding:0;margin:0;text-align:right;"><span style="font-size:.86em;font-variant-numeric:tabular-nums;">18%</span></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:45px;padding:0;margin:0;"><span style="font-size:.86em;">设备</span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:22px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#94a3b8;width:9%;height:22px;border-radius:4px;"></div></div><div class="d-box" style="width:40px;padding:0;margin:0;text-align:right;"><span style="font-size:.86em;font-variant-numeric:tabular-nums;">9%</span></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:45px;padding:0;margin:0;"><span style="font-size:.86em;">权限</span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:22px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#94a3b8;width:5%;height:22px;border-radius:4px;"></div></div><div class="d-box" style="width:40px;padding:0;margin:0;text-align:right;"><span style="font-size:.86em;font-variant-numeric:tabular-nums;">5%</span></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:45px;padding:0;margin:0;"><span style="font-size:.86em;">其他</span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:22px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#94a3b8;width:3%;height:22px;border-radius:4px;"></div></div><div class="d-box" style="width:40px;padding:0;margin:0;text-align:right;"><span style="font-size:.86em;font-variant-numeric:tabular-nums;">3%</span></div></div><div class="d-caption">教学模拟数据，并非某个真实大模型的实测输出。</div></div>
```

模型不会直接从数据库中查找一句完整答案，而是根据输入上下文计算后续 Token 的分布。

如果选择了「密码」，它会把这个 Token 加入当前序列，然后继续预测下一个 Token。

这个过程叫作**自回归生成（Autoregressive Generation）**。

### 2.4 自回归生成是如何运行的？

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;justify-content:between;"><p class="d-p"><strong>自回归生成模拟器</strong></p><div class="d-caption">步骤 1 / 5</div></div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">当前上下文</div><div class="d-row" style="flex-wrap:wrap;gap:calc(var(--d-unit)*1);"><div class="d-box d-border" style="background:var(--d-panel);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-weight:600;">员工</span></div><div class="d-box d-border" style="border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="color:#0d9488;font-weight:600;">?</span></div></div></div><div class="d-box d-center" style="text-align:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>语言模型</strong></p><div class="d-caption">计算下一个 Token 的概率</div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:55px;padding:0;margin:0;"><span style="font-size:.86em;">需要</span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:14px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:65%;height:14px;border-radius:4px;"></div></div><span style="font-size:.86em;">65%</span></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:55px;padding:0;margin:0;"><span style="font-size:.86em;">正在</span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:14px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#94a3b8;width:20%;height:14px;border-radius:4px;"></div></div><span style="font-size:.86em;">20%</span></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:55px;padding:0;margin:0;"><span style="font-size:.86em;">已经</span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:14px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#94a3b8;width:15%;height:14px;border-radius:4px;"></div></div><span style="font-size:.86em;">15%</span></div><div class="d-box d-border" style="background:var(--d-panel);border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-caption">本轮选择（贪心解码示例）</div><div class="d-title" style="font-size:1.28em">需要</div><span style="font-size:.86em;">将选中的 Token 追加到上下文，再进行下一轮预测。</span></div><div class="d-row" style=""><button class="d-btn d-btn-outline" type="button" disabled data-bsid="b1">上一步</button><button class="d-btn d-btn-block" type="button"  data-bsid="b2">生成下一个 Token</button></div><div class="d-caption">概率与 Token 切分均为教学简化示例。</div></div>
```

实际模型生成文本时，通常会持续执行以下逻辑：

```python
tokens = encode(prompt)

while not should_stop(tokens):
    logits = model(tokens)
    next_token = sample(logits)
    tokens.append(next_token)

return decode(tokens)
```

这里的 `model()` 是对模型推理过程的简化表达，实际实现通常会使用 KV Cache 等技术，避免每次都重复计算所有历史 Token。

这也解释了为什么你使用 ChatGPT 或 Codex 时，经常会看到文字逐步出现在屏幕上：服务端可以在生成过程中持续向客户端传输结果。

---

## 三、模型是怎样学会预测的？

### 3.1 训练数据如何变成训练任务？

假设训练语料中有一句话：

```text
员工 需要 重置 密码
```

我们可以从这一句话中构造多个预测任务。

| 已知上下文 | 正确预测目标 |
|---|---|
| BOS（开始标记） | 员工 |
| 员工 | 需要 |
| 员工 需要 | 重置 |
| 员工 需要 重置 | 密码 |
| 员工 需要 重置 密码 | EOS（结束标记） |

这种训练方式的重要优势是：不需要人工逐条为文本标注答案，文本本身就提供了预测目标。

这属于**自监督学习（Self-supervised Learning）**的一种形式。

现代自回归语言模型在训练时，可以借助因果注意力掩码，在一次前向计算中并行计算多个位置的预测损失，而不是像实际生成时一样逐个 Token 运行。

### 3.2 模型预测错误后，如何改进？

假设正确答案是「密码」，但模型最初只给它分配了 10% 的概率。

训练算法会计算预测结果与正确目标之间的差距。常用的目标函数是交叉熵损失。

对于单个正确目标：

$$
L=-\ln P(\text{正确 Token})
$$

```widget
<div class="d-box d-card" style=""><p class="d-p"><strong>交叉熵损失实验</strong></p><div class="d-row" style="align-items:center;justify-content:between;"><div class="d-caption">正确 Token 的预测概率</div><div class="d-title" style="font-size:1.28em">10%</div></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">0.1</span></div><input type="range" class="d-slider-input" min="0.01" max="0.99" step="0.01" value="0.1" style="--fill:9.18%" data-sid="c1" aria-label="滑块"/></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">交叉熵损失</div>
      <div class="d-title" style="font-size:1.55em">2.3026</div>
    </div><div class="d-grid-item">
      <div class="d-caption">训练目标</div>
      <strong>降低损失</strong>
    </div></div><svg viewBox="0 0 320 145" width="100%">

      <line x1="35" y1="120" x2="305" y2="120" stroke="currentColor" stroke-opacity=".12"></line>
      <text x="25" y="124" font-size="10" fill="currentColor" text-anchor="end">0</text>

      <line x1="35" y1="97" x2="305" y2="97" stroke="currentColor" stroke-opacity=".12"></line>
      <text x="25" y="101" font-size="10" fill="currentColor" text-anchor="end">1</text>

      <line x1="35" y1="74" x2="305" y2="74" stroke="currentColor" stroke-opacity=".12"></line>
      <text x="25" y="78" font-size="10" fill="currentColor" text-anchor="end">2</text>

      <line x1="35" y1="51" x2="305" y2="51" stroke="currentColor" stroke-opacity=".12"></line>
      <text x="25" y="55" font-size="10" fill="currentColor" text-anchor="end">3</text>

      <line x1="35" y1="28" x2="305" y2="28" stroke="currentColor" stroke-opacity=".12"></line>
      <text x="25" y="32" font-size="10" fill="currentColor" text-anchor="end">4</text>

    <path d="M37.7,14.081085722273912 L40.4,30.02347087515264 L43.1,39.34916836164042 L45.8,45.96585602803138 L48.5,51.09815770825821 L51.2,55.291553514519165 L53.900000000000006,58.837019150546105 L56.6,61.908241180910125 L59.3,64.61725100100695 L62,67.04054286113696 L64.7,69.23267699663643 L67.4,71.23393866739791 L70.1,73.07492094388925 L72.80000000000001,74.77940430342485 L75.5,76.36624034762474 L78.2,77.85062633378887 L80.9,79.24499263556687 L83.6,80.55963615388569 L86.3,81.80318224310203 L89,82.9829280140157 L91.69999999999999,84.10510178991262 L94.4,85.17506214951516 L97.1,86.19745268864435 L99.8,87.17632382027665 L102.5,88.11522969424252 L105.2,89.01730609676798 L107.9,89.88533364037346 L110.60000000000001,90.72178945630358 L113.3,91.5288898119628 L116,92.30862550050347 L118.7,93.06279142543227 L121.4,93.79301148666761 L124.10000000000001,94.50075963600294 L126.80000000000001,95.18737778844562 L129.5,95.85409113653041 L132.2,96.50202130676442 L134.9,97.13219771309106 L137.6,97.74556739598077 L140.3,98.34300358325576 L143,98.92531316689443 L145.7,99.49324325647298 L148.39999999999998,100.04748694279137 L151.1,100.58868838322583 L153.8,101.11744730239391 L156.5,101.63432298699125 L159.2,102.13983784152309 L161.89999999999998,102.63448056160524 L164.6,103.11870897315539 L167.3,103.59295257881831 L170,104.05761484712126 L172.7,104.51307527493339 L175.4,104.95969124964672 L178.1,105.3977997339727 L180.8,105.82771879325222 L183.5,106.24974898262073 L186.20000000000002,106.66417460918234 L188.89999999999998,107.07126488246855 L191.6,107.47127496484154 L194.29999999999998,107.86444693210544 L197,108.25101065338221 L199.7,108.63118459826006 L202.4,109.00517657831101 L205.1,109.37318442927915 L207.8,109.73539663954635 L210.5,110.09199292987356 L213.20000000000002,110.44314478888168 L215.9,110.78901596826611 L218.60000000000002,111.12976294132436 L221.29999999999998,111.46553532801086 L224,111.79647628940916 L226.7,112.12272289422415 L229.4,112.44440645964318 L232.1,112.7616528686869 L234.8,113.0745828659698 L237.5,113.38331233360904 L240.2,113.68795254885951 L242.9,113.98861042490863 L245.6,114.28538873613451 L248.3,114.57838632901539 L251,114.86769831977318 L253.70000000000002,115.15341627973999 L256.4,115.43562840935172 L259.1,115.71441970159565 L261.79999999999995,115.98987209567011 L264.5,116.26206462155118 L267.2,116.53107353610457 L269.9,116.79697245132932 L272.6,117.05983245527264 L275.3,117.31972222611311 L278,117.57670813987 L280.70000000000005,117.83085437216145 L283.4,118.08222299440183 L286.1,118.33087406479879 L288.79999999999995,118.57686571448399 L291.5,118.82025422908633 L294.2,119.06109412603413 L296.9,119.29943822785171 L299.6,119.53533773169706 L302.3,119.76884227536947" stroke="#0d9488" stroke-width="2.5" fill="none"></path>
    <line x1="62" y1="10" x2="62" y2="120" stroke="#64748b" stroke-dasharray="3 3"></line>
    <circle cx="62" cy="67.04054286113696" r="5" fill="#0d9488"></circle>
    <text x="35" y="138" font-size="10" fill="currentColor">0%</text>
    <text x="305" y="138" font-size="10" fill="currentColor" text-anchor="end">100%</text>
  </svg><div class="d-caption">正确目标的概率越高，损失越低。训练过程通过优化算法调整模型参数，而非直接修改这一个概率。</div></div>
```

模型训练的基本过程如下。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 265" width="100%">

      <rect x="25" y="5" width="245" height="43" rx="7" fill="#2563eb" fill-opacity=".07" stroke="#2563eb"></rect>
      <text x="147" y="22" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">训练语料</text>
      <text x="147" y="37" font-size="10" text-anchor="middle" fill="currentColor">构造上下文与目标 Token</text>

      <rect x="25" y="57" width="245" height="43" rx="7" fill="#2563eb" fill-opacity=".07" stroke="#2563eb"></rect>
      <text x="147" y="74" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">前向计算</text>
      <text x="147" y="89" font-size="10" text-anchor="middle" fill="currentColor">计算模型预测概率</text>

      <rect x="25" y="109" width="245" height="43" rx="7" fill="#2563eb" fill-opacity=".07" stroke="#2563eb"></rect>
      <text x="147" y="126" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">计算损失</text>
      <text x="147" y="141" font-size="10" text-anchor="middle" fill="currentColor">预测结果与真实目标的差距</text>

      <rect x="25" y="161" width="245" height="43" rx="7" fill="#2563eb" fill-opacity=".07" stroke="#2563eb"></rect>
      <text x="147" y="178" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">反向传播</text>
      <text x="147" y="193" font-size="10" text-anchor="middle" fill="currentColor">计算参数对应的梯度</text>

      <rect x="25" y="213" width="245" height="43" rx="7" fill="#2563eb" fill-opacity=".07" stroke="#2563eb"></rect>
      <text x="147" y="230" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">优化器更新参数</text>
      <text x="147" y="245" font-size="10" text-anchor="middle" fill="currentColor">降低后续训练的损失</text>

      <path d="M147 48 V57 M143 53 L147 57 L151 53" fill="none" stroke="#64748b"></path>

      <path d="M147 100 V109 M143 105 L147 109 L151 105" fill="none" stroke="#64748b"></path>

      <path d="M147 152 V161 M143 157 L147 161 L151 157" fill="none" stroke="#64748b"></path>

      <path d="M147 204 V213 M143 209 L147 213 L151 209" fill="none" stroke="#64748b"></path>

    <path d="M270 235 H320 V78 H270 M276 73 L270 78 L276 83" fill="none" stroke="#0d9488" stroke-width="1.5"></path>
    <text x="311" y="155" font-size="10" fill="#0d9488" text-anchor="middle" transform="rotate(-90 311 155)">重复训练</text>
  </svg><div class="d-caption">图 3-1：神经语言模型训练过程简化示意。</div></div>
```

经过大量训练之后，模型参数中逐渐形成了对语言结构、语义关联、代码模式以及各种知识的表示。

需要特别注意：模型参数并不是一个可以精确查询的关系型数据库。模型可能记住部分训练内容，但它并不能保证准确复现所有事实。

---

## 四、Transformer 为什么重要？

2017 年发表的论文《Attention Is All You Need》提出了 Transformer 架构。

在现代主流自回归大语言模型中，Transformer 或其变体承担了处理上下文、建立 Token 之间关联的重要工作。

### 4.1 Attention 解决了什么问题？

考虑下面两句话：

> 员工提交了数据库权限申请，因为他需要查询销售报表。

> 员工提交了数据库权限申请，因为它需要主管审批。

第一句话中的「他」指向员工；第二句话中的「它」更可能指向权限申请。

模型需要结合上下文理解这些关联，而不仅仅是统计相邻词语出现的次数。

注意力机制允许模型根据当前 Token 的表示，对上下文中其他 Token 的表示进行加权聚合。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 215" width="100%">

      <rect x="8" y="20" width="56" height="32" rx="6" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="36" y="40" text-anchor="middle" font-size="12" fill="currentColor">员工</text>

      <rect x="75" y="20" width="56" height="32" rx="6" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="103" y="40" text-anchor="middle" font-size="12" fill="currentColor">提交</text>

      <rect x="142" y="20" width="56" height="32" rx="6" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="170" y="40" text-anchor="middle" font-size="12" fill="currentColor">权限</text>

      <rect x="209" y="20" width="56" height="32" rx="6" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="237" y="40" text-anchor="middle" font-size="12" fill="currentColor">申请</text>

      <rect x="276" y="20" width="56" height="32" rx="6" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="304" y="40" text-anchor="middle" font-size="12" fill="currentColor">他</text>

      <path d="M36 53 Q36 110 304 155" fill="none" stroke="#0d9488" stroke-width="5" stroke-opacity="0.8500000000000001"></path>
      <text x="36" y="69" text-anchor="middle" font-size="10" fill="#0d9488">65%</text>

      <path d="M103 53 Q103 110 304 155" fill="none" stroke="#0d9488" stroke-width="1" stroke-opacity="0.25"></path>
      <text x="103" y="69" text-anchor="middle" font-size="10" fill="#0d9488">5%</text>

      <path d="M170 53 Q170 110 304 155" fill="none" stroke="#0d9488" stroke-width="2" stroke-opacity="0.30000000000000004"></path>
      <text x="170" y="69" text-anchor="middle" font-size="10" fill="#0d9488">10%</text>

      <path d="M237 53 Q237 110 304 155" fill="none" stroke="#0d9488" stroke-width="2" stroke-opacity="0.35"></path>
      <text x="237" y="69" text-anchor="middle" font-size="10" fill="#0d9488">15%</text>

      <path d="M304 53 Q304 110 304 155" fill="none" stroke="#0d9488" stroke-width="1" stroke-opacity="0.25"></path>
      <text x="304" y="69" text-anchor="middle" font-size="10" fill="#0d9488">5%</text>

    <rect x="265" y="155" width="68" height="35" rx="7" fill="#0d9488" fill-opacity=".13" stroke="#0d9488"></rect>
    <text x="299" y="177" text-anchor="middle" font-size="11" fill="currentColor">他 · 新表示</text>
    <text x="170" y="207" text-anchor="middle" font-size="10" fill="currentColor">根据注意力权重聚合上下文信息</text>
  </svg><div class="d-caption">图 4-1：单个注意力头的教学示意。权重为虚构数据，真实注意力权重不能直接等同于语义解释。</div></div>
```

### 4.2 Q、K、V 是什么？

Attention 中有三个重要概念：

| 概念 | 英文 | 直观理解 |
|---|---|---|
| Q | Query | 当前表示需要匹配什么信息 |
| K | Key | 用于计算信息匹配程度的表示 |
| V | Value | 实际参与加权聚合的信息 |

你可以暂时将它类比为数据库检索过程：Query 与 Key 计算匹配程度，再根据匹配程度聚合 Value。

但这种类比并不完全等价。Attention 通常不是数据库的精确查询，而是连续向量之间的数学计算。

Transformer 中经典的缩放点积注意力公式为：

$$
\operatorname{Attention}(Q,K,V)
=\operatorname{softmax}
\left(\frac{QK^\top}{\sqrt{d_k}}\right)V
$$

其中：

- $QK^\top$：计算 Query 与 Key 之间的匹配分数。
- $\sqrt{d_k}$：缩放分数，缓解维度增大导致数值过大的问题。
- Softmax：将分数转换成归一化权重。
- $V$：按照权重聚合信息。

你暂时不需要手写完整的 Transformer，但应该知道模型不是简单地根据关键词查找答案，而是在多层神经网络中不断更新 Token 的表示。

### 4.3 一次大模型推理的内部流程

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 2);"><svg viewBox="0 0 340 430" width="100%">

      <rect x="35" y="5" width="270" height="45" rx="8" fill="#64748b" fill-opacity=".09" stroke="#64748b"></rect>
      <text x="170" y="23" font-size="13" font-weight="bold" text-anchor="middle" fill="#64748b">输入文本</text>
      <text x="170" y="39" font-size="10" text-anchor="middle" fill="currentColor">员工需要重置密码</text>

      <rect x="35" y="65" width="270" height="45" rx="8" fill="#2563eb" fill-opacity=".09" stroke="#2563eb"></rect>
      <text x="170" y="83" font-size="13" font-weight="bold" text-anchor="middle" fill="#2563eb">Tokenizer</text>
      <text x="170" y="99" font-size="10" text-anchor="middle" fill="currentColor">将文本转换为 Token ID</text>

      <rect x="35" y="125" width="270" height="45" rx="8" fill="#7c3aed" fill-opacity=".09" stroke="#7c3aed"></rect>
      <text x="170" y="143" font-size="13" font-weight="bold" text-anchor="middle" fill="#7c3aed">Embedding 与位置信息</text>
      <text x="170" y="159" font-size="10" text-anchor="middle" fill="currentColor">转换为模型可处理的向量表示</text>

    <rect x="25" y="185" width="290" height="104" rx="10" fill="#0d9488" fill-opacity=".08" stroke="#0d9488"></rect>
    <text x="170" y="203" text-anchor="middle" font-size="13" font-weight="bold" fill="#0d9488">多层 Transformer Block</text>
    <rect x="42" y="215" width="256" height="25" rx="5" fill="#0d9488" fill-opacity=".13" stroke="#0d9488"></rect>
    <text x="170" y="232" text-anchor="middle" font-size="11" fill="currentColor">因果自注意力机制</text>
    <rect x="42" y="248" width="256" height="25" rx="5" fill="#0d9488" fill-opacity=".13" stroke="#0d9488"></rect>
    <text x="170" y="265" text-anchor="middle" font-size="11" fill="currentColor">前馈网络、归一化、残差连接</text>

      <rect x="35" y="305" width="270" height="45" rx="8" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
      <text x="170" y="323" font-size="13" font-weight="bold" text-anchor="middle" fill="#d97706">输出投影层</text>
      <text x="170" y="339" font-size="10" text-anchor="middle" fill="currentColor">计算词表对应的 Logits</text>

      <rect x="35" y="365" width="270" height="45" rx="8" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
      <text x="170" y="383" font-size="13" font-weight="bold" text-anchor="middle" fill="#d97706">解码策略</text>
      <text x="170" y="399" font-size="10" text-anchor="middle" fill="currentColor">Softmax / Temperature / Sampling</text>

      <path d="M170 50 V65 M165 60 L170 65 L175 60" fill="none" stroke="#64748b"></path>

      <path d="M170 110 V125 M165 120 L170 125 L175 120" fill="none" stroke="#64748b"></path>

      <path d="M170 170 V185 M165 180 L170 185 L175 180" fill="none" stroke="#64748b"></path>

      <path d="M170 289 V305 M165 300 L170 305 L175 300" fill="none" stroke="#64748b"></path>

      <path d="M170 350 V365 M165 360 L170 365 L175 360" fill="none" stroke="#64748b"></path>

  </svg><div class="d-caption">图 4-2：典型 Decoder-only Transformer 推理架构。不同模型的具体实现存在差异。</div></div>
```

---

## 五、Logits、Softmax 与文本采样

这部分知识会直接影响你以后开发 Agent 时的模型参数配置。

### 5.1 什么是 Logits？

模型最后输出的通常不是一句完整的话，而是词表中各个 Token 对应的未归一化分数，也就是 Logits。

例如：

| 候选 Token | Logit |
|---|---|
| 密码 | 3.0 |
| 账号 | 2.0 |
| 设备 | 1.0 |
| 权限 | 0.0 |
| 苹果 | -1.0 |

Logit 可以是正数，也可以是负数。它本身不是概率。

### 5.2 什么是 Softmax？

Softmax 将一组分数转换为概率分布。

$$
P_i=\frac{e^{z_i}}{\sum_j e^{z_j}}
$$

经过转换之后，所有候选 Token 的概率之和等于 1。

### 5.3 Temperature：为什么同一个问题有不同答案？

Temperature（温度）通过缩放 Logits 改变概率分布。

$$
P_i=\frac{e^{z_i/T}}{\sum_j e^{z_j/T}}
$$

其中 $T$是 Temperature。

较低的 Temperature 会让高分 Token 更容易被选择；较高的 Temperature 会让低分 Token 获得更多被采样的机会。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">大模型采样参数实验室</div><div class="d-caption">固定 Logits，观察解码参数如何改变生成概率。</div><div class="d-row" style="align-items:center;justify-content:between;"><span class="d-label">Temperature</span><div class="d-title" style="font-size:1.14em">1.0</div></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">1</span></div><input type="range" class="d-slider-input" min="0.1" max="2" step="0.1" value="1" style="--fill:47.37%" data-sid="c1" aria-label="滑块"/><div class="d-slider-marks"><span class="d-slider-mark" style="left:0%">保守</span><span class="d-slider-mark" style="left:47.36842105263158%">原始</span><span class="d-slider-mark" style="left:100%">更多样</span></div></div><span class="d-label">Top-K：保留概率最高的 K 个候选项</span><div class="d-seg" data-sid="c2"><button class="d-seg-btn" type="button" data-sid="c2" data-val="1">1</button><button class="d-seg-btn" type="button" data-sid="c2" data-val="2">2</button><button class="d-seg-btn" type="button" data-sid="c2" data-val="3">3</button><button class="d-seg-btn sel" type="button" data-sid="c2" data-val="5">5</button></div><div class="d-row" style="align-items:center;justify-content:between;"><span class="d-label">Top-P：累计概率阈值</span><div class="d-title" style="font-size:1.14em">1.00</div></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">1</span></div><input type="range" class="d-slider-input" min="0.1" max="1" step="0.05" value="1" style="--fill:100.00%" data-sid="c3" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="font-size:.86em;font-weight:600;">密码</span><div class="d-caption">Logit: 3.0</div><div style="flex:1;min-width:4px"></div><span style="color:default;font-size:.86em;font-variant-numeric:tabular-nums;">63.64%</span></div><div class="d-box d-bar" style="background:var(--d-track);height:18px;border-radius:4px;"><div class="d-box d-bar" style="background:#0d9488;width:63.64086465588308%;height:18px;border-radius:4px;"></div></div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="font-size:.86em;font-weight:600;">账号</span><div class="d-caption">Logit: 2.0</div><div style="flex:1;min-width:4px"></div><span style="color:default;font-size:.86em;font-variant-numeric:tabular-nums;">23.41%</span></div><div class="d-box d-bar" style="background:var(--d-track);height:18px;border-radius:4px;"><div class="d-box d-bar" style="background:#64748b;width:23.412165725273663%;height:18px;border-radius:4px;"></div></div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="font-size:.86em;font-weight:600;">设备</span><div class="d-caption">Logit: 1.0</div><div style="flex:1;min-width:4px"></div><span style="color:default;font-size:.86em;font-variant-numeric:tabular-nums;">8.61%</span></div><div class="d-box d-bar" style="background:var(--d-track);height:18px;border-radius:4px;"><div class="d-box d-bar" style="background:#64748b;width:8.61285444362687%;height:18px;border-radius:4px;"></div></div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="font-size:.86em;font-weight:600;">权限</span><div class="d-caption">Logit: 0.0</div><div style="flex:1;min-width:4px"></div><span style="color:default;font-size:.86em;font-variant-numeric:tabular-nums;">3.17%</span></div><div class="d-box d-bar" style="background:var(--d-track);height:18px;border-radius:4px;"><div class="d-box d-bar" style="background:#64748b;width:3.168492079612427%;height:18px;border-radius:4px;"></div></div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="font-size:.86em;font-weight:600;">苹果</span><div class="d-caption">Logit: -1.0</div><div style="flex:1;min-width:4px"></div><span style="color:default;font-size:.86em;font-variant-numeric:tabular-nums;">1.17%</span></div><div class="d-box d-bar" style="background:var(--d-track);height:18px;border-radius:4px;"><div class="d-box d-bar" style="background:#64748b;width:1.1656230956039606%;height:18px;border-radius:4px;"></div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;justify-content:between;"><div class="d-caption">参与采样的候选 Token</div><p class="d-p"><strong>5 / 5</strong></p></div><button class="d-btn d-btn-outline d-btn-block" type="button"  data-bsid="b4">重置参数</button><div class="d-caption">本实验依次执行温度缩放、Top-K、Top-P 和概率重新归一化。实际推理引擎的处理顺序及支持参数可能不同。</div></div>
```

请亲自完成三个实验：

| 实验 | 参数 | 观察现象 |
|---|---|---|
| 保守生成 | T=0.1，K=5，P=1 | 概率集中于最高分 Token |
| 多样化生成 | T=2，K=5，P=1 | 其他 Token 获得更多机会 |
| 限制候选范围 | T=1，K=2，P=1 | 只剩两个候选 Token |

### 5.4 企业应用应该怎样配置？

| 应用场景 | 可尝试的 Temperature 起点 |
|---|---|
| 工单分类 | 0–0.2 |
| 结构化信息提取 | 0–0.2 |
| SQL 生成 | 0–0.2 |
| 企业知识库问答 | 0–0.3 |
| 普通客服对话 | 0.3–0.7 |
| 创意文案生成 | 0.7–1.0 |

这些只是初始实验建议，不是统一行业标准。部分模型不支持调整 Temperature，具体取值还需要根据模型能力和业务评测确定。

尤其需要记住：

**低 Temperature 不代表事实正确，高 Temperature 也不代表模型更聪明。即使 Temperature 为 0，也不能保证所有服务端推理结果完全可复现。**

---

## 六、为什么大语言模型会产生幻觉？

假设你向模型提出一个问题：

> 公司员工申请数据库权限需要经过哪些审批？

如果模型没有获得公司的真实制度，它仍然可能生成一段非常流畅的答案：

```text
员工提交申请后，需要依次经过直属主管、
部门负责人以及信息安全部门审批。
```

这个答案在语言上合理，但不一定符合公司的真实规定。

原因在于语言模型的预训练目标主要是预测文本，而不是保证生成内容与外部世界的事实完全一致。

幻觉可能来自多个因素，包括训练数据错误、知识缺失、上下文不足、错误关联以及生成过程中的误差累积。

**语言合理性与事实正确性是两个不同维度**

```svg
<svg viewBox="0 0 340 250" width="100%">
    <rect x="42" y="10" width="140" height="100" fill="#d97706" fill-opacity=".10"></rect>
    <rect x="182" y="10" width="140" height="100" fill="#16a34a" fill-opacity=".10"></rect>
    <rect x="42" y="110" width="140" height="100" fill="#dc2626" fill-opacity=".07"></rect>
    <rect x="182" y="110" width="140" height="100" fill="#2563eb" fill-opacity=".07"></rect>
    <path d="M42 10 V210 H322 M182 10 V210 M42 110 H322" fill="none" stroke="currentColor" stroke-opacity=".35"></path>
    <text x="112" y="49" text-anchor="middle" font-size="13" font-weight="bold" fill="#d97706">流畅的幻觉</text>
    <text x="112" y="69" text-anchor="middle" font-size="10" fill="currentColor">说得很像真的</text>
    <text x="252" y="49" text-anchor="middle" font-size="13" font-weight="bold" fill="#16a34a">理想答案</text>
    <text x="252" y="69" text-anchor="middle" font-size="10" fill="currentColor">准确且表达清晰</text>
    <text x="112" y="153" text-anchor="middle" font-size="13" fill="#dc2626">低质量错误</text>
    <text x="252" y="153" text-anchor="middle" font-size="13" fill="#2563eb">正确但难读</text>
    <text x="182" y="239" text-anchor="middle" font-size="12" fill="currentColor">事实正确性 →</text>
    <text x="15" y="110" transform="rotate(-90 15 110)" text-anchor="middle" font-size="12" fill="currentColor">语言流畅度 →</text>
  </svg>
```

图 6-1：语言模型生成质量的两个独立评价维度。

这就是为什么企业 Agent 不能仅仅依靠一个大模型完成所有工作。

未来我们会通过 RAG、工具调用、结构化输出、事实校验、权限控制以及人工审批等机制，降低这些风险。

---

## 七、企业案例：IT 工单处理建议生成器

我们继续使用上一课的 IT 工单场景，让每天的实践逐渐形成一个完整项目。

### 7.1 业务需求

上一课，我们已经实现了一个简单的机器学习分类器，可以将员工工单识别为网络故障或者账号问题。

今天增加一个新的能力：根据工单类别生成处理建议。

假设员工提交工单：

```text
账号 密码 忘记
```

上一课的分类模型输出：

```text
account
```

今天的语言模型根据账号类工单的历史处理语料生成：

```text
请 重置 密码
```

```svg
<svg viewBox="0 0 340 265" width="100%">

      <rect x="25" y="5" width="290" height="45" rx="8" fill="#64748b" fill-opacity=".09" stroke="#64748b"></rect>
      <text x="170" y="23" font-size="13" font-weight="bold" text-anchor="middle" fill="#64748b">员工提交 IT 工单</text>
      <text x="170" y="39" font-size="11" text-anchor="middle" fill="currentColor">账号密码忘记</text>

      <rect x="25" y="65" width="290" height="45" rx="8" fill="#2563eb" fill-opacity=".09" stroke="#2563eb"></rect>
      <text x="170" y="83" font-size="13" font-weight="bold" text-anchor="middle" fill="#2563eb">Day 01：工单分类模型</text>
      <text x="170" y="99" font-size="11" text-anchor="middle" fill="currentColor">分类结果：account</text>

      <rect x="25" y="125" width="290" height="45" rx="8" fill="#0d9488" fill-opacity=".09" stroke="#0d9488"></rect>
      <text x="170" y="143" font-size="13" font-weight="bold" text-anchor="middle" fill="#0d9488">Day 02：语言模型</text>
      <text x="170" y="159" font-size="11" text-anchor="middle" fill="currentColor">根据类别生成处理建议</text>

      <rect x="25" y="185" width="290" height="45" rx="8" fill="#7c3aed" fill-opacity=".09" stroke="#7c3aed"></rect>
      <text x="170" y="203" font-size="13" font-weight="bold" text-anchor="middle" fill="#7c3aed">建议结果</text>
      <text x="170" y="219" font-size="11" text-anchor="middle" fill="currentColor">请重置密码</text>

      <path d="M170 50 V65 M165 60 L170 65 L175 60" fill="none" stroke="#64748b"></path>

      <path d="M170 110 V125 M165 120 L170 125 L175 120" fill="none" stroke="#64748b"></path>

      <path d="M170 170 V185 M165 180 L170 185 L175 180" fill="none" stroke="#64748b"></path>

    <text x="170" y="252" font-size="11" text-anchor="middle" fill="#d97706">只生成建议，不执行密码重置操作</text>
  </svg>
```

这个案例展示了分类模型和生成模型的职责区别：前者输出类别，后者输出文本。

目前系统只具备分类和文本生成能力，还不是一个完整的 Agent。

它不能自行修改密码、访问真实员工账号或绕过身份认证。未来的工具执行层必须独立控制这些权限。

---

## 八、动手实践：从零实现一个语言模型

### 8.1 今天要实现什么？

我们使用 Python 标准库实现一个 Bigram（二元语言模型）。

它根据当前 Token，预测下一个 Token。

与现代大语言模型相比，它只考虑一个 Token 的上下文，不能学习复杂的长距离语义关联。但是它具备完整的语言模型基础流程：

训练语料 → 统计规律 → 计算概率 → 选择 Token → 自回归生成。

### 8.2 环境准备

- Python 3.11+
- 无第三方依赖
- 无需 API Key
- 无需 GPU

```bash
cd ai-agent-course
mkdir -p day02
cd day02

touch language_model.py
touch test_language_model.py
touch demo.py
```

### 8.3 实现语言模型

文件：`language_model.py`

```python
import math
import random
from collections import Counter, defaultdict

BOS = "<BOS>"
EOS = "<EOS>"

def softmax(logits, temperature=1.0):
    if not logits:
        raise ValueError("logits 不能为空")

    if temperature <= 0:
        raise ValueError("temperature 必须大于 0")

    # 减去最大值，避免指数运算溢出
    maximum = max(logits.values())

    weights = {
        token: math.exp(
            (value - maximum) / temperature
        )
        for token, value in logits.items()
    }

    total = sum(weights.values())

    return {
        token: value / total
        for token, value in weights.items()
    }

class BigramLanguageModel:
    def __init__(self):
        self.transitions = defaultdict(Counter)

    def fit(self, sentences):
        self.transitions.clear()

        for sentence in sentences:
            tokens = [
                BOS,
                *sentence.strip().split(),
                EOS,
            ]

            for current, following in zip(
                tokens, tokens[1:]
            ):
                self.transitions[current][following] += 1

        return self

    def next_probs(self, current, temperature=1.0):
        counts = self.transitions.get(current)

        if not counts:
            return {EOS: 1.0}

        # log(count) 经 Softmax 后，
        # 在 T=1 时等价于词频归一化
        logits = {
            token: math.log(count)
            for token, count in counts.items()
        }

        return softmax(logits, temperature)

    def generate(
        self,
        prefix="",
        max_new_tokens=20,
        temperature=1.0,
        seed=42,
    ):
        if temperature < 0:
            raise ValueError("temperature 不能为负数")

        if max_new_tokens < 0:
            raise ValueError("生成长度不能为负数")

        rng = random.Random(seed)
        tokens = prefix.split()
        current = tokens[-1] if tokens else BOS

        for _ in range(max_new_tokens):
            probs = self.next_probs(
                current,
                temperature=temperature or 1.0,
            )

            if temperature == 0:
                following = max(
                    probs, key=probs.get
                )
            else:
                following = rng.choices(
                    list(probs),
                    weights=list(probs.values()),
                    k=1,
                )[0]

            if following == EOS:
                break

            tokens.append(following)
            current = following

        return " ".join(tokens)
```

### 8.4 逐步理解训练过程

假设训练数据如下：

```python
sentences = [
    "请 重置 密码",
    "请 重置 密码",
    "请 重置 账号",
]
```

执行 `fit()` 后，模型会统计相邻 Token 的出现次数。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 190" width="100%">

      <rect x="5" y="76" width="60" height="34" rx="7" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="35" y="98" font-size="12" text-anchor="middle" fill="currentColor">BOS</text>

      <rect x="75" y="76" width="60" height="34" rx="7" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="105" y="98" font-size="12" text-anchor="middle" fill="currentColor">请</text>

      <rect x="145" y="76" width="60" height="34" rx="7" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="175" y="98" font-size="12" text-anchor="middle" fill="currentColor">重置</text>

      <rect x="225" y="20" width="60" height="34" rx="7" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="255" y="42" font-size="12" text-anchor="middle" fill="currentColor">密码</text>

      <rect x="225" y="130" width="60" height="34" rx="7" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="255" y="152" font-size="12" text-anchor="middle" fill="currentColor">账号</text>

    <path d="M65 93 H75 M135 93 H145" stroke="#64748b" stroke-width="1.5"></path>
    <path d="M205 93 Q215 93 225 37" fill="none" stroke="#0d9488" stroke-width="2.5"></path>
    <path d="M205 93 Q215 93 225 147" fill="none" stroke="#64748b" stroke-width="1.5"></path>
    <text x="70" y="84" font-size="9" text-anchor="middle" fill="currentColor">3</text>
    <text x="140" y="84" font-size="9" text-anchor="middle" fill="currentColor">3</text>
    <text x="209" y="48" font-size="11" fill="#0d9488">2</text>
    <text x="209" y="145" font-size="11" fill="currentColor">1</text>
    <rect x="294" y="76" width="42" height="34" rx="6" fill="#64748b" fill-opacity=".1" stroke="#64748b"></rect>
    <text x="315" y="97" text-anchor="middle" font-size="10" fill="currentColor">EOS</text>
    <path d="M285 37 Q315 37 315 76 M285 147 Q315 147 315 110" fill="none" stroke="#64748b"></path>
  </svg><div class="d-caption">图 8-1：Bigram 模型学习到的 Token 转移关系，连线数字表示出现次数。</div></div>
```

其中：

$$
P(\text{密码}|\text{重置})=\frac23
$$

$$
P(\text{账号}|\text{重置})=\frac13
$$

这就是统计语言模型的训练结果。

我们没有编写「遇到重置就输出密码」这样的固定业务规则，而是通过训练语料学习相邻 Token 的概率关系。

### 8.5 编写演示程序

文件：`demo.py`

```python
from language_model import BigramLanguageModel

CORPUS = {
    "account": [
        "请 重置 密码",
        "请 重置 密码",
        "请 重置 账号",
        "请 检查 账号",
    ],
    "network": [
        "请 检查 网络",
        "请 检查 网络",
        "请 检查 VPN",
        "请 重启 路由器",
    ],
}

def suggest(category, temperature=0):
    if category not in CORPUS:
        return "请 转交 人工 处理"

    model = BigramLanguageModel()
    model.fit(CORPUS[category])

    return model.generate(
        prefix="请",
        temperature=temperature,
        max_new_tokens=10,
    )

if __name__ == "__main__":
    model = BigramLanguageModel()
    model.fit(CORPUS["account"])

    print("预测概率：")
    for token, prob in model.next_probs("重置").items():
        print(f"{token}: {prob:.2%}")

    print("\n工单建议：")

    for category in ["account", "network", "unknown"]:
        print(f"{category}: {suggest(category)}")
```

运行：

```bash
python3 demo.py
```

预期输出：

预测概率：
密码: 66.67%
账号: 33.33%

工单建议：
account: 请 重置 密码
network: 请 检查 网络
unknown: 请 转交 人工 处理

这里使用了贪心解码，即每一步选择概率最高的 Token。

需要注意，逐步选择局部概率最高的 Token，并不一定能找到整个序列概率最高的答案。

### 8.6 编写自动化测试

文件：`test_language_model.py`

```python
import unittest

from language_model import (
    BigramLanguageModel,
    softmax,
    EOS,
)
from demo import suggest

class LanguageModelTest(unittest.TestCase):

    def setUp(self):
        self.model = BigramLanguageModel().fit([
            "请 重置 密码",
            "请 重置 密码",
            "请 重置 账号",
        ])

    def test_probability_sum(self):
        probs = self.model.next_probs("重置")
        self.assertAlmostEqual(
            sum(probs.values()), 1.0
        )

    def test_probability_values(self):
        probs = self.model.next_probs("重置")
        self.assertAlmostEqual(
            probs["密码"], 2 / 3
        )

    def test_greedy_generation(self):
        result = self.model.generate(
            prefix="请",
            temperature=0,
        )
        self.assertEqual(result, "请 重置 密码")

    def test_unknown_token(self):
        self.assertEqual(
            self.model.next_probs("打印机"),
            {EOS: 1.0},
        )

    def test_generation_limit(self):
        result = self.model.generate(
            prefix="请",
            max_new_tokens=1,
            temperature=0,
        )
        self.assertEqual(result, "请 重置")

    def test_temperature(self):
        logits = {"A": 2.0, "B": 1.0}
        low = softmax(logits, 0.2)
        high = softmax(logits, 2.0)

        self.assertGreater(low["A"], high["A"])

    def test_reproducible_sampling(self):
        first = self.model.generate(seed=123)
        second = self.model.generate(seed=123)

        self.assertEqual(first, second)

    def test_business_fallback(self):
        self.assertEqual(
            suggest("unknown"),
            "请 转交 人工 处理",
        )

    def test_invalid_temperature(self):
        with self.assertRaises(ValueError):
            softmax({"A": 1.0}, 0)

if __name__ == "__main__":
    unittest.main()
```

运行测试：

```bash
python3 -m unittest -v
```

预期结果为 9 个测试全部通过。

本节提供的代码已经过逻辑检查，但当前没有实际运行测试，因此上述输出属于预期结果，不作为已执行的测试报告。

---

## 九、失败实验：理解语言模型的能力边界

真正理解一种技术，不仅要知道它什么时候有效，还要知道它什么时候会失败。

### 实验 A：训练数据污染

将以下语料加入账号类工单训练数据：

```python
CORPUS["account"].extend(
    ["请 关闭 账号"] * 10
)
```

再次运行：

```python
print(suggest("account"))
```

预期结果：

```text
请 关闭 账号
```

模型可能开始生成不符合实际业务要求的建议。

这说明模型学习到的规律不一定是正确的业务规则。训练数据质量会影响模型行为。

### 实验 B：丢失长距离上下文

使用下面的训练数据：

```python
model = BigramLanguageModel().fit([
    "普通 员工 需要 审批",
    "系统 管理员 需要 验证",
])

print(model.next_probs("需要"))
```

预期结果：

```python
{"审批": 0.5, "验证": 0.5}
```

由于 Bigram 只关注前一个 Token，它无法区分「普通员工需要」和「系统管理员需要」的不同上下文。

Transformer 的优势之一，就是能够利用更广泛的上下文建立关联。

### 实验 C：生成过程陷入循环

```python
model = BigramLanguageModel().fit([
    "检查 网络 检查 网络 检查 网络"
])

print(model.generate(
    prefix="检查",
    temperature=0,
    max_new_tokens=8,
))
```

预期模型不断重复「检查 网络」，直到达到最大生成长度。

这解释了为什么即使是一个简单的生成系统，也需要明确的终止条件。未来 Agent 的控制循环同样需要最大执行步数、超时和失败退出机制。

---

## 十、今日课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;justify-content:between;"><p class="d-p"><strong>必做作业</strong></p><div class="d-caption">0 / 4</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **完成基础语言模型**

      <span style="font-size:.86em;">创建三个 Python 文件，运行演示程序及全部 9 个测试。</span>

      <div class="d-caption">验收：所有测试通过，输出概率符合预期。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **扩展硬件故障语料**

      <span style="font-size:.86em;">增加 hardware 类别，至少编写 6 条处理建议训练语料。</span>

      <div class="d-caption">验收：能够生成硬件处理建议，未知类别仍转人工。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **实现 Top-K 采样**

      <span style="font-size:.86em;">在 generate() 中增加 top_k 参数，只允许概率最高的 K 个候选 Token 参与采样。</span>

      <div class="d-caption">验收：K=1 时结果等价于贪心解码；新增至少两个测试。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **完成三个失败实验**

      <span style="font-size:.86em;">记录训练数据污染、上下文缺失、重复生成的实际结果。</span>

      <div class="d-caption">验收：能够解释每个失败案例的原因。</div>
    </span></label><hr class="d-divider"/><p class="d-p"><strong>选做作业</strong></p><p class="d-p">将 Bigram 升级为 Trigram（三元语言模型），让模型根据前两个 Token 预测下一个 Token。比较两个模型在「普通员工需要审批」实验中的表现。</p></div>
```

### 作业参考实现：Top-K

先尝试独立完成，再查看下面的参考代码。

```python
def apply_top_k(probs, k):
    if not isinstance(k, int) or k < 1:
        raise ValueError("k 必须为正整数")

    ranked = sorted(
        probs.items(),
        key=lambda item: item[1],
        reverse=True,
    )[:k]

    total = sum(p for _, p in ranked)

    return {
        token: p / total
        for token, p in ranked
    }
```

在 `generate()` 的采样步骤之前加入：

```python
probs = apply_top_k(probs, top_k)
```

你还需要自行添加 `top_k` 方法参数，并决定 `None` 是否代表不限制候选数量。

---

## 十一、课后知识自测

提交并查看答案

---

## 十二、本节知识全景图

```svg
<svg viewBox="0 0 340 435" width="100%">
    <rect x="90" y="5" width="160" height="38" rx="8" fill="#64748b" fill-opacity=".1" stroke="#64748b"></rect>
    <text x="170" y="29" text-anchor="middle" font-size="14" font-weight="bold" fill="currentColor">语言模型</text>
    <path d="M170 43 V55 H83 V68 M170 55 H257 V68" fill="none" stroke="#64748b"></path>
    <rect x="8" y="68" width="150" height="40" rx="7" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
    <text x="83" y="92" text-anchor="middle" font-size="13" font-weight="bold" fill="#2563eb">训练阶段</text>
    <rect x="182" y="68" width="150" height="40" rx="7" fill="#0d9488" fill-opacity=".1" stroke="#0d9488"></rect>
    <text x="257" y="92" text-anchor="middle" font-size="13" font-weight="bold" fill="#0d9488">推理阶段</text>

      <rect x="8" y="123" width="150" height="45" rx="6" fill="#2563eb" fill-opacity=".06" stroke="#2563eb"></rect>
      <text x="83" y="141" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">训练语料</text>
      <text x="83" y="156" text-anchor="middle" font-size="10" fill="currentColor">构造预测任务</text>

      <rect x="8" y="183" width="150" height="45" rx="6" fill="#2563eb" fill-opacity=".06" stroke="#2563eb"></rect>
      <text x="83" y="201" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">预测与损失</text>
      <text x="83" y="216" text-anchor="middle" font-size="10" fill="currentColor">交叉熵</text>

      <rect x="8" y="243" width="150" height="45" rx="6" fill="#2563eb" fill-opacity=".06" stroke="#2563eb"></rect>
      <text x="83" y="261" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">优化模型参数</text>
      <text x="83" y="276" text-anchor="middle" font-size="10" fill="currentColor">反向传播与优化器</text>

      <rect x="182" y="123" width="150" height="45" rx="6" fill="#0d9488" fill-opacity=".06" stroke="#0d9488"></rect>
      <text x="257" y="141" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">输入上下文</text>
      <text x="257" y="156" text-anchor="middle" font-size="10" fill="currentColor">Token 与向量表示</text>

      <rect x="182" y="183" width="150" height="45" rx="6" fill="#0d9488" fill-opacity=".06" stroke="#0d9488"></rect>
      <text x="257" y="201" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Transformer</text>
      <text x="257" y="216" text-anchor="middle" font-size="10" fill="currentColor">Attention 等计算</text>

      <rect x="182" y="243" width="150" height="45" rx="6" fill="#0d9488" fill-opacity=".06" stroke="#0d9488"></rect>
      <text x="257" y="261" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">输出 Logits</text>
      <text x="257" y="276" text-anchor="middle" font-size="10" fill="currentColor">候选 Token 分数</text>

      <rect x="182" y="303" width="150" height="45" rx="6" fill="#0d9488" fill-opacity=".06" stroke="#0d9488"></rect>
      <text x="257" y="321" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">解码与采样</text>
      <text x="257" y="336" text-anchor="middle" font-size="10" fill="currentColor">Softmax / T / K / P</text>

      <rect x="182" y="363" width="150" height="45" rx="6" fill="#0d9488" fill-opacity=".06" stroke="#0d9488"></rect>
      <text x="257" y="381" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">生成新 Token</text>
      <text x="257" y="396" text-anchor="middle" font-size="10" fill="currentColor">追加上下文或结束</text>

      <path d="M83 108 V123 M257 108 V123" stroke="#64748b"></path>

      <path d="M83 168 V183 M257 168 V183" stroke="#64748b"></path>

      <path d="M83 228 V243 M257 228 V243" stroke="#64748b"></path>

      <path d="M257 288 V303" stroke="#64748b"></path>

      <path d="M257 348 V363" stroke="#64748b"></path>

    <path d="M158 265 H182" stroke="#2563eb" stroke-dasharray="4 3"></path>
    <rect x="8" y="320" width="150" height="88" rx="7" fill="#d97706" fill-opacity=".09" stroke="#d97706"></rect>
    <text x="83" y="342" text-anchor="middle" font-size="12" font-weight="bold" fill="#d97706">能力边界</text>
    <text x="83" y="361" text-anchor="middle" font-size="10" fill="currentColor">可能产生幻觉</text>
    <text x="83" y="377" text-anchor="middle" font-size="10" fill="currentColor">不保证事实正确</text>
    <text x="83" y="393" text-anchor="middle" font-size="10" fill="currentColor">不具备天然执行权限</text>
    <text x="170" y="428" text-anchor="middle" font-size="11" fill="currentColor">Day 02 · 大语言模型生成原理</text>
  </svg>
```

今天最重要的认知是：大语言模型并不是一个传统的搜索引擎，也不是一个能够保证事实正确的数据库。

它通过训练学习语言及其他数据中的规律，在推理阶段根据上下文计算候选 Token 的分布，再通过解码策略逐步生成内容。

企业 Agent 开发的关键之一，就是将这种概率性的生成能力与确定性的软件工程机制结合起来。

---

## 十三、参考资料与延伸阅读

本节涉及的基础原理可以通过以下论文和技术文档进一步学习。它们是本课的参考阅读资料，但本次没有完成在线逐篇核验，不将其标记为已实时调研的结果。

| 资料 | 对应知识点 |
|---|---|
| [A Neural Probabilistic Language Model（2003）](https://www.jmlr.org/papers/v3/bengio03a.html) | 神经语言模型与词语表示 |
| [Attention Is All You Need（2017）](https://arxiv.org/abs/1706.03762) | Transformer、Q/K/V、注意力机制 |
| [Language Models are Unsupervised Multitask Learners（2019）](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf) | GPT-2 与自回归语言模型 |
| [The Curious Case of Neural Text Degeneration（2019）](https://arxiv.org/abs/1904.09751) | 文本退化与 Top-P 采样 |
| [Hugging Face：Generation strategies](https://huggingface.co/docs/transformers/generation_strategies) | 文本生成与解码策略 |
| [Speech and Language Processing](https://web.stanford.edu/~jurafsky/slp3/) | N-gram、语言模型及自然语言处理基础 |

本课不依赖任何经常变化的模型 SDK 或第三方 API。

---

## 参考答案

1.B、2.C、3.C、4.B、5.C。
