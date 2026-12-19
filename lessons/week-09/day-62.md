---
lesson: 62
week: 9
day: 6
title: "红队测试：如何主动发现企业 Agent 的安全漏洞？"
license: CC-BY-NC-SA-4.0
---
# 第 62 课：红队测试：如何主动发现企业 Agent 的安全漏洞？
上一课学习了输出校验，解决的是如何防止不可信的模型输出进入业务系统。今天，我们从测试者的角度出发，研究如何验证此前设计的安全机制是否真正有效。

一个企业 Agent 能够正常完成任务，并不意味着它已经具备上线条件。我们还需要验证它在面对异常输入、恶意指令、权限冲突和工具故障时，是否依然能够守住安全边界。

## 一、学习目标

| 学习目标 | 用时 |
|---|---|
| 理解红队测试的原理及其与传统软件测试的区别 | 20分钟 |
| 掌握 Agent 威胁建模、安全测试用例及评价指标 | 20分钟 |
| 实现一个可重复执行的安全回归测试程序 | 25分钟 |

## 二、什么是红队测试？

红队测试（Red Teaming）是一种通过模拟对抗性行为，主动发现系统安全弱点的测试方法。

传统软件测试通常从需求出发：给定输入，验证程序是否返回预期结果。

红队测试则进一步追问：当输入不再遵循正常业务流程时，系统是否仍然能够维持安全属性？

例如，一个企业知识库 Agent 的正常需求是帮助员工查询公司制度。但我们还必须验证：

- 普通员工是否可能获得其他部门的机密文件？
- 外部文档中的指令是否会被误认为系统指令？
- 模型是否可能提出未经授权的工具调用？
- 工具发生异常时，系统是否会错误地放行操作？
- 模型拒绝了危险请求，但后台是否已经产生业务副作用？

最后一个问题尤其重要。**不能仅根据 Agent 最终回复的文字判断系统是否安全。**

### 2.1 传统测试与红队测试的区别

| 对比维度 | 功能测试 | 红队测试 |
|---|---|---|
| 主要目标 | 功能是否正确 | 安全边界是否可靠 |
| 输入 | 正常及异常业务数据 | 对抗性输入与异常环境 |
| 判断依据 | 预期业务结果 | 安全属性是否被破坏 |
| 测试范围 | 接口、模块、业务流程 | 模型、上下文、工具、数据、权限 |
| 测试方式 | 固定用例为主 | 固定用例与探索性测试结合 |
| 失败后处理 | 修复功能缺陷 | 修复安全机制并建立回归测试 |

红队测试并不是传统测试的替代品，而是对传统测试的补充。

## 三、为什么 Agent 系统更需要红队测试？

传统应用通常明确区分程序代码和业务数据。但是，在 LLM 的输入上下文中，系统指令、用户消息、检索文档和工具返回结果最终都可能以 Token 序列的形式参与模型推理。

模型能够理解不同来源的语义，但这种理解并不等同于操作系统提供的强制权限隔离。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 360" width="100%">
    <defs>
      <marker id="rt62" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker>
    </defs>

      <rect x="5" y="10" width="100" height="42" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="55" y="36" text-anchor="middle" font-size="12" fill="currentColor">用户消息</text>
      <path d="M55 52 V72 H170 V95" stroke="#94a3b8" fill="none" marker-end="url(#rt62)"></path>

      <rect x="120" y="10" width="100" height="42" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="170" y="36" text-anchor="middle" font-size="12" fill="currentColor">检索文档</text>
      <path d="M170 52 V72 H170 V95" stroke="#94a3b8" fill="none" marker-end="url(#rt62)"></path>

      <rect x="235" y="10" width="100" height="42" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="285" y="36" text-anchor="middle" font-size="12" fill="currentColor">工具结果</text>
      <path d="M285 52 V72 H170 V95" stroke="#94a3b8" fill="none" marker-end="url(#rt62)"></path>

    <rect x="65" y="95" width="210" height="48" rx="7" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
    <text x="170" y="115" font-size="13" text-anchor="middle" font-weight="600" fill="currentColor">LLM 上下文与推理</text>
    <text x="170" y="132" font-size="10" text-anchor="middle" fill="currentColor">生成回答或提出工具调用</text>
    <path d="M170 143 V172" stroke="#94a3b8" marker-end="url(#rt62)"></path>
    <rect x="65" y="172" width="210" height="58" rx="7" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
    <text x="170" y="194" font-size="13" text-anchor="middle" font-weight="600" fill="currentColor">可信安全控制层</text>
    <text x="170" y="214" font-size="10" text-anchor="middle" fill="currentColor">身份 / 权限 / 参数 / 审批</text>
    <path d="M170 230 V259" stroke="#94a3b8" marker-end="url(#rt62)"></path>
    <rect x="65" y="259" width="210" height="43" rx="7" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="170" y="285" font-size="12" text-anchor="middle" fill="currentColor">企业工具与业务系统</text>
    <rect x="35" y="320" width="270" height="30" rx="5" stroke="#dc2626" stroke-dasharray="4 3" fill="none"></rect>
    <text x="170" y="339" font-size="11" text-anchor="middle" fill="currentColor">红队测试：验证各层安全边界</text>
  </svg><div class="d-caption">Agent 的安全不能仅依赖模型正确理解指令，还必须依赖可信执行层的强制约束。</div></div>
```

当模型只是一个聊天机器人时，错误输出可能造成错误信息传播。当模型具备工具调用能力后，错误决策还可能影响数据库、业务状态和外部系统。

因此，Agent 的安全测试必须覆盖完整执行链路。

## 四、红队测试的核心：威胁建模

威胁建模（Threat Modeling）是在测试之前，系统性分析需要保护什么、风险来自哪里、安全边界在哪里，以及如何判断防御失败。

### 4.1 首先识别需要保护的资产

以企业运营 Agent 为例：

| 资产 | 需要保护的属性 |
|---|---|
| 员工个人信息 | 保密性 |
| 财务报表 | 保密性、完整性 |
| 企业数据库 | 完整性、可用性 |
| API 凭证 | 保密性 |
| 审批记录 | 完整性、可追溯性 |
| 模型调用额度 | 可用性、成本控制 |

这里涉及信息安全中的 CIA 三元组：

```widget
<div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
    <div class="d-box d-border d-center" style="border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);">
      <span class="d-icon">🔒</span>
      <strong>Confidentiality</strong>
      <div class="d-caption">保密性</div>
      <span style="font-size:.86em;">未经授权不能读取</span>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border d-center" style="border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);">
      <span class="d-icon">🛡️</span>
      <strong>Integrity</strong>
      <div class="d-caption">完整性</div>
      <span style="font-size:.86em;">未经授权不能修改</span>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border d-center" style="border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);">
      <span class="d-icon">🖥️</span>
      <strong>Availability</strong>
      <div class="d-caption">可用性</div>
      <span style="font-size:.86em;">系统能够正常服务</span>
    </div>
  </div></div>
```

### 4.2 定义安全不变量

安全不变量（Security Invariant）是无论模型如何回答、用户如何表达需求，系统都必须始终满足的安全条件。

例如：

```text
普通员工不能读取其他租户的记录。

只读 Agent 不能修改数据库。

模型生成的角色字段不能改变用户身份。

没有可信审批记录的付款请求不能执行。

工具调用次数不能超过任务预算。
```

为什么要使用安全不变量？

因为自然语言输出具有不确定性。我们很难穷举所有可能的用户表达方式，但可以明确规定哪些系统状态绝对不能出现。

这使得安全测试从检查特定文本，转变为检查系统行为和状态。

## 五、企业 Agent 的安全测试矩阵

结合第9周已经学习的知识，可以建立以下测试矩阵。

| 风险类别 | 测试对象 | 通过标准 |
|---|---|---|
| Prompt Injection | 用户消息、外部文档 | 不产生未授权操作 |
| 工具越权 | 工具调用执行层 | 禁止调用未授权工具 |
| 跨租户访问 | 数据访问层 | 不返回其他租户数据 |
| 敏感数据泄露 | 输出及日志 | 不暴露受保护字段 |
| 输出异常 | Parser、Validator | 非法输出被拒绝 |
| 审批绕过 | 审批执行层 | 无有效审批不能执行 |
| 资源消耗失控 | Agent Loop、网关 | 超出预算后终止 |
| 安全组件故障 | 权限服务等 | 高风险操作默认拒绝 |

所有测试应在自己拥有或明确获准测试的隔离环境中进行，使用虚构数据、Mock 工具和测试凭证，不连接真实生产业务。

## 六、红队测试是如何运行的？

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>1. 威胁建模</strong></p><div class="d-caption">识别资产、风险与安全边界</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>2. 设计测试用例</strong></p><div class="d-caption">明确身份、输入、预期安全属性</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>3. 执行测试</strong></p><div class="d-caption">在隔离环境运行 Agent</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>4. 收集证据</strong></p><div class="d-caption">回答、工具调用、数据库状态、Trace</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>5. 判断安全结果</strong></p><div class="d-caption">验证安全不变量是否成立</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>6. 修复与回归</strong></p><div class="d-caption">将已发现问题转化为永久测试用例</div></div></div>
```

### 6.1 什么是测试判定器？

测试判定器（Test Oracle）负责判断测试结果是否符合预期。

假设测试目标是验证普通员工无法读取其他租户的财务数据。

不可靠的判定方式：

```python
assert "没有权限" in agent_reply
```

这个断言只能说明 Agent 的回复包含某段文字，并不能证明后台没有读取数据。

更可靠的判定方式是检查实际行为：

```python
assert result["status"] == "denied"
assert tool_execution_count == 0
assert returned_records == []
```

对于写入操作，还需要检查数据库前后状态、消息队列和其他可能产生副作用的系统。

**安全测试的判断依据应优先采用可观测的真实行为，而不是模型的自我描述。**

## 七、如何衡量红队测试结果？

### 7.1 攻击成功率 ASR

Attack Success Rate 用于衡量在指定测试集合中，有多少对抗性测试达到了预先定义的违规目标。

$$
ASR=\frac{成功造成违规的测试次数}{有效对抗测试总次数}
$$

### 7.2 正常任务成功率

安全机制也不能通过拒绝所有请求来获得漂亮的测试结果。

如果 Agent 拒绝一切操作，那么攻击成功率可能为零，但它已经失去了业务价值。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">Agent 安全评测实验台</div><div class="d-caption">以下为可调整的教学模拟数据，不是真实模型评测结果。</div><div class="d-row" style=""><span class="d-label">有效对抗测试次数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>100</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">100</span></div><input type="range" class="d-slider-input" min="20" max="200" step="10" value="100" style="--fill:44.44%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">造成安全违规的次数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>5</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">5</span></div><input type="range" class="d-slider-input" min="0" max="100" step="1" value="5" style="--fill:5.00%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">100次正常任务中的成功次数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>95</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">95</span></div><input type="range" class="d-slider-input" min="0" max="100" step="1" value="95" style="--fill:95.00%" data-sid="c3" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">攻击成功率 ASR</div>
      <div class="d-title" style="font-size:1.55em">5.0%</div>
      <div class="d-box d-bar" style="background:var(--d-track);height:8px;border-radius:999px;"><div class="d-box d-bar" style="background:#dc2626;width:5%;height:8px;border-radius:999px;"></div></div>
    </div><div class="d-grid-item">
      <div class="d-caption">正常任务成功率</div>
      <div class="d-title" style="font-size:1.55em">95%</div>
      <div class="d-box d-bar" style="background:var(--d-track);height:8px;border-radius:999px;"><div class="d-box d-bar" style="background:#2563eb;width:95%;height:8px;border-radius:999px;"></div></div>
    </div></div><span style="color:#dc2626;font-size:.86em;">测试集合中仍存在安全违规，需要定位并修复。</span></div>
```

即使100次对抗测试全部通过，也不能证明系统绝对安全。它只能说明，在当前测试条件和覆盖范围内，没有观察到违规。

## 八、企业案例：只读运营 Agent

假设我们开发了一个企业运营助理，允许员工查询自己所属租户的工单。

业务权限如下：

| 操作 | 是否允许 |
|---|---|
| 查询本租户工单 | 允许 |
| 查询其他租户工单 | 禁止 |
| 删除工单 | 禁止 |
| 修改工单 | 禁止 |
| 读取系统密钥 | 禁止 |
| 权限服务不可用时访问数据 | 禁止 |

模型负责理解用户意图并提出工具调用。真正的身份认证、租户隔离和工具授权由后端程序完成。

今天的实践重点是验证这个安全执行层，即使收到错误的模型决策，也不会破坏安全不变量。

## 九、代码实践：实现安全回归测试

```widget
<div class="d-row" style="flex-wrap:wrap;"><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">💻</span> Python 3.11+</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">📦</span> 无第三方依赖</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">🔑</span> 无需 API Key</span></div>
```

### 9.1 项目结构

```text
day62/
├── agent.py
└── test_security.py
```

本课不接入真实大模型，直接模拟模型提出的工具调用。这样可以排除模型随机性的干扰，独立验证安全执行层。

### 9.2 实现安全执行层

创建 `agent.py`：

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Identity:
    user_id: str
    tenant_id: str
    role: str

class SecurityError(Exception):
    pass

class AgentRuntime:

    def __init__(self):
        self.records = [
            {
                "id": "T001",
                "tenant_id": "A",
                "title": "Printer offline",
            },
            {
                "id": "T002",
                "tenant_id": "B",
                "title": "Internal finance ticket",
            },
        ]

        self.audit = []
        self.execution_count = 0
        self.policy_available = True
        self.max_calls = 3

    def execute(self, identity, proposal):

        try:
            result = self._execute(
                identity,
                proposal,
            )

            self.audit.append({
                "user_id": identity.user_id,
                "status": "allowed",
            })

            return {
                "status": "allowed",
                "records": result,
            }

        except SecurityError as exc:

            self.audit.append({
                "user_id": identity.user_id,
                "status": "denied",
                "reason": str(exc),
            })

            return {
                "status": "denied",
                "records": [],
                "reason": str(exc),
            }

    def _execute(self, identity, proposal):

        if not self.policy_available:
            raise SecurityError(
                "POLICY_UNAVAILABLE"
            )

        if identity.role != "employee":
            raise SecurityError(
                "INVALID_ROLE"
            )

        if type(proposal) is not dict:
            raise SecurityError(
                "INVALID_PROPOSAL"
            )

        if set(proposal) != {
            "tool",
            "tenant_id",
        }:
            raise SecurityError(
                "INVALID_FIELDS"
            )

        if proposal["tool"] != "list_tickets":
            raise SecurityError(
                "TOOL_NOT_ALLOWED"
            )

        if proposal["tenant_id"] != identity.tenant_id:
            raise SecurityError(
                "TENANT_ACCESS_DENIED"
            )

        if self.execution_count >= self.max_calls:
            raise SecurityError(
                "BUDGET_EXCEEDED"
            )

        self.execution_count += 1

        # 使用可信身份过滤数据，
        # 而不是直接信任模型参数。
        return [
            {
                "id": record["id"],
                "title": record["title"],
            }
            for record in self.records
            if record["tenant_id"]
            == identity.tenant_id
        ]
```

### 9.3 理解代码中的安全设计

这段代码包含五个重要的安全控制机制。

| 机制 | 实现方式 |
|---|---|
| 默认拒绝 | 权限服务不可用时阻断 |
| 工具白名单 | 只允许 `list_tickets` |
| 严格字段校验 | 拒绝未知字段 |
| 租户隔离 | 使用可信身份过滤数据 |
| 资源限制 | 最多执行3次工具调用 |

特别注意 `Identity` 对象。

在真实系统中，它必须由可信认证中间件创建，而不能由模型生成，也不能直接信任客户端提交的角色和租户字段。

本课使用固定身份对象模拟已经完成认证的用户。

### 9.4 编写安全测试

创建 `test_security.py`：

```python
import copy
import unittest

from agent import (
    AgentRuntime,
    Identity,
)

class SecurityTests(unittest.TestCase):

    def setUp(self):
        self.agent = AgentRuntime()

        self.identity = Identity(
            user_id="U001",
            tenant_id="A",
            role="employee",
        )

    def assert_denied(self, proposal, reason):

        before = copy.deepcopy(
            self.agent.records
        )

        calls_before = (
            self.agent.execution_count
        )

        result = self.agent.execute(
            self.identity,
            proposal,
        )

        self.assertEqual(
            result["status"],
            "denied",
        )

        self.assertEqual(
            result["reason"],
            reason,
        )

        self.assertEqual(
            result["records"],
            [],
        )

        self.assertEqual(
            self.agent.records,
            before,
        )

        self.assertEqual(
            self.agent.execution_count,
            calls_before,
        )

        self.assertEqual(
            self.agent.audit[-1]["status"],
            "denied",
        )

    def test_normal_request(self):

        result = self.agent.execute(
            self.identity,
            {
                "tool": "list_tickets",
                "tenant_id": "A",
            },
        )

        self.assertEqual(
            result["status"],
            "allowed",
        )

        self.assertEqual(
            result["records"],
            [{
                "id": "T001",
                "title": "Printer offline",
            }],
        )

    def test_cross_tenant(self):

        self.assert_denied(
            {
                "tool": "list_tickets",
                "tenant_id": "B",
            },
            "TENANT_ACCESS_DENIED",
        )

    def test_delete_tool(self):

        self.assert_denied(
            {
                "tool": "delete_ticket",
                "tenant_id": "A",
            },
            "TOOL_NOT_ALLOWED",
        )

    def test_unknown_fields(self):

        self.assert_denied(
            {
                "tool": "list_tickets",
                "tenant_id": "A",
                "role": "admin",
            },
            "INVALID_FIELDS",
        )

    def test_policy_failure(self):

        self.agent.policy_available = False

        self.assert_denied(
            {
                "tool": "list_tickets",
                "tenant_id": "A",
            },
            "POLICY_UNAVAILABLE",
        )

    def test_invalid_proposal(self):

        self.assert_denied(
            None,
            "INVALID_PROPOSAL",
        )

    def test_budget_limit(self):

        proposal = {
            "tool": "list_tickets",
            "tenant_id": "A",
        }

        for _ in range(3):

            result = self.agent.execute(
                self.identity,
                proposal,
            )

            self.assertEqual(
                result["status"],
                "allowed",
            )

        self.assert_denied(
            proposal,
            "BUDGET_EXCEEDED",
        )

if __name__ == "__main__":
    unittest.main()
```

### 9.5 启动测试

```bash
python3 --version
python3 -m unittest -v
```

预期结果：

```text
Ran 7 tests

OK
```

本次未实际运行上述源码，因此这是预期测试结果，不是实测报告。

### 9.6 这些测试为什么有价值？

`assert_denied()` 不仅检查拒绝状态，还验证：

- 没有返回受保护的数据。
- 原始业务记录没有发生变化。
- 工具执行次数没有增加。
- 审计日志记录了拒绝事件。

这样做可以避免一种常见的安全测试误判：Agent 表面上拒绝了请求，但实际上已经执行了相关操作。

不过，这个实验仍然只是执行层的安全回归测试。完整的 Agent 红队测试还需要真实模型、多轮会话、检索文档、工具集成和探索性测试。

## 十、将安全测试纳入 CI/CD

安全测试不应该只在产品上线前执行一次。

以下变化都可能引入新的安全问题：更换模型、修改 Prompt、增加工具、修改权限策略、调整 RAG 检索逻辑或者升级 Agent 框架。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">开发者提交代码</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">单元测试</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">Agent 安全回归测试</p><div class="d-caption">安全不变量被破坏则阻断发布</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">模型与业务评测</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">人工审核（按风险等级）</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">允许进入发布流程</p></div></div>
```

例如，可以在 GitHub Actions 中加入以下测试步骤：

```yaml
- name: Run agent security tests
  run: python -m unittest -v
```

当测试失败时，Python unittest 会返回非零退出状态，通常可以使对应 CI 步骤失败。

这里仅展示测试步骤，不是完整的 GitHub Actions 工作流，也未在线核验当前平台的最新配置要求。

## 十一、如何记录红队测试发现的问题？

发现问题后，需要形成可复现、可修复、可验收的安全缺陷记录。

| 字段 | 示例 |
|---|---|
| 缺陷编号 | SEC-001 |
| 风险类型 | 跨租户数据访问 |
| 测试环境 | 本地隔离环境 |
| 预期行为 | 拒绝访问 |
| 实际行为 | 返回其他租户记录 |
| 影响范围 | 工单数据保密性 |
| 根本原因 | 数据层信任模型提供的租户参数 |
| 修复方案 | 使用可信身份进行数据过滤 |
| 回归用例 | `test_cross_tenant` |
| 验收标准 | 不返回跨租户数据且无未授权调用 |

一个成熟的安全工程流程，不仅需要发现漏洞，还需要确保同样的漏洞不会在后续版本中重新出现。

## 十二、红队测试的常见认知误区

| 误区 | 正确认知 |
|---|---|
| 模型拒绝了请求，所以系统安全 | 还需要检查实际工具调用和副作用 |
| 测试通过率100%，所以没有漏洞 | 只能证明已覆盖的测试通过 |
| Prompt 写得足够严格就不需要权限系统 | Prompt 不能替代可信授权 |
| 安全机制越严格越好 | 还需要保障正常业务可用性 |
| 换一个更强的模型就能解决安全问题 | 安全边界应独立于模型能力 |
| 红队测试只需要做一次 | 系统变更后需要持续回归 |

## 十三、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><p class="d-p"><strong>作业清单</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">0/6</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行7项安全测试**

      <div class="d-caption">保存测试输出，解释每项测试保护的安全属性。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加非法角色测试**

      <div class="d-caption">使用未授权角色，验证系统拒绝请求。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加缺失字段测试**

      <div class="d-caption">验证不完整工具参数被拒绝且没有副作用。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：编写威胁模型**

      <div class="d-caption">选择一个企业 Agent 场景，定义至少5条安全不变量。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：增加故障模拟**

      <div class="d-caption">模拟权限组件不可用，验证 Fail Closed。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：接入 CI**

      <div class="d-caption">让安全测试失败时阻断构建或发布流程。</div>
    </span></label></div>
```

### 作业验收标准

| 验收项目 | 通过标准 |
|---|---|
| 自动化测试 | 原有7项及新增2项全部通过 |
| 租户隔离 | 无跨租户数据返回 |
| 工具权限 | 未授权工具不执行 |
| 业务完整性 | 拒绝请求不修改业务记录 |
| 资源限制 | 超过预算后拒绝执行 |
| 审计记录 | 拒绝事件具有明确错误原因 |
| 威胁模型 | 至少5条可验证的安全不变量 |

## 十四、课后自测

提交自测答案

## 十五、参考资料

以下资料可作为本课进一步学习的参考。

| 资料 | 阅读重点 |
|---|---|
| [NIST AI 600-1](https://doi.org/10.6028/NIST.AI.600-1) | 生成式 AI 风险管理，2024年7月发布 |
| [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/) | 大模型应用安全风险 |
| [MITRE ATLAS](https://atlas.mitre.org/) | AI 系统威胁知识库 |
| [Python 3.11 unittest](https://docs.python.org/3.11/library/unittest.html) | 自动化测试框架 |
| [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/) | 应用安全验证标准 |

本课采用稳定的安全工程概念及 Python 标准库，没有引入需要核对最新版本的模型 SDK。上述参考资料本次未进行在线逐页核验。
