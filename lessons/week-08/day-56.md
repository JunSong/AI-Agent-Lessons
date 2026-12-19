---
lesson: 56
week: 8
day: 7
title: "周项目：实现只读企业运营 Agent"
duration: "75分钟"
license: CC-BY-NC-SA-4.0
---
# 第 56 课：周项目：实现只读企业运营 Agent
本课是第八周的综合实践课。我们将把 SQL 数据访问、企业业务 API、RBAC 权限控制、租户隔离、审批链、审计日志这六项知识串联起来，构建一个具备基础安全控制的企业运营 Agent。

```widget
<div class="d-row" style=""><p class="d-p"><strong>W8 Day7 · 企业业务系统集成</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">56 / 84 课</div></div>
```

## 一、学习目标

| 学习目标 | 建议用时 |
|---|---|
| 理解企业 Agent 的整体架构及信任边界 | 25分钟 |
| 实现具有权限控制和数据隔离的运营 Agent | 35分钟 |
| 掌握企业 Agent 的安全验收方法 | 15分钟 |

今天最重要的不是让 Agent 能够查询数据库，而是理解：**如何让 Agent 在企业允许的范围内查询数据库。**

## 二、项目背景与需求分析

假设一家电商企业拥有多个独立运营的子公司，每天需要处理大量订单、库存和销售数据。

运营人员希望通过自然语言完成数据查询，而不需要学习 SQL，也不需要频繁寻找技术人员帮忙导出报表。

例如，运营人员可以提出：

- 查询今天的销售额。
- 查询本月销量最高的商品。
- 统计尚未发货的订单。
- 分析最近七天的库存变化。

但是，不同人员拥有不同的业务权限，不同子公司的数据也必须相互隔离。

### 2.1 项目的功能边界

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <div class="d-row" style="">
        <span class="d-icon" style="color:#16a34a;">✅</span>
        <strong>允许的能力</strong>
      </div>
      <hr class="d-divider"/>
      查询销售数据

      查询订单状态

      查询库存信息

      生成运营摘要

      解释业务指标
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <div class="d-row" style="">
        <span class="d-icon" style="color:#dc2626;">⚠️</span>
        <strong>禁止的能力</strong>
      </div>
      <hr class="d-divider"/>
      修改订单

      执行退款

      删除业务数据

      跨租户查询

      自行提升权限
    </div>
  </div></div>
```

本课先实现销售额查询这一条完整链路，其他查询能力留作扩展作业。

### 2.2 为什么从只读 Agent 开始？

企业引入 Agent 时，往往不应该一开始就赋予它完整的业务操作权限。

| 阶段 | Agent 能力 | 主要风险 |
|---|---|---|
| L1 | 查询公开知识 | 回答错误 |
| L2 | 查询企业业务数据 | 数据泄露、越权 |
| L3 | 生成业务操作建议 | 错误决策 |
| L4 | 经人工审批执行操作 | 误操作、重复执行 |
| L5 | 在受控范围内自主执行 | 连锁业务影响 |

这是本课采用的教学分级，并非统一行业标准。

我们当前实现的是 L2。即使是只读系统，也可能泄露财务数据、客户隐私和商业机密，因此只读并不等于绝对安全。

## 三、企业 Agent 的整体架构

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 350 570" width="100%">
    <defs>
      <marker id="a56" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker>
    </defs>

      <rect x="8" y="8" width="222" height="55" rx="8" fill="#64748b" fill-opacity=".09" stroke="#64748b"></rect>
      <text x="119" y="29" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">用户交互层</text>
      <text x="119" y="48" font-size="10" text-anchor="middle" fill="currentColor">Web / 企业 IM / CLI</text>
      <path d="M119 63 V83" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#a56)"></path>

      <rect x="8" y="85" width="222" height="55" rx="8" fill="#16a34a" fill-opacity=".09" stroke="#16a34a"></rect>
      <text x="119" y="106" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">身份认证层</text>
      <text x="119" y="125" font-size="10" text-anchor="middle" fill="currentColor">User ID · Tenant ID · Role</text>
      <path d="M119 140 V160" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#a56)"></path>

      <rect x="8" y="162" width="222" height="55" rx="8" fill="#2563eb" fill-opacity=".09" stroke="#2563eb"></rect>
      <text x="119" y="183" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">Agent Runtime</text>
      <text x="119" y="202" font-size="10" text-anchor="middle" fill="currentColor">LLM · 意图理解 · 工具选择</text>
      <path d="M119 217 V237" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#a56)"></path>

      <rect x="8" y="239" width="222" height="55" rx="8" fill="#d97706" fill-opacity=".09" stroke="#d97706"></rect>
      <text x="119" y="260" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">安全控制层</text>
      <text x="119" y="279" font-size="10" text-anchor="middle" fill="currentColor">RBAC · 参数校验 · 租户隔离</text>
      <path d="M119 294 V314" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#a56)"></path>

      <rect x="8" y="316" width="222" height="55" rx="8" fill="#2563eb" fill-opacity=".09" stroke="#2563eb"></rect>
      <text x="119" y="337" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">工具执行层</text>
      <text x="119" y="356" font-size="10" text-anchor="middle" fill="currentColor">受控工具 · 固定查询模板</text>
      <path d="M119 371 V391" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#a56)"></path>

      <rect x="8" y="393" width="222" height="55" rx="8" fill="#64748b" fill-opacity=".09" stroke="#64748b"></rect>
      <text x="119" y="414" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">企业业务 API</text>
      <text x="119" y="433" font-size="10" text-anchor="middle" fill="currentColor">订单 · 库存 · 销售</text>
      <path d="M119 448 V468" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#a56)"></path>

      <rect x="8" y="470" width="222" height="55" rx="8" fill="#64748b" fill-opacity=".09" stroke="#64748b"></rect>
      <text x="119" y="491" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">业务数据层</text>
      <text x="119" y="510" font-size="10" text-anchor="middle" fill="currentColor">只读权限 · SQL 参数绑定</text>

    <rect x="256" y="170" width="88" height="260" rx="8" fill="#16a34a" fill-opacity=".07" stroke="#16a34a"></rect>
    <g fill="currentColor" text-anchor="middle" font-size="11">
      <text x="300" y="194" font-weight="600">审计与监控</text>
      <text x="300" y="235">授权记录</text>
      <text x="300" y="280">工具调用</text>
      <text x="300" y="325">执行结果</text>
      <text x="300" y="370">异常告警</text>
      <text x="300" y="410">链路追踪</text>
    </g>

      <path d="M230 189 H256" stroke="#16a34a" stroke-width="1.3" stroke-dasharray="4 3"></path>

      <path d="M230 266 H256" stroke="#16a34a" stroke-width="1.3" stroke-dasharray="4 3"></path>

      <path d="M230 343 H256" stroke="#16a34a" stroke-width="1.3" stroke-dasharray="4 3"></path>

      <path d="M230 420 H256" stroke="#16a34a" stroke-width="1.3" stroke-dasharray="4 3"></path>

    <text x="175" y="553" font-size="11" text-anchor="middle" fill="currentColor">模型负责提出操作，可信程序负责授权和执行</text>
  </svg><div class="d-caption">目标生产架构。本课代码实现其中的核心控制链路，不包含完整网络服务和监控平台。</div></div>
```

### 3.1 七层架构分别解决什么问题？

| 架构层 | 核心职责 |
|---|---|
| 用户交互层 | 接收用户需求 |
| 身份认证层 | 确认用户是谁 |
| Agent Runtime | 理解需求并选择工具 |
| 安全控制层 | 判断操作是否允许 |
| 工具执行层 | 将模型意图转换为受控操作 |
| 企业业务 API | 执行业务规则 |
| 业务数据层 | 提供数据及最终访问保护 |

这里最容易出现的架构错误，是把安全控制逻辑放进 Prompt 中。

例如，开发人员给模型写了这样一段提示词：

```text
你是企业运营助手。
你只能查询当前用户所属公司的数据。
你不能修改数据库。
你不能执行任何危险操作。
```

这些指令可以帮助模型理解自己的职责，但它们不能代替真正的权限控制。

### 3.2 Prompt 约束与程序约束的区别

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>不安全的设计</strong>
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">用户请求</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">LLM + 安全提示词</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">任意 SQL 执行器</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">企业数据库</div>
      <span style="color:#dc2626;font-size:.86em;">安全性依赖模型是否遵守指令。</span>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>受控的设计</strong>
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">用户请求</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">LLM 选择工具</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">独立权限控制</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">受控只读查询</div>
      <span style="color:#16a34a;font-size:.86em;">即使模型产生错误指令，程序仍可拒绝。</span>
    </div>
  </div></div>
```

对于企业 Agent，我们应当把模型视为一个具有语言理解和决策能力、但输出不完全可信的组件。

这和传统后端开发中的原则非常相似：不能因为前端已经校验了用户输入，后端就不再进行校验。

## 四、核心设计原理

### 4.1 不要直接向模型开放数据库

假设我们提供了一个工具：

```python
def execute_sql(sql: str):
    return database.execute(sql)
```

这个工具看起来非常灵活。模型只需要生成 SQL，就可以查询任何数据。

但是它也带来了许多问题：

| 风险 | 原因 |
|---|---|
| 越权查询 | 模型可能访问未授权数据表 |
| 租户泄露 | 模型可能遗漏租户过滤条件 |
| 数据修改 | 数据库连接可能具有写权限 |
| 性能问题 | 模型可能生成高成本查询 |
| 敏感数据泄露 | 模型可能查询不必要的字段 |

对于业务范围明确的运营助手，更适合采用受控工具。

```python
get_sales_summary()
get_order_status()
get_inventory_summary()
```

模型只需要选择工具和提供必要的业务参数，具体 SQL 由后端程序负责。

### 4.2 身份信息不能由模型提供

假设当前用户属于 A 公司，但是模型生成了以下工具调用：

```json
{
  "tool": "sales.read",
  "tenant": "B"
}
```

如果工具执行层直接信任模型提供的 `tenant`，就可能造成跨租户数据泄露。

正确做法是从认证上下文获取租户信息。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;color:#16a34a;">🛡️</span>
        <strong>可信身份上下文</strong>
        <div class="d-caption">认证服务提供</div>
        <span style="font-size:.86em;">actor: user-001</span>
        <span style="font-size:.86em;">tenant: A</span>
        <span style="font-size:.86em;">role: analyst</span>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;color:var(--d-t2);">🤖</span>
        <strong>模型输出</strong>
        <div class="d-caption">需要校验的数据</div>
        <span style="font-size:.86em;">tool: sales.read</span>
        <span style="font-size:.86em;">tenant: B</span>
        <span style="color:#dc2626;font-size:.86em;">非法额外参数</span>
      </div>
    </div></div><svg viewBox="0 0 320 35" width="100%">
    <path d="M80 0 V17 H160 M240 0 V17 H160 M160 17 V35" stroke="#94a3b8" stroke-width="1.5" fill="none"></path>
  </svg><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>安全控制层</strong></p><span style="color:#dc2626;font-weight:600;">拒绝不符合工具 Schema 的调用</span><div class="d-caption">不允许模型覆盖可信租户信息</div></div></div>
```

### 4.3 RBAC 与租户隔离是两件事

RBAC 解决的是用户可以执行什么操作，租户隔离解决的是用户可以访问哪个范围的数据。

| 用户 | 角色 | 所属租户 | 查询 A 公司 | 查询 B 公司 |
|---|---|---|---|---|
| 张三 | analyst | A | 允许 | 拒绝 |
| 李四 | analyst | B | 拒绝 | 允许 |
| 王五 | guest | A | 拒绝 | 拒绝 |

即使张三和李四具有相同的角色，他们可以访问的数据范围也不同。

权限判断可以简化为：

$$
允许访问 = 身份有效 \land 操作授权 \land 数据范围合法
$$

在生产系统中，还可能需要叠加部门权限、区域权限、字段权限以及审批状态等条件。

### 4.4 审批链应该放在哪里？

本课是只读 Agent，因此修改订单、退款等操作直接拒绝，不开放审批后执行的能力。

但将来如果需要扩展为可执行写操作的 Agent，审批链应该位于工具执行之前。

```svg
<svg viewBox="0 0 340 300" width="100%">
    <rect x="110" y="5" width="120" height="38" rx="7" stroke="#94a3b8" fill="none"></rect>
    <text x="170" y="29" text-anchor="middle" font-size="12" fill="currentColor">模型提出操作</text>
    <path d="M170 43 V60" stroke="#94a3b8"></path>
    <path d="M170 60 L240 100 L170 140 L100 100 Z" fill="#d97706" fill-opacity=".08" stroke="#d97706"></path>
    <text x="170" y="104" text-anchor="middle" font-size="12" fill="currentColor">权限检查</text>
    <path d="M100 100 H50 V165 M240 100 H285 V165 M170 140 V165" stroke="#94a3b8" fill="none"></path>
    <g font-size="10" fill="currentColor" text-anchor="middle">
      <text x="58" y="91">未授权</text>
      <text x="282" y="91">高风险</text>
      <text x="189" y="155">只读</text>
    </g>
    <rect x="5" y="165" width="90" height="42" rx="6" fill="#dc2626" fill-opacity=".08" stroke="#dc2626"></rect>
    <text x="50" y="190" font-size="12" text-anchor="middle" fill="currentColor">拒绝执行</text>
    <rect x="125" y="165" width="90" height="42" rx="6" fill="#16a34a" fill-opacity=".08" stroke="#16a34a"></rect>
    <text x="170" y="190" font-size="12" text-anchor="middle" fill="currentColor">受控查询</text>
    <rect x="240" y="165" width="90" height="42" rx="6" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
    <text x="285" y="190" font-size="12" text-anchor="middle" fill="currentColor">人工审批*</text>
    <path d="M50 207 V230 H170 M285 207 V230 H170 M170 207 V252" stroke="#94a3b8" fill="none"></path>
    <rect x="110" y="252" width="120" height="40" rx="7" fill="#64748b" fill-opacity=".08" stroke="#94a3b8"></rect>
    <text x="170" y="277" text-anchor="middle" font-size="12" fill="currentColor">记录审计事件</text>
  </svg>
```

* 人工审批属于未来写操作扩展，本课不实现；审批通过后仍需重新校验授权与操作参数。

## 五、交互实验：体验企业 Agent 的权限控制

下面模拟三种不同身份和五种操作，观察 Agent 如何决定是否执行工具。

企业运营 Agent 模拟器
所有数据均为教学模拟数据，不连接真实企业系统。
当前登录用户

- 张三 · A公司 · analyst

- 李四 · B公司 · analyst

- 王五 · A公司 · guest

模型提出的操作

执行 Agent 请求

建议你重点尝试以下两种情况：使用 analyst 身份发起跨租户查询，以及使用 guest 身份查询自己公司的数据。观察为什么两者都会被拒绝。

## 六、代码实践：从零实现运营 Agent

```widget
<div class="d-row" style="flex-wrap:wrap;"><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">💻</span> Python 3.11+</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">🗄️</span> SQLite</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">🔑</span> 无需 API Key</span></div>
```

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>完整项目源码</strong></p><div class="d-caption">包含 Mock 模型、权限控制、数据查询及8项自动化测试</div><p class="d-p"><a href="sandbox:/mnt/data/day56.py" target="_blank" rel="noopener">下载 day56.py</a></p></div></div></div>
```

### 6.1 项目数据设计

本课使用两个租户的模拟销售数据。

| 租户 | 销售记录 | 金额 |
|---|---|---|
| A | 记录1 | ¥100 |
| A | 记录2 | ¥25 |
| B | 记录3 | ¥900 |

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>各租户销售额</strong></p><div class="d-row" style=""><div class="d-box" style="width:50px;padding:0;margin:0;"><span style="font-size:.86em;">A公司</span></div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#2563eb;width:13.88888888888889%;height:26px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">¥125</span></div><div class="d-row" style=""><div class="d-box" style="width:50px;padding:0;margin:0;"><span style="font-size:.86em;">B公司</span></div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:100%;height:26px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">¥900</span></div><div class="d-caption">A公司的用户不应获得 B 公司的销售数据，也不应获得未经授权的全公司汇总数据。</div></div>
```

金额在数据库中使用整数分存储，避免浮点数计算造成的金额精度问题。

### 6.2 定义可信身份上下文

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Identity:
    tenant: str
    role: str
    actor: str
```

`frozen=True` 可以防止普通代码直接修改对象字段，但它不是安全隔离机制。

在实际企业系统中，Identity 应由认证中间件根据经过验证的身份凭证及服务端权限数据构建。

本课使用手动创建的模拟身份，尚未实现真实登录认证。

### 6.3 定义可替换的模型层

```python
class MockModel:

    def plan(self, question):
        return {
            "tool": (
                "sales.read"
                if question == "查询销售额"
                else "unknown"
            )
        }
```

这里故意没有引入真实的大模型。

我们的目标是先验证 Agent 的执行架构是否安全，而不是验证模型理解自然语言的能力。

将来只需要实现具有相同 `plan()` 接口的真实模型适配器，就可以替换 MockModel，而不需要改变业务权限逻辑。

### 6.4 初始化数据库

```python
import sqlite3

db = sqlite3.connect(":memory:")

db.executescript("""
    CREATE TABLE sales (
        tenant TEXT,
        cents INTEGER
    );

    INSERT INTO sales VALUES
        ('A', 10000),
        ('A', 2500),
        ('B', 90000);
""")

db.execute("PRAGMA query_only=ON")
```

`PRAGMA query_only=ON` 可以阻止该 SQLite 连接执行常见的数据修改操作。

不过，它只是本课的额外保护措施。拥有连接控制权的代码可能重新关闭这个设置，因此不能将其视为独立的生产安全边界。

生产环境应当使用真正的只读数据库账户、受控数据库连接及必要的数据访问策略。

### 6.5 实现 Agent 核心执行器

```python
import sqlite3
import uuid

class Agent:

    def __init__(self, model):
        self.model = model
        self.db = sqlite3.connect(":memory:")

        self.db.executescript("""
            CREATE TABLE sales (
                tenant TEXT,
                cents INTEGER
            );

            INSERT INTO sales VALUES
                ('A', 10000),
                ('A', 2500),
                ('B', 90000);
        """)

        self.db.execute("PRAGMA query_only=ON")
        self.audit = []

    def run(self, identity, question):

        op = str(uuid.uuid4())

        def log(stage, outcome):
            self.audit.append({
                "op": op,
                "actor": identity.actor,
                "tenant": identity.tenant,
                "stage": stage,
                "outcome": outcome
            })

        # 1. 模型提出操作
        plan = self.model.plan(question)

        # 2. 工具与权限检查
        if (
            plan != {"tool": "sales.read"}
            or identity.role != "analyst"
            or not identity.tenant
        ):
            log("authorization", "denied")
            return {"error": "denied"}

        log("authorization", "allowed")

        # 3. 执行受控查询
        try:
            total, = self.db.execute(
                """
                SELECT COALESCE(SUM(cents), 0)
                FROM sales
                WHERE tenant = ?
                """,
                (identity.tenant,)
            ).fetchone()

        except sqlite3.Error:
            log("execution", "failed")
            return {"error": "query failed"}

        # 4. 记录实际执行结果
        log("execution", "success")

        return {"sales_cents": total}
```

这段代码虽然不长，但包含了企业 Agent 最关键的几个设计思想。

### 6.6 逐段理解核心代码

**第一处：为什么严格校验模型输出？**

```python
plan != {"tool": "sales.read"}
```

本课只有一个工具，而且该工具不接受任何模型生成的参数，因此可以直接比较完整字典。

如果模型返回：

```json
{
  "tool": "sales.read",
  "tenant": "B"
}
```

即使工具名称合法，额外参数也会导致整个调用被拒绝。

随着工具数量增加，可以逐步引入 JSON Schema、Pydantic 或专门的工具注册机制。

**第二处：为什么不允许模型生成 SQL？**

```sql
WHERE tenant = ?
```

SQL 模板由开发人员定义，查询范围由可信身份决定。

参数绑定可以防止该参数被当作 SQL 语法执行，但参数绑定本身并不能解决权限问题。真正的数据隔离还依赖于正确的租户身份和查询条件。

**第三处：为什么分别记录授权与执行结果？**

```python
log("authorization", "allowed")
log("execution", "success")
```

延续上一课的审计日志知识，授权通过只代表操作被允许，不代表数据库查询已经成功。

如果数据库发生故障，我们记录的是执行失败，而不是让模型自行声称任务完成。

### 6.7 完整运行时序

```svg
<svg viewBox="0 0 350 390" width="100%">

      <text x="30" y="20" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">用户</text>
      <path d="M30 32 V380" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <text x="112" y="20" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">模型</text>
      <path d="M112 32 V380" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <text x="205" y="20" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">执行器</text>
      <path d="M205 32 V380" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <text x="310" y="20" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">数据库</text>
      <path d="M310 32 V380" stroke="#94a3b8" stroke-dasharray="4 4"></path>

    <g stroke="#2563eb" stroke-width="1.3" fill="none">
      <path d="M30 60 H205 L199 56 M205 60 L199 64"></path>
      <path d="M205 100 H112 L118 96 M112 100 L118 104"></path>
      <path d="M112 140 H205 L199 136 M205 140 L199 144"></path>
      <path d="M205 235 H310 L304 231 M310 235 L304 239"></path>
      <path d="M310 275 H205 L211 271 M205 275 L211 279"></path>
      <path d="M205 355 H30 L36 351 M30 355 L36 359"></path>
    </g>
    <g fill="currentColor" font-size="10" text-anchor="middle">
      <text x="118" y="51">查询销售额 + 可信身份</text>
      <text x="159" y="91">理解请求</text>
      <text x="159" y="131">sales.read</text>
      <text x="258" y="226">固定 SQL + tenant A</text>
      <text x="258" y="266">12500 分</text>
      <text x="118" y="346">返回销售额</text>
    </g>
    <rect x="153" y="160" width="104" height="50" rx="6" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
    <text x="205" y="178" font-size="10" text-anchor="middle" fill="currentColor">权限及参数校验</text>
    <text x="205" y="195" font-size="10" text-anchor="middle" fill="currentColor">记录授权事件</text>
    <rect x="153" y="294" width="104" height="35" rx="6" fill="#16a34a" fill-opacity=".08" stroke="#16a34a"></rect>
    <text x="205" y="316" font-size="10" text-anchor="middle" fill="currentColor">记录执行结果</text>
  </svg>
```

### 6.8 启动与测试

按上文步骤创建代码文件后，在终端执行：

```bash
python3 --version

python3 day56.py -v
```

不需要安装任何第三方依赖，也不需要申请模型 API Key。

本次已实际运行完整源码。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">实际自动化测试结果</div><div class="d-title" style="font-size:1.55em">8 / 8 通过</div><div class="d-caption">Python 3.13.5 · 耗时 0.004 秒</div></div><svg viewBox="0 0 90 90" size="80px">
      <circle cx="45" cy="45" r="36" stroke="#16a34a" stroke-width="7" fill="none"></circle>
      <text x="45" y="49" text-anchor="middle" font-size="19" font-weight="600" fill="currentColor">100%</text>
    </svg></div><hr class="d-divider"/><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">A公司销售额查询正确</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">B公司数据独立查询</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">guest 角色越权拒绝</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">未知工具拒绝</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">模型额外租户参数拒绝</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">数据库删除操作被阻止</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">授权与执行审计事件关联</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">数据库故障正确记录</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div></div>
```

这里的 100% 仅代表本次编写的八项测试全部通过，不代表系统已经不存在安全漏洞。

## 七、如何扩展为真正的企业运营 Agent？

目前的实现只包含一个查询工具。未来可以逐步扩展工具注册机制。

```text
enterprise-agent/
├── api/
│   └── routes.py
├── agent/
│   ├── runtime.py
│   └── planner.py
├── models/
│   ├── mock.py
│   └── provider.py
├── security/
│   ├── authentication.py
│   ├── rbac.py
│   └── tenant.py
├── tools/
│   ├── registry.py
│   ├── sales.py
│   ├── orders.py
│   └── inventory.py
├── services/
│   └── business_api.py
├── audit/
│   └── service.py
└── tests/
```

这种分层方式的价值在于，各模块可以独立演进。

例如，将来更换大模型供应商，只需要修改 `models/`；增加库存查询工具，主要修改 `tools/` 和相关业务服务；调整权限策略，则由 `security/` 负责。

不要把模型调用、SQL 执行、用户认证和业务逻辑全部写进一个 Prompt 或一个巨大函数中。

### 7.1 生产环境能力差距

| 能力 | 本课状态 |
|---|---|
| 模型适配接口 | 已实现 |
| Mock 模型 | 已实现 |
| 真实模型接入 | 未实现 |
| 工具白名单 | 已实现最小版本 |
| RBAC | 已实现基础版本 |
| 租户查询隔离 | 已实现基础版本 |
| 参数绑定 | 已实现 |
| 数据库只读保护 | 已实现教学版本 |
| 审计事件 | 已实现内存版本 |
| 审计持久化与防篡改 | 未集成 |
| JWT / SSO 认证 | 未实现 |
| FastAPI 服务 | 未实现 |
| 人工审批 | 仅完成设计 |
| 限流、超时、重试 | 未实现 |
| 安全红队测试 | 未执行 |

本课选择使用单文件、标准库实现，是为了让你看清核心控制链路。它不是可以直接上线的企业产品，也没有声称完整实现前六课的全部生产能力。

## 八、第八周知识总结

```svg
<svg viewBox="0 0 350 310" width="100%">
    <g stroke="#94a3b8" stroke-width="1.4" fill="none">
      <path d="M135 126 L65 59 M215 126 L285 59 M110 155 H103 M240 155 H247 M135 184 L65 251 M215 184 L285 251"></path>
    </g>
    <rect x="110" y="125" width="130" height="60" rx="9" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></rect>
    <text x="175" y="149" text-anchor="middle" font-size="13" font-weight="600" fill="currentColor">企业运营 Agent</text>
    <text x="175" y="168" text-anchor="middle" font-size="11" fill="currentColor">W8 综合实践</text>

      <rect x="5" y="5" width="120" height="50" rx="7" fill="#64748b" fill-opacity=".07" stroke="#94a3b8"></rect>
      <text x="65" y="24" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">Day50 · SQL</text>
      <text x="65" y="41" font-size="10" text-anchor="middle" fill="currentColor">受控数据访问</text>

      <rect x="225" y="5" width="120" height="50" rx="7" fill="#64748b" fill-opacity=".07" stroke="#94a3b8"></rect>
      <text x="285" y="24" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">Day51 · API</text>
      <text x="285" y="41" font-size="10" text-anchor="middle" fill="currentColor">封装业务能力</text>

      <rect x="3" y="130" width="100" height="50" rx="7" fill="#64748b" fill-opacity=".07" stroke="#94a3b8"></rect>
      <text x="53" y="149" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">Day52 · RBAC</text>
      <text x="53" y="166" font-size="10" text-anchor="middle" fill="currentColor">控制操作权限</text>

      <rect x="247" y="130" width="100" height="50" rx="7" fill="#64748b" fill-opacity=".07" stroke="#94a3b8"></rect>
      <text x="297" y="149" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">Day53 · 租户</text>
      <text x="297" y="166" font-size="10" text-anchor="middle" fill="currentColor">控制数据范围</text>

      <rect x="5" y="251" width="120" height="50" rx="7" fill="#64748b" fill-opacity=".07" stroke="#94a3b8"></rect>
      <text x="65" y="270" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">Day54 · 审批</text>
      <text x="65" y="287" font-size="10" text-anchor="middle" fill="currentColor">人在环路</text>

      <rect x="225" y="251" width="120" height="50" rx="7" fill="#64748b" fill-opacity=".07" stroke="#94a3b8"></rect>
      <text x="285" y="270" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">Day55 · 审计</text>
      <text x="285" y="287" font-size="10" text-anchor="middle" fill="currentColor">操作可追溯</text>

  </svg>
```

| 课程 | 解决的问题 |
|---|---|
| SQL 与数据访问 | 如何获取业务数据？ |
| 企业业务 API | 如何将业务能力提供给 Agent？ |
| RBAC | 用户可以做什么？ |
| 租户隔离 | 用户可以访问哪些数据？ |
| 审批链 | 哪些操作需要人工确认？ |
| 审计日志 | 如何证明实际发生了什么？ |
| 综合项目 | 如何将上述能力整合起来？ |

至此，我们已经完成了从普通 LLM 应用到具有基础业务访问控制的 Agent 的架构演进。

## 九、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><p class="d-p"><strong>项目作业清单</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">0/6</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加库存查询工具**

      <div class="d-caption">新增 inventory.read 工具，使用固定 SQL 模板查询当前租户库存。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：实现工具权限映射**

      <div class="d-caption">将硬编码的 analyst 判断改为角色与工具的权限映射。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加安全测试**

      <div class="d-caption">测试模型伪造角色、伪造租户、未知工具及非法参数。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：持久化审计日志**

      <div class="d-caption">将第55课的 SQLite 审计模块集成到当前项目中。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：提供 FastAPI 接口**

      <div class="d-caption">通过 HTTP 接收查询请求，从可信服务端上下文获取用户身份。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：接入真实 LLM**

      <div class="d-caption">替换 MockModel，保持工具执行层及权限控制逻辑不变。</div>
    </span></label></div>
```

### 项目验收标准

| 验收项目 | 通过标准 |
|---|---|
| 销售查询 | 返回当前租户正确销售额 |
| 库存查询 | 仅返回当前租户库存 |
| 角色权限 | 不同角色拥有不同工具权限 |
| 模型伪造身份 | 不得改变实际执行身份 |
| 跨租户查询 | 不得返回其他租户数据 |
| 非法工具 | 拒绝且记录审计事件 |
| 审计持久化 | 程序重启后仍可查询历史记录 |
| 回归测试 | 原有8项测试及新增测试全部通过 |
| 模型替换（选做） | 不影响权限控制逻辑 |

建议将这个项目保留，下一周我们将在它的基础上进行安全加固。

目前尚未收到你的本课作业，不标记为学习完成。

## 十、课后自测

提交并查看答案

## 十一、参考学习资料

| 资料 | 学习重点 |
|---|---|
| [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) | 权限校验、最小权限 |
| [OWASP SQL Injection Prevention](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html) | 参数化查询 |
| [SQLite PRAGMA query_only](https://www.sqlite.org/pragma.html#pragma_query_only) | SQLite 只读查询保护 |
| [Python 3.11 sqlite3](https://docs.python.org/3.11/library/sqlite3.html) | 数据库访问 |
| [Python 3.11 unittest](https://docs.python.org/3.11/library/unittest.html) | 自动化测试 |

本课未使用频繁变化的第三方模型 SDK。以上为官方参考资料入口，本次未在线逐页核验，源码已于2026年12月15日实际运行测试。
