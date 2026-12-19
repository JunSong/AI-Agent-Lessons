---
lesson: 31
week: 5
day: 3
title: "文档分块 Chunking：为什么不能直接把整篇文档向量化？"
duration: "65分钟"
license: CC-BY-NC-SA-4.0
---
# 第 31 课：文档分块 Chunking：为什么不能直接把整篇文档向量化？
```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">W5 · Day3｜企业知识库与 RAG</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计学习时间：65分钟</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>31 / 84</strong></p></div>
```

前两节课，我们学习了 Embedding 和向量相似度，解决了如何将文本转换成向量，以及如何比较向量之间的相关性。

但在真正开发企业知识库时，我们还会遇到一个非常重要的问题：

假设公司有一份200页的员工手册，我们应该将整份手册转换为一个向量，还是每一页转换为一个向量，或者每一段转换为一个向量？

不同的处理方式，会直接影响 Agent 最终回答问题的准确性。

今天我们就来研究 RAG 系统中容易被低估的一个环节：**文档分块（Chunking）。**

## 一、学习目标

- 理解文档分块产生的原因，以及分块粒度如何影响语义检索。
- 掌握固定长度分块、滑动窗口分块、递归分块、语义分块和父子文档检索的原理。
- 使用 Python 从零实现一个具有重叠窗口、来源定位和质量评测能力的文档分块器。

| 学习环节 | 时间 |
|---|---|
| 分块的底层原理 | 15分钟 |
| 五种分块与检索策略 | 15分钟 |
| 企业案例 | 10分钟 |
| Python 实践 | 15分钟 |
| 作业与自测 | 10分钟 |

## 二、为什么需要文档分块？

### 2.1 什么是 Chunk？

Chunk 是从原始文档中切分出来、可以独立处理的内容片段。

Chunking 则是将原始文档拆分为多个内容片段的过程。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 230" width="100%">
    <rect x="12" y="25" width="100" height="180" rx="6" fill="#64748b12" stroke="#94a3b8"></rect>
    <text x="62" y="16" font-size="12" text-anchor="middle" fill="currentColor">员工手册</text>

      <rect x="20" y="38" width="84" height="35" rx="3" fill="#2563eb20"></rect>
      <text x="62" y="51" font-size="10" text-anchor="middle" fill="#2563eb">考勤制度</text>
      <path d="M28 58 H96 M28 64 H85" stroke="#2563eb" opacity=".4"></path>

      <rect x="20" y="79" width="84" height="35" rx="3" fill="#16a34a20"></rect>
      <text x="62" y="92" font-size="10" text-anchor="middle" fill="#16a34a">休假制度</text>
      <path d="M28 99 H96 M28 105 H85" stroke="#16a34a" opacity=".4"></path>

      <rect x="20" y="120" width="84" height="35" rx="3" fill="#d9770620"></rect>
      <text x="62" y="133" font-size="10" text-anchor="middle" fill="#d97706">报销制度</text>
      <path d="M28 140 H96 M28 146 H85" stroke="#d97706" opacity=".4"></path>

      <rect x="20" y="161" width="84" height="35" rx="3" fill="#9333ea20"></rect>
      <text x="62" y="174" font-size="10" text-anchor="middle" fill="#9333ea">离职制度</text>
      <path d="M28 181 H96 M28 187 H85" stroke="#9333ea" opacity=".4"></path>

    <path d="M121 115 H165 M158 109 L165 115 L158 121" stroke="currentColor" fill="none" stroke-width="1.5"></path>
    <text x="143" y="101" font-size="11" text-anchor="middle" fill="currentColor">分块</text>

      <rect x="178" y="25" width="150" height="38" rx="5" fill="#2563eb15" stroke="#2563eb"></rect>
      <text x="188" y="39" font-size="11" fill="#2563eb">Chunk 1 · 考勤制度</text>
      <path d="M188 47 H317 M188 54 H280" stroke="#2563eb" opacity=".35"></path>

      <rect x="178" y="73" width="150" height="38" rx="5" fill="#16a34a15" stroke="#16a34a"></rect>
      <text x="188" y="87" font-size="11" fill="#16a34a">Chunk 2 · 休假制度</text>
      <path d="M188 95 H317 M188 102 H280" stroke="#16a34a" opacity=".35"></path>

      <rect x="178" y="121" width="150" height="38" rx="5" fill="#d9770615" stroke="#d97706"></rect>
      <text x="188" y="135" font-size="11" fill="#d97706">Chunk 3 · 报销制度</text>
      <path d="M188 143 H317 M188 150 H280" stroke="#d97706" opacity=".35"></path>

      <rect x="178" y="169" width="150" height="38" rx="5" fill="#9333ea15" stroke="#9333ea"></rect>
      <text x="188" y="183" font-size="11" fill="#9333ea">Chunk 4 · 离职制度</text>
      <path d="M188 191 H317 M188 198 H280" stroke="#9333ea" opacity=".35"></path>

  </svg><div class="d-caption">原始文档被拆分为多个可以独立向量化、检索和引用的内容单元。</div></div>
```

从软件开发的角度看，可以将 Chunk 理解为知识库中的最小检索记录。它通常不仅包含文本，还包含来源、文档版本、章节、位置和访问权限等元数据。

### 2.2 为什么不直接向量化整篇文档？

主要有四个原因。

**原因一：Embedding 模型存在输入长度限制。**

Embedding 模型也有自己的最大输入 Token 数量。超过限制的文本可能被拒绝或者截断，具体行为取决于模型和接口实现。

因此，即使不考虑检索质量，特别长的文档也可能无法一次完成向量化。

**原因二：多个主题会稀释向量的语义表达。**

假设员工手册包含考勤、休假、报销、晋升等大量不同主题。如果只生成一个向量，这个向量需要同时表示多个主题，很难保留每个细节的检索辨识度。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">整篇向量化与分块向量化</div><div class="d-caption">方案 A：整篇文档只生成一个向量</div><div class="d-row" style="align-items:center;"><div class="d-box d-border d-col" style="border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><div class="d-box d-center" style="background:#2563eb20;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">考勤</span></div><div class="d-box d-center" style="background:#16a34a20;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">休假</span></div><div class="d-box d-center" style="background:#d9770620;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">报销</span></div><div class="d-box d-center" style="background:#9333ea20;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">晋升</span></div><div class="d-box d-center" style="background:#dc262620;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">离职</span></div></div><span class="d-icon">→</span><div class="d-box d-col d-center" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 3);"><span class="d-icon">🔢</span><p class="d-p"><strong>一个综合向量</strong></p><div class="d-caption">多个主题混合表达</div></div></div><hr class="d-divider"/><div class="d-caption">方案 B：每个内容片段独立生成向量</div><div class="d-row" style="align-items:center;"><div class="d-box d-col d-center" style="background:#2563eb20;border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">考勤</p></div><span class="d-icon" style="font-size:0.9em;">→</span><div class="d-box d-border d-col d-center" style="border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Vector 1</span></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-col d-center" style="background:#16a34a20;border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">休假</p></div><span class="d-icon" style="font-size:0.9em;">→</span><div class="d-box d-border d-col d-center" style="border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Vector 2</span></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-col d-center" style="background:#d9770620;border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">报销</p></div><span class="d-icon" style="font-size:0.9em;">→</span><div class="d-box d-border d-col d-center" style="border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Vector 3</span></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-col d-center" style="background:#9333ea20;border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">晋升</p></div><span class="d-icon" style="font-size:0.9em;">→</span><div class="d-box d-border d-col d-center" style="border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Vector 4</span></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-col d-center" style="background:#dc262620;border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">离职</p></div><span class="d-icon" style="font-size:0.9em;">→</span><div class="d-box d-border d-col d-center" style="border-radius:4px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Vector 5</span></div></div><div class="d-caption">分块使检索系统有机会定位更具体的主题，但不保证一定提高检索质量。</div></div>
```

**原因三：整篇文档会浪费 LLM 的上下文空间。**

用户只想知道差旅住宿报销标准，却将200页员工手册全部交给 LLM，不仅增加输入 Token 成本，还可能引入大量无关信息，干扰模型寻找正确证据。

**原因四：分块可以提高引用溯源的精确程度。**

相比于告诉用户“答案来自员工手册”，企业系统更应该明确指出答案来自哪一章、哪一条规定、哪个版本。

这对财务、合规、审计等企业场景尤其重要。

## 三、分块大小与检索质量之间的关系

分块并不是越小越好，也不是越大越好。

假设原文如下：

> 员工因公出差，住宿费按城市等级执行。一线城市每晚最高600元，二线城市每晚最高400元。超过标准的费用须提前获得部门负责人审批，否则超出部分原则上不予报销。

如果分块过小，可能得到以下结果：

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">分块过小：规则与条件被拆散</div><div class="d-row" style="align-items:center;"><div class="d-caption">1</div><div class="d-box d-border d-col" style="border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">员工因公出差，住宿费按城市等级执行。</span></div></div><div class="d-row" style="align-items:center;"><div class="d-caption">2</div><div class="d-box d-border d-col" style="border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">一线城市每晚最高600元，</span></div></div><div class="d-row" style="align-items:center;"><div class="d-caption">3</div><div class="d-box d-border d-col" style="border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">二线城市每晚最高400元。</span></div></div><div class="d-row" style="align-items:center;"><div class="d-caption">4</div><div class="d-box d-border d-col" style="border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">超过标准的费用须提前获得部门负责人审批，</span></div></div><div class="d-row" style="align-items:center;"><div class="d-caption">5</div><div class="d-box d-border d-col" style="border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">否则超出部分原则上不予报销。</span></div></div><hr class="d-divider"/><span style="color:#dc2626;font-size:.86em;">如果只检索到最后一块，就可能不知道什么费用不予报销，以及是否存在审批例外。</span></div>
```

如果分块过大，又可能将住宿、交通、餐饮、发票管理等不同规定混在一起。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">分块过大：多个无关主题混合</div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-box" style="background:#16a34a20;border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">住宿报销规定</p></div><div class="d-box" style="background:#94a3b820;border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">交通费用规定</p></div><div class="d-box" style="background:#94a3b820;border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">餐饮补贴规定</p></div><div class="d-box" style="background:#94a3b820;border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">发票管理规定</p></div><div class="d-box" style="background:#94a3b820;border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">审批权限规定</p></div></div><span style="color:var(--d-t2);font-size:.86em;">查询只涉及住宿报销，但系统需要携带整个内容块。</span></div>
```

合理的分块策略应该尽量保留完整的语义单元，同时减少无关内容。

分块粒度与工程代价

```svg
<svg viewBox="0 0 340 210" width="100%">
    <rect x="132" y="20" width="82" height="150" rx="4" fill="#16a34a" opacity=".09"></rect>
    <path d="M35 15 V170 H325" stroke="currentColor" opacity=".5" fill="none"></path>
    <path d="M38 145 C90 142 115 48 170 43 S245 110 320 150" stroke="#2563eb" stroke-width="3" fill="none"></path>
    <path d="M38 32 C105 65 155 108 320 155" stroke="#d97706" stroke-width="2" stroke-dasharray="5 4" fill="none"></path>
    <path d="M38 155 C145 147 250 88 320 32" stroke="#9333ea" stroke-width="2" stroke-dasharray="5 4" fill="none"></path>
    <text x="173" y="33" font-size="10" fill="#16a34a" text-anchor="middle">潜在平衡区</text>
    <text x="40" y="190" font-size="11" fill="currentColor">较小</text>
    <text x="170" y="190" font-size="11" fill="currentColor" text-anchor="middle">分块大小</text>
    <text x="320" y="190" font-size="11" fill="currentColor" text-anchor="end">较大</text>
  </svg>
```

```widget
<div class="d-row" style="flex-wrap:wrap;"><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#2563eb;width:9px;height:9px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;"></div><div class="d-caption">潜在检索质量</div></div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#d97706;width:9px;height:9px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;"></div><div class="d-caption">索引记录数量</div></div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#9333ea;width:9px;height:9px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;"></div><div class="d-caption">单块上下文开销</div></div></div>
```

概念趋势示意图，并非真实基准测试结果。实际曲线需要通过业务数据测量。

## 四、Chunk Size 和 Chunk Overlap

这是分块系统中最常见的两个参数。

| 参数 | 含义 |
|---|---|
| Chunk Size | 每个内容块的目标或最大长度 |
| Chunk Overlap | 相邻内容块之间重复的内容长度 |
| Stride | 每次分块窗口向前移动的距离 |

对于固定长度滑动窗口：

$$
Stride=ChunkSize-Overlap
$$

例如，Chunk Size 为500 Token，Overlap 为100 Token，那么窗口每次向前移动400 Token。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">滑动窗口分块原理</div><svg viewBox="0 0 340 195" width="100%">

      <rect x="14" y="20" width="23" height="25" rx="2" fill="#94a3b8" opacity=".25"></rect>
      <text x="25.5" y="36" font-size="10" text-anchor="middle" fill="currentColor">1</text>

      <rect x="38" y="20" width="23" height="25" rx="2" fill="#94a3b8" opacity=".25"></rect>
      <text x="49.5" y="36" font-size="10" text-anchor="middle" fill="currentColor">2</text>

      <rect x="62" y="20" width="23" height="25" rx="2" fill="#94a3b8" opacity=".25"></rect>
      <text x="73.5" y="36" font-size="10" text-anchor="middle" fill="currentColor">3</text>

      <rect x="86" y="20" width="23" height="25" rx="2" fill="#94a3b8" opacity=".25"></rect>
      <text x="97.5" y="36" font-size="10" text-anchor="middle" fill="currentColor">4</text>

      <rect x="110" y="20" width="23" height="25" rx="2" fill="#94a3b8" opacity=".25"></rect>
      <text x="121.5" y="36" font-size="10" text-anchor="middle" fill="currentColor">5</text>

      <rect x="134" y="20" width="23" height="25" rx="2" fill="#94a3b8" opacity=".25"></rect>
      <text x="145.5" y="36" font-size="10" text-anchor="middle" fill="currentColor">6</text>

      <rect x="158" y="20" width="23" height="25" rx="2" fill="#94a3b8" opacity=".25"></rect>
      <text x="169.5" y="36" font-size="10" text-anchor="middle" fill="currentColor">7</text>

      <rect x="182" y="20" width="23" height="25" rx="2" fill="#94a3b8" opacity=".25"></rect>
      <text x="193.5" y="36" font-size="10" text-anchor="middle" fill="currentColor">8</text>

      <rect x="206" y="20" width="23" height="25" rx="2" fill="#94a3b8" opacity=".25"></rect>
      <text x="217.5" y="36" font-size="10" text-anchor="middle" fill="currentColor">9</text>

      <rect x="230" y="20" width="23" height="25" rx="2" fill="#94a3b8" opacity=".25"></rect>
      <text x="241.5" y="36" font-size="10" text-anchor="middle" fill="currentColor">10</text>

      <rect x="254" y="20" width="23" height="25" rx="2" fill="#94a3b8" opacity=".25"></rect>
      <text x="265.5" y="36" font-size="10" text-anchor="middle" fill="currentColor">11</text>

      <rect x="278" y="20" width="23" height="25" rx="2" fill="#94a3b8" opacity=".25"></rect>
      <text x="289.5" y="36" font-size="10" text-anchor="middle" fill="currentColor">12</text>

      <rect x="302" y="20" width="23" height="25" rx="2" fill="#94a3b8" opacity=".25"></rect>
      <text x="313.5" y="36" font-size="10" text-anchor="middle" fill="currentColor">13</text>

      <rect x="14" y="61" width="119" height="30" rx="4" fill="#2563eb20" stroke="#2563eb"></rect>
      <text x="73" y="80" font-size="11" fill="#2563eb" text-anchor="middle">Chunk 1</text>

      <rect x="110" y="100" width="119" height="30" rx="4" fill="#16a34a20" stroke="#16a34a"></rect>
      <text x="169" y="119" font-size="11" fill="#16a34a" text-anchor="middle">Chunk 2</text>

      <rect x="206" y="139" width="119" height="30" rx="4" fill="#9333ea20" stroke="#9333ea"></rect>
      <text x="265" y="158" font-size="11" fill="#9333ea" text-anchor="middle">Chunk 3</text>

    <rect x="110" y="52" width="23" height="86" fill="#d97706" opacity=".13" stroke="#d97706" stroke-dasharray="3 3"></rect>
    <rect x="206" y="92" width="23" height="84" fill="#d97706" opacity=".13" stroke="#d97706" stroke-dasharray="3 3"></rect>
    <text x="170" y="190" font-size="11" fill="#d97706" text-anchor="middle">相邻块保留重叠内容</text>
  </svg><div class="d-caption">示例：窗口长度5，重叠长度1，移动步长4。</div></div>
```

Overlap 的作用是降低重要信息恰好被切断在两个 Chunk 边界上的风险。

但重叠也会带来额外成本：

- 重复内容需要再次进行 Embedding。
- 向量索引记录数量可能增加。
- Top-K 检索可能返回多个高度重复的片段。
- 送入 LLM 的上下文可能包含重复内容。

因此，Overlap 是一种工程权衡，而不是越大越好。

### 4.1 交互实验：分块参数如何影响成本？

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">Chunking 参数实验室</div><div class="d-row" style=""><span class="d-label">原始文档 Token 数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>10,000</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">10000</span></div><input type="range" class="d-slider-input" min="1000" max="50000" step="1000" value="10000" style="--fill:18.37%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">Chunk Size</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>500 Token</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">500</span></div><input type="range" class="d-slider-input" min="200" max="2000" step="100" value="500" style="--fill:16.67%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">Chunk Overlap</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>100 Token</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">100</span></div><input type="range" class="d-slider-input" min="0" max="450" step="50" value="100" style="--fill:22.22%" data-sid="c3" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-caption">生成 Chunk 数量</div>
      <div class="d-title" style="font-size:1.55em">25</div>
    </div><div class="d-grid-item">
      <div class="d-caption">窗口移动步长</div>
      <div class="d-title" style="font-size:1.55em">400</div>
    </div><div class="d-grid-item">
      <div class="d-caption">累计向量化 Token</div>
      <div class="d-title" style="font-size:1.28em">12,400</div>
    </div><div class="d-grid-item">
      <div class="d-caption">重叠产生的额外开销</div>
      <div class="d-title" style="font-size:1.28em">+24.0%</div>
    </div></div><div class="d-box" style=""><div class="d-caption">前 5 个窗口示意</div><svg viewBox="0 0 340 155" width="100%">

        <rect x="12" y="8" width="75" height="21" rx="3" fill="#2563eb" opacity=".7"></rect>

        <rect x="72" y="36" width="75" height="21" rx="3" fill="#16a34a" opacity=".7"></rect>

        <rect x="132" y="64" width="75" height="21" rx="3" fill="#9333ea" opacity=".7"></rect>

        <rect x="192" y="92" width="75" height="21" rx="3" fill="#d97706" opacity=".7"></rect>

        <rect x="252" y="120" width="75" height="21" rx="3" fill="#0891b2" opacity=".7"></rect>

    </svg></div><div class="d-caption">计算假设为连续 Token 序列、固定窗口及末尾停止，不考虑标题补充、特殊 Token 和重新编码的差异。</div><button class="d-btn d-btn-outline d-btn-block" type="button"  data-bsid="b4">重置参数</button></div>
```

建议你将 Overlap 从0逐步调整到接近 Chunk Size，观察索引数量与向量化开销的变化。

## 五、五种常见的分块与检索策略

### 5.1 固定长度分块（Fixed-size Chunking）

按照固定的字符数或 Token 数进行切分，不考虑句子、段落和主题边界。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 90" width="100%">

      <rect x="5" y="10" width="20" height="28" rx="2" fill="#2563eb" opacity=".5"></rect>

      <rect x="27" y="10" width="20" height="28" rx="2" fill="#2563eb" opacity=".5"></rect>

      <rect x="49" y="10" width="20" height="28" rx="2" fill="#2563eb" opacity=".5"></rect>

      <rect x="71" y="10" width="20" height="28" rx="2" fill="#2563eb" opacity=".5"></rect>

      <rect x="93" y="10" width="20" height="28" rx="2" fill="#2563eb" opacity=".5"></rect>

      <rect x="115" y="10" width="20" height="28" rx="2" fill="#16a34a" opacity=".5"></rect>

      <rect x="137" y="10" width="20" height="28" rx="2" fill="#16a34a" opacity=".5"></rect>

      <rect x="159" y="10" width="20" height="28" rx="2" fill="#16a34a" opacity=".5"></rect>

      <rect x="181" y="10" width="20" height="28" rx="2" fill="#16a34a" opacity=".5"></rect>

      <rect x="203" y="10" width="20" height="28" rx="2" fill="#16a34a" opacity=".5"></rect>

      <rect x="225" y="10" width="20" height="28" rx="2" fill="#9333ea" opacity=".5"></rect>

      <rect x="247" y="10" width="20" height="28" rx="2" fill="#9333ea" opacity=".5"></rect>

      <rect x="269" y="10" width="20" height="28" rx="2" fill="#9333ea" opacity=".5"></rect>

      <rect x="291" y="10" width="20" height="28" rx="2" fill="#9333ea" opacity=".5"></rect>

      <rect x="313" y="10" width="20" height="28" rx="2" fill="#9333ea" opacity=".5"></rect>

      <path d="M5 45 V52 H112 V45" stroke="currentColor" opacity=".6" fill="none"></path>
      <text x="58" y="70" font-size="11" text-anchor="middle" fill="currentColor">Chunk 1</text>

      <path d="M115 45 V52 H222 V45" stroke="currentColor" opacity=".6" fill="none"></path>
      <text x="168" y="70" font-size="11" text-anchor="middle" fill="currentColor">Chunk 2</text>

      <path d="M225 45 V52 H332 V45" stroke="currentColor" opacity=".6" fill="none"></path>
      <text x="278" y="70" font-size="11" text-anchor="middle" fill="currentColor">Chunk 3</text>

  </svg><div class="d-caption">不关心内容语义，只根据长度切分。</div></div>
```

它的优点是实现简单、处理速度快、块大小容易控制，适合作为系统的基线方案。

缺点是可能在句子中间、代码中间或业务规则中间切断文本。

### 5.2 滑动窗口分块（Sliding Window）

在固定长度分块的基础上，让相邻窗口共享部分内容。

它能够缓解边界信息丢失的问题，但不能从根本上保证语义完整性。

适用于普通文本、长篇文章，以及对分块边界不太敏感的内容。

### 5.3 递归分块（Recursive Chunking）

递归分块的核心思想是：优先沿着较自然的文本边界切分，只有当内容仍然过长时，才使用更细粒度的分隔符。

例如，分隔符的优先级可以是：

```python
separators = [
    "\n\n",  # 段落
    "\n",    # 换行
    "。",    # 中文句子
    "；",    # 分句
    " ",     # 空格
    ""       # 最终按字符切分
]
```

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">原始文档</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">优先按段落拆分</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-center" style="background:#16a34a15;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <strong>长度符合要求</strong>
        <div class="d-caption">保留内容块</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="background:#d9770615;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <strong>长度超出限制</strong>
        <div class="d-caption">使用下一级分隔符</div>
      </div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">按句子继续拆分</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">仍超长则进一步拆分</div>
    </div></div><div class="d-caption">部分实现还会合并相邻短片段，以尽量接近目标 Chunk Size。</div></div>
```

递归分块通常比单纯的固定长度分块更容易保留文本结构。

但它仍然依赖标点符号和文档格式，并不真正理解内容含义。

### 5.4 语义分块（Semantic Chunking）

语义分块尝试根据内容主题的变化来决定切分位置。

一种典型实现方式是先将文档拆成句子，再使用 Embedding 模型计算相邻句子或句子组之间的相似度。当相似度明显下降时，将其作为候选分块边界。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">根据语义变化确定切分位置</div><div class="d-box" style="background:#2563eb13;border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">员工每年享有带薪年假。</span></div><div class="d-row" style="align-items:center;justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span><div class="d-caption">相邻语义相似度 0.92</div></div><div class="d-box" style="background:#2563eb13;border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">年假天数根据工作年限确定。</span></div><div class="d-row" style="align-items:center;justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span><div class="d-caption">相邻语义相似度 0.88</div></div><div class="d-box" style="background:#2563eb13;border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">申请年假须提前提交审批。</span></div><div class="d-row" style="align-items:center;justify-content:center;"><div class="d-box d-col" style="flex:1 1 0%;"><hr class="d-divider"/></div><span style="color:#dc2626;font-size:.86em;">相似度 0.19 · 候选切分点</span><div class="d-box d-col" style="flex:1 1 0%;"><hr class="d-divider"/></div></div><div class="d-box" style="background:#16a34a13;border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">公司电脑由IT部门统一采购。</span></div><div class="d-row" style="align-items:center;justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span><div class="d-caption">相邻语义相似度 0.94</div></div><div class="d-box" style="background:#16a34a13;border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">员工可通过工单申请设备。</span></div><div class="d-caption">相似度为教学假设值。真实语义分块还需要处理最小长度、最大长度及阈值选择。</div></div>
```

这种方式可能更好地处理主题变化明显的长文档，但也需要额外的 Embedding 计算，并且容易受到模型质量和阈值设置的影响。

语义分块不一定比递归分块更好，需要通过实际检索评测验证。

### 5.5 父子文档检索（Parent-Child Retrieval）

前面的策略主要讨论如何切分文档。父子文档检索则进一步解决了一个问题：

**能否使用较小的 Chunk 进行精准检索，同时使用较大的内容块为 LLM 提供完整上下文？**

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border" style="background:#2563eb09;border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Parent：差旅住宿报销制度</strong></p><div class="d-caption">完整业务规则与上下文</div><div class="d-row" style=""><span style="font-size:.86em;">Child 1：一线城市住宿标准</span><div style="flex:1;min-width:4px"></div></div><div class="d-row" style=""><span style="font-size:.86em;">Child 2：二线城市住宿标准</span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="color:#16a34a;">✅</span></div><div class="d-row" style=""><span style="font-size:.86em;">Child 3：超额报销审批条件</span><div style="flex:1;min-width:4px"></div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↑</span><div class="d-caption">通过 Parent ID 获取完整规则</div></div><div class="d-box d-center" style="background:#16a34a12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">命中 Child 2 的向量</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↑</span></div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">用户：二线城市住宿报销上限是多少？</p></div></div>
```

系统先对较小的子块进行向量检索，再根据子块保存的 `parent_id` 获取更完整的父块。

这种策略可以缓解检索粒度与生成上下文粒度之间的矛盾。

但父块也必须经过权限检查、长度控制和去重，不能因为命中了一个有权限的子块，就自动获得整个父文档的访问权限。

## 六、五种策略如何选择？

| 策略 | 实现难度 | 语义完整性 | 主要代价 |
|---|---|---|---|
| 固定长度 | 低 | 较弱 | 边界截断 |
| 滑动窗口 | 低 | 部分改善 | 内容重复 |
| 递归分块 | 中低 | 依赖文档结构 | 分隔符配置 |
| 语义分块 | 中高 | 可能较好 | 额外模型计算 |
| 父子文档检索 | 中高 | 兼顾检索与上下文 | 多层索引管理 |

对于第一次开发企业 RAG 系统，我建议从递归分块或结构化分块开始，建立评测基线，再尝试语义分块和父子文档检索。

不要在没有业务评测数据的情况下，直接采用最复杂的方案。

## 七、不同类型的文档应该如何处理？

企业知识库并不只有纯文本。

不同文档类型往往需要不同的分块策略。

```widget
<div class="d-box" style=""><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">📄</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Markdown / Word</strong><br/>优先按照标题、章节、段落切分。</p><div class="d-caption">保留标题路径，避免正文失去主题信息。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">📄</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>PDF 文档</strong><br/>先进行版面解析，再识别段落、表格和章节。</p><div class="d-caption">避免页眉、页脚、双栏排版破坏阅读顺序。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">📋</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Excel / CSV</strong><br/>按表格结构、记录或业务实体组织。</p><div class="d-caption">保留列名、单位和记录之间的关联。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">📜</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>程序源代码</strong><br/>优先按照函数、类、模块等语法结构切分。</p><div class="d-caption">保留必要的类型定义、依赖和调用关系。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">💬</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>FAQ / 客服问答</strong><br/>将一个完整的问题与答案作为基本内容单元。</p><div class="d-caption">避免将问题和对应答案拆开。</div></div></div><hr class="d-divider"/></div>
```

这也意味着，成熟的企业知识库系统通常需要一个文档处理层，而不是将所有上传文件直接交给同一个文本分块函数。

## 八、企业案例：财务制度知识库 Agent

假设我们需要开发一个企业财务助手，帮助员工查询差旅、采购和报销制度。

系统中的资料包括正式财务制度、历史制度版本、报销流程、审批权限表和常见问题。

### 8.1 系统处理架构

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">企业知识库文档入库流水线</div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon" style="font-size:1.5em;">📄</span>PDF</div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon" style="font-size:1.5em;">📄</span>Word</div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon" style="font-size:1.5em;">📋</span>Excel</div>
      </div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="background:#64748b12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>文档解析与清洗</strong></p><div class="d-caption">提取正文、表格、章节结构</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="background:#d9770612;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>文档版本与权限识别</strong></p><div class="d-caption">有效日期、部门、租户、访问范围</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="background:#2563eb12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Chunking 分块处理</strong></p><div class="d-caption">保留完整业务规则和来源位置</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="background:#9333ea12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Embedding 向量化</strong></p><div class="d-caption">使用统一的模型与版本配置</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="background:#16a34a12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>向量索引与元数据存储</strong></p><div class="d-caption">向量、正文、来源、权限、版本</div></div></div>
```

### 8.2 Chunk 不应该只有文本

一个可用于企业系统的 Chunk 数据结构，可以设计成如下形式：

```json
{
  "chunk_id": "finance-v3-001",
  "document_id": "finance-policy",
  "document_version": "3.0",
  "tenant_id": "company-a",
  "section": "差旅管理/住宿报销",
  "text": "二线城市每晚住宿费最高400元。",
  "source_page": 12,
  "start_offset": 1200,
  "end_offset": 1216,
  "parent_id": "finance-v3-section-4",
  "access_scope": ["employee"],
  "effective_date": "2026-01-01"
}
```

以上为虚构的教学数据结构。

这些字段分别解决不同的工程问题：

| 字段 | 解决的问题 |
|---|---|
| chunk_id | 片段唯一标识 |
| document_id | 关联原始文档 |
| document_version | 区分历史与现行制度 |
| tenant_id | 租户隔离 |
| section | 保留章节语义 |
| source_page | 答案引用溯源 |
| start/end_offset | 原文位置定位 |
| parent_id | 父子文档关联 |
| access_scope | 文档访问权限 |
| effective_date | 制度生效时间 |

尤其要注意，访问权限必须由可信的业务系统和检索层执行，不能仅依赖 Chunk 中的文字说明，也不能让 LLM 自行决定用户有没有权限。

### 8.3 Agent 应该做什么、不应该做什么？

员工提出问题：

> 我在上海出差，住宿费用超过标准100元，可以报销吗？

Agent 应该检索当前有效的住宿报销规定、超额审批条件，并结合员工提供的信息组织答案。如果缺少审批状态，应当询问用户或调用有权限的只读业务接口。

Agent 不应该自行批准报销、编造审批结果、引用已经失效的制度，或者将相似度较高的历史制度当成现行制度。

分块质量能够帮助 Agent 找到完整证据，但无法替代业务权限和事实校验。

## 九、代码实践：从零实现文档分块器

今天暂时不使用 LangChain 或其他 Agent 框架。

我们先实现一个能够理解分块边界、重叠窗口和来源定位的基础模块。

### 9.1 环境要求

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 网络连接 | 不需要 |
| Embedding | 暂不调用 |
| 长度单位 | Python Unicode 字符 |

这里特意采用字符数，而不是真实 Token 数，以便独立学习分块算法。生产环境需要替换为与实际 Embedding 模型匹配的 Tokenizer。

### 9.2 完整源码

新建文件 `day31.py`：

```python
from dataclasses import dataclass
import hashlib

@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    document_id: str
    start: int
    end: int
    text: str

def chunk_text(
    text: str,
    document_id: str,
    size: int = 100,
    overlap: int = 20,
    prefer_boundary: bool = True,
) -> list[Chunk]:

    if size <= 0:
        raise ValueError("size must be positive")

    if not 0 <= overlap < size:
        raise ValueError("invalid overlap")

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + size, len(text))

        # 优先寻找自然文本边界。
        if prefer_boundary and end < len(text):
            lower = max(
                start + size // 2,
                start + overlap + 1
            )

            if lower < end:
                for sep in ("\n\n", "\n", "。", "；"):
                    pos = text.rfind(
                        sep, lower, end
                    )

                    if pos != -1:
                        end = pos + len(sep)
                        break

        content = text[start:end]

        # 同一文档、位置和内容产生稳定标识。
        raw = repr((
            document_id,
            start,
            end,
            content
        )).encode("utf-8")

        chunk_id = hashlib.sha256(
            raw
        ).hexdigest()

        chunks.append(Chunk(
            chunk_id=chunk_id,
            document_id=document_id,
            start=start,
            end=end,
            text=content
        ))

        if end == len(text):
            break

        # 保证循环始终向前推进。
        start = max(start + 1, end - overlap)

    return chunks

def reconstruct(chunks: list[Chunk]) -> str:
    """根据位置去除重叠内容，重建原文。"""

    result = ""
    cursor = 0

    for chunk in chunks:
        if chunk.start > cursor:
            raise ValueError("missing text")

        skip = cursor - chunk.start

        if skip < len(chunk.text):
            result += chunk.text[skip:]
            cursor = chunk.end

    return result

def run_tests():
    text = (
        "员工因公出差需要提前申请。"
        "一线城市住宿费每晚最高600元。"
        "二线城市住宿费每晚最高400元。"
        "超额费用需要提前获得审批。"
    )

    chunks = chunk_text(
        text, "finance-v1", 30, 5
    )

    # 1. 每个块符合长度限制。
    assert all(
        0 < len(c.text) <= 30
        for c in chunks
    )

    # 2. 来源位置准确。
    assert all(
        c.text == text[c.start:c.end]
        for c in chunks
    )

    # 3. 原文可以完整重建。
    assert reconstruct(chunks) == text

    # 4. 相邻窗口保留重叠内容。
    assert all(
        a.end - b.start == 5
        for a, b in zip(chunks, chunks[1:])
    )

    # 5. 空文档。
    assert chunk_text("", "empty") == []

    # 6. 相同输入产生稳定 ID。
    assert chunks == chunk_text(
        text, "finance-v1", 30, 5
    )

    # 7. 非法参数。
    try:
        chunk_text(text, "doc", 10, 10)
    except ValueError:
        pass
    else:
        raise AssertionError(
            "invalid overlap accepted"
        )

    # 8. 无标点的长文本仍可处理。
    long_text = "A" * 1000
    assert reconstruct(
        chunk_text(long_text, "long", 50, 10)
    ) == long_text

    for c in chunks:
        print(
            f"[{c.start}:{c.end}] {c.text}"
        )

    print("8 checks passed")

if __name__ == "__main__":
    run_tests()
```

### 9.3 启动与测试

```bash
python3 --version
python3 day31.py
```

预期程序会输出每个 Chunk 的原文位置和文本，并在全部断言通过后显示：

```text
8 checks passed
```

本次源码属于教学实现，尚未在执行环境中实际运行，因此上述结果是预期验收结果，不是已经通过的测试报告。

### 9.4 代码中的三个关键设计

**第一，为什么要保存 start 和 end？**

因为 Chunk 不仅要支持检索，还需要能够回到原始文档中的具体位置。

这样未来才能实现引用高亮、原文跳转、文档变更检查和证据审计。

**第二，为什么要使用稳定的 Chunk ID？**

如果相同文档重复处理，每次都生成随机 ID，索引系统就很难判断内容是否已经存在。

稳定 ID 有助于实现幂等写入和增量更新。但生产系统还需要考虑文档版本、分块算法版本，以及原文插入内容导致后续偏移量变化的问题。

**第三，为什么必须保证 start 不断增加？**

分块器本质上是一个循环程序。如果 Overlap 大于或等于 Chunk Size，窗口可能无法向前移动，导致无限循环。

因此，参数校验与循环推进约束是基础的工程安全措施。

## 十、交互实践：观察不同分块策略

下面使用一份虚构的企业财务制度进行实时分块实验。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">文档分块模拟器</div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">原始文档 · 100 字符</div><span style="font-size:.86em;">员工因公出差需要提前申请。住宿费按照城市等级执行。一线城市每晚最高600元。二线城市每晚最高400元。超过标准的费用须提前获得部门负责人审批。未经审批的超额费用原则上不予报销。交通费用应提供有效凭证。</span></div><div class="d-seg" data-sid="c1"><button class="d-seg-btn" type="button" data-sid="c1" data-val="fixed">固定长度</button><button class="d-seg-btn sel" type="button" data-sid="c1" data-val="boundary">优先句子边界</button></div><div class="d-row" style=""><span class="d-label">分块长度</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>35 字符</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">35</span></div><input type="range" class="d-slider-input" min="15" max="80" step="5" value="35" style="--fill:30.77%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">重叠长度</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>5 字符</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">5</span></div><input type="range" class="d-slider-input" min="0" max="20" step="1" value="5" style="--fill:25.00%" data-sid="c3" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">生成内容块</div>
      <div class="d-title" style="font-size:1.28em">0 个</div>
    </div><div class="d-grid-item">
      <div class="d-caption">累计处理字符</div>
      <div class="d-title" style="font-size:1.28em"></div>
    </div></div><div class="d-caption">高亮部分表示与前一个内容块重复的文本。优先句子边界不等于保证每个块都是完整句子。</div><button class="d-btn d-btn-outline d-btn-block" type="button"  data-bsid="b4">重置实验</button></div>
```

请重点观察“超额费用须提前审批”这条规则，在不同分块长度下是否能够保持完整。

你会发现，仅仅调整分块参数，就可能改变后续检索能够获得的证据。

## 十一、如何评估分块质量？

分块系统是否设计合理，不能仅通过观察生成了多少个 Chunk 来判断。

应该建立可以量化的评测标准。

### 11.1 结构完整性

检查原文是否存在丢失、重复异常、位置错误、章节关系丢失等问题。

例如，原文覆盖率可以定义为：

$$
覆盖率=\frac{被分块覆盖的原文位置数量}{原文总长度}
$$

对于非空的普通文本分块任务，在没有主动过滤内容的情况下，原文覆盖率应达到100%。

注意，不能直接用所有 Chunk 长度之和作为分子，因为重叠部分会被重复计算。

### 11.2 检索命中率

为企业知识库准备一组问题，并人工标注回答这些问题所需的证据。

例如：

| 测试问题 | 应命中的证据 |
|---|---|
| 一线城市住宿上限是多少？ | 住宿标准条款 |
| 超额住宿费用如何报销？ | 超额审批条款 |
| 没有发票能否报销？ | 发票管理条款 |
| 年假如何申请？ | 年假审批条款 |

如果系统返回的 Top-K 结果包含正确证据，则记为命中。

$$
Hit@K=\frac{成功命中的查询数量}{测试查询总数}
$$

如果一个问题需要多个证据片段，还应该进一步评估证据召回率和完整性，而不只是是否命中其中一个片段。

### 11.3 成本与性能

同时记录索引数量、Embedding 输入 Token、检索延迟、LLM 输入 Token 和重复内容比例。

下面是一个假设的实验结果：

不同分块策略的检索评测
虚构教学数据 · 假设使用100条标注查询

```chart
{"chartType":"bar","xKey":"strategy","series":[{"dataKey":"hit","label":"Hit@5","valueSuffix":"%"}],"yAxisMin":0,"yAxisMax":100,"data":[{"strategy":"固定长度","hit":68},{"strategy":"滑动窗口","hit":76},{"strategy":"递归分块","hit":84},{"strategy":"语义分块","hit":86},{"strategy":"父子检索","hit":90}]}
```

策略
索引数量
平均上下文

固定长度
1,000
1,500Token

滑动窗口
1,250
1,500Token

递归分块
1,100
1,400Token

语义分块
1,080
1,650Token

父子检索
1,800
3,200Token

以上数字不是真实模型测试结果，仅用于说明质量、索引规模与上下文成本需要联合评估。

即使某种策略的检索命中率最高，也不意味着它一定是最适合企业的方案。

还需要结合成本、延迟、维护复杂度和业务风险进行判断。

## 十二、本课知识结构

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:#2563eb15;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Chunking 文档分块</div><div class="d-caption">将文档转换为可独立检索的知识单元</div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>产生原因</strong></p><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item">
            <div class="d-box d-center" style="background:#2563eb13;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">模型长度限制</span></div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#2563eb13;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">语义表达粒度</span></div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#2563eb13;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">上下文成本</span></div>
          </div></div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>核心参数</strong></p><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item">
            <div class="d-box d-center" style="background:#9333ea13;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Chunk Size</span></div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#9333ea13;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Overlap</span></div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#9333ea13;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Stride</span></div>
          </div></div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>分块策略</strong></p><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item">
            <div class="d-box d-center" style="background:#16a34a13;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">固定长度</span></div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#16a34a13;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">滑动窗口</span></div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#16a34a13;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">递归分块</span></div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#16a34a13;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">语义分块</span></div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#16a34a13;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">父子检索</span></div>
          </div></div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>工程设计</strong></p><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item">
            <div class="d-box d-center" style="background:#d9770613;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">来源定位</span></div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#d9770613;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">稳定标识</span></div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#d9770613;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">版本管理</span></div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#d9770613;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">权限隔离</span></div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#d9770613;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">增量更新</span></div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#d9770613;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">去重</span></div>
          </div></div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>质量评测</strong></p><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item">
            <div class="d-box d-center" style="background:#64748b13;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">原文覆盖率</span></div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#64748b13;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Hit@K</span></div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#64748b13;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">成本与延迟</span></div>
          </div></div></div></div>
```

将前三节课串联起来，我们已经逐步构建了 RAG 系统的数据处理基础。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:#64748b13;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>原始企业文档</strong></p><div class="d-caption">知识来源</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div><div class="d-box d-center" style="background:#2563eb13;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Chunking · 第31课</strong></p><div class="d-caption">拆分知识单元</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div><div class="d-box d-center" style="background:#9333ea13;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Embedding · 第29课</strong></p><div class="d-caption">生成语义向量</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div><div class="d-box d-center" style="background:#64748b13;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>向量数据库 · 第32课</strong></p><div class="d-caption">存储和索引向量</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div><div class="d-box d-center" style="background:#16a34a13;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>向量相似度 · 第30课</strong></p><div class="d-caption">检索与排序</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div><div class="d-box d-center" style="background:#64748b13;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>RAG · 第33课</strong></p><div class="d-caption">结合检索证据生成答案</div></div></div>
```

## 十三、课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第31课作业验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/6</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行基础分块器**
      <div class="d-caption">运行 day31.py，确认8项断言全部通过，保存终端结果。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：对比三组分块参数**
      <div class="d-caption">选择一份至少1000字符的文档，分别使用100/0、100/20、200/20的 Size/Overlap 配置，记录块数量及累计字符数。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：实现完整的原文覆盖检查**
      <div class="d-caption">验证原文覆盖率为100%，所有 Chunk 的位置与原文一致。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加文档元数据**
      <div class="d-caption">为 Chunk 增加文档版本、章节名称和访问范围字段，确保分块后元数据不丢失。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：实现 Markdown 标题分块**
      <div class="d-caption">识别一级、二级和三级标题，保存完整标题路径，并处理超长章节。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：建立检索质量评测集**
      <div class="d-caption">构造至少10条业务问题和对应证据，结合第30课的检索算法比较不同分块策略。</div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-copy-text="第31课作业记录
- [ ] 运行基础分块器：运行 day31.py，确认8项断言全部通过，保存终端结果。
- [ ] 对比三组分块参数：选择一份至少1000字符的文档，分别使用100/0、100/20、200/20的 Size/Overlap 配置，记录块数量及累计字符数。
- [ ] 实现完整的原文覆盖检查：验证原文覆盖率为100%，所有 Chunk 的位置与原文一致。
- [ ] 增加文档元数据：为 Chunk 增加文档版本、章节名称和访问范围字段，确保分块后元数据不丢失。
- [ ] 实现 Markdown 标题分块：识别一级、二级和三级标题，保存完整标题路径，并处理超长章节。
- [ ] 建立检索质量评测集：构造至少10条业务问题和对应证据，结合第30课的检索算法比较不同分块策略。">复制作业记录</button></div>
```

## 十四、课后自测

提交自测

## 十五、参考学习资料

| 资料 | 学习重点 |
|---|---|
| [Retrieval-Augmented Generation，2020](https://arxiv.org/abs/2005.11401) | RAG 的研究基础 |
| [TextTiling，1997](https://aclanthology.org/J97-1003/) | 基于主题变化的文本分段研究 |
| [LangChain Text Splitters](https://docs.langchain.com/oss/python/integrations/splitters) | 工程化文本分块策略 |
| [Python hashlib](https://docs.python.org/3/library/hashlib.html) | 稳定内容标识的实现 |
| [Python dataclasses](https://docs.python.org/3/library/dataclasses.html) | 结构化数据模型 |

本课参考资料未进行本次在线逐页核验。实践仅使用 Python 标准库，不依赖经常变化的第三方 SDK。TextTiling 是经典主题分段研究，并不等同于现代基于 Embedding 的语义分块算法。

## 参考答案

| 题号 | 答案 | 核心知识点 |
|---|---|---|
| 1 | B | 文档分块产生的原因 |
| 2 | C | 滑动窗口步长 |
| 3 | D | 语义分块原理 |
| 4 | A | 父子文档检索 |
| 5 | C | 分块质量综合评测 |
