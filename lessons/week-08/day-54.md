---
lesson: 54
week: 8
day: 5
title: "审批链：让 Agent 安全执行高风险操作"
duration: "65 分钟"
license: CC-BY-NC-SA-4.0
---
# 第 54 课：审批链：让 Agent 安全执行高风险操作
企业业务系统集成

课程推送进度

**54 / 84（64.3%）**

预计学习时间：65 分钟｜学习状态：未开始

**本课 Markdown 讲义**
包含 YAML 元数据、Mermaid 流程图、完整源码、作业及答案
[下载 Day54-审批链.md](sandbox:/mnt/data/Day54-审批链.md)

**本课 Python 实践源码**
已实际运行，6 项自动化测试全部通过
[下载 approval.py](sandbox:/mnt/data/approval.py)

前两节课，我们分别学习了 RBAC 权限控制与租户隔离。

但即使一个 Agent 已经通过身份认证、角色授权和租户检查，也不意味着它可以直接执行所有业务操作。

例如，客服人员有权发起退款，但不一定有权直接将 10 万元退给客户。

今天我们学习企业 Agent 从只读查询走向真实业务操作时，必须掌握的一项核心机制：**审批链（Approval Workflow）。**

## 一、学习目标

| 学习目标 | 建议用时 |
|---|---|
| 理解审批与授权的区别、职责分离、风险分级 | 20 分钟 |
| 掌握审批状态机、参数绑定、幂等执行 | 20 分钟 |
| 使用 Python 和 SQLite 实现审批执行层 | 25 分钟 |

## 二、理论知识

### 2.1 为什么有了 RBAC，还需要审批？

假设企业开发了一套财务 Agent，提供以下能力。

| 业务操作 | 风险 | 控制方式示例 |
|---|---|---|
| 查询订单状态 | 低 | 身份与权限检查 |
| 查询销售报表 | 低至中 | 权限及数据范围检查 |
| 创建退款申请 | 中 | 权限检查、参数校验 |
| 执行客户退款 | 高 | 人工审批 |
| 修改供应商收款账户 | 高 | 多人审批、独立核验 |
| 执行大额付款 | 极高 | 多级审批、额度控制 |

RBAC 解决的是某个人是否具备执行某类操作的资格，而审批解决的是某一次具体操作是否被允许执行。

**身份认证 Authentication**
你是谁？

**权限控制 RBAC**
你有资格发起退款吗？

**租户隔离 Tenant Isolation**
这是你所在企业的订单吗？

**业务审批 Approval**
这笔具体的退款是否被批准？

**工具执行 Tool Execution**
重新校验并执行已批准的操作

这几层机制并不是互相替代的关系，而是共同组成企业 Agent 的安全执行体系。

### 2.2 Human-in-the-loop 与审批链有什么区别？

第六周我们学习过 Human-in-the-loop，即人在环路。

审批链是人在环路的一种具体工程实现，但两者并不完全相同。

| 对比 | Human-in-the-loop | 审批链 |
|---|---|---|
| 主要目的 | 让人参与 Agent 决策 | 控制业务操作的执行 |
| 人工参与 | 确认、纠错、补充信息 | 批准、拒绝、撤销 |
| 身份要求 | 视任务而定 | 必须是授权审批人 |
| 状态管理 | 可以比较简单 | 通常需要持久化状态 |
| 审计要求 | 视任务而定 | 通常要求可追溯 |
| 典型场景 | 确认文章内容 | 财务退款、合同审批 |

例如，Agent 询问用户是否满意一篇文章，属于人在环路。

但 Agent 询问财务主管是否批准一笔退款，就涉及正式的业务审批。

**不能简单地将聊天窗口中的一句“同意”，当作企业系统中的有效审批凭证。**

### 2.3 审批状态机

审批流程本质上可以使用有限状态机实现。

完整业务状态机示意。本课最小代码实现其中四个核心状态。

为什么不能让大模型管理审批状态？

因为大模型生成的是概率性的输出，而审批状态必须具有确定性约束。即使模型认为某笔交易应该执行，只要数据库中的审批状态不满足条件，执行层就必须拒绝。

### 2.4 职责分离（Separation of Duties）

职责分离简称 SoD，是企业权限体系中的重要设计原则。

以退款为例：

**申请人**
客服人员
发起退款

**审批人**
财务主管
批准或拒绝

**执行者**
受控服务
执行退款

如果同一个主体可以创建申请、批准申请、执行申请，那么审批机制就可能失去应有的约束作用。

在 Agent 系统中，应当将申请工具、审批接口、实际业务执行器进行权限隔离，而不是仅仅通过 Prompt 要求 Agent 遵守流程。

### 2.5 多级审批是怎么运行的？

假设一家企业制定了以下虚构退款审批制度。

多级审批模拟实验
调整退款金额，观察审批链如何变化。
¥

¥0
¥20,000

---

**Agent 创建退款申请**

**业务执行层**

所需人工审批节点

**个**

以上金额阈值仅为教学示例，不代表真实企业财务制度。

审批链可以是串行审批，也可以是并行审批、会签审批或条件审批。

风险等级和审批规则应当由企业业务策略决定，而不是让大模型自行决定需要几个人批准。

### 2.6 为什么审批必须绑定具体参数？

假设 Agent 创建了如下退款申请：

```json
{
  "request_id": "refund-001",
  "order_id": "order-1001",
  "amount": 100,
  "currency": "CNY"
}
```

财务人员批准了这笔 100 元退款。

但执行之前，金额被修改成了 10000 元。如果执行器只检查申请是否已经批准，就可能造成严重损失。

审批时的金额
¥100
已批准

实际执行金额
¥10,000
参数已变化

---

**正确处理：拒绝执行，重新审批。**

真实系统中的审批记录应绑定申请 ID、操作类型、目标资源、金额、币种、申请版本、审批人及有效期等信息。

常见实现方式包括不可变申请快照，以及对规范化业务参数计算摘要并将其绑定到审批记录。

但需要注意，哈希本身并不等于授权凭证。如果攻击者能够同时修改业务数据和哈希记录，那么仍然可能绕过检查。因此，审批记录本身也必须受到可信存储及访问权限保护。

### 2.7 幂等性：如何避免重复执行？

假设一笔退款已经获得批准，Agent 调用支付系统执行退款。

支付系统成功退款，但是网络超时，Agent 没有收到响应。此时 Agent 自动重试，如果系统没有幂等机制，就可能再次退款。

幂等性的核心含义是：同一个逻辑操作被重复提交，不应产生额外的业务副作用。

企业 Agent 的工具执行层应当具备稳定的幂等键、持久化执行记录、原子状态更新和异常对账机制。

尤其需要区分数据库事务和跨系统操作：SQLite 或 PostgreSQL 的本地事务并不能自动保证外部支付系统恰好执行一次。

## 三、企业案例：智能客服退款 Agent

我们以一个企业电商客服 Agent 为例，设计一套最小审批体系。

用户提出：

> 我的订单出现了重复扣款，请帮我退款 50 元。

Agent 可以理解用户需求、查询订单、整理退款理由、创建退款申请，以及查询申请进度。

但是 Agent 不可以自行批准退款、伪造审批人、修改已经批准的金额，或者绕过审批直接调用支付接口。

### 系统架构

**客户退款请求**

**Agent Runtime**
理解需求 · 查询订单 · 提出退款申请

**审批工作流服务**
持久化申请 · 计算审批策略

**人工审批**
可信审批人

**审批数据库**
状态及业务参数

**受控业务执行器**
状态检查 · 参数校验 · 幂等控制

**支付系统 API**
实际产生业务副作用

---

**全链路审计与异常恢复**

这个架构的关键在于，Agent Runtime 与实际业务执行器之间存在一个独立的审批控制边界。

### 交互实验：体验审批状态机

企业退款审批实验室

退款申请 REFUND-001
¥50.00

申请状态

当前操作身份

- 客服 Agent（申请人）

- 本租户财务主管（审批人）

- 其他租户财务主管

- 可信内部执行服务

批准申请

拒绝申请

执行退款

---

实际退款次数

累计退款金额
¥

重置实验
纯教学模拟，不连接真实支付系统。

建议你尝试直接执行未审批申请、申请人自行审批、其他租户审批，以及成功执行后再次执行这四种情况，观察系统如何拒绝非法操作。

## 四、代码实践：实现最小审批执行层

Python 3.11+
SQLite
无需 API Key

本节课使用 Python 标准库，不引入 Agent 框架。先掌握审批系统的核心原理，再考虑如何与真实模型和企业 API 集成。

### 4.1 数据库设计

本次实践包含两张表。

| 表名 | 职责 |
|---|---|
| requests | 保存退款申请、所属租户、申请人、金额和状态 |
| ledger | 保存已经执行的模拟退款记录 |

其中 `ledger.request_id` 是主键，同一申请不能重复插入账本。

金额使用整数分，而不是浮点数元，以避免常见的浮点精度问题。

### 4.2 完整核心代码

文件：`approval.py`

```python
import sqlite3
import unittest

# 教学用认证 Mock
SESSIONS = {
    "requester": ("A", "u1", "request"),
    "approver": ("A", "u2", "approve"),
    "other": ("B", "u3", "approve"),
}

class Workflow:
    def __init__(self):
        self.db = sqlite3.connect(":memory:")

        self.db.executescript("""
            CREATE TABLE requests (
                id INTEGER PRIMARY KEY,
                tenant TEXT,
                owner TEXT,
                cents INTEGER,
                state TEXT
            );

            CREATE TABLE ledger (
                request_id INTEGER PRIMARY KEY,
                cents INTEGER
            );
        """)

    def propose(self, token, cents):
        tenant, user, role = SESSIONS[token]

        if (
            role != "request"
            or type(cents) is not int
            or not 0 < cents <= 100000
        ):
            raise ValueError("invalid proposal")

        with self.db:
            return self.db.execute(
                """
                INSERT INTO requests
                    (tenant, owner, cents, state)
                VALUES (?, ?, ?, ?)
                """,
                (tenant, user, cents, "pending"),
            ).lastrowid

    def decide(self, token, rid, accept):
        tenant, user, role = SESSIONS[token]

        if (
            role != "approve"
            or type(accept) is not bool
        ):
            raise PermissionError(
                "invalid approver"
            )

        state = (
            "approved" if accept
            else "rejected"
        )

        with self.db:
            cur = self.db.execute(
                """
                UPDATE requests
                SET state = ?
                WHERE id = ?
                  AND tenant = ?
                  AND owner <> ?
                  AND state = ?
                """,
                (
                    state, rid, tenant,
                    user, "pending"
                ),
            )

            if cur.rowcount != 1:
                raise PermissionError(
                    "decision denied"
                )

    def execute(self, rid):
        # 仅允许可信内部 Worker 调用。
        # 不注册为大模型可调用的工具。
        with self.db:
            cur = self.db.execute(
                """
                UPDATE requests
                SET state = 'executed'
                WHERE id = ?
                  AND state = 'approved'
                """,
                (rid,),
            )

            if cur.rowcount != 1:
                raise PermissionError(
                    "not executable"
                )

            self.db.execute(
                """
                INSERT INTO ledger
                SELECT id, cents
                FROM requests
                WHERE id = ?
                """,
                (rid,),
            )
```

### 4.3 核心代码原理分析

**第一处：审批必须检查申请人的身份。**

```sql
AND tenant = ?
AND owner <> ?
AND state = 'pending'
```

这三个条件分别限制审批人的租户范围、禁止申请人自行审批，以及限制申请的合法状态。

**第二处：执行必须消耗已批准状态。**

```sql
UPDATE requests
SET state = 'executed'
WHERE id = ?
  AND state = 'approved'
```

这里没有先读取状态，再无条件更新状态，而是将状态检查与更新合并为一条 SQL。

这种方式可以避免典型的检查与执行之间的竞争问题。

错误实现：先检查，再无条件执行

两个请求可能同时读取到已批准状态，进而重复执行。

---

正确实现：原子条件更新

**第三处：状态变更与账本写入必须在同一个事务中。**

```python
with self.db:
    # 更新申请状态
    # 写入退款账本
```

如果账本写入失败，事务应当回滚，避免出现申请显示已执行，但实际上没有对应账本记录的情况。

注意，这个事务只能保证当前数据库内部的一致性，不能直接扩展到外部支付系统。

### 4.4 自动化测试

完整下载文件中已经包含以下测试代码。

```python
class Tests(unittest.TestCase):
    def setUp(self):
        self.w = Workflow()
        self.r = self.w.propose(
            "requester", 5000
        )

    def tearDown(self):
        self.w.db.close()

    def test_pending(self):
        with self.assertRaises(PermissionError):
            self.w.execute(self.r)

    def test_cross_tenant(self):
        with self.assertRaises(PermissionError):
            self.w.decide(
                "other", self.r, True
            )

    def test_self(self):
        with self.assertRaises(PermissionError):
            self.w.decide(
                "requester", self.r, True
            )

    def test_rejected(self):
        self.w.decide(
            "approver", self.r, False
        )

        with self.assertRaises(PermissionError):
            self.w.execute(self.r)

    def test_success_and_replay(self):
        self.w.decide(
            "approver", self.r, True
        )

        self.w.execute(self.r)

        with self.assertRaises(PermissionError):
            self.w.execute(self.r)

        rows = self.w.db.execute(
            "SELECT * FROM ledger"
        ).fetchall()

        self.assertEqual(
            rows, [(self.r, 5000)]
        )

    def test_invalid_amount(self):
        with self.assertRaises(ValueError):
            self.w.propose("requester", -1)

if __name__ == "__main__":
    unittest.main()
```

### 4.5 启动与实际测试结果

下载源码：[approval.py](sandbox:/mnt/data/approval.py)

执行：

```bash
python3 --version
python3 approval.py -v
```

本次实际测试通过率
100%
Python 3.13.5 · 耗时 0.009 秒

---

拒绝未审批申请执行

PASS

拒绝跨租户审批

PASS

拒绝普通申请人自行审批

PASS

拒绝已驳回申请执行

PASS

正常审批执行及重复执行防护

PASS

拒绝非法退款金额

PASS

本次测试结果来自实际运行，而不是根据代码推测的预期结果。

## 五、进阶知识：如何接入真实企业系统？

### 5.1 审批通过后，Agent 应该一直等待吗？

不应该让模型持续运行等待人工审批。

有些审批需要几分钟，有些可能需要几天。如果 Agent 不断调用模型检查审批结果，不仅浪费 Token，还会增加服务资源消耗。

更合理的方式是持久化任务状态，并通过事件恢复任务。

这就是之前学习的状态持久化、异步任务、人在环路与本课审批机制结合起来的实际应用。

### 5.2 外部 API 执行失败怎么办？

在真实企业系统中，可以引入 Transactional Outbox（事务发件箱）模式。

审批通过后，在同一个数据库事务中保存审批结果和待执行任务。后台 Worker 读取任务，使用稳定的幂等键调用外部业务系统，再记录执行结果。

```mermaid
flowchart TD
 A[人工审批通过] --> B[数据库事务]
 B --> C[更新审批状态]
 B --> D[写入 Outbox 任务]
 D --> E[后台 Worker]
 E --> F[调用外部业务 API]
 F --> G{执行结果}
 G -->|成功| H[记录执行结果]
 G -->|结果不明确| I[查询及对账]
 I --> J[幂等重试或人工处理]
```

Outbox 可以降低数据库状态更新与任务投递之间的不一致风险，但它本身不能保证外部 API 恰好执行一次，仍需要业务接口的幂等支持和异常恢复机制。

### 5.3 本课代码距离生产环境还有多远？

| 能力 | 本课实现情况 |
|---|---|
| 基础角色检查 | 已实现，Mock |
| 租户隔离 | 已实现 |
| 基础审批状态机 | 已实现 |
| 本地事务控制 | 已实现 |
| 重复执行防护 | 已实现 |
| 审批参数不可变快照 | 待完善 |
| 审批人及时间持久化 | 待完善 |
| 审批有效期 | 待完善 |
| 多级审批 | 待完善 |
| 持久化任务恢复 | 待完善 |
| 外部 API 幂等与对账 | 待完善 |
| 并发压力测试 | 未执行 |

本节代码是教学用的最小实现，不是可直接上线的企业审批服务。尤其是内存数据库、固定身份令牌以及仅依赖内部调用边界保护的 `execute()` 方法，都需要在生产环境中重新设计或加固。

## 六、每日作业

**作业清单**

/5

### 作业验收标准

| 测试场景 | 预期结果 |
|---|---|
| 有效审批 | 允许执行 |
| 审批已过期 | 拒绝执行 |
| 审批后修改金额 | 必须重新审批 |
| 重复提交审批决定 | 拒绝非法状态转换 |
| 跨租户审批 | 拒绝 |
| 重复执行 | 账本仅新增一笔 |
| 原有六项测试 | 全部通过 |
| 模拟支付超时（选做） | 可恢复且不重复退款 |

尚未收到本课作业，不标记为学习完成。

## 七、课后自测

提交并查看答案

## 八、参考资料

| 资料 | 学习重点 |
|---|---|
| [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) | AC-5 职责分离 |
| [OWASP Transaction Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Transaction_Authorization_Cheat_Sheet.html) | 交易授权及参数保护 |
| [Python 3.11 sqlite3 官方文档](https://docs.python.org/3.11/library/sqlite3.html) | 数据库事务与参数绑定 |

本课使用稳定的安全设计原则与 Python 标准库，不涉及频繁变化的第三方 SDK。上述参考资料本次未在线逐页核验，代码已于 2026 年 12 月 15 日实际运行测试。

## 九、本课知识总结

今天最需要记住的是：**Agent 可以提出业务操作，但高风险操作的批准权和最终执行权，必须由可信、可审计、具有确定性约束的系统掌握。**
