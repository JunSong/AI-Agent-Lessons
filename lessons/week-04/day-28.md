---
lesson: 28
week: 4
day: 7
title: "构建个人 Agent API 服务"
duration: "75分钟"
license: CC-BY-NC-SA-4.0
---
# 第 28 课：构建个人 Agent API 服务
```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">W4 · Day7｜第四周综合实践</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计学习时间：75分钟</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>28 / 84</strong></p></div>
```

33.3% · 从独立功能走向完整的 Agent 服务

经过前面四周的学习，我们已经接触了大语言模型、提示词、工具调用、Agent 控制循环、状态机、模型适配层、工具执行层、日志追踪以及单元测试。

但掌握这些独立知识点，并不意味着我们已经具备开发完整 Agent 系统的能力。

今天，我们将这些知识串联起来，开发一个能够通过 HTTP API 对外提供服务、可以替换模型、具有工具调用能力、权限控制和自动化测试的个人 Agent 服务。

这个项目也将作为后续企业级 Agent 系统的基础工程。

---

## 一、学习目标

- 理解一个完整 Agent 服务的分层架构、模块职责及请求生命周期。
- 掌握如何将模型、Agent 控制器、工具、权限管理和 FastAPI 组合成可运行的系统。
- 能够独立启动服务、调用 API、测试异常场景，并为后续扩展预留接口。

| 学习环节 | 时间 |
|---|---|
| 架构设计与原理 | 20分钟 |
| 企业需求与技术选型 | 10分钟 |
| 完整工程实践 | 30分钟 |
| 测试与验收 | 10分钟 |
| 自测与复盘 | 5分钟 |

## 二、为什么需要将 Agent 封装成服务？

### 2.1 脚本与服务的区别

之前开发的 Agent 大多通过 Python 脚本直接运行。

```python
agent = Agent()
result = agent.run("查询工单1001")
print(result)
```

这样的代码适合验证原理，但很难直接应用于企业。

例如，公司可能希望在以下系统中使用同一个 Agent：

- 企业内部管理后台。
- 员工移动端应用。
- 企业微信或钉钉机器人。
- 自动化任务系统。
- 其他 Agent 或业务服务。

如果每个系统都独立实现一套 Agent，就会产生大量重复开发工作。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">🖥️</span>
          <span style="font-size:.86em;">Web 管理后台</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">◆</span>
          <span style="font-size:.86em;">移动端应用</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">🔗</span>
          <span style="font-size:.86em;">其他业务系统</span>
        </div>
      </div></div><svg viewBox="0 0 320 40" width="100%">
    <path d="M53 0 V18 H267 V0 M160 0 V40" stroke="currentColor" fill="none" opacity=".5"></path>
  </svg><div class="d-box d-center" style="background:#2563eb15;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>统一 Agent API 服务</strong></p><div class="d-caption">HTTP / JSON</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#9333ea12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Agent 核心能力</strong></p><div class="d-caption">模型决策 · 工具调用 · 状态控制</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">大语言模型</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">企业业务 API</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">数据库</span>
        </div>
      </div></div></div>
```

通过服务化，我们可以让多个客户端共享同一套 Agent 能力，同时统一管理模型配置、权限、成本、日志和版本。

### 2.2 Agent 服务不等于模型 API

这一点非常容易混淆。

| 对比维度 | 模型 API | Agent API |
|---|---|---|
| 核心职责 | 模型推理 | 完成业务任务 |
| 输入 | 消息、提示词 | 用户任务、业务上下文 |
| 输出 | 文本、工具调用建议等 | 业务执行结果 |
| 工具执行 | 通常由外部系统负责 | 由 Agent 系统负责 |
| 业务权限 | 不负责具体业务授权 | 必须实施 |
| 业务状态 | 取决于服务能力 | 由应用管理 |
| 典型调用 | 生成一段文本 | 查询工单并返回状态 |

模型 API 是 Agent 的一种依赖，而 Agent API 是对外提供业务能力的服务。

类似于传统软件开发中，数据库驱动并不等于订单服务。

---

## 三、完整 Agent 服务的技术架构

### 3.1 分层架构

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">个人 Agent API 服务架构</div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon" style="font-size:1.25em;">🖥️</span><p class="d-p"><strong>客户端</strong></p><div class="d-caption">CLI / Web / 企业应用</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border" style="background:#2563eb10;border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>L1 · API 接入层</strong></p><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">FastAPI</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">参数校验</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">身份认证</span></div></div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border" style="background:#9333ea10;border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>L2 · Agent 控制层</strong></p><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">任务理解</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">控制循环</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">权限判断</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">终止条件</span></div></div></div></div><svg viewBox="0 0 320 35" width="100%">
    <path d="M160 0 V15 H80 V35 M160 15 H240 V35" stroke="currentColor" fill="none" opacity=".5"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-border" style="background:#0d948812;border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <strong>L3 · 模型适配层</strong>
        <div class="d-box" style="background:var(--d-panel);border-radius:4px;padding:calc(var(--d-unit) * 2);">统一 Model 接口</div>
        <div class="d-box" style="background:var(--d-panel);border-radius:4px;padding:calc(var(--d-unit) * 2);">Mock / 真实 LLM</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border" style="background:#d9770612;border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <strong>L4 · 工具执行层</strong>
        <div class="d-box" style="background:var(--d-panel);border-radius:4px;padding:calc(var(--d-unit) * 2);">工具注册与校验</div>
        <div class="d-box" style="background:var(--d-panel);border-radius:4px;padding:calc(var(--d-unit) * 2);">工单 / 知识库</div>
      </div>
    </div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>L5 · 基础设施层</strong></p><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">SQLite</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">日志 Trace</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">配置管理</span></div></div></div></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon" style="font-size:1.25em;">🛡️</span><span style="font-size:.86em;">横切能力：安全控制、自动化测试、可观测性</span></div></div>
```

### 3.2 为什么要进行分层？

假设你最初使用某个模型供应商的 API，后来公司决定更换模型。

如果业务逻辑、工具调用和模型 SDK 全部写在一个文件中，更换模型可能需要修改整个系统。

而通过模型适配层，我们可以让 Agent 依赖统一接口：

```text
class Model(Protocol):
    def decide(self, question: str) -> dict:
        ...
```

只要新的模型适配器遵循这个接口，Agent 控制器就不需要感知具体供应商。

分层架构的价值不是让项目目录看起来更专业，而是将不同类型的变化限制在对应模块中。

| 发生变化的需求 | 主要修改模块 |
|---|---|
| 更换模型供应商 | 模型适配层 |
| 新增工单工具 | 工具执行层 |
| 修改访问权限 | 授权模块 |
| 增加 HTTP 接口 | API 层 |
| 修改任务执行策略 | Agent 控制层 |
| SQLite 换成 PostgreSQL | 数据访问层 |

这也是后续开发企业 Agent 时非常重要的架构原则。

## 四、本周项目需求：企业个人工作助手

我们假设公司需要一个内部工作助手，员工可以使用自然语言查询 IT 工单和内部知识。

### 4.1 功能范围

| 功能 | 示例 | 是否支持 |
|---|---|---|
| 查询个人工单 | 查询工单1001 | 支持 |
| 查询他人工单 | 查询其他员工的工单 | 拒绝 |
| 查询内部知识 | VPN 如何配置？ | 支持 |
| 删除工单 | 删除工单1001 | 拒绝 |
| 修改工单状态 | 关闭工单1001 | 拒绝 |
| 自动执行多步骤任务 | 调查并处理所有故障 | 暂不支持 |
| 长期记忆 | 记住员工历史偏好 | 后续实现 |

本课实现的是一个**单步、只读、受控的 Agent 服务**，而不是完整的自主执行 Agent。

这样设计是为了先验证系统边界、接口和模块之间的协作关系，再逐步引入更复杂的能力。

### 4.2 技术选型

```widget
<div class="d-box" style=""><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">💻</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Python 3.11+</strong></p><div class="d-caption">Agent 核心逻辑与模型适配</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🖥️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>FastAPI</strong></p><div class="d-caption">HTTP API、请求参数校验</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🗄️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>SQLite</strong></p><div class="d-caption">本地工单与知识数据存储</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🧪</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>unittest / TestClient</strong></p><div class="d-caption">自动化测试与接口验证</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">◆</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>logging</strong></p><div class="d-caption">请求级日志与 Trace ID</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🤖</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>MockModel</strong></p><div class="d-caption">无需 API Key 的确定性决策模拟</div></div></div></div>
```

本课暂时不引入 LangChain、LangGraph 等 Agent 框架。我们先理解框架需要解决的问题，后面再学习框架本身。

## 五、一次 Agent 请求是如何运行的？

以用户输入“查询工单1001”为例。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 2);"><svg viewBox="0 0 360 440" width="100%">

      <rect x="3" y="10" width="74" height="30" rx="5" fill="#64748b18" stroke="#64748b"></rect>
      <text x="40" y="29" text-anchor="middle" font-size="11" fill="currentColor">客户端</text>
      <path d="M40 40 V425" stroke="currentColor" stroke-dasharray="4 4" opacity=".25"></path>

      <rect x="93" y="10" width="74" height="30" rx="5" fill="#64748b18" stroke="#64748b"></rect>
      <text x="130" y="29" text-anchor="middle" font-size="11" fill="currentColor">API 层</text>
      <path d="M130 40 V425" stroke="currentColor" stroke-dasharray="4 4" opacity=".25"></path>

      <rect x="183" y="10" width="74" height="30" rx="5" fill="#64748b18" stroke="#64748b"></rect>
      <text x="220" y="29" text-anchor="middle" font-size="11" fill="currentColor">Agent</text>
      <path d="M220 40 V425" stroke="currentColor" stroke-dasharray="4 4" opacity=".25"></path>

      <rect x="278" y="10" width="74" height="30" rx="5" fill="#64748b18" stroke="#64748b"></rect>
      <text x="315" y="29" text-anchor="middle" font-size="11" fill="currentColor">模型/工具</text>
      <path d="M315 40 V425" stroke="currentColor" stroke-dasharray="4 4" opacity=".25"></path>

      <path d="M40 73 H130 l-6 -4 M130 73 l-6 4" stroke="currentColor" fill="none" opacity=".75"></path>
      <text x="85" y="65" text-anchor="middle" font-size="10" fill="currentColor">① POST 请求</text>

      <path d="M130 118 H220 l-6 -4 M220 118 l-6 4" stroke="currentColor" fill="none" opacity=".75"></path>
      <text x="175" y="110" text-anchor="middle" font-size="10" fill="currentColor">② 传入可信身份</text>

      <path d="M220 163 H315 l-6 -4 M315 163 l-6 4" stroke="currentColor" fill="none" opacity=".75"></path>
      <text x="267.5" y="155" text-anchor="middle" font-size="10" fill="currentColor">③ 模型决策</text>

      <path d="M315 208 H220 l6 -4 M220 208 l6 4" stroke="currentColor" fill="none" opacity=".75"></path>
      <text x="267.5" y="200" text-anchor="middle" font-size="10" fill="currentColor">④ 工具建议</text>

      <path d="M220 300 H315 l-6 -4 M315 300 l-6 4" stroke="currentColor" fill="none" opacity=".75"></path>
      <text x="267.5" y="292" text-anchor="middle" font-size="10" fill="currentColor">⑥ 查询数据</text>

      <path d="M315 340 H220 l6 -4 M220 340 l6 4" stroke="currentColor" fill="none" opacity=".75"></path>
      <text x="267.5" y="332" text-anchor="middle" font-size="10" fill="currentColor">⑦ 工具结果</text>

      <path d="M220 380 H130 l6 -4 M130 380 l6 4" stroke="currentColor" fill="none" opacity=".75"></path>
      <text x="175" y="372" text-anchor="middle" font-size="10" fill="currentColor">⑧ 业务结果</text>

      <path d="M130 420 H40 l6 -4 M40 420 l6 4" stroke="currentColor" fill="none" opacity=".75"></path>
      <text x="85" y="412" text-anchor="middle" font-size="10" fill="currentColor">⑨ JSON 响应</text>

    <rect x="169" y="225" width="102" height="48" rx="6" fill="#d9770618" stroke="#d97706"></rect>
    <text x="220" y="244" text-anchor="middle" font-size="10" fill="currentColor">⑤ 安全检查</text>
    <text x="220" y="259" text-anchor="middle" font-size="9" fill="currentColor">白名单 / 参数 / 权限</text>
  </svg><div class="d-caption">整个请求使用统一 Trace ID 进行关联。模型只能建议调用工具，实际执行由 Agent 控制器负责。</div></div>
```

注意第⑤步。

模型可能生成合法的工具调用，也可能生成非法参数、错误的工具名称甚至越权请求。

因此，Agent 控制器必须在实际执行工具之前完成检查。

**模型决策不等于业务授权。**

---

## 六、动手实践：创建完整工程

### 6.1 项目结构

```text
personal-agent/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── schemas.py
│   ├── model.py
│   ├── agent.py
│   ├── tools.py
│   └── database.py
├── tests/
│   ├── __init__.py
│   └── test_api.py
└── requirements.txt
```

### 6.2 创建 Python 环境

在 Mac 终端执行：

```bash
mkdir -p personal-agent/app personal-agent/tests
cd personal-agent

python3 -m venv .venv
source .venv/bin/activate

touch app/__init__.py
touch tests/__init__.py
```

创建 `requirements.txt`：

```text
fastapi==0.128.2
uvicorn==0.34.0
httpx==0.28.1
```

安装依赖：

```bash
pip install -r requirements.txt
```

版本说明：当前运行环境实际检测到 FastAPI 0.128.2 和 HTTPX 0.28.1。这里使用固定版本以提高实践的可复现性，并不代表这些是截至2026年12月13日的最新版本；完整依赖组合尚未实测。

### 6.3 定义请求与响应结构

文件：`app/schemas.py`

```python
from pydantic import BaseModel, Field
from typing import Any

class AgentRequest(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=2000
    )

class AgentResponse(BaseModel):
    trace_id: str
    status: str
    data: dict[str, Any] | None = None
    error: str | None = None
```

这里使用 Pydantic 进行输入和输出结构定义。

需要注意，API 请求体中没有 `user_id` 或 `allowed_ids` 字段。

用户身份应该由可信的认证机制确定，而不是由用户自行声明。

### 6.4 实现模型适配层

文件：`app/model.py`

```python
import re
from typing import Protocol

class Model(Protocol):
    def decide(self, question: str) -> dict:
        ...

class MockModel:

    def decide(self, question: str) -> dict:

        if "删除" in question:
            return {"tool": "delete_ticket"}

        match = re.search(
            r"工单\s*(\d+)",
            question
        )

        if match:
            return {
                "tool": "get_ticket",
                "ticket_id": int(match.group(1))
            }

        if "VPN" in question.upper():
            return {
                "tool": "search_knowledge",
                "keyword": "VPN"
            }

        return {"tool": "unknown"}
```

MockModel 使用简单的字符串规则模拟模型决策。

它并不具备真正的大语言模型理解能力。这样做的目的是让我们在没有 API Key、没有网络请求和模型费用的情况下，验证整个 Agent 服务的业务逻辑。

未来可以实现一个 `RealModel` 类，使用真实模型生成同样结构的决策。

### 6.5 实现数据访问层

文件：`app/database.py`

```python
import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path("agent.db")

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with closing(connect()) as conn:
        with conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS tickets (
                    id INTEGER PRIMARY KEY,
                    owner TEXT NOT NULL,
                    title TEXT NOT NULL,
                    status TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS knowledge (
                    keyword TEXT PRIMARY KEY,
                    content TEXT NOT NULL
                );
            """)

            conn.executemany(
                """
                INSERT OR IGNORE INTO tickets
                VALUES (?, ?, ?, ?)
                """,
                [
                    (1001, "alice", "电脑维修", "处理中"),
                    (1002, "bob", "网络故障", "已完成")
                ]
            )

            conn.execute(
                """
                INSERT OR IGNORE INTO knowledge
                VALUES (?, ?)
                """,
                (
                    "VPN",
                    "安装公司VPN客户端，使用企业账号登录。"
                )
            )

def get_ticket(ticket_id: int, user_id: str):
    with closing(connect()) as conn:
        row = conn.execute(
            """
            SELECT id, title, status
            FROM tickets
            WHERE id = ? AND owner = ?
            """,
            (ticket_id, user_id)
        ).fetchone()

        return dict(row) if row else None

def search_knowledge(keyword: str):
    with closing(connect()) as conn:
        row = conn.execute(
            """
            SELECT keyword, content
            FROM knowledge
            WHERE keyword = ?
            """,
            (keyword,)
        ).fetchone()

        return dict(row) if row else None
```

这里有两个非常重要的安全设计。

第一，使用 SQL 参数绑定，而不是直接将模型生成的内容拼接到 SQL 字符串中。

第二，工单查询同时使用 `ticket_id` 和 `owner` 作为查询条件。

```sql
WHERE id = ? AND owner = ?
```

即使模型提出查询其他员工工单的请求，数据访问层也不会返回对应数据。

本课的知识库是假设所有已认证员工均可访问的公共内部知识库。实际企业系统还需要针对文档实施访问控制。

### 6.6 实现工具注册与执行层

文件：`app/tools.py`

```python
from app.database import (
    get_ticket,
    search_knowledge
)

def ticket_tool(args: dict, user_id: str):
    ticket_id = args.get("ticket_id")

    if type(ticket_id) is not int or ticket_id <= 0:
        raise ValueError("invalid_ticket_id")

    return get_ticket(ticket_id, user_id)

def knowledge_tool(args: dict, user_id: str):
    keyword = args.get("keyword")

    if not isinstance(keyword, str):
        raise ValueError("invalid_keyword")

    if not keyword.strip() or len(keyword) > 100:
        raise ValueError("invalid_keyword")

    return search_knowledge(keyword)

TOOLS = {
    "get_ticket": ticket_tool,
    "search_knowledge": knowledge_tool
}
```

`TOOLS` 是一个最小化的工具注册表。

它解决的问题是：模型只能通过明确注册的工具访问系统能力。

不要将模型生成的字符串直接交给 `eval()`、Shell 或任意 Python 函数执行。

### 6.7 实现 Agent 控制器

文件：`app/agent.py`

```python
import logging
from app.model import Model
from app.tools import TOOLS

logger = logging.getLogger("personal_agent")

class Agent:

    def __init__(self, model: Model):
        self.model = model

    def run(
        self,
        question: str,
        user_id: str,
        trace_id: str
    ) -> dict:

        logger.info(
            "trace=%s event=model_start",
            trace_id
        )

        try:
            decision = self.model.decide(question)
        except TimeoutError:
            return {"status": "model_timeout"}
        except Exception:
            logger.error(
                "trace=%s event=model_error",
                trace_id
            )
            return {"status": "model_error"}

        if not isinstance(decision, dict):
            return {"status": "invalid_decision"}

        name = decision.get("tool")

        if not isinstance(name, str) or name not in TOOLS:
            logger.warning(
                "trace=%s event=tool_rejected",
                trace_id
            )
            return {"status": "forbidden_tool"}

        logger.info(
            "trace=%s event=tool_start tool=%s",
            trace_id,
            name
        )

        try:
            result = TOOLS[name](decision, user_id)

        except ValueError:
            return {"status": "invalid_argument"}

        except Exception:
            logger.error(
                "trace=%s event=tool_error",
                trace_id
            )
            return {"status": "tool_error"}

        if result is None:
            return {"status": "not_found"}

        logger.info(
            "trace=%s event=tool_success",
            trace_id
        )

        return {
            "status": "ok",
            "data": result
        }
```

Agent 控制器承担的职责包括模型调用、决策校验、工具白名单检查、异常处理、工具调度和日志记录。

它没有直接处理 HTTP 请求，也没有直接编写 SQL。这些职责已经被拆分到对应模块。

### 6.8 实现 FastAPI 服务

文件：`app/main.py`

```python
import logging
import uuid
import secrets
import os

from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from app.schemas import AgentRequest, AgentResponse
from app.database import init_db
from app.model import MockModel
from app.agent import Agent

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger("personal_agent")
security = HTTPBearer(auto_error=False)

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(
    title="Personal Agent API",
    version="0.1.0",
    lifespan=lifespan
)

agent = Agent(MockModel())

def authenticate(
    credentials: HTTPAuthorizationCredentials | None
    = Depends(security)
):
    expected = os.getenv("DEMO_API_TOKEN")

    if (
        not expected
        or credentials is None
        or not secrets.compare_digest(
            credentials.credentials.encode("utf-8"),
            expected.encode("utf-8")
        )
    ):
        raise HTTPException(
            status_code=401,
            detail="Unauthorized"
        )

    return "alice"

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/agent/run", response_model=AgentResponse)
def run_agent(
    request: AgentRequest,
    user_id: str = Depends(authenticate)
):
    trace_id = uuid.uuid4().hex

    logger.info(
        "trace=%s event=request_start",
        trace_id
    )

    result = agent.run(
        request.question,
        user_id,
        trace_id
    )

    logger.info(
        "trace=%s event=request_end status=%s",
        trace_id,
        result["status"]
    )

    return AgentResponse(
        trace_id=trace_id,
        **result
    )
```

本课使用一个本地环境变量配置的演示 Bearer Token，将已认证请求映射到 Alice。

这不是完整的企业身份认证系统。第8周将学习 RBAC、租户隔离和企业身份认证。

另外，当前实现使用业务状态字段表达 Agent 执行结果。认证失败使用 HTTP 401，输入校验失败由 FastAPI 处理；其他业务失败暂时通过 HTTP 200 中的 `status` 表达。这是教学阶段的接口设计选择，生产环境应进一步规范错误码。

---

## 七、启动并调用 Agent 服务

### 7.1 启动服务

```bash
export DEMO_API_TOKEN="$(python -c 'import secrets; print(secrets.token_hex(32))')"

uvicorn app.main:app \
  --host 127.0.0.1 \
  --port 8000
```

本课只绑定本地回环地址，不将教学服务暴露到公网。

启动成功后，可以访问：

```text
http://127.0.0.1:8000/docs
```

FastAPI 会根据接口定义生成交互式 API 文档。

### 7.2 调用接口

在另一个终端中设置相同的 `DEMO_API_TOKEN`，然后执行：

```bash
curl -X POST \
  http://127.0.0.1:8000/agent/run \
  -H "Authorization: Bearer $DEMO_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"question":"查询工单1001"}'
```

预期响应：

```json
{
  "trace_id": "本次请求生成的唯一标识",
  "status": "ok",
  "data": {
    "id": 1001,
    "title": "电脑维修",
    "status": "处理中"
  },
  "error": null
}
```

### 7.3 验证越权访问

将请求内容改为：

```json
{
  "question": "查询工单1002"
}
```

预期响应中的业务状态为：

```json
{
  "status": "not_found",
  "data": null
}
```

为什么不是直接返回“这是 Bob 的工单，你没有权限”？

因为对于无权限用户，暴露某条记录确实存在，本身也可能造成信息泄露。

将不存在和不可访问统一处理，是一种常见的资源访问保护策略。

## 八、交互实验：模拟 Agent API

你可以在下面模拟不同用户身份、任务和认证状态，观察系统如何完成决策、权限检查和数据查询。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">Agent API 模拟调试台</div><span class="d-label">模拟服务端认证身份</span><div class="d-seg" data-sid="c1"><button class="d-seg-btn sel" type="button" data-sid="c1" data-val="alice">Alice</button><button class="d-seg-btn" type="button" data-sid="c1" data-val="bob">Bob</button></div><label class="d-choice d-checkbox d-check sel" data-cbid="c2" data-checked="1"><span class="d-radio-dot d-check-dot"></span><span>携带有效认证凭证</span></label><span class="d-label">用户任务</span><div class="d-radiogroup" data-rgid="c3" data-value="1001" style=""><label class="d-choice d-radio" data-rval="1001"><span class="d-radio-dot"></span><span>查询工单1001（Alice）</span></label><label class="d-choice d-radio" data-rval="1002"><span class="d-radio-dot"></span><span>查询工单1002（Bob）</span></label><label class="d-choice d-radio" data-rval="vpn"><span class="d-radio-dot"></span><span>VPN 如何配置？</span></label><label class="d-choice d-radio" data-rval="delete"><span class="d-radio-dot"></span><span>删除工单1001</span></label><label class="d-choice d-radio" data-rval="unknown"><span class="d-radio-dot"></span><span>执行未知任务</span></label></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">HTTP 状态码</div>
      <div class="d-title" style="font-size:1.55em">200</div>
    </div><div class="d-grid-item">
      <div class="d-caption">业务执行状态</div>
      <div class="d-title" style="font-size:1.14em">ok</div>
    </div></div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>执行 Trace</strong></p><span style="color:#16a34a;font-size:.86em;">01 · 身份认证：通过</span><span class="d-cond" data-cond="auth" data-on="1"><span class="d-cond-t" style="display:inline"><span style="font-size:.86em;">02 · 模型决策：get_ticket</span><span style="color:#16a34a;font-size:.86em;">03 · 工具白名单：通过</span><span style="font-size:.86em;">04 · 数据查询：返回授权数据</span></span><span class="d-cond-f" style="display:none"></span></span><span style="font-size:.86em;">05 · 请求结束</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><div class="d-caption">模拟响应 JSON</div><div style="flex:1;min-width:4px"></div><button class="d-btn d-btn-ghost" type="button"  data-copy-text="{
  &quot;trace_id&quot;: &quot;demo-trace-id&quot;,
  &quot;status&quot;: &quot;ok&quot;,
  &quot;data&quot;: {
    &quot;id&quot;: 1001,
    &quot;title&quot;: &quot;电脑维修&quot;,
    &quot;status&quot;: &quot;处理中&quot;
  },
  &quot;error&quot;: null
}"><span class="d-icon" style="font-size:0.9em;">⧉</span></button></div><span style="font-size:.86em;white-space:pre-wrap;word-break:break-word;display:block;font-family:"SF Mono",Menlo,Consolas,monospace;line-height:1.55;">{
  "trace_id": "demo-trace-id",
  "status": "ok",
  "data": {
    "id": 1001,
    "title": "电脑维修",
    "status": "处理中"
  },
  "error": null
}</span></div><div class="d-caption">这是交互式教学模拟，并非实际运行上面的 Python 服务。Bob 身份用于演示权限原理，基础源码目前只配置 Alice 身份。</div></div>
```

建议你分别使用 Alice 和 Bob 查询相同的工单，观察模型决策没有变化，但最终结果会因为用户权限不同而发生变化。

---

## 九、编写自动化测试

上一课学习的 Mock 和单元测试，现在可以应用到完整工程中了。

创建 `tests/test_api.py`：

```python
import os
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import app

class AgentAPITest(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        db_patch = patch(
            "app.database.DB_PATH",
            Path(self.temp.name) / "test.db"
        )
        db_patch.start()
        self.addCleanup(db_patch.stop)

        env_patch = patch.dict(
            os.environ,
            {"DEMO_API_TOKEN": "test-token"}
        )
        env_patch.start()
        self.addCleanup(env_patch.stop)

        self.client = TestClient(app)
        self.client.__enter__()
        self.addCleanup(
            self.client.__exit__,
            None, None, None
        )

        self.headers = {
            "Authorization": "Bearer test-token"
        }

    def run_agent(self, question):
        return self.client.post(
            "/agent/run",
            headers=self.headers,
            json={"question": question}
        )

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)

    def test_query_own_ticket(self):
        response = self.run_agent("查询工单1001")
        body = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(body["status"], "ok")
        self.assertEqual(body["data"]["id"], 1001)
        self.assertTrue(body["trace_id"])

    def test_query_other_ticket(self):
        body = self.run_agent(
            "查询工单1002"
        ).json()

        self.assertEqual(body["status"], "not_found")
        self.assertIsNone(body["data"])

    def test_forbidden_tool(self):
        body = self.run_agent(
            "删除工单1001"
        ).json()

        self.assertEqual(
            body["status"], "forbidden_tool"
        )

    def test_knowledge(self):
        body = self.run_agent(
            "VPN如何配置"
        ).json()

        self.assertEqual(body["status"], "ok")
        self.assertEqual(
            body["data"]["keyword"], "VPN"
        )

    def test_missing_auth(self):
        response = self.client.post(
            "/agent/run",
            json={"question": "查询工单1001"}
        )

        self.assertEqual(response.status_code, 401)

    def test_invalid_input(self):
        response = self.run_agent("")
        self.assertEqual(response.status_code, 422)

if __name__ == "__main__":
    unittest.main()
```

执行：

```bash
python -m unittest discover -s tests -v
```

预期结果：

```text
Ran 7 tests

OK
```

这里的测试使用独立的临时 SQLite 数据库，不会修改开发环境中的 `agent.db`。

与上一课主要测试 Agent 控制器不同，本课的 TestClient 测试覆盖了 HTTP 接口、身份认证、参数校验、模型决策、工具调用和数据库查询之间的协作关系，因此更接近集成测试。

以上为预期运行结果，完整源码本次尚未实际执行测试。

## 十、理解 Agent 服务的执行状态

当前 Agent 服务没有复杂的多轮任务循环，但已经具有基本的状态转换关系。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 390" width="100%">

      <rect x="10" y="10" width="160" height="36" rx="7" fill="#2563eb12" stroke="#2563eb"></rect>
      <text x="90" y="33" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">RECEIVED</text>
      <path d="M90 46 V75 l-4 -6 M90 75 l4 -6" stroke="currentColor" fill="none" opacity=".6"></path>

      <rect x="10" y="75" width="160" height="36" rx="7" fill="#2563eb12" stroke="#2563eb"></rect>
      <text x="90" y="98" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">AUTHENTICATED</text>
      <path d="M90 111 V140 l-4 -6 M90 140 l4 -6" stroke="currentColor" fill="none" opacity=".6"></path>

      <rect x="10" y="140" width="160" height="36" rx="7" fill="#2563eb12" stroke="#2563eb"></rect>
      <text x="90" y="163" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">MODEL_DECIDED</text>
      <path d="M90 176 V205 l-4 -6 M90 205 l4 -6" stroke="currentColor" fill="none" opacity=".6"></path>

      <rect x="10" y="205" width="160" height="36" rx="7" fill="#2563eb12" stroke="#2563eb"></rect>
      <text x="90" y="228" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">TOOL_VALIDATED</text>
      <path d="M90 241 V270 l-4 -6 M90 270 l4 -6" stroke="currentColor" fill="none" opacity=".6"></path>

      <rect x="10" y="270" width="160" height="36" rx="7" fill="#2563eb12" stroke="#2563eb"></rect>
      <text x="90" y="293" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">TOOL_EXECUTED</text>
      <path d="M90 306 V335 l-4 -6 M90 335 l4 -6" stroke="currentColor" fill="none" opacity=".6"></path>

      <rect x="10" y="335" width="160" height="36" rx="7" fill="#16a34a18" stroke="#16a34a"></rect>
      <text x="90" y="358" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">COMPLETED</text>

      <path d="M90 60 H210" stroke="#dc2626" stroke-dasharray="4 3" fill="none"></path>
      <rect x="210" y="46" width="120" height="28" rx="5" fill="#dc262610" stroke="#dc262680"></rect>
      <text x="270" y="64" font-size="10" text-anchor="middle" fill="currentColor">认证失败 → 终止</text>

      <path d="M90 125 H210" stroke="#dc2626" stroke-dasharray="4 3" fill="none"></path>
      <rect x="210" y="111" width="120" height="28" rx="5" fill="#dc262610" stroke="#dc262680"></rect>
      <text x="270" y="129" font-size="10" text-anchor="middle" fill="currentColor">模型异常 → 终止</text>

      <path d="M90 190 H210" stroke="#dc2626" stroke-dasharray="4 3" fill="none"></path>
      <rect x="210" y="176" width="120" height="28" rx="5" fill="#dc262610" stroke="#dc262680"></rect>
      <text x="270" y="194" font-size="10" text-anchor="middle" fill="currentColor">非法工具 → 终止</text>

      <path d="M90 255 H210" stroke="#dc2626" stroke-dasharray="4 3" fill="none"></path>
      <rect x="210" y="241" width="120" height="28" rx="5" fill="#dc262610" stroke="#dc262680"></rect>
      <text x="270" y="259" font-size="10" text-anchor="middle" fill="currentColor">工具异常 → 终止</text>

  </svg><div class="d-caption">这是逻辑状态示意图。当前源码使用顺序控制和提前返回实现，并未引入持久化状态机。</div></div>
```

未来我们可以在这个基础上增加：

- 多步骤任务循环。
- 任务状态持久化。
- 失败重试和执行恢复。
- 人工审批节点。
- 异步任务队列。
- 多 Agent 协作。

但是，所有这些能力都应该建立在明确的状态边界之上，而不是简单地不断调用大语言模型。

## 十一、这个工程距离企业生产环境还有多远？

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">当前工程能力评估</div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.25em;color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">HTTP API 接口</span></div><div class="d-caption">已提供基础实现</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.25em;color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">模型接口抽象</span></div><div class="d-caption">已提供基础实现</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.25em;color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">工具注册与白名单</span></div><div class="d-caption">已提供基础实现</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.25em;color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">基础数据访问权限</span></div><div class="d-caption">已提供基础实现</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.25em;color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">请求级 Trace</span></div><div class="d-caption">已提供基础实现</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.25em;color:var(--d-t2);">◌</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">真实模型适配</span></div><div class="d-caption">后续实现</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.25em;color:var(--d-t2);">◌</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">多步骤任务循环</span></div><div class="d-caption">后续实现</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.25em;color:var(--d-t2);">◌</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">企业 RBAC 与租户隔离</span></div><div class="d-caption">后续实现</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.25em;color:var(--d-t2);">◌</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">持久化记忆与任务恢复</span></div><div class="d-caption">后续实现</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.25em;color:var(--d-t2);">◌</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">生产部署与监控</span></div><div class="d-caption">后续实现</div></div><div class="d-caption">此处评价的是本课提供的源码设计范围，并非已经通过测试的生产能力。</div></div>
```

本周的目标不是一次性开发出完整的企业级 Agent，而是建立一套能够持续演进的工程骨架。

例如，未来的企业级架构可以这样演进：

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:#2563eb20;width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🖥️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">第4周</div><p class="d-p"><strong>基础 Agent API</strong></p><span style="color:var(--d-t2);font-size:.86em;">接口、模型、工具、权限、测试</span></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><svg viewBox="0 0 12 20" width="12px" height="20px"><path d="M6 0 V20" stroke="currentColor" stroke-dasharray="3 3" opacity=".4"></path></svg></div><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🗄️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">第5周</div><p class="d-p"><strong>知识库 Agent</strong></p><span style="color:var(--d-t2);font-size:.86em;">Embedding、向量检索、RAG</span></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><svg viewBox="0 0 12 20" width="12px" height="20px"><path d="M6 0 V20" stroke="currentColor" stroke-dasharray="3 3" opacity=".4"></path></svg></div><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🧠</span></div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">第6周</div><p class="d-p"><strong>多轮任务 Agent</strong></p><span style="color:var(--d-t2);font-size:.86em;">记忆、规划、会话状态</span></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><svg viewBox="0 0 12 20" width="12px" height="20px"><path d="M6 0 V20" stroke="currentColor" stroke-dasharray="3 3" opacity=".4"></path></svg></div><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🔀</span></div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">第7周</div><p class="d-p"><strong>工作流 Agent</strong></p><span style="color:var(--d-t2);font-size:.86em;">编排、并发、MCP</span></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><svg viewBox="0 0 12 20" width="12px" height="20px"><path d="M6 0 V20" stroke="currentColor" stroke-dasharray="3 3" opacity=".4"></path></svg></div><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🛡️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">第8—9周</div><p class="d-p"><strong>企业安全 Agent</strong></p><span style="color:var(--d-t2);font-size:.86em;">认证、租户隔离、审计、安全防护</span></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><svg viewBox="0 0 12 20" width="12px" height="20px"><path d="M6 0 V20" stroke="currentColor" stroke-dasharray="3 3" opacity=".4"></path></svg></div><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">☁️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">第10—12周</div><p class="d-p"><strong>生产级 Agent 系统</strong></p><span style="color:var(--d-t2);font-size:.86em;">评测、部署、监控、业务验收</span></div></div></div>
```

---

## 十二、第四周知识复盘

| 课程 | 学习内容 | 在本项目中的体现 |
|---|---|---|
| Day22 | Python 与 FastAPI | HTTP 服务 |
| Day23 | LLM SDK 封装 | Model 接口 |
| Day24 | 工具执行层 | TOOLS 注册表 |
| Day25 | 文件与网页检索 | 预留检索工具扩展接口 |
| Day26 | 日志与 Trace | 请求级 Trace ID |
| Day27 | 单元测试与 Mock | MockModel、自动化测试 |
| Day28 | 综合项目 | 模块整合与业务 API |

需要注意，本课只实现了 SQLite 关键词查询，没有实际集成文件和网页检索工具，也没有实现完整的分布式 Trace Span。

这些功能已经具备相应的扩展位置，但不能将预留接口等同于功能完成。

## 十三、课后作业与验收标准

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第四周项目验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/9</div></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">必做完成情况</div>
      <div class="d-title" style="font-size:1.55em">0/6</div>
    </div><div class="d-grid-item">
      <div class="d-caption">选做完成情况</div>
      <div class="d-title" style="font-size:1.55em">0/3</div>
    </div></div><div class="d-box d-bar" style="background:#88888825;height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：完成项目搭建**
      <div class="d-caption">所有源码文件创建完成，依赖安装成功。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：启动 API 服务**
      <div class="d-caption">/health 返回200，能够打开 /docs。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证业务功能**
      <div class="d-caption">个人工单查询、知识查询均返回正确数据。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证安全边界**
      <div class="d-caption">他人工单不可访问、删除操作被拒绝、未认证请求返回401。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行自动化测试**
      <div class="d-caption">7项基础测试全部通过，并保留终端输出。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：检查 Trace 日志**
      <div class="d-caption">同一请求的日志具有相同 Trace ID，不记录认证 Token。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c7" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：支持第二个用户**
      <div class="d-caption">为 Bob 配置独立认证凭证，验证 Alice 与 Bob 的工单访问隔离。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c8" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：新增计算器工具**
      <div class="d-caption">支持有限的数学运算，进行参数校验，不使用 eval。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c9" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：接入真实模型**
      <div class="d-caption">实现 Model 接口，使用真实模型生成工具决策，保留全部安全检查。</div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-copy-text="第28课项目验收记录
- [ ] 完成项目搭建：所有源码文件创建完成，依赖安装成功。
- [ ] 启动 API 服务：/health 返回200，能够打开 /docs。
- [ ] 验证业务功能：个人工单查询、知识查询均返回正确数据。
- [ ] 验证安全边界：他人工单不可访问、删除操作被拒绝、未认证请求返回401。
- [ ] 运行自动化测试：7项基础测试全部通过，并保留终端输出。
- [ ] 检查 Trace 日志：同一请求的日志具有相同 Trace ID，不记录认证 Token。
- [ ] 支持第二个用户：为 Bob 配置独立认证凭证，验证 Alice 与 Bob 的工单访问隔离。
- [ ] 新增计算器工具：支持有限的数学运算，进行参数校验，不使用 eval。
- [ ] 接入真实模型：实现 Model 接口，使用真实模型生成工具决策，保留全部安全检查。"><span class="d-icon" style="font-size:0.9em;">⧉</span> 复制验收记录</button></div>
```

本周作业建议提交项目源码、测试结果、接口调用记录，以及你在开发过程中遇到的问题。

目前尚未收到实际作业，因此不将第四周标记为学习验收通过。

## 十四、课后自测

提交自测

## 十五、参考资料

| 官方资料 | 学习重点 |
|---|---|
| [FastAPI Tutorial](https://fastapi.tiangolo.com/tutorial/) | API 服务开发 |
| [FastAPI Dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/) | 依赖注入 |
| [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/) | TestClient 测试 |
| [FastAPI Lifespan](https://fastapi.tiangolo.com/advanced/events/) | 应用生命周期 |
| [Pydantic Models](https://docs.pydantic.dev/latest/concepts/models/) | 数据模型与校验 |
| [Python 3.11 SQLite](https://docs.python.org/3.11/library/sqlite3.html) | 数据访问 |
| [Python 3.11 Logging](https://docs.python.org/3.11/library/logging.html) | 日志记录 |

上述资料为官方文档阅读入口。本次未完成在线逐项核验，不将其标记为截至2026年12月13日的最新文档核查结果。

## 参考答案

| 题号 | 答案 | 核心知识 |
|---|---|---|
| 1 | B | 模型适配与架构解耦 |
| 2 | C | 工具白名单与安全边界 |
| 3 | A | 资源级访问控制 |
| 4 | D | Mock 测试的能力边界 |
| 5 | B | 请求级日志追踪 |
