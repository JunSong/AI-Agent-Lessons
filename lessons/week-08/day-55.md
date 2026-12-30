---
lesson: 55
week: 8
day: 6
title: "审计日志：让企业 Agent 的每一次操作都有迹可循"
duration: "60分钟"
license: CC-BY-NC-SA-4.0
---
# 第 55 课：审计日志：让企业 Agent 的每一次操作都有迹可循

```widget
<div class="d-row" style=""><p class="d-p"><strong>W8 Day6 · 企业业务系统集成</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">55 / 84 课</div></div>
```

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><span class="d-icon" style="color:var(--d-t2);">📄</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Markdown 课程讲义</strong></p><div class="d-caption">包含 YAML 元数据、Mermaid 图示、源码及作业</div><p class="d-p"><a href="sandbox:/mnt/data/Day55-审计日志.md" target="_blank" rel="noopener">下载 Day55-审计日志.md</a></p></div></div><hr class="d-divider"/><div class="d-row" style=""><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Python 实践源码</strong></p><div class="d-caption">无需 API Key，已实际运行，5项测试通过</div><p class="d-p"><a href="sandbox:/mnt/data/audit55.py" target="_blank" rel="noopener">下载 audit55.py</a></p></div></div></div>
```

上一课，我们学习了审批链，解决了 Agent 能否执行某一次高风险业务操作的问题。

但是，假如某天企业发现一笔异常退款，应该如何调查？

谁发起了退款？Agent 为什么选择退款工具？谁批准了申请？实际执行了什么参数？有没有发生重复执行？

如果系统无法回答这些问题，即使 Agent 的功能再强大，也很难放心地投入企业生产环境。

今天我们学习企业 Agent 的另一项基础能力：**审计日志（Audit Log）。**

## 一、学习目标

| 学习目标 | 建议用时 |
|---|---|
| 理解审计日志、应用日志、Trace 的区别 | 20分钟 |
| 掌握审计事件设计、关联标识及防篡改原理 | 20分钟 |
| 使用 Python 和 SQLite 实现最小审计系统 | 20分钟 |

## 二、理论知识

### 2.1 为什么传统应用日志不够用？

传统软件的业务逻辑通常由开发人员提前编写。例如，用户点击查询订单按钮，系统就执行查询订单接口。

而 Agent 的执行路径具有一定的不确定性。同样一个用户请求，Agent 可能选择不同的工具、生成不同的参数，甚至经过不同的执行步骤。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>传统软件</strong>
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">用户请求</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">固定业务逻辑</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
      <div class="d-box d-border d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">业务 API</div>
      <div class="d-caption">执行路径通常预先定义</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>Agent 系统</strong>
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">用户请求</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">LLM 动态决策</div>
      <svg viewBox="0 0 140 25" width="100%">
        <path d="M70 0 V10 H22 V25 M70 10 V25 M70 10 H118 V25" fill="none" stroke="#94a3b8" stroke-width="1.5"></path>
      </svg>
      <div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);">

          <div class="d-grid-item"><div class="d-box d-border d-center" style="border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">查询</span></div></div>

          <div class="d-grid-item"><div class="d-box d-border d-center" style="border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">退款</span></div></div>

          <div class="d-grid-item"><div class="d-box d-border d-center" style="border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">工单</span></div></div>

      </div>
      <div class="d-caption">执行路径由模型与控制程序共同决定</div>
    </div>
  </div></div>
```

因此，企业 Agent 不仅需要记录程序是否正常运行，还需要记录它实际做出了哪些业务操作、操作是否获得授权，以及最终产生了什么结果。

### 2.2 三种容易混淆的日志

| 对比维度 | 应用日志 Log | 链路追踪 Trace | 审计日志 Audit |
|---|---|---|---|
| 核心问题 | 程序发生了什么？ | 请求经过了哪里？ | 谁对什么做了什么？ |
| 主要用途 | 排查故障 | 性能与调用分析 | 安全、合规、追责 |
| 典型内容 | 异常、错误信息 | Span、调用耗时 | 身份、操作、资源、结果 |
| 是否可以采样 | 视情况而定 | 通常可以 | 必须记录的审计事件不可随意采样 |
| 数据修改 | 受运维策略控制 | 受运维策略控制 | 严格限制修改 |
| 主要使用者 | 开发人员 | 开发及运维人员 | 安全、审计及业务管理人员 |

例如，一次订单查询操作可以同时产生三种记录。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><span class="d-icon" style="color:var(--d-t2);">⌨️</span><p class="d-p"><strong>应用日志</strong></p></div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;white-space:pre-wrap;word-break:break-word;display:block;font-family:"SF Mono",Menlo,Consolas,monospace;line-height:1.55;">INFO OrderService initialized

INFO Query completed in 82ms</span></div><hr class="d-divider"/><div class="d-row" style=""><span class="d-icon" style="color:var(--d-t2);">🔀</span><p class="d-p"><strong>链路追踪</strong></p></div><div class="d-box" style=""><div class="d-row" style=""><div class="d-box" style="width:100px;padding:0;margin:0;"><span style="font-size:.86em;">Agent 请求</span></div><div class="d-box d-col d-bar" style="height:13px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#64748b;width:100%;height:13px;border-radius:4px;"></div></div><div class="d-caption">920ms</div></div><div class="d-row" style=""><div class="d-box" style="width:100px;padding:0;margin:0;"><span style="font-size:.86em;">↳ LLM 决策</span></div><div class="d-box d-col d-bar" style="height:13px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#64748b;width:70.65217391304348%;height:13px;border-radius:4px;"></div></div><div class="d-caption">650ms</div></div><div class="d-row" style=""><div class="d-box" style="width:100px;padding:0;margin:0;"><span style="font-size:.86em;">↳ 权限检查</span></div><div class="d-box d-col d-bar" style="height:13px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#64748b;width:2%;height:13px;border-radius:4px;"></div></div><div class="d-caption">12ms</div></div><div class="d-row" style=""><div class="d-box" style="width:100px;padding:0;margin:0;"><span style="font-size:.86em;">↳ 订单查询</span></div><div class="d-box d-col d-bar" style="height:13px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#64748b;width:8.91304347826087%;height:13px;border-radius:4px;"></div></div><div class="d-caption">82ms</div></div><div class="d-row" style=""><div class="d-box" style="width:100px;padding:0;margin:0;"><span style="font-size:.86em;">↳ 结果生成</span></div><div class="d-box d-col d-bar" style="height:13px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#64748b;width:17.391304347826086%;height:13px;border-radius:4px;"></div></div><div class="d-caption">160ms</div></div></div><hr class="d-divider"/><div class="d-row" style=""><span class="d-icon" style="color:var(--d-t2);">🛡️</span><p class="d-p"><strong>审计日志</strong></p></div><table class="d-table"><tr><td><div class="d-caption">操作人</div></td><td><p class="d-p">user-001</p></td></tr><tr><td><div class="d-caption">所属租户</div></td><td><p class="d-p">tenant-A</p></td></tr><tr><td><div class="d-caption">操作</div></td><td><p class="d-p">order.read</p></td></tr><tr><td><div class="d-caption">目标资源</div></td><td><p class="d-p">order-1001</p></td></tr><tr><td><div class="d-caption">授权结果</div></td><td><p class="d-p">Allowed</p></td></tr><tr><td><div class="d-caption">执行结果</div></td><td><p class="d-p">Success</p></td></tr></table><div class="d-caption">以上为教学模拟数据。</div></div>
```

三种机制并不是相互替代的关系。一个成熟的企业 Agent 系统通常需要同时具备这三种能力。

### 2.3 一条审计日志应该记录什么？

审计事件设计通常围绕五个基本问题：Who、When、What、Which、Result。

```svg
<svg viewBox="0 0 340 280" width="100%">
    <g stroke="#94a3b8" stroke-width="1.5" fill="none">
      <path d="M170 113 V62 M116 130 L65 93 M224 130 L275 93 M130 165 L72 224 M210 165 L268 224"></path>
    </g>
    <rect x="112" y="112" width="116" height="56" rx="10" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></rect>
    <text x="170" y="136" text-anchor="middle" font-size="15" font-weight="600" fill="currentColor">审计事件</text>
    <text x="170" y="153" text-anchor="middle" font-size="11" fill="currentColor">Audit Event</text>

      <rect x="120" y="5" width="100" height="50" rx="8" fill="#64748b" fill-opacity=".09" stroke="#94a3b8"></rect>
      <text x="170" y="24" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">When</text>
      <text x="170" y="41" font-size="11" text-anchor="middle" fill="currentColor">什么时候</text>

      <rect x="5" y="49" width="100" height="50" rx="8" fill="#64748b" fill-opacity=".09" stroke="#94a3b8"></rect>
      <text x="55" y="68" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">Who</text>
      <text x="55" y="85" font-size="11" text-anchor="middle" fill="currentColor">谁发起操作</text>

      <rect x="235" y="49" width="100" height="50" rx="8" fill="#64748b" fill-opacity=".09" stroke="#94a3b8"></rect>
      <text x="285" y="68" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">What</text>
      <text x="285" y="85" font-size="11" text-anchor="middle" fill="currentColor">执行什么操作</text>

      <rect x="13" y="222" width="100" height="50" rx="8" fill="#64748b" fill-opacity=".09" stroke="#94a3b8"></rect>
      <text x="63" y="241" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">Which</text>
      <text x="63" y="258" font-size="11" text-anchor="middle" fill="currentColor">操作哪个资源</text>

      <rect x="227" y="222" width="100" height="50" rx="8" fill="#64748b" fill-opacity=".09" stroke="#94a3b8"></rect>
      <text x="277" y="241" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">Result</text>
      <text x="277" y="258" font-size="11" text-anchor="middle" fill="currentColor">最终结果如何</text>

  </svg>
```

下面是一条较完整的企业 Agent 审计事件示例。

```json
{
  "event_id": "evt-00001",
  "timestamp": "2026-12-15T01:00:00Z",
  "tenant_id": "tenant-A",
  "actor_id": "user-001",
  "agent_id": "operation-agent",
  "session_id": "session-001",
  "trace_id": "trace-001",
  "operation_id": "op-001",
  "action": "order.read",
  "resource_id": "order-1001",
  "policy_version": "v1.2",
  "outcome": "allowed"
}
```

需要特别注意以下几个字段的区别。

| 字段 | 作用 |
|---|---|
| event_id | 唯一标识一条审计事件 |
| session_id | 关联同一个会话 |
| trace_id | 关联一次分布式调用链 |
| operation_id | 关联同一个逻辑业务操作，包括重试 |
| actor_id | 标识实际发起操作的可信身份 |
| agent_id | 标识代替用户执行任务的 Agent |
| policy_version | 记录当时使用的权限策略版本 |

身份信息必须来自可信认证层，而不是由大模型自行生成。

例如，即使模型输出 `actor_id: admin`，也不能因此将本次操作记录为管理员操作。

### 2.4 为什么 Trace ID 不能代替业务操作 ID？

假设 Agent 执行了一笔退款，第一次请求发生网络超时，随后后台服务重新发起请求。

**业务操作：退款申请 OP-001**
operation_id 始终保持不变

```svg
<svg viewBox="0 0 320 35" width="100%">
    <path d="M160 0 V16 H80 V35 M160 16 H240 V35" stroke="#94a3b8" stroke-width="1.5" fill="none"></path>
  </svg>
```

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <strong>第一次调用</strong>
        <div class="d-caption">trace_id: T001</div>
        <div class="d-caption">operation_id: OP-001</div>
        <span style="color:#dc2626;font-size:.86em;">网络超时</span>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <strong>第二次调用</strong>
        <div class="d-caption">trace_id: T002</div>
        <div class="d-caption">operation_id: OP-001</div>
        <span style="color:#16a34a;font-size:.86em;">确认执行结果</span>
      </div>
    </div></div>
```

重试可以属于不同 Trace，但仍然是同一个业务操作；具体 Trace 划分取决于系统设计。

如果仅使用 Trace ID，可能难以识别不同调用是否属于同一个业务操作。

因此，业务操作 ID 应当由应用层生成并持久化，在重试、异步执行和任务恢复过程中保持稳定。

### 2.5 审计日志应该在哪一层生成？

这是 Agent 架构设计中非常重要的问题。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 335" width="100%">
    <defs>
      <marker id="auditArrow55" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker>
    </defs>

      <rect x="8" y="5" width="177" height="47" rx="7" fill="#64748b" fill-opacity=".08" stroke="#94a3b8"></rect>
      <text x="96" y="23" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">用户请求</text>
      <text x="96" y="39" text-anchor="middle" font-size="10" fill="currentColor">身份认证</text>
      <path d="M96 52 V69" stroke="#94a3b8" marker-end="url(#auditArrow55)"></path>

      <rect x="8" y="70" width="177" height="47" rx="7" fill="#64748b" fill-opacity=".08" stroke="#94a3b8"></rect>
      <text x="96" y="88" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">Agent Runtime</text>
      <text x="96" y="104" text-anchor="middle" font-size="10" fill="currentColor">模型理解与工具选择</text>
      <path d="M96 117 V134" stroke="#94a3b8" marker-end="url(#auditArrow55)"></path>

      <rect x="8" y="135" width="177" height="47" rx="7" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="96" y="153" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">权限控制层</text>
      <text x="96" y="169" text-anchor="middle" font-size="10" fill="currentColor">RBAC · 租户 · 审批</text>
      <path d="M96 182 V199" stroke="#94a3b8" marker-end="url(#auditArrow55)"></path>

      <rect x="8" y="200" width="177" height="47" rx="7" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="96" y="218" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">工具执行层</text>
      <text x="96" y="234" text-anchor="middle" font-size="10" fill="currentColor">实际执行及结果校验</text>
      <path d="M96 247 V264" stroke="#94a3b8" marker-end="url(#auditArrow55)"></path>

      <rect x="8" y="265" width="177" height="47" rx="7" fill="#64748b" fill-opacity=".08" stroke="#94a3b8"></rect>
      <text x="96" y="283" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">企业业务系统</text>
      <text x="96" y="299" text-anchor="middle" font-size="10" fill="currentColor">订单 · 工单 · 财务</text>

    <rect x="233" y="110" width="100" height="128" rx="9" fill="#16a34a" fill-opacity=".08" stroke="#16a34a"></rect>
    <text x="283" y="133" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">审计服务</text>
    <g font-size="10" fill="currentColor" text-anchor="middle">
      <text x="283" y="155">事件标准化</text>
      <text x="283" y="174">敏感信息过滤</text>
      <text x="283" y="193">完整性保护</text>
      <text x="283" y="212">持久化存储</text>
    </g>
    <g stroke="#16a34a" fill="none" stroke-width="1.3">
      <path d="M185 28 H211 V125 H233"></path>
      <path d="M185 93 H219 V145 H233"></path>
      <path d="M185 158 H233"></path>
      <path d="M185 223 H233"></path>
      <path d="M185 288 H211 V233 H233"></path>
    </g>
  </svg><div class="d-caption">审计事件由可信系统组件产生，而不是依赖 LLM 自行描述执行结果。</div></div>
```

假如模型回答用户：“我已经帮你退款成功了。”

这句话并不能证明退款真的成功了。真正的业务执行证据应来自支付系统响应、交易记录以及受控执行器。

**大模型可以描述业务结果，但不能作为业务结果的唯一可信来源。**

### 2.6 被拒绝的操作也需要记录吗？

需要。被拒绝的操作往往具有重要的安全分析价值。

| 操作事件 | 是否需要审计 |
|---|---|
| 正常查询订单 | 根据审计策略记录 |
| 跨租户查询被拒绝 | 是 |
| 尝试调用未授权工具 | 是 |
| 审批未通过 | 是 |
| 高风险操作执行失败 | 是 |
| 修改审计策略 | 是 |
| 查询或导出敏感审计记录 | 是 |

如果系统只记录成功事件，就无法发现有人正在反复尝试越权访问。

## 三、审计日志如何防篡改？

### 3.1 Append-only：追加式存储

最基本的设计是让业务服务只能追加日志，而不能更新或者删除已有日志。

但仅仅在代码中不提供删除方法是不够的。数据库权限、存储服务权限以及日志保留策略都必须配合。

### 3.2 Hash Chain：哈希链

哈希链的核心思想是：每一条记录的哈希值，不仅依赖当前记录的内容，还依赖上一条记录的哈希值。

$$
H_i=\operatorname{SHA256}(H_{i-1}\Vert E_i)
$$

其中，$E_i$表示当前事件的确定性序列化内容，$H_{i-1}$表示上一条事件的哈希值。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 240" width="100%">

      <rect x="22" y="5" width="296" height="64" rx="7" fill="#64748b" fill-opacity=".06" stroke="#94a3b8"></rect>
      <text x="34" y="22" font-size="12" font-weight="600" fill="currentColor">审计事件 1</text>
      <text x="34" y="40" font-size="10" fill="currentColor">上一条 Hash：000000…</text>
      <text x="34" y="56" font-size="10" fill="#16a34a">当前 Hash：a81f2c…</text>

        <path d="M170 69 V87" stroke="#94a3b8" stroke-width="1.5"></path>
        <path d="M166 82 L170 87 L174 82" fill="none" stroke="#94a3b8"></path>

      <rect x="22" y="87" width="296" height="64" rx="7" fill="#64748b" fill-opacity=".06" stroke="#94a3b8"></rect>
      <text x="34" y="104" font-size="12" font-weight="600" fill="currentColor">审计事件 2</text>
      <text x="34" y="122" font-size="10" fill="currentColor">上一条 Hash：a81f2c…</text>
      <text x="34" y="138" font-size="10" fill="#16a34a">当前 Hash：b93d7e…</text>

        <path d="M170 151 V169" stroke="#94a3b8" stroke-width="1.5"></path>
        <path d="M166 164 L170 169 L174 164" fill="none" stroke="#94a3b8"></path>

      <rect x="22" y="169" width="296" height="64" rx="7" fill="#64748b" fill-opacity=".06" stroke="#94a3b8"></rect>
      <text x="34" y="186" font-size="12" font-weight="600" fill="currentColor">审计事件 3</text>
      <text x="34" y="204" font-size="10" fill="currentColor">上一条 Hash：b93d7e…</text>
      <text x="34" y="220" font-size="10" fill="#16a34a">当前 Hash：c47a9b…</text>

  </svg><div class="d-caption">示意哈希值经过缩写，并非实际计算结果。</div></div>
```

如果第二条事件的内容被修改，那么重新计算出的哈希值就会与原先保存的哈希值不一致。

### 3.3 交互实验：尝试篡改审计日志

哈希链完整性实验
模拟攻击者修改、删除或者重新计算审计记录。

- 原始审计日志

- 将第二条记录的退款金额改为 5000 元

- 删除第二条记录

- 删除最后一条记录

- 修改第二条记录并重算后续哈希

---

---

```widget
<div class="d-row" style=""><span style="font-weight:600;">本地哈希链校验</span><div style="flex:1;min-width:4px"></div><span style="font-weight:600;"></span></div>
```

这是原理模拟，真实 SHA-256 计算将在 Python 实践中完成。

### 3.4 哈希链不是绝对安全的

如果攻击者拥有数据库的完整写入权限，他可以修改事件内容，再重新计算后续所有哈希值。

另外，直接删除最后几条记录，也可能不破坏剩余哈希链的一致性。

因此，生产系统需要引入独立的可信检查点。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>业务审计数据库</strong></p><div class="d-caption">Event 1 → Event 2 → Event 3</div><div class="d-caption">当前链头：H3，记录数：3</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span><div class="d-caption">定期签名并保存检查点</div></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><span class="d-icon" style="color:#16a34a;">🛡️</span><p class="d-p"><strong>独立可信存储</strong></p><div class="d-caption">保存签名、链头、记录数及时间</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>独立校验服务</strong></p><div class="d-caption">比较实际日志与可信检查点</div></div></div>
```

这类机制能够提高篡改检测能力，但仍需要权限隔离、签名密钥保护、可靠备份及适当的检查点频率。

## 四、企业案例：只读运营 Agent

假设企业上线了一套运营 Agent，允许运营人员查询订单、库存和销售报表。

用户输入：

> 帮我查询今天华南区域的订单销售情况。

Agent 可以理解查询需求、选择只读工具、生成查询参数并整理结果，但不能自行提升权限、跨租户访问数据、修改订单或删除审计记录。

### 完整业务时序

```svg
<svg viewBox="0 0 350 350" width="100%">

      <text x="36" y="18" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">用户</text>
      <path d="M36 30 V340" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <text x="125" y="18" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">Agent</text>
      <path d="M125 30 V340" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <text x="215" y="18" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">执行层</text>
      <path d="M215 30 V340" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <text x="310" y="18" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">审计服务</text>
      <path d="M310 30 V340" stroke="#94a3b8" stroke-dasharray="4 4"></path>

    <g stroke="#2563eb" stroke-width="1.3" fill="none">
      <path d="M36 58 H125 L119 54 M125 58 L119 62"></path>
      <path d="M125 100 H215 L209 96 M215 100 L209 104"></path>
      <path d="M215 145 H310 L304 141 M310 145 L304 149"></path>
      <path d="M215 237 H310 L304 233 M310 237 L304 241"></path>
      <path d="M215 278 H125 L131 274 M125 278 L131 282"></path>
      <path d="M125 320 H36 L42 316 M36 320 L42 324"></path>
    </g>
    <g fill="currentColor" font-size="10" text-anchor="middle">
      <text x="80" y="49">查询请求</text>
      <text x="170" y="91">工具调用</text>
      <text x="262" y="136">记录授权决定</text>
      <text x="262" y="228">记录执行结果</text>
      <text x="170" y="269">返回业务数据</text>
      <text x="80" y="311">生成报表摘要</text>
    </g>
    <rect x="171" y="165" width="88" height="43" rx="6" fill="#16a34a" fill-opacity=".09" stroke="#16a34a"></rect>
    <text x="215" y="183" font-size="10" text-anchor="middle" fill="currentColor">执行只读查询</text>
    <text x="215" y="197" font-size="9" text-anchor="middle" fill="currentColor">校验返回结果</text>
  </svg>
```

这里有一个关键设计：**授权成功与执行成功是两个不同的事件。**

用户有权限查询订单，不代表数据库查询一定成功。如果数据库连接超时，应当记录授权通过以及执行失败，而不是直接记录整个业务操作成功。

## 五、代码实践：实现最小审计系统

```widget
<div class="d-row" style="flex-wrap:wrap;"><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">💻</span> Python 3.11+</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">🗄️</span> SQLite</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">🔑</span> 无需 API Key</span></div>
```

今天先不接入真实大模型，而是使用固定事件模拟 Agent 工具执行层，重点学习审计事件写入和完整性校验。

### 5.1 项目结构

```text
day55/
├── audit55.py
└── Day55-审计日志.md
```

无需安装第三方依赖。

### 5.2 核心源码

```python
import sqlite3
import json
import hashlib

from datetime import datetime, timezone

def digest(prev, event):
    return hashlib.sha256(
        (prev + "\n" + event).encode()
    ).hexdigest()

class Audit:

    def __init__(self, db):
        self.db = db

        db.execute("""
            CREATE TABLE IF NOT EXISTS audit (
                id INTEGER PRIMARY KEY,
                event TEXT NOT NULL,
                hash TEXT NOT NULL
            )
        """)

        db.commit()

    def append(
        self, *,
        tenant, actor, trace,
        action, resource, outcome
    ):
        if outcome not in (
            "allowed", "denied", "failed"
        ):
            raise ValueError("invalid outcome")

        event = json.dumps(
            dict(
                time=datetime.now(
                    timezone.utc
                ).isoformat(),
                tenant=tenant,
                actor=actor,
                trace=trace,
                action=action,
                resource=resource,
                outcome=outcome
            ),
            sort_keys=True,
            ensure_ascii=False
        )

        with self.db:
            self.db.execute("BEGIN IMMEDIATE")

            row = self.db.execute("""
                SELECT hash FROM audit
                ORDER BY id DESC LIMIT 1
            """).fetchone()

            prev = row[0] if row else "0" * 64

            self.db.execute(
                """
                INSERT INTO audit(event, hash)
                VALUES (?, ?)
                """,
                (event, digest(prev, event))
            )

    def verify(self):
        prev = "0" * 64

        for event, stored in self.db.execute(
            """
            SELECT event, hash FROM audit
            ORDER BY id
            """
        ):
            if digest(prev, event) != stored:
                return False

            prev = stored

        return True
```

### 5.3 关键代码解析

**第一处：为什么使用 `sort_keys=True`？**

JSON 对象的字段顺序通常不影响其业务含义，但字段顺序变化会影响序列化后的字符串，从而影响哈希值。

例如：

```python
{"actor": "u1", "action": "read"}
{"action": "read", "actor": "u1"}
```

这两个对象具有相同的业务含义，但直接序列化可能得到不同的字符串。

`sort_keys=True` 可以使本课固定结构的 JSON 序列化更加稳定。不过，它并不等同于完整的跨语言 JSON 规范化标准。

**第二处：为什么使用 `BEGIN IMMEDIATE`？**

假设两个 Worker 同时追加审计日志，如果它们都读取到相同的上一条哈希值，就可能形成错误的哈希链。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><span style="color:#dc2626;font-weight:600;">没有正确的并发控制</span><svg viewBox="0 0 320 120" width="100%">
    <rect x="110" y="4" width="100" height="30" rx="6" fill="#64748b" fill-opacity=".1" stroke="#94a3b8"></rect>
    <text x="160" y="23" text-anchor="middle" font-size="11" fill="currentColor">已有记录 H1</text>
    <path d="M160 34 V47 H80 V60 M160 47 H240 V60" stroke="#94a3b8" fill="none"></path>

      <rect x="12" y="60" width="136" height="50" rx="6" fill="#dc2626" fill-opacity=".07" stroke="#dc2626"></rect>
      <text x="80" y="79" text-anchor="middle" font-size="11" fill="currentColor">Worker A</text>
      <text x="80" y="96" text-anchor="middle" font-size="10" fill="currentColor">均基于 H1 写入</text>

      <rect x="172" y="60" width="136" height="50" rx="6" fill="#dc2626" fill-opacity=".07" stroke="#dc2626"></rect>
      <text x="240" y="79" text-anchor="middle" font-size="11" fill="currentColor">Worker B</text>
      <text x="240" y="96" text-anchor="middle" font-size="10" fill="currentColor">均基于 H1 写入</text>

  </svg><hr class="d-divider"/><span style="color:#16a34a;font-weight:600;">事务内串行追加</span><svg viewBox="0 0 320 65" width="100%">

      <rect x="5" y="10" width="90" height="40" rx="6" fill="#16a34a" fill-opacity=".08" stroke="#16a34a"></rect>
      <text x="50" y="34" text-anchor="middle" font-size="13" fill="currentColor">H1</text>
      <path d="M95 30 H115" stroke="#94a3b8"></path>

      <rect x="115" y="10" width="90" height="40" rx="6" fill="#16a34a" fill-opacity=".08" stroke="#16a34a"></rect>
      <text x="160" y="34" text-anchor="middle" font-size="13" fill="currentColor">H2</text>
      <path d="M205 30 H225" stroke="#94a3b8"></path>

      <rect x="225" y="10" width="90" height="40" rx="6" fill="#16a34a" fill-opacity=".08" stroke="#16a34a"></rect>
      <text x="270" y="34" text-anchor="middle" font-size="13" fill="currentColor">H3</text>

  </svg><div class="d-caption">SQLite 写事务控制使读取上一条哈希与追加记录处于同一个受控事务中。</div></div>
```

`BEGIN IMMEDIATE` 会尝试立即开启写事务。其他写入者需要等待或处理数据库繁忙错误。

本课代码没有实现生产级的并发重试策略，也没有进行并发压力测试。

**第三处：为什么校验必须从第一条记录开始？**

因为哈希链中的每一条记录都依赖上一条记录。

如果只校验最后一条记录，就可能忽略前面已经被修改的事件。

生产环境可以结合可信检查点进行分段校验，降低大量历史记录的重复扫描成本。

### 5.4 启动与测试

下载完整源码：[audit55.py本课源码（见上文代码块）。

```bash
python3 --version

python3 audit55.py -v
```

完整源码包含五项自动化测试。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">本次实际运行结果</div><div class="d-title" style="font-size:1.55em">5 / 5 通过</div><div class="d-caption">Python 3.13.5 · 0.004 秒</div></div><svg viewBox="0 0 90 90" size="84px">
      <circle cx="45" cy="45" r="36" fill="none" stroke="#16a34a" stroke-width="7"></circle>
      <text x="45" y="43" font-size="18" font-weight="600" text-anchor="middle" fill="currentColor">100%</text>
      <text x="45" y="57" font-size="10" text-anchor="middle" fill="currentColor">测试通过</text>
    </svg></div><hr class="d-divider"/><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">正常追加与哈希链校验</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">检测事件内容篡改</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">检测中间记录删除</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">拒绝非法事件结果</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">验证尾部删除无法被本地哈希链发现</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div></div>
```

第五项测试尤其重要。它通过并不意味着系统能够检测尾部删除，而是证明了当前实现确实存在这一已知局限。

## 六、生产环境进阶设计

### 6.1 哪些信息不应该直接写入日志？

Agent 系统处理的数据可能包含企业机密、用户隐私、模型提示词以及第三方服务凭证。

如果为了可追溯而将所有上下文完整写入日志，就可能让日志系统变成新的数据泄露源。

| 数据类型 | 建议处理方式 |
|---|---|
| API Key | 不记录原值 |
| Authorization Header | 移除或脱敏 |
| 用户密码 | 不记录 |
| 身份证号码 | 最小化记录或脱敏 |
| 完整模型上下文 | 默认不直接写入审计日志 |
| 业务资源 ID | 根据必要性记录 |
| 工具名称 | 记录 |
| 授权决定 | 记录 |
| 执行结果 | 记录必要状态 |
| 模型版本 | 按追溯需求记录 |

审计日志优先采用字段白名单，而不是简单地把整个请求对象序列化后写入数据库。

### 6.2 审计服务故障时，Agent 应该继续执行吗？

这取决于业务风险等级和企业安全策略。

| 业务场景 | 可采用的处理策略 |
|---|---|
| 普通公开信息查询 | 允许降级并告警 |
| 企业敏感数据查询 | 可靠缓存或拒绝执行 |
| 财务退款 | 审计不可用时拒绝或进入受控待处理状态 |
| 修改权限 | 严格限制执行 |
| 删除关键业务数据 | 严格限制执行 |

对于必须具有完整审计记录的操作，不能因为审计服务不可用，就静默跳过审计步骤。

### 6.3 审计系统的生产架构

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon" style="color:var(--d-t2);">🖥️</span><span style="font-size:.86em;font-weight:600;">Agent 服务</span></div></div><div class="d-grid-item"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon" style="color:var(--d-t2);">🖥️</span><span style="font-size:.86em;font-weight:600;">权限服务</span></div></div><div class="d-grid-item"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon" style="color:var(--d-t2);">🖥️</span><span style="font-size:.86em;font-weight:600;">业务服务</span></div></div></div><svg viewBox="0 0 320 28" width="100%">
    <path d="M50 0 V13 H160 M270 0 V13 H160 M160 0 V28" stroke="#94a3b8" fill="none" stroke-width="1.5"></path>
  </svg><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>审计事件采集层</strong></p><div class="d-caption">统一 Schema · 字段过滤 · 身份校验</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>可靠事件投递</strong></p><div class="d-caption">Outbox · 消息队列 · 重试与去重</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;">🗄️</span>
        <strong>审计存储</strong>
        <div class="d-caption">追加写入 · 完整性保护</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;">🛡️</span>
        <strong>可信检查点</strong>
        <div class="d-caption">独立存储 · 签名校验</div>
      </div>
    </div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>安全审计与分析平台</strong></p><div class="d-caption">检索 · 异常检测 · 告警 · 合规分析</div></div></div>
```

实际生产系统还应考虑审计日志保留期限、数据归档、查询权限、跨系统一致性以及灾难恢复。

### 6.4 本课代码距离生产环境还有多远？

| 能力 | 当前实现 |
|---|---|
| 结构化事件记录 | 已实现基础版本 |
| UTC 时间记录 | 已实现 |
| SHA-256 哈希链 | 已实现 |
| SQLite 事务写入 | 已实现 |
| 中间记录篡改检测 | 已实现 |
| 中间记录删除检测 | 已实现 |
| 独立可信检查点 | 未实现 |
| 可信身份认证 | 未实现 |
| 敏感数据过滤 | 未实现 |
| 审批与策略版本关联 | 未实现 |
| 可靠事件投递 | 未实现 |
| 并发压力测试 | 未执行 |

本课源码是用于理解原理的最小实现，不是可以直接部署的企业审计服务。测试使用内存数据库，且事件身份由调用者提供；生产环境必须从可信认证上下文获取身份。

## 七、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><p class="d-p"><strong>作业完成清单</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">0/5</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加业务操作 ID**

      <div class="d-caption">同一个业务操作重试时保持 operation_id 不变，并能够区分不同执行尝试。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：区分授权与执行事件**

      <div class="d-caption">增加事件类型，分别记录授权结果和业务执行结果。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：实现敏感字段过滤**

      <div class="d-caption">建立字段白名单和长度限制，防止密钥及完整请求进入日志。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：实现独立检查点**

      <div class="d-caption">使用独立文件模拟保存链头和记录数量，检测尾部删除。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：增加异常审计查询**

      <div class="d-caption">查询指定租户的拒绝事件，并按操作类型统计。</div>
    </span></label></div>
```

### 作业验收标准

| 测试场景 | 预期结果 |
|---|---|
| 同一业务操作重试 | operation_id 保持一致 |
| 权限检查失败 | 有拒绝记录，不执行工具 |
| 授权成功但执行失败 | 不得记录为执行成功 |
| 输入包含 API Key | 日志中不存在密钥原值 |
| 原有五项测试 | 全部通过 |
| 删除尾部记录（选做） | 独立检查点检测到异常 |
| 跨租户查询日志（选做） | 拒绝访问 |

尚未收到本课作业，不将本课标记为学习完成。

## 八、课后自测

提交并查看答案

## 九、参考学习资料

| 资料 | 重点学习内容 |
|---|---|
| [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) | 安全日志、敏感信息保护 |
| [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) | AU 审计与问责控制族 |
| [Python 3.11 sqlite3 官方文档](https://docs.python.org/3.11/library/sqlite3.html) | SQLite 事务控制 |
| [Python 3.11 hashlib 官方文档](https://docs.python.org/3.11/library/hashlib.html) | 哈希算法及使用方式 |

本课不涉及频繁变化的第三方模型 SDK。上述资料为参考入口，本次未在线逐页核验；实践代码已于2026年12月15日实际运行测试。

## 十、本课知识总结

```svg
<svg viewBox="0 0 340 290" width="100%">
    <g stroke="#94a3b8" stroke-width="1.4" fill="none">
      <path d="M140 118 L65 54 M200 118 L275 54 M110 145 H99 M230 145 H241 M140 172 L65 236 M200 172 L275 236"></path>
    </g>
    <rect x="110" y="118" width="120" height="54" rx="9" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></rect>
    <text x="170" y="140" font-size="14" font-weight="600" text-anchor="middle" fill="currentColor">Agent 审计</text>
    <text x="170" y="157" font-size="11" text-anchor="middle" fill="currentColor">Audit Log</text>

      <rect x="7" y="5" width="116" height="49" rx="7" fill="#64748b" fill-opacity=".08" stroke="#94a3b8"></rect>
      <text x="65" y="24" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">可信身份</text>
      <text x="65" y="40" font-size="10" text-anchor="middle" fill="currentColor">谁执行了操作</text>

      <rect x="217" y="5" width="116" height="49" rx="7" fill="#64748b" fill-opacity=".08" stroke="#94a3b8"></rect>
      <text x="275" y="24" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">结构化事件</text>
      <text x="275" y="40" font-size="10" text-anchor="middle" fill="currentColor">发生了什么</text>

      <rect x="3" y="121" width="96" height="49" rx="7" fill="#64748b" fill-opacity=".08" stroke="#94a3b8"></rect>
      <text x="51" y="140" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">关联标识</text>
      <text x="51" y="156" font-size="10" text-anchor="middle" fill="currentColor">跨调用追踪</text>

      <rect x="241" y="121" width="96" height="49" rx="7" fill="#64748b" fill-opacity=".08" stroke="#94a3b8"></rect>
      <text x="289" y="140" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">隐私保护</text>
      <text x="289" y="156" font-size="10" text-anchor="middle" fill="currentColor">最小化记录</text>

      <rect x="7" y="236" width="116" height="49" rx="7" fill="#64748b" fill-opacity=".08" stroke="#94a3b8"></rect>
      <text x="65" y="255" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">完整性保护</text>
      <text x="65" y="271" font-size="10" text-anchor="middle" fill="currentColor">哈希链与检查点</text>

      <rect x="217" y="236" width="116" height="49" rx="7" fill="#64748b" fill-opacity=".08" stroke="#94a3b8"></rect>
      <text x="275" y="255" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">可靠投递</text>
      <text x="275" y="271" font-size="10" text-anchor="middle" fill="currentColor">持久化与恢复</text>

  </svg>
```

今天最需要记住的是：**审计日志不是让 Agent 回忆自己做过什么，而是让可信系统记录 Agent 实际做过什么，并能够独立验证这些记录。**
