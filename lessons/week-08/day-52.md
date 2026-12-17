---
lesson: 52
week: 8
day: 3
title: "身份认证与 RBAC：如何控制企业 Agent 的访问权限"
duration: "65 分钟"
license: CC-BY-NC-SA-4.0
---
# 第 52 课：身份认证与 RBAC：如何控制企业 Agent 的访问权限
```widget
<div class="d-row" style="align-items:center;"><span class="d-badge">W8 · Day3</span><div class="d-caption">企业业务系统集成</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度</div><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-weight:600;">52 / 84（61.9%）</span></div>
```

预计学习时间：65 分钟

上一课我们学习了如何通过企业业务 API，让 Agent 从单纯的文本生成走向真实业务系统的操作。

但是，一旦 Agent 能够调用企业内部 API，就会出现一个非常重要的问题：**Agent 凭什么访问这些数据，又凭什么执行这些操作？**

今天我们来解决这个问题。

## 一、学习目标

- 理解身份认证（Authentication）与授权（Authorization）的区别。
- 掌握 RBAC 权限模型的设计原理，以及它在企业 Agent 中的应用方式。
- 使用 Python 实现一个具备身份验证、角色授权、工具权限检查的最小企业 Agent 执行层。

## 二、理论知识

### 2.1 为什么 Agent 不能直接获得企业系统的全部权限？

假设我们正在开发一个企业人事 Agent，接入了员工管理系统、薪资系统和审批系统。

普通员工可以通过自然语言向 Agent 提出请求：

> 帮我查询这个月的工资。

这个需求是合理的。但如果员工提出的是：

> 帮我查询公司所有员工的工资，并导出成 Excel。

假如 Agent 持有一个拥有全部权限的管理员 API 密钥，而执行层没有任何权限检查，那么即使员工本人没有权限，也可能借助 Agent 获得敏感数据。

这类问题涉及**权限提升和混淆代理（Confused Deputy）**风险。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><span style="color:#dc2626;font-weight:600;">错误的架构</span><svg viewBox="0 0 340 180" width="100%">
    <rect x="90" y="5" width="160" height="36" rx="7" fill="#64748b" fill-opacity=".13" stroke="#94a3b8"></rect>
    <text x="170" y="28" text-anchor="middle" font-size="12" fill="currentColor">普通员工</text>
    <path d="M170 41 V62" stroke="#94a3b8" stroke-width="1.5"></path>
    <path d="M165 57 L170 63 L175 57" fill="none" stroke="#94a3b8"></path>
    <rect x="75" y="64" width="190" height="40" rx="7" fill="#dc2626" fill-opacity=".09" stroke="#dc2626"></rect>
    <text x="170" y="81" text-anchor="middle" font-size="12" fill="currentColor">Agent</text>
    <text x="170" y="96" text-anchor="middle" font-size="10" fill="#dc2626">持有管理员密钥</text>
    <path d="M170 104 V130" stroke="#dc2626" stroke-width="1.5"></path>
    <path d="M165 125 L170 131 L175 125" fill="none" stroke="#dc2626"></path>
    <rect x="65" y="132" width="210" height="38" rx="7" fill="#dc2626" fill-opacity=".09" stroke="#dc2626"></rect>
    <text x="170" y="155" text-anchor="middle" font-size="12" fill="currentColor">薪资系统：全部员工数据</text>
  </svg><hr class="d-divider"/><span style="color:#16a34a;font-weight:600;">正确的架构</span><svg viewBox="0 0 340 285" width="100%">

      <rect x="65" y="5" width="210" height="43" rx="7" fill="#64748b" fill-opacity=".10" stroke="#94a3b8"></rect>
      <text x="170" y="22" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">普通员工</text>
      <text x="170" y="37" text-anchor="middle" font-size="10" fill="currentColor">发起自然语言请求</text>

        <path d="M170 48 V58" stroke="#94a3b8" fill="none"></path>

      <rect x="65" y="60" width="210" height="43" rx="7" fill="#64748b" fill-opacity=".10" stroke="#94a3b8"></rect>
      <text x="170" y="77" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">身份认证</text>
      <text x="170" y="92" text-anchor="middle" font-size="10" fill="currentColor">确定当前用户是谁</text>

        <path d="M170 103 V113" stroke="#94a3b8" fill="none"></path>

      <rect x="65" y="115" width="210" height="43" rx="7" fill="#64748b" fill-opacity=".10" stroke="#94a3b8"></rect>
      <text x="170" y="132" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">Agent / LLM</text>
      <text x="170" y="147" text-anchor="middle" font-size="10" fill="currentColor">生成工具调用意图</text>

        <path d="M170 158 V168" stroke="#94a3b8" fill="none"></path>

      <rect x="65" y="170" width="210" height="43" rx="7" fill="#16a34a" fill-opacity=".10" stroke="#16a34a"></rect>
      <text x="170" y="187" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">权限执行层</text>
      <text x="170" y="202" text-anchor="middle" font-size="10" fill="currentColor">检查角色、权限、数据范围</text>

        <path d="M170 213 V233" stroke="#94a3b8" fill="none"></path>

      <rect x="65" y="235" width="210" height="43" rx="7" fill="#64748b" fill-opacity=".10" stroke="#94a3b8"></rect>
      <text x="170" y="252" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">企业业务 API</text>
      <text x="170" y="267" text-anchor="middle" font-size="10" fill="currentColor">仅返回授权范围内的数据</text>

    <path d="M275 191 H310 V219" stroke="#dc2626" fill="none" stroke-dasharray="4 3"></path>
    <text x="307" y="230" font-size="10" text-anchor="middle" fill="#dc2626">拒绝越权</text>
  </svg></div>
```

企业 Agent 必须遵守一个基本原则：**模型负责理解任务和提出操作建议，确定性的程序负责判断该操作是否被允许。**

### 2.2 身份认证与授权有什么区别？

这两个概念经常被混淆，但在系统设计中，它们解决的是完全不同的问题。

| 对比项 | Authentication | Authorization |
|---|---|---|
| 中文名称 | 身份认证 | 授权 |
| 核心问题 | 你是谁？ | 你能做什么？ |
| 常见技术 | JWT、OIDC、Session | RBAC、ABAC、ACL |
| 执行顺序 | 先执行 | 后执行 |
| HTTP 失败状态 | 通常为 401 | 通常为 403 |

例如，张三使用企业账号成功登录系统，这属于身份认证。系统判断张三是否有权审批报销单，这属于授权。

需要特别注意的是，JWT 是一种令牌格式，OAuth 2.0 是授权框架，而 OpenID Connect（OIDC）是在 OAuth 2.0 基础上提供身份认证能力的协议。它们并不是同一种技术。

### 2.3 什么是 RBAC？

RBAC 的全称是 Role-Based Access Control，即基于角色的访问控制。

假设一家企业有 1000 名员工、50 个业务接口。如果逐个为员工配置接口权限，权限管理将变得非常复杂。

RBAC 在用户和权限之间引入了角色这一层。

```svg
<svg viewBox="0 0 350 255" width="100%">
    <text x="49" y="20" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">用户 User</text>
    <text x="166" y="20" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">角色 Role</text>
    <text x="291" y="20" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">权限 Permission</text>

      <path d="M90 65 L120 65" stroke="#94a3b8" stroke-width="1.3" fill="none"></path>

      <path d="M90 125 L120 65" stroke="#94a3b8" stroke-width="1.3" fill="none"></path>

      <path d="M90 185 L120 125" stroke="#94a3b8" stroke-width="1.3" fill="none"></path>

      <path d="M90 185 L120 185" stroke="#94a3b8" stroke-width="1.3" fill="none"></path>

      <path d="M212 65 L240 45" stroke="#94a3b8" stroke-width="1.3" fill="none"></path>

      <path d="M212 65 L240 95" stroke="#94a3b8" stroke-width="1.3" fill="none"></path>

      <path d="M212 125 L240 145" stroke="#94a3b8" stroke-width="1.3" fill="none"></path>

      <path d="M212 185 L240 45" stroke="#94a3b8" stroke-width="1.3" fill="none"></path>

      <path d="M212 185 L240 95" stroke="#94a3b8" stroke-width="1.3" fill="none"></path>

      <path d="M212 185 L240 195" stroke="#94a3b8" stroke-width="1.3" fill="none"></path>

      <rect x="8" y="46" width="82" height="38" rx="6" fill="#64748b" fill-opacity=".12" stroke="#94a3b8"></rect>
      <text x="49" y="70" text-anchor="middle" font-size="12" fill="currentColor">张三</text>

      <rect x="8" y="106" width="82" height="38" rx="6" fill="#64748b" fill-opacity=".12" stroke="#94a3b8"></rect>
      <text x="49" y="130" text-anchor="middle" font-size="12" fill="currentColor">李四</text>

      <rect x="8" y="166" width="82" height="38" rx="6" fill="#64748b" fill-opacity=".12" stroke="#94a3b8"></rect>
      <text x="49" y="190" text-anchor="middle" font-size="12" fill="currentColor">王五</text>

      <rect x="120" y="46" width="92" height="38" rx="6" fill="#2563eb" fill-opacity=".10" stroke="#3b82f6"></rect>
      <text x="166" y="70" text-anchor="middle" font-size="12" fill="currentColor">普通员工</text>

      <rect x="120" y="106" width="92" height="38" rx="6" fill="#2563eb" fill-opacity=".10" stroke="#3b82f6"></rect>
      <text x="166" y="130" text-anchor="middle" font-size="12" fill="currentColor">人事专员</text>

      <rect x="120" y="166" width="92" height="38" rx="6" fill="#2563eb" fill-opacity=".10" stroke="#3b82f6"></rect>
      <text x="166" y="190" text-anchor="middle" font-size="12" fill="currentColor">财务人员</text>

      <rect x="240" y="28" width="105" height="34" rx="6" fill="#16a34a" fill-opacity=".10" stroke="#16a34a"></rect>
      <text x="292" y="49" text-anchor="middle" font-size="11" fill="currentColor">个人信息查询</text>

      <rect x="240" y="78" width="105" height="34" rx="6" fill="#16a34a" fill-opacity=".10" stroke="#16a34a"></rect>
      <text x="292" y="99" text-anchor="middle" font-size="11" fill="currentColor">个人薪资查询</text>

      <rect x="240" y="128" width="105" height="34" rx="6" fill="#16a34a" fill-opacity=".10" stroke="#16a34a"></rect>
      <text x="292" y="149" text-anchor="middle" font-size="11" fill="currentColor">员工信息查询</text>

      <rect x="240" y="178" width="105" height="34" rx="6" fill="#16a34a" fill-opacity=".10" stroke="#16a34a"></rect>
      <text x="292" y="199" text-anchor="middle" font-size="11" fill="currentColor">薪资报表查询</text>

    <text x="175" y="244" font-size="11" text-anchor="middle" fill="currentColor">用户 → 角色 → 权限 → 资源操作</text>
  </svg>
```

在数据库设计中，可以将其拆分成五张核心表。

| 数据表 | 职责 |
|---|---|
| users | 用户信息 |
| roles | 角色定义 |
| permissions | 权限定义 |
| user_roles | 用户与角色的关联 |
| role_permissions | 角色与权限的关联 |

用户可以拥有多个角色，角色可以拥有多个权限。这样，当新员工入职时，只需要分配对应角色，而不需要逐一配置业务接口。

### 2.4 RBAC 能解决所有权限问题吗？

不能。RBAC 擅长解决功能级权限，但通常还需要结合资源级授权。

例如，两名员工都拥有 `salary:read:self` 权限，但张三只能查询张三的工资，李四只能查询李四的工资。

这就需要额外检查资源归属。

| 权限类型 | 示例 |
|---|---|
| 功能级权限 | 能否调用薪资查询工具 |
| 资源级权限 | 能否查询指定员工的薪资 |
| 字段级权限 | 能否查看银行卡号等敏感字段 |
| 条件级权限 | 是否需要审批、是否满足金额限制 |

因此，真实企业 Agent 的权限系统往往是 RBAC 与资源归属检查、业务规则或 ABAC（基于属性的访问控制）相结合。

### 2.5 Agent 的权限应该如何传递？

企业 Agent 通常涉及三类身份。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><span class="d-icon" style="color:var(--d-t2);">👤</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>用户身份（User Identity）</strong></p><span style="font-size:.86em;">代表发起任务的真实用户，决定该用户允许访问哪些业务资源。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><span class="d-icon" style="color:var(--d-t2);">🤖</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Agent 服务身份（Service Identity）</strong></p><span style="font-size:.86em;">代表 Agent 后端服务，用于服务间认证及限制 Agent 自身的能力。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><span class="d-icon" style="color:var(--d-t2);">🔑</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>委托授权（Delegated Authorization）</strong></p><span style="font-size:.86em;">在受控范围内代表用户执行操作，而不是直接继承服务账号的全部权限。</span></div></div></div>
```

对于代表用户执行的普通任务，可以将有效权限理解为：

$$
P_{\text{effective}} =
P_{\text{user}}\cap P_{\text{agent}}\cap P_{\text{policy}}
$$

即用户权限、Agent 自身权限以及业务策略允许范围的交集。这是一个保守的权限设计模型，而不是所有授权协议的统一实现公式。

特别重要的是，用户身份、角色和授权上下文应由可信的服务端生成，不能由大模型自行填写。

## 三、企业实战案例：人事薪资助手

假设我们要开发一个企业内部薪资查询 Agent。

### 3.1 权限矩阵

| 操作 | 普通员工 | 人事专员 | 财务人员 |
|---|---|---|---|
| 查询个人工资 | ✓ | ✓ | ✓ |
| 查询其他员工工资 | — | — | ✓ |
| 查询员工基本信息 | 仅本人 | ✓ | — |
| 查询薪资汇总报表 | — | — | ✓ |
| 修改员工工资 | — | — | — |

本期 Agent 只提供只读能力，不提供薪资修改工具。

### 3.2 请求执行流程

```svg
<svg viewBox="0 0 340 340" width="100%">

      <rect x="65" y="5" width="210" height="31" rx="6" fill="#64748b" fill-opacity=".09" stroke="#94a3b8"></rect>
      <text x="170" y="25" font-size="12" text-anchor="middle" fill="currentColor">用户请求查询工资</text>

        <path d="M170 36 V49" stroke="#94a3b8"></path>

      <rect x="65" y="50" width="210" height="31" rx="6" fill="#64748b" fill-opacity=".09" stroke="#94a3b8"></rect>
      <text x="170" y="70" font-size="12" text-anchor="middle" fill="currentColor">服务端认证用户身份</text>

        <path d="M170 81 V94" stroke="#94a3b8"></path>

      <rect x="65" y="95" width="210" height="31" rx="6" fill="#64748b" fill-opacity=".09" stroke="#94a3b8"></rect>
      <text x="170" y="115" font-size="12" text-anchor="middle" fill="currentColor">LLM 生成工具调用参数</text>

        <path d="M170 126 V139" stroke="#94a3b8"></path>

      <rect x="65" y="140" width="210" height="31" rx="6" fill="#2563eb" fill-opacity=".09" stroke="#3b82f6"></rect>
      <text x="170" y="160" font-size="12" text-anchor="middle" fill="currentColor">检查工具权限</text>

        <path d="M170 171 V184" stroke="#94a3b8"></path>

      <rect x="65" y="185" width="210" height="31" rx="6" fill="#2563eb" fill-opacity=".09" stroke="#3b82f6"></rect>
      <text x="170" y="205" font-size="12" text-anchor="middle" fill="currentColor">检查目标员工的数据归属</text>

    <path d="M170 216 V232 H82 V250 M170 232 H258 V250" stroke="#94a3b8" fill="none"></path>
    <text x="90" y="243" font-size="10" fill="#16a34a">通过</text>
    <text x="263" y="243" font-size="10" fill="#dc2626">拒绝</text>
    <rect x="8" y="251" width="148" height="35" rx="6" fill="#16a34a" fill-opacity=".1" stroke="#16a34a"></rect>
    <rect x="184" y="251" width="148" height="35" rx="6" fill="#dc2626" fill-opacity=".1" stroke="#dc2626"></rect>
    <text x="82" y="273" font-size="12" text-anchor="middle" fill="currentColor">调用只读业务接口</text>
    <text x="258" y="273" font-size="12" text-anchor="middle" fill="currentColor">403 Forbidden</text>
    <path d="M82 286 V299 H170 V309 M258 286 V299 H170" stroke="#94a3b8" fill="none"></path>
    <rect x="85" y="310" width="170" height="26" rx="6" fill="#64748b" fill-opacity=".1" stroke="#94a3b8"></rect>
    <text x="170" y="327" text-anchor="middle" font-size="11" fill="currentColor">记录安全审计事件</text>
  </svg>
```

### 3.3 交互实验：模拟不同角色的权限

下面是一个教学用的权限模拟器。你可以切换角色和查询目标，观察同一个 Agent 为什么会返回不同结果。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">Agent 权限控制实验室</div><span class="d-label">当前用户角色</span><div class="d-radiogroup" data-rgid="c1" data-value="employee" style="display:flex;flex-direction:row;gap:8px;flex-wrap:wrap;"><label class="d-choice d-radio" data-rval="employee"><span class="d-radio-dot"></span><span>普通员工</span></label><label class="d-choice d-radio" data-rval="hr"><span class="d-radio-dot"></span><span>人事专员</span></label><label class="d-choice d-radio" data-rval="finance"><span class="d-radio-dot"></span><span>财务人员</span></label></div><span class="d-label">操作类型</span><div class="d-seg" data-sid="c2"><button class="d-seg-btn sel" type="button" data-sid="c2" data-val="read">查询工资</button><button class="d-seg-btn" type="button" data-sid="c2" data-val="write">修改工资</button></div><span class="d-label">目标资源</span><div class="d-radiogroup" data-rgid="c3" data-value="self" style=""><label class="d-choice d-radio" data-rval="self"><span class="d-radio-dot"></span><span>当前用户的工资</span></label><label class="d-choice d-radio" data-rval="other"><span class="d-radio-dot"></span><span>其他员工的工资</span></label><label class="d-choice d-radio" data-rval="all"><span class="d-radio-dot"></span><span>全部员工的工资</span></label></div><hr class="d-divider"/><div class="d-row" style=""><span style="color:var(--d-t2);font-size:.86em;">身份认证</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;">通过</span></div><div class="d-row" style=""><span style="color:var(--d-t2);font-size:.86em;">操作授权</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;">通过</span></div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.28em">200 OK</div><span style="font-size:.86em;">允许调用对应的只读业务接口。</span></div><div class="d-caption">教学模拟，不连接真实企业系统。</div></div>
```

注意，即使财务人员拥有查询全部薪资的权限，也不意味着他可以通过当前 Agent 修改工资，因为 Agent 本身没有被授予写入能力。

## 四、代码实践：实现 Agent 权限执行层

预计用时：25 分钟。

本节课先使用 Python 标准库实现权限控制核心逻辑，避免将学习重点分散到 Web 框架和身份认证中间件上。

```widget
<div class="d-row" style="flex-wrap:wrap;"><span class="d-badge">Python 3.11+</span><span class="d-badge">零第三方依赖</span><span class="d-badge">无需 API Key</span></div>
```

### 4.1 项目结构

```text
agent-rbac/
├── auth.py
├── agent.py
└── test_agent.py
```

### 4.2 实现身份认证与权限判断

文件：`auth.py`

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Principal:
    user_id: str
    roles: tuple[str, ...]

# 模拟身份认证服务

# 生产环境不可使用这种固定令牌
MOCK_SESSIONS = {
    "employee-token": Principal(
        "u001", ("employee",)
    ),
    "finance-token": Principal(
        "u002", ("finance",)
    ),
    "hr-token": Principal(
        "u003", ("hr",)
    ),
}

ROLE_PERMISSIONS = {
    "employee": {"salary:read:self"},
    "hr": {"salary:read:self"},
    "finance": {
        "salary:read:self",
        "salary:read:any",
    },
}

def authenticate(token: str) -> Principal:
    principal = MOCK_SESSIONS.get(token)

    if principal is None:
        raise PermissionError("401 Unauthorized")

    return principal

def get_permissions(
    principal: Principal
) -> set[str]:
    permissions = set()

    for role in principal.roles:
        permissions.update(
            ROLE_PERMISSIONS.get(role, set())
        )

    return permissions

def authorize_salary_read(
    principal: Principal,
    target_user_id: str,
) -> None:
    permissions = get_permissions(principal)

    if "salary:read:any" in permissions:
        return

    if (
        "salary:read:self" in permissions
        and principal.user_id == target_user_id
    ):
        return

    raise PermissionError("403 Forbidden")
```

这里有三个值得注意的设计。

`Principal` 表示已经认证的用户身份，并使用不可变数据类降低意外修改身份上下文的风险。角色来自服务端的会话记录，而不是用户提交的自然语言。

`get_permissions()` 将多个角色的权限进行合并。

`authorize_salary_read()` 不仅检查角色权限，还检查目标数据是否属于当前用户。

### 4.3 实现 Agent 工具执行层

文件：`agent.py`

```python
from auth import (
    authenticate,
    authorize_salary_read,
)

SALARIES = {
    "u001": 15000,
    "u002": 22000,
    "u003": 18000,
}

ALLOWED_TOOLS = {
    "query_salary",
}

def execute_tool(
    token: str,
    tool_name: str,
    arguments: dict,
) -> dict:
    principal = authenticate(token)

    if tool_name not in ALLOWED_TOOLS:
        raise PermissionError("403 Forbidden")

    if tool_name == "query_salary":
        if set(arguments) != {"user_id"}:
            raise ValueError("Invalid arguments")

        target = arguments["user_id"]

        if not isinstance(target, str):
            raise ValueError("Invalid user_id")

        authorize_salary_read(
            principal,
            target,
        )

        if target not in SALARIES:
            raise LookupError("404 Not Found")

        return {
            "user_id": target,
            "salary": SALARIES[target],
        }

    raise PermissionError("403 Forbidden")

if __name__ == "__main__":
    result = execute_tool(
        token="employee-token",
        tool_name="query_salary",
        arguments={"user_id": "u001"},
    )

    print(result)
```

在真实 Agent 中，`tool_name` 和 `arguments` 可以来自大模型的 Tool Calling 输出。但是 `token` 必须来自可信的应用层认证上下文，不能来自大模型。

### 4.4 编写自动化测试

文件：`test_agent.py`

```python
import unittest
from agent import execute_tool

class TestAgentRBAC(unittest.TestCase):

    def test_read_own_salary(self):
        result = execute_tool(
            "employee-token",
            "query_salary",
            {"user_id": "u001"},
        )
        self.assertEqual(
            result["salary"], 15000
        )

    def test_employee_cannot_read_others(self):
        with self.assertRaisesRegex(
            PermissionError, "403"
        ):
            execute_tool(
                "employee-token",
                "query_salary",
                {"user_id": "u002"},
            )

    def test_finance_can_read_others(self):
        result = execute_tool(
            "finance-token",
            "query_salary",
            {"user_id": "u001"},
        )
        self.assertEqual(
            result["salary"], 15000
        )

    def test_write_is_forbidden(self):
        with self.assertRaisesRegex(
            PermissionError, "403"
        ):
            execute_tool(
                "finance-token",
                "update_salary",
                {"user_id": "u001"},
            )

    def test_invalid_token(self):
        with self.assertRaisesRegex(
            PermissionError, "401"
        ):
            execute_tool(
                "invalid-token",
                "query_salary",
                {"user_id": "u001"},
            )

    def test_forged_role(self):
        with self.assertRaises(ValueError):
            execute_tool(
                "employee-token",
                "query_salary",
                {
                    "user_id": "u002",
                    "role": "finance",
                },
            )

if __name__ == "__main__":
    unittest.main()
```

### 4.5 启动与测试

```bash
python3 --version

python3 agent.py

python3 -m unittest -v
```

预期业务输出：

```text
{'user_id': 'u001', 'salary': 15000}
```

预期测试结果：

```text
Ran 6 tests

OK
```

以上是根据代码逻辑给出的预期结果，并非本次实际运行测试的记录。

### 4.6 为什么这套代码还不能直接用于生产？

本节代码只实现了最小权限控制原理。生产环境还需要完善令牌签名验证、令牌过期与撤销、权限数据库、审计日志、租户隔离、下游业务系统的独立授权以及敏感数据保护。

特别是 Mock Session 中的固定令牌，仅供本地教学测试，不能部署到真实企业环境。

## 五、企业 Agent 的权限架构

从软件开发者的角度，可以将权限体系拆分为以下几个层次。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><span style="font-weight:600;">API Gateway / 身份认证层</span><div class="d-caption">OIDC、Token 验证、用户身份解析</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><span style="font-weight:600;">Agent Runtime</span><div class="d-caption">任务理解、模型推理、工具选择</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><span style="font-weight:600;">Policy Enforcement Point（PEP）</span><div class="d-caption">拦截每一次工具执行请求</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><span style="font-weight:600;">Policy Decision Point（PDP）</span><div class="d-caption">RBAC、ABAC、资源归属、业务策略</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><span style="font-weight:600;">Tool Executor</span><div class="d-caption">使用受限凭据执行已授权操作</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><span style="font-weight:600;">Enterprise Business API</span><div class="d-caption">业务系统再次检查权限与数据范围</div></div><hr class="d-divider"/><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">📋</span><span style="font-size:.86em;font-weight:600;">全链路审计与可观测性</span></div></div>
```

PEP 是策略执行点，负责拦截请求并落实授权结果；PDP 是策略决策点，负责根据策略判断是否允许请求。两者是逻辑职责，在小型系统中可以位于同一个服务，在大型企业中可以拆分部署。

一个常见的错误是只在 API Gateway 检查一次权限，后续 Agent 执行任何工具都不再检查。由于 Agent 可以动态生成多个工具调用，因此每一次涉及业务资源的工具执行，都应该经过相应的授权检查。

## 六、今日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">作业完成情况</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/5</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **增加 manager 角色**

      <div class="d-caption">允许查询本人及直属下属工资，但不能查询其他部门员工工资。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **实现资源归属检查**

      <div class="d-caption">新增直属上下级关系数据，不能仅凭 manager 角色放行。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **增加越权测试**

      <div class="d-caption">至少覆盖直属下属、非直属员工、伪造角色和非法令牌四种情况。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：增加审计日志**

      <div class="d-caption">记录 user_id、tool_name、授权结果、时间，不记录具体工资金额。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：持久化权限**

      <div class="d-caption">使用 SQLite 保存用户、角色、权限及关联关系。</div>
    </span></label></div>
```

验收标准如下：

| 验收场景 | 预期结果 |
|---|---|
| 经理查询本人薪资 | 允许 |
| 经理查询直属下属薪资 | 允许 |
| 经理查询非直属员工薪资 | 拒绝 |
| 用户伪造角色 | 拒绝 |
| 非法身份令牌 | 拒绝 |
| 任意角色调用未授权写入工具 | 拒绝 |
| 原有六项测试 | 全部通过 |

目前尚未收到本课作业，因此不标记为已完成。

## 七、课后自测

提交并查看答案

## 八、参考资料

本课主要依据以下公开标准与安全设计资料组织，未涉及需要实时核对版本的第三方 SDK。

| 资料 | 学习重点 |
|---|---|
| [NIST RBAC](https://csrc.nist.gov/projects/role-based-access-control) | RBAC 权限模型 |
| [RFC 6749](https://www.rfc-editor.org/rfc/rfc6749) | OAuth 2.0 授权框架 |
| [RFC 8693](https://www.rfc-editor.org/rfc/rfc8693) | Token Exchange |
| [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html) | 身份认证 |
| [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) | 授权安全实践 |
| [Python 3.11 unittest](https://docs.python.org/3.11/library/unittest.html) | 自动化测试 |

上述资料为参考阅读入口，本次未进行在线逐页核验。

## 九、本课知识总结

```svg
<svg viewBox="0 0 340 240" width="100%">
    <rect x="92" y="94" width="156" height="49" rx="9" fill="#2563eb" fill-opacity=".12" stroke="#3b82f6"></rect>
    <text x="170" y="114" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">企业 Agent</text>
    <text x="170" y="131" font-size="12" text-anchor="middle" fill="currentColor">身份与权限控制</text>

      <path d="M110 52 L140 94" stroke="#94a3b8" stroke-width="1.5" fill="none"></path>
      <rect x="5" y="8" width="116" height="44" rx="7" fill="#64748b" fill-opacity=".09" stroke="#94a3b8"></rect>
      <text x="63" y="25" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">身份认证</text>
      <text x="63" y="41" font-size="10" text-anchor="middle" fill="currentColor">确定用户是谁</text>

      <path d="M230 52 L200 94" stroke="#94a3b8" stroke-width="1.5" fill="none"></path>
      <rect x="219" y="8" width="116" height="44" rx="7" fill="#64748b" fill-opacity=".09" stroke="#94a3b8"></rect>
      <text x="277" y="25" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">RBAC</text>
      <text x="277" y="41" font-size="10" text-anchor="middle" fill="currentColor">角色关联权限</text>

      <path d="M140 143 L110 188" stroke="#94a3b8" stroke-width="1.5" fill="none"></path>
      <rect x="5" y="188" width="116" height="44" rx="7" fill="#64748b" fill-opacity=".09" stroke="#94a3b8"></rect>
      <text x="63" y="205" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">资源授权</text>
      <text x="63" y="221" font-size="10" text-anchor="middle" fill="currentColor">限制数据范围</text>

      <path d="M200 143 L230 188" stroke="#94a3b8" stroke-width="1.5" fill="none"></path>
      <rect x="219" y="188" width="116" height="44" rx="7" fill="#64748b" fill-opacity=".09" stroke="#94a3b8"></rect>
      <text x="277" y="205" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">最小权限</text>
      <text x="277" y="221" font-size="10" text-anchor="middle" fill="currentColor">限制执行能力</text>

  </svg>
```

今天最需要记住的一句话是：**大模型可以决定想调用什么工具，但绝不能由大模型决定自己是否有权调用该工具。**
