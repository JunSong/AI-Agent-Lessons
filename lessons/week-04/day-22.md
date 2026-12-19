---
lesson: 22
week: 4
day: 1
title: "Python 工程环境与 FastAPI：让 Agent 成为一个服务"
duration: "65分钟"
license: CC-BY-NC-SA-4.0
---
# 第 22 课：Python 工程环境与 FastAPI：让 Agent 成为一个服务
```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">W4 · Day1｜Agent 工程开发</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计学习时间：65分钟</div></div>
```

```widget
<div class="d-row" style=""><span style="color:var(--d-t2);font-size:.86em;">课程推送进度</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>22 / 84</strong></p></div>
```

26.2% · 正式进入第四周工程开发阶段

前三周，我们主要学习了大模型与 Agent 的工作原理，并在第21课设计了一个具有任务规划、工具调用、依赖调度和状态记录能力的工单分析 Agent。

但目前这个 Agent 只能通过命令行运行。

如果公司希望在客服系统、企业微信、内部管理平台或者其他业务系统中使用它，应该怎么办？

今天我们就来解决这个问题：**如何将一个 Agent 程序变成一个可以被其他系统调用的服务。**

## 一、学习目标

- 理解 Python 虚拟环境、依赖管理和工程目录划分的作用。
- 理解 FastAPI、Uvicorn、ASGI、Pydantic 之间的关系，以及一次 HTTP 请求的完整生命周期。
- 实现一个具有请求校验、响应约束、自动接口文档和基础测试能力的 Agent API 服务。

| 学习环节 | 建议时间 |
|---|---|
| Python 工程环境 | 10分钟 |
| FastAPI 核心原理 | 20分钟 |
| 企业案例与架构 | 10分钟 |
| 编码实践 | 20分钟 |
| 自测与总结 | 5分钟 |

## 二、第四周知识地图

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:#2563eb12;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Agent 工程开发</div><div class="d-caption">从原理验证走向可调用的服务</div></div><svg viewBox="0 0 320 30" width="100%">
    <path d="M160 0 V12 H53 V30 M160 12 V30 M160 12 H267 V30" stroke="currentColor" opacity=".5" fill="none"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **服务基础**

            <div class="d-box d-center" style="background:#2563eb18;width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;font-weight:600;">Python 工程环境</span>
            </div>

            <div class="d-box d-center" style="background:#2563eb18;width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;font-weight:600;">FastAPI</span>
            </div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">LLM SDK 封装</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **执行能力**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">工具执行层</span>
            </div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">文件检索</span>
            </div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">网页检索</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **工程质量**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">日志 Trace</span>
            </div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">单元测试</span>
            </div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">Mock 测试</span>
            </div>

        </div>
      </div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-center" style="background:#0d948812;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>第28课综合项目</strong><br/>个人 Agent API 服务</p></div><div class="d-caption">蓝色区域为本节课学习内容</div></div>
```

第四周的重点不再是单独学习某个 AI 概念，而是学习如何将这些概念组织成一个真正的软件工程。

## 三、为什么 Agent 需要服务化？

### 3.1 CLI 与 API 的区别

假设我们已经开发了一个工单分析程序。

最简单的使用方式是在终端执行：

```bash
python main.py
```

这种方式适合开发者调试，但不适合多个业务系统集成。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">传统 CLI 使用方式</div><div class="d-row" style="align-items:center;"><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 3);"><span class="d-icon">👤</span><p class="d-p"><strong>开发人员</strong></p></div><span class="d-icon" style="color:var(--d-t2);">→</span><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 3);"><span class="d-icon">⌨️</span><p class="d-p"><strong>命令行</strong></p></div><span class="d-icon" style="color:var(--d-t2);">→</span><div class="d-box d-col d-center" style="background:#2563eb12;border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 3);"><span class="d-icon">🤖</span><p class="d-p"><strong>Agent</strong></p></div></div><hr class="d-divider"/><div class="d-title" style="font-size:1.14em">Agent 服务化之后</div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">🎧</span>
          <span style="font-size:.86em;">客服系统</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">◆</span>
          <span style="font-size:.86em;">企业应用</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">🖥️</span>
          <span style="font-size:.86em;">管理平台</span>
        </div>
      </div></div><svg viewBox="0 0 320 40" width="100%">
    <path d="M53 0 V15 H160 V40 M160 0 V15 M267 0 V15 H160" stroke="currentColor" opacity=".6" fill="none"></path>
  </svg><div class="d-box d-center" style="background:#2563eb15;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Agent HTTP API</strong></p><div class="d-caption">统一调用入口</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-center" style="background:#0d948815;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Agent Runtime</strong></p><div class="d-caption">模型 · 规划 · 工具 · 状态 · 执行控制</div></div></div>
```

服务化之后，其他业务系统不需要知道 Agent 内部如何调用大模型、如何规划任务、如何执行工具。

它们只需要遵守约定好的接口协议。

例如：

```http
POST /runs
Content-Type: application/json
```

请求体：

```json
{
  "goal": "分析工单"
}
```

Agent 返回结构化结果，调用方再根据结果完成自己的业务逻辑。

### 3.2 服务化解决了什么问题？

| 能力 | CLI 程序 | HTTP API 服务 |
|---|---|---|
| 本地开发调试 | 方便 | 方便 |
| 跨语言调用 | 需要额外适配 | 通过 HTTP |
| 多系统集成 | 不方便 | 统一接口 |
| 接口契约 | 需要自行定义 | 可使用 OpenAPI |
| 身份认证 | 需要自行实现 | 可在服务层统一实现 |
| 并发请求 | 需要自行处理 | 有成熟的服务框架支持 |
| 监控与审计 | 需要自行实现 | 可统一接入 |
| 独立部署 | 可以 | 更适合服务化架构 |

注意，使用 FastAPI 并不意味着系统自动拥有身份认证、租户隔离、审计或安全保障。这些仍然需要我们在后续课程中逐步实现。

## 四、Python 工程环境

### 4.1 为什么需要虚拟环境？

如果你有 Java、Node.js 等开发经验，可以通过以下对照理解 Python 的工程体系。

| 工程概念 | Node.js | Java | Python |
|---|---|---|---|
| 语言运行环境 | Node.js | JDK | Python |
| 依赖管理 | npm / pnpm | Maven / Gradle | pip / uv |
| 项目配置 | package.json | pom.xml | pyproject.toml |
| 依赖版本记录 | package-lock.json | 依赖管理配置 | uv.lock 等 |
| 环境隔离 | node_modules 等 | 构建及运行配置 | venv |
| Web 框架 | Express / NestJS | Spring Boot | FastAPI |

假设你同时开发两个 Agent 项目：

项目 A 依赖某个旧版本 SDK，而项目 B 依赖该 SDK 的新版本。

如果所有依赖都安装到同一个 Python 环境中，两个项目就可能发生版本冲突。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">没有虚拟环境</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">项目 A<div class="d-caption">SDK 1.x</div></div></div><div class="d-grid-item"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">项目 B<div class="d-caption">SDK 2.x</div></div></div></div><svg viewBox="0 0 320 30" width="100%">
    <path d="M80 0 V12 H160 V30 M240 0 V12 H160" stroke="#dc2626" fill="none"></path>
  </svg><div class="d-box d-center" style="background:#dc262610;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>共享 Python 依赖环境</strong></p><span style="color:#dc2626;font-size:.86em;">可能发生依赖版本冲突</span></div><hr class="d-divider"/><div class="d-title" style="font-size:1.14em">使用虚拟环境</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);">
          **项目 A**
          <span class="d-icon" style="color:var(--d-t2);">↓</span>
          <div class="d-box d-center" style="background:#0d948812;width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <strong>.venv</strong>
            <div class="d-caption">SDK 1.x</div>
            <div class="d-caption">独立依赖目录</div>
          </div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);">
          **项目 B**
          <span class="d-icon" style="color:var(--d-t2);">↓</span>
          <div class="d-box d-center" style="background:#0d948812;width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <strong>.venv</strong>
            <div class="d-caption">SDK 2.x</div>
            <div class="d-caption">独立依赖目录</div>
          </div>
        </div>
      </div></div><div class="d-caption">项目之间的 Python 包依赖相互隔离</div></div>
```

虚拟环境主要解决 Python 包的隔离问题。

但它不是安全沙箱，不能阻止程序访问操作系统文件、网络或其他敏感资源。这一点在开发具有工具调用能力的 Agent 时尤其重要。

### 4.2 创建虚拟环境

在 Mac 的终端执行：

```bash
mkdir day22-agent-api
cd day22-agent-api

python3 --version

python3 -m venv .venv

source .venv/bin/activate
```

检查当前使用的 Python：

```bash
which python
python -m pip --version
```

正常情况下，Python 路径应该指向项目中的 `.venv/bin/python`。

退出虚拟环境：

```bash
deactivate
```

本课程建议使用 Python 3.11 或以上版本。

### 4.3 为什么要固定依赖版本？

Agent 项目通常依赖模型 SDK、Web 框架、数据库驱动和各种工具库。

这些库都可能升级。如果每次安装都使用不受约束的新版本，就可能出现：

昨天可以运行，今天却因为依赖升级而报错。

因此，企业项目不仅需要记录直接依赖版本，还应该记录完整的传递依赖，并建立升级与回归测试机制。

本课先使用 `requirements.txt` 固定直接依赖，暂不引入复杂的包管理工具。

## 五、认识 FastAPI 技术栈

### 5.1 FastAPI 并不是整个 Web 服务

初学者容易把 FastAPI、Uvicorn、Pydantic 理解成同一个东西。

实际上，它们承担不同的职责。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><span class="d-icon" style="font-size:1.5em;">🖥️</span><p class="d-p"><strong>HTTP Client</strong></p><div class="d-caption">浏览器 / curl / 企业业务系统</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↕️</span></div><div class="d-box d-center" style="background:#2563eb12;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Uvicorn</strong></p><div class="d-caption">ASGI Server · 接收网络请求与发送响应</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↕️</span><div class="d-caption">ASGI 接口</div></div><div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">FastAPI</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-center" style="background:#0d948812;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <strong>Starlette</strong>
          <div class="d-caption">Web 基础能力</div>
          <div class="d-caption">路由 / 中间件</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:#0d948812;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <strong>Pydantic</strong>
          <div class="d-caption">数据模型</div>
          <div class="d-caption">类型与数据校验</div>
        </div>
      </div></div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">API 路由与业务入口</p></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↕️</span></div><div class="d-box d-center" style="background:#d9770612;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Agent Service</strong></p><div class="d-caption">Planner / Executor / Model / Tools</div></div><div class="d-caption">FastAPI 技术栈分层关系示意图</div></div>
```

FastAPI 基于 Starlette 提供 Web 能力，并利用 Pydantic 实现数据模型和校验；Uvicorn 则可以作为运行 FastAPI 应用的 ASGI 服务器。

### 5.2 什么是 ASGI？

ASGI 全称 Asynchronous Server Gateway Interface。

它是一套 Python Web 服务器与应用程序之间的接口规范。

可以把它理解成一种约定：

- 服务器如何将请求交给应用程序。
- 应用程序如何接收请求数据。
- 应用程序如何将响应交还给服务器。
- 如何处理异步通信等场景。

ASGI 不是大模型框架，也不是 Agent 框架。

它解决的是 Python Web 应用与服务器之间的通信问题。

### 5.3 什么是 Pydantic？

假设客户端发送了以下请求：

```json
{
  "goal": 123,
  "max_steps": -100
}
```

如果没有输入校验，这些非法数据可能进入 Agent 执行层。

我们可以定义数据模型：

```python
from pydantic import BaseModel, Field

class AgentRequest(BaseModel):
    goal: str
    max_steps: int = Field(ge=1, le=20)
```

这段代码声明了输入字段的类型以及允许的数值范围。

当请求数据不满足约束时，FastAPI 可以在进入业务函数之前拒绝请求。

这与我们之前学习的工具 Schema、结构化输出校验有相同的工程思想：**不应该直接信任外部输入。**

## 六、一次 Agent API 请求是如何运行的？

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 350" width="100%">

      <rect x="4" y="5" width="72" height="30" rx="5" fill="#2563eb15" stroke="#648bc8"></rect>
      <text x="40" y="24" font-size="11" text-anchor="middle" fill="currentColor">Client</text>
      <path d="M40 35 V335" stroke="currentColor" stroke-opacity=".3" stroke-dasharray="4 4"></path>

      <rect x="89" y="5" width="72" height="30" rx="5" fill="#2563eb15" stroke="#648bc8"></rect>
      <text x="125" y="24" font-size="11" text-anchor="middle" fill="currentColor">FastAPI</text>
      <path d="M125 35 V335" stroke="currentColor" stroke-opacity=".3" stroke-dasharray="4 4"></path>

      <rect x="179" y="5" width="72" height="30" rx="5" fill="#2563eb15" stroke="#648bc8"></rect>
      <text x="215" y="24" font-size="11" text-anchor="middle" fill="currentColor">Service</text>
      <path d="M215 35 V335" stroke="currentColor" stroke-opacity=".3" stroke-dasharray="4 4"></path>

      <rect x="264" y="5" width="72" height="30" rx="5" fill="#2563eb15" stroke="#648bc8"></rect>
      <text x="300" y="24" font-size="11" text-anchor="middle" fill="currentColor">Tools</text>
      <path d="M300 35 V335" stroke="currentColor" stroke-opacity=".3" stroke-dasharray="4 4"></path>

      <path d="M40 65 H125" stroke="currentColor" fill="none"></path>
      <path d="M119 61 L125 65 L119 69" stroke="currentColor" fill="none"></path>
      <text x="82.5" y="58" text-anchor="middle" font-size="10" fill="currentColor">POST /runs</text>

      <path d="M125 145 H215" stroke="currentColor" fill="none"></path>
      <path d="M209 141 L215 145 L209 149" stroke="currentColor" fill="none"></path>
      <text x="170" y="138" text-anchor="middle" font-size="10" fill="currentColor">调用业务服务</text>

      <path d="M215 190 H300" stroke="currentColor" fill="none"></path>
      <path d="M294 186 L300 190 L294 194" stroke="currentColor" fill="none"></path>
      <text x="257.5" y="183" text-anchor="middle" font-size="10" fill="currentColor">查询 / 统计</text>

      <path d="M300 230 H215" stroke="currentColor" fill="none"></path>
      <path d="M221 226 L215 230 L221 234" stroke="currentColor" fill="none"></path>
      <text x="257.5" y="223" text-anchor="middle" font-size="10" fill="currentColor">返回数据</text>

      <path d="M215 265 H125" stroke="currentColor" fill="none"></path>
      <path d="M131 261 L125 265 L131 269" stroke="currentColor" fill="none"></path>
      <text x="170" y="258" text-anchor="middle" font-size="10" fill="currentColor">返回业务结果</text>

      <path d="M125 325 H40" stroke="currentColor" fill="none"></path>
      <path d="M46 321 L40 325 L46 329" stroke="currentColor" fill="none"></path>
      <text x="82.5" y="318" text-anchor="middle" font-size="10" fill="currentColor">HTTP 200 + JSON</text>

    <rect x="85" y="83" width="80" height="36" rx="5" fill="#d9770618" stroke="#d97706"></rect>
    <text x="125" y="98" font-size="10" text-anchor="middle" fill="currentColor">请求解析</text>
    <text x="125" y="111" font-size="10" text-anchor="middle" fill="currentColor">Schema 校验</text>
    <rect x="85" y="278" width="80" height="28" rx="5" fill="#0d948815" stroke="#0d9488"></rect>
    <text x="125" y="296" font-size="10" text-anchor="middle" fill="currentColor">响应校验</text>
  </svg><div class="d-caption">Agent API 请求生命周期（简化时序图）</div></div>
```

整个过程可以划分为六个阶段：

1. 客户端发送 HTTP 请求。
2. Web 服务接收请求并匹配路由。
3. 校验请求数据是否合法。
4. 调用 Agent 业务服务。
5. 执行业务逻辑并生成结果。
6. 按约定的响应结构返回数据。

对于 Agent 系统，第三步和第五步尤其重要。

请求校验负责阻止非法输入，业务执行层则需要负责权限、工具调用、预算和执行边界。

## 七、企业案例：客服工单分析 API

继续沿用第21课的企业工单案例。

假设客服主管希望在管理后台增加一个“AI 工单分析”按钮。

点击按钮之后，后台系统调用 Agent API，获取工单统计与风险识别结果。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.25em;">📊</span><p class="d-p"><strong>客服管理后台（模拟）</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">工单分析</div></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">工单总数</div>
      <div class="d-title" style="font-size:1.55em">6</div>
    </div><div class="d-grid-item">
      <div class="d-caption">高风险工单</div>
      <div class="d-title" style="font-size:1.55em">2</div>
    </div><div class="d-grid-item">
      <div class="d-caption">风险占比</div>
      <div class="d-title" style="font-size:1.55em">33.3%</div>
    </div></div><div class="d-chart"><svg viewBox="0 0 560 280" preserveAspectRatio="xMidYMid meet" role="img"><line x1="54" y1="228.0" x2="544" y2="228.0" stroke="currentColor" stroke-opacity=".13" stroke-width="1"/><text x="46" y="232.0" text-anchor="end" font-size="11" fill="currentColor" fill-opacity=".6">0 条</text><line x1="54" y1="175.0" x2="544" y2="175.0" stroke="currentColor" stroke-opacity=".13" stroke-width="1"/><text x="46" y="179.0" text-anchor="end" font-size="11" fill="currentColor" fill-opacity=".6">1 条</text><line x1="54" y1="122.0" x2="544" y2="122.0" stroke="currentColor" stroke-opacity=".13" stroke-width="1"/><text x="46" y="126.0" text-anchor="end" font-size="11" fill="currentColor" fill-opacity=".6">2 条</text><line x1="54" y1="69.0" x2="544" y2="69.0" stroke="currentColor" stroke-opacity=".13" stroke-width="1"/><text x="46" y="73.0" text-anchor="end" font-size="11" fill="currentColor" fill-opacity=".6">3 条</text><line x1="54" y1="16.0" x2="544" y2="16.0" stroke="currentColor" stroke-opacity=".13" stroke-width="1"/><text x="46" y="20.0" text-anchor="end" font-size="11" fill="currentColor" fill-opacity=".6">4 条</text><text x="135.7" y="246" text-anchor="middle" font-size="10.5" fill="currentColor" fill-opacity=".7">物流</text><text x="299.0" y="246" text-anchor="middle" font-size="10.5" fill="currentColor" fill-opacity=".7">退款</text><text x="462.3" y="246" text-anchor="middle" font-size="10.5" fill="currentColor" fill-opacity=".7">商品质量</text><rect x="76.9" y="69.0" width="115.6" height="159.0" rx="3" fill="#6ea8fe" fill-opacity=".9"/><text x="134.7" y="64.0" text-anchor="middle" font-size="10" fill="currentColor" fill-opacity=".8">3 条</text><rect x="240.2" y="122.0" width="115.6" height="106.0" rx="3" fill="#6ea8fe" fill-opacity=".9"/><text x="298.0" y="117.0" text-anchor="middle" font-size="10" fill="currentColor" fill-opacity=".8">2 条</text><rect x="403.5" y="175.0" width="115.6" height="53.0" rx="3" fill="#6ea8fe" fill-opacity=".9"/><text x="461.3" y="170.0" text-anchor="middle" font-size="10" fill="currentColor" fill-opacity=".8">1 条</text><line x1="54" y1="228" x2="544" y2="228" stroke="currentColor" stroke-opacity=".3" stroke-width="1"/></svg><div class="d-chart-legends"><span class="d-chart-legend"><i style="background:#6ea8fe"></i>工单数量</span></div></div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>处理建议</strong></p><p class="d-p">优先安排人工客服处理高风险物流与退款工单。</p></div><div class="d-caption">教学模拟界面，使用6条虚构工单数据。</div></div>
```

这个 Agent 服务只负责分析，不负责退款审批、删除工单或修改客户信息。

| 允许的能力 | 禁止的能力 |
|---|---|
| 读取模拟工单 | 修改工单 |
| 统计投诉分类 | 自动批准退款 |
| 识别高风险数量 | 擅自联系客户 |
| 返回结构化结果 | 执行任意用户指令 |

今天我们先将业务分析逻辑封装成 HTTP 服务。后续课程再接入真正的模型适配器与 Agent 执行器。

## 八、动手实践：开发 Agent API

```widget
<div class="d-row" style="align-items:center;"><span class="d-badge"><span class="d-icon">✅</span> 本次源码测试通过</span><div style="flex:1;min-width:4px"></div><div class="d-caption">无需 API Key</div></div>
```

### 8.1 安装依赖

本次实践使用以下版本。这些版本是本次实际测试环境中安装的版本，并非宣称它们都是最新版本。

| 依赖 | 版本 | 用途 |
|---|---|---|
| Python | 3.13.5 | 本次测试运行环境 |
| FastAPI | 0.128.2 | API 框架 |
| Pydantic | 2.13.5 | 数据校验 |
| Uvicorn | 0.48.0 | ASGI 服务器 |
| HTTPX | 0.28.1 | HTTP 测试支持 |
| pytest | 9.0.2 | 自动化测试 |

创建 `requirements.txt`：

```text
fastapi==0.128.2
pydantic==2.13.5
uvicorn==0.48.0
httpx==0.28.1
pytest==9.0.2
```

激活虚拟环境之后安装：

```bash
python -m pip install -r requirements.txt
```

### 8.2 项目目录结构

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><span class="d-icon">📁</span><p class="d-p"><strong>day22-agent-api/</strong></p></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:16px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📁</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>.venv/</strong></p><div class="d-caption">Python 虚拟环境</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:16px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📄</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>requirements.txt</strong></p><div class="d-caption">依赖版本声明</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:16px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>main.py</strong></p><div class="d-caption">API 路由与请求响应模型</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:16px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>service.py</strong></p><div class="d-caption">独立的业务分析服务</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:16px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📄</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>test_api.py</strong></p><div class="d-caption">API 自动化测试</div></div></div></div>
```

为什么要将 `main.py` 和 `service.py` 分开？

因为 HTTP 接口属于接入层，工单分析属于业务层。

如果未来将 FastAPI 换成其他 Web 框架，业务逻辑不应该因此被迫重写。

### 8.3 编写业务服务

文件：`service.py`

```python
from collections import Counter
from uuid import uuid4

def analyze_tickets(goal: str) -> dict:
    tickets = [
        ("物流", False),
        ("退款", True),
        ("物流", True),
        ("商品质量", False),
        ("退款", False),
        ("物流", False),
    ]

    return dict(
        run_id=str(uuid4()),
        status="SUCCESS",
        total=len(tickets),
        categories=dict(
            Counter(c for c, _ in tickets)
        ),
        high_risk=sum(r for _, r in tickets)
    )
```

这里使用的是固定模拟数据。

`goal` 参数预留给后续 Agent Runtime 集成，目前不参与自然语言理解。这是一个 Mock 业务服务，不是真正具有自主规划能力的 Agent。

其中 `run_id` 是每次执行的唯一标识，后续可以用于关联日志、工具调用记录和执行状态。

### 8.4 编写 API 接入层

文件：`main.py`

```python
from fastapi import FastAPI
from pydantic import BaseModel, Field, ConfigDict
from typing import Literal

from service import analyze_tickets

app = FastAPI(
    title="Ticket Agent API",
    version="0.1.0"
)

class RunRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    goal: Literal["分析工单"]

class RunResponse(BaseModel):
    run_id: str
    status: Literal["SUCCESS"]

    total: int = Field(ge=0)
    categories: dict[str, int]
    high_risk: int = Field(ge=0)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/runs", response_model=RunResponse)
def run(request: RunRequest):
    return analyze_tickets(request.goal)
```

### 8.5 逐段理解源码

| 代码 | 作用 |
|---|---|
| `FastAPI()` | 创建 Web 应用实例 |
| `BaseModel` | 定义数据模型 |
| `Literal` | 限制字段可接受的具体值 |
| `extra="forbid"` | 拒绝未声明的请求字段 |
| `Field(ge=0)` | 限制数值不能小于零 |
| `@app.get()` | 注册 GET 路由 |
| `@app.post()` | 注册 POST 路由 |
| `response_model` | 声明响应数据模型 |

这里特别将 `goal` 限制为“分析工单”。

因为当前业务服务只能处理这一项任务。如果允许任意目标，却总是返回工单统计结果，就会让调用方误以为系统具备实际不存在的能力。

后续接入真实 Planner 之后，再逐步开放自然语言任务输入。

## 九、启动与调用服务

### 9.1 启动 Uvicorn

```bash
python -m uvicorn main:app \
  --host 127.0.0.1 \
  --port 8000 \
  --reload
```

理解几个参数：

- `main:app`：从 `main.py` 加载名为 `app` 的对象。
- `--host 127.0.0.1`：仅绑定本机回环地址。
- `--port 8000`：监听8000端口。
- `--reload`：开发期间代码修改后自动重新加载。

当前服务没有身份认证，因此不应直接暴露到公网。

### 9.2 健康检查

打开另一个终端：

```bash
curl http://127.0.0.1:8000/health
```

预期结果：

```json
{
  "status": "ok"
}
```

这个接口只能证明应用能够响应请求，不代表数据库、模型服务或所有依赖都处于正常状态。

生产环境需要进一步区分存活检查与就绪检查。

### 9.3 执行工单分析

```bash
curl -X POST \
  http://127.0.0.1:8000/runs \
  -H "Content-Type: application/json" \
  -d '{"goal":"分析工单"}'
```

预期响应：

```json
{
  "run_id": "每次生成的UUID",
  "status": "SUCCESS",
  "total": 6,
  "categories": {
    "物流": 3,
    "退款": 2,
    "商品质量": 1
  },
  "high_risk": 2
}
```

### 9.4 测试非法请求

```bash
curl -i -X POST \
  http://127.0.0.1:8000/runs \
  -H "Content-Type: application/json" \
  -d '{"goal":"批准退款"}'
```

预期 HTTP 状态码为 `422`。

这个请求不会进入正常的工单分析业务函数。

## 十、交互实验：体验 API 请求校验

下面模拟本课 API 的请求处理过程。你可以修改 JSON，观察合法与非法请求的区别。

```widget
<div class="d-row" style="align-items:center;"><div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="color:#16a34a;font-size:.86em;font-weight:600;">POST</span></div><p class="d-p"><strong>/runs</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">教学模拟器</div></div>
```

Request Body

```widget
<div class="d-row" style="flex-wrap:wrap;"><button class="d-btn d-btn-outline" type="button"  data-bsid="b1">合法请求</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b2">非法目标</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b3">额外字段</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b4">缺少字段</button></div>
```

发送请求

前端教学模拟，不会向你的 Mac 或真实 API 服务发送网络请求。错误结构经过简化。

请记住：输入校验只能约束数据结构和部分取值范围，并不能替代真正的身份认证、授权和业务规则校验。

## 十一、FastAPI 自动生成接口文档

服务启动后，在本地浏览器打开：

```text
http://127.0.0.1:8000/docs
```

FastAPI 会根据路由定义和数据模型生成交互式 API 文档，同时提供 OpenAPI 描述。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">🌐</span><div class="d-box d-col" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">127.0.0.1:8000/docs</span></div></div><div class="d-title" style="font-size:1.28em">Ticket Agent API</div><div class="d-caption">v0.1.0 · OpenAPI</div><div class="d-box d-border" style="background:#2563eb0a;border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><span style="color:#2563eb;font-weight:600;">GET</span><p class="d-p"><strong>/health</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">Health</div></div></div><div class="d-box d-border" style="background:#16a34a0a;border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><span style="color:#16a34a;font-weight:600;">POST</span><p class="d-p"><strong>/runs</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">Run</div></div><hr class="d-divider"/><p class="d-p"><strong>Request body</strong></p><div class="d-box" style="background:var(--d-panel);border-radius:6px;padding:calc(var(--d-unit) * 3);"><span style="font-size:.86em;white-space:pre-wrap;word-break:break-word;display:block;font-family:"SF Mono",Menlo,Consolas,monospace;line-height:1.55;">{
  "goal": "分析工单"
}</span></div><p class="d-p"><strong>Responses</strong></p><div class="d-row" style=""><span style="color:#16a34a;font-weight:600;">200</span><span style="font-size:.86em;">Successful Response</span></div><div class="d-row" style=""><span style="color:#dc2626;font-weight:600;">422</span><span style="font-size:.86em;">Validation Error</span></div></div><div class="d-caption">Swagger UI 教学示意，并非实际浏览器截图。</div></div>
```

还有两个常用入口：

| 地址 | 用途 |
|---|---|
| `/docs` | Swagger UI 交互文档 |
| `/redoc` | 另一种接口文档展示 |
| `/openapi.json` | 机器可读的接口描述 |

### OpenAPI 与 Agent 有什么关系？

未来，当我们需要让 Agent 调用企业业务系统时，可以利用 OpenAPI 描述帮助构建工具定义。

例如，企业已经存在一个库存查询 API。我们可以根据它的接口描述提取：

- 接口名称和用途。
- 输入参数及类型。
- 必填字段。
- 返回值结构。
- 可能出现的错误。

然后由开发者配置权限和执行规则，将其封装为 Agent 工具。

但 OpenAPI 本身不会自动解决授权问题，也不意味着任何 API 都应该开放给大模型。

## 十二、理解同步与异步

在 FastAPI 中，你可能看到两种接口写法：

```python
@app.get("/example")
def example():
    return {"ok": True}
```

以及：

```python
@app.get("/example")
async def example():
    return {"ok": True}
```

它们都可以定义 HTTP 接口。

但在 Agent 系统中，选择哪一种非常重要，因为模型请求、数据库查询和工具调用都可能涉及等待。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">阻塞式串行执行示意</div><svg viewBox="0 0 320 115" width="100%">

      <text x="0" y="24" font-size="10" fill="currentColor">请求 1</text>
      <rect x="47" y="10" width="18" height="20" rx="3" fill="#2563eb"></rect>
      <rect x="65" y="10" width="48" height="20" rx="3" fill="#d9770645"></rect>
      <rect x="113" y="10" width="18" height="20" rx="3" fill="#0d9488"></rect>

      <text x="0" y="55" font-size="10" fill="currentColor">请求 2</text>
      <rect x="132" y="41" width="18" height="20" rx="3" fill="#2563eb"></rect>
      <rect x="150" y="41" width="48" height="20" rx="3" fill="#d9770645"></rect>
      <rect x="198" y="41" width="18" height="20" rx="3" fill="#0d9488"></rect>

      <text x="0" y="86" font-size="10" fill="currentColor">请求 3</text>
      <rect x="217" y="72" width="18" height="20" rx="3" fill="#2563eb"></rect>
      <rect x="235" y="72" width="48" height="20" rx="3" fill="#d9770645"></rect>
      <rect x="283" y="72" width="18" height="20" rx="3" fill="#0d9488"></rect>

    <path d="M45 106 H315" stroke="currentColor" opacity=".5"></path>
  </svg><div class="d-title" style="font-size:1.14em">异步 I/O 交错执行示意</div><svg viewBox="0 0 320 115" width="100%">

      <text x="0" y="24" font-size="10" fill="currentColor">请求 1</text>
      <rect x="47" y="10" width="18" height="20" rx="3" fill="#2563eb"></rect>
      <rect x="65" y="10" width="135" height="20" rx="3" fill="#d9770645"></rect>
      <rect x="200" y="10" width="18" height="20" rx="3" fill="#0d9488"></rect>

      <text x="0" y="55" font-size="10" fill="currentColor">请求 2</text>
      <rect x="71" y="41" width="18" height="20" rx="3" fill="#2563eb"></rect>
      <rect x="89" y="41" width="135" height="20" rx="3" fill="#d9770645"></rect>
      <rect x="224" y="41" width="18" height="20" rx="3" fill="#0d9488"></rect>

      <text x="0" y="86" font-size="10" fill="currentColor">请求 3</text>
      <rect x="95" y="72" width="18" height="20" rx="3" fill="#2563eb"></rect>
      <rect x="113" y="72" width="135" height="20" rx="3" fill="#d9770645"></rect>
      <rect x="248" y="72" width="18" height="20" rx="3" fill="#0d9488"></rect>

    <path d="M45 106 H315" stroke="currentColor" opacity=".5"></path>
  </svg><div class="d-row" style="flex-wrap:wrap;gap:calc(var(--d-unit)*3);"><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#2563eb;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">发起操作</div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#d9770645;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">等待 I/O</div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#0d9488;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">处理结果</div></div></div><div class="d-caption">概念示意，不代表实际性能测试结果。同步接口也可以通过线程等方式并发处理。</div></div>
```

异步编程的优势在于：当一个任务等待网络响应时，可以让出执行机会给其他任务。

但仅仅在函数前面加上 `async`，不会让所有内部操作自动变成非阻塞操作。

例如：

```python
import time

async def bad_example():
    time.sleep(5)
```

`time.sleep()` 仍然是阻塞调用。

正确的异步等待示例：

```python
import asyncio

async def good_example():
    await asyncio.sleep(5)
```

本课业务逻辑简单，使用同步 `def` 即可。后续接入模型 SDK 时，我们再讨论同步客户端和异步客户端的选择。

## 十三、为什么不能让 HTTP 请求无限等待？

假设一个企业研究 Agent 需要执行以下任务：

| 子任务 | 假设耗时 |
|---|---|
| 查询企业数据库 | 3秒 |
| 搜索相关资料 | 15秒 |
| 调用模型分析 | 20秒 |
| 生成报告 | 10秒 |
| 合计 | 48秒 |

如果直接使用一个 HTTP 请求等待所有任务完成，可能遇到客户端超时、网关超时、用户关闭页面、重复提交等问题。

因此，复杂 Agent 通常需要考虑异步任务架构。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">短任务：同步请求响应</div><div class="d-row" style="align-items:center;"><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">客户端</p></div><span class="d-icon" style="color:var(--d-t2);">↕️</span><div class="d-box d-col d-center" style="background:#2563eb12;border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">Agent API</p></div><span class="d-icon" style="color:var(--d-t2);">↕️</span><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">执行结果</p></div></div><div class="d-caption">客户端等待任务完成后获得最终结果。</div><hr class="d-divider"/><div class="d-title" style="font-size:1.14em">长任务：异步任务模式</div><div class="d-row" style="align-items:center;"><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">客户端</p></div><span class="d-icon" style="color:var(--d-t2);">→</span><div class="d-box d-col d-center" style="background:#2563eb12;border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">Agent API</p></div><span class="d-icon" style="color:var(--d-t2);">→</span><div class="d-box d-col d-center" style="background:#d9770615;border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">任务队列</p></div></div><div class="d-row" style="justify-content:end;"><span class="d-icon" style="color:var(--d-t2);">↓</span><div style="flex:1;min-width:4px"></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">状态查询</p></div><span class="d-icon" style="color:var(--d-t2);">←</span><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">状态存储</p></div><span class="d-icon" style="color:var(--d-t2);">←</span><div class="d-box d-col d-center" style="background:#0d948815;border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">Worker</p></div></div><div class="d-caption">客户端先获得任务ID，再查询状态或订阅执行结果。</div></div>
```

典型的异步任务接口可能是：

```http
POST /runs
```

返回：

```json
{
  "run_id": "run-001",
  "status": "PENDING"
}
```

然后查询：

```http
GET /runs/run-001
```

这种模式将在后续任务队列、状态持久化和异步执行课程中真正实现。

今天的 `/runs` 仍然是同步完成后返回结果的接口。

## 十四、自动化测试

文件：`test_api.py`

```python
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health():
    assert client.get("/health").json() == {
        "status": "ok"
    }

def test_run():
    r = client.post(
        "/runs",
        json={"goal": "分析工单"}
    )

    assert r.status_code == 200

    d = r.json()

    assert d["total"] == 6
    assert d["high_risk"] == 2

    assert sum(
        d["categories"].values()
    ) == d["total"]

    assert d["run_id"]

def test_invalid():
    for body in (
        {},
        {"goal": "退款"},
        {"goal": "分析工单", "admin": True}
    ):
        assert client.post(
            "/runs",
            json=body
        ).status_code == 422

def test_openapi():
    schema = client.get(
        "/openapi.json"
    ).json()

    assert "/runs" in schema["paths"]
```

FastAPI 提供的 `TestClient` 可以在测试过程中直接调用应用，而不需要提前启动一个独立的 HTTP 服务。

执行：

```bash
python -m pytest -q
```

### 本次实际测试结果

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-title" style="font-size:1.28em">4 / 4 测试通过</div><div class="d-caption">实际执行结果 · 2026-12-13</div></div></div>
```

....                         [100%]
4 passed in 0.36s

```widget
<div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><div class="d-caption">PASS</div></div>
```

```widget
<div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><div class="d-caption">PASS</div></div>
```

```widget
<div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><div class="d-caption">PASS</div></div>
```

```widget
<div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><div class="d-caption">PASS</div></div>
```

本次确实执行了上述源码和测试，而不是仅给出预期结果。

不过，这些测试属于进程内 API 测试，尚未进行真实网络压力测试、并发测试或生产环境部署验证。

## 十五、企业级 Agent API 应该具备哪些能力？

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:#2563eb12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>企业业务系统</strong></p></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="background:#2563eb0c;border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><p class="d-p"><strong>接入层</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">本课初步实现</div></div><span style="font-size:.86em;">HTTP API / 请求校验 / 身份认证</span></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="background:#0d94880c;border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><p class="d-p"><strong>业务服务层</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">后续逐步完善</div></div><span style="font-size:.86em;">任务管理 / 业务权限 / 执行预算</span></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="background:#7c3aed0c;border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><p class="d-p"><strong>Agent Runtime</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">后续逐步完善</div></div><span style="font-size:.86em;">Planner / Executor / 状态机</span></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="background:#d977060c;border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><p class="d-p"><strong>能力适配层</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">后续逐步完善</div></div><span style="font-size:.86em;">Model Gateway / Tools / MCP</span></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="background:#64748b0c;border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><p class="d-p"><strong>基础设施层</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">后续逐步完善</div></div><span style="font-size:.86em;">数据库 / 队列 / 缓存 / 日志</span></div><div class="d-caption">企业 Agent 服务参考分层架构</div></div>
```

当前项目与生产环境的差距：

| 能力 | 当前状态 |
|---|---|
| HTTP API | 已实现并测试 |
| 请求模型校验 | 已实现并测试 |
| 响应数据模型 | 已实现 |
| OpenAPI | 已实现并测试 |
| 模拟业务服务 | 已实现并测试 |
| 真实模型接入 | 未实现 |
| 第21课执行器集成 | 未实现 |
| SQLite 执行记录 | 未接入本课服务 |
| 身份认证 | 未实现 |
| 租户隔离 | 未实现 |
| 异步任务队列 | 未实现 |
| 日志与 Trace | 未实现 |
| 限流与成本控制 | 未实现 |
| 灰度发布与回滚 | 未实现 |

今天的实践只建立了服务接入层与独立业务服务之间的边界。

不要因为能够访问 Swagger UI，就认为已经完成了一个生产级 Agent 系统。

## 十六、每日作业与验收标准

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第22课作业验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/8</div></div><div class="d-box d-bar" style="background:#88888825;height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：创建独立 Python 虚拟环境**
      <div class="d-caption">which python 指向项目 .venv/bin/python。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：启动 FastAPI 服务**
      <div class="d-caption">访问 /health 返回 HTTP 200。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：完成合法工单分析请求**
      <div class="d-caption">返回6条工单、2条高风险工单，分类数量之和等于总数。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证非法请求**
      <div class="d-caption">缺少字段、非法目标和额外字段均返回422。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：查看自动接口文档**
      <div class="d-caption">能够在 /docs 中执行 POST /runs。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行自动化测试**
      <div class="d-caption">4项基础测试全部通过。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c7" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：增加风险比例字段**
      <div class="d-caption">返回 high_risk_ratio，当前数据约为0.3333，并增加测试。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c8" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：集成第21课 Executor**
      <div class="d-caption">将 Mock 业务函数替换为上一课执行器适配层，保留请求校验与执行预算。</div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-copy-text="第22课作业验收记录
- [ ] 创建独立 Python 虚拟环境：which python 指向项目 .venv/bin/python。
- [ ] 启动 FastAPI 服务：访问 /health 返回 HTTP 200。
- [ ] 完成合法工单分析请求：返回6条工单、2条高风险工单，分类数量之和等于总数。
- [ ] 验证非法请求：缺少字段、非法目标和额外字段均返回422。
- [ ] 查看自动接口文档：能够在 /docs 中执行 POST /runs。
- [ ] 运行自动化测试：4项基础测试全部通过。
- [ ] 增加风险比例字段：返回 high_risk_ratio，当前数据约为0.3333，并增加测试。
- [ ] 集成第21课 Executor：将 Mock 业务函数替换为上一课执行器适配层，保留请求校验与执行预算。"><span class="d-icon" style="font-size:0.9em;">⧉</span> 复制验收记录</button></div>
```

本次课程代码测试通过，不代表你的课后作业已经完成。实际学习状态仍然需要根据你提交的运行结果确认。

## 十七、课后自测

提交自测

## 十八、本课核心知识总结

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:#2563eb15;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Agent API 服务化</div></div><svg viewBox="0 0 320 30" width="100%">
    <path d="M160 0 V12 H53 V30 M160 12 V30 M160 12 H267 V30" stroke="currentColor" opacity=".5" fill="none"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **工程环境**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Python</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">venv</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">依赖管理</span></div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **Web 接入**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Uvicorn</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">ASGI</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">FastAPI</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Pydantic</span></div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **工程原则**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">分层解耦</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">输入校验</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">接口契约</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">自动化测试</span></div>

        </div>
      </div></div></div>
```

如果今天只记住一个知识点，那就是：

**Agent 是业务能力，FastAPI 是接入方式。两者应该解耦，而不是把所有 Agent 逻辑都写在 HTTP 路由函数里面。**

## 十九、参考资料与版本核验

本次于2026年12月13日检索了 FastAPI 官方教程，并在实际安装的依赖环境中执行了课程源码测试。

```widget
<div class="d-box" style=""><div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="https://fastapi.tiangolo.com/tutorial/first-steps/" target="_blank" rel="noopener">FastAPI — First Steps</a></strong></p><div class="d-caption">应用实例、路由、启动服务、OpenAPI 文档。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="https://fastapi.tiangolo.com/tutorial/body/" target="_blank" rel="noopener">FastAPI — Request Body</a></strong></p><div class="d-caption">Pydantic 请求模型、数据解析与校验。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="https://fastapi.tiangolo.com/tutorial/testing/" target="_blank" rel="noopener">FastAPI — Testing</a></strong></p><div class="d-caption">TestClient、HTTPX 与自动化测试。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="https://docs.python.org/3/library/venv.html" target="_blank" rel="noopener">Python — venv</a></strong></p><div class="d-caption">Python 虚拟环境延伸阅读。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="https://asgi.readthedocs.io/en/latest/specs/main.html" target="_blank" rel="noopener">ASGI Specification</a></strong></p><div class="d-caption">ASGI 接口规范延伸阅读。</div></div></div></div>
```

## 参考答案

| 题号 | 答案 | 核心知识点 |
|---|---|---|
| 1 | B | Python 依赖环境隔离 |
| 2 | C | ASGI Server 职责 |
| 3 | C | 请求数据校验 |
| 4 | B | 异步与阻塞操作 |
| 5 | A | 软件工程分层与解耦 |
