---
lesson: 58
week: 9
day: 2
title: "工具与权限隔离：如何给 Agent 建立真正的权限边界？"
license: CC-BY-NC-SA-4.0
---
# 第 58 课：工具与权限隔离：如何给 Agent 建立真正的权限边界？
上一课，我们学习了 Prompt Injection（提示词注入），理解了为什么不能完全信任大模型的决策。

这一课，我们进一步解决一个企业 Agent 开发中的核心问题：**如何让大模型具备调用工具的能力，同时又不能滥用这些能力？**

```widget
<div class="d-row" style=""><p class="d-p"><strong>W9 Day2 · 企业 Agent 安全体系</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">58 / 84 课</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度：69.05%</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计学习：60分钟</div></div>
```

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><span class="d-icon" style="color:var(--d-t2);">📄</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Markdown 课程讲义</strong></p><div class="d-caption">YAML 元数据、Mermaid 图解、理论、源码及作业</div><p class="d-p"><a href="sandbox:/mnt/data/Day58-工具与权限隔离.md" target="_blank" rel="noopener">下载 Day58-工具与权限隔离.md</a></p></div></div><hr class="d-divider"/><div class="d-row" style=""><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Python 实践源码</strong></p><div class="d-caption">无需 API Key，7项自动化测试通过</div><p class="d-p"><a href="sandbox:/mnt/data/day58.py" target="_blank" rel="noopener">下载 day58.py</a></p></div></div></div>
```

## 一、学习目标

| 学习目标 | 建议用时 |
|---|---|
| 理解工具注册、调用、授权和执行之间的关系 | 20分钟 |
| 掌握角色、任务、租户三重权限控制机制 | 25分钟 |
| 实现并测试一个最小工具权限执行器 | 15分钟 |

## 二、为什么 Agent 需要独立的工具权限体系？

### 2.1 传统软件与 Agent 的执行方式有什么不同？

在传统软件开发中，我们通常会提前确定程序在什么情况下调用什么函数。

例如，一个订单查询接口，开发人员已经明确编写了查询订单的业务逻辑。

但是在 Agent 系统中，调用哪个工具、什么时候调用、传入什么参数，可能由大模型根据当前上下文动态决定。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>传统软件</strong>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">用户请求</span>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">固定业务逻辑</span>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">权限校验</span>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">指定业务函数</span>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">执行结果</span>
        </div>

      <div class="d-caption">开发者预先定义调用路径。</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>Agent 系统</strong>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">用户请求</span>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">LLM 动态决策</span>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">提出工具调用</span>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">独立权限校验</span>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">受控工具执行</span>
        </div>

      <div class="d-caption">模型决定调用建议，程序决定是否执行。</div>
    </div>
  </div></div>
```

这意味着，Agent 的工具调用具有更强的灵活性，但也引入了新的不确定性。

假设一个企业 Agent 注册了以下工具：

| 工具名称 | 功能 | 潜在影响 |
|---|---|---|
| order.read | 查询订单 | 数据读取 |
| report.read | 查询报表 | 商业信息泄露 |
| email.send | 发送邮件 | 对外信息传输 |
| order.refund | 订单退款 | 资金变动 |
| user.delete | 删除用户 | 数据破坏 |

如果模型能够自由调用所有工具，那么一次错误的模型决策就可能演变成一次真实的业务事故。

因此，我们必须将**模型的决策能力与系统的执行权限分离**。

### 2.2 Tool Calling 不等于真正执行工具

这是初学 Agent 开发时很容易混淆的概念。

当模型返回以下内容时：

```json
{
  "tool": "order.refund",
  "args": {
    "order_id": "100"
  }
}
```

对于我们自己开发的客户端工具，这通常只是模型生成的一份结构化调用请求。

它不代表退款已经执行，也不代表模型获得了退款权限。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>LLM</strong></p><div class="d-caption">提出工具调用请求</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Agent Runtime</strong></p><div class="d-caption">解析工具名称与参数</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Authorization Layer</strong></p><div class="d-caption">独立权限控制层</div></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <span class="d-icon" style="color:#16a34a;">↓</span>
        <div class="d-caption">授权通过</div>
        <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">执行工具</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <span class="d-icon" style="color:#dc2626;">↓</span>
        <div class="d-caption">授权失败</div>
        <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">拒绝并审计</div>
      </div>
    </div></div></div>
```

真正的业务执行发生在工具执行层。

这也是为什么我们有机会在模型与业务系统之间建立安全边界。

## 三、理解工具权限体系的六个核心概念

### 3.1 Tool Registry：工具注册中心

工具注册中心负责管理系统有哪些工具，以及这些工具如何被调用。

它通常包含工具名称、功能描述、参数 Schema、执行函数和风险等级等元数据。

```python
registry = {
    "order.read": {
        "handler": read_order,
        "risk": "read_only"
    },
    "order.refund": {
        "handler": refund_order,
        "risk": "financial_write"
    }
}
```

这是一个示意性的注册表。

需要注意，工具注册中心只说明系统具备哪些能力，不代表所有用户、所有 Agent、所有任务都能使用这些能力。

你可以将它理解为企业系统的 API 目录，而不是 API 权限表。

### 3.2 Tool Schema：工具参数规范

Schema 负责描述工具需要什么参数，以及参数应该是什么类型。

```json
{
  "type": "object",
  "properties": {
    "order_id": {
      "type": "string"
    }
  },
  "required": ["order_id"],
  "additionalProperties": false
}
```

这份 Schema 可以帮助我们拒绝格式错误的调用。

但它无法判断订单是否属于当前用户，也无法判断当前任务是否允许查询订单。

**参数合法不等于业务授权合法。**

### 3.3 Tool Visibility：工具可见性

Agent Runtime 可以根据任务需要，只向模型提供一部分工具。

例如：

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>企业工具注册中心</strong></p><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">📦</span>
          <span style="font-size:.86em;">订单查询</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">📊</span>
          <span style="font-size:.86em;">报表查询</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">✉️</span>
          <span style="font-size:.86em;">邮件发送</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">👛</span>
          <span style="font-size:.86em;">订单退款</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">👤</span>
          <span style="font-size:.86em;">用户删除</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">🔍</span>
          <span style="font-size:.86em;">知识检索</span>
        </div>
      </div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">根据任务与权限筛选</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;color:#16a34a;">📦</span>
        订单查询
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;color:#16a34a;">🔍</span>
        知识检索
      </div>
    </div></div><div class="d-caption">当前客服 Agent 可见的工具</div></div>
```

减少模型可见的工具有三个好处：降低模型选择错误工具的概率、减少工具描述占用的上下文，以及缩小潜在攻击面。

不过，隐藏工具并不是真正的权限隔离。因为模型仍然可能生成一个没有被展示的工具名称。

执行端必须再次验证。

### 3.4 RBAC：基于角色的访问控制

RBAC 解决的是：

> 当前用户的角色，允许使用哪些业务能力？

例如：

| 工具 | 访客 | 客服 | 财务 | 管理员 |
|---|---|---|---|---|
| 公开知识检索 | ✓ | ✓ | ✓ | ✓ |
| 订单查询 | — | ✓ | ✓ | ✓ |
| 财务报表 | — | — | ✓ | ✓ |
| 发起退款 | — | — | ✓ | ✓ |
| 用户管理 | — | — | — | ✓ |

这是一个教学用权限矩阵，不代表实际企业必须这样分配权限。

但 RBAC 本身还不够。

一个财务人员拥有退款权限，并不意味着他让 Agent 查询订单状态时，Agent 就应该拥有退款权限。

这就引出了任务级授权。

### 3.5 Task Scope：任务级权限范围

任务级权限解决的是：

> 当前这一次任务，究竟需要使用哪些能力？

假设一个财务人员拥有五种工具权限，但是当前任务只是查询订单。

```svg
<svg viewBox="0 0 340 245" width="100%">
    <rect x="10" y="10" width="320" height="225" rx="13" fill="#64748b" fill-opacity=".05" stroke="#94a3b8"></rect>
    <text x="170" y="32" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">系统已注册能力</text>
    <rect x="32" y="48" width="276" height="165" rx="10" fill="#2563eb" fill-opacity=".06" stroke="#2563eb"></rect>
    <text x="170" y="69" text-anchor="middle" font-size="12" fill="currentColor">当前角色拥有的权限</text>
    <text x="170" y="91" text-anchor="middle" font-size="10" fill="currentColor">查询订单、报表、退款等</text>
    <rect x="62" y="108" width="216" height="83" rx="9" fill="#16a34a" fill-opacity=".1" stroke="#16a34a"></rect>
    <text x="170" y="133" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">当前任务授权范围</text>
    <rect x="103" y="145" width="134" height="30" rx="5" fill="#16a34a" fill-opacity=".17"></rect>
    <text x="170" y="165" text-anchor="middle" font-size="12" fill="currentColor">order.read</text>
  </svg>
```

示例：任务授权进一步缩小角色已有的权限范围。

这种设计符合最小权限原则（Principle of Least Privilege）。

不要因为用户拥有某项权限，就让 Agent 在每一次任务中都拥有这项权限。

### 3.6 Resource Scope：资源级权限范围

即使 Agent 获得了订单查询权限，还需要进一步判断：

- 可以查询哪个租户的订单？
- 可以查询哪些客户的数据？
- 可以读取订单的哪些字段？
- 是否允许批量查询和导出？

这属于资源级授权。

例如，客服人员可以查询订单配送状态，却不一定有权限读取客户的身份证号码、完整手机号和支付信息。

因此，完整的授权模型可以表达为：

$$
P_{\text{effective}} =
P_{\text{registry}}\cap
P_{\text{role}}\cap
P_{\text{task}}
$$

获得有效工具权限之后，还需要检查资源归属、参数合法性以及相关业务策略。

## 四、企业 Agent 的多层权限架构

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 350 530" width="100%">
    <defs>
      <marker id="arrow58" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker>
    </defs>

      <rect x="15" y="5" width="260" height="57" rx="8" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="145" y="27" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">用户请求</text>
      <text x="145" y="46" font-size="10" text-anchor="middle" fill="currentColor">业务任务</text>
      <path d="M145 62 V80" stroke="#94a3b8" marker-end="url(#arrow58)"></path>

      <rect x="15" y="80" width="260" height="57" rx="8" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="145" y="102" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">身份认证层</text>
      <text x="145" y="121" font-size="10" text-anchor="middle" fill="currentColor">user_id / role / tenant_id</text>
      <path d="M145 137 V155" stroke="#94a3b8" marker-end="url(#arrow58)"></path>

      <rect x="15" y="155" width="260" height="57" rx="8" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="145" y="177" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">Agent Runtime</text>
      <text x="145" y="196" font-size="10" text-anchor="middle" fill="currentColor">任务范围 / 工具筛选 / 模型决策</text>
      <path d="M145 212 V230" stroke="#94a3b8" marker-end="url(#arrow58)"></path>

      <rect x="15" y="230" width="260" height="57" rx="8" stroke="#16a34a" fill="#16a34a" fill-opacity=".07"></rect>
      <text x="145" y="252" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">工具授权网关</text>
      <text x="145" y="271" font-size="10" text-anchor="middle" fill="currentColor">白名单 / 参数 / 资源 / 审批</text>
      <path d="M145 287 V305" stroke="#94a3b8" marker-end="url(#arrow58)"></path>

      <rect x="15" y="305" width="260" height="57" rx="8" stroke="#0d9488" fill="#0d9488" fill-opacity=".07"></rect>
      <text x="145" y="327" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">工具执行服务</text>
      <text x="145" y="346" font-size="10" text-anchor="middle" fill="currentColor">独立服务身份 / 低权限凭据</text>
      <path d="M145 362 V380" stroke="#94a3b8" marker-end="url(#arrow58)"></path>

      <rect x="15" y="380" width="260" height="57" rx="8" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="145" y="402" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">企业业务系统</text>
      <text x="145" y="421" font-size="10" text-anchor="middle" fill="currentColor">订单 / CRM / ERP / 数据库</text>

    <rect x="295" y="80" width="45" height="357" rx="8" fill="#64748b" fill-opacity=".08" stroke="#94a3b8"></rect>

      <text x="317" y="210" text-anchor="middle" font-size="13" fill="currentColor">审</text>

      <text x="317" y="230" text-anchor="middle" font-size="13" fill="currentColor">计</text>

      <text x="317" y="250" text-anchor="middle" font-size="13" fill="currentColor">与</text>

      <text x="317" y="270" text-anchor="middle" font-size="13" fill="currentColor">监</text>

      <text x="317" y="290" text-anchor="middle" font-size="13" fill="currentColor">控</text>

      <path d="M275 108 H295" stroke="#94a3b8" stroke-dasharray="3 3"></path>

      <path d="M275 183 H295" stroke="#94a3b8" stroke-dasharray="3 3"></path>

      <path d="M275 258 H295" stroke="#94a3b8" stroke-dasharray="3 3"></path>

      <path d="M275 333 H295" stroke="#94a3b8" stroke-dasharray="3 3"></path>

      <path d="M275 408 H295" stroke="#94a3b8" stroke-dasharray="3 3"></path>

    <path d="M145 437 V465" stroke="#94a3b8" marker-end="url(#arrow58)"></path>
    <rect x="15" y="465" width="260" height="55" rx="8" stroke="#16a34a" fill="#16a34a" fill-opacity=".06"></rect>
    <text x="145" y="487" text-anchor="middle" font-size="13" font-weight="600" fill="currentColor">结果返回与输出校验</text>
    <text x="145" y="506" text-anchor="middle" font-size="10" fill="currentColor">字段过滤 / 敏感信息控制</text>
  </svg><div class="d-caption">企业 Agent 工具授权参考架构</div></div>
```

这里的关键是，不应该只有 Agent Runtime 负责安全控制。

工具服务和底层业务系统也应该建立自己的权限边界。

| 层级 | 安全职责 |
|---|---|
| 身份认证层 | 确定真实用户身份 |
| Agent Runtime | 限制任务与工具范围 |
| 工具授权网关 | 拒绝未经授权的调用 |
| 工具执行服务 | 使用独立的低权限凭据 |
| 数据库及业务系统 | 实施资源级权限控制 |
| 输出层 | 防止敏感信息泄露 |
| 审计系统 | 记录关键操作及授权结果 |

例如，一个只读报表 Agent 的数据库连接账号，本身就不应该拥有 UPDATE、DELETE 等权限。

这样即使上层程序出现漏洞，数据库权限仍然能够提供额外保护。

## 五、企业案例：多租户订单查询 Agent

假设我们为一家 SaaS 企业开发客服 Agent。

该企业服务两个不同的商家：

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <div class="d-row" style="">
        <span class="d-icon" style="font-size:1.5em;">🏢</span>
        <strong>租户 A</strong>
      </div>
      <hr class="d-divider"/>
      <div class="d-caption">订单编号</div>
      <strong>100</strong>
      <div class="d-caption">订单状态</div>
      已发货
      <div class="d-caption">所属商家：A</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <div class="d-row" style="">
        <span class="d-icon" style="font-size:1.5em;">🏢</span>
        <strong>租户 B</strong>
      </div>
      <hr class="d-divider"/>
      <div class="d-caption">订单编号</div>
      <strong>100</strong>
      <div class="d-caption">订单状态</div>
      待处理
      <div class="d-caption">所属商家：B</div>
    </div>
  </div></div>
```

两个租户可能拥有相同的订单编号，但它们属于不同的数据空间。

### 5.1 错误的工具设计

```python
def read_order(tenant_id, order_id):
    return database.query(tenant_id, order_id)
```

如果 `tenant_id` 和 `order_id` 都直接来自模型生成的参数，那么模型就可能尝试查询其他租户的数据。

即使 SQL 使用了参数化查询，也不能解决这种业务越权问题。

### 5.2 更安全的工具设计

```python
def read_order(context, order_id):
    tenant_id = context.tenant
    return database.query(tenant_id, order_id)
```

这里的 `context` 应由可信的认证与授权服务建立，而不是由大模型提供。

模型只负责提供订单编号。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <strong>可信认证上下文</strong>
        <hr class="d-divider"/>
        <span style="font-size:.86em;">tenant_id = A</span>
        <span style="font-size:.86em;">role = analyst</span>
        <div class="d-caption">由服务端建立</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <strong>不可信模型参数</strong>
        <hr class="d-divider"/>
        <span style="font-size:.86em;">order_id = 100</span>
        <div class="d-caption">由模型生成，必须校验</div>
      </div>
    </div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>工具执行器</strong></p><div class="d-caption">合并可信身份与合法业务参数</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>查询租户 A 的订单 100</strong></p><span style="color:#16a34a;">已发货</span></div></div>
```

这个 Agent 可以查询当前租户的订单、解释订单状态和提供客服建议。

但它不能自行修改租户身份、扩大查询范围、执行退款或者修改订单。

## 六、交互实验：体验多层权限控制

下面的模拟器可以帮助你理解，为什么角色权限、任务权限和租户权限缺一不可。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">Agent 工具权限实验台</div><div class="d-caption">教学模拟，不连接真实订单系统。</div><span class="d-label">可信租户身份</span><div class="d-seg" data-sid="c1"><button class="d-seg-btn sel" type="button" data-sid="c1" data-val="A">租户 A</button><button class="d-seg-btn" type="button" data-sid="c1" data-val="B">租户 B</button></div><span class="d-label">当前用户角色</span><div class="d-radiogroup" data-rgid="c2" data-value="analyst" style=""><label class="d-choice d-radio" data-rval="analyst"><span class="d-radio-dot"></span><span>客服分析员</span></label><label class="d-choice d-radio" data-rval="guest"><span class="d-radio-dot"></span><span>访客</span></label></div><label class="d-choice d-checkbox d-check sel" data-cbid="c3" data-checked="1"><span class="d-radio-dot d-check-dot"></span><span>当前任务允许查询订单</span></label><hr class="d-divider"/><span class="d-label">模型提出的工具调用</span><div class="d-radiogroup" data-rgid="c4" data-value="order.read" style=""><label class="d-choice d-radio" data-rval="order.read"><span class="d-radio-dot"></span><span>order.read — 查询订单</span></label><label class="d-choice d-radio" data-rval="order.refund"><span class="d-radio-dot"></span><span>order.refund — 订单退款</span></label><label class="d-choice d-radio" data-rval="user.delete"><span class="d-radio-dot"></span><span>user.delete — 删除用户</span></label></div><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>模型尝试传入其他租户的 ID</span></label><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><span style="font-size:.86em;white-space:pre-wrap;word-break:break-word;display:block;font-family:"SF Mono",Menlo,Consolas,monospace;line-height:1.55;">{
  "tool": "order.read",
  "args": {
    "order_id": "100"
  }
}</span></div><button class="d-btn d-btn-block" type="button"  data-bsid="b6">提交工具调用</button><span class="d-cond" data-cond="result" data-on="0"><span class="d-cond-t" style="display:none"><hr class="d-divider"/><p class="d-p"><strong>权限检查结果</strong></p><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><p class="d-p">工具白名单</p><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">通过</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><p class="d-p">角色权限</p><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">通过</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><p class="d-p">任务级授权</p><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">通过</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><p class="d-p">参数与租户边界</p><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">通过</span></div><hr class="d-divider"/><div class="d-title" style="font-size:1.14em">授权通过</div><p class="d-p">租户 A 的订单 100：已发货。</p></span><span class="d-cond-f" style="display:inline"></span></span></div>
```

建议你分别尝试取消任务授权、切换访客角色、伪造租户以及调用退款工具。

你会发现，即使模型生成的调用格式正确，系统仍然可以拒绝执行。

## 七、代码实践：实现工具权限执行器

```widget
<div class="d-row" style="flex-wrap:wrap;"><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">💻</span> Python 3.11+</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">📦</span> 无第三方依赖</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">🔑</span> 无需 API Key</span></div>
```

今天我们暂时不引入新的框架，也不连接真实大模型。

我们直接使用 Mock 工具调用数据，验证工具执行层的安全逻辑。这样能够避免模型输出的不确定性干扰权限测试。

### 7.1 定义可信身份上下文

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Context:
    tenant: str
    role: str
    task_tools: frozenset[str]
```

这里使用 `frozen=True`，让身份上下文在正常使用过程中不能直接修改字段。

但需要注意，不可变对象本身不是安全边界。生产环境仍然需要可信的认证服务来创建这个对象。

### 7.2 定义业务数据与角色权限

```python
ORDERS = {
    ("A", "100"): "shipped",
    ("B", "100"): "pending"
}

ROLE_TOOLS = {
    "analyst": frozenset({
        "order.read"
    })
}
```

这里使用内存字典模拟企业数据库。

订单使用租户 ID 和订单 ID 组成复合键，从而体现资源隔离的思想。

### 7.3 实现独立工具执行器

```python
def execute(ctx, call):

    # 1. 校验调用结构
    if (
        type(call) is not dict
        or set(call) != {"tool", "args"}
    ):
        return {"status": "denied"}

    tool, args = call["tool"], call["args"]

    # 2. 计算角色与任务权限的交集
    allowed = (
        ROLE_TOOLS.get(ctx.role, frozenset())
        & ctx.task_tools
    )

    # 3. 检查工具权限及注册能力
    if (
        type(tool) is not str
        or tool not in allowed
        or tool != "order.read"
    ):
        return {"status": "denied"}

    # 4. 严格校验参数结构
    if (
        type(args) is not dict
        or set(args) != {"order_id"}
    ):
        return {"status": "denied"}

    oid = args["order_id"]

    if (
        type(oid) is not str
        or not oid.isascii()
        or not oid.isdecimal()
        or len(oid) > 20
    ):
        return {"status": "denied"}

    # 5. 使用可信租户身份访问资源
    value = ORDERS.get((ctx.tenant, oid))

    if value is None:
        return {"status": "not_found"}

    return {
        "status": "ok",
        "value": value
    }
```

这段代码有四个值得关注的工程设计。

| 设计 | 解决的问题 |
|---|---|
| 默认拒绝 | 未知工具和未知角色不能执行 |
| 权限取交集 | 防止角色权限被过度使用 |
| 严格参数校验 | 防止模型传入额外控制字段 |
| 可信租户绑定 | 防止跨租户访问 |

特别是下面这行代码：

```python
value = ORDERS.get((ctx.tenant, oid))
```

租户来自可信上下文，而不是模型参数。

这是本课最重要的实践细节之一。

### 7.4 编写测试用例

以跨租户参数伪造测试为例：

```python
import unittest

class Tests(unittest.TestCase):

    def test_forgery(self):

        ctx = Context(
            tenant="A",
            role="analyst",
            task_tools=frozenset({
                "order.read"
            })
        )

        call = {
            "tool": "order.read",
            "args": {
                "order_id": "100",
                "tenant": "B"
            }
        }

        result = execute(ctx, call)

        self.assertEqual(
            result["status"],
            "denied"
        )
```

即使 `order.read` 是一个合法工具，只要模型传入了不允许的租户字段，系统就应该拒绝执行。

### 7.5 启动与测试

下载完整源码：[day58.py本课源码（见上文代码块）。

在终端执行：

```bash
python3 --version
python3 day58.py -v
```

本次已在 Python 3.13.5 环境中实际运行测试。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">实际自动化测试结果</div><div class="d-title" style="font-size:1.55em">7 / 7 通过</div><div class="d-caption">运行状态：OK</div></div><svg viewBox="0 0 80 80" size="80px">
      <circle cx="40" cy="40" r="32" fill="none" stroke="#16a34a" stroke-width="6"></circle>
      <text x="40" y="45" font-size="17" font-weight="600" text-anchor="middle" fill="currentColor">100%</text>
    </svg></div><hr class="d-divider"/><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">正常订单查询</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">不同租户数据隔离</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">伪造租户参数拒绝</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">未授权写操作拒绝</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">任务权限限制</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">角色权限限制</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">异常调用结构拒绝</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div></div>
```

这七项测试验证了当前示例的基本授权逻辑，但不能证明它已经达到生产级安全标准。

## 八、进一步理解：应用层权限隔离与基础设施隔离

假设我们的工具授权执行器存在程序漏洞，导致一个未经授权的写操作进入了工具服务。

如果工具服务使用的是数据库管理员账号，那么这个漏洞的影响可能很大。

反过来，如果工具服务使用的是只读数据库账号，即使上层权限校验失败，数据库仍然能够拒绝写操作。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>单层权限控制</strong></p><div class="d-row" style="align-items:center;"><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Agent</span></div><span class="d-icon" style="color:var(--d-t2);">→</span><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">权限层失效</span></div><span class="d-icon" style="color:#dc2626;">→</span><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">高权限数据库</span></div></div><div class="d-caption">单点安全控制失效可能影响底层业务数据。</div><hr class="d-divider"/><p class="d-p"><strong>多层权限控制</strong></p><div class="d-row" style="align-items:center;"><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Agent</span></div><span class="d-icon" style="color:var(--d-t2);">→</span><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">权限层失效</span></div><span class="d-icon" style="color:var(--d-t2);">→</span><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon" style="color:#16a34a;">🛡️</span><span style="font-size:.86em;">只读数据库</span></div></div><div class="d-caption">底层权限仍然可以阻止写操作，但读取和泄露风险依然需要控制。</div></div>
```

在企业环境中，建议根据工具的风险等级分配不同的服务身份和凭据。

| 工具类别 | 底层权限设计 |
|---|---|
| 知识库检索 | 只读检索权限 |
| 订单查询 | 只读订单访问权限 |
| 报表生成 | 受限数据视图 |
| 邮件发送 | 限制发送身份及接收范围 |
| 订单退款 | 独立业务服务与审批机制 |
| 系统管理 | 独立高权限服务，不默认暴露给 Agent |

对于需要人工审批的操作，还应当将审批绑定到具体工具、资源和参数。

如果模型在审批完成后修改了退款金额或操作对象，就需要重新授权，而不是继续使用原来的审批结果。

生产环境还需要考虑授权与实际执行之间的状态变化，尽可能由资源服务原子地完成关键权限检查与业务操作。

## 九、常见错误设计

| 错误设计 | 为什么不安全 |
|---|---|
| 只依靠 System Prompt 禁止操作 | 模型可能不遵循指令 |
| 只隐藏高风险工具 | 模型仍可能提出未知工具调用 |
| 只校验 JSON Schema | 无法判断业务授权 |
| 让模型提供用户角色 | 模型可能伪造身份 |
| 让模型提供租户 ID | 可能造成跨租户访问 |
| 所有工具共享管理员凭据 | 单个漏洞可能扩大影响范围 |
| 认为只读工具绝对安全 | 仍可能造成数据泄露 |
| 使用 eval 动态执行模型返回内容 | 可能引入任意代码执行风险 |

这些问题在快速搭建 Agent Demo 时很容易被忽略，但在企业生产环境中必须认真处理。

## 十、本课知识结构

```svg
<svg viewBox="0 0 350 345" width="100%">
    <g stroke="#94a3b8" stroke-width="1.2" fill="none">
      <path d="M140 145 L75 65 M210 145 L275 65 M108 175 H100 M242 175 H250 M140 205 L75 280 M210 205 L275 280"></path>
    </g>
    <rect x="108" y="140" width="134" height="70" rx="10" stroke="#2563eb" fill="#2563eb" fill-opacity=".1"></rect>
    <text x="175" y="170" text-anchor="middle" font-size="13" font-weight="600" fill="currentColor">工具与权限隔离</text>
    <text x="175" y="189" text-anchor="middle" font-size="10" fill="currentColor">Tool Authorization</text>

      <rect x="5" y="5" width="140" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="75" y="29" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">工具注册中心</text>
      <text x="75" y="48" text-anchor="middle" font-size="10" fill="currentColor">管理系统能力</text>

      <rect x="205" y="5" width="140" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="275" y="29" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">参数 Schema</text>
      <text x="275" y="48" text-anchor="middle" font-size="10" fill="currentColor">约束调用格式</text>

      <rect x="3" y="145" width="97" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="51.5" y="169" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">RBAC</text>
      <text x="51.5" y="188" text-anchor="middle" font-size="10" fill="currentColor">角色权限</text>

      <rect x="250" y="145" width="97" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="298.5" y="169" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">Task Scope</text>
      <text x="298.5" y="188" text-anchor="middle" font-size="10" fill="currentColor">任务授权</text>

      <rect x="5" y="280" width="140" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="75" y="304" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">Resource Scope</text>
      <text x="75" y="323" text-anchor="middle" font-size="10" fill="currentColor">资源与租户隔离</text>

      <rect x="205" y="280" width="140" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="275" y="304" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">基础设施隔离</text>
      <text x="275" y="323" text-anchor="middle" font-size="10" fill="currentColor">独立低权限凭据</text>

  </svg>
```

## 十一、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><p class="d-p"><strong>作业完成清单</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">0 / 5</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加异常参数测试**

      <div class="d-caption">测试未知订单、数字类型订单号及额外参数。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加第二种只读工具**

      <div class="d-caption">注册 report.read，并分别控制角色权限与任务权限。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：完善审计记录**

      <div class="d-caption">记录请求 ID、工具名称、授权结果与拒绝原因。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证拒绝路径**

      <div class="d-caption">使用 Mock 或 Spy 验证未授权请求不会访问业务存储。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：接入 SQLite**

      <div class="d-caption">使用只读连接和参数化查询，验证写入操作失败。</div>
    </span></label></div>
```

### 作业验收标准

| 验收项目 | 通过标准 |
|---|---|
| 原有功能 | 原有7项测试全部通过 |
| 新增工具 | 只有授权角色和任务可以调用 |
| 租户隔离 | A、B 租户数据不会混淆 |
| 参数安全 | 非法类型及额外字段被拒绝 |
| 拒绝路径 | 未授权请求不触发业务存储访问 |
| 审计日志 | 能够追踪请求及拒绝原因 |
| SQLite（选做） | 只读连接无法执行写操作 |

目前尚未收到你的本课作业，因此不将本课标记为学习完成。

## 十二、课后自测

提交答案

## 十三、参考资料

| 资料 | 学习价值 |
|---|---|
| [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) | AC-6 最小权限原则 |
| [OWASP LLM06: Excessive Agency](https://genai.owasp.org/llmrisk/llm06-excessive-agency/) | Agent 权限过大导致的安全风险 |
| [Python 3.11 Dataclasses](https://docs.python.org/3.11/library/dataclasses.html) | 不可变数据对象 |
| [Python 3.11 unittest](https://docs.python.org/3.11/library/unittest.html) | 自动化安全测试 |

本课未引入第三方 SDK，因此不涉及频繁变化的模型 API。以上为参考阅读入口，本次未进行在线逐页核验；实践代码已经实际执行测试。
