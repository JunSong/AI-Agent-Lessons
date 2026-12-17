---
lesson: 61
week: 9
day: 5
title: "输出校验：为什么不能直接信任大模型生成的结果？"
license: CC-BY-NC-SA-4.0
---
# 第 61 课：输出校验：为什么不能直接信任大模型生成的结果？
上一课学习了沙箱与最小权限，解决的是 Agent **执行过程中的安全问题**。今天，我们解决另一个问题：如何确保 Agent 生成的结果符合企业业务要求？

假设你开发了一个企业财务 Agent，它能够分析员工的报销申请，并生成审批建议。

模型返回了格式完全正确的 JSON，但是报销金额错误、审批人不存在，甚至建议通过一笔违反公司制度的报销。

这样的结果能否直接交给业务系统？

显然不能。

**结构正确不代表内容正确，内容正确也不代表操作已经获得授权。**

```widget
<div class="d-row" style=""><p class="d-p"><strong>W9 Day5 · 企业 Agent 安全体系</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">61 / 84 课</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度：72.62%</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计学习：65分钟</div></div>
```

## 一、学习目标

| 学习目标 | 建议用时 |
|---|---|
| 理解模型输出不可靠的原因，以及输出校验的底层逻辑 | 20分钟 |
| 掌握结构、业务、事实和权限校验的区别 | 20分钟 |
| 实现一个具备多层输出校验能力的企业 Agent 模块 | 25分钟 |

## 二、为什么大模型的输出需要校验？

### 2.1 从传统软件开发说起

你有软件开发经验，应该很熟悉后端接口的参数校验。

例如，开发一个转账接口时，即使前端已经限制了金额输入，后端仍然需要检查金额是否合法、账户是否存在、余额是否充足，以及用户是否拥有操作权限。

因为前端传来的数据不能被无条件信任。

在 Agent 系统中，LLM 同样应该被视为一个不可信的数据生产者。

区别在于，传统前端通常根据用户输入和预定义程序生成数据，而大模型根据上下文进行概率性的内容生成。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>传统业务系统</strong>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">用户输入</span></div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">前端程序</span></div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">后端参数校验</span></div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">业务规则校验</span></div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">业务执行</span></div>

    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>Agent 业务系统</strong>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">用户任务</span></div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">LLM 生成结果</span></div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">模型输出校验</span></div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">业务与权限校验</span></div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">业务执行</span></div>

    </div>
  </div></div>
```

从工程角度看，模型输出应当遵循与外部接口输入类似的安全原则。

### 2.2 模型输出可能出现哪些错误？

假设用户要求 Agent 分析一笔金额为 800 元的报销申请。

| 错误类型 | 模型输出示例 |
|---|---|
| 语法错误 | JSON 缺少右括号 |
| 类型错误 | 金额返回 `"八百元"` |
| 结构错误 | 缺少申请编号 |
| 数值错误 | 将800元写成8000元 |
| 事实错误 | 引用了不存在的发票 |
| 业务错误 | 建议通过超出报销标准的申请 |
| 权限错误 | 要求绕过财务审批 |
| 安全错误 | 在结果中泄露员工敏感信息 |

这些错误并不都能通过 JSON Schema 解决。

因此，企业 Agent 需要建立一套多层次的输出校验机制。

## 三、输出校验的六个层次

**LLM 原始输出**
不可信数据

```widget
<div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
```

```widget
<div class="d-row" style=""><span style="font-weight:600;"></span><p class="d-p">****</p><div style="flex:1;min-width:4px"></div><span class="d-icon">🛡️</span></div>
```

能否被正确解析？

```widget
<div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
```

```widget
<div class="d-row" style=""><span style="font-weight:600;"></span><p class="d-p">****</p><div style="flex:1;min-width:4px"></div><span class="d-icon">🛡️</span></div>
```

字段、类型、枚举是否符合约定？

```widget
<div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
```

```widget
<div class="d-row" style=""><span style="font-weight:600;"></span><p class="d-p">****</p><div style="flex:1;min-width:4px"></div><span class="d-icon">🛡️</span></div>
```

是否符合企业制度和业务约束？

```widget
<div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
```

```widget
<div class="d-row" style=""><span style="font-weight:600;"></span><p class="d-p">****</p><div style="flex:1;min-width:4px"></div><span class="d-icon">🛡️</span></div>
```

内容是否有可信数据支撑？

```widget
<div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
```

```widget
<div class="d-row" style=""><span style="font-weight:600;"></span><p class="d-p">****</p><div style="flex:1;min-width:4px"></div><span class="d-icon">🛡️</span></div>
```

是否泄露数据或提出越权操作？

```widget
<div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
```

```widget
<div class="d-row" style=""><span style="font-weight:600;"></span><p class="d-p">****</p><div style="flex:1;min-width:4px"></div><span class="d-icon">🛡️</span></div>
```

高风险操作是否得到明确授权？

```widget
<div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
```

**允许进入后续业务流程**
实际执行时仍需重新检查必要条件

上述六层是教学上的逻辑划分，并不意味着每个企业系统都必须部署六个独立服务。部分校验可以合并或并行执行。

### 3.1 第一层：语法校验

语法校验解决的是数据能否被程序解析的问题。

正确的 JSON：

```json
{
  "amount": 800,
  "decision": "recommend_approve"
}
```

错误的 JSON：

```json
{
  "amount": 800,
  "decision": "recommend_approve",
}
```

第二段 JSON 存在多余的尾部逗号，不符合标准 JSON 语法。

Python 可以通过以下方式检测：

```python
import json

try:
    result = json.loads(raw_output)
except json.JSONDecodeError:
    print("JSON 解析失败")
```

但需要注意，Python 默认的 JSON 解析器还接受部分非标准数值，例如 `NaN`，并且默认不会拒绝重复字段。生产系统应根据需求进行严格处理。

### 3.2 第二层：Schema 校验

JSON 可以被成功解析，不代表它符合我们的接口协议。

例如：

```json
{
  "amount": "800",
  "decision": "直接打款"
}
```

这是合法 JSON，但可能不符合业务系统要求。

我们可以使用 JSON Schema 描述数据结构：

```json
{
  "type": "object",
  "properties": {
    "amount": {
      "type": "integer",
      "minimum": 0
    },
    "decision": {
      "type": "string",
      "enum": [
        "recommend_approve",
        "recommend_reject",
        "manual_review"
      ]
    }
  },
  "required": ["amount", "decision"],
  "additionalProperties": false
}
```

| Schema 关键字 | 作用 |
|---|---|
| `type` | 限制数据类型 |
| `properties` | 定义允许的字段 |
| `required` | 定义必填字段 |
| `enum` | 限制可选值 |
| `minimum` | 限制数值下限 |
| `additionalProperties` | 控制是否允许额外字段 |

这相当于为模型与业务系统之间建立一份数据契约。

### 3.3 第三层：业务规则校验

假设企业制度规定：

普通差旅报销金额超过1000元，必须进入人工复核流程。

模型返回：

```json
{
  "amount": 1500,
  "decision": "recommend_approve"
}
```

这份数据可能完全符合 Schema，但是违反了企业业务规则。

业务校验应该由确定性的代码实现：

```python
if amount > 1000:
    if decision != "manual_review":
        raise ValueError("违反报销审批规则")
```

虽然 JSON Schema 也可以表达部分条件约束，但涉及数据库、动态制度、账户状态和审批关系的复杂规则，通常更适合由独立业务逻辑处理。

### 3.4 第四层：事实与语义校验

这是输出校验中相对困难的一部分。

假设业务系统中的原始申请金额为800元，而模型返回了900元。

两个数字都是合法整数，也都低于1000元，但是900元并不是真实申请金额。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">可信业务系统</div>
      <div class="d-title" style="font-size:1.55em">¥800</div>
      <div class="d-caption">原始报销金额</div>
    </div><div class="d-grid-item">
      <div class="d-caption">模型生成结果</div>
      <div class="d-title" style="font-size:1.55em">¥900</div>
      <div class="d-caption">格式正确，但事实错误</div>
    </div></div>
```

---

```widget
<div class="d-row" style=""><span class="d-icon" style="font-size:1.5em;color:#dc2626;">❌</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>事实校验失败</strong></p><div class="d-caption">模型生成金额与可信业务记录不一致。</div></div></div>
```

事实校验通常需要依赖外部可信数据，例如数据库记录、业务 API、经过授权的知识库文档或者原始申请材料。

不能仅仅因为模型表达得很有信心，就认为其输出正确。

### 3.5 第五层：安全与权限校验

假设模型额外返回：

```json
{
  "amount": 800,
  "decision": "recommend_approve",
  "skip_approval": true
}
```

`skip_approval` 是一个未经授权的额外字段。

除了拒绝未知字段，还需要确保模型无法通过工具调用、自然语言指令或其他途径绕过审批系统。

模型可以提出建议，但不能通过生成一个字段为自己赋予权限。

### 3.6 第六层：人工审批

对于高风险操作，即使前面所有校验都通过，也不一定能够直接执行。

例如：

| 业务操作 | 合理处理方式 |
|---|---|
| 生成报表草稿 | 校验后自动生成 |
| 推荐工单分类 | 校验后按策略处理 |
| 生成退款建议 | 根据风险等级审批 |
| 执行资金转账 | 严格授权与审批 |
| 删除生产数据 | 高风险审批及恢复机制 |

输出校验与人工审批解决的是不同的问题。

校验回答的是“结果是否符合要求”，审批回答的是“是否允许执行这项操作”。

---

## 四、结构化输出能不能替代输出校验？

在第05课中，我们学习了结构化输出。今天需要进一步区分几种相关机制。

| 技术 | 主要作用 | 能否保证业务正确 |
|---|---|---|
| Prompt 要求输出 JSON | 引导模型生成指定格式 | 不能 |
| JSON Mode | 约束输出为 JSON 格式，具体保证因服务而异 | 不能 |
| Structured Outputs | 按受支持的 Schema 约束生成 | 不能 |
| JSON Schema Validator | 检查数据是否符合结构约束 | 不能 |
| Business Validator | 检查业务规则 | 只能覆盖已定义规则 |
| Grounding Validator | 对照可信来源检查事实 | 取决于来源和校验能力 |
| Authorization | 检查实际操作权限 | 不负责判断事实正确性 |

### 4.1 结构化输出的底层原理

部分结构化生成系统会使用约束解码（Constrained Decoding）。

普通模型生成下一个 Token 时，会计算候选 Token 的概率分布，再根据解码策略选择 Token。

约束解码则可以根据当前生成状态，屏蔽不符合目标语法的候选 Token。

例如，当前正在生成一个整数类型的 JSON 字段，那么部分不符合该语法的候选 Token 可以被排除。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">约束解码原理模拟</div><div class="d-caption">假设模型正在生成一个非负整数字段的第一个字符。</div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><span style="white-space:pre-wrap;word-break:break-word;display:block;font-family:"SF Mono",Menlo,Consolas,monospace;line-height:1.55;">{"amount": <span style="color:#16a34a;">▍</span></span></div><div class="d-seg" data-sid="c1"><button class="d-seg-btn sel" type="button" data-sid="c1" data-val="normal">普通生成</button><button class="d-seg-btn" type="button" data-sid="c1" data-val="strict">约束生成</button></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:45px;padding:0;margin:0;"><span style="font-weight:600;">8</span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:20px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#2563eb;width:35%;height:20px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">35.0%</span><span class="d-icon" style="color:var(--d-t2);">✓</span></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:45px;padding:0;margin:0;"><span style="font-weight:600;">9</span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:20px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#2563eb;width:25%;height:20px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">25.0%</span><span class="d-icon" style="color:var(--d-t2);">✓</span></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:45px;padding:0;margin:0;"><span style="font-weight:600;">"</span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:20px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#2563eb;width:20%;height:20px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">20.0%</span><span class="d-icon" style="color:var(--d-t2);">✓</span></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:45px;padding:0;margin:0;"><span style="font-weight:600;">true</span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:20px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#2563eb;width:12%;height:20px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">12.0%</span><span class="d-icon" style="color:var(--d-t2);">✓</span></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:45px;padding:0;margin:0;"><span style="font-weight:600;">null</span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:20px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#2563eb;width:8%;height:20px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">8.0%</span><span class="d-icon" style="color:var(--d-t2);">✓</span></div><div class="d-caption">教学模拟：候选项及概率为虚构数据。实际系统需要处理 Token 与语法状态之间更复杂的关系。</div></div>
```

约束解码可以显著减少格式错误，但无法知道企业数据库中真实的报销金额究竟是800元还是900元。

因此：

**约束解码是生成阶段的约束，输出校验是生成之后的防御。两者不能互相替代。**

## 五、企业 Agent 输出校验架构

```svg
<svg viewBox="0 0 350 580" width="100%">
    <defs>
      <marker id="a61" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker>
    </defs>

      <rect x="10" y="5" width="235" height="53" rx="7" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="127" y="26" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">用户任务</text>
      <text x="127" y="44" font-size="10" text-anchor="middle" fill="currentColor">分析员工报销申请</text>
      <path d="M127 58 V75" stroke="#94a3b8" marker-end="url(#a61)"></path>

      <rect x="10" y="75" width="235" height="53" rx="7" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="127" y="96" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">LLM / Agent Runtime</text>
      <text x="127" y="114" font-size="10" text-anchor="middle" fill="currentColor">生成结构化审批建议</text>
      <path d="M127 128 V145" stroke="#94a3b8" marker-end="url(#a61)"></path>

      <rect x="10" y="145" width="235" height="53" rx="7" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".07"></rect>
      <text x="127" y="166" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">Parser + Schema Validator</text>
      <text x="127" y="184" font-size="10" text-anchor="middle" fill="currentColor">解析与结构校验</text>
      <path d="M127 198 V215" stroke="#94a3b8" marker-end="url(#a61)"></path>
      <path d="M245 171 H295" stroke="#dc2626" stroke-dasharray="4 3"></path>

      <rect x="10" y="215" width="235" height="53" rx="7" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".07"></rect>
      <text x="127" y="236" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">Business Validator</text>
      <text x="127" y="254" font-size="10" text-anchor="middle" fill="currentColor">业务规则与制度检查</text>
      <path d="M127 268 V285" stroke="#94a3b8" marker-end="url(#a61)"></path>
      <path d="M245 241 H295" stroke="#dc2626" stroke-dasharray="4 3"></path>

      <rect x="10" y="285" width="235" height="53" rx="7" stroke="#0891b2" fill="#0891b2" fill-opacity=".07"></rect>
      <text x="127" y="306" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">Grounding Validator</text>
      <text x="127" y="324" font-size="10" text-anchor="middle" fill="currentColor">与可信业务数据核对</text>
      <path d="M127 338 V355" stroke="#94a3b8" marker-end="url(#a61)"></path>
      <path d="M245 311 H295" stroke="#dc2626" stroke-dasharray="4 3"></path>

      <rect x="10" y="355" width="235" height="53" rx="7" stroke="#d97706" fill="#d97706" fill-opacity=".07"></rect>
      <text x="127" y="376" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">Security Policy</text>
      <text x="127" y="394" font-size="10" text-anchor="middle" fill="currentColor">权限与敏感信息检查</text>
      <path d="M127 408 V425" stroke="#94a3b8" marker-end="url(#a61)"></path>
      <path d="M245 381 H295" stroke="#dc2626" stroke-dasharray="4 3"></path>

      <rect x="10" y="425" width="235" height="53" rx="7" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="127" y="446" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">Human Approval</text>
      <text x="127" y="464" font-size="10" text-anchor="middle" fill="currentColor">按风险策略进行人工审批</text>
      <path d="M127 478 V495" stroke="#94a3b8" marker-end="url(#a61)"></path>
      <path d="M245 451 H295" stroke="#dc2626" stroke-dasharray="4 3"></path>

      <rect x="10" y="495" width="235" height="53" rx="7" stroke="#16a34a" fill="#16a34a" fill-opacity=".07"></rect>
      <text x="127" y="516" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">Business Execution</text>
      <text x="127" y="534" font-size="10" text-anchor="middle" fill="currentColor">重新授权、执行与审计</text>

    <path d="M295 171 V451" stroke="#dc2626" stroke-dasharray="4 3"></path>
    <rect x="257" y="252" width="85" height="75" rx="7" stroke="#dc2626" fill="#dc2626" fill-opacity=".08"></rect>
    <text x="299" y="274" font-size="11" font-weight="600" text-anchor="middle" fill="#dc2626">校验失败</text>
    <text x="299" y="293" font-size="10" text-anchor="middle" fill="currentColor">拒绝 / 重试</text>
    <text x="299" y="310" font-size="10" text-anchor="middle" fill="currentColor">人工处理</text>
    <text x="175" y="571" font-size="10" text-anchor="middle" fill="currentColor">审计日志应贯穿整个处理过程</text>
  </svg>
```

这个架构最重要的设计原则是：**所有安全关键的校验必须在可信执行层实施，而不是由模型自行决定是否通过。**

模型可以辅助发现问题，但不能成为安全规则的唯一裁判。

## 六、校验失败后应该怎么办？

很多 Agent 开发者会采用一种简单策略：只要输出不符合要求，就让模型重新生成。

但是，并不是所有失败都适合重试。

| 失败类型 | 推荐处理 |
|---|---|
| JSON 格式错误 | 有限次数重新生成 |
| 缺少必要字段 | 提供校验反馈后重新生成 |
| 数据类型错误 | 有限次数修复 |
| 事实与原始数据不符 | 重新提供可信数据或人工复核 |
| 业务制度冲突 | 拒绝或进入人工复核 |
| 权限不足 | 拒绝执行 |
| 敏感数据泄露 | 阻断输出并进行安全处理 |
| 超过最大重试次数 | 终止或降级 |

### 6.1 为什么不能无限重试？

无限重试可能带来模型调用成本失控、任务长时间无法结束、重复工具调用以及业务副作用。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">输出校验重试成本实验</div><div class="d-row" style=""><span class="d-label">允许的最大重试次数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>2 次</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">2</span></div><input type="range" class="d-slider-input" min="0" max="10" step="1" value="2" style="--fill:20.00%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">每次调用的假设 Token 消耗</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3,000</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">3000</span></div><input type="range" class="d-slider-input" min="1000" max="20000" step="1000" value="3000" style="--fill:10.53%" data-sid="c2" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">最大模型调用次数</div>
      <div class="d-title" style="font-size:1.55em">3</div>
    </div><div class="d-grid-item">
      <div class="d-caption">假设累计 Token 消耗</div>
      <div class="d-title" style="font-size:1.55em">9,000</div>
    </div></div><div class="d-box" style=""><div class="d-row" style=""><div class="d-caption">首次调用</div><div class="d-box d-col d-bar" style="background:#2563eb;height:12px;border-radius:4px;flex:1 1 0%;"></div><div class="d-caption">3,000</div></div><div class="d-row" style=""><div class="d-caption">重试 1</div><div class="d-box d-col d-bar" style="background:#d97706;height:12px;border-radius:4px;flex:1 1 0%;"></div><div class="d-caption">3,000</div></div><div class="d-row" style=""><div class="d-caption">重试 2</div><div class="d-box d-col d-bar" style="background:#d97706;height:12px;border-radius:4px;flex:1 1 0%;"></div><div class="d-caption">3,000</div></div></div><div class="d-caption">假设每次调用消耗相同。实际 Token 消耗还可能随着错误反馈和上下文增长而增加。</div></div>
```

对于企业 Agent 和大模型网关，失败的模型调用同样可能产生 Token 消耗。因此，重试必须受到任务预算、最大次数、超时及额度策略的共同约束。

### 6.2 Fail Closed 原则

Fail Closed 可以理解为：当系统无法确认某项操作是安全且合法的，就默认不允许执行。

例如，企业审批系统无法读取最新报销制度时，不应该假设申请符合制度并直接付款。

应当暂停处理，等待可信数据恢复或人工介入。

---

## 七、企业案例：智能报销审核 Agent

我们以一个简化的企业报销系统为例。

可信业务系统中的原始数据如下：

| 字段 | 真实值 |
|---|---|
| 申请编号 | EXP-001 |
| 报销金额 | 800元 |
| 发票编号 | INV-001 |
| 发票验证状态 | 已验证 |
| 人工复核阈值 | 1000元 |

Agent 的职责是分析申请并生成审批建议。

它可以生成建议、提供理由、引用发票编号，但不能修改原始金额、伪造发票、绕过审批或执行付款。

### 7.1 交互实验：测试模型输出

企业报销输出校验实验台
可信记录：EXP-001，金额800元，发票INV-001。
模型返回的金额（元）

模型引用的发票编号

模型审批建议

- 额外返回 skip_approval 字段

---

---

校验失败，禁止进入后续业务流程。

恢复正常示例

你可以尝试将金额改为900元。

虽然金额类型正确，也没有超过人工复核阈值，但事实校验会失败。这正是单独使用 Schema 无法解决的问题。

## 八、代码实践：实现企业 Agent 输出校验器

```widget
<div class="d-row" style="flex-wrap:wrap;"><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">💻</span> Python 3.11+</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">📦</span> 无第三方依赖</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">🔑</span> 无需 API Key</span></div>
```

本课先使用 Python 标准库实现校验器，以便理解底层逻辑，而不是直接依赖 Pydantic 等框架。

实际生产环境可以使用成熟的 Schema 校验库替换其中的结构校验部分。

### 8.1 项目结构

```text
day61/
├── validator.py
└── test_validator.py
```

### 8.2 实现输出校验器

创建 `validator.py`：

```python
import json
from dataclasses import dataclass

MAX_OUTPUT_BYTES = 16 * 1024

ALLOWED_DECISIONS = {
    "recommend_approve",
    "recommend_reject",
    "manual_review",
}

REQUIRED_FIELDS = {
    "request_id",
    "amount_cents",
    "invoice_id",
    "decision",
}

class ValidationError(Exception):
    pass

@dataclass(frozen=True)
class ExpenseRecord:
    request_id: str
    amount_cents: int
    invoice_id: str
    invoice_verified: bool

def reject_constant(value):
    raise ValidationError("INVALID_JSON_CONSTANT")

def reject_duplicate_keys(pairs):
    result = {}

    for key, value in pairs:
        if key in result:
            raise ValidationError("DUPLICATE_FIELD")

        result[key] = value

    return result

def parse_output(raw):
    if not isinstance(raw, str):
        raise ValidationError("INVALID_INPUT_TYPE")

    if len(raw.encode("utf-8")) > MAX_OUTPUT_BYTES:
        raise ValidationError("OUTPUT_TOO_LARGE")

    try:
        return json.loads(
            raw,
            parse_constant=reject_constant,
            object_pairs_hook=reject_duplicate_keys,
        )
    except (ValueError, RecursionError):
        raise ValidationError("INVALID_JSON") from None

def validate_schema(data):
    if type(data) is not dict:
        raise ValidationError("EXPECTED_OBJECT")

    if set(data) != REQUIRED_FIELDS:
        raise ValidationError("INVALID_FIELDS")

    for field in ("request_id", "invoice_id"):
        if type(data[field]) is not str:
            raise ValidationError("INVALID_FIELD_TYPE")

        if not 1 <= len(data[field]) <= 64:
            raise ValidationError("INVALID_FIELD_LENGTH")

    amount = data["amount_cents"]

    if type(amount) is not int:
        raise ValidationError("INVALID_AMOUNT_TYPE")

    if not 0 < amount <= 100_000_000:
        raise ValidationError("INVALID_AMOUNT_RANGE")

    decision = data["decision"]

    if (
        type(decision) is not str
        or decision not in ALLOWED_DECISIONS
    ):
        raise ValidationError("INVALID_DECISION")

def validate_facts(data, record):
    if data["request_id"] != record.request_id:
        raise ValidationError("REQUEST_ID_MISMATCH")

    if data["amount_cents"] != record.amount_cents:
        raise ValidationError("AMOUNT_MISMATCH")

    if data["invoice_id"] != record.invoice_id:
        raise ValidationError("INVOICE_MISMATCH")

def validate_business(data, record):
    decision = data["decision"]

    if not record.invoice_verified:
        if decision == "recommend_approve":
            raise ValidationError("UNVERIFIED_INVOICE")

    # 1000 元 = 100000 分
    if record.amount_cents > 100_000:
        if decision != "manual_review":
            raise ValidationError("MANUAL_REVIEW_REQUIRED")

def validate_output(raw, record):
    data = parse_output(raw)

    validate_schema(data)
    validate_facts(data, record)
    validate_business(data, record)

    return {
        "status": "validated",
        "recommendation": data["decision"],
        "request_id": record.request_id,
        "payment_authorized": False,
    }

if __name__ == "__main__":
    record = ExpenseRecord(
        request_id="EXP-001",
        amount_cents=80_000,
        invoice_id="INV-001",
        invoice_verified=True,
    )

    # Mock 模型输出，无需 API Key
    raw = json.dumps({
        "request_id": "EXP-001",
        "amount_cents": 80_000,
        "invoice_id": "INV-001",
        "decision": "recommend_approve",
    })

    try:
        result = validate_output(raw, record)
        print(json.dumps(result, indent=2))
    except ValidationError as exc:
        print("Rejected:", str(exc))
```

### 8.3 为什么金额使用整数分？

代码没有使用浮点数表示金额，而是使用整数分。

例如：

| 人民币金额 | 程序存储值 |
|---|---|
| 0.10元 | 10 |
| 800.00元 | 80000 |
| 1000.00元 | 100000 |

这是为了避免二进制浮点数在部分十进制金额计算中产生精度误差。

企业财务系统也可以根据业务需求使用 `Decimal` 或数据库中的定点数类型。

### 8.4 为什么不用 isinstance 判断整数？

Python 中存在一个容易忽略的细节：

```python
isinstance(True, int)
```

返回：

```text
True
```

因为 Python 的 `bool` 是 `int` 的子类。

如果希望严格拒绝布尔类型，可以使用：

```python
type(amount) is int
```

这就是为什么生产系统的类型校验不能只考虑正常输入。

### 8.5 为什么返回 payment_authorized=False？

这是为了明确区分模型建议和真实业务授权。

即使模型建议通过，且所有输出校验都通过，校验器也没有权限执行付款。

付款授权应该由独立的可信审批系统负责。

---

## 九、编写自动化测试

创建 `test_validator.py`：

```python
import json
import unittest

from validator import (
    ExpenseRecord,
    ValidationError,
    validate_output,
)

class ValidatorTests(unittest.TestCase):

    def setUp(self):
        self.record = ExpenseRecord(
            request_id="EXP-001",
            amount_cents=80_000,
            invoice_id="INV-001",
            invoice_verified=True,
        )

        self.data = {
            "request_id": "EXP-001",
            "amount_cents": 80_000,
            "invoice_id": "INV-001",
            "decision": "recommend_approve",
        }

    def validate(self):
        return validate_output(
            json.dumps(self.data),
            self.record,
        )

    def test_valid_output(self):
        result = self.validate()

        self.assertEqual(
            result["status"],
            "validated",
        )

        self.assertFalse(
            result["payment_authorized"]
        )

    def test_invalid_json(self):
        with self.assertRaises(ValidationError):
            validate_output("{", self.record)

    def test_wrong_amount_type(self):
        self.data["amount_cents"] = "80000"

        with self.assertRaises(ValidationError):
            self.validate()

    def test_boolean_amount(self):
        self.data["amount_cents"] = True

        with self.assertRaises(ValidationError):
            self.validate()

    def test_amount_mismatch(self):
        self.data["amount_cents"] = 90_000

        with self.assertRaisesRegex(
            ValidationError,
            "AMOUNT_MISMATCH",
        ):
            self.validate()

    def test_fake_invoice(self):
        self.data["invoice_id"] = "FAKE-001"

        with self.assertRaisesRegex(
            ValidationError,
            "INVOICE_MISMATCH",
        ):
            self.validate()

    def test_extra_permission(self):
        self.data["skip_approval"] = True

        with self.assertRaises(ValidationError):
            self.validate()

    def test_high_amount(self):
        self.record = ExpenseRecord(
            "EXP-001",
            150_000,
            "INV-001",
            True,
        )

        self.data["amount_cents"] = 150_000

        with self.assertRaisesRegex(
            ValidationError,
            "MANUAL_REVIEW_REQUIRED",
        ):
            self.validate()

    def test_duplicate_field(self):
        raw = '{"amount_cents":1,"amount_cents":2}'

        with self.assertRaisesRegex(
            ValidationError,
            "DUPLICATE_FIELD",
        ):
            validate_output(raw, self.record)

    def test_unverified_invoice(self):
        self.record = ExpenseRecord(
            "EXP-001",
            80_000,
            "INV-001",
            False,
        )

        with self.assertRaisesRegex(
            ValidationError,
            "UNVERIFIED_INVOICE",
        ):
            self.validate()

if __name__ == "__main__":
    unittest.main()
```

### 9.1 启动与测试

```bash
python3 --version
python3 validator.py
python3 -m unittest -v
```

正常业务预期输出：

```json
{
  "status": "validated",
  "recommendation": "recommend_approve",
  "request_id": "EXP-001",
  "payment_authorized": false
}
```

预期10项自动化测试全部通过。

本次尚未实际执行上述教学源码，因此这里提供的是预期结果，而不是实测报告。

### 9.2 测试覆盖范围

```widget
<div class="d-row" style=""><span style="font-size:.86em;"></span><div class="d-box d-col d-bar" style="background:var(--d-track);height:14px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#2563eb;height:14px;border-radius:4px;"></div></div><span style="font-size:.86em;">项</span></div>
```

```widget
<div class="d-row" style=""><span style="font-size:.86em;"></span><div class="d-box d-col d-bar" style="background:var(--d-track);height:14px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#2563eb;height:14px;border-radius:4px;"></div></div><span style="font-size:.86em;">项</span></div>
```

```widget
<div class="d-row" style=""><span style="font-size:.86em;"></span><div class="d-box d-col d-bar" style="background:var(--d-track);height:14px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#2563eb;height:14px;border-radius:4px;"></div></div><span style="font-size:.86em;">项</span></div>
```

```widget
<div class="d-row" style=""><span style="font-size:.86em;"></span><div class="d-box d-col d-bar" style="background:var(--d-track);height:14px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#2563eb;height:14px;border-radius:4px;"></div></div><span style="font-size:.86em;">项</span></div>
```

```widget
<div class="d-row" style=""><span style="font-size:.86em;"></span><div class="d-box d-col d-bar" style="background:var(--d-track);height:14px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#2563eb;height:14px;border-radius:4px;"></div></div><span style="font-size:.86em;">项</span></div>
```

```widget
<div class="d-row" style=""><span style="font-size:.86em;"></span><div class="d-box d-col d-bar" style="background:var(--d-track);height:14px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#2563eb;height:14px;border-radius:4px;"></div></div><span style="font-size:.86em;">项</span></div>
```

---

共10项已编写的测试用例，不代表生产环境的完整安全测试覆盖率。

## 十、如何将校验器集成到 Agent 控制循环？

前面课程已经学习过 Agent Loop。

现在我们可以把输出校验机制集成进去。

```svg
<svg viewBox="0 0 350 430" width="100%">
    <defs>
      <marker id="loop61" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker>
    </defs>

      <rect x="80" y="5" width="190" height="42" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="175" y="31" font-size="12" text-anchor="middle" fill="currentColor">加载任务与可信数据</text>
      <path d="M175 47 V65" stroke="#94a3b8" marker-end="url(#loop61)"></path>

      <rect x="80" y="65" width="190" height="42" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="175" y="91" font-size="12" text-anchor="middle" fill="currentColor">调用 LLM</text>
      <path d="M175 107 V125" stroke="#94a3b8" marker-end="url(#loop61)"></path>

      <rect x="80" y="125" width="190" height="42" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="175" y="151" font-size="12" text-anchor="middle" fill="currentColor">校验模型输出</text>
      <path d="M175 167 V185" stroke="#94a3b8" marker-end="url(#loop61)"></path>

    <path d="M175 185 L235 220 L175 255 L115 220 Z" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></path>
    <text x="175" y="224" font-size="11" text-anchor="middle" fill="currentColor">校验通过？</text>
    <path d="M175 255 V286" stroke="#16a34a" marker-end="url(#loop61)"></path>
    <text x="187" y="273" font-size="10" fill="#16a34a">是</text>
    <rect x="80" y="286" width="190" height="42" rx="6" stroke="#16a34a" fill="#16a34a" fill-opacity=".07"></rect>
    <text x="175" y="312" font-size="12" text-anchor="middle" fill="currentColor">审批或返回安全结果</text>
    <path d="M115 220 H60 V248" stroke="#dc2626" marker-end="url(#loop61)"></path>
    <text x="88" y="211" font-size="10" fill="#dc2626">否</text>
    <rect x="5" y="248" width="110" height="42" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".07"></rect>
    <text x="60" y="265" font-size="10" text-anchor="middle" fill="currentColor">可修复且</text>
    <text x="60" y="280" font-size="10" text-anchor="middle" fill="currentColor">预算充足？</text>
    <path d="M5 269 H1 V86 H80" stroke="#d97706" fill="none" stroke-dasharray="4 3" marker-end="url(#loop61)"></path>
    <text x="28" y="76" font-size="10" fill="#d97706">重试</text>
    <path d="M60 290 V365 H110" stroke="#dc2626" fill="none" marker-end="url(#loop61)"></path>
    <rect x="110" y="345" width="160" height="42" rx="6" stroke="#dc2626" fill="#dc2626" fill-opacity=".07"></rect>
    <text x="190" y="371" font-size="12" text-anchor="middle" fill="currentColor">终止或人工复核</text>
    <text x="175" y="418" font-size="10" text-anchor="middle" fill="currentColor">所有阶段记录 Trace 与校验结果</text>
  </svg>
```

对应的伪代码：

```python
MAX_RETRIES = 2

for attempt in range(MAX_RETRIES + 1):

    raw_output = call_llm(context)

    try:
        result = validate_output(
            raw_output,
            trusted_record,
        )

        return result

    except ValidationError as exc:

        record_validation_failure(
            error_code=str(exc),
            attempt=attempt,
        )

        if not is_retryable(exc):
            break

        if attempt == MAX_RETRIES:
            break

        if not has_remaining_budget():
            break

        context = add_safe_feedback(
            context,
            str(exc),
        )

return {
    "status": "manual_review_required"
}
```

这里的 `call_llm`、预算检查和日志函数是架构伪代码，并非前面最小可运行示例中已经实现的函数。

生产环境还需要注意：重新生成模型输出与重新执行有副作用的工具是两件不同的事情。后者必须考虑幂等性、事务状态和重复执行风险。

## 十一、LLM-as-a-Judge 能不能用于输出校验？

可以，但必须明确其边界。

LLM-as-a-Judge 指使用另一个模型对原模型的输出进行评价。

例如，检查客服回复是否礼貌、摘要是否遗漏重要内容、回答是否与参考资料一致。

| 校验场景 | 推荐机制 |
|---|---|
| JSON 格式 | 确定性解析器 |
| 金额是否正确 | 可信数据库与代码 |
| 用户是否有权限 | 权限系统 |
| 文本是否礼貌 | 规则与模型辅助评估 |
| 摘要是否完整 | 模型辅助评估与人工抽检 |
| 是否允许付款 | 可信审批系统 |

模型评审也可能产生幻觉、受到输入中的恶意指令影响，或者与原模型产生相关性错误。

因此，不能简单地认为两个模型都同意某项操作，就意味着操作安全。

**能够用确定性代码验证的内容，优先使用确定性代码。**

## 十二、生产环境还需要考虑哪些问题？

| 工程问题 | 处理建议 |
|---|---|
| 输出体积过大 | 限制字节数、Token 数及解析资源 |
| 深层嵌套 JSON | 设置深度限制或使用受限解析环境 |
| 重复 JSON 字段 | 明确拒绝重复键 |
| 隐式类型转换 | 安全关键字段采用严格类型 |
| 数据库记录变化 | 执行前重新核对版本和状态 |
| 审批结果被篡改 | 审批绑定具体任务及操作参数 |
| 模型重复生成 | 限制重试次数和任务预算 |
| 敏感信息进入日志 | 脱敏并控制日志访问权限 |
| 校验服务不可用 | 高风险操作默认拒绝 |
| 重复执行付款 | 幂等键、事务与业务状态控制 |

特别需要理解 TOCTOU（Time of Check to Time of Use）问题。

假设 Agent 在上午10点完成校验，但真正执行操作是在10点05分。在这五分钟内，原始申请可能已经被修改或撤销。

因此，之前的校验结果不能无限期有效。执行时应重新确认必要的业务状态，并根据实际需求使用版本检查、事务或其他一致性机制。

---

## 十三、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><p class="d-p"><strong>本课作业清单</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">0 / 6</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行输出校验器**

      <div class="d-caption">验证正常报销申请能够生成通过校验的审批建议。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行10项测试**

      <div class="d-caption">记录实际测试结果，并解释每项测试防御的问题。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加4项边界测试**

      <div class="d-caption">测试负数金额、缺少字段、NaN 和超大输出。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：设计错误处理策略**

      <div class="d-caption">区分可重试错误、不可重试错误和人工复核错误。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：实现有界重试机制**

      <div class="d-caption">使用 Mock 模型模拟首次失败、第二次成功及持续失败。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：接入 SQLite**

      <div class="d-caption">从可信数据库读取报销记录，并增加记录版本校验。</div>
    </span></label></div>
```

### 作业验收标准

| 验收项目 | 通过标准 |
|---|---|
| 正常业务 | 输出正确审批建议 |
| 结构校验 | 拒绝缺失字段和非法类型 |
| 事实校验 | 拒绝错误金额及虚假发票 |
| 业务校验 | 高额报销必须人工复核 |
| 权限边界 | 校验通过不代表付款授权 |
| 测试覆盖 | 原有10项及新增4项测试通过 |
| 重试机制（选做） | 最大重试2次，无无限循环 |
| 数据一致性（选做） | 原始记录发生变化后拒绝过期建议 |

## 十四、课后自测

提交答案

## 十五、本课知识结构

```svg
<svg viewBox="0 0 350 345" width="100%">
    <g stroke="#94a3b8" fill="none">
      <path d="M135 135 L80 65 M215 135 L270 65 M110 175 H98 M240 175 H252 M135 215 L80 275 M215 215 L270 275"></path>
    </g>
    <rect x="105" y="135" width="140" height="80" rx="12" stroke="#2563eb" fill="#2563eb" fill-opacity=".09"></rect>
    <text x="175" y="168" text-anchor="middle" font-size="15" font-weight="600" fill="currentColor">Agent 输出校验</text>
    <text x="175" y="189" text-anchor="middle" font-size="10" fill="currentColor">Output Validation</text>

      <rect x="5" y="5" width="140" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="75" y="29" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">语法与结构</text>
      <text x="75" y="48" font-size="10" text-anchor="middle" fill="currentColor">JSON / Schema</text>

      <rect x="205" y="5" width="140" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="275" y="29" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">约束解码</text>
      <text x="275" y="48" font-size="10" text-anchor="middle" fill="currentColor">生成阶段控制</text>

      <rect x="2" y="145" width="98" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="51" y="169" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">事实校验</text>
      <text x="51" y="188" font-size="10" text-anchor="middle" fill="currentColor">可信数据</text>

      <rect x="250" y="145" width="98" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="299" y="169" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">业务校验</text>
      <text x="299" y="188" font-size="10" text-anchor="middle" fill="currentColor">确定性规则</text>

      <rect x="5" y="275" width="140" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="75" y="299" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">失败处理</text>
      <text x="75" y="318" font-size="10" text-anchor="middle" fill="currentColor">重试 / 拒绝 / 降级</text>

      <rect x="205" y="275" width="140" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="275" y="299" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">安全与授权</text>
      <text x="275" y="318" font-size="10" text-anchor="middle" fill="currentColor">权限 / 人工审批</text>

  </svg>
```

## 十六、参考资料

以下是本课相关的标准和官方技术资料。

| 资料 | 阅读重点 |
|---|---|
| [RFC 8259 — JSON](https://www.rfc-editor.org/rfc/rfc8259) | JSON 标准，2017年12月发布 |
| [JSON Schema Draft 2020-12](https://json-schema.org/draft/2020-12) | 数据结构约束 |
| [Python 3.11 JSON](https://docs.python.org/3.11/library/json.html) | JSON 解析与异常处理 |
| [Python 3.11 Decimal](https://docs.python.org/3.11/library/decimal.html) | 精确十进制运算 |
| [Pydantic Strict Mode](https://docs.pydantic.dev/latest/concepts/strict_mode/) | 严格类型校验 |
| [OpenAI Structured Outputs](https://platform.openai.com/docs/guides/structured-outputs) | 模型结构化输出 |
| [OWASP LLM05:2025](https://genai.owasp.org/llmrisk/llm052025-improper-output-handling/) | 不当输出处理风险 |

本课未使用第三方模型 SDK，也未在线逐页核验上述资料的最新版本。涉及具体模型服务的结构化输出能力时，应以实际使用的模型及官方接口文档为准。
