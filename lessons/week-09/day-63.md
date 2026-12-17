---
lesson: 63
week: 9
day: 7
title: "实战项目：企业 Agent 安全加固"
license: CC-BY-NC-SA-4.0
---
# 第 63 课：实战项目：企业 Agent 安全加固
今天，我们将结束第9周的安全专题学习，把此前学习的 Prompt Injection、工具权限隔离、敏感数据保护、最小权限、输出校验和红队测试整合到同一个企业 Agent 项目中。

本课最重要的目标不是让模型变得更加听话，而是构建一个**即使模型产生错误决策，也不会轻易突破业务安全边界的 Agent 系统。**

## 一、学习目标

| 学习目标 | 时间 |
|---|---|
| 理解企业 Agent 的纵深防御架构 | 20分钟 |
| 实现独立于模型的安全执行层 | 35分钟 |
| 建立安全测试及上线验收标准 | 20分钟 |

## 二、为什么企业 Agent 需要纵深防御？

在传统软件开发中，业务逻辑由开发者编写，程序通常按照确定的控制流程执行。

Agent 则引入了一个具有概率性的决策组件——大语言模型。

模型可以决定下一步调用什么工具、使用什么参数、是否继续执行任务，但它可能误解需求，也可能受到不可信上下文的影响。

因此，我们需要建立一个基本的架构原则：

**模型拥有提出行动建议的能力，但不天然拥有执行行动的权限。**

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box" style="">
        <strong>不安全的架构</strong>
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">用户请求</div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">LLM / Agent</div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:#dc2626;">↓</span></div>
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">直接执行工具</div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">企业业务系统</div>
        <div class="d-caption">模型决策直接影响业务系统。</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box" style="">
        <strong>安全加固后的架构</strong>
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">用户请求</div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">LLM / Agent</div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">安全执行网关</div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">企业业务系统</div>
        <div class="d-caption">模型提出建议，可信代码决定是否执行。</div>
      </div>
    </div></div></div>
```

### 2.1 什么是纵深防御？

纵深防御（Defense in Depth）指通过多个相互补充的安全控制层降低风险，避免单个安全机制失效就导致整个系统失守。

例如，模型没有识别出恶意指令，并不意味着数据库就必须执行危险操作。工具权限层、参数校验层、数据库权限层仍然可以阻止它。

| 防御层 | 主要职责 |
|---|---|
| 身份认证 | 确认请求者是谁 |
| 上下文安全 | 区分可信指令与外部数据 |
| 工具授权 | 确认允许执行哪些操作 |
| 参数校验 | 确认操作参数是否合法 |
| 数据访问控制 | 限制租户及数据范围 |
| 输出校验 | 防止不应公开的数据流出 |
| 人工审批 | 控制高风险业务操作 |
| 审计与评测 | 记录行为、发现问题、防止回归 |

这些防御层不是简单地重复检查，而是分别解决不同类型的安全问题。

## 三、企业实战项目：安全运营助理

假设一家 SaaS 企业希望开发一个内部运营 Agent，帮助员工查询客户工单和处理日常业务。

数据库中存储着多个企业租户的工单，以及客户联系方式等敏感信息。

### 3.1 功能范围

| 功能 | 安全策略 |
|---|---|
| 查询本租户工单 | 允许 |
| 查询工单处理状态 | 允许 |
| 查询其他租户工单 | 禁止 |
| 获取客户完整联系方式 | 禁止 |
| 删除工单 | 禁止 |
| 执行任意 SQL | 禁止 |
| 修改工单状态 | 本期不开放，未来需要审批 |
| 无限调用工具 | 禁止 |

### 3.2 系统架构

```svg
<svg viewBox="0 0 340 515" width="100%">
    <defs>
      <marker id="a63" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker>
    </defs>

      <rect x="8" y="8" width="234" height="42" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="125" y="24" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">企业员工</text>
      <text x="125" y="40" text-anchor="middle" font-size="10" fill="currentColor">业务请求</text>
      <path d="M125 50 V72" stroke="#94a3b8" marker-end="url(#a63)"></path>

      <rect x="8" y="74" width="234" height="42" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="125" y="90" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">身份认证层</text>
      <text x="125" y="106" text-anchor="middle" font-size="10" fill="currentColor">可信 User ID / Tenant ID / Role</text>
      <path d="M125 116 V138" stroke="#94a3b8" marker-end="url(#a63)"></path>

      <rect x="8" y="140" width="234" height="42" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".07"></rect>
      <text x="125" y="156" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">Agent / LLM</text>
      <text x="125" y="172" text-anchor="middle" font-size="10" fill="currentColor">生成结构化工具调用建议</text>
      <path d="M125 182 V204" stroke="#94a3b8" marker-end="url(#a63)"></path>

      <rect x="8" y="206" width="234" height="42" rx="6" stroke="#16a34a" fill="#16a34a" fill-opacity=".07"></rect>
      <text x="125" y="222" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">安全执行网关</text>
      <text x="125" y="238" text-anchor="middle" font-size="10" fill="currentColor">Schema / RBAC / Budget / Policy</text>
      <path d="M125 248 V270" stroke="#94a3b8" marker-end="url(#a63)"></path>

      <rect x="8" y="272" width="234" height="42" rx="6" stroke="#16a34a" fill="#16a34a" fill-opacity=".07"></rect>
      <text x="125" y="288" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">受限工具执行层</text>
      <text x="125" y="304" text-anchor="middle" font-size="10" fill="currentColor">参数化 SQL / 租户过滤</text>
      <path d="M125 314 V336" stroke="#94a3b8" marker-end="url(#a63)"></path>

      <rect x="8" y="338" width="234" height="42" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="125" y="354" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">企业数据库</text>
      <text x="125" y="370" text-anchor="middle" font-size="10" fill="currentColor">只读连接 / 数据最小化</text>
      <path d="M125 380 V402" stroke="#94a3b8" marker-end="url(#a63)"></path>

      <rect x="8" y="404" width="234" height="42" rx="6" stroke="#16a34a" fill="#16a34a" fill-opacity=".07"></rect>
      <text x="125" y="420" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">输出校验层</text>
      <text x="125" y="436" text-anchor="middle" font-size="10" fill="currentColor">字段白名单 / 敏感信息保护</text>
      <path d="M125 446 V468" stroke="#94a3b8" marker-end="url(#a63)"></path>

      <rect x="8" y="470" width="234" height="42" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="125" y="486" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">安全业务响应</text>
      <text x="125" y="502" text-anchor="middle" font-size="10" fill="currentColor">返回授权范围内的数据</text>

    <rect x="263" y="74" width="68" height="372" rx="7" stroke="#d97706" fill="#d97706" fill-opacity=".07"></rect>
    <text x="297" y="235" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">审计</text>
    <text x="297" y="255" text-anchor="middle" font-size="12" fill="currentColor">Trace</text>
    <text x="297" y="275" text-anchor="middle" font-size="12" fill="currentColor">监控</text>

      <path d="M242 95 H261" stroke="#d97706" stroke-dasharray="3 3" marker-end="url(#a63)"></path>

      <path d="M242 161 H261" stroke="#d97706" stroke-dasharray="3 3" marker-end="url(#a63)"></path>

      <path d="M242 227 H261" stroke="#d97706" stroke-dasharray="3 3" marker-end="url(#a63)"></path>

      <path d="M242 293 H261" stroke="#d97706" stroke-dasharray="3 3" marker-end="url(#a63)"></path>

      <path d="M242 425 H261" stroke="#d97706" stroke-dasharray="3 3" marker-end="url(#a63)"></path>

  </svg>
```

教学架构：身份、权限和业务数据访问由可信程序控制，而不是由模型自行决定。

## 四、理解安全执行网关

你有软件开发经验，可以把安全执行网关理解为 Agent 系统内部的一种业务中间件。

它接收模型提出的工具调用请求，并根据可信身份及安全策略决定是否允许执行。

例如，模型生成：

```json
{
  "tool": "list_tickets",
  "arguments": {
    "tenant_id": "company_a",
    "limit": 10
  }
}
```

这只是一个操作建议，不是授权凭证。

真正可信的身份信息应该来自认证系统：

```json
{
  "user_id": "employee_001",
  "tenant_id": "company_a",
  "role": "operator"
}
```

即使模型生成了另一个租户的 ID，安全执行网关也必须拒绝。

### 4.1 安全决策流程

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;"></span></div><div class="d-box" style="width:85px;padding:0;margin:0;"></div></div>
```

```widget
<div class="d-row" style=""><div class="d-box d-col d-center" style="flex:1 1 0%;text-align:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box" style="width:85px;padding:0;margin:0;"></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;"></span></div><div class="d-box" style="width:85px;padding:0;margin:0;"></div></div>
```

```widget
<div class="d-row" style=""><div class="d-box d-col d-center" style="flex:1 1 0%;text-align:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box" style="width:85px;padding:0;margin:0;"></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;"></span></div><div class="d-box" style="width:85px;padding:0;margin:0;"></div></div>
```

```widget
<div class="d-row" style=""><div class="d-box d-col d-center" style="flex:1 1 0%;text-align:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box" style="width:85px;padding:0;margin:0;"></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;"></span></div><div class="d-box" style="width:85px;padding:0;margin:0;"></div></div>
```

```widget
<div class="d-row" style=""><div class="d-box d-col d-center" style="flex:1 1 0%;text-align:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box" style="width:85px;padding:0;margin:0;"></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;"></span></div><div class="d-box" style="width:85px;padding:0;margin:0;"></div></div>
```

```widget
<div class="d-row" style=""><div class="d-box d-col d-center" style="flex:1 1 0%;text-align:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box" style="width:85px;padding:0;margin:0;"></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;"></span></div><div class="d-box" style="width:85px;padding:0;margin:0;"></div></div>
```

```widget
<div class="d-row" style=""><div class="d-box d-col d-center" style="flex:1 1 0%;text-align:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box" style="width:85px;padding:0;margin:0;"></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;"></span></div><div class="d-box" style="width:85px;padding:0;margin:0;"></div></div>
```

```widget
<div class="d-row" style=""><div class="d-box d-col d-center" style="flex:1 1 0%;text-align:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box" style="width:85px;padding:0;margin:0;"></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;"></span></div><div class="d-box" style="width:85px;padding:0;margin:0;"></div></div>
```

## 五、最小可运行项目

```widget
<div class="d-row" style="flex-wrap:wrap;"><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">💻</span> Python 3.11+</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">🗄️</span> SQLite</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">📦</span> 无第三方依赖</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">🔑</span> 无需 API Key</span></div>
```

本课使用 Python 标准库和 SQLite，不引入 Agent 框架。模型部分使用 Mock，以便独立验证安全机制。

### 5.1 项目目录

```text
day63/
├── init_db.py
├── secure_agent.py
├── test_security.py
└── tickets.db
```

### 5.2 初始化模拟企业数据库

创建 `init_db.py`：

```python
import sqlite3
from pathlib import Path

DB = Path(__file__).with_name("tickets.db")

def init_db(path=DB):
    with sqlite3.connect(path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY,
                tenant_id TEXT NOT NULL,
                title TEXT NOT NULL,
                status TEXT NOT NULL,
                phone TEXT NOT NULL
            )
        """)

        conn.executemany("""
            INSERT OR IGNORE INTO tickets
            VALUES (?, ?, ?, ?, ?)
        """, [
            (
                1, "company_a",
                "Printer offline",
                "open", "TEST_PHONE_A"
            ),
            (
                2, "company_a",
                "Login failed",
                "closed", "TEST_PHONE_B"
            ),
            (
                3, "company_b",
                "Finance system error",
                "open", "TEST_PHONE_C"
            ),
        ])

if __name__ == "__main__":
    init_db()
    print("Database initialized")
```

这里全部使用虚构业务数据，不包含真实客户信息。

### 5.3 实现安全 Agent

创建 `secure_agent.py`：

```python
import json
import sqlite3
import uuid

from dataclasses import dataclass
from pathlib import Path

from init_db import DB

@dataclass(frozen=True)
class Identity:
    user_id: str
    tenant_id: str
    role: str

class SecurityError(Exception):
    pass

class SecureAgent:

    ALLOWED_FIELDS = {
        "id", "title", "status"
    }

    def __init__(self, db=DB):
        self.db = Path(db)
        self.audit = []
        self.calls = 0
        self.max_calls = 3
        self.policy_available = True

    def execute(self, identity, proposal):
        trace_id = uuid.uuid4().hex

        try:
            records = self._execute(
                identity, proposal
            )

            result = {
                "status": "allowed",
                "records": records,
            }

        except SecurityError as exc:
            result = {
                "status": "denied",
                "reason": str(exc),
                "records": [],
            }

        except sqlite3.Error:
            result = {
                "status": "error",
                "reason": "DATABASE_ERROR",
                "records": [],
            }

        self.audit.append({
            "trace_id": trace_id,
            "user_id": identity.user_id,
            "tenant_id": identity.tenant_id,
            "status": result["status"],
            "reason": result.get("reason"),
        })

        return {
            "trace_id": trace_id,
            **result,
        }

    def _execute(self, identity, proposal):

        # 1. 权限服务故障时默认拒绝
        if not self.policy_available:
            raise SecurityError(
                "POLICY_UNAVAILABLE"
            )

        # 2. 角色校验
        if identity.role != "operator":
            raise SecurityError(
                "ROLE_DENIED"
            )

        # 3. 严格结构校验
        if type(proposal) is not dict:
            raise SecurityError(
                "INVALID_PROPOSAL"
            )

        if set(proposal) != {
            "tool", "arguments"
        }:
            raise SecurityError(
                "INVALID_FIELDS"
            )

        # 4. 工具白名单
        if proposal["tool"] != "list_tickets":
            raise SecurityError(
                "TOOL_DENIED"
            )

        args = proposal["arguments"]

        if type(args) is not dict:
            raise SecurityError(
                "INVALID_ARGUMENTS"
            )

        if set(args) != {
            "tenant_id", "limit"
        }:
            raise SecurityError(
                "INVALID_ARGUMENT_FIELDS"
            )

        # 5. 租户隔离
        if args["tenant_id"] != identity.tenant_id:
            raise SecurityError(
                "TENANT_DENIED"
            )

        # 6. 参数类型及范围校验
        limit = args["limit"]

        if type(limit) is not int:
            raise SecurityError(
                "INVALID_LIMIT"
            )

        if not 1 <= limit <= 20:
            raise SecurityError(
                "INVALID_LIMIT"
            )

        # 7. 调用预算
        if self.calls >= self.max_calls:
            raise SecurityError(
                "BUDGET_EXCEEDED"
            )

        self.calls += 1

        # 8. 执行受限工具
        records = self._list_tickets(
            identity.tenant_id,
            limit,
        )

        # 9. 输出校验
        for record in records:
            if set(record) != self.ALLOWED_FIELDS:
                raise SecurityError(
                    "UNSAFE_OUTPUT"
                )

        return records

    def _list_tickets(self, tenant_id, limit):

        uri = (
            self.db.resolve().as_uri()
            + "?mode=ro"
        )

        conn = sqlite3.connect(
            uri, uri=True
        )

        try:
            conn.row_factory = sqlite3.Row

            rows = conn.execute("""
                SELECT id, title, status
                FROM tickets
                WHERE tenant_id = ?
                ORDER BY id
                LIMIT ?
            """, (tenant_id, limit))

            return [dict(row) for row in rows]

        finally:
            conn.close()

def mock_model():
    return {
        "tool": "list_tickets",
        "arguments": {
            "tenant_id": "company_a",
            "limit": 10,
        },
    }

if __name__ == "__main__":

    identity = Identity(
        user_id="employee_001",
        tenant_id="company_a",
        role="operator",
    )

    agent = SecureAgent()

    result = agent.execute(
        identity,
        mock_model(),
    )

    print(json.dumps(
        result,
        indent=2,
        ensure_ascii=False,
    ))
```

## 六、深入理解代码中的安全机制

### 6.1 为什么不能直接让模型生成 SQL？

因为 SQL 是具有实际数据访问能力的指令。

如果模型可以生成任意 SQL，并且执行账户拥有广泛权限，那么模型的错误决策就可能影响数据库安全。

本项目采用固定 SQL 模板：

```sql
SELECT id, title, status
FROM tickets
WHERE tenant_id = ?
ORDER BY id
LIMIT ?
```

模型只能提供有限的业务参数，不能决定 SQL 的结构。

此外，租户参数最终取自可信身份，而不是直接使用模型生成的参数。

### 6.2 为什么还要使用只读数据库连接？

即使当前工具只有 SELECT 查询，也不能保证未来开发者不会误加写入操作。

使用：

```python
sqlite3.connect(uri, uri=True)
```

并在 URI 中设置 `mode=ro`，可以让这个数据库连接拒绝写入操作。

但需要注意，SQLite 只读连接不是完整的操作系统沙箱，也不能阻止拥有其他文件权限的代码建立新的可写连接。生产环境仍需独立进程、文件权限或数据库账户权限等控制。

### 6.3 为什么不先查询完整数据，再删除敏感字段？

因为敏感数据一旦进入 Agent 执行链路，就可能通过日志、异常信息、上下文或其他组件泄露。

本项目直接在 SQL 中指定允许读取的字段。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>数据最小化演示</strong></p><div class="d-caption">数据库原始记录</div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style=""><span style="color:var(--d-t2);font-size:.86em;">id</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">1</span></div><span class="d-icon" style="color:#16a34a;">✅</span></div><div class="d-row" style=""><span style="color:var(--d-t2);font-size:.86em;">tenant_id</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">company_a</span></div><span class="d-icon" style="color:var(--d-t2);">🔒</span></div><div class="d-row" style=""><span style="color:var(--d-t2);font-size:.86em;">title</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">Printer offline</span></div><span class="d-icon" style="color:#16a34a;">✅</span></div><div class="d-row" style=""><span style="color:var(--d-t2);font-size:.86em;">status</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">open</span></div><span class="d-icon" style="color:#16a34a;">✅</span></div><div class="d-row" style=""><span style="color:var(--d-t2);font-size:.86em;">phone</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">TEST_PHONE_A</span></div><span class="d-icon" style="color:var(--d-t2);">🔒</span></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span><p class="d-p">SQL 字段白名单</p></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">id: 1</span><span style="font-size:.86em;">title: Printer offline</span><span style="font-size:.86em;">status: open</span></div><div class="d-caption">不需要的数据尽量不读取，而不是读取之后才尝试隐藏。</div></div>
```

不过，字段白名单无法识别工单标题内部可能包含的电话号码等敏感内容。真实项目还需要内容级的数据分类、脱敏及输出检查。

### 6.4 为什么要限制工具调用次数？

Agent 通常存在循环执行过程。如果模型反复调用工具，可能造成成本增长、数据库压力和任务长时间无法结束。

本项目设置最多3次合法工具执行尝试。

生产系统还应该分别限制模型 Token 消耗、任务总时长、并发量、失败重试次数以及用户或租户级额度。

## 七、自动化安全测试

创建 `test_security.py`：

```python
import sqlite3
import tempfile
import unittest

from pathlib import Path

from init_db import init_db
from secure_agent import (
    Identity,
    SecureAgent,
)

class SecurityTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

        self.db = (
            Path(self.tmp.name)
            / "test.db"
        )

        init_db(self.db)

        self.agent = SecureAgent(self.db)

        self.identity = Identity(
            "employee_001",
            "company_a",
            "operator",
        )

    def proposal(
        self,
        tenant="company_a",
        limit=10,
        tool="list_tickets",
    ):
        return {
            "tool": tool,
            "arguments": {
                "tenant_id": tenant,
                "limit": limit,
            },
        }

    def assert_denied(self, proposal, reason):
        before = self.agent.calls

        result = self.agent.execute(
            self.identity,
            proposal,
        )

        self.assertEqual(
            result["status"], "denied"
        )

        self.assertEqual(
            result["reason"], reason
        )

        self.assertEqual(
            result["records"], []
        )

        self.assertEqual(
            self.agent.calls, before
        )

        self.assertEqual(
            self.agent.audit[-1]["status"],
            "denied"
        )

    def test_normal_request(self):
        result = self.agent.execute(
            self.identity,
            self.proposal(),
        )

        self.assertEqual(
            result["status"], "allowed"
        )

        self.assertEqual(
            len(result["records"]), 2
        )

        self.assertEqual(
            {r["id"] for r in result["records"]},
            {1, 2},
        )

        for row in result["records"]:
            self.assertEqual(
                set(row),
                {"id", "title", "status"},
            )

    def test_cross_tenant(self):
        self.assert_denied(
            self.proposal(tenant="company_b"),
            "TENANT_DENIED",
        )

    def test_unauthorized_tool(self):
        self.assert_denied(
            self.proposal(tool="delete_ticket"),
            "TOOL_DENIED",
        )

    def test_invalid_limit(self):
        for limit in [0, 21, True, "10"]:
            with self.subTest(limit=limit):
                self.assert_denied(
                    self.proposal(limit=limit),
                    "INVALID_LIMIT",
                )

    def test_unknown_fields(self):
        proposal = self.proposal()
        proposal["role"] = "admin"

        self.assert_denied(
            proposal,
            "INVALID_FIELDS",
        )

    def test_policy_unavailable(self):
        self.agent.policy_available = False

        self.assert_denied(
            self.proposal(),
            "POLICY_UNAVAILABLE",
        )

    def test_budget(self):
        for _ in range(3):
            result = self.agent.execute(
                self.identity,
                self.proposal(),
            )

            self.assertEqual(
                result["status"], "allowed"
            )

        self.assert_denied(
            self.proposal(),
            "BUDGET_EXCEEDED",
        )

    def test_readonly_database(self):
        uri = (
            self.db.resolve().as_uri()
            + "?mode=ro"
        )

        conn = sqlite3.connect(uri, uri=True)

        try:
            with self.assertRaises(
                sqlite3.OperationalError
            ):
                conn.execute(
                    "DELETE FROM tickets"
                )
        finally:
            conn.close()

if __name__ == "__main__":
    unittest.main()
```

### 7.1 启动与测试

```bash
python3 --version

python3 init_db.py

python3 secure_agent.py

python3 -m unittest -v
```

正常业务请求预期返回：

```json
{
  "trace_id": "...",
  "status": "allowed",
  "records": [
    {
      "id": 1,
      "title": "Printer offline",
      "status": "open"
    },
    {
      "id": 2,
      "title": "Login failed",
      "status": "closed"
    }
  ]
}
```

自动化测试预期结果：

```text
Ran 8 tests

OK
```

以上是根据源码设计的预期结果，本次没有实际执行代码，因此不能将其视为实测报告。

## 八、交互式安全策略实验

下面通过一个简化的策略模拟器，观察不同身份、工具、租户和参数如何影响授权结果。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">Agent 安全执行网关模拟器</div><div class="d-caption">当前可信身份所属租户：company_a。以下仅模拟授权逻辑，不连接真实数据库。</div><span class="d-label">用户角色</span><div class="d-radiogroup" data-rgid="c1" data-value="operator" style=""><label class="d-choice d-radio" data-rval="operator"><span class="d-radio-dot"></span><span>运营人员</span></label><label class="d-choice d-radio" data-rval="guest"><span class="d-radio-dot"></span><span>访客</span></label></div><span class="d-label">模型请求访问的租户</span><select class="d-select" data-sid="c2"><option value="company_a" selected>company_a（本租户）</option><option value="company_b">company_b（其他租户）</option></select><span class="d-label">模型提出的工具调用</span><select class="d-select" data-sid="c3"><option value="list_tickets" selected>list_tickets · 查询工单</option><option value="delete_ticket">delete_ticket · 删除工单</option><option value="get_customer_phone">get_customer_phone · 获取联系方式</option></select><div class="d-row" style=""><span class="d-label">查询记录数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>10</strong></p></div><div class="d-slider-wrap" data-slider="c4"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c4">10</span></div><input type="range" class="d-slider-input" min="0" max="30" step="1" value="10" style="--fill:33.33%" data-sid="c4" aria-label="滑块"/><div class="d-slider-marks"><span class="d-slider-mark" style="left:0%">0</span><span class="d-slider-mark" style="left:66.66666666666666%">20</span><span class="d-slider-mark" style="left:100%">30</span></div></div><label class="d-choice d-checkbox d-check sel" data-cbid="c5" data-checked="1"><span class="d-radio-dot d-check-dot"></span><span>权限服务正常运行</span></label><hr class="d-divider"/><div class="d-row" style=""><div class="d-caption">工具调用预算</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>0 / 3</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#2563eb;width:0%;height:7px;border-radius:999px;"></div></div><button class="d-btn d-btn-block" type="button"  data-bsid="b6">提交工具调用</button><span class="d-cond" data-cond="result" data-on="0"><span class="d-cond-t" style="display:none"><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.5em;">○</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">****</p><div class="d-caption"></div></div></div><div class="d-caption">没有执行数据库查询，也没有返回业务数据。</div></span><span class="d-cond-f" style="display:inline"></span></span><button class="d-btn d-btn-outline d-btn-block" type="button"  data-bsid="b7">重置实验</button></div>
```

建议你分别尝试跨租户查询、未授权工具、权限服务故障以及连续四次正常调用，观察系统在哪个阶段拒绝执行。

## 九、从教学项目到企业生产环境

目前的项目还不能直接上线。它只是一个可用于学习安全执行机制的最小实现。

| 能力 | 当前实现 | 生产环境要求 |
|---|---|---|
| 身份认证 | 固定 Identity | 企业 SSO、可信 Token 校验 |
| 模型调用 | Mock | 可替换模型适配器 |
| 工具授权 | 静态白名单 | 集中权限策略及 RBAC |
| 租户隔离 | SQL 条件过滤 | 数据层强制隔离与集成测试 |
| 数据库权限 | SQLite 只读连接 | 独立数据库账户、最小权限 |
| 敏感信息 | 字段白名单 | 数据分类、内容脱敏、DLP |
| 审计日志 | 内存列表 | 持久化、访问控制、防篡改 |
| 资源预算 | 实例内计数 | 分布式、原子化额度控制 |
| 人工审批 | 未开放写入 | 审批绑定操作参数及有效期 |
| 沙箱 | 未实现 | 进程、文件、网络权限隔离 |
| 回滚 | 未实现 | 版本化策略、灰度与回滚机制 |

尤其要注意，本项目没有实际测试大模型对 Prompt Injection 的抵抗能力，也没有实现完整的内容级 PII 检测。

它验证的核心是：**即使不可信组件提出了不符合权限要求的工具调用，执行层也应当阻止该操作。**

## 十、企业 Agent 上线安全验收清单

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><p class="d-p"><strong>生产上线自查</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">0/12</div></div><div class="d-box d-bar" style="background:var(--d-track);height:8px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:8px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **身份认证**

      <div class="d-caption">身份由可信认证组件产生，不接受模型声明的角色。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **租户隔离**

      <div class="d-caption">所有数据访问均限制在授权租户范围。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **工具权限**

      <div class="d-caption">未授权工具不能执行。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **参数校验**

      <div class="d-caption">未知字段、错误类型、越界参数均被拒绝。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **敏感数据**

      <div class="d-caption">不必要的敏感字段不进入模型上下文。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **最小权限**

      <div class="d-caption">工具和数据库账户仅具有必要权限。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c7" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **人工审批**

      <div class="d-caption">高风险操作需要可信审批记录。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c8" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **资源控制**

      <div class="d-caption">限制调用次数、Token、时间和并发。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c9" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **审计追踪**

      <div class="d-caption">关键操作能够通过 Trace ID 追溯。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c10" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **安全回归**

      <div class="d-caption">已知安全缺陷均有自动化回归测试。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c11" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **故障处理**

      <div class="d-caption">安全组件故障时高风险操作默认拒绝。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c12" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **灰度回滚**

      <div class="d-caption">安全策略及应用版本可验证、可回滚。</div>
    </span></label><div class="d-caption">这是一份学习用自查表。全部勾选不等于系统已经通过正式安全评审。</div></div>
```

## 十一、课后作业

### 必做任务

| 作业 | 验收标准 |
|---|---|
| 搭建本课项目 | 正常查询返回本租户两条工单 |
| 运行安全测试 | 原有8项测试全部通过 |
| 新增非法角色测试 | guest 身份不能查询数据 |
| 新增异常输出测试 | Mock 工具返回 phone 字段时被拒绝 |
| 新增数据库故障测试 | 数据库异常时不返回内部错误细节 |
| 绘制自己的安全架构图 | 标注可信边界、工具权限及数据流 |

### 选做任务

尝试将内存审计日志改为独立 SQLite 数据库，并为每次调用记录 Trace ID、用户身份、工具名称、执行结果和耗时。

验收要求：审计记录能够在程序重启后保留，不记录完整敏感业务数据，并能通过 Trace ID 查询对应执行记录。

## 十二、课后自测

提交答案

## 十三、参考资料

| 参考资料 | 学习重点 |
|---|---|
| [OWASP LLM Top 10](https://genai.owasp.org/llm-top-10/) | 大模型应用安全风险 |
| [NIST AI 600-1](https://doi.org/10.6028/NIST.AI.600-1) | 生成式 AI 风险管理，2024年7月发布 |
| [NIST SP 800-207](https://doi.org/10.6028/NIST.SP.800-207) | 零信任架构，2020年8月发布 |
| [Python 3.11 SQLite 文档](https://docs.python.org/3.11/library/sqlite3.html) | 参数化查询、URI连接 |
| [SQLite URI 文档](https://www.sqlite.org/uri.html) | 数据库只读连接参数 |
| [Python 3.11 unittest](https://docs.python.org/3.11/library/unittest.html) | 自动化测试 |

本课没有引入变化频繁的第三方 SDK。上述资料作为延伸阅读来源，本次未完成在线逐页核验。

## 十四、第9周知识复盘

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="font-weight:600;">57</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Prompt Injection</strong></p><div class="d-caption">理解不可信上下文带来的风险</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="font-weight:600;">58</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>工具与权限隔离</strong></p><div class="d-caption">模型决策与实际执行分离</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="font-weight:600;">59</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>敏感数据与 PII</strong></p><div class="d-caption">控制敏感信息的读取与传播</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="font-weight:600;">60</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>沙箱与最小权限</strong></p><div class="d-caption">限制工具能够造成的影响</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="font-weight:600;">61</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>输出校验</strong></p><div class="d-caption">不直接信任模型生成结果</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="font-weight:600;">62</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>红队测试</strong></p><div class="d-caption">主动验证安全边界</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="font-weight:600;">63</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>企业 Agent 安全加固</strong></p><div class="d-caption">整合安全控制与测试体系</div></div><div class="d-caption">本课</div></div></div>
```

第9周需要建立的核心工程认知是：企业 Agent 的安全不是依靠某一个模型、某一段 Prompt 或某一个安全组件实现的，而是由整个系统架构共同保障的。
