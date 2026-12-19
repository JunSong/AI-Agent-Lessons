---
lesson: 69
week: 10
day: 6
title: "缓存降本：Prompt Cache、语义缓存与工具结果缓存"
license: CC-BY-NC-SA-4.0
---
# 第 69 课：缓存降本：Prompt Cache、语义缓存与工具结果缓存
上一课，我们学习了如何计算 Agent 的 Token 成本、成功任务成本，以及如何衡量系统的响应延迟。

今天，我们来解决一个直接影响企业 Agent 运营成本的问题：**如何避免重复计算？**

假设一家企业部署了一个内部知识库 Agent，每天处理10000次员工咨询。每次调用模型，都需要携带大量系统提示词、工具定义和业务知识。

这些内容可能几乎没有变化，但系统却在不断重复处理它们。

传统软件工程可以通过 Redis、数据库缓存、CDN 等技术解决重复计算问题。那么，大模型和 Agent 系统能否采用类似的思想？答案是可以，但需要理解不同层次的缓存机制，以及它们各自的安全边界。

---

## 一、学习目标

| 学习目标 | 时间 |
|---|---|
| 理解 KV Cache、Prompt Cache、响应缓存与语义缓存的底层区别 | 30分钟 |
| 掌握企业 Agent 缓存策略、成本计算及安全边界 | 20分钟 |
| 使用 Python 和 SQLite 实现具有租户隔离和过期机制的缓存 | 20分钟 |

## 二、Agent 系统中有哪些缓存？

```svg
<svg viewBox="0 0 340 390" width="100%">
    <rect x="85" y="8" width="170" height="38" rx="7" fill="#64748b" fill-opacity=".12" stroke="#94a3b8"></rect>
    <text x="170" y="32" font-size="13" text-anchor="middle" font-weight="bold" fill="currentColor">用户请求</text>
    <path d="M170 46 V65 l-4 -5 m4 5 l4 -5" stroke="#94a3b8" fill="none"></path>
    <rect x="12" y="65" width="316" height="96" rx="8" fill="#2563eb" fill-opacity=".05" stroke="#2563eb"></rect>
    <text x="25" y="85" font-size="11" fill="#2563eb" font-weight="bold">应用层缓存</text>
    <rect x="25" y="96" width="140" height="48" rx="5" fill="#2563eb" fill-opacity=".12"></rect>
    <rect x="175" y="96" width="140" height="48" rx="5" fill="#2563eb" fill-opacity=".12"></rect>
    <text x="95" y="115" font-size="12" text-anchor="middle" fill="currentColor">精确响应缓存</text>
    <text x="95" y="132" font-size="10" text-anchor="middle" fill="currentColor">相同请求</text>
    <text x="245" y="115" font-size="12" text-anchor="middle" fill="currentColor">语义缓存</text>
    <text x="245" y="132" font-size="10" text-anchor="middle" fill="currentColor">相似问题</text>
    <path d="M170 161 V183 l-4 -5 m4 5 l4 -5" stroke="#94a3b8" fill="none"></path>
    <text x="181" y="176" font-size="9" fill="currentColor">未命中</text>
    <rect x="12" y="183" width="316" height="75" rx="8" fill="#0d9488" fill-opacity=".06" stroke="#0d9488"></rect>
    <text x="25" y="203" font-size="11" font-weight="bold" fill="#0d9488">Agent 工具层</text>
    <rect x="25" y="214" width="290" height="30" rx="5" fill="#0d9488" fill-opacity=".13"></rect>
    <text x="170" y="233" font-size="12" text-anchor="middle" fill="currentColor">数据库 / RAG / 工具结果缓存</text>
    <path d="M170 258 V280 l-4 -5 m4 5 l4 -5" stroke="#94a3b8" fill="none"></path>
    <rect x="12" y="280" width="316" height="100" rx="8" fill="#d97706" fill-opacity=".05" stroke="#d97706"></rect>
    <text x="25" y="301" font-size="11" font-weight="bold" fill="#d97706">模型推理层</text>
    <rect x="25" y="312" width="140" height="50" rx="5" fill="#d97706" fill-opacity=".13"></rect>
    <rect x="175" y="312" width="140" height="50" rx="5" fill="#d97706" fill-opacity=".13"></rect>
    <text x="95" y="332" font-size="12" text-anchor="middle" fill="currentColor">Prompt Cache</text>
    <text x="95" y="348" font-size="10" text-anchor="middle" fill="currentColor">跨请求复用前缀</text>
    <text x="245" y="332" font-size="12" text-anchor="middle" fill="currentColor">KV Cache</text>
    <text x="245" y="348" font-size="10" text-anchor="middle" fill="currentColor">复用注意力状态</text>
  </svg>
```

Agent 多层缓存概念架构。实际运行中，模型与工具调用可能交替发生，并非固定的单向流水线。

首先建立一个重要的认知：**缓存不是一种技术，而是一类避免重复工作的设计思想。**

| 缓存类型 | 缓存对象 | 命中后是否仍需模型生成 |
|---|---|---|
| KV Cache | 注意力机制的中间状态 | 是 |
| Prompt Cache | 可复用的输入前缀计算状态 | 是 |
| 精确响应缓存 | 完整模型或业务响应 | 通常不需要 |
| 语义缓存 | 相似问题对应的历史答案 | 通常不需要 |
| 工具结果缓存 | 数据库、搜索、业务接口结果 | 视业务而定 |
| Embedding 缓存 | 文本对应的向量 | 视业务而定 |

这些缓存可以组合使用，但不能简单地相互替代。

## 三、KV Cache：为什么大模型需要缓存？

### 3.1 从 Transformer 的注意力机制说起

回顾之前学习的 Transformer 架构。

在 Self-Attention（自注意力机制）中，每个位置的隐藏状态经过线性变换，产生三个向量：

- **Query（Q）：** 当前 Token 需要关注什么信息。
- **Key（K）：** 用于判断其他位置与当前查询的相关程度。
- **Value（V）：** 根据注意力权重参与信息聚合的内容表示。

注意力计算公式为：

$$
Attention(Q,K,V)=softmax\left(\frac{QK^T}{\sqrt{d_k}}\right)V
$$

假设模型正在生成一句话：

> 企业 Agent 可以帮助员工查询知识库。

当模型生成新的 Token 时，需要利用此前 Token 的信息。

对于典型的因果自回归 Transformer，历史位置的 Key 和 Value 不会因为后面追加了新 Token 而改变。因此，没有必要在每次生成时都重新计算历史位置的 K、V。

这就是 KV Cache 存在的原因。

### 3.2 有无 KV Cache 的区别

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">KV Cache 工作原理演示</div><div class="d-caption">拖动滑块，观察生成过程中需要计算和复用的位置。</div><div class="d-row" style=""><span class="d-label">当前生成步骤</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>第 4 步</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">4</span></div><input type="range" class="d-slider-input" min="1" max="8" step="1" value="4" style="--fill:42.86%" data-sid="c1" aria-label="滑块"/></div><p class="d-p"><strong>没有 KV Cache</strong></p><svg viewBox="0 0 330 105" width="100%">

      <rect x="8" y="15" width="34" height="38" rx="4" fill="#d97706" fill-opacity=".2" stroke="#d97706"></rect>
      <text x="25" y="30" font-size="10" text-anchor="middle" fill="currentColor">K,V</text>
      <text x="25" y="44" font-size="10" text-anchor="middle" fill="currentColor">T1</text>

      <rect x="48" y="15" width="34" height="38" rx="4" fill="#d97706" fill-opacity=".2" stroke="#d97706"></rect>
      <text x="65" y="30" font-size="10" text-anchor="middle" fill="currentColor">K,V</text>
      <text x="65" y="44" font-size="10" text-anchor="middle" fill="currentColor">T2</text>

      <rect x="88" y="15" width="34" height="38" rx="4" fill="#d97706" fill-opacity=".2" stroke="#d97706"></rect>
      <text x="105" y="30" font-size="10" text-anchor="middle" fill="currentColor">K,V</text>
      <text x="105" y="44" font-size="10" text-anchor="middle" fill="currentColor">T3</text>

      <rect x="128" y="15" width="34" height="38" rx="4" fill="#d97706" fill-opacity=".2" stroke="#d97706"></rect>
      <text x="145" y="30" font-size="10" text-anchor="middle" fill="currentColor">K,V</text>
      <text x="145" y="44" font-size="10" text-anchor="middle" fill="currentColor">T4</text>

    <text x="165" y="78" font-size="12" text-anchor="middle" fill="#d97706">本步重新计算 4 个位置的 K、V</text>
    <text x="165" y="96" font-size="10" text-anchor="middle" fill="currentColor">累计计算 10 个位置</text>
  </svg><hr class="d-divider"/><p class="d-p"><strong>使用 KV Cache</strong></p><svg viewBox="0 0 330 105" width="100%">

      <rect x="8" y="15" width="34" height="38" rx="4" fill="#0d9488" fill-opacity=".2" stroke="#0d9488"></rect>
      <text x="25" y="30" font-size="10" text-anchor="middle" fill="currentColor">K,V</text>
      <text x="25" y="44" font-size="10" text-anchor="middle" fill="currentColor">T1</text>

      <rect x="48" y="15" width="34" height="38" rx="4" fill="#0d9488" fill-opacity=".2" stroke="#0d9488"></rect>
      <text x="65" y="30" font-size="10" text-anchor="middle" fill="currentColor">K,V</text>
      <text x="65" y="44" font-size="10" text-anchor="middle" fill="currentColor">T2</text>

      <rect x="88" y="15" width="34" height="38" rx="4" fill="#0d9488" fill-opacity=".2" stroke="#0d9488"></rect>
      <text x="105" y="30" font-size="10" text-anchor="middle" fill="currentColor">K,V</text>
      <text x="105" y="44" font-size="10" text-anchor="middle" fill="currentColor">T3</text>

      <rect x="128" y="15" width="34" height="38" rx="4" fill="#d97706" fill-opacity=".2" stroke="#d97706"></rect>
      <text x="145" y="30" font-size="10" text-anchor="middle" fill="currentColor">K,V</text>
      <text x="145" y="44" font-size="10" text-anchor="middle" fill="currentColor">T4</text>

    <text x="165" y="78" font-size="12" text-anchor="middle" fill="#0d9488">复用 3 个历史位置，只新增 1 个</text>
    <text x="165" y="96" font-size="10" text-anchor="middle" fill="currentColor">累计计算 4 个位置</text>
  </svg><div class="d-row" style="flex-wrap:wrap;"><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#0d9488;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">复用历史状态</div></div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#d97706;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">新计算</div></div></div><div class="d-caption">此处仅统计简化的 K、V 位置计算次数，不代表完整 Transformer 的计算复杂度或实际加速倍数。</div></div>
```

需要注意：KV Cache 并不意味着历史 Token 不再参与注意力计算。新生成的 Query 仍然需要与相关的历史 Key 进行计算，并聚合对应的 Value。

它主要避免了重复生成历史 K、V 等相关计算。

### 3.3 KV Cache 的代价是什么？

缓存需要占用显存。

对于常见 Transformer 架构，可以粗略估算 KV Cache 的大小：

$$
M=2\times L\times H_{kv}\times D\times S\times B\times P
$$

| 参数 | 含义 |
|---|---|
| 2 | 分别存储 Key 和 Value |
| L | Transformer 层数 |
| Hkv | KV 注意力头数量 |
| D | 每个注意力头的维度 |
| S | 序列长度 |
| B | Batch Size |
| P | 每个数值占用的字节数 |

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">KV Cache 显存估算器</div><div class="d-row" style=""><span class="d-label">Transformer 层数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>32</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">32</span></div><input type="range" class="d-slider-input" min="16" max="96" step="8" value="32" style="--fill:20.00%" data-sid="c1" aria-label="滑块"/></div><span class="d-label">KV Head 数量</span><div class="d-seg" data-sid="c2"><button class="d-seg-btn" type="button" data-sid="c2" data-val="4">4</button><button class="d-seg-btn sel" type="button" data-sid="c2" data-val="8">8</button><button class="d-seg-btn" type="button" data-sid="c2" data-val="16">16</button><button class="d-seg-btn" type="button" data-sid="c2" data-val="32">32</button></div><div class="d-row" style=""><span class="d-label">上下文长度</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>8,192 Token</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">8192</span></div><input type="range" class="d-slider-input" min="1024" max="32768" step="1024" value="8192" style="--fill:22.58%" data-sid="c3" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">Batch Size</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>1</strong></p></div><div class="d-slider-wrap" data-slider="c4"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c4">1</span></div><input type="range" class="d-slider-input" min="1" max="16" step="0.15" value="1" style="--fill:0.00%" data-sid="c4" aria-label="滑块"/></div><span class="d-label">缓存数值精度</span><div class="d-radiogroup" data-rgid="c5" data-value="2" style=""><label class="d-choice d-radio" data-rval="2"><span class="d-radio-dot"></span><span>FP16 / BF16</span></label><label class="d-choice d-radio" data-rval="1"><span class="d-radio-dot"></span><span>8-bit</span></label><label class="d-choice d-radio" data-rval="4"><span class="d-radio-dot"></span><span>FP32</span></label></div><hr class="d-divider"/><div class="d-caption">理论 KV Cache 占用</div><div class="d-title" style="font-size:1.55em">1.00 GiB</div><div class="d-caption">固定 Head Dimension = 128，不含模型权重、临时张量、内存碎片及量化元数据。</div></div>
```

这也解释了为什么长上下文、高并发的大模型推理服务会面临显存压力。

GQA（Grouped Query Attention）、KV Cache 量化、PagedAttention 等技术，都是从不同角度改善这一问题的方案。

---

## 四、Prompt Cache：跨请求复用计算

### 4.1 为什么仅有 KV Cache 还不够？

假设我们开发了一个企业 IT 工单助手，每次请求包含：

| 输入内容 | Token 数量 |
|---|---|
| Agent 系统规则 | 2000 |
| 工具定义 | 3000 |
| 企业业务规范 | 4000 |
| 用户问题 | 1000 |
| 合计 | 10000 |

不同员工提出的问题不同，但是前9000 Token 可能完全一致。

如果每次都重新处理这9000 Token，就会产生大量重复计算。

Prompt Cache 将可复用的前缀计算状态保留下来，使后续请求可以跳过已经完成的部分输入处理。

### 4.2 为什么强调前缀匹配？

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>正确设计：稳定内容在前，动态内容在后</strong></p><svg viewBox="0 0 330 165" width="100%">

      <text x="3" y="25" font-size="10" fill="currentColor">请求 A</text>
      <rect x="47" y="8" width="85" height="30" rx="3" fill="#0d9488" fill-opacity=".18" stroke="#0d9488"></rect>
      <rect x="135" y="8" width="70" height="30" rx="3" fill="#0d9488" fill-opacity=".18" stroke="#0d9488"></rect>
      <rect x="208" y="8" width="64" height="30" rx="3" fill="#0d9488" fill-opacity=".18" stroke="#0d9488"></rect>
      <rect x="275" y="8" width="52" height="30" rx="3" fill="#2563eb" fill-opacity=".14" stroke="#2563eb"></rect>
      <text x="89" y="27" font-size="10" text-anchor="middle" fill="currentColor">系统规则</text>
      <text x="170" y="27" font-size="10" text-anchor="middle" fill="currentColor">工具定义</text>
      <text x="240" y="27" font-size="10" text-anchor="middle" fill="currentColor">业务规范</text>
      <text x="301" y="27" font-size="10" text-anchor="middle" fill="currentColor">问题1</text>

      <text x="3" y="68" font-size="10" fill="currentColor">请求 B</text>
      <rect x="47" y="51" width="85" height="30" rx="3" fill="#0d9488" fill-opacity=".18" stroke="#0d9488"></rect>
      <rect x="135" y="51" width="70" height="30" rx="3" fill="#0d9488" fill-opacity=".18" stroke="#0d9488"></rect>
      <rect x="208" y="51" width="64" height="30" rx="3" fill="#0d9488" fill-opacity=".18" stroke="#0d9488"></rect>
      <rect x="275" y="51" width="52" height="30" rx="3" fill="#2563eb" fill-opacity=".14" stroke="#2563eb"></rect>
      <text x="89" y="70" font-size="10" text-anchor="middle" fill="currentColor">系统规则</text>
      <text x="170" y="70" font-size="10" text-anchor="middle" fill="currentColor">工具定义</text>
      <text x="240" y="70" font-size="10" text-anchor="middle" fill="currentColor">业务规范</text>
      <text x="301" y="70" font-size="10" text-anchor="middle" fill="currentColor">问题2</text>

      <text x="3" y="111" font-size="10" fill="currentColor">请求 C</text>
      <rect x="47" y="94" width="85" height="30" rx="3" fill="#0d9488" fill-opacity=".18" stroke="#0d9488"></rect>
      <rect x="135" y="94" width="70" height="30" rx="3" fill="#0d9488" fill-opacity=".18" stroke="#0d9488"></rect>
      <rect x="208" y="94" width="64" height="30" rx="3" fill="#0d9488" fill-opacity=".18" stroke="#0d9488"></rect>
      <rect x="275" y="94" width="52" height="30" rx="3" fill="#2563eb" fill-opacity=".14" stroke="#2563eb"></rect>
      <text x="89" y="113" font-size="10" text-anchor="middle" fill="currentColor">系统规则</text>
      <text x="170" y="113" font-size="10" text-anchor="middle" fill="currentColor">工具定义</text>
      <text x="240" y="113" font-size="10" text-anchor="middle" fill="currentColor">业务规范</text>
      <text x="301" y="113" font-size="10" text-anchor="middle" fill="currentColor">问题3</text>

    <path d="M47 130 V138 H272 V130" stroke="#0d9488" fill="none"></path>
    <text x="160" y="155" font-size="11" font-weight="bold" text-anchor="middle" fill="#0d9488">相同前缀，可复用计算</text>
  </svg><hr class="d-divider"/><p class="d-p"><strong>低效设计：动态内容放在前缀中</strong></p><svg viewBox="0 0 330 165" width="100%">

      <text x="3" y="25" font-size="10" fill="currentColor">请求 A</text>
      <rect x="47" y="8" width="65" height="30" rx="3" fill="#dc2626" fill-opacity=".12" stroke="#dc2626"></rect>
      <rect x="115" y="8" width="72" height="30" rx="3" fill="#64748b" fill-opacity=".12" stroke="#94a3b8"></rect>
      <rect x="190" y="8" width="67" height="30" rx="3" fill="#64748b" fill-opacity=".12" stroke="#94a3b8"></rect>
      <rect x="260" y="8" width="67" height="30" rx="3" fill="#64748b" fill-opacity=".12" stroke="#94a3b8"></rect>
      <text x="79" y="27" font-size="10" text-anchor="middle" fill="currentColor">时间戳1</text>
      <text x="151" y="27" font-size="10" text-anchor="middle" fill="currentColor">系统规则</text>
      <text x="223" y="27" font-size="10" text-anchor="middle" fill="currentColor">工具定义</text>
      <text x="293" y="27" font-size="10" text-anchor="middle" fill="currentColor">业务规范</text>

      <text x="3" y="68" font-size="10" fill="currentColor">请求 B</text>
      <rect x="47" y="51" width="65" height="30" rx="3" fill="#dc2626" fill-opacity=".12" stroke="#dc2626"></rect>
      <rect x="115" y="51" width="72" height="30" rx="3" fill="#64748b" fill-opacity=".12" stroke="#94a3b8"></rect>
      <rect x="190" y="51" width="67" height="30" rx="3" fill="#64748b" fill-opacity=".12" stroke="#94a3b8"></rect>
      <rect x="260" y="51" width="67" height="30" rx="3" fill="#64748b" fill-opacity=".12" stroke="#94a3b8"></rect>
      <text x="79" y="70" font-size="10" text-anchor="middle" fill="currentColor">时间戳2</text>
      <text x="151" y="70" font-size="10" text-anchor="middle" fill="currentColor">系统规则</text>
      <text x="223" y="70" font-size="10" text-anchor="middle" fill="currentColor">工具定义</text>
      <text x="293" y="70" font-size="10" text-anchor="middle" fill="currentColor">业务规范</text>

      <text x="3" y="111" font-size="10" fill="currentColor">请求 C</text>
      <rect x="47" y="94" width="65" height="30" rx="3" fill="#dc2626" fill-opacity=".12" stroke="#dc2626"></rect>
      <rect x="115" y="94" width="72" height="30" rx="3" fill="#64748b" fill-opacity=".12" stroke="#94a3b8"></rect>
      <rect x="190" y="94" width="67" height="30" rx="3" fill="#64748b" fill-opacity=".12" stroke="#94a3b8"></rect>
      <rect x="260" y="94" width="67" height="30" rx="3" fill="#64748b" fill-opacity=".12" stroke="#94a3b8"></rect>
      <text x="79" y="113" font-size="10" text-anchor="middle" fill="currentColor">时间戳3</text>
      <text x="151" y="113" font-size="10" text-anchor="middle" fill="currentColor">系统规则</text>
      <text x="223" y="113" font-size="10" text-anchor="middle" fill="currentColor">工具定义</text>
      <text x="293" y="113" font-size="10" text-anchor="middle" fill="currentColor">业务规范</text>

    <path d="M47 130 V138 H327 V130" stroke="#dc2626" fill="none"></path>
    <text x="187" y="155" font-size="11" text-anchor="middle" fill="#dc2626">前缀提前变化，后续内容难以复用</text>
  </svg></div>
```

根据 OpenAI 当前官方文档，Prompt Cache 复用的是匹配前缀对应的 KV 状态，而不是之前生成的完整答案。模型、工具定义、工具顺序及上下文变化等因素，都可能影响缓存命中。

因此，开发 Agent 时需要注意：

| 推荐设计 | 应避免的设计 |
|---|---|
| 固定工具定义及顺序 | 每次随机排列工具 |
| 稳定的系统规则 | 每次重新改写系统规则 |
| 动态问题放在稳定前缀之后 | 在稳定前缀中插入随机 ID |
| 使用独立请求元数据记录时间 | 在提示词开头插入时间戳 |
| 在适当时机压缩上下文 | 每轮随意修改历史消息 |

但不能为了提高缓存命中率而保留已经失效的权限规则或业务数据。安全和正确性始终优先。

### 4.3 Prompt Cache 与普通响应缓存的区别

这是今天最容易混淆的知识点。

| 对比项 | Prompt Cache | Response Cache |
|---|---|---|
| 缓存内容 | 输入计算状态 | 完整响应 |
| 是否重新调用模型 | 是 | 命中时通常否 |
| 是否重新生成答案 | 是 | 否 |
| 是否适合不同问题 | 可以共享相同前缀 | 需要满足复用条件 |
| 是否产生输出 Token 费用 | 通常产生 | 未调用模型则不产生 |
| 主要优化目标 | 输入处理成本 | 整体请求成本 |

Cloudflare AI Gateway 的官方文档也明确区分了供应商的 Prompt Cache 与网关层的响应缓存。

---

## 五、Prompt Cache 到底能节省多少钱？

假设采用以下教学价格：

- 普通输入：2元/百万 Token。
- 缓存写入：2.5元/百万 Token。
- 缓存读取：0.2元/百万 Token。
- 输出：8元/百万 Token。

这些是假设价格，不代表某个真实模型的当前报价。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">Prompt Cache 降本模拟器</div><div class="d-row" style=""><span class="d-label">稳定前缀 Token</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>9,000</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">9000</span></div><input type="range" class="d-slider-input" min="1000" max="32000" step="1000" value="9000" style="--fill:25.81%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">动态输入 Token</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>1000</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">1000</span></div><input type="range" class="d-slider-input" min="100" max="5000" step="100" value="1000" style="--fill:18.37%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">输出 Token</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>500</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">500</span></div><input type="range" class="d-slider-input" min="100" max="3000" step="100" value="500" style="--fill:13.79%" data-sid="c3" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">每日请求量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>10,000</strong></p></div><div class="d-slider-wrap" data-slider="c4"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c4">10000</span></div><input type="range" class="d-slider-input" min="1000" max="100000" step="1000" value="10000" style="--fill:9.09%" data-sid="c4" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">前缀缓存命中率</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>90%</strong></p></div><div class="d-slider-wrap" data-slider="c5"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c5">90</span></div><input type="range" class="d-slider-input" min="0" max="100" step="1" value="90" style="--fill:90.00%" data-sid="c5" aria-label="滑块"/></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item"><span class="d-label">写入价格（元/百万）</span><input class="d-field d-input" type="number" data-sid="c6" value="2.5" placeholder=""/></div><div class="d-grid-item"><span class="d-label">读取价格（元/百万）</span><input class="d-field d-input" type="number" data-sid="c7" value="0.2" placeholder=""/></div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><span style="font-size:.86em;">无缓存</span><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#94a3b8;width:100%;height:24px;border-radius:4px;"></div></div><span style="font-weight:600;font-variant-numeric:tabular-nums;">¥240.00</span></div><div class="d-row" style="align-items:center;"><span style="font-size:.86em;">使用缓存</span><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:41.125%;height:24px;border-radius:4px;"></div></div><span style="font-weight:600;font-variant-numeric:tabular-nums;">¥98.70</span></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item"><div class="d-caption">每日净节省</div><div class="d-title" style="font-size:1.28em">¥141.30</div></div><div class="d-grid-item"><div class="d-caption">成本降幅</div><div class="d-title" style="font-size:1.28em">58.9%</div></div><div class="d-grid-item"><div class="d-caption">无缓存月度成本</div><div class="d-title" style="font-size:1.14em">¥7200.00</div></div><div class="d-grid-item"><div class="d-caption">使用缓存月度成本</div><div class="d-title" style="font-size:1.14em">¥2961.00</div></div></div><div class="d-caption">简化假设：每次命中均完整复用稳定前缀，每次未命中均产生一次前缀写入。未计入缓存基础设施成本。</div></div>
```

### 5.1 缓存也可能增加成本

如果缓存写入价格高于普通输入价格，而业务请求很少重复，那么启用缓存可能得不偿失。

设普通输入价格为 $P$，缓存写入价格为 $W$，缓存读取价格为 $R$。

一个前缀被使用 $n$次，其中首次写入，其余全部命中，则：

$$
C_{normal}=nP
$$

$$
C_{cache}=W+(n-1)R
$$

缓存有经济价值的条件是：

$$
nP>W+(n-1)R
$$

这意味着缓存策略不仅与 Token 长度有关，也与请求频率、生命周期、缓存命中率及供应商价格有关。

## 六、语义缓存：不同的问题也能复用答案吗？

### 6.1 传统缓存的局限

考虑员工提出的三个问题：

| 用户问题 | 业务意图 |
|---|---|
| 公司年假怎么申请？ | 查询年假申请流程 |
| 如何提交年假申请？ | 查询年假申请流程 |
| 年假审批需要找谁？ | 查询年假审批规则 |

前两个问题的文字不同，但可能具有相同的业务意图。

普通的精确匹配缓存无法识别这种关系。

语义缓存则利用之前第5周学习的 Embedding 和向量相似度技术，寻找含义相近的历史问题。

```svg
<svg viewBox="0 0 330 310" width="100%">
    <rect x="25" y="8" width="280" height="38" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
    <text x="165" y="32" text-anchor="middle" font-size="12" fill="currentColor">新问题：如何提交年假申请？</text>
    <path d="M165 46 V63 l-4 -5 m4 5 l4 -5" stroke="#94a3b8" fill="none"></path>
    <rect x="75" y="63" width="180" height="35" rx="6" fill="#64748b" fill-opacity=".1" stroke="#94a3b8"></rect>
    <text x="165" y="85" text-anchor="middle" font-size="12" fill="currentColor">Embedding 向量化</text>
    <path d="M165 98 V115 l-4 -5 m4 5 l4 -5" stroke="#94a3b8" fill="none"></path>
    <rect x="25" y="115" width="280" height="38" rx="6" fill="#64748b" fill-opacity=".1" stroke="#94a3b8"></rect>
    <text x="165" y="138" text-anchor="middle" font-size="12" fill="currentColor">在授权范围内检索历史问题</text>
    <path d="M165 153 V169" stroke="#94a3b8"></path>
    <path d="M165 169 L280 208 L165 247 L50 208 Z" fill="#d97706" fill-opacity=".08" stroke="#d97706"></path>
    <text x="165" y="203" font-size="11" text-anchor="middle" fill="currentColor">相似度、权限、版本</text>
    <text x="165" y="218" font-size="11" text-anchor="middle" fill="currentColor">均符合复用条件？</text>
    <path d="M50 208 H10 V260 H80 V270 M280 208 H320 V260 H250 V270" stroke="#94a3b8" fill="none"></path>
    <text x="14" y="247" font-size="10" fill="#0d9488">是</text>
    <text x="306" y="247" font-size="10" fill="#d97706">否</text>
    <rect x="8" y="270" width="144" height="34" rx="6" fill="#0d9488" fill-opacity=".1" stroke="#0d9488"></rect>
    <text x="80" y="291" text-anchor="middle" font-size="11" fill="currentColor">返回历史答案</text>
    <rect x="178" y="270" width="144" height="34" rx="6" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
    <text x="250" y="291" text-anchor="middle" font-size="11" fill="currentColor">正常调用 Agent</text>
  </svg>
```

### 6.2 相似度越高，就一定可以复用吗？

不一定。

来看以下教学示例。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">语义缓存误命中实验</div><div class="d-caption">原始问题：公司年假怎么申请？</div><div class="d-row" style=""><span class="d-label">相似度阈值</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>0.90</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">0.9</span></div><input type="range" class="d-slider-input" min="0.3" max="1" step="0.01" value="0.9" style="--fill:85.71%" data-sid="c1" aria-label="滑块"/></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">如何提交年假申请？</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.97</span></div><div class="d-box d-bar" style="background:var(--d-track);height:8px;border-radius:999px;overflow:hidden;"><div class="d-box d-bar" style="background:#0d9488;width:97%;height:8px;"></div></div><div class="d-caption">通过相似度筛选，示例中可复用</div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">如何取消年假申请？</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.94</span></div><div class="d-box d-bar" style="background:var(--d-track);height:8px;border-radius:999px;overflow:hidden;"><div class="d-box d-bar" style="background:#dc2626;width:94%;height:8px;"></div></div><div class="d-caption">通过相似度筛选，但业务意图不同，属于误命中</div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">试用期员工如何申请年假？</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.92</span></div><div class="d-box d-bar" style="background:var(--d-track);height:8px;border-radius:999px;overflow:hidden;"><div class="d-box d-bar" style="background:#dc2626;width:92%;height:8px;"></div></div><div class="d-caption">通过相似度筛选，但业务意图不同，属于误命中</div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">年假审批流程是什么？</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.89</span></div><div class="d-box d-bar" style="background:var(--d-track);height:8px;border-radius:999px;overflow:hidden;"><div class="d-box d-bar" style="background:#94a3b8;width:89%;height:8px;"></div></div><div class="d-caption">低于阈值，不命中</div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">如何申请差旅报销？</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.38</span></div><div class="d-box d-bar" style="background:var(--d-track);height:8px;border-radius:999px;overflow:hidden;"><div class="d-box d-bar" style="background:#94a3b8;width:38%;height:8px;"></div></div><div class="d-caption">低于阈值，不命中</div></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item"><div class="d-caption">相似度命中数</div><div class="d-title" style="font-size:1.28em">3</div></div><div class="d-grid-item"><div class="d-caption">潜在误命中数</div><div class="d-title" style="font-size:1.28em">2</div></div></div><div class="d-caption">相似度为人工构造的教学数据，不是实际 Embedding 模型计算结果。</div></div>
```

尤其需要注意这些情况：

“申请年假”和“取消年假”在语义空间中可能非常接近，但对应的业务动作完全相反。

“正式员工的年假政策”和“试用期员工的年假政策”可能只差几个字，答案却不一定相同。

因此，语义缓存的设计不能只依赖向量相似度。

生产系统还需要结合意图分类、实体匹配、用户权限、知识版本、时间有效性和业务风险等级等条件。

### 6.3 哪些业务适合语义缓存？

| 场景 | 适用程度 | 原因 |
|---|---|---|
| 公共产品 FAQ | 高 | 答案相对稳定 |
| 通用软件使用说明 | 高 | 重复意图较多 |
| 企业制度问答 | 有条件适用 | 需要版本和权限控制 |
| 实时库存查询 | 低 | 数据变化频繁 |
| 个人工资查询 | 不建议直接复用 | 涉及个人敏感数据 |
| 付款、审批、退款操作 | 不应缓存执行结果来替代操作 | 涉及真实业务副作用 |

---

## 七、工具结果缓存

Agent 与普通聊天机器人的区别之一，是它能够调用外部工具。

例如，一个企业运营 Agent 可能依次调用：

```text
get_department_info()
get_sales_report()
get_product_catalog()
get_inventory()
```

这些工具的结果具有不同的变化频率。

部门信息可能数天不变，商品库存却可能每秒发生变化。因此，不应该为所有工具设置相同的缓存有效期。

### 7.1 TTL：缓存的有效生命周期

TTL（Time To Live）用于限制缓存数据能够被复用的时间。

| 工具 | 示例 TTL | 额外要求 |
|---|---|---|
| 查询公开产品分类 | 1小时 | 产品更新时主动失效 |
| 查询部门基础信息 | 10分钟 | 组织架构版本控制 |
| 查询历史报表 | 5分钟 | 报表修订时失效 |
| 查询实时库存 | 0～5秒 | 交易前重新确认 |
| 查询当前用户权限 | 不建议长期缓存 | 权限撤销及时生效 |
| 执行付款或审批 | 不使用普通结果缓存 | 使用幂等机制 |

以上 TTL 是教学示例，需要根据实际业务一致性要求确定。

### 7.2 Cache-Aside 模式

这是传统后端开发中非常常见的缓存设计，也适用于 Agent 工具层。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 250" width="100%">

      <rect x="5" y="8" width="95" height="30" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".1"></rect>
      <text x="52.5" y="27" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Agent</text>
      <line x1="52.5" x2="52.5" y1="38" y2="242" stroke="#94a3b8" stroke-dasharray="4 4"></line>

      <rect x="122" y="8" width="95" height="30" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".1"></rect>
      <text x="169.5" y="27" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Cache</text>
      <line x1="169.5" x2="169.5" y1="38" y2="242" stroke="#94a3b8" stroke-dasharray="4 4"></line>

      <rect x="240" y="8" width="95" height="30" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".1"></rect>
      <text x="287.5" y="27" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">业务系统</text>
      <line x1="287.5" x2="287.5" y1="38" y2="242" stroke="#94a3b8" stroke-dasharray="4 4"></line>

      <path d="M52 62 H169 l-5 -4 m5 4 l-5 4" fill="none" stroke="#2563eb" stroke-width="1.2"></path>
      <text x="110.5" y="56" text-anchor="middle" font-size="10" fill="currentColor">1. 查询缓存</text>

      <path d="M169 93 H52 l5 -4 m-5 4 l5 4" fill="none" stroke="#2563eb" stroke-width="1.2"></path>
      <text x="110.5" y="87" text-anchor="middle" font-size="10" fill="currentColor">2. Cache Miss</text>

      <path d="M52 124 H287 l-5 -4 m5 4 l-5 4" fill="none" stroke="#2563eb" stroke-width="1.2"></path>
      <text x="169.5" y="118" text-anchor="middle" font-size="10" fill="currentColor">3. 查询真实数据</text>

      <path d="M287 155 H52 l5 -4 m-5 4 l5 4" fill="none" stroke="#2563eb" stroke-width="1.2"></path>
      <text x="169.5" y="149" text-anchor="middle" font-size="10" fill="currentColor">4. 返回数据</text>

      <path d="M52 186 H169 l-5 -4 m5 4 l-5 4" fill="none" stroke="#2563eb" stroke-width="1.2"></path>
      <text x="110.5" y="180" text-anchor="middle" font-size="10" fill="currentColor">5. 写入缓存</text>

      <path d="M169 217 H52 l5 -4 m-5 4 l5 4" fill="none" stroke="#2563eb" stroke-width="1.2"></path>
      <text x="110.5" y="211" text-anchor="middle" font-size="10" fill="currentColor">6. 写入成功</text>

  </svg><div class="d-caption">缓存未命中时的读取流程。命中且满足复用条件时，可直接返回缓存结果。</div></div>
```

当真实数据更新时，可以通过主动删除缓存、更新版本号、发布失效事件等方式减少旧数据被继续使用的风险。

### 7.3 缓存与幂等性不是同一个概念

例如，Agent 调用退款接口：

```python
refund_order(order_id="A001")
```

如果第一次调用成功，但网络超时导致 Agent 没有收到结果，Agent 可能再次尝试退款。

此时需要的是幂等键（Idempotency Key），由业务系统保证同一个业务操作不会被重复执行。

而不是简单地在 Redis 中缓存第一次退款结果。

因为缓存可能过期、丢失，或者第一次业务操作已经成功，但缓存尚未来得及写入。

**缓存解决重复计算问题，幂等性解决重复执行的业务正确性问题。**

---

## 八、企业案例：大模型网关如何设计缓存模块？

我们继续使用大模型网关作为工程案例。

```svg
<svg viewBox="0 0 340 410" width="100%">

      <rect x="35" y="5" width="270" height="46" rx="6" fill="#64748b" fill-opacity=".08" stroke="#94a3b8"></rect>
      <text x="170" y="23" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Agent / 企业应用</text>
      <text x="170" y="39" font-size="10" text-anchor="middle" fill="currentColor">用户身份 · 租户 · 请求参数</text>
      <path d="M170 51 V65" stroke="#94a3b8"></path>

      <rect x="35" y="65" width="270" height="46" rx="6" fill="#64748b" fill-opacity=".08" stroke="#94a3b8"></rect>
      <text x="170" y="83" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">身份认证与权限检查</text>
      <text x="170" y="99" font-size="10" text-anchor="middle" fill="currentColor">验证当前请求是否有权访问</text>
      <path d="M170 111 V125" stroke="#94a3b8"></path>

      <rect x="35" y="125" width="270" height="46" rx="6" fill="#64748b" fill-opacity=".08" stroke="#94a3b8"></rect>
      <text x="170" y="143" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">缓存策略模块</text>
      <text x="170" y="159" font-size="10" text-anchor="middle" fill="currentColor">场景分类 · 版本 · 风险判断</text>
      <path d="M170 171 V185" stroke="#94a3b8"></path>

    <rect x="35" y="185" width="270" height="45" rx="6" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
    <text x="170" y="204" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">精确缓存 / 语义缓存</text>
    <text x="170" y="219" font-size="10" text-anchor="middle" fill="currentColor">授权范围内查询</text>
    <path d="M170 230 V246 H80 V263 M170 246 H260 V263" fill="none" stroke="#94a3b8"></path>
    <text x="85" y="242" font-size="10" fill="#0d9488">命中</text>
    <text x="228" y="242" font-size="10" fill="#d97706">未命中</text>
    <rect x="8" y="263" width="145" height="50" rx="6" fill="#0d9488" fill-opacity=".1" stroke="#0d9488"></rect>
    <text x="80" y="283" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">返回缓存结果</text>
    <text x="80" y="299" font-size="10" text-anchor="middle" fill="currentColor">不调用生成模型</text>
    <rect x="187" y="263" width="145" height="50" rx="6" fill="#d97706" fill-opacity=".1" stroke="#d97706"></rect>
    <text x="260" y="283" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">调用模型供应商</text>
    <text x="260" y="299" font-size="10" text-anchor="middle" fill="currentColor">可使用 Prompt Cache</text>
    <path d="M80 313 V332 H170 V348 M260 313 V332 H170" stroke="#94a3b8" fill="none"></path>
    <rect x="35" y="348" width="270" height="50" rx="6" fill="#64748b" fill-opacity=".1" stroke="#94a3b8"></rect>
    <text x="170" y="368" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Usage Accounting</text>
    <text x="170" y="385" font-size="10" text-anchor="middle" fill="currentColor">实际消耗 · 缓存命中 · 成本 · Trace</text>
  </svg>
```

结合之前 SuperAgent 的统一 Token 额度设计，这里需要区分三个概念：

| 统计项目 | 作用 |
|---|---|
| Logical Tokens | 业务请求逻辑上的 Token 数量 |
| Provider Usage | 模型供应商实际报告的 Token 使用量 |
| Billable Cost | 根据供应商计费规则计算的货币成本 |

假设一次模型调用输入10000 Token，其中9000 Token 命中 Prompt Cache，输出500 Token。

如果产品规则按照供应商报告的全部输入、输出 Token 扣减额度，那么用户额度可以扣减10500 Token；但企业的货币成本需要按照普通输入、缓存读取、输出的不同价格分别计算。

如果请求直接命中网关的完整响应缓存，没有调用生成模型，那么本次生成模型的实际新增 Usage 为零。是否另外扣减业务额度，需要由产品规则明确规定，而不能伪造供应商 Usage。

这是基于此前网关设计的扩展教学建议，并非对当前仓库代码实现的核验。

## 九、企业缓存的安全设计

### 9.1 为什么不能只使用用户问题作为 Cache Key？

错误示例：

```python
cache_key = sha256(question.encode()).hexdigest()
```

假设两个不同公司的员工都提出：

> 查询本月销售额。

如果网关只使用问题作为缓存键，就可能把 A 公司的销售数据返回给 B 公司。

这是严重的租户隔离问题。

一个更合理的缓存键应考虑：

```json
{
  "tenant_id": "tenant_A",
  "principal_id": "user_001",
  "permission_version": "acl_v3",
  "knowledge_version": "kb_v12",
  "prompt_version": "prompt_v5",
  "model": "example-model",
  "question": "查询本月销售额"
}
```

但即使包含这些字段，也不能代替真正的权限检查。缓存命中前仍应验证当前用户是否有权访问对应数据。

### 9.2 常见缓存风险

| 风险 | 产生原因 | 防护措施 |
|---|---|---|
| 跨租户泄露 | 缓存键缺少租户信息 | 租户隔离 |
| 权限撤销后仍可读取 | 权限状态过期 | 实时授权、权限版本 |
| 旧知识继续被使用 | 知识库更新 | 版本控制、主动失效 |
| 语义误命中 | 相似度不等于业务一致 | 意图与实体校验 |
| 缓存污染 | 错误或恶意结果被保存 | 写入前校验 |
| 缓存击穿 | 热点缓存过期 | Singleflight、合理加锁 |
| 缓存雪崩 | 大量缓存同时失效 | TTL 抖动、限流 |
| 敏感数据泄露 | 缓存明文保存私密信息 | 最小化存储、加密与访问控制 |

---

## 十、代码实践：实现安全的 Agent 响应缓存

```widget
<div class="d-row" style="flex-wrap:wrap;"><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">💻</span> Python 3.11+</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">🗄️</span> SQLite</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">📦</span> 无第三方依赖</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">🔑</span> 无需 API Key</span></div>
```

本课先实现精确响应缓存，而不是直接引入 Redis 或向量数据库。

重点是理解缓存键、权限校验、TTL、知识版本及缓存命中统计。

### 10.1 创建项目

```text
day69/
├── cache_demo.py
└── test_cache.py
```

### 10.2 实现 SQLite 缓存

创建 `cache_demo.py`：

```python
import hashlib
import json
import sqlite3
import time

from dataclasses import dataclass

@dataclass(frozen=True)
class Scope:
    tenant_id: str
    user_id: str
    permission_version: str
    knowledge_version: str
    prompt_version: str
    model: str

class ResponseCache:

    def __init__(self, path=":memory:", clock=time.time):
        self.db = sqlite3.connect(path)
        self.clock = clock

        self.db.execute("""
            CREATE TABLE IF NOT EXISTS cache (
                cache_key TEXT PRIMARY KEY,
                response TEXT NOT NULL,
                expires_at REAL NOT NULL
            )
        """)

    def key(self, scope, question):
        payload = {
            "scope": vars(scope),
            "question": question,
        }

        raw = json.dumps(
            payload,
            sort_keys=True,
            ensure_ascii=False,
        )

        return hashlib.sha256(
            raw.encode("utf-8")
        ).hexdigest()

    def get(self, scope, question):
        key = self.key(scope, question)

        row = self.db.execute(
            """
            SELECT response, expires_at
            FROM cache
            WHERE cache_key = ?
            """,
            (key,),
        ).fetchone()

        if row is None:
            return None

        response, expires_at = row

        if self.clock() >= expires_at:
            self.db.execute(
                "DELETE FROM cache WHERE cache_key = ?",
                (key,),
            )
            self.db.commit()
            return None

        return response

    def put(self, scope, question, response, ttl=60):
        if ttl <= 0:
            return

        key = self.key(scope, question)

        self.db.execute(
            """
            INSERT OR REPLACE INTO cache
            VALUES (?, ?, ?)
            """,
            (key, response, self.clock() + ttl),
        )

        self.db.commit()

    def close(self):
        self.db.close()
```

注意，我们没有对问题进行随意的小写转换、标点删除或者语义归一化。

因为在某些业务中，字符差异可能具有实际意义。例如，订单编号、产品型号及代码片段。

### 10.3 实现 Agent 服务

继续添加：

```python
class AgentService:

    def __init__(self, cache, authorize, model):
        self.cache = cache
        self.authorize = authorize
        self.model = model

        self.hits = 0
        self.misses = 0
        self.model_calls = 0

    def ask(self, scope, question, ttl=60):

        # 每次请求都检查权限，包括缓存命中
        if not self.authorize(scope, question):
            raise PermissionError("Access denied")

        if ttl > 0:
            cached = self.cache.get(scope, question)

            if cached is not None:
                self.hits += 1
                return cached

        self.misses += 1
        self.model_calls += 1

        answer = self.model(scope, question)

        # 教学示例：仅缓存非空文本
        if isinstance(answer, str) and answer.strip():
            self.cache.put(
                scope, question, answer, ttl
            )

        return answer

    def metrics(self):
        total = self.hits + self.misses

        return {
            "cache_hits": self.hits,
            "cache_misses": self.misses,
            "model_calls": self.model_calls,
            "hit_rate": (
                self.hits / total if total else 0
            ),
        }
```

这里通过依赖注入的方式传入权限校验函数和模型调用函数。

未来可以将 Mock 模型替换成真实模型 API，而不用重写缓存模块。

### 10.4 构造无密钥 Mock 实验

继续添加：

```python
def mock_model(scope, question):
    return f"{scope.tenant_id}: 请在 HR 系统申请年假"

if __name__ == "__main__":
    cache = ResponseCache()

    service = AgentService(
        cache=cache,
        authorize=lambda scope, q: True,
        model=mock_model,
    )

    scope = Scope(
        tenant_id="company_A",
        user_id="employee_001",
        permission_version="acl_v1",
        knowledge_version="kb_v1",
        prompt_version="prompt_v1",
        model="mock",
    )

    for _ in range(5):
        print(service.ask(scope, "如何申请年假？"))

    print(service.metrics())

    cache.close()
```

运行：

```bash
python3 cache_demo.py
```

预期统计结果：

```text
{
    'cache_hits': 4,
    'cache_misses': 1,
    'model_calls': 1,
    'hit_rate': 0.8
}
```

五次请求的模拟结果

```widget
<div class="d-row" style="align-items:center;"><span style="font-size:.86em;">请求 </span><div class="d-box d-col" style="background:var(--d-code-bg);border-radius:4px;overflow:hidden;flex:1 1 0%;"><div class="d-box d-bar" style="height:20px;border-radius:4px;"></div></div><span style="font-size:.86em;"></span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span style="font-size:.86em;">请求 </span><div class="d-box d-col" style="background:var(--d-code-bg);border-radius:4px;overflow:hidden;flex:1 1 0%;"><div class="d-box d-bar" style="height:20px;border-radius:4px;"></div></div><span style="font-size:.86em;"></span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span style="font-size:.86em;">请求 </span><div class="d-box d-col" style="background:var(--d-code-bg);border-radius:4px;overflow:hidden;flex:1 1 0%;"><div class="d-box d-bar" style="height:20px;border-radius:4px;"></div></div><span style="font-size:.86em;"></span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span style="font-size:.86em;">请求 </span><div class="d-box d-col" style="background:var(--d-code-bg);border-radius:4px;overflow:hidden;flex:1 1 0%;"><div class="d-box d-bar" style="height:20px;border-radius:4px;"></div></div><span style="font-size:.86em;"></span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span style="font-size:.86em;">请求 </span><div class="d-box d-col" style="background:var(--d-code-bg);border-radius:4px;overflow:hidden;flex:1 1 0%;"><div class="d-box d-bar" style="height:20px;border-radius:4px;"></div></div><span style="font-size:.86em;"></span></div>
```

---

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item"><div class="d-caption">模型调用次数</div><div class="d-title" style="font-size:1.28em">5 → 1</div></div><div class="d-grid-item"><div class="d-caption">调用次数降幅</div><div class="d-title" style="font-size:1.28em">80%</div></div></div>
```

基于固定 Mock 请求推导的结果，条形长度仅表示示意耗时，不是实测延迟。

注意：这里的 `authorize=lambda scope, q: True` 仅用于本地教学。它不是企业权限认证的实现。

### 10.5 编写单元测试

创建 `test_cache.py`：

```python
import unittest

from dataclasses import replace

from cache_demo import (
    Scope,
    ResponseCache,
    AgentService,
    mock_model,
)

class CacheTests(unittest.TestCase):

    def setUp(self):
        self.now = 1000
        self.allowed = True

        self.cache = ResponseCache(
            clock=lambda: self.now
        )

        self.scope = Scope(
            "tenant_A",
            "user_1",
            "acl_v1",
            "kb_v1",
            "prompt_v1",
            "mock",
        )

        self.agent = AgentService(
            self.cache,
            lambda s, q: self.allowed,
            mock_model,
        )

    def tearDown(self):
        self.cache.close()

    def test_cache_hit(self):
        self.agent.ask(self.scope, "Q")
        self.agent.ask(self.scope, "Q")

        self.assertEqual(self.agent.hits, 1)
        self.assertEqual(self.agent.model_calls, 1)

    def test_tenant_isolation(self):
        self.agent.ask(self.scope, "Q")

        other = replace(
            self.scope, tenant_id="tenant_B"
        )

        answer = self.agent.ask(other, "Q")

        self.assertTrue(answer.startswith("tenant_B"))
        self.assertEqual(self.agent.model_calls, 2)

    def test_user_isolation(self):
        self.agent.ask(self.scope, "Q")

        other = replace(
            self.scope, user_id="user_2"
        )

        self.agent.ask(other, "Q")

        self.assertEqual(self.agent.model_calls, 2)

    def test_expiration(self):
        self.agent.ask(self.scope, "Q", ttl=10)

        self.now += 11

        self.agent.ask(self.scope, "Q", ttl=10)

        self.assertEqual(self.agent.model_calls, 2)

    def test_knowledge_version(self):
        self.agent.ask(self.scope, "Q")

        updated = replace(
            self.scope, knowledge_version="kb_v2"
        )

        self.agent.ask(updated, "Q")

        self.assertEqual(self.agent.model_calls, 2)

    def test_permission_revoked(self):
        self.agent.ask(self.scope, "Q")

        self.allowed = False

        with self.assertRaises(PermissionError):
            self.agent.ask(self.scope, "Q")

        self.assertEqual(self.agent.hits, 0)

    def test_cache_disabled(self):
        self.agent.ask(self.scope, "Q", ttl=0)
        self.agent.ask(self.scope, "Q", ttl=0)

        self.assertEqual(self.agent.model_calls, 2)

if __name__ == "__main__":
    unittest.main()
```

执行：

```bash
python3 -m unittest -v
```

预期7项测试全部通过。

### 10.6 这段代码距离生产环境还有多远？

这只是用于学习缓存核心原理的最小实现。

生产环境仍需补齐：

| 能力 | 当前实现 |
|---|---|
| 精确缓存 | 已设计 |
| TTL | 已设计 |
| 租户和用户隔离 | 缓存键层面已设计 |
| 权限实时校验 | 提供接口，未实现真实 RBAC |
| 知识版本隔离 | 已设计 |
| 多进程并发 | 未实现 |
| 缓存容量限制 | 未实现 |
| 主动失效机制 | 未实现 |
| 敏感数据加密 | 未实现 |
| 语义缓存 | 未实现 |
| 真实模型 API | 未接入 |

本课代码使用 Python 标准库，不依赖易变的第三方 SDK。真实模型接入需要 API Key，并根据所选供应商的实际接口处理 Usage 和缓存计费字段。

---

## 十一、如何评估缓存优化是否有效？

不能仅仅看缓存命中率。

如果一个 Agent 的语义缓存命中率达到95%，但经常返回错误答案，那么它的缓存设计实际上是失败的。

### 11.1 核心评测指标

| 指标 | 计算方式或含义 |
|---|---|
| Request Cache Hit Rate | 命中请求数 ÷ 可统计请求数 |
| Cached Token Ratio | 缓存读取 Token ÷ 总输入 Token |
| False Hit Rate | 错误复用次数 ÷ 缓存命中次数 |
| Net Cost Savings | 无缓存基准成本 − 启用缓存后的综合成本 |
| Latency Reduction | 启用缓存前后的延迟差异 |
| Stale Response Rate | 过期或失效答案占比 |
| Unauthorized Cache Hits | 未授权缓存命中次数 |

### 11.2 不同缓存命中率的性能表现

```chart
{"chartType":"line","xKey":"hit","series":[{"dataKey":"cost","label":"每日模型费用","valuePrefix":"¥"}],"data":[{"hit":"0%","cost":500},{"hit":"20%","cost":400},{"hit":"40%","cost":300},{"hit":"60%","cost":200},{"hit":"80%","cost":100},{"hit":"95%","cost":25}]}
```

完整响应缓存的理想化成本模型：每日10000个请求，单次模型费用0.05元，不计缓存基础设施、检索及校验费用。

在真实企业系统中，建议使用相同评测数据集分别运行无缓存和有缓存两个方案，对比成功率、准确率、成本、延迟及安全指标。

这也正是下一课建立评测流水线的基础。

## 十二、课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">今日作业清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/6</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#0d9488;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行缓存程序**

      <div class="d-caption">观察5次相同请求是否只调用一次模型。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行单元测试**

      <div class="d-caption">检查租户隔离、用户隔离、TTL、权限撤销等7项测试。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加模型版本测试**

      <div class="d-caption">修改模型名称后，验证旧缓存不会被错误复用。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：设计工具缓存策略**

      <div class="d-caption">为库存、部门信息、历史报表、付款接口分别设计缓存策略。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：实现语义缓存**

      <div class="d-caption">使用 Embedding 和相似度检索，并增加意图、实体和权限校验。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：设计网关缓存计费**

      <div class="d-caption">区分 Prompt Cache 命中与完整响应缓存命中时的 Usage 和费用。</div>
    </span></label></div>
```

### 作业验收标准

| 验收项目 | 通过条件 |
|---|---|
| 重复请求 | 5次请求仅产生1次 Mock 模型调用 |
| 租户隔离 | 不同租户无法复用对方的响应 |
| 用户隔离 | 不同用户不会直接共享个人缓存 |
| TTL | 缓存过期后重新调用模型 |
| 权限撤销 | 已有缓存不能绕过权限检查 |
| 版本变更 | 旧版本缓存不再被新版本命中 |
| 禁用缓存 | 每次请求正常执行模型调用 |
| 业务正确性 | 写操作不依赖普通响应缓存保证幂等 |

当前作业状态：待提交，尚未批改。

## 十三、课后自测

提交自测

## 十四、参考资料

本次于北京时间2026年12月16日检索了相关官方技术资料。

```widget
<div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><a href="https://developers.openai.com/api/docs/guides/prompt-caching" target="_blank" rel="noopener">OpenAI — Prompt Caching</a></p><div class="d-caption">重点阅读前缀匹配、缓存断点、写入与读取计费规则。</div></div></div>
```

---

```widget
<div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><a href="https://developers.openai.com/api/docs/guides/keep-prefix-unchanged" target="_blank" rel="noopener">OpenAI — Keep the prefix unchanged</a></p><div class="d-caption">了解多轮 Agent 如何保持上下文前缀稳定。</div></div></div>
```

---

```widget
<div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><a href="https://platform.claude.com/docs/en/build-with-claude/prompt-caching" target="_blank" rel="noopener">Anthropic — Prompt Caching</a></p><div class="d-caption">了解缓存断点、生命周期及供应商之间的实现差异。</div></div></div>
```

---

```widget
<div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><a href="https://developers.cloudflare.com/ai-gateway/features/prompt-caching/" target="_blank" rel="noopener">Cloudflare AI Gateway — Prompt Caching</a></p><div class="d-caption">了解模型供应商缓存与网关响应缓存的区别。</div></div></div>
```

---

```widget
<div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><a href="https://arxiv.org/abs/1706.03762" target="_blank" rel="noopener">Attention Is All You Need</a></p><div class="d-caption">2017年 Transformer 原始论文，用于复习注意力机制。</div></div></div>
```

前四项官方文档已在本次检索中获得相关内容；Transformer 原始论文作为基础延伸阅读，本次未单独重新核验全文。供应商的缓存价格、最小长度、TTL 和 API 参数具有时效性，实际接入时应按具体模型重新确认。
