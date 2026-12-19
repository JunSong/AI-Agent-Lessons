---
lesson: 80
week: 12
day: 3
title: "企业知识库与业务系统集成"
duration: "70分钟"
license: CC-BY-NC-SA-4.0
---
# 第 80 课：企业知识库与业务系统集成
W12 Day3 · AI Agent 从零到企业实战 · 2026年12月16日

上一课，我们完成了毕业项目 OpsAgent 的需求分析、权限矩阵与验收标准设计。今天正式进入工程开发阶段，解决企业 Agent 如何获取业务数据、理解业务知识，以及如何安全地将这些信息提供给大模型的问题。

今天的实践代码已实际运行验证，源码以代码块形式给出，请按上文步骤创建文件。

```widget
<div class="d-row" style="align-items:center;"><p class="d-p"><strong>课程推送进度</strong></p><div style="flex:1;min-width:4px"></div><div class="d-title" style="font-size:1.28em">80 / 84</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">📄</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>第80课 Markdown 课程文档</strong></p><div class="d-caption">包含理论、Mermaid 图解、完整源码、测试及作业</div></div><button class="d-btn d-btn-outline" type="button" >下载</button></div>
```

---

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">🗂️</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>OpsAgent 实践工程包</strong></p><div class="d-caption">Markdown + Python 源码 + 单元测试</div></div><button class="d-btn d-btn-outline" type="button" >下载</button></div>
```

## 一、学习目标

预计学习时间：70分钟。

| 学习目标 | 时间 |
|---|---|
| 理解企业知识库、业务数据库和实时 API 的区别与集成原理 | 25分钟 |
| 掌握统一工具接口、证据结构和数据权限控制 | 25分钟 |
| 实现并测试 OpsAgent 的数据集成模块 | 20分钟 |

## 二、为什么企业 Agent 必须集成业务系统？

### 2.1 大模型本身并不了解你的企业

假设公司内部有一个 IT 运维助手，工程师向它提出问题：

> 今天上午，订单系统为什么出现大量数据库连接超时？

如果只是调用大模型 API，大模型可能会告诉你数据库连接超时的常见原因，例如连接池耗尽、数据库负载过高、网络异常或者连接未及时释放。

这些回答可能具有参考价值，但它们不能证明你的企业今天究竟发生了什么。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 285" width="100%">
    <rect x="80" y="5" width="180" height="38" rx="6" fill="#64748b" fill-opacity=".09" stroke="#64748b"></rect>
    <text x="170" y="28" font-size="12" text-anchor="middle" fill="currentColor">订单系统为什么连接超时？</text>
    <path d="M170 43 V62 H80 V80 M170 62 H260 V80" stroke="#94a3b8" fill="none"></path>
    <rect x="5" y="80" width="150" height="45" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="80" y="99" font-size="12" text-anchor="middle" font-weight="bold" fill="#d97706">普通 LLM</text>
    <text x="80" y="115" font-size="10" text-anchor="middle" fill="currentColor">依赖已有知识与输入</text>
    <rect x="185" y="80" width="150" height="45" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
    <text x="260" y="99" font-size="12" text-anchor="middle" font-weight="bold" fill="#2563eb">企业 Agent</text>
    <text x="260" y="115" font-size="10" text-anchor="middle" fill="currentColor">调用授权业务工具</text>
    <path d="M80 125 V145 M260 125 V145" stroke="#94a3b8"></path>
    <rect x="5" y="145" width="150" height="82" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".05"></rect>

      <text x="80" y="167" font-size="11" text-anchor="middle" fill="currentColor">连接池可能耗尽</text>

      <text x="80" y="188" font-size="11" text-anchor="middle" fill="currentColor">网络可能异常</text>

      <text x="80" y="209" font-size="11" text-anchor="middle" fill="currentColor">数据库可能过载</text>

    <rect x="185" y="145" width="150" height="82" rx="5" stroke="#059669" fill="#059669" fill-opacity=".06"></rect>

      <text x="260" y="167" font-size="11" text-anchor="middle" fill="currentColor">监控：连接池100%</text>

      <text x="260" y="188" font-size="11" text-anchor="middle" fill="currentColor">工单：曾发生连接泄漏</text>

      <text x="260" y="209" font-size="11" text-anchor="middle" fill="currentColor">知识库：检查连接释放</text>

    <text x="80" y="251" font-size="12" text-anchor="middle" fill="#d97706">通用知识与可能性</text>
    <text x="260" y="251" font-size="12" text-anchor="middle" fill="#059669">企业证据与分析</text>
    <text x="170" y="278" font-size="10" text-anchor="middle" fill="currentColor">右侧数据均为教学模拟数据</text>
  </svg><div class="d-caption">图1：企业 Agent 的价值不仅来自模型能力，还来自获取真实业务信息的能力。</div></div>
```

大模型可以提供分析能力，但企业业务系统才是许多业务事实的权威来源。

这也是为什么一个真正能够落地的企业 Agent，不能只是一个套着聊天界面的大模型 API。

### 2.2 企业 Agent 的能力组成

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 210" width="100%">

      <rect x="4" y="8" width="104" height="65" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
      <text x="56" y="34" font-size="12" font-weight="bold" text-anchor="middle" fill="#7c3aed">大语言模型</text>
      <text x="56" y="53" font-size="11" text-anchor="middle" fill="currentColor">理解与推理</text>
      <path d="M56 73 V93 H170 V112" stroke="#94a3b8" fill="none"></path>

      <rect x="118" y="8" width="104" height="65" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
      <text x="170" y="34" font-size="12" font-weight="bold" text-anchor="middle" fill="#2563eb">企业数据</text>
      <text x="170" y="53" font-size="11" text-anchor="middle" fill="currentColor">知识与事实</text>
      <path d="M170 73 V93 H170 V112" stroke="#94a3b8" fill="none"></path>

      <rect x="232" y="8" width="104" height="65" rx="6" stroke="#0891b2" fill="#0891b2" fill-opacity=".08"></rect>
      <text x="284" y="34" font-size="12" font-weight="bold" text-anchor="middle" fill="#0891b2">业务工具</text>
      <text x="284" y="53" font-size="11" text-anchor="middle" fill="currentColor">查询与执行</text>
      <path d="M284 73 V93 H170 V112" stroke="#94a3b8" fill="none"></path>

    <rect x="35" y="112" width="270" height="45" rx="6" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
    <text x="170" y="130" font-size="13" font-weight="bold" text-anchor="middle" fill="#059669">Agent 编排与控制层</text>
    <text x="170" y="146" font-size="10" text-anchor="middle" fill="currentColor">任务状态、工具调度、权限、人工审核</text>
    <path d="M170 157 V174" stroke="#94a3b8"></path>
    <rect x="65" y="174" width="210" height="30" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="170" y="193" font-size="12" text-anchor="middle" fill="currentColor">完成具体企业业务任务</text>
  </svg><div class="d-caption">图2：企业 Agent 的核心能力组成。</div></div>
```

从软件架构的角度理解，大模型更接近一个具备语言理解与推理能力的组件，而不是整个应用系统。

企业 Agent 的开发工作，很大一部分实际上是传统软件工程与 AI 能力的结合。

## 三、认识企业的三类数据源

### 3.1 非结构化知识：企业知识库

企业内部通常存在大量文档，例如操作手册、产品说明书、技术方案、规章制度、故障处理指南和历史会议纪要。

这些内容通常以 Markdown、PDF、Word 或网页的形式存在。

它们主要回答的是：**按照企业已有知识，这类问题通常应该怎么处理？**

典型接入方式是 RAG。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 220" width="100%">
    <text x="8" y="15" font-size="11" font-weight="bold" fill="#2563eb">离线知识处理</text>

      <rect x="5" y="30" width="75" height="40" rx="4" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="42.5" y="54" font-size="10" text-anchor="middle" fill="currentColor">企业文档</text>
      <path d="M80 50 h10" stroke="#94a3b8"></path>

      <rect x="90" y="30" width="75" height="40" rx="4" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="127.5" y="54" font-size="10" text-anchor="middle" fill="currentColor">文档分块</text>
      <path d="M165 50 h10" stroke="#94a3b8"></path>

      <rect x="175" y="30" width="75" height="40" rx="4" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="212.5" y="54" font-size="10" text-anchor="middle" fill="currentColor">Embedding</text>
      <path d="M250 50 h10" stroke="#94a3b8"></path>

      <rect x="260" y="30" width="75" height="40" rx="4" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="297.5" y="54" font-size="10" text-anchor="middle" fill="currentColor">向量索引</text>

    <path d="M302 70 V110" stroke="#2563eb" stroke-dasharray="4 3"></path>
    <text x="8" y="100" font-size="11" font-weight="bold" fill="#059669">在线查询</text>

      <rect x="5" y="115" width="75" height="40" rx="4" stroke="#059669" fill="#059669" fill-opacity=".07"></rect>
      <text x="42.5" y="139" font-size="10" text-anchor="middle" fill="currentColor">用户问题</text>
      <path d="M80 135 h10" stroke="#94a3b8"></path>

      <rect x="90" y="115" width="75" height="40" rx="4" stroke="#059669" fill="#059669" fill-opacity=".07"></rect>
      <text x="127.5" y="139" font-size="10" text-anchor="middle" fill="currentColor">检索请求</text>
      <path d="M165 135 h10" stroke="#94a3b8"></path>

      <rect x="175" y="115" width="75" height="40" rx="4" stroke="#059669" fill="#059669" fill-opacity=".07"></rect>
      <text x="212.5" y="139" font-size="10" text-anchor="middle" fill="currentColor">相关证据</text>
      <path d="M250 135 h10" stroke="#94a3b8"></path>

      <rect x="260" y="115" width="75" height="40" rx="4" stroke="#059669" fill="#059669" fill-opacity=".07"></rect>
      <text x="297.5" y="139" font-size="10" text-anchor="middle" fill="currentColor">LLM生成</text>

    <path d="M302 110 H212 V115" stroke="#2563eb" fill="none" stroke-dasharray="4 3"></path>
    <path d="M302 155 V177 H170 V185" stroke="#94a3b8" fill="none"></path>
    <rect x="85" y="185" width="170" height="30" rx="5" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
    <text x="170" y="204" font-size="11" text-anchor="middle" fill="currentColor">带引用来源的回答</text>
  </svg><div class="d-caption">图3：典型向量检索式 RAG。实际 RAG 也可以使用关键词或混合检索。</div></div>
```

RAG 不需要每次都重新训练大模型，而是将检索到的相关知识放入模型的上下文中。

它解决了企业知识更新频繁、模型训练成本高以及知识需要引用溯源等问题，但检索到的文档也可能过期或者错误，因此 RAG 并不能彻底消除幻觉。

### 3.2 结构化数据：企业业务数据库

企业的核心业务数据往往存储在 MySQL、PostgreSQL、Oracle 等数据库中。

例如：

| 工单ID | 租户 | 服务 | 故障类型 | 状态 |
|---|---|---|---|---|
| T001 | A | 订单服务 | 连接超时 | 已关闭 |
| T002 | A | 支付服务 | 请求异常 | 处理中 |
| T003 | B | 订单服务 | 内存异常 | 已关闭 |

这类数据具有明确的结构，适合通过 SQL 或封装好的业务 API 进行查询。

如果用户问的是本月有多少故障工单，就应该通过数据库进行准确统计，而不是让模型根据历史文档猜测。

### 3.3 动态数据：实时业务 API

实时数据通常具有较强的时效性。

例如监控指标、订单状态、库存数量、当前审批进度和服务器运行状态。

这类数据适合通过业务工具调用实时获取。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.5em;">📄</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>知识库</strong></p><div class="d-caption">应该怎么做？</div></div><span style="font-size:.86em;">RAG / Search</span></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.5em;">🗄️</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>业务数据库</strong></p><div class="d-caption">记录了什么？</div></div><span style="font-size:.86em;">SQL / API</span></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.5em;">📈</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>实时业务系统</strong></p><div class="d-caption">现在发生了什么？</div></div><span style="font-size:.86em;">Tool Calling</span></div></div>
```

三类数据并不是完全独立的。例如，业务 API 背后也可能连接数据库。但对于 Agent 的架构设计而言，区分它们的数据用途、时效性和访问方式非常重要。

## 四、RAG 与 Tool Calling 如何配合？

很多初学者容易认为，企业 Agent 只需要一个向量数据库就可以解决所有业务问题。

实际上，RAG 和 Tool Calling 解决的是不同层面的问题。

| 对比维度 | RAG | 业务工具调用 |
|---|---|---|
| 主要目的 | 获取相关知识 | 获取数据或执行操作 |
| 常见数据 | 文档、手册、知识文章 | 监控、订单、工单 |
| 查询方式 | 语义或关键词检索 | 结构化参数 |
| 数据时效 | 取决于知识索引更新 | 取决于业务接口 |
| 输出 | 相关文档片段 | 结构化业务结果 |
| 权限要求 | 文档级访问权限 | 接口及资源级权限 |

两者并不互斥。知识库检索本身也可以被封装为一个 Agent 工具。

### 4.1 OpsAgent 故障分析示例

工程师提交数据库连接超时工单，系统可以按以下方式收集信息。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 340" width="100%">
    <rect x="55" y="5" width="230" height="38" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="170" y="29" font-size="12" text-anchor="middle" fill="currentColor">分析数据库连接超时</text>
    <path d="M170 43 V63" stroke="#94a3b8"></path>
    <rect x="55" y="63" width="230" height="40" rx="5" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
    <text x="170" y="88" font-size="12" text-anchor="middle" fill="currentColor">Agent 生成查询计划</text>
    <path d="M170 103 V125 H57 V143 M170 125 H283 V143 M170 125 V143" stroke="#94a3b8" fill="none"></path>

      <rect x="4" y="143" width="106" height="55" rx="5" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".07"></rect>
      <text x="57" y="165" font-size="12" text-anchor="middle" fill="#7c3aed">知识库</text>
      <text x="57" y="184" font-size="10" text-anchor="middle" fill="currentColor">处理指南</text>
      <path d="M57 198 V218 H170 V235" stroke="#94a3b8" fill="none"></path>

      <rect x="117" y="143" width="106" height="55" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="170" y="165" font-size="12" text-anchor="middle" fill="#2563eb">历史工单</text>
      <text x="170" y="184" font-size="10" text-anchor="middle" fill="currentColor">相似故障</text>
      <path d="M170 198 V218 H170 V235" stroke="#94a3b8" fill="none"></path>

      <rect x="230" y="143" width="106" height="55" rx="5" stroke="#0891b2" fill="#0891b2" fill-opacity=".07"></rect>
      <text x="283" y="165" font-size="12" text-anchor="middle" fill="#0891b2">监控系统</text>
      <text x="283" y="184" font-size="10" text-anchor="middle" fill="currentColor">当前指标</text>
      <path d="M283 198 V218 H170 V235" stroke="#94a3b8" fill="none"></path>

    <rect x="45" y="235" width="250" height="40" rx="5" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
    <text x="170" y="260" font-size="12" text-anchor="middle" fill="currentColor">统一证据集合 Evidence</text>
    <path d="M170 275 V294" stroke="#94a3b8"></path>
    <rect x="45" y="294" width="250" height="40" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
    <text x="170" y="319" font-size="12" text-anchor="middle" fill="currentColor">模型综合分析 → 人工审核</text>
  </svg><div class="d-caption">图4：多数据源协同分析。图中省略了每次工具调用前的权限校验。</div></div>
```

这里需要特别注意：历史工单中曾发生连接泄漏，并不代表当前故障也是连接泄漏。

历史数据提供的是分析线索，实时监控提供的是观测事实，最终根因仍需要进一步验证。

## 五、企业 Agent 数据集成架构

### 5.1 为什么不能让模型直接连接数据库？

假设我们直接提供一个工具：

```text
execute_sql(sql: str)
```

模型可以生成任意 SQL，然后交给数据库执行。

这种设计虽然灵活，但会带来严重的工程风险，包括越权查询、跨租户数据泄露、意外修改数据、大规模查询导致性能问题，以及难以审计实际业务行为。

更合理的方式是提供具有明确业务语义的受限接口。

```python
search_runbooks(keyword)
get_ticket_history(service_id)
get_service_metrics(service_id)
```

模型负责选择工具和提供业务参数，工具执行层负责验证权限、查询范围、参数合法性以及数据访问方式。

### 5.2 分层架构

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 400" width="100%">

      <rect x="25" y="5" width="290" height="45" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="170" y="23" font-size="12" font-weight="bold" text-anchor="middle" fill="#64748b">Application Layer</text>
      <text x="170" y="39" font-size="10" text-anchor="middle" fill="currentColor">工单 API / 用户身份认证</text>
      <path d="M170 50 v15" stroke="#94a3b8"></path>

      <rect x="25" y="65" width="290" height="45" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".07"></rect>
      <text x="170" y="83" font-size="12" font-weight="bold" text-anchor="middle" fill="#7c3aed">Agent Layer</text>
      <text x="170" y="99" font-size="10" text-anchor="middle" fill="currentColor">模型推理 / 任务规划</text>
      <path d="M170 110 v15" stroke="#94a3b8"></path>

      <rect x="25" y="125" width="290" height="45" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="170" y="143" font-size="12" font-weight="bold" text-anchor="middle" fill="#2563eb">Tool Gateway</text>
      <text x="170" y="159" font-size="10" text-anchor="middle" fill="currentColor">工具白名单 / 参数校验 / 审计</text>
      <path d="M170 170 v15" stroke="#94a3b8"></path>

      <rect x="25" y="185" width="290" height="45" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".07"></rect>
      <text x="170" y="203" font-size="12" font-weight="bold" text-anchor="middle" fill="#d97706">Policy Layer</text>
      <text x="170" y="219" font-size="10" text-anchor="middle" fill="currentColor">租户隔离 / 服务访问权限</text>
      <path d="M170 230 v15" stroke="#94a3b8"></path>

    <path d="M170 245 H57 V265 M170 245 H283 V265 M170 245 V265" stroke="#94a3b8" fill="none"></path>

      <rect x="4" y="265" width="106" height="48" rx="5" stroke="#0891b2" fill="#0891b2" fill-opacity=".08"></rect>
      <text x="57" y="284" font-size="11" text-anchor="middle" font-weight="bold" fill="#0891b2">KB Adapter</text>
      <text x="57" y="300" font-size="10" text-anchor="middle" fill="currentColor">知识检索</text>
      <path d="M57 313 v18" stroke="#94a3b8"></path>

      <rect x="117" y="265" width="106" height="48" rx="5" stroke="#0891b2" fill="#0891b2" fill-opacity=".08"></rect>
      <text x="170" y="284" font-size="11" text-anchor="middle" font-weight="bold" fill="#0891b2">SQL Adapter</text>
      <text x="170" y="300" font-size="10" text-anchor="middle" fill="currentColor">业务查询</text>
      <path d="M170 313 v18" stroke="#94a3b8"></path>

      <rect x="230" y="265" width="106" height="48" rx="5" stroke="#0891b2" fill="#0891b2" fill-opacity=".08"></rect>
      <text x="283" y="284" font-size="11" text-anchor="middle" font-weight="bold" fill="#0891b2">API Adapter</text>
      <text x="283" y="300" font-size="10" text-anchor="middle" fill="currentColor">监控接口</text>
      <path d="M283 313 v18" stroke="#94a3b8"></path>

      <rect x="4" y="331" width="106" height="36" rx="5" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
      <text x="57" y="353" font-size="11" text-anchor="middle" fill="currentColor">知识库</text>

      <rect x="117" y="331" width="106" height="36" rx="5" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
      <text x="170" y="353" font-size="11" text-anchor="middle" fill="currentColor">业务数据库</text>

      <rect x="230" y="331" width="106" height="36" rx="5" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
      <text x="283" y="353" font-size="11" text-anchor="middle" fill="currentColor">监控平台</text>

    <text x="170" y="390" font-size="11" text-anchor="middle" fill="currentColor">数据源可以替换，安全边界必须保留</text>
  </svg><div class="d-caption">图5：OpsAgent 数据集成目标架构。</div></div>
```

对于具有软件开发经验的学习者，这里可以借鉴传统的 Adapter Pattern（适配器模式）。

Agent 层不需要关心底层使用 SQLite、MySQL、Elasticsearch 还是向量数据库。只要工具接口和返回结构保持稳定，就可以替换底层实现。

这种设计也有利于 Mock 测试和后续系统扩展。

## 六、统一证据数据结构

### 6.1 为什么需要 Evidence？

假设三个工具分别返回如下结果：

```text
知识库：一段 Markdown 文本
历史工单：一个 JSON 数组
监控系统：Prometheus 查询结果
```

如果直接将这些原始结果全部拼接进 Prompt，模型不仅需要理解不同的数据格式，还难以稳定地引用信息来源。

因此，我们可以定义统一的证据对象。

```python
@dataclass(frozen=True)
class Evidence:
    source: str
    id: str
    observed_at: str
    text: str
```

| 字段 | 含义 |
|---|---|
| source | 数据来源 |
| id | 来源范围内的证据标识 |
| observed_at | 观测或记录时间 |
| text | 提供给模型的证据内容 |

生产环境还应该增加租户范围、文档版本、原始引用、采集窗口、数据单位及结构化数值等字段。

### 6.2 一个完整的证据集合

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;">📖</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>K1 · 知识库证据</strong></p><p class="d-p">连接超时：检查连接池和连接释放逻辑。</p><div class="d-caption">用途：提供排查方法</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;">🕰️</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>T1 · 历史工单证据</strong></p><p class="d-p">历史连接超时：曾发现连接未释放。</p><div class="d-caption">用途：提供可能的原因</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;">📈</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>M1 · 模拟监控证据</strong></p><div class="d-title" style="font-size:1.55em">100%</div><div class="d-caption">连接池使用率 · 模拟数据</div></div></div></div>
```

基于这三条证据，Agent 可以生成如下分析：

| 分类 | 分析内容 |
|---|---|
| 观测事实 | 模拟监控显示连接池使用率100%，引用 M1 |
| 故障假设 | 可能存在连接未释放问题，参考 T1 |
| 排查建议 | 检查连接池配置及连接释放逻辑，参考 K1 |
| 不确定性 | 尚未确认连接泄漏是否为当前根因 |
| 后续动作 | 提交运维工程师审核 |

这种方式比直接生成一段没有引用的故障分析报告更加容易验证。

## 七、租户隔离：企业数据集成的核心安全问题

假设我们的 Agent 是一个 SaaS 服务，同时为企业 A 和企业 B 提供服务。

两个企业都有名为 `db` 的数据库服务。

如果 Agent 仅根据服务名称进行查询，就可能返回两个企业的数据。

### 7.1 正确与错误的查询方式

错误方式：

```sql
SELECT * FROM records
WHERE service = ?
```

正确方式：

```sql
SELECT * FROM records
WHERE tenant = ?
AND service = ?
```

但这里还有一个更加重要的问题：`tenant` 应该由谁提供？

答案是经过认证的服务端身份上下文，而不是大模型。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 270" width="100%">
    <rect x="15" y="5" width="145" height="38" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
    <text x="87" y="28" font-size="12" text-anchor="middle" fill="currentColor">企业 A 用户</text>
    <rect x="180" y="5" width="145" height="38" rx="5" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
    <text x="252" y="28" font-size="12" text-anchor="middle" fill="currentColor">企业 B 用户</text>
    <path d="M87 43 V62 H170 V78 M252 43 V62 H170" stroke="#94a3b8" fill="none"></path>
    <rect x="40" y="78" width="260" height="45" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="170" y="96" font-size="12" font-weight="bold" text-anchor="middle" fill="#d97706">认证与权限控制层</text>
    <text x="170" y="112" font-size="10" text-anchor="middle" fill="currentColor">服务端绑定可信 tenant_id</text>
    <path d="M170 123 V145 H87 V165 M170 145 H252 V165" stroke="#94a3b8" fill="none"></path>

      <rect x="10" y="165" width="150" height="65" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
      <text x="85" y="190" font-size="12" text-anchor="middle" font-weight="bold" fill="#2563eb">租户 A 数据</text>
      <text x="85" y="210" font-size="11" text-anchor="middle" fill="currentColor">独立授权查询范围</text>

      <rect x="180" y="165" width="150" height="65" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
      <text x="255" y="190" font-size="12" text-anchor="middle" font-weight="bold" fill="#7c3aed">租户 B 数据</text>
      <text x="255" y="210" font-size="11" text-anchor="middle" fill="currentColor">独立授权查询范围</text>

    <path d="M160 197 H180" stroke="#dc2626" stroke-width="2" stroke-dasharray="3 3"></path>
    <circle cx="170" cy="197" r="9" fill="#dc2626"></circle>
    <path d="M165 202 L175 192" stroke="white" stroke-width="2"></path>
    <text x="170" y="254" font-size="11" text-anchor="middle" fill="#dc2626">禁止未经授权的跨租户访问</text>
  </svg><div class="d-caption">图6：权限必须在数据检索之前确定。</div></div>
```

Python 官方文档建议通过 SQL 参数绑定传递变量，而不是使用字符串拼接构造查询。

不过，参数绑定和租户隔离是两种不同的安全机制：

参数绑定防止用户输入被解释为 SQL 语法；租户过滤和资源授权决定用户究竟能够访问哪些数据。

两者缺一不可。

### 7.2 交互式权限验证实验

下面模拟一个只读业务工具。你可以尝试修改请求参数，观察权限控制层如何处理。

企业数据访问模拟器
身份由模拟认证层提供，不属于模型可修改的工具参数。
已认证的用户身份

- 租户 A

- 租户 B

请求访问的服务

- db（已授权）

- web（未授权）

检索关键词

```widget
<div class="d-row" style="flex-wrap:wrap;"><button class="d-btn d-btn-outline" type="button"  data-bsid="b1">正常关键词</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b2">模拟 SQL 注入</button></div>
```

- 模拟监控接口超时

---

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">🛡️</span><p class="d-p"><strong>权限校验通过</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">租户 </div></div>
```

mock_metrics · M1
**连接池使用率 %**

返回证据数量：

建议你重点观察三个实验：切换租户、访问未授权服务、模拟监控超时。

一个可靠的 Agent 不仅要能够获取数据，还必须能够正确拒绝访问和处理数据缺失。

## 八、代码实践：实现 OpsAgent 数据集成层

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.5em;color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>本次源码已实际运行</strong></p><div class="d-caption">Python 3.13.5 · SQLite 3.46.1 · 7项单元测试全部通过</div></div></div>
```

### 8.1 实践环境

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 数据库 | SQLite |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 知识库 | SQLite 模拟文档 |
| 监控系统 | 可替换 Mock 函数 |
| 大模型 | 下一课接入 |

本课刻意不引入 LangChain、LangGraph、FastAPI 和向量数据库。因为今天的学习重点是数据访问层，而不是框架的使用方法。

工程结构：

```text
day80/
├── integration.py
├── test_integration.py
└── Day80-企业知识库与业务系统集成.md
```

### 8.2 核心代码

创建 `integration.py`。

```python
import sqlite3
import json
from dataclasses import dataclass, asdict

@dataclass(frozen=True)
class Identity:
    tenant: str
    services: frozenset[str]

@dataclass(frozen=True)
class Evidence:
    source: str
    id: str
    observed_at: str
    text: str

STAMP = "2026-12-16T05:00:00Z"

def seed(db):
    db.execute("""
        CREATE TABLE records (
            tenant TEXT,
            service TEXT,
            kind TEXT,
            id TEXT,
            body TEXT,
            stamp TEXT,
            PRIMARY KEY(tenant, kind, id)
        )
    """)

    db.executemany(
        "INSERT INTO records VALUES (?, ?, ?, ?, ?, ?)",
        [
            (
                "a", "db", "kb", "K1",
                "连接超时：检查连接池和连接释放逻辑",
                STAMP,
            ),
            (
                "a", "db", "ticket", "T1",
                "历史连接超时：曾发现连接未释放",
                STAMP,
            ),
            (
                "b", "db", "kb", "K1",
                "连接超时：租户B内部资料",
                STAMP,
            ),
        ],
    )

    db.commit()
    db.execute("PRAGMA query_only=ON")

class Tools:
    def __init__(self, db, identity, metrics):
        self.db = db
        self.identity = identity
        self.metrics = metrics

    def collect(self, service, keyword):
        if service not in self.identity.services:
            raise PermissionError("service denied")

        if (
            not isinstance(keyword, str)
            or not 1 <= len(keyword.strip()) <= 80
        ):
            raise ValueError("invalid keyword")

        rows = self.db.execute(
            """
            SELECT kind, id, stamp, body
            FROM records
            WHERE tenant = ?
              AND service = ?
              AND instr(body, ?) > 0
            ORDER BY kind, id
            LIMIT 10
            """,
            (
                self.identity.tenant,
                service,
                keyword,
            ),
        ).fetchall()

        evidence = [Evidence(*r) for r in rows]
        errors = []

        try:
            evidence.append(
                self.metrics(
                    self.identity.tenant,
                    service,
                )
            )
        except (TimeoutError, KeyError):
            errors.append("metrics_unavailable")

        return {
            "evidence": [
                asdict(e) for e in evidence
            ],
            "errors": errors,
        }

def mock_metrics(tenant, service):
    values = {
        ("a", "db"): 100,
        ("b", "db"): 20,
    }

    return Evidence(
        "mock_metrics",
        "M1",
        STAMP,
        f"连接池使用率 {values[tenant, service]}%",
    )

if __name__ == "__main__":
    with sqlite3.connect(":memory:") as db:
        seed(db)

        tools = Tools(
            db,
            Identity("a", frozenset({"db"})),
            mock_metrics,
        )

        result = tools.collect("db", "连接超时")

        print(json.dumps(
            result,
            ensure_ascii=False,
            indent=2,
        ))
```

### 8.3 代码设计讲解

**Identity：可信身份上下文**

它保存当前租户和允许访问的服务集合。使用不可变数据类及 `frozenset`，可以减少程序运行期间意外修改身份信息的风险。

真实环境中，这个对象必须由认证与授权模块创建。本课通过硬编码身份模拟这一过程，并没有实现真正的用户认证。

**Evidence：统一证据对象**

不管底层数据来自数据库、知识库还是监控 API，都转换为统一结构，便于后续模型分析和引用溯源。

**Tools：受限工具执行层**

它首先检查服务访问权限，然后执行带有租户条件的参数化 SQL，最后调用监控接口并聚合证据。

**Mock Metrics：可替换数据适配器**

监控函数通过构造参数传入 `Tools`，而不是写死在查询逻辑中。这是依赖注入的一种简单应用，也让单元测试可以轻松模拟接口故障。

**query_only：连接级只读保护**

它可以阻止当前 SQLite 连接执行常规数据修改，但不能替代生产数据库的独立只读账号、数据库权限和网络隔离。

### 8.4 启动程序

按上文步骤创建代码文件后，进入工程目录：

```bash
python3 --version

python3 integration.py
```

本次实际运行得到以下结果：

```json
{
  "evidence": [
    {
      "source": "kb",
      "id": "K1",
      "observed_at": "2026-12-16T05:00:00Z",
      "text": "连接超时：检查连接池和连接释放逻辑"
    },
    {
      "source": "ticket",
      "id": "T1",
      "observed_at": "2026-12-16T05:00:00Z",
      "text": "历史连接超时：曾发现连接未释放"
    },
    {
      "source": "mock_metrics",
      "id": "M1",
      "observed_at": "2026-12-16T05:00:00Z",
      "text": "连接池使用率 100%"
    }
  ],
  "errors": []
}
```

这里的时间戳和业务数据均为固定模拟数据，不代表真实监控采集结果。

## 九、单元测试与安全验证

创建 `test_integration.py`。

```python
import sqlite3
import unittest

from integration import (
    Identity,
    Tools,
    seed,
    mock_metrics,
)

class Tests(unittest.TestCase):

    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        seed(self.db)

        self.addCleanup(self.db.close)

        self.tools = Tools(
            self.db,
            Identity("a", frozenset({"db"})),
            mock_metrics,
        )

    def test_normal(self):
        result = self.tools.collect("db", "连接超时")
        self.assertEqual(len(result["evidence"]), 3)

    def test_tenant(self):
        result = self.tools.collect("db", "连接超时")
        self.assertNotIn("租户B", str(result))

    def test_denied(self):
        with self.assertRaises(PermissionError):
            self.tools.collect("web", "超时")

    def test_literal(self):
        result = self.tools.collect(
            "db",
            "' OR 1=1 --",
        )

        self.assertEqual(
            len(result["evidence"]),
            1,
        )

    def test_timeout(self):
        def fail(*args):
            raise TimeoutError()

        self.tools.metrics = fail

        result = self.tools.collect(
            "db", "连接超时"
        )

        self.assertEqual(
            result["errors"],
            ["metrics_unavailable"],
        )

    def test_readonly(self):
        with self.assertRaises(
            sqlite3.OperationalError
        ):
            self.db.execute("DELETE FROM records")

    def test_empty(self):
        with self.assertRaises(ValueError):
            self.tools.collect("db", " ")
```

运行测试：

```bash
python3 -m unittest -v
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">本次实际测试结果</div><div class="d-title" style="font-size:1.55em">7 / 7 通过</div></div><span class="d-icon" style="color:#16a34a;">✅</span></div>
```

---

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span><div class="d-caption"></div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span><div class="d-caption"></div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span><div class="d-caption"></div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span><div class="d-caption"></div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span><div class="d-caption"></div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span><div class="d-caption"></div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span><div class="d-caption"></div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div>
```

---

实际运行耗时约 0.010 秒。仅为本地 Mock 单元测试，不代表真实业务接口性能或生产安全验收结果。

特别说明：SQL 注入测试中返回的一条证据来自独立的 Mock 监控工具，并不是数据库泄露了一条记录。

## 十、数据源异常时，Agent 应该如何处理？

传统软件中，一个接口调用失败可能直接导致整个请求失败。但 Agent 的任务往往涉及多个数据源，有些情况下可以保留部分结果。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 260" width="100%">

      <rect x="4" y="5" width="106" height="55" rx="5" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
      <text x="57" y="27" font-size="12" text-anchor="middle" fill="currentColor">知识库</text>
      <text x="57" y="45" font-size="11" text-anchor="middle" fill="#059669">成功</text>
      <path d="M57 60 V82 H170 V100" stroke="#94a3b8" fill="none"></path>

      <rect x="117" y="5" width="106" height="55" rx="5" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
      <text x="170" y="27" font-size="12" text-anchor="middle" fill="currentColor">历史工单</text>
      <text x="170" y="45" font-size="11" text-anchor="middle" fill="#059669">成功</text>
      <path d="M170 60 V82 H170 V100" stroke="#94a3b8" fill="none"></path>

      <rect x="230" y="5" width="106" height="55" rx="5" stroke="#dc2626" fill="#dc2626" fill-opacity=".08"></rect>
      <text x="283" y="27" font-size="12" text-anchor="middle" fill="currentColor">监控系统</text>
      <text x="283" y="45" font-size="11" text-anchor="middle" fill="#dc2626">超时</text>
      <path d="M283 60 V82 H170 V100" stroke="#94a3b8" fill="none"></path>

    <rect x="35" y="100" width="270" height="50" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="170" y="119" font-size="12" font-weight="bold" text-anchor="middle" fill="#d97706">部分成功 Partial Result</text>
    <text x="170" y="137" font-size="10" text-anchor="middle" fill="currentColor">保留2条证据 + 监控不可用标记</text>
    <path d="M170 150 V170" stroke="#94a3b8"></path>
    <rect x="35" y="170" width="270" height="50" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
    <text x="170" y="190" font-size="12" text-anchor="middle" fill="currentColor">生成受限分析报告</text>
    <text x="170" y="207" font-size="10" text-anchor="middle" fill="currentColor">披露缺失证据，必要时转人工</text>
    <text x="170" y="248" font-size="11" text-anchor="middle" fill="#dc2626">不可用 ≠ 0 ≠ 正常</text>
  </svg><div class="d-caption">图7：数据源部分失败时的降级处理。</div></div>
```

例如，监控接口超时，并不代表连接池使用率为0%，也不代表系统正常。

合理的处理方式是返回已经成功获取的证据，同时明确说明哪些数据不可用，以及这些缺失数据对结论有什么影响。

| 异常情况 | 建议处理方式 |
|---|---|
| 知识库无匹配结果 | 返回空集合 |
| 监控接口超时 | 有限重试或标记不可用 |
| 用户无权限 | 拒绝访问，不重试绕过 |
| 数据格式异常 | 校验失败，禁止作为有效证据 |
| 数据过期 | 标记时效性，必要时重新获取 |
| 数据相互矛盾 | 披露冲突，转人工确认 |
| 数据包含恶意指令 | 作为不可信数据处理 |

本课实现了最基本的部分失败处理，尚未实现完整的超时控制、重试策略、熔断和证据时效性校验。

## 十一、从教学 Demo 到真实企业系统

今天的程序虽然能够运行，但它仍然只是一个最小数据集成模块。

正式部署时，需要逐步替换和增强以下组件。

| 组件 | 当前实现 | 生产目标 |
|---|---|---|
| 用户身份 | 硬编码 Identity | SSO、OIDC、RBAC |
| 知识检索 | 字面子串匹配 | 向量或混合检索 |
| 数据库 | 内存 SQLite | 企业数据库或业务 API |
| 监控 | Mock 函数 | Prometheus 等监控接口 |
| 数据权限 | 租户与服务过滤 | 多层资源级权限控制 |
| 证据结构 | 四个基础字段 | 版本、时效、单位、来源 |
| 审计 | 尚未实现 | Trace、访问审计 |
| 模型调用 | 尚未实现 | 可替换模型适配器 |
| 人工审核 | 尚未实现 | 审批状态机 |

为什么今天不直接把这些组件全部实现？

因为如果数据访问层尚未经过验证，就开始引入模型、复杂 Agent 框架和多轮任务循环，出现错误时很难判断究竟是模型的问题、检索的问题，还是业务接口的问题。

先保证确定性的工程模块正确，再引入具有不确定性的模型能力，是开发企业 Agent 的一种有效方式。

## 十二、今日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;"><p class="d-p"><strong>今日作业清单</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">0/6</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#059669;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行实践工程**

      <div class="d-caption">执行程序和全部7项单元测试，保存运行结果。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：新增第三个租户**

      <div class="d-caption">创建同名 db 服务及独立知识，验证其他租户无法获取。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：模拟数据源故障**

      <div class="d-caption">让监控接口抛出 TimeoutError，确认仍返回两条授权文档证据。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：编写故障分析报告**

      <div class="d-caption">将事实、假设、建议分别列出，并引用 K1、T1、M1。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：增加证据时效校验**

      <div class="d-caption">区分有效数据与过期数据，禁止将过期监控直接视为当前状态。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：增加工具调用审计**

      <div class="d-caption">记录 trace_id、租户、工具名称、耗时与执行结果，避免记录敏感正文。</div>
    </span></label></div>
```

### 作业验收标准

| 验收项目 | 通过条件 |
|---|---|
| 基础功能 | 正常查询返回3条证据 |
| 单元测试 | 7项基础测试全部通过 |
| 租户隔离 | 新增租户后无越权数据返回 |
| 异常处理 | 监控失败时保留其他证据 |
| 安全控制 | 未授权服务访问被拒绝 |
| 分析报告 | 事实、假设和建议明确区分 |
| 引用溯源 | 关键事实具有对应证据ID |

尚未收到本课作业，不将本课标记为学习完成。

## 十三、课后自测

提交自测

## 十四、参考资料

本次于2026年12月16日核对了 Python 官方技术文档。

| 资料 | 参考内容 |
|---|---|
| [Python 3.11 sqlite3 官方文档](https://docs.python.org/3.11/library/sqlite3.html) | 数据库连接、参数绑定、事务 |
| [CPython sqlite3 文档源码](https://github.com/python/cpython/blob/main/Doc/library/sqlite3.rst) | SQL 参数绑定说明 |

本课不涉及第三方模型 SDK，因此不存在模型 API 版本兼容问题。实际测试环境为 Python 3.13.5、SQLite 3.46.1，尚未单独在 Python 3.11 环境复测。
