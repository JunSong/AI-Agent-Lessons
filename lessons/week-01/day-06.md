---
lesson: 6
week: 1
day: 6
title: "模型 API 与成本管理"
license: CC-BY-NC-SA-4.0
---
# 第 06 课：模型 API 与成本管理
```widget
<div class="d-row" style="align-items:center;justify-content:between;"><div class="d-caption">W1 · Day 6 · 大模型基础篇</div><p class="d-p"><strong>6 / 84 课</strong></p></div>
```

```widget
<div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">学习时间</div>
      <strong>75 分钟</strong>
    </div><div class="d-grid-item">
      <div class="d-caption">学习难度</div>
      <strong>入门进阶</strong>
    </div><div class="d-grid-item">
      <div class="d-caption">Mock 实验费用</div>
      <strong>0 元</strong>
    </div></div>
```

前五节课，我们分别学习了 AI 基础知识、大模型生成原理、Token 与上下文窗口、Prompt 与角色消息，以及结构化输出。

今天，我们要将这些知识串联起来，解决一个实际的软件工程问题：

**如何将大语言模型作为一种可管理、可替换、可计量的计算资源，接入自己的软件系统？**

这节课也是理解大模型网关（Model Gateway）设计原理的重要基础。

---

## 一、学习目标

- 理解模型 API 的请求响应机制、身份认证以及模型推理服务的基本工作过程。
- 掌握 Token 用量统计、费用计算、上下文预算、限流和异常处理机制。
- 实现支持真实模型与 Mock 模型切换的统一客户端，并建立基础成本管理能力。

## 二、模型 API 到底是什么？

### 2.1 使用 ChatGPT 与调用模型 API 的区别

平时使用 ChatGPT 时，我们面对的是一个已经开发完成的 AI 应用。

这个应用不仅包含大模型，还可能包含会话管理、记忆、工具调用、文件处理、权限管理等功能。

而通过 API 调用模型时，我们需要自己实现其中许多应用层能力。

```svg
<svg viewBox="0 0 340 295" width="100%">
    <rect x="5" y="5" width="160" height="280" rx="10" fill="#2563eb" fill-opacity=".04" stroke="#2563eb"></rect>
    <rect x="175" y="5" width="160" height="280" rx="10" fill="#0d9488" fill-opacity=".04" stroke="#0d9488"></rect>
    <text x="85" y="28" font-size="14" font-weight="bold" text-anchor="middle" fill="#2563eb">使用 AI 产品</text>
    <text x="255" y="28" font-size="14" font-weight="bold" text-anchor="middle" fill="#0d9488">开发 AI 产品</text>

      <rect x="15" y="45" width="140" height="40" rx="6" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="85" y="69" font-size="12" text-anchor="middle" fill="currentColor">用户</text>

      <rect x="15" y="103" width="140" height="40" rx="6" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="85" y="127" font-size="12" text-anchor="middle" fill="currentColor">ChatGPT 应用</text>

      <rect x="15" y="161" width="140" height="40" rx="6" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="85" y="185" font-size="12" text-anchor="middle" fill="currentColor">会话 / 工具 / 记忆</text>

      <rect x="15" y="219" width="140" height="40" rx="6" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="85" y="243" font-size="12" text-anchor="middle" fill="currentColor">大语言模型</text>

      <rect x="185" y="45" width="140" height="40" rx="6" fill="#0d9488" fill-opacity=".1" stroke="#0d9488"></rect>
      <text x="255" y="69" font-size="12" text-anchor="middle" fill="currentColor">企业用户</text>

      <rect x="185" y="103" width="140" height="40" rx="6" fill="#0d9488" fill-opacity=".1" stroke="#0d9488"></rect>
      <text x="255" y="127" font-size="12" text-anchor="middle" fill="currentColor">你开发的应用</text>

      <rect x="185" y="161" width="140" height="40" rx="6" fill="#0d9488" fill-opacity=".1" stroke="#0d9488"></rect>
      <text x="255" y="185" font-size="12" text-anchor="middle" fill="currentColor">你实现的业务逻辑</text>

      <rect x="185" y="219" width="140" height="40" rx="6" fill="#0d9488" fill-opacity=".1" stroke="#0d9488"></rect>
      <text x="255" y="243" font-size="12" text-anchor="middle" fill="currentColor">模型 API</text>

      <path d="M85 85 v18 m-4 -5 l4 5 l4 -5 M255 85 v18 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M85 143 v18 m-4 -5 l4 5 l4 -5 M255 143 v18 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M85 201 v18 m-4 -5 l4 5 l4 -5 M255 201 v18 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

  </svg>
```

| 对比维度 | AI 产品 | 模型 API |
|---|---|---|
| 使用者 | 普通用户 | 软件开发者 |
| 交互方式 | 聊天界面 | HTTP 请求 |
| 会话管理 | 产品提供 | 应用负责或使用服务端能力 |
| 业务逻辑 | 产品预设 | 自行开发 |
| 权限管理 | 产品提供 | 自行设计 |
| 计费方式 | 订阅或其他方式 | 通常按用量计费 |
| 扩展能力 | 受产品限制 | 可自行构建 |

模型 API 本质上是将模型的推理能力封装成一个远程服务。

### 2.2 为什么不直接在自己的服务器上运行大模型？

当然可以。但需要考虑不同部署方式的成本。

| 维度 | 云端模型 API | 自部署模型 |
|---|---|---|
| 初始投入 | 通常较低 | 需要计算资源 |
| GPU 管理 | 服务商负责 | 自己负责 |
| 模型更新 | 服务商维护 | 自己维护 |
| 数据控制 | 取决于服务协议 | 自主控制程度较高 |
| 扩缩容 | 相对方便 | 需要自行建设 |
| 成本结构 | 按量或容量付费 | 硬件、电力、运维等 |

对于刚开始学习 Agent 开发的人，先通过 API 理解模型调用机制，再研究本地推理和私有化部署，是更容易掌握原理的路线。

---

## 三、一次模型 API 调用经历了什么？

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 495" width="100%">

      <rect x="20" y="5" width="300" height="43" rx="7" fill="#64748b" fill-opacity=".08" stroke="#64748b"></rect>
      <text x="170" y="22" font-size="12" font-weight="bold" text-anchor="middle" fill="#64748b">业务应用</text>
      <text x="170" y="38" font-size="10" text-anchor="middle" fill="currentColor">用户问题、系统指令、历史消息</text>

      <rect x="20" y="67" width="300" height="43" rx="7" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="170" y="84" font-size="12" font-weight="bold" text-anchor="middle" fill="#2563eb">模型客户端</text>
      <text x="170" y="100" font-size="10" text-anchor="middle" fill="currentColor">构建请求、认证、超时控制</text>

      <rect x="20" y="129" width="300" height="43" rx="7" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="170" y="146" font-size="12" font-weight="bold" text-anchor="middle" fill="#2563eb">API 服务入口</text>
      <text x="170" y="162" font-size="10" text-anchor="middle" fill="currentColor">认证、权限、限流、请求校验</text>

      <rect x="20" y="191" width="300" height="43" rx="7" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
      <text x="170" y="208" font-size="12" font-weight="bold" text-anchor="middle" fill="#7c3aed">模型推理服务</text>
      <text x="170" y="224" font-size="10" text-anchor="middle" fill="currentColor">请求调度、Tokenization</text>

      <rect x="20" y="253" width="300" height="43" rx="7" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
      <text x="170" y="270" font-size="12" font-weight="bold" text-anchor="middle" fill="#7c3aed">Prefill 阶段</text>
      <text x="170" y="286" font-size="10" text-anchor="middle" fill="currentColor">处理输入上下文</text>

      <rect x="20" y="315" width="300" height="43" rx="7" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
      <text x="170" y="332" font-size="12" font-weight="bold" text-anchor="middle" fill="#7c3aed">Decode 阶段</text>
      <text x="170" y="348" font-size="10" text-anchor="middle" fill="currentColor">逐步生成后续 Token</text>

      <rect x="20" y="377" width="300" height="43" rx="7" fill="#0d9488" fill-opacity=".08" stroke="#0d9488"></rect>
      <text x="170" y="394" font-size="12" font-weight="bold" text-anchor="middle" fill="#0d9488">响应封装</text>
      <text x="170" y="410" font-size="10" text-anchor="middle" fill="currentColor">输出内容、用量、状态</text>

      <rect x="20" y="439" width="300" height="43" rx="7" fill="#0d9488" fill-opacity=".08" stroke="#0d9488"></rect>
      <text x="170" y="456" font-size="12" font-weight="bold" text-anchor="middle" fill="#0d9488">业务应用</text>
      <text x="170" y="472" font-size="10" text-anchor="middle" fill="currentColor">结果校验、成本记录、后续处理</text>

      <path d="M170 48 v19 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M170 110 v19 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M170 172 v19 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M170 234 v19 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M170 296 v19 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M170 358 v19 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M170 420 v19 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

  </svg><div class="d-caption">典型模型推理服务的逻辑架构，不代表某个供应商的实际内部部署。</div></div>
```

### 3.1 Prefill：处理输入

假设你向模型发送了 2,000 个 Token。

对于典型的自回归 Transformer 模型，系统需要处理输入上下文，并建立后续生成所需的中间状态。

这个过程通常称为 Prefill。

### 3.2 Decode：生成输出

完成输入处理后，模型开始预测后续 Token。

生成一个 Token，再根据更新后的上下文生成下一个 Token，直到满足停止条件。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 150" width="100%">
    <text x="10" y="16" font-size="11" fill="currentColor">Prefill：处理输入序列</text>

      <rect x="10" y="27" width="58" height="32" rx="5" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></rect>
      <text x="39" y="47" font-size="10" text-anchor="middle" fill="currentColor">公司</text>

      <rect x="74" y="27" width="58" height="32" rx="5" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></rect>
      <text x="103" y="47" font-size="10" text-anchor="middle" fill="currentColor">VPN</text>

      <rect x="138" y="27" width="58" height="32" rx="5" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></rect>
      <text x="167" y="47" font-size="10" text-anchor="middle" fill="currentColor">无法</text>

      <rect x="202" y="27" width="58" height="32" rx="5" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></rect>
      <text x="231" y="47" font-size="10" text-anchor="middle" fill="currentColor">连接</text>

      <rect x="266" y="27" width="58" height="32" rx="5" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></rect>
      <text x="295" y="47" font-size="10" text-anchor="middle" fill="currentColor">怎么办</text>

    <path d="M170 59 V83 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>
    <text x="10" y="94" font-size="11" fill="currentColor">Decode：逐步生成输出</text>

      <rect x="10" y="107" width="67" height="30" rx="5" fill="#0d9488" fill-opacity=".12" stroke="#0d9488"></rect>
      <text x="43" y="126" font-size="11" text-anchor="middle" fill="currentColor">请</text>
      <path d="M77 122 h15 m-4 -4 l4 4 l-4 4" stroke="#94a3b8" fill="none"></path>

      <rect x="92" y="107" width="67" height="30" rx="5" fill="#0d9488" fill-opacity=".12" stroke="#0d9488"></rect>
      <text x="125" y="126" font-size="11" text-anchor="middle" fill="currentColor">检查</text>
      <path d="M159 122 h15 m-4 -4 l4 4 l-4 4" stroke="#94a3b8" fill="none"></path>

      <rect x="174" y="107" width="67" height="30" rx="5" fill="#0d9488" fill-opacity=".12" stroke="#0d9488"></rect>
      <text x="207" y="126" font-size="11" text-anchor="middle" fill="currentColor">网络</text>
      <path d="M241 122 h15 m-4 -4 l4 4 l-4 4" stroke="#94a3b8" fill="none"></path>

      <rect x="256" y="107" width="67" height="30" rx="5" fill="#0d9488" fill-opacity=".12" stroke="#0d9488"></rect>
      <text x="289" y="126" font-size="11" text-anchor="middle" fill="currentColor">连接</text>

  </svg><div class="d-caption">Token 划分仅用于教学示意，不代表真实 Tokenizer 的分词结果。</div></div>
```

### 3.3 为什么输出 Token 往往比输入 Token 贵？

典型 Transformer 推理过程中，输入序列可以较大程度地并行处理，而自回归生成具有逐步依赖的特点。

输出阶段还涉及模型参数访问、KV Cache 读取、采样等操作。

这也是理解模型推理成本的重要切入点。不过，供应商的实际定价还受到硬件、模型规模、缓存策略、服务等级和商业策略等因素影响，不能仅通过计算原理推导出价格。

---

## 四、模型 API 的请求与响应

本课使用 OpenAI Responses API 作为具体示例，但课程架构不绑定某个模型供应商。

### 4.1 HTTP 请求结构

```http
POST /v1/responses
Host: api.openai.com
Authorization: Bearer YOUR_API_KEY
Content-Type: application/json
```

请求体：

```json
{
  "model": "YOUR_MODEL_ID",
  "input": [
    {
      "role": "developer",
      "content": "你是企业IT服务台助手。"
    },
    {
      "role": "user",
      "content": "我的VPN连接不上怎么办？"
    }
  ],
  "max_output_tokens": 500,
  "store": false
}
```

其中 `model` 需要替换为你的 API 账户实际支持的模型 ID。

### 4.2 核心参数

| 参数 | 用途 |
|---|---|
| `model` | 指定模型 |
| `input` | 输入消息 |
| `instructions` | 提供额外指令 |
| `max_output_tokens` | 限制生成用量 |
| `text.format` | 配置结构化输出 |
| `store` | 控制该接口的响应存储选项 |
| `stream` | 是否使用流式响应 |
| `previous_response_id` | 在支持的情况下关联前序响应 |

`store=false` 不等于所有服务端数据都不会被保留，企业的数据合规要求仍需结合供应商的数据政策进行评估。

这些参数属于 OpenAI Responses API 的接口设计，其他供应商不一定完全相同。

### 4.3 响应结构

以下是简化后的教学示例：

```json
{
  "id": "resp_example",
  "status": "completed",
  "output": [
    {
      "type": "message",
      "role": "assistant",
      "content": [
        {
          "type": "output_text",
          "text": "请先检查网络连接。"
        }
      ]
    }
  ],
  "usage": {
    "input_tokens": 1200,
    "input_tokens_details": {
      "cached_tokens": 800
    },
    "output_tokens": 300,
    "output_tokens_details": {
      "reasoning_tokens": 100
    },
    "total_tokens": 1500
  }
}
```

重点关注 `usage`。

在上述示例中：

- 输入 Token：1,200。
- 其中缓存输入 Token：800。
- 输出 Token：300。
- 其中推理 Token：100。
- 总 Token：1,500。

缓存 Token 是输入 Token 的子集，推理 Token 是这里输出 Token 的子集，不能再次叠加计算。

---

## 五、模型 API 的成本计算

### 5.1 基础计费公式

假设供应商采用普通输入、缓存输入和输出三种价格：

$$
C=\frac{(I-K)P_i+KP_c+OP_o}{10^6}
$$

其中：

| 符号 | 含义 |
|---|---|
| \(I\) | 总输入 Token |
| \(K\) | 缓存输入 Token |
| \(O\) | 总输出 Token |
| \(P_i\) | 每百万普通输入 Token 单价 |
| \(P_c\) | 每百万缓存输入 Token 单价 |
| \(P_o\) | 每百万输出 Token 单价 |

这个公式适用于本课简化的文本计费模型。真实账单还可能包含工具费用、缓存写入费用、多模态费用或其他收费项。

### 5.2 交互式成本计算器

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">LLM API 成本实验室</div><div class="d-caption">以下价格均为教学假设，不代表任何模型当前官方报价。</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <span class="d-label">单次输入 Token</span>
      <input class="d-field d-input" type="number" data-sid="c1" value="2000" placeholder=""/>
    </div><div class="d-grid-item">
      <span class="d-label">其中缓存 Token</span>
      <input class="d-field d-input" type="number" data-sid="c2" value="1000" placeholder=""/>
    </div><div class="d-grid-item">
      <span class="d-label">单次输出 Token</span>
      <input class="d-field d-input" type="number" data-sid="c3" value="500" placeholder=""/>
    </div><div class="d-grid-item">
      <span class="d-label">每月请求次数</span>
      <input class="d-field d-input" type="number" data-sid="c4" value="10000" placeholder=""/>
    </div></div><hr class="d-divider"/><div class="d-caption">单价（美元 / 百万 Token）</div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
      <span class="d-label">普通输入</span>
      <input class="d-field d-input" type="number" data-sid="c5" value="2" placeholder=""/>
    </div><div class="d-grid-item">
      <span class="d-label">缓存输入</span>
      <input class="d-field d-input" type="number" data-sid="c6" value="0.2" placeholder=""/>
    </div><div class="d-grid-item">
      <span class="d-label">输出</span>
      <input class="d-field d-input" type="number" data-sid="c7" value="8" placeholder=""/>
    </div></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
        <div class="d-caption">单次调用成本</div>
        <div class="d-title" style="font-size:1.28em">$0.006200</div>
      </div><div class="d-grid-item">
        <div class="d-caption">预计每月成本</div>
        <div class="d-title" style="font-size:1.55em">$62.00</div>
      </div></div><div class="d-box d-bar" style="background:var(--d-track);height:22px;border-radius:4px;display:flex;flex-direction:row;overflow:hidden;"><div class="d-box" style="background:#2563eb;width:32.25806451612903%;"></div><div class="d-box" style="background:#0d9488;width:3.225806451612903%;"></div><div class="d-box" style="background:#d97706;width:64.51612903225806%;"></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot" style="background:#2563eb;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><span style="font-size:.86em;">普通输入</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">$20.00</span><div class="d-caption">32.3%</div></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot" style="background:#0d9488;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><span style="font-size:.86em;">缓存输入</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">$2.00</span><div class="d-caption">3.2%</div></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot" style="background:#d97706;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><span style="font-size:.86em;">输出</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">$40.00</span><div class="d-caption">64.5%</div></div><hr class="d-divider"/><div class="d-caption">预计月度总消耗：25,000,000 Token</div><span style="color:#16a34a;font-size:.86em;">相比无缓存计费，每月节省 $18.00</span></div>
```

你可以尝试将输出 Token 从 500 增加到 2,000，观察费用变化；也可以将缓存 Token 改为 0，观察缓存带来的成本差异。

### 5.3 为什么 Agent 比普通聊天应用更容易产生高成本？

普通问答应用可能只调用一次模型。

Agent 完成一个任务时，可能需要进行任务规划、工具选择、工具结果分析、失败重试以及最终总结。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">单次任务的累计 Token 消耗</div><div class="d-caption">假设性企业 Agent 执行过程</div><div class="d-chart"><svg viewBox="0 0 560 280" preserveAspectRatio="xMidYMid meet" role="img"><line x1="54" y1="228.0" x2="544" y2="228.0" stroke="currentColor" stroke-opacity=".13" stroke-width="1"/><text x="46" y="232.0" text-anchor="end" font-size="11" fill="currentColor" fill-opacity=".6">0</text><line x1="54" y1="175.0" x2="544" y2="175.0" stroke="currentColor" stroke-opacity=".13" stroke-width="1"/><text x="46" y="179.0" text-anchor="end" font-size="11" fill="currentColor" fill-opacity=".6">2000</text><line x1="54" y1="122.0" x2="544" y2="122.0" stroke="currentColor" stroke-opacity=".13" stroke-width="1"/><text x="46" y="126.0" text-anchor="end" font-size="11" fill="currentColor" fill-opacity=".6">4000</text><line x1="54" y1="69.0" x2="544" y2="69.0" stroke="currentColor" stroke-opacity=".13" stroke-width="1"/><text x="46" y="73.0" text-anchor="end" font-size="11" fill="currentColor" fill-opacity=".6">6000</text><line x1="54" y1="16.0" x2="544" y2="16.0" stroke="currentColor" stroke-opacity=".13" stroke-width="1"/><text x="46" y="20.0" text-anchor="end" font-size="11" fill="currentColor" fill-opacity=".6">8000</text><text x="103.0" y="246" text-anchor="middle" font-size="10.5" fill="currentColor" fill-opacity=".7">任务规划</text><text x="201.0" y="246" text-anchor="middle" font-size="10.5" fill="currentColor" fill-opacity=".7">工具选择</text><text x="299.0" y="246" text-anchor="middle" font-size="10.5" fill="currentColor" fill-opacity=".7">结果分析</text><text x="397.0" y="246" text-anchor="middle" font-size="10.5" fill="currentColor" fill-opacity=".7">失败重试</text><text x="495.0" y="246" text-anchor="middle" font-size="10.5" fill="currentColor" fill-opacity=".7">最终总结</text><rect x="67.7" y="175.0" width="33.3" height="53.0" rx="3" fill="#6ea8fe" fill-opacity=".9"/><text x="84.4" y="170.0" text-anchor="middle" font-size="10" fill="currentColor" fill-opacity=".8">2000</text><rect x="103.0" y="214.8" width="33.3" height="13.3" rx="3" fill="#4ade80" fill-opacity=".9"/><text x="119.6" y="209.8" text-anchor="middle" font-size="10" fill="currentColor" fill-opacity=".8">500</text><rect x="165.7" y="148.5" width="33.3" height="79.5" rx="3" fill="#6ea8fe" fill-opacity=".9"/><text x="182.4" y="143.5" text-anchor="middle" font-size="10" fill="currentColor" fill-opacity=".8">3000</text><rect x="201.0" y="220.1" width="33.3" height="7.9" rx="3" fill="#4ade80" fill-opacity=".9"/><text x="217.6" y="215.1" text-anchor="middle" font-size="10" fill="currentColor" fill-opacity=".8">300</text><rect x="263.7" y="95.5" width="33.3" height="132.5" rx="3" fill="#6ea8fe" fill-opacity=".9"/><text x="280.4" y="90.5" text-anchor="middle" font-size="10" fill="currentColor" fill-opacity=".8">5000</text><rect x="299.0" y="206.8" width="33.3" height="21.2" rx="3" fill="#4ade80" fill-opacity=".9"/><text x="315.6" y="201.8" text-anchor="middle" font-size="10" fill="currentColor" fill-opacity=".8">800</text><rect x="361.7" y="69.0" width="33.3" height="159.0" rx="3" fill="#6ea8fe" fill-opacity=".9"/><text x="378.4" y="64.0" text-anchor="middle" font-size="10" fill="currentColor" fill-opacity=".8">6000</text><rect x="397.0" y="212.1" width="33.3" height="15.9" rx="3" fill="#4ade80" fill-opacity=".9"/><text x="413.6" y="207.1" text-anchor="middle" font-size="10" fill="currentColor" fill-opacity=".8">600</text><rect x="459.7" y="16.0" width="33.3" height="212.0" rx="3" fill="#6ea8fe" fill-opacity=".9"/><text x="476.4" y="11.0" text-anchor="middle" font-size="10" fill="currentColor" fill-opacity=".8">8000</text><rect x="495.0" y="201.5" width="33.3" height="26.5" rx="3" fill="#4ade80" fill-opacity=".9"/><text x="511.6" y="196.5" text-anchor="middle" font-size="10" fill="currentColor" fill-opacity=".8">1000</text><line x1="54" y1="228" x2="544" y2="228" stroke="currentColor" stroke-opacity=".3" stroke-width="1"/></svg><div class="d-chart-legends"><span class="d-chart-legend"><i style="background:#6ea8fe"></i>输入 Token</span><span class="d-chart-legend"><i style="background:#4ade80"></i>输出 Token</span></div></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">模型调用次数</div>
      <div class="d-title" style="font-size:1.28em">5 次</div>
    </div><div class="d-grid-item">
      <div class="d-caption">累计消耗</div>
      <div class="d-title" style="font-size:1.28em">27,200 Token</div>
    </div></div></div>
```

每次调用模型，都可能需要重新传入系统指令、历史消息和工具结果。

因此，用户只发送了一句话，并不意味着系统只产生一次模型调用费用。

---

## 六、理解 Prompt Caching

### 6.1 为什么需要缓存？

假设企业客服 Agent 的系统指令有 3,000 个 Token，而每次用户问题只有 100 个 Token。

如果每天调用 10,000 次，那么仅重复的系统指令就涉及 3,000 万输入 Token。

这些重复计算存在优化空间。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>三次模型请求</strong></p><div class="d-caption">请求 1</div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-col" style="background:#2563eb;border-radius:4px;flex:3 1 0%;padding:calc(var(--d-unit) * 2);"><span style="color:#ffffff;font-size:.86em;">系统指令</span></div><div class="d-box d-col" style="background:#0d9488;border-radius:4px;flex:3 1 0%;padding:calc(var(--d-unit) * 2);"><span style="color:#ffffff;font-size:.86em;">固定知识</span></div><div class="d-box d-col" style="background:#d97706;border-radius:4px;flex:2 1 0%;padding:calc(var(--d-unit) * 2);"><span style="color:#ffffff;font-size:.86em;">用户问题 A</span></div></div><div class="d-caption">请求 2</div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-col" style="background:#2563eb;border-radius:4px;flex:3 1 0%;padding:calc(var(--d-unit) * 2);"><span style="color:#ffffff;font-size:.86em;">系统指令</span></div><div class="d-box d-col" style="background:#0d9488;border-radius:4px;flex:3 1 0%;padding:calc(var(--d-unit) * 2);"><span style="color:#ffffff;font-size:.86em;">固定知识</span></div><div class="d-box d-col" style="background:#d97706;border-radius:4px;flex:2 1 0%;padding:calc(var(--d-unit) * 2);"><span style="color:#ffffff;font-size:.86em;">用户问题 B</span></div></div><div class="d-caption">请求 3</div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-col" style="background:#2563eb;border-radius:4px;flex:3 1 0%;padding:calc(var(--d-unit) * 2);"><span style="color:#ffffff;font-size:.86em;">系统指令</span></div><div class="d-box d-col" style="background:#0d9488;border-radius:4px;flex:3 1 0%;padding:calc(var(--d-unit) * 2);"><span style="color:#ffffff;font-size:.86em;">固定知识</span></div><div class="d-box d-col" style="background:#d97706;border-radius:4px;flex:2 1 0%;padding:calc(var(--d-unit) * 2);"><span style="color:#ffffff;font-size:.86em;">用户问题 C</span></div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">↑</span><span style="color:#16a34a;font-size:.86em;">相同前缀可能复用已有计算结果</span></div></div>
```

Prompt Caching 的一种常见实现思路是复用相同输入前缀对应的推理中间状态，从而减少重复计算。

### 6.2 Prompt Cache 与普通应用缓存的区别

| 对比 | Prompt Cache | 应用结果缓存 |
|---|---|---|
| 缓存对象 | 输入计算相关状态 | 完整业务响应 |
| 是否仍调用模型 | 通常需要 | 命中时可不调用 |
| 是否重新生成答案 | 通常需要 | 通常不需要 |
| 是否可能减少费用 | 是 | 是 |
| 是否需要业务失效策略 | 视实现而定 | 必须考虑 |

Prompt Cache 并不是将之前的答案直接返回给用户。

在设计 Prompt 时，可以尽量将稳定的系统指令、工具定义和固定内容放在前面，将动态用户输入放在后面。

实际缓存命中条件、保留时间和收费方式由具体供应商决定。

---

## 七、模型服务为什么需要限流？

传统 API 网关通常重点关注请求数量。

而大模型 API 的资源消耗不仅取决于请求数量，还取决于每个请求涉及的 Token 数量。

### 7.1 RPM 与 TPM

| 指标 | 含义 |
|---|---|
| RPM | 每分钟请求数 |
| TPM | 每分钟 Token 数 |
| RPD | 每日请求数 |
| TPD | 每日 Token 数 |
| Concurrency | 同时执行的请求数量 |
| Spend Limit | 费用限制 |

模型服务可能同时设置多个限制，任意一项达到上限都可能影响请求处理。

### 7.2 限流模拟实验

```widget
<div class="d-box d-card" style=""><p class="d-p"><strong>模型 API 限流模拟器</strong></p><div class="d-caption">假设服务商限制为 60 RPM、100,000 TPM。</div><div class="d-row" style="align-items:center;"><span class="d-label">每分钟请求数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>30 次</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">30</span></div><input type="range" class="d-slider-input" min="1" max="100" step="1" value="30" style="--fill:29.29%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><span class="d-label">每次请求的计量 Token</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3,000</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">3000</span></div><input type="range" class="d-slider-input" min="100" max="10000" step="100" value="3000" style="--fill:29.29%" data-sid="c2" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><span style="font-size:.86em;">RPM 使用率</span><div style="flex:1;min-width:4px"></div><span style="color:default;font-size:.86em;">30 / 60</span></div><div class="d-box d-bar" style="background:var(--d-track);height:10px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:50%;height:10px;border-radius:999px;"></div></div><div class="d-row" style="align-items:center;"><span style="font-size:.86em;">TPM 使用率</span><div style="flex:1;min-width:4px"></div><span style="color:default;font-size:.86em;">90,000 / 100,000</span></div><div class="d-box d-bar" style="background:var(--d-track);height:10px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:90%;height:10px;border-radius:999px;"></div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><p class="d-p"><strong>处于模拟服务限制内</strong></p></div><div class="d-caption">按当前单次 Token 数，理论上每分钟最多允许 33 次请求。真实供应商的限流计量规则可能不同。</div></div>
```

这解释了为什么传统 API 网关只依靠 QPS 或 RPM，往往无法完整解决大模型服务的资源治理问题。

大模型网关还需要理解 Token 用量、模型价格、输出上限和任务级累计消耗。

---

## 八、模型 API 的异常处理

### 8.1 HTTP 成功不代表业务成功

即使服务器返回 HTTP 200，模型响应仍可能存在拒绝回答、输出截断、内容为空或者业务校验失败等情况。

因此，不能简单地认为：

```python
if response.status_code == 200:
    success = True
```

一个可靠的模型客户端至少需要区分以下异常。

| 异常 | 可能原因 | 建议处理 |
|---|---|---|
| 400 | 参数错误 | 修正请求 |
| 401 | API Key 无效 | 检查凭证 |
| 403 | 权限不足 | 检查授权 |
| 404 | 模型或资源不存在 | 检查模型配置 |
| 429 | 限流或额度问题 | 区分错误原因 |
| 500 / 503 | 服务异常 | 适当有限重试 |
| Timeout | 网络或推理超时 | 标记结果不确定 |
| Incomplete | 输出未完整生成 | 不直接作为完整结果使用 |
| Refusal | 模型拒绝 | 单独处理 |
| Schema Error | 结构不合法 | 应用层校验 |

尤其是 HTTP 429，并不一定只是临时限流，也可能意味着额度耗尽或费用限制。

### 8.2 指数退避 Exponential Backoff

假设系统收到临时限流错误。

如果所有请求立即重试，可能进一步加剧服务压力。

一种常见做法是指数退避：

$$
d_n=\min(d_{\max},d_0 \times 2^n)+J
$$

其中 $J$是随机抖动。

```chart
{"chartType":"bar","xKey":"attempt","series":[{"dataKey":"delay","label":"等待时间","valueSuffix":" 秒"}],"data":[{"attempt":"重试 1","delay":1},{"attempt":"重试 2","delay":2},{"attempt":"重试 3","delay":4},{"attempt":"重试 4","delay":8},{"attempt":"重试 5","delay":16}]}
```

如果服务器返回 `Retry-After`，还应遵守服务器要求的最短等待时间。

但是，超时后的请求可能已经在服务端执行并产生费用。因此，不能假设所有失败请求都是免费的，也不应该无条件重放已经产生业务副作用的操作。

---

## 九、企业案例：IT 服务台模型调用层

我们继续沿用前几节课的企业 IT 工单助手。

此前，我们已经学习了消息构建、上下文预算、工单结构化输出以及业务校验。

今天新增模型调用层和成本统计层。

```svg
<svg viewBox="0 0 340 415" width="100%">
    <rect x="45" y="5" width="250" height="40" rx="7" fill="#64748b" fill-opacity=".1" stroke="#64748b"></rect>
    <text x="170" y="29" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">企业 IT 工单助手</text>
    <path d="M170 45 V65" stroke="#94a3b8"></path>
    <rect x="45" y="65" width="250" height="40" rx="7" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
    <text x="170" y="89" text-anchor="middle" font-size="12" fill="currentColor">消息构建与上下文预算</text>
    <path d="M170 105 V125" stroke="#94a3b8"></path>
    <rect x="15" y="125" width="310" height="145" rx="9" fill="#7c3aed" fill-opacity=".06" stroke="#7c3aed"></rect>
    <text x="170" y="146" text-anchor="middle" font-size="13" font-weight="bold" fill="#7c3aed">统一模型调用层 · 本课新增</text>

      <rect x="25" y="160" width="140" height="40" rx="5" fill="#7c3aed" fill-opacity=".1" stroke="#7c3aed" stroke-opacity=".5"></rect>
      <text x="95" y="184" font-size="12" text-anchor="middle" fill="currentColor">模型适配器</text>

      <rect x="175" y="160" width="140" height="40" rx="5" fill="#7c3aed" fill-opacity=".1" stroke="#7c3aed" stroke-opacity=".5"></rect>
      <text x="245" y="184" font-size="12" text-anchor="middle" fill="currentColor">成本计算</text>

      <rect x="25" y="213" width="140" height="40" rx="5" fill="#7c3aed" fill-opacity=".1" stroke="#7c3aed" stroke-opacity=".5"></rect>
      <text x="95" y="237" font-size="12" text-anchor="middle" fill="currentColor">异常处理</text>

      <rect x="175" y="213" width="140" height="40" rx="5" fill="#7c3aed" fill-opacity=".1" stroke="#7c3aed" stroke-opacity=".5"></rect>
      <text x="245" y="237" font-size="12" text-anchor="middle" fill="currentColor">用量记录</text>

    <path d="M170 270 V287 H85 V300 M170 287 H255 V300" stroke="#94a3b8" fill="none"></path>
    <rect x="10" y="300" width="150" height="40" rx="6" fill="#0d9488" fill-opacity=".1" stroke="#0d9488"></rect>
    <text x="85" y="324" text-anchor="middle" font-size="12" fill="currentColor">Mock 模型</text>
    <rect x="180" y="300" width="150" height="40" rx="6" fill="#0d9488" fill-opacity=".1" stroke="#0d9488"></rect>
    <text x="255" y="324" text-anchor="middle" font-size="12" fill="currentColor">真实模型 API</text>
    <path d="M85 340 V355 H170 V370 M255 340 V355 H170" stroke="#94a3b8" fill="none"></path>
    <rect x="45" y="370" width="250" height="38" rx="6" fill="#d97706" fill-opacity=".1" stroke="#d97706"></rect>
    <text x="170" y="393" text-anchor="middle" font-size="12" fill="currentColor">结构校验与业务审核</text>
  </svg>
```

本阶段的系统只负责生成工单建议、记录模型用量和计算教学成本。

它不负责自动修复服务器、修改员工权限、重置账号密码或执行其他未经授权的操作。

---

## 十、代码实践：实现统一模型客户端

### 10.1 项目结构

```text
ai-agent-course/
└── day06/
    ├── model_client.py
    ├── demo.py
    └── test_day06.py
```

环境要求：Python 3.11+。

本课采用 Python 标准库直接调用 HTTP REST API，不需要安装第三方 SDK。这是为了先理解 API 原理，避免过早依赖框架。

Mock 实验不需要 API Key。

### 10.2 实现统一数据结构

文件：`model_client.py`

```python
from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol
import json
import os
import urllib.request
import urllib.error

class ModelError(RuntimeError):
    pass

@dataclass(frozen=True)
class Usage:
    input_tokens: int
    output_tokens: int
    cached_tokens: int = 0

    def __post_init__(self):
        for value in (
            self.input_tokens,
            self.output_tokens,
            self.cached_tokens,
        ):
            if type(value) is not int or value < 0:
                raise ValueError("Token用量必须为非负整数")

        if self.cached_tokens > self.input_tokens:
            raise ValueError("缓存Token超过输入Token")

    @property
    def total_tokens(self):
        return self.input_tokens + self.output_tokens

@dataclass(frozen=True)
class Price:
    input_price: Decimal
    cached_price: Decimal
    output_price: Decimal

    def __post_init__(self):
        for value in (
            self.input_price,
            self.cached_price,
            self.output_price,
        ):
            if not value.is_finite() or value < 0:
                raise ValueError("价格必须为有限非负数")

    def calculate(self, usage: Usage):
        normal = usage.input_tokens - usage.cached_tokens

        return (
            normal * self.input_price
            + usage.cached_tokens * self.cached_price
            + usage.output_tokens * self.output_price
        ) / Decimal("1000000")

@dataclass(frozen=True)
class ModelResult:
    text: str
    usage: Usage
    model: str

class ModelClient(Protocol):
    def complete(
        self,
        messages: list[dict],
        max_output_tokens: int = 500,
    ) -> ModelResult:
        ...

class MockClient:
    def complete(self, messages, max_output_tokens=500):
        if max_output_tokens <= 0:
            raise ValueError("输出预算必须大于0")

        return ModelResult(
            text="请检查VPN客户端和网络连接。",
            usage=Usage(
                input_tokens=1200,
                output_tokens=300,
                cached_tokens=800,
            ),
            model="mock-model",
        )

class OpenAIClient:
    URL = "https://api.openai.com/v1/responses"

    def __init__(self, model, api_key=None):
        self.model = model
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")

        if not self.api_key:
            raise ValueError("缺少OPENAI_API_KEY")

    def complete(self, messages, max_output_tokens=500):
        if max_output_tokens <= 0:
            raise ValueError("输出预算必须大于0")

        payload = {
            "model": self.model,
            "input": messages,
            "max_output_tokens": max_output_tokens,
            "store": False,
        }

        request = urllib.request.Request(
            self.URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(
                request, timeout=60
            ) as response:
                data = json.load(response)

        except urllib.error.HTTPError as e:
            raise ModelError(
                f"模型HTTP错误: {e.code}"
            ) from e

        except (urllib.error.URLError, TimeoutError) as e:
            raise ModelError(
                "模型连接失败或超时，计费状态未知"
            ) from e

        except (ValueError, UnicodeError) as e:
            raise ModelError("响应无法解析") from e

        return self.parse_response(data)

    @staticmethod
    def parse_response(data):
        if data.get("status") != "completed":
            raise ModelError("模型响应未完整完成")

        texts = []

        for item in data.get("output", []):
            if item.get("type") != "message":
                continue

            for part in item.get("content", []):
                if part.get("type") == "refusal":
                    raise ModelError("模型拒绝回答")

                if part.get("type") == "output_text":
                    texts.append(part["text"])

        if not texts or not "".join(texts).strip():
            raise ModelError("模型未返回有效文本")

        try:
            raw_usage = data["usage"]

            usage = Usage(
                input_tokens=raw_usage["input_tokens"],
                output_tokens=raw_usage["output_tokens"],
                cached_tokens=raw_usage[
                    "input_tokens_details"
                ]["cached_tokens"],
            )

            return ModelResult(
                text="".join(texts),
                usage=usage,
                model=data["model"],
            )

        except (KeyError, TypeError, ValueError) as e:
            raise ModelError(
                "模型用量数据缺失或不合法"
            ) from e
```

### 10.3 代码设计说明

这里有三个重要的工程设计。

**第一，统一模型接口。** 业务层只依赖 `ModelClient`，而不需要知道底层模型如何部署。

**第二，将输出内容与用量数据分开。** 模型返回的文本用于业务处理，Usage 用于成本统计、配额管理和可观测性建设。

**第三，使用 Decimal 计算费用。** 金额计算不宜直接依赖二进制浮点数，避免累计计算过程中出现不必要的精度误差。

当前实现是最小教学客户端，尚未实现生产级响应 Schema 验证、自动重试、流式传输或失败请求的完整账单对账。

---

## 十一、实现成本记录与模型切换

文件：`demo.py`

```python
import argparse
import os
from decimal import Decimal

from model_client import (
    MockClient,
    OpenAIClient,
    Price,
)

def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--provider",
        choices=["mock", "openai"],
        default="mock",
    )

    parser.add_argument(
        "--question",
        default="公司VPN连接不上怎么办？",
    )

    args = parser.parse_args()

    if args.provider == "mock":
        client = MockClient()
    else:
        client = OpenAIClient(
            model=os.environ["MODEL_ID"]
        )

    messages = [
        {
            "role": "developer",
            "content": "你是企业IT服务台助手。",
        },
        {
            "role": "user",
            "content": args.question,
        },
    ]

    result = client.complete(
        messages,
        max_output_tokens=500,
    )

    # 教学假设价格，不代表真实模型报价
    price = Price(
        Decimal("2"),
        Decimal("0.2"),
        Decimal("8"),
    )

    cost = price.calculate(result.usage)

    print("模型:", result.model)
    print("回答:", result.text)
    print("输入Token:", result.usage.input_tokens)
    print("缓存Token:", result.usage.cached_tokens)
    print("输出Token:", result.usage.output_tokens)
    print("总Token:", result.usage.total_tokens)
    print("教学估算费用: USD", cost)

if __name__ == "__main__":
    main()
```

### 11.1 无密钥运行

```bash
python demo.py --provider mock
```

预期输出：

```text
模型: mock-model
回答: 请检查VPN客户端和网络连接。
输入Token: 1200
缓存Token: 800
输出Token: 300
总Token: 1500
教学估算费用: USD 0.00336
```

手动验证费用：

$$
400\times\frac{2}{10^6}=0.0008
$$

$$
800\times\frac{0.2}{10^6}=0.00016
$$

$$
300\times\frac{8}{10^6}=0.0024
$$

总费用为 0.00336 美元。

### 11.2 使用真实模型

这一步需要有效的 API Key，并可能产生实际费用。

在 Mac 终端中执行：

```bash
read -s "OPENAI_API_KEY?请输入API Key: "
export OPENAI_API_KEY

export MODEL_ID="你的实际模型ID"

python demo.py --provider openai
```

上述 `read` 写法适用于 macOS 默认的 zsh。

API Key 不应该硬编码到源码、提交到 GitHub 或输出到日志中。

模型 ID、模型支持情况及真实价格需要根据你的 API 账户配置确定。本课程序即使使用真实模型，也仍然按照教学假设价格计算费用，不能将结果当作实际账单。

---

## 十二、自动化测试

文件：`test_day06.py`

```python
import unittest
from decimal import Decimal

from model_client import (
    Usage,
    Price,
    MockClient,
    OpenAIClient,
    ModelError,
)

class ModelClientTest(unittest.TestCase):

    def setUp(self):
        self.price = Price(
            Decimal("2"),
            Decimal("0.2"),
            Decimal("8"),
        )

    def test_total_tokens(self):
        usage = Usage(1200, 300, 800)
        self.assertEqual(usage.total_tokens, 1500)

    def test_cached_cost(self):
        usage = Usage(1200, 300, 800)

        self.assertEqual(
            self.price.calculate(usage),
            Decimal("0.00336"),
        )

    def test_without_cache(self):
        usage = Usage(1200, 300)

        self.assertEqual(
            self.price.calculate(usage),
            Decimal("0.0048"),
        )

    def test_negative_usage(self):
        with self.assertRaises(ValueError):
            Usage(-1, 100)

    def test_invalid_cache(self):
        with self.assertRaises(ValueError):
            Usage(100, 100, 200)

    def test_invalid_price(self):
        with self.assertRaises(ValueError):
            Price(
                Decimal("-1"),
                Decimal("0"),
                Decimal("1"),
            )

    def test_mock(self):
        result = MockClient().complete([])

        self.assertEqual(result.model, "mock-model")
        self.assertEqual(result.usage.total_tokens, 1500)

    def test_incomplete(self):
        with self.assertRaises(ModelError):
            OpenAIClient.parse_response({
                "status": "incomplete"
            })

    def test_refusal(self):
        with self.assertRaises(ModelError):
            OpenAIClient.parse_response({
                "status": "completed",
                "output": [{
                    "type": "message",
                    "content": [{
                        "type": "refusal",
                        "refusal": "拒绝回答",
                    }],
                }],
            })

    def test_response_parsing(self):
        result = OpenAIClient.parse_response({
            "status": "completed",
            "model": "test-model",
            "output": [{
                "type": "message",
                "content": [{
                    "type": "output_text",
                    "text": "测试回答",
                }],
            }],
            "usage": {
                "input_tokens": 1200,
                "output_tokens": 300,
                "input_tokens_details": {
                    "cached_tokens": 800,
                },
            },
        })

        self.assertEqual(result.text, "测试回答")
        self.assertEqual(result.usage.total_tokens, 1500)

if __name__ == "__main__":
    unittest.main()
```

执行测试：

```bash
python -m unittest -v
```

预期结果：

```text
Ran 10 tests

OK
```

以上是根据源码推导的预期结果，本次尚未实际执行这 10 项测试。

---

## 十三、企业级进阶知识：模型网关如何管理额度？

这个知识点对于有传统软件开发经验的人尤其重要。

如果我们要限制一个企业员工每月只能使用 100 万 Token，仅仅在模型调用结束后记录用量是不够的。

因为多个并发请求可能同时通过额度检查。

### 13.1 先检查再扣减的并发问题

```svg
<svg viewBox="0 0 340 275" width="100%">
    <rect x="100" y="5" width="140" height="38" rx="6" fill="#64748b" fill-opacity=".1" stroke="#64748b"></rect>
    <text x="170" y="28" font-size="12" text-anchor="middle" fill="currentColor">剩余额度 1,000</text>
    <path d="M170 43 V58 H85 V70 M170 58 H255 V70" stroke="#94a3b8" fill="none"></path>

      <rect x="10" y="70" width="150" height="52" rx="6" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="85" y="89" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">请求 A</text>
      <text x="85" y="108" text-anchor="middle" font-size="11" fill="currentColor">预计消耗 800</text>
      <path d="M85 122 V140" stroke="#94a3b8"></path>
      <rect x="10" y="140" width="150" height="40" rx="6" fill="#0d9488" fill-opacity=".1" stroke="#0d9488"></rect>
      <text x="85" y="164" font-size="12" text-anchor="middle" fill="#0d9488">额度检查通过</text>

      <rect x="180" y="70" width="150" height="52" rx="6" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="255" y="89" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">请求 B</text>
      <text x="255" y="108" text-anchor="middle" font-size="11" fill="currentColor">预计消耗 800</text>
      <path d="M255 122 V140" stroke="#94a3b8"></path>
      <rect x="180" y="140" width="150" height="40" rx="6" fill="#0d9488" fill-opacity=".1" stroke="#0d9488"></rect>
      <text x="255" y="164" font-size="12" text-anchor="middle" fill="#0d9488">额度检查通过</text>

    <path d="M85 180 V197 H170 V215 M255 180 V197 H170" stroke="#94a3b8" fill="none"></path>
    <rect x="40" y="215" width="260" height="52" rx="7" fill="#dc2626" fill-opacity=".08" stroke="#dc2626"></rect>
    <text x="170" y="236" font-size="13" font-weight="bold" text-anchor="middle" fill="#dc2626">实际消耗 1,600 Token</text>
    <text x="170" y="253" font-size="11" text-anchor="middle" fill="currentColor">超出额度 600 Token</text>
  </svg>
```

两个请求都读取到相同的剩余额度，都认为自己可以执行。

这是典型的并发竞争问题，而不是大模型本身的问题。

### 13.2 预留与结算机制

一种常见的解决思路是调用前预留额度，调用后根据实际用量结算。

```svg
<svg viewBox="0 0 340 320" width="100%">

      <rect x="20" y="5" width="300" height="45" rx="7" fill="#0d9488" fill-opacity=".07" stroke="#0d9488"></rect>
      <text x="170" y="23" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">接收模型调用请求</text>
      <text x="170" y="39" font-size="10" text-anchor="middle" fill="currentColor">计算预计最大用量</text>

      <rect x="20" y="68" width="300" height="45" rx="7" fill="#0d9488" fill-opacity=".07" stroke="#0d9488"></rect>
      <text x="170" y="86" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">原子额度预留</text>
      <text x="170" y="102" font-size="10" text-anchor="middle" fill="currentColor">检查可用额度并冻结预算</text>

      <rect x="20" y="131" width="300" height="45" rx="7" fill="#0d9488" fill-opacity=".07" stroke="#0d9488"></rect>
      <text x="170" y="149" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">执行模型调用</text>
      <text x="170" y="165" font-size="10" text-anchor="middle" fill="currentColor">获得实际Usage</text>

      <rect x="20" y="194" width="300" height="45" rx="7" fill="#0d9488" fill-opacity=".07" stroke="#0d9488"></rect>
      <text x="170" y="212" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">实际用量结算</text>
      <text x="170" y="228" font-size="10" text-anchor="middle" fill="currentColor">扣减实际消耗，释放剩余预留</text>

      <rect x="20" y="257" width="300" height="45" rx="7" fill="#0d9488" fill-opacity=".07" stroke="#0d9488"></rect>
      <text x="170" y="275" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">记录用量流水</text>
      <text x="170" y="291" font-size="10" text-anchor="middle" fill="currentColor">支持审计、对账与去重</text>

      <path d="M170 50 v18 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M170 113 v18 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M170 176 v18 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M170 239 v18 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

  </svg>
```

### 13.3 额度预留交互实验

```widget
<div class="d-box d-card" style=""><p class="d-p"><strong>Token 额度预留模拟器</strong></p><div class="d-row" style="align-items:center;"><span class="d-label">初始额度</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>1,000 Token</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">1000</span></div><input type="range" class="d-slider-input" min="500" max="3000" step="100" value="1000" style="--fill:20.00%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><span class="d-label">预计消耗</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>800 Token</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">800</span></div><input type="range" class="d-slider-input" min="100" max="2000" step="100" value="800" style="--fill:36.84%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><span class="d-label">实际消耗</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>500 Token</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">500</span></div><input type="range" class="d-slider-input" min="0" max="800" step="100" value="500" style="--fill:62.50%" data-sid="c3" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-box d-bar" style="background:var(--d-track);height:26px;border-radius:4px;display:flex;flex-direction:row;overflow:hidden;"><div class="d-box" style="background:#dc2626;width:0%;"></div><div class="d-box" style="background:#d97706;width:0%;"></div><div class="d-box d-col" style="background:#0d9488;flex:1 1 0%;"></div></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">已消耗</div>
      <div class="d-title" style="font-size:1.14em">0</div>
    </div><div class="d-grid-item">
      <div class="d-caption">已预留</div>
      <div class="d-title" style="font-size:1.14em">0</div>
    </div><div class="d-grid-item">
      <div class="d-caption">可用额度</div>
      <div class="d-title" style="font-size:1.14em">1000</div>
    </div></div><button class="d-btn d-btn-block" type="button"  data-bsid="b4">发起模型调用并预留额度</button><button class="d-btn d-btn-block" type="button"  data-bsid="b5">完成调用并结算</button><div class="d-caption">简化的单请求模型。生产系统还需处理并发事务、重复结算、未知用量、超额消耗及异常恢复。</div></div>
```

真正的模型网关还需要考虑请求唯一标识、任务累计计费、额度周期、失败后的对账以及多模型统一计量。

这些内容后续会在企业架构、持久化和任务队列课程中继续深入。

---

## 十四、企业开发常见错误

| 错误设计 | 后果 | 改进方式 |
|---|---|---|
| API Key 写死在源码 | 凭证泄漏 | 环境变量或密钥管理服务 |
| 模型调用没有超时 | 请求长期占用资源 | 设置超时与任务截止时间 |
| 所有异常都重试 | 费用和请求量放大 | 区分异常类型 |
| 只统计输出 Token | 低估成本 | 记录完整 Usage |
| 缓存 Token 重复计费 | 费用统计错误 | 区分普通输入和缓存输入 |
| 用量缺失时默认零 | 账单失真 | 标记未知用量并对账 |
| 仅限制请求次数 | 无法控制 Token 消耗 | RPM 与 TPM 联合治理 |
| 调用结束才检查额度 | 并发超额 | 原子预留与结算 |
| 模型供应商写死在业务代码 | 难以切换模型 | 统一模型适配器 |

---

## 十五、课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;"><p class="d-p"><strong>必做作业</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">0 / 4</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **运行统一模型客户端**

      <span style="font-size:.86em;">创建本课三个Python文件，运行Mock模式。</span>

      <div class="d-caption">验收标准：正确输出1,500 Token及0.00336美元教学费用。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **运行自动化测试**

      <span style="font-size:.86em;">执行python -m unittest -v。</span>

      <div class="d-caption">验收标准：10项测试全部通过，并保留终端结果。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **增加成本预算检查**

      <span style="font-size:.86em;">调用模型前，根据预计输入和最大输出计算保守费用。</span>

      <div class="d-caption">验收标准：预计费用超过预算时拒绝调用模型。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **实现累计用量统计**

      <span style="font-size:.86em;">连续执行10次Mock请求，累计输入、输出和缓存Token。</span>

      <div class="d-caption">验收标准：总Token为15,000，累计教学费用为0.0336美元。</div>
    </span></label><hr class="d-divider"/><p class="d-p"><strong>选做作业</strong></p><p class="d-p">使用真实模型 API 发起一次请求，记录实际返回的 Usage，并根据该模型的官方价格计算费用。不要在作业中提交 API Key。</p></div>
```

### 15.1 预算检查参考实现

```python
def check_budget(
    price,
    estimated_input,
    max_output,
    budget,
):
    estimated = Usage(
        input_tokens=estimated_input,
        output_tokens=max_output,
        cached_tokens=0,
    )

    cost = price.calculate(estimated)

    if cost > budget:
        raise ValueError("预计费用超过预算")

    return cost
```

这里不提前假设缓存命中，因此在本课简化计费模型下，估算相对保守。

但如果输入 Token 估算不准确，或者实际模型存在其他收费项，这仍然不是严格的费用上限。

### 15.2 累计用量参考实现

```python
client = MockClient()

total_tokens = 0
total_cost = Decimal("0")

for _ in range(10):
    result = client.complete([])

    total_tokens += result.usage.total_tokens
    total_cost += price.calculate(result.usage)

assert total_tokens == 15000
assert total_cost == Decimal("0.0336")
```

实际企业系统中，这些数据不能只保存在内存中，而需要持久化、并发安全和可审计的用量流水。

---

## 十六、知识自测

提交并查看答案

---

## 十七、本课知识全景图

```svg
<svg viewBox="0 0 340 365" width="100%">
    <rect x="60" y="5" width="220" height="38" rx="7" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></rect>
    <text x="170" y="28" font-size="14" font-weight="bold" text-anchor="middle" fill="currentColor">模型 API 与成本管理</text>
    <path d="M170 43 V60 H85 V75 M170 60 H255 V75" stroke="#94a3b8" fill="none"></path>

      <rect x="5" y="75" width="160" height="44" rx="6" fill="#2563eb" fill-opacity=".07" stroke="#2563eb"></rect>
      <text x="85" y="92" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">模型调用</text>
      <text x="85" y="108" font-size="10" text-anchor="middle" fill="currentColor">请求、认证、响应</text>

      <rect x="175" y="75" width="160" height="44" rx="6" fill="#0d9488" fill-opacity=".07" stroke="#0d9488"></rect>
      <text x="255" y="92" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">资源计量</text>
      <text x="255" y="108" font-size="10" text-anchor="middle" fill="currentColor">输入、输出、缓存</text>

      <rect x="5" y="135" width="160" height="44" rx="6" fill="#2563eb" fill-opacity=".07" stroke="#2563eb"></rect>
      <text x="85" y="152" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">推理过程</text>
      <text x="85" y="168" font-size="10" text-anchor="middle" fill="currentColor">Prefill / Decode</text>

      <rect x="175" y="135" width="160" height="44" rx="6" fill="#0d9488" fill-opacity=".07" stroke="#0d9488"></rect>
      <text x="255" y="152" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">成本计算</text>
      <text x="255" y="168" font-size="10" text-anchor="middle" fill="currentColor">价格 × Token</text>

      <rect x="5" y="195" width="160" height="44" rx="6" fill="#2563eb" fill-opacity=".07" stroke="#2563eb"></rect>
      <text x="85" y="212" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">可靠性</text>
      <text x="85" y="228" font-size="10" text-anchor="middle" fill="currentColor">超时、限流、异常</text>

      <rect x="175" y="195" width="160" height="44" rx="6" fill="#0d9488" fill-opacity=".07" stroke="#0d9488"></rect>
      <text x="255" y="212" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">额度治理</text>
      <text x="255" y="228" font-size="10" text-anchor="middle" fill="currentColor">预算、预留、结算</text>

      <rect x="5" y="255" width="160" height="44" rx="6" fill="#2563eb" fill-opacity=".07" stroke="#2563eb"></rect>
      <text x="85" y="272" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">模型适配器</text>
      <text x="85" y="288" font-size="10" text-anchor="middle" fill="currentColor">统一调用接口</text>

      <rect x="175" y="255" width="160" height="44" rx="6" fill="#0d9488" fill-opacity=".07" stroke="#0d9488"></rect>
      <text x="255" y="272" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">用量流水</text>
      <text x="255" y="288" font-size="10" text-anchor="middle" fill="currentColor">审计、统计、对账</text>

      <path d="M85 119 v16 M255 119 v16" stroke="#94a3b8"></path>

      <path d="M85 179 v16 M255 179 v16" stroke="#94a3b8"></path>

      <path d="M85 239 v16 M255 239 v16" stroke="#94a3b8"></path>

    <path d="M85 299 V312 H170 V325 M255 299 V312 H170" stroke="#94a3b8" fill="none"></path>
    <rect x="20" y="325" width="300" height="34" rx="6" fill="#7c3aed" fill-opacity=".1" stroke="#7c3aed"></rect>
    <text x="170" y="346" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">可替换、可计量的模型服务层</text>
  </svg>
```

## 十八、课程累计进度

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-caption">Day 01</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="">AI、机器学习与深度学习</span></div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-caption">Day 02</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="">大语言模型如何生成文字</span></div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-caption">Day 03</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="">Token 与上下文窗口</span></div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-caption">Day 04</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="">提示词与角色消息</span></div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-caption">Day 05</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="">结构化输出 JSON</span></div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-caption">Day 06</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-weight:600;">模型 API 与成本管理</span></div><div class="d-caption">本课</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">○</span><div class="d-caption">Day 07</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="">项目：LLM 问答 CLI</span></div></div><hr class="d-divider"/><div class="d-caption">第一周课程内容推送进度：6 / 7。不是作业完成进度。</div></div>
```

## 十九、参考资料

资料核对日期：2026 年 12 月 12 日。

| 资料 | 阅读重点 |
|---|---|
| [OpenAI Responses API Reference](https://developers.openai.com/api/reference/resources/responses/methods/create) | 请求参数、响应结构、Usage |
| [OpenAI Rate Limits](https://developers.openai.com/api/docs/guides/rate-limits) | RPM、TPM、限流与重试 |
| [OpenAI Error Codes](https://developers.openai.com/api/docs/guides/error-codes) | HTTP 错误与异常分类 |
| [Attention Is All You Need](https://arxiv.org/abs/1706.03762) | Transformer 基础架构 |
| [Efficient Memory Management for Large Language Model Serving with PagedAttention](https://arxiv.org/abs/2309.06180) | 推理服务与 KV Cache |

前三项为本次实际检索核对的官方文档，后两项为原理延伸阅读资料，未在本次重新逐篇核验。

本课采用 `/v1/responses` REST 接口及 Python 标准库，不依赖特定版本的第三方模型 SDK。
