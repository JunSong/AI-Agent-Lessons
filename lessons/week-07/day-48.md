---
lesson: 48
week: 7
day: 6
title: "MCP 工具协议：让 Agent 标准化接入外部世界"
duration: "70分钟"
license: CC-BY-NC-SA-4.0
---
# 第 48 课：MCP 工具协议：让 Agent 标准化接入外部世界
```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">第7周 · Day 6 · 工作流编排</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计学习时间：70分钟</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度</div><p class="d-p"><strong>48 / 84</strong></p></div>
```
57.14%，实际学习进度以作业和学习记录为准。

上一节课，我们学习了多 Agent 协作，理解了不同 Agent 如何拆分任务、分配权限以及交换执行结果。

今天，我们来学习 AI Agent 基础设施中非常重要的一项技术：**MCP（Model Context Protocol，模型上下文协议）。**

作为一名有软件开发经验的学习者，你可能已经接触过 REST API、RPC、OpenAPI、SDK 等技术。

既然已经有了这么多成熟的接口技术，为什么 AI Agent 还需要 MCP？MCP 到底解决了什么问题？它与 Function Calling 又是什么关系？

本节课，我们从底层通信原理开始，亲手实现一个简化的 MCP Client 和 MCP Server，而不是仅仅学习如何安装和配置别人的 MCP 服务。

## 一、学习目标

- 理解 MCP 出现的原因，以及它与传统 API、Function Calling、Agent 的关系。
- 掌握 MCP Host、Client、Server、传输层、能力协商及工具调用的运行机制。
- 使用 Python 实现一个最小的 MCP 通信实验，理解企业工具接入和权限控制的边界。

## 二、MCP 为什么会出现？

### 2.1 从传统软件的接口集成说起

假设一家企业拥有以下业务系统：CRM 客户管理系统、ERP 企业资源管理系统、OA 审批系统、工单系统和企业知识库。

现在企业准备开发三个 AI 应用：客服 Agent、经营分析 Agent 和行政助理 Agent。

如果没有统一的工具接入规范，每个 AI 应用可能都需要针对不同业务系统编写适配器。

```svg
<svg viewBox="0 0 350 290" width="100%">
    <text x="175" y="18" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">传统的点对点集成</text>

        <path d="M60 80 L35 205" stroke="#94a3b8" stroke-opacity=".65" fill="none"></path>

        <path d="M60 80 L105 205" stroke="#94a3b8" stroke-opacity=".65" fill="none"></path>

        <path d="M60 80 L175 205" stroke="#94a3b8" stroke-opacity=".65" fill="none"></path>

        <path d="M60 80 L245 205" stroke="#94a3b8" stroke-opacity=".65" fill="none"></path>

        <path d="M60 80 L315 205" stroke="#94a3b8" stroke-opacity=".65" fill="none"></path>

        <path d="M175 80 L35 205" stroke="#94a3b8" stroke-opacity=".65" fill="none"></path>

        <path d="M175 80 L105 205" stroke="#94a3b8" stroke-opacity=".65" fill="none"></path>

        <path d="M175 80 L175 205" stroke="#94a3b8" stroke-opacity=".65" fill="none"></path>

        <path d="M175 80 L245 205" stroke="#94a3b8" stroke-opacity=".65" fill="none"></path>

        <path d="M175 80 L315 205" stroke="#94a3b8" stroke-opacity=".65" fill="none"></path>

        <path d="M290 80 L35 205" stroke="#94a3b8" stroke-opacity=".65" fill="none"></path>

        <path d="M290 80 L105 205" stroke="#94a3b8" stroke-opacity=".65" fill="none"></path>

        <path d="M290 80 L175 205" stroke="#94a3b8" stroke-opacity=".65" fill="none"></path>

        <path d="M290 80 L245 205" stroke="#94a3b8" stroke-opacity=".65" fill="none"></path>

        <path d="M290 80 L315 205" stroke="#94a3b8" stroke-opacity=".65" fill="none"></path>

      <rect x="5" y="35" width="110" height="45" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".12"></rect>
      <text x="60" y="62" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">客服 Agent</text>

      <rect x="120" y="35" width="110" height="45" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".12"></rect>
      <text x="175" y="62" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">经营分析 Agent</text>

      <rect x="235" y="35" width="110" height="45" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".12"></rect>
      <text x="290" y="62" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">行政 Agent</text>

    <rect x="99" y="125" width="152" height="34" rx="5" fill="#64748b"></rect>
    <text x="175" y="146" font-size="11" text-anchor="middle" fill="white">各自开发接口适配逻辑</text>

      <rect x="3" y="205" width="64" height="43" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".1"></rect>
      <text x="35" y="231" font-size="11" text-anchor="middle" fill="currentColor">CRM</text>

      <rect x="73" y="205" width="64" height="43" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".1"></rect>
      <text x="105" y="231" font-size="11" text-anchor="middle" fill="currentColor">ERP</text>

      <rect x="143" y="205" width="64" height="43" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".1"></rect>
      <text x="175" y="231" font-size="11" text-anchor="middle" fill="currentColor">OA</text>

      <rect x="213" y="205" width="64" height="43" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".1"></rect>
      <text x="245" y="231" font-size="11" text-anchor="middle" fill="currentColor">工单</text>

      <rect x="283" y="205" width="64" height="43" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".1"></rect>
      <text x="315" y="231" font-size="11" text-anchor="middle" fill="currentColor">知识库</text>

    <text x="175" y="275" font-size="11" text-anchor="middle" fill="currentColor">3 个应用 × 5 个系统 = 最多 15 组集成关系</text>
  </svg>
```

图1：没有共享适配层时，AI 应用与业务系统之间可能形成复杂的集成关系。

每个应用都可能需要重复解决接口参数转换、工具描述、工具发现、错误处理、连接管理等问题。

当然，传统软件也可以通过共享 SDK、API 网关和公共适配层减少重复开发。MCP 并不是第一个解决接口标准化问题的技术。

它的特点是：**针对 AI 应用获取上下文和使用外部能力的需求，定义一套通用通信规范。**

### 2.2 引入 MCP 之后

```svg
<svg viewBox="0 0 350 330" width="100%">
    <text x="175" y="18" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">基于 MCP 的标准化集成</text>

      <rect x="5" y="32" width="110" height="38" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
      <text x="60" y="55" font-size="11" text-anchor="middle" fill="currentColor">客服 Agent</text>
      <path d="M60 70 V84" stroke="#64748b"></path>
      <rect x="10" y="84" width="100" height="33" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".1"></rect>
      <text x="60" y="104" font-size="11" text-anchor="middle" fill="currentColor">MCP 客户端层</text>
      <path d="M60 117 V140" stroke="#64748b"></path>

      <rect x="120" y="32" width="110" height="38" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
      <text x="175" y="55" font-size="11" text-anchor="middle" fill="currentColor">经营分析 Agent</text>
      <path d="M175 70 V84" stroke="#64748b"></path>
      <rect x="125" y="84" width="100" height="33" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".1"></rect>
      <text x="175" y="104" font-size="11" text-anchor="middle" fill="currentColor">MCP 客户端层</text>
      <path d="M175 117 V140" stroke="#64748b"></path>

      <rect x="235" y="32" width="110" height="38" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
      <text x="290" y="55" font-size="11" text-anchor="middle" fill="currentColor">行政 Agent</text>
      <path d="M290 70 V84" stroke="#64748b"></path>
      <rect x="240" y="84" width="100" height="33" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".1"></rect>
      <text x="290" y="104" font-size="11" text-anchor="middle" fill="currentColor">MCP 客户端层</text>
      <path d="M290 117 V140" stroke="#64748b"></path>

    <rect x="5" y="140" width="340" height="38" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".1"></rect>
    <text x="175" y="164" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">统一 MCP 协议规范（非中央服务）</text>

      <path d="M35 178 V197" stroke="#64748b"></path>
      <rect x="3" y="197" width="64" height="48" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".08"></rect>
      <text x="35" y="215" font-size="10" text-anchor="middle" fill="currentColor">CRM</text>
      <text x="35" y="231" font-size="9" text-anchor="middle" fill="currentColor">MCP Server</text>
      <path d="M35 245 V265" stroke="#64748b"></path>
      <rect x="3" y="265" width="64" height="33" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="35" y="285" font-size="11" text-anchor="middle" fill="currentColor">CRM</text>

      <path d="M105 178 V197" stroke="#64748b"></path>
      <rect x="73" y="197" width="64" height="48" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".08"></rect>
      <text x="105" y="215" font-size="10" text-anchor="middle" fill="currentColor">ERP</text>
      <text x="105" y="231" font-size="9" text-anchor="middle" fill="currentColor">MCP Server</text>
      <path d="M105 245 V265" stroke="#64748b"></path>
      <rect x="73" y="265" width="64" height="33" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="105" y="285" font-size="11" text-anchor="middle" fill="currentColor">ERP</text>

      <path d="M175 178 V197" stroke="#64748b"></path>
      <rect x="143" y="197" width="64" height="48" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".08"></rect>
      <text x="175" y="215" font-size="10" text-anchor="middle" fill="currentColor">OA</text>
      <text x="175" y="231" font-size="9" text-anchor="middle" fill="currentColor">MCP Server</text>
      <path d="M175 245 V265" stroke="#64748b"></path>
      <rect x="143" y="265" width="64" height="33" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="175" y="285" font-size="11" text-anchor="middle" fill="currentColor">OA</text>

      <path d="M245 178 V197" stroke="#64748b"></path>
      <rect x="213" y="197" width="64" height="48" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".08"></rect>
      <text x="245" y="215" font-size="10" text-anchor="middle" fill="currentColor">工单</text>
      <text x="245" y="231" font-size="9" text-anchor="middle" fill="currentColor">MCP Server</text>
      <path d="M245 245 V265" stroke="#64748b"></path>
      <rect x="213" y="265" width="64" height="33" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="245" y="285" font-size="11" text-anchor="middle" fill="currentColor">工单</text>

      <path d="M315 178 V197" stroke="#64748b"></path>
      <rect x="283" y="197" width="64" height="48" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".08"></rect>
      <text x="315" y="215" font-size="10" text-anchor="middle" fill="currentColor">知识库</text>
      <text x="315" y="231" font-size="9" text-anchor="middle" fill="currentColor">MCP Server</text>
      <path d="M315 245 V265" stroke="#64748b"></path>
      <rect x="283" y="265" width="64" height="33" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="315" y="285" font-size="11" text-anchor="middle" fill="currentColor">知识库</text>

    <text x="175" y="319" font-size="10" text-anchor="middle" fill="currentColor">统一通信方式，复用业务能力适配层</text>
  </svg>
```

图2：不同 AI 应用通过统一协议接入不同业务能力。绿色区域代表共同遵守的协议，并不是一个实际部署的中心节点。

业务系统可以继续使用原来的 REST API、数据库或者 RPC 服务，只需要在外面增加 MCP Server 适配层，就能够将相应能力提供给支持 MCP 的应用。

这也是为什么 MCP 经常被比喻为 AI 应用的 USB-C 接口。

不过，这个比喻只能帮助理解标准化思想。MCP 不保证所有客户端都支持所有能力，也不意味着接入后自动拥有所有权限。

### 2.3 MCP 的正式定义

MCP 是一种开放协议，用于规范 AI 应用与外部工具、数据和上下文之间的集成方式。

它使用 JSON-RPC 2.0 消息格式，并定义了客户端与服务端的初始化、能力协商和功能交互机制。

本节课以 **2025-11-25 版 MCP 官方协议规范**为教学基准，该版本官方页面已于2026年12月14日核对。不将其未经验证地称为当前最新版本。

## 三、MCP、API、Function Calling 有什么区别？

这是今天最重要的知识点之一。

### 3.1 三者解决的是不同层面的问题

| 技术 | 解决的问题 |
|---|---|
| REST API | 软件系统如何暴露业务接口 |
| OpenAPI | 如何描述 HTTP API 的结构 |
| Function Calling | 模型如何表达调用某个函数的意图 |
| MCP | AI 应用如何发现、连接和使用外部能力 |
| Agent | 如何根据任务目标决定下一步行动 |

假设用户对企业客服 Agent 说：“帮我查询工单 T1 的处理状态。”

整个过程可能涉及这些技术。

```svg
<svg viewBox="0 0 340 460" width="100%">

      <rect x="45" y="5" width="250" height="48" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="170" y="23" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">用户</text>
      <text x="170" y="40" font-size="10" text-anchor="middle" fill="currentColor">查询工单 T1</text>

        <path d="M170 53 v15 l-4 -5 m4 5 l4 -5" stroke="#64748b" fill="none"></path>

      <rect x="45" y="68" width="250" height="48" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="170" y="86" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Agent / Host</text>
      <text x="170" y="103" font-size="10" text-anchor="middle" fill="currentColor">组织上下文并控制执行</text>

        <path d="M170 116 v15 l-4 -5 m4 5 l4 -5" stroke="#64748b" fill="none"></path>

      <rect x="45" y="131" width="250" height="48" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".08"></rect>
      <text x="170" y="149" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">LLM</text>
      <text x="170" y="166" font-size="10" text-anchor="middle" fill="currentColor">Function Calling：提出工具调用</text>

        <path d="M170 179 v15 l-4 -5 m4 5 l4 -5" stroke="#64748b" fill="none"></path>

      <rect x="45" y="194" width="250" height="48" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="170" y="212" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Host / MCP Client</text>
      <text x="170" y="229" font-size="10" text-anchor="middle" fill="currentColor">权限检查并发送 MCP 请求</text>

        <path d="M170 242 v15 l-4 -5 m4 5 l4 -5" stroke="#64748b" fill="none"></path>

      <rect x="45" y="257" width="250" height="48" rx="6" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="170" y="275" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">MCP Server</text>
      <text x="170" y="292" font-size="10" text-anchor="middle" fill="currentColor">校验参数并调用业务接口</text>

        <path d="M170 305 v15 l-4 -5 m4 5 l4 -5" stroke="#64748b" fill="none"></path>

      <rect x="45" y="320" width="250" height="48" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="170" y="338" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">工单 REST API</text>
      <text x="170" y="355" font-size="10" text-anchor="middle" fill="currentColor">读取真实业务数据</text>

        <path d="M170 368 v15 l-4 -5 m4 5 l4 -5" stroke="#64748b" fill="none"></path>

      <rect x="45" y="383" width="250" height="48" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="170" y="401" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">业务数据库</text>
      <text x="170" y="418" font-size="10" text-anchor="middle" fill="currentColor">返回工单记录</text>

    <path d="M295 407 H322 V94 H295" stroke="#16a34a" stroke-dasharray="4 3" fill="none"></path>
    <text x="330" y="250" font-size="10" fill="#16a34a" transform="rotate(-90 330 250)" text-anchor="middle">工具结果经各层返回</text>
  </svg>
```

图3：模型提出调用意图，Host 决定是否执行，MCP 负责标准化通信，业务 API 完成实际操作。

这里有一个关键区别：模型生成 Function Calling 请求，不等于模型已经执行了函数。

例如模型输出：

```json
{
  "name": "get_ticket",
  "arguments": {
    "ticket_id": "T1"
  }
}
```

这只是模型表达的调用意图。

接下来由 Host 判断是否允许调用，再通过 MCP Client 或普通函数执行器完成操作。

### 3.2 MCP 能不能替代 Function Calling？

不能简单地认为两者存在替代关系。

MCP Server 可以提供工具名称、描述和参数 Schema。Host 可以将这些工具转换成模型 API 支持的 Function Calling 格式。

模型选择工具后，Host 再将模型的调用意图转换为 MCP 请求。

也就是说，两者经常是配合使用的。

### 3.3 MCP 能不能替代 REST API？

同样不能简单替代。

例如已有业务接口：

```http
GET /api/tickets/T1
```

可以将其封装成 MCP 工具：

```text
get_ticket(ticket_id="T1")
```

MCP Server 内部仍然可以调用原来的 HTTP API。

企业不需要为了支持 MCP，就把所有已有业务系统重新开发一遍。

## 四、MCP 的技术架构

### 4.1 Host、Client、Server 分别是什么？

```svg
<svg viewBox="0 0 350 335" width="100%">
    <rect x="5" y="5" width="340" height="190" rx="9" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".04"></rect>
    <text x="175" y="26" font-size="14" font-weight="bold" text-anchor="middle" fill="currentColor">MCP Host（AI 应用）</text>
    <rect x="20" y="40" width="310" height="38" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".1"></rect>
    <text x="175" y="63" font-size="11" text-anchor="middle" fill="currentColor">LLM / Agent 控制循环</text>
    <rect x="20" y="88" width="310" height="30" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="175" y="107" font-size="11" text-anchor="middle" fill="currentColor">上下文管理 · 授权 · 用户确认</text>

      <path d="M65 118 V137" stroke="#64748b"></path>
      <rect x="15" y="137" width="100" height="40" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
      <text x="65" y="161" font-size="11" text-anchor="middle" fill="currentColor">Client 1</text>
      <path d="M65 177 V239" stroke="#64748b" stroke-width="1.5"></path>
      <text x="65" y="218" font-size="9" text-anchor="middle" fill="currentColor">MCP</text>
      <rect x="15" y="239" width="100" height="52" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="65" y="259" font-size="11" text-anchor="middle" fill="currentColor">Server 1</text>
      <text x="65" y="277" font-size="10" text-anchor="middle" fill="currentColor">工单系统</text>

      <path d="M175 118 V137" stroke="#64748b"></path>
      <rect x="125" y="137" width="100" height="40" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
      <text x="175" y="161" font-size="11" text-anchor="middle" fill="currentColor">Client 2</text>
      <path d="M175 177 V239" stroke="#64748b" stroke-width="1.5"></path>
      <text x="175" y="218" font-size="9" text-anchor="middle" fill="currentColor">MCP</text>
      <rect x="125" y="239" width="100" height="52" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="175" y="259" font-size="11" text-anchor="middle" fill="currentColor">Server 2</text>
      <text x="175" y="277" font-size="10" text-anchor="middle" fill="currentColor">文件系统</text>

      <path d="M285 118 V137" stroke="#64748b"></path>
      <rect x="235" y="137" width="100" height="40" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
      <text x="285" y="161" font-size="11" text-anchor="middle" fill="currentColor">Client 3</text>
      <path d="M285 177 V239" stroke="#64748b" stroke-width="1.5"></path>
      <text x="285" y="218" font-size="9" text-anchor="middle" fill="currentColor">MCP</text>
      <rect x="235" y="239" width="100" height="52" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="285" y="259" font-size="11" text-anchor="middle" fill="currentColor">Server 3</text>
      <text x="285" y="277" font-size="10" text-anchor="middle" fill="currentColor">知识库</text>

    <text x="175" y="317" font-size="10" text-anchor="middle" fill="currentColor">一个 Host 可以管理多个独立的 Client 连接</text>
  </svg>
```

**Host（宿主应用）**是用户实际使用的 AI 应用，负责组织模型调用、管理上下文、协调连接和控制安全策略。

**Client（客户端）**是 Host 内部负责 MCP 通信的组件。通常每个 Client 对应一个 Server 连接，负责初始化、能力协商、工具发现及请求处理。

**Server（服务端）**负责提供外部能力，例如读取文件、查询数据库、检索知识库或访问企业业务接口。

一个 MCP Server 不一定包含大模型，也不一定是 Agent。它完全可以是一个普通 Python 程序。

### 4.2 MCP 是不是一个 Agent 框架？

不是。

MCP 不负责决定任务如何拆分、Agent 如何规划、什么时候重试、如何保存业务状态或者什么时候终止任务。

这些仍然属于 Agent Runtime 或工作流引擎的职责。

结合前面课程学习的内容，可以将企业 Agent 系统划分为以下层次。

```widget
<div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style="align-items:center;"><div class="d-box d-bar" style="width:4px;padding:0;margin:0;height:36px;border-radius:999px;"></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">****</p><div class="d-caption"></div></div></div></div>
```

## 五、MCP 提供哪些核心能力？

MCP Server 主要可以提供 Tools、Resources 和 Prompts 三类能力。客户端也可以支持 Sampling、Roots、Elicitation 等扩展交互能力。

### 5.1 Tools：工具

Tools 表示可以被调用的功能。

例如：

```json
{
  "name": "get_ticket",
  "description": "查询指定工单的处理状态",
  "inputSchema": {
    "type": "object",
    "properties": {
      "ticket_id": {
        "type": "string"
      }
    },
    "required": ["ticket_id"]
  }
}
```

它包含工具名称、功能描述和输入参数约束。

客户端可以通过 `tools/list` 发现工具，再通过 `tools/call` 请求执行。

### 5.2 Resources：资源

Resources 用于向应用提供可读取的上下文数据。

例如：

```text
policy://company/expense
ticket://T1
file:///documents/manual.md
```

这些 URI 是资源标识符的示例，具体支持哪些 URI 由 Server 决定。

客户端可以通过 `resources/list` 发现可列出的资源，并使用 `resources/read` 读取指定资源。

资源适合表达文档、配置、知识库内容和其他上下文信息。

### 5.3 Prompts：提示词模板

Prompts 用于提供可复用的提示词或交互模板。

例如企业可以提供：

```text
weekly_sales_report
customer_complaint_analysis
contract_review
```

客户端可以通过 `prompts/list` 发现模板，并通过 `prompts/get` 获取指定模板。

### 5.4 三种能力如何选择？

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:rgba(59,130,246,0.10);width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🔧</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Tools：执行能力</strong></p><div class="d-caption">查询工单、计算金额、创建任务等操作。</div><span style="font-size:.86em;">解决“可以做什么”的问题。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:rgba(22,163,74,0.10);width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🗄️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Resources：上下文数据</strong></p><div class="d-caption">企业制度、技术文档、业务记录等信息。</div><span style="font-size:.86em;">解决“可以读取什么”的问题。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:rgba(139,92,246,0.10);width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">💬</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Prompts：可复用模板</strong></p><div class="d-caption">报告生成、分析任务、业务审查等模板。</div><span style="font-size:.86em;">解决“如何组织交互”的问题。</span></div></div></div>
```

需要注意，读取数据也可以通过 Tools 实现，并不是所有只读操作都必须定义成 Resources。

例如带有复杂查询参数的工单搜索功能，就很适合设计成 Tool。

## 六、深入理解 MCP 底层通信

### 6.1 JSON-RPC 2.0 是什么？

MCP 的基础消息格式使用 JSON-RPC 2.0。

JSON-RPC 是一种远程过程调用规范，它定义了请求、响应、通知和错误的基本表达方式。

一次典型请求如下：

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/list",
  "params": {}
}
```

各字段含义如下。

| 字段 | 含义 |
|---|---|
| jsonrpc | JSON-RPC 协议版本 |
| id | 请求与响应的关联标识 |
| method | 请求执行的方法 |
| params | 方法所需参数 |

服务端返回：

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "tools": []
  }
}
```

客户端通过 `id` 将响应与原请求关联起来。

这里的 `id` 是 RPC 请求关联标识，不应该直接拿来充当企业业务任务 ID 或跨系统 Trace ID。

### 6.2 请求与通知的区别

请求包含 `id`，通常需要对应响应。

通知不包含 `id`，接收方不应为该通知发送 JSON-RPC 响应。

例如初始化完成通知：

```json
{
  "jsonrpc": "2.0",
  "method": "notifications/initialized"
}
```

### 6.3 MCP 的传输层

JSON-RPC 定义的是消息结构，但消息如何在进程或者网络之间传输，还需要传输层。

MCP 常见的标准传输方式包括 stdio 和 Streamable HTTP。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 2);">
      <strong>stdio</strong>
      <svg viewBox="0 0 150 145" width="100%">
        <rect x="15" y="5" width="120" height="36" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
        <text x="75" y="27" font-size="11" text-anchor="middle" fill="currentColor">Client 进程</text>
        <path d="M45 41 V96 l-4 -5 m4 5 l4 -5 M105 96 V41 l-4 5 m4 -5 l4 5" stroke="#64748b" fill="none"></path>
        <text x="30" y="70" font-size="9" text-anchor="middle" fill="currentColor">stdin</text>
        <text x="122" y="70" font-size="9" text-anchor="middle" fill="currentColor">stdout</text>
        <rect x="15" y="96" width="120" height="36" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".1"></rect>
        <text x="75" y="118" font-size="11" text-anchor="middle" fill="currentColor">Server 子进程</text>
      </svg>
      <div class="d-caption">适合本地工具、IDE、CLI 和进程间通信。</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 2);">
      <strong>Streamable HTTP</strong>
      <svg viewBox="0 0 150 145" width="100%">
        <rect x="15" y="5" width="120" height="36" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
        <text x="75" y="27" font-size="11" text-anchor="middle" fill="currentColor">Client</text>
        <path d="M75 41 V96" stroke="#64748b" stroke-dasharray="4 3"></path>
        <rect x="32" y="55" width="86" height="25" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".1"></rect>
        <text x="75" y="71" font-size="10" text-anchor="middle" fill="currentColor">HTTP / SSE</text>
        <rect x="15" y="96" width="120" height="36" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".1"></rect>
        <text x="75" y="118" font-size="11" text-anchor="middle" fill="currentColor">远程 Server</text>
      </svg>
      <div class="d-caption">适合远程部署、企业共享服务和网络访问。</div>
    </div>
  </div></div>
```

stdio 模式下，客户端通常启动一个 Server 子进程，通过标准输入输出交换消息。

特别需要注意：**Server 不能随意向 stdout 打印调试日志。** 因为 stdout 承载协议消息，普通日志可能破坏消息解析。日志可以输出到 stderr。

Streamable HTTP 则通过 HTTP 进行通信，并可根据协议要求使用 SSE 流式传输。它不等同于早期独立的 HTTP+SSE 传输设计。

## 七、一次完整的 MCP 工具调用如何发生？

```svg
<svg viewBox="0 0 350 400" width="100%">
    <rect x="10" y="5" width="110" height="34" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
    <text x="65" y="26" font-size="12" text-anchor="middle" fill="currentColor">MCP Client</text>
    <rect x="230" y="5" width="110" height="34" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".1"></rect>
    <text x="285" y="26" font-size="12" text-anchor="middle" fill="currentColor">MCP Server</text>
    <path d="M65 39 V380 M285 39 V380" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <text x="175" y="63" font-size="10" text-anchor="middle" fill="currentColor">initialize</text>
      <path d="M65 73 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="108" font-size="10" text-anchor="middle" fill="currentColor">版本与 capabilities</text>
      <path d="M285 118 H65 l6 -4 m-6 4 l6 4" stroke="#16a34a" fill="none" stroke-width="1.3"></path>

      <text x="175" y="153" font-size="10" text-anchor="middle" fill="currentColor">notifications/initialized</text>
      <path d="M65 163 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="198" font-size="10" text-anchor="middle" fill="currentColor">tools/list</text>
      <path d="M65 208 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="243" font-size="10" text-anchor="middle" fill="currentColor">工具名称、描述、Schema</text>
      <path d="M285 253 H65 l6 -4 m-6 4 l6 4" stroke="#16a34a" fill="none" stroke-width="1.3"></path>

      <text x="175" y="288" font-size="10" text-anchor="middle" fill="currentColor">tools/call</text>
      <path d="M65 298 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="333" font-size="10" text-anchor="middle" fill="currentColor">工具执行结果</text>
      <path d="M285 343 H65 l6 -4 m-6 4 l6 4" stroke="#16a34a" fill="none" stroke-width="1.3"></path>

  </svg>
```

图4：初始化、能力协商、工具发现、工具执行的简化时序图。

### 7.1 初始化

客户端首先发送 `initialize` 请求，告知服务端自己使用的协议版本、客户端信息和支持的能力。

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "protocolVersion": "2025-11-25",
    "capabilities": {},
    "clientInfo": {
      "name": "enterprise-agent",
      "version": "1.0"
    }
  }
}
```

服务端返回协议版本、服务端信息及支持的能力。

如果版本不兼容，客户端不能直接假设双方能够正常通信。

### 7.2 能力协商

服务端可能返回：

```json
{
  "protocolVersion": "2025-11-25",
  "capabilities": {
    "tools": {}
  },
  "serverInfo": {
    "name": "ticket-server",
    "version": "1.0"
  }
}
```

这里声明了 Server 支持 Tools。

客户端完成初始化后，发送 `notifications/initialized` 通知。

### 7.3 工具发现

客户端发送：

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/list",
  "params": {}
}
```

Server 返回工具定义。

Host 可以根据当前任务、用户权限和上下文预算筛选工具，再将适当的工具提供给模型。

### 7.4 工具调用

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "name": "get_ticket",
    "arguments": {
      "ticket_id": "T1"
    }
  }
}
```

Server 完成业务查询后返回结果：

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "T1: open"
      }
    ],
    "isError": false
  }
}
```

Host 可以将结果交给模型，模型再组织成自然语言回答。

### 7.5 交互实验：亲自体验 MCP 生命周期

MCP 协议通信模拟器

```widget
<div class="d-grid" style="grid-template-columns:repeat(4,minmax(0,1fr));gap:calc(var(--d-unit)*1);"></div>
```

```widget
<div class="d-row" style=""><p class="d-p"><strong>Client 请求</strong></p><div style="flex:1;min-width:4px"></div><button class="d-btn d-btn-ghost" type="button"  data-copy-text=""><span class="d-icon" style="font-size:0.9em;">⧉</span></button></div>
```

```widget
<div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↕️</span></div>
```

**Server 响应**

```widget
<div class="d-row" style=""><button class="d-btn d-btn-outline" type="button"  data-bsid="b1">上一步</button><div style="flex:1;min-width:4px"></div><div class="d-caption">/4</div><div style="flex:1;min-width:4px"></div><button class="d-btn" type="button"  data-bsid="b2">下一步</button></div>
```

教学模拟器，不连接真实 MCP 服务。可在第四步修改工单编号，观察工具执行错误。

## 八、企业案例：统一企业 Agent 工具接入层

假设一家企业已经开发了多个 AI 助手，但不同助手重复对接业务系统，导致开发成本和维护成本越来越高。

我们可以设计一个统一的 MCP 工具服务体系。

```svg
<svg viewBox="0 0 350 355" width="100%">

      <rect x="5" y="5" width="110" height="35" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="60" y="27" font-size="11" text-anchor="middle" fill="currentColor">客服助手</text>
      <path d="M60 40 V55" stroke="#64748b"></path>

      <rect x="120" y="5" width="110" height="35" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="175" y="27" font-size="11" text-anchor="middle" fill="currentColor">运营助手</text>
      <path d="M175 40 V55" stroke="#64748b"></path>

      <rect x="235" y="5" width="110" height="35" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="290" y="27" font-size="11" text-anchor="middle" fill="currentColor">行政助手</text>
      <path d="M290 40 V55" stroke="#64748b"></path>

    <rect x="5" y="55" width="340" height="55" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".08"></rect>
    <text x="175" y="76" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">企业 Agent Runtime</text>
    <text x="175" y="95" font-size="10" text-anchor="middle" fill="currentColor">模型调用 · MCP Client · 工具筛选</text>
    <path d="M175 110 V127" stroke="#64748b"></path>
    <rect x="5" y="127" width="340" height="48" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="175" y="146" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">企业安全控制层</text>
    <text x="175" y="163" font-size="10" text-anchor="middle" fill="currentColor">身份 · RBAC · 审批 · 限流 · 审计</text>

      <path d="M60 175 V200" stroke="#64748b"></path>
      <rect x="5" y="200" width="110" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="60" y="220" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">工单 MCP</text>
      <text x="60" y="237" font-size="9" text-anchor="middle" fill="currentColor">业务权限校验</text>
      <path d="M60 250 V275" stroke="#64748b"></path>
      <rect x="5" y="275" width="110" height="45" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="60" y="302" font-size="11" text-anchor="middle" fill="currentColor">工单 API</text>

      <path d="M175 175 V200" stroke="#64748b"></path>
      <rect x="120" y="200" width="110" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="175" y="220" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">知识库 MCP</text>
      <text x="175" y="237" font-size="9" text-anchor="middle" fill="currentColor">业务权限校验</text>
      <path d="M175 250 V275" stroke="#64748b"></path>
      <rect x="120" y="275" width="110" height="45" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="175" y="302" font-size="11" text-anchor="middle" fill="currentColor">文档存储</text>

      <path d="M290 175 V200" stroke="#64748b"></path>
      <rect x="235" y="200" width="110" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="290" y="220" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">报表 MCP</text>
      <text x="290" y="237" font-size="9" text-anchor="middle" fill="currentColor">业务权限校验</text>
      <path d="M290 250 V275" stroke="#64748b"></path>
      <rect x="235" y="275" width="110" height="45" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="290" y="302" font-size="11" text-anchor="middle" fill="currentColor">数据仓库</text>

    <text x="175" y="344" font-size="10" text-anchor="middle" fill="currentColor">业务服务仍然保留最终的数据访问控制</text>
  </svg>
```

### 8.1 企业工具设计示例

| 工具 | 功能 | 权限策略 |
|---|---|---|
| get_ticket | 查询工单 | 只读、租户隔离 |
| search_knowledge | 检索知识库 | 文档访问权限 |
| get_sales_report | 查询销售报表 | 部门级授权 |
| create_ticket | 创建工单 | 写入授权、幂等控制 |
| approve_expense | 审批报销 | 审批人授权、人工确认 |

MCP 负责提供标准化的能力接口，但业务权限必须由可信程序和业务系统执行。

Agent 不能因为发现了 `approve_expense` 工具，就认为自己有权批准报销。

### 8.2 MCP 是否适合接入大模型网关？

结合你此前研究的大模型网关，可以进一步理解两者的关系。

```svg
<svg viewBox="0 0 340 215" width="100%">
    <rect x="95" y="5" width="150" height="35" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".1"></rect>
    <text x="170" y="27" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Agent Runtime</text>
    <path d="M170 40 V60 H85 V82 M170 60 H255 V82" stroke="#64748b" fill="none"></path>
    <rect x="5" y="82" width="160" height="50" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
    <text x="85" y="102" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Model Gateway</text>
    <text x="85" y="119" font-size="10" text-anchor="middle" fill="currentColor">模型路由 / Token 计费</text>
    <rect x="175" y="82" width="160" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
    <text x="255" y="102" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">MCP 工具接入层</text>
    <text x="255" y="119" font-size="10" text-anchor="middle" fill="currentColor">工具发现 / 调用控制</text>
    <path d="M85 132 V160 M255 132 V160" stroke="#64748b"></path>
    <rect x="5" y="160" width="160" height="38" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="85" y="183" font-size="11" text-anchor="middle" fill="currentColor">不同厂商的大模型</text>
    <rect x="175" y="160" width="160" height="38" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="255" y="183" font-size="11" text-anchor="middle" fill="currentColor">企业 MCP Servers</text>
  </svg>
```

Model Gateway 主要解决模型接入、路由、Token 额度、计费等问题。

MCP 工具接入层主要解决外部能力的发现和调用问题。

两者可以共享任务追踪、租户身份、预算和审计基础设施，但不应该因为都属于 AI 基础设施，就将两者的职责混在一起。

尤其在多 Agent 系统中，模型调用和工具调用可能分别产生费用，因此需要在任务层面进行统一成本归集。

## 九、MCP 的安全边界

MCP 的标准化能力越强，企业就越需要重视安全问题。

| 风险 | 产生原因 | 防护措施 |
|---|---|---|
| 工具越权 | 模型选择未授权工具 | 服务端权限校验 |
| Prompt Injection | 外部资源包含恶意指令 | 数据与指令隔离 |
| 数据泄露 | 将敏感信息传给外部 Server | 数据分类、最小化传输 |
| 工具描述欺骗 | 不可信 Server 提供误导描述 | Server 信任管理 |
| 重复业务操作 | 网络异常后重复调用 | 幂等键、业务状态检查 |
| 无限调用 | Agent 控制循环缺少限制 | 次数、时间和费用预算 |

官方规范也明确强调用户控制、数据隐私、工具安全及授权的重要性。协议本身不能自动落实所有这些安全原则。

### 9.1 交互实验：模拟企业工具权限检查

企业 MCP 权限模拟器
当前用户身份

- 普通员工

- 审批主管

模型请求调用的工具

- 目标数据属于当前租户

- 已完成人工确认

---

---

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">○</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">****</p><div class="d-caption"> </div></div></div>
```

这是简化的教学权限策略，并非生产环境完整 RBAC 实现。

---

## 十、代码实践：从零实现最小 MCP 通信

今天不使用 MCP SDK，而是直接通过 Python 标准库实现 JSON-RPC 消息交换。

这样做的目的，是让你看清 SDK 背后究竟做了什么。

### 10.1 实验环境

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 网络连接 | 不需要 |
| 传输方式 | stdio |
| 业务数据 | Mock 工单 |
| 协议基准 | MCP 2025-11-25 |

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="sandbox:/mnt/data/day48.py" target="_blank" rel="noopener">下载完整实践源码 day48.py</a></strong></p><div class="d-caption">包含 Client、Server、初始化、工具发现、工具调用及测试。</div></div></div>
```

### 10.2 实验架构

```svg
<svg viewBox="0 0 340 185" width="100%">
    <rect x="5" y="10" width="140" height="130" rx="7" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".07"></rect>
    <text x="75" y="33" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Client 进程</text>

      <text x="75" y="57" font-size="11" text-anchor="middle" fill="currentColor">subprocess.Popen</text>

      <text x="75" y="78" font-size="11" text-anchor="middle" fill="currentColor">send()</text>

      <text x="75" y="99" font-size="11" text-anchor="middle" fill="currentColor">JSON 编解码</text>

      <text x="75" y="120" font-size="11" text-anchor="middle" fill="currentColor">测试断言</text>

    <rect x="195" y="10" width="140" height="130" rx="7" stroke="#16a34a" fill="#16a34a" fill-opacity=".07"></rect>
    <text x="265" y="33" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Server 子进程</text>

      <text x="265" y="57" font-size="11" text-anchor="middle" fill="currentColor">serve()</text>

      <text x="265" y="78" font-size="11" text-anchor="middle" fill="currentColor">方法路由</text>

      <text x="265" y="99" font-size="11" text-anchor="middle" fill="currentColor">参数校验</text>

      <text x="265" y="120" font-size="11" text-anchor="middle" fill="currentColor">Mock 工单查询</text>

    <path d="M145 55 H195 l-5 -4 m5 4 l-5 4 M195 105 H145 l5 -4 m-5 4 l5 4" stroke="#64748b" fill="none"></path>
    <text x="170" y="46" font-size="9" text-anchor="middle" fill="currentColor">stdin</text>
    <text x="170" y="96" font-size="9" text-anchor="middle" fill="currentColor">stdout</text>
    <text x="170" y="165" font-size="11" text-anchor="middle" fill="currentColor">两个独立进程通过 JSON 消息通信</text>
  </svg>
```

### 10.3 完整源码

```python
import json
import subprocess
import sys

SCHEMA = {
    "type": "object",
    "properties": {
        "ticket_id": {"type": "string"}
    },
    "required": ["ticket_id"],
    "additionalProperties": False
}

def serve():
    ready = False

    for line in sys.stdin:
        req = json.loads(line)
        method = req["method"]

        if method == "notifications/initialized":
            ready = True
            continue

        result = None
        error = None

        if method == "initialize":
            result = {
                "protocolVersion": "2025-11-25",
                "capabilities": {"tools": {}},
                "serverInfo": {
                    "name": "tickets-demo",
                    "version": "1.0"
                }
            }

        elif not ready:
            error = {
                "code": -32000,
                "message": "Not initialized"
            }

        elif method == "tools/list":
            result = {
                "tools": [{
                    "name": "get_ticket",
                    "description": "Read a demo ticket",
                    "inputSchema": SCHEMA
                }]
            }

        elif method == "tools/call":
            p = req.get("params", {})
            a = p.get("arguments", {})

            if (
                p.get("name") != "get_ticket"
                or not isinstance(a, dict)
                or set(a) != {"ticket_id"}
                or not isinstance(a["ticket_id"], str)
            ):
                error = {
                    "code": -32602,
                    "message": "Invalid tool or arguments"
                }
            else:
                ok = a["ticket_id"] == "T1"
                result = {
                    "content": [{
                        "type": "text",
                        "text": (
                            "T1: open" if ok
                            else "Ticket unavailable"
                        )
                    }],
                    "isError": not ok
                }

        else:
            error = {
                "code": -32601,
                "message": "Method not found"
            }

        response = {
            "jsonrpc": "2.0",
            "id": req["id"]
        }

        response.update(
            {"error": error} if error
            else {"result": result}
        )

        print(json.dumps(response), flush=True)

def demo():
    with subprocess.Popen(
        [sys.executable, __file__, "server"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True
    ) as p:

        def send(method, params=None, ident=None):
            msg = {
                "jsonrpc": "2.0",
                "method": method
            }

            if params is not None:
                msg["params"] = params

            if ident is not None:
                msg["id"] = ident

            p.stdin.write(json.dumps(msg) + "\n")
            p.stdin.flush()

            if ident is not None:
                response = json.loads(
                    p.stdout.readline()
                )
                assert response["id"] == ident
                return response

        init = send("initialize", {
            "protocolVersion": "2025-11-25",
            "capabilities": {},
            "clientInfo": {
                "name": "demo",
                "version": "1.0"
            }
        }, 1)

        assert (
            init["result"]["protocolVersion"]
            == "2025-11-25"
        )

        send("notifications/initialized")

        tools = send(
            "tools/list", {}, 2
        )["result"]["tools"]

        assert tools[0]["name"] == "get_ticket"

        for i, ticket in enumerate(["T1", "T2"], 3):
            r = send("tools/call", {
                "name": "get_ticket",
                "arguments": {
                    "ticket_id": ticket
                }
            }, i)["result"]

            assert r["isError"] == (ticket != "T1")
            print(r)

        assert send("tools/call", {
            "name": "delete_ticket",
            "arguments": {}
        }, 5)["error"]["code"] == -32602

        p.stdin.close()

    print("5 checks passed")

if __name__ == "__main__":
    if sys.argv[1:] == ["server"]:
        serve()
    else:
        demo()
```

### 10.4 关键源码解析

**第一处：启动独立 Server 进程。**

```python
subprocess.Popen(
    [sys.executable, __file__, "server"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    text=True
)
```

这段代码启动一个独立 Python 进程作为 Server。

Client 与 Server 不是直接调用同一个进程中的函数，而是通过管道交换 JSON 消息。

这就是本地 stdio 通信的核心思想。

**第二处：方法路由。**

```text
method = req["method"]

if method == "initialize":
    ...
elif method == "tools/list":
    ...
elif method == "tools/call":
    ...
```

Server 根据 JSON-RPC 的 `method` 字段选择对应处理逻辑。

你可以将它类比为传统 Web 服务中的路由分发器。

**第三处：工具参数校验。**

```text
if (
    p.get("name") != "get_ticket"
    or not isinstance(a, dict)
    or set(a) != {"ticket_id"}
    or not isinstance(a["ticket_id"], str)
):
    ...
```

即使工具参数是模型生成的，也必须经过程序校验。

本实验手动校验了工具名称、参数类型和参数字段。生产环境应使用完善的 Schema 校验机制。

**第四处：区分协议错误与工具执行错误。**

当请求指定不存在的工具或者参数非法时，本实验返回 JSON-RPC 错误。

当工具请求合法，但工单不存在时，则返回：

```json
{
  "content": [
    {
      "type": "text",
      "text": "Ticket unavailable"
    }
  ],
  "isError": true
}
```

这使上层 Agent 能够区分调用本身的问题和实际业务执行的问题，并采取不同的处理策略。

### 10.5 启动与测试

按上文步骤创建代码文件后，在终端执行：

```bash
python3 day48.py
```

本次实际运行输出如下：

```text
{'content': [{'type': 'text', 'text': 'T1: open'}], 'isError': False}
{'content': [{'type': 'text', 'text': 'Ticket unavailable'}], 'isError': True}
5 checks passed
```

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><p class="d-p"><strong>本次实际运行测试</strong></p><div style="flex:1;min-width:4px"></div><span class="d-badge">5/5 通过</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">初始化协议版本检查</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">工具发现检查</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">正常工单查询</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">不存在的工单处理</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">未定义工具拒绝调用</span></div></div>
```

### 10.6 本实验与生产级 MCP 的差距

本实验已经真实运行了两个独立进程之间的通信，但它不是一个完整、经过协议一致性认证的 MCP Server。

它尚未实现完整的版本协商、消息异常处理、分页、取消、超时、并发请求、远程授权和全部协议能力。

因此，本实验适合用于学习底层原理，不建议直接作为生产环境的 MCP 实现。

真实项目中应优先使用经过维护的 MCP SDK。

## 十一、MCP 什么时候值得使用？

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">工具集成复杂度模拟器</div><div class="d-row" style=""><span class="d-label">AI 应用数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">3</span></div><input type="range" class="d-slider-input" min="1" max="20" step="1" value="3" style="--fill:10.53%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">业务系统数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>5</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">5</span></div><input type="range" class="d-slider-input" min="1" max="20" step="1" value="5" style="--fill:21.05%" data-sid="c2" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">独立点对点适配</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>15</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:22px;border-radius:4px;"><div class="d-box d-bar" style="background:#64748b;width:100%;height:100%;border-radius:4px;"></div></div><div class="d-row" style=""><span style="font-size:.86em;">标准化共享适配</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>8</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:22px;border-radius:4px;"><div class="d-box d-bar" style="background:#16a34a;width:53.333333333333336%;height:100%;border-radius:4px;"></div></div></div><div class="d-caption">假设每个应用需要接入所有系统，并且每端只需实现一次通用适配。该模型不代表实际连接数、开发工时或 MCP 独有的收益。</div></div>
```

如果你只有一个 Agent，且只有两三个简单的本地函数，那么直接使用 Function Calling 和普通工具注册机制可能就足够了。

当你拥有多个 AI 应用、大量业务系统、需要复用工具能力或者希望支持第三方 AI 客户端时，MCP 的标准化价值会更加明显。

| 使用场景 | 建议 |
|---|---|
| 单个简单 Agent | 普通工具函数 |
| 固定业务工作流 | 普通 API 或 SDK |
| 多个 Agent 共享工具 | 考虑 MCP |
| IDE 接入外部工具 | MCP |
| 企业统一 AI 工具生态 | MCP + 企业安全控制 |
| 高频、低延迟内部计算 | 评估直接函数调用 |

## 十二、每日作业

```widget
<div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">第48课作业清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5</div></div>
```

提交作业自查记录

## 十三、课后自测

```widget
<div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">MCP 基础知识测试</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5 已答</div></div>
```

提交并查看答案

## 十四、本节知识总结

```svg
<svg viewBox="0 0 350 325" width="100%">
    <rect x="65" y="5" width="220" height="38" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
    <text x="175" y="28" font-size="14" font-weight="bold" text-anchor="middle" fill="currentColor">MCP 知识结构</text>
    <path d="M175 43 V55 H85 V70 M175 55 H265 V70" stroke="#64748b" fill="none"></path>

      <rect x="5" y="70" width="165" height="115" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".05"></rect>
      <text x="87.5" y="90" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">架构组成</text>

        <rect x="13" y="99" width="149" height="22" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="114" font-size="10" text-anchor="middle" fill="currentColor">Host：应用协调</text>

        <rect x="13" y="125" width="149" height="22" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="140" font-size="10" text-anchor="middle" fill="currentColor">Client：协议通信</text>

        <rect x="13" y="151" width="149" height="22" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="166" font-size="10" text-anchor="middle" fill="currentColor">Server：能力提供</text>

      <rect x="180" y="70" width="165" height="115" rx="6" stroke="#16a34a" fill="#16a34a" fill-opacity=".05"></rect>
      <text x="262.5" y="90" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">核心能力</text>

        <rect x="188" y="99" width="149" height="22" rx="4" fill="#16a34a" fill-opacity=".09"></rect>
        <text x="262.5" y="114" font-size="10" text-anchor="middle" fill="currentColor">Tools：工具</text>

        <rect x="188" y="125" width="149" height="22" rx="4" fill="#16a34a" fill-opacity=".09"></rect>
        <text x="262.5" y="140" font-size="10" text-anchor="middle" fill="currentColor">Resources：资源</text>

        <rect x="188" y="151" width="149" height="22" rx="4" fill="#16a34a" fill-opacity=".09"></rect>
        <text x="262.5" y="166" font-size="10" text-anchor="middle" fill="currentColor">Prompts：模板</text>

      <rect x="5" y="195" width="165" height="115" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".05"></rect>
      <text x="87.5" y="215" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">底层机制</text>

        <rect x="13" y="224" width="149" height="22" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="87.5" y="239" font-size="10" text-anchor="middle" fill="currentColor">JSON-RPC 2.0</text>

        <rect x="13" y="250" width="149" height="22" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="87.5" y="265" font-size="10" text-anchor="middle" fill="currentColor">初始化与能力协商</text>

        <rect x="13" y="276" width="149" height="22" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="87.5" y="291" font-size="10" text-anchor="middle" fill="currentColor">stdio / HTTP</text>

      <rect x="180" y="195" width="165" height="115" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".05"></rect>
      <text x="262.5" y="215" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">企业工程保障</text>

        <rect x="188" y="224" width="149" height="22" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="239" font-size="10" text-anchor="middle" fill="currentColor">身份与权限</text>

        <rect x="188" y="250" width="149" height="22" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="265" font-size="10" text-anchor="middle" fill="currentColor">参数与结果校验</text>

        <rect x="188" y="276" width="149" height="22" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="291" font-size="10" text-anchor="middle" fill="currentColor">审计、预算、审批</text>

  </svg>
```

学完本节课，希望你建立起一个完整的认知：

**LLM 提供智能推理能力，Agent Runtime 负责决策和执行控制，MCP 提供标准化的外部能力接入方式，业务系统负责真实操作和数据管理。**

它们不是相互替代的关系，而是共同构成企业 AI 系统的不同技术层次。

## 十五、参考资料

| 资料 | 阅读重点 |
|---|---|
| [MCP 官方协议规范 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25) | 协议架构、核心能力、安全原则 |
| [JSON-RPC 2.0 Specification](https://www.jsonrpc.org/specification) | 请求、响应、通知和错误 |
| [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) | 后续标准化工程实现 |

本次已实际访问 MCP 官方协议规范。其余两项作为延伸阅读资料，未逐页实时核验。本实验未依赖第三方 SDK，因此不存在未经确认的 SDK 接口版本问题。

## 五、MCP 提供哪些核心能力？

MCP Server 主要可以提供 Tools、Resources 和 Prompts 三类能力。客户端也可以支持 Sampling、Roots、Elicitation 等扩展交互能力。

### 5.1 Tools：工具

Tools 表示可以被调用的功能。

例如：

```json
{
  "name": "get_ticket",
  "description": "查询指定工单的处理状态",
  "inputSchema": {
    "type": "object",
    "properties": {
      "ticket_id": {
        "type": "string"
      }
    },
    "required": ["ticket_id"]
  }
}
```

它包含工具名称、功能描述和输入参数约束。

客户端可以通过 `tools/list` 发现工具，再通过 `tools/call` 请求执行。

### 5.2 Resources：资源

Resources 用于向应用提供可读取的上下文数据。

例如：

```text
policy://company/expense
ticket://T1
file:///documents/manual.md
```

这些 URI 是资源标识符的示例，具体支持哪些 URI 由 Server 决定。

客户端可以通过 `resources/list` 发现可列出的资源，并使用 `resources/read` 读取指定资源。

资源适合表达文档、配置、知识库内容和其他上下文信息。

### 5.3 Prompts：提示词模板

Prompts 用于提供可复用的提示词或交互模板。

例如企业可以提供：

```text
weekly_sales_report
customer_complaint_analysis
contract_review
```

客户端可以通过 `prompts/list` 发现模板，并通过 `prompts/get` 获取指定模板。

### 5.4 三种能力如何选择？

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:rgba(59,130,246,0.10);width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🔧</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Tools：执行能力</strong></p><div class="d-caption">查询工单、计算金额、创建任务等操作。</div><span style="font-size:.86em;">解决“可以做什么”的问题。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:rgba(22,163,74,0.10);width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🗄️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Resources：上下文数据</strong></p><div class="d-caption">企业制度、技术文档、业务记录等信息。</div><span style="font-size:.86em;">解决“可以读取什么”的问题。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:rgba(139,92,246,0.10);width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">💬</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Prompts：可复用模板</strong></p><div class="d-caption">报告生成、分析任务、业务审查等模板。</div><span style="font-size:.86em;">解决“如何组织交互”的问题。</span></div></div></div>
```

需要注意，读取数据也可以通过 Tools 实现，并不是所有只读操作都必须定义成 Resources。

例如带有复杂查询参数的工单搜索功能，就很适合设计成 Tool。

## 六、深入理解 MCP 底层通信

### 6.1 JSON-RPC 2.0 是什么？

MCP 的基础消息格式使用 JSON-RPC 2.0。

JSON-RPC 是一种远程过程调用规范，它定义了请求、响应、通知和错误的基本表达方式。

一次典型请求如下：

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/list",
  "params": {}
}
```

各字段含义如下。

| 字段 | 含义 |
|---|---|
| jsonrpc | JSON-RPC 协议版本 |
| id | 请求与响应的关联标识 |
| method | 请求执行的方法 |
| params | 方法所需参数 |

服务端返回：

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "tools": []
  }
}
```

客户端通过 `id` 将响应与原请求关联起来。

这里的 `id` 是 RPC 请求关联标识，不应该直接拿来充当企业业务任务 ID 或跨系统 Trace ID。

### 6.2 请求与通知的区别

请求包含 `id`，通常需要对应响应。

通知不包含 `id`，接收方不应为该通知发送 JSON-RPC 响应。

例如初始化完成通知：

```json
{
  "jsonrpc": "2.0",
  "method": "notifications/initialized"
}
```

### 6.3 MCP 的传输层

JSON-RPC 定义的是消息结构，但消息如何在进程或者网络之间传输，还需要传输层。

MCP 常见的标准传输方式包括 stdio 和 Streamable HTTP。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 2);">
      <strong>stdio</strong>
      <svg viewBox="0 0 150 145" width="100%">
        <rect x="15" y="5" width="120" height="36" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
        <text x="75" y="27" font-size="11" text-anchor="middle" fill="currentColor">Client 进程</text>
        <path d="M45 41 V96 l-4 -5 m4 5 l4 -5 M105 96 V41 l-4 5 m4 -5 l4 5" stroke="#64748b" fill="none"></path>
        <text x="30" y="70" font-size="9" text-anchor="middle" fill="currentColor">stdin</text>
        <text x="122" y="70" font-size="9" text-anchor="middle" fill="currentColor">stdout</text>
        <rect x="15" y="96" width="120" height="36" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".1"></rect>
        <text x="75" y="118" font-size="11" text-anchor="middle" fill="currentColor">Server 子进程</text>
      </svg>
      <div class="d-caption">适合本地工具、IDE、CLI 和进程间通信。</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 2);">
      <strong>Streamable HTTP</strong>
      <svg viewBox="0 0 150 145" width="100%">
        <rect x="15" y="5" width="120" height="36" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
        <text x="75" y="27" font-size="11" text-anchor="middle" fill="currentColor">Client</text>
        <path d="M75 41 V96" stroke="#64748b" stroke-dasharray="4 3"></path>
        <rect x="32" y="55" width="86" height="25" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".1"></rect>
        <text x="75" y="71" font-size="10" text-anchor="middle" fill="currentColor">HTTP / SSE</text>
        <rect x="15" y="96" width="120" height="36" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".1"></rect>
        <text x="75" y="118" font-size="11" text-anchor="middle" fill="currentColor">远程 Server</text>
      </svg>
      <div class="d-caption">适合远程部署、企业共享服务和网络访问。</div>
    </div>
  </div></div>
```

stdio 模式下，客户端通常启动一个 Server 子进程，通过标准输入输出交换消息。

特别需要注意：**Server 不能随意向 stdout 打印调试日志。** 因为 stdout 承载协议消息，普通日志可能破坏消息解析。日志可以输出到 stderr。

Streamable HTTP 则通过 HTTP 进行通信，并可根据协议要求使用 SSE 流式传输。它不等同于早期独立的 HTTP+SSE 传输设计。

## 七、一次完整的 MCP 工具调用如何发生？

```svg
<svg viewBox="0 0 350 400" width="100%">
    <rect x="10" y="5" width="110" height="34" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
    <text x="65" y="26" font-size="12" text-anchor="middle" fill="currentColor">MCP Client</text>
    <rect x="230" y="5" width="110" height="34" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".1"></rect>
    <text x="285" y="26" font-size="12" text-anchor="middle" fill="currentColor">MCP Server</text>
    <path d="M65 39 V380 M285 39 V380" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <text x="175" y="63" font-size="10" text-anchor="middle" fill="currentColor">initialize</text>
      <path d="M65 73 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="108" font-size="10" text-anchor="middle" fill="currentColor">版本与 capabilities</text>
      <path d="M285 118 H65 l6 -4 m-6 4 l6 4" stroke="#16a34a" fill="none" stroke-width="1.3"></path>

      <text x="175" y="153" font-size="10" text-anchor="middle" fill="currentColor">notifications/initialized</text>
      <path d="M65 163 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="198" font-size="10" text-anchor="middle" fill="currentColor">tools/list</text>
      <path d="M65 208 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="243" font-size="10" text-anchor="middle" fill="currentColor">工具名称、描述、Schema</text>
      <path d="M285 253 H65 l6 -4 m-6 4 l6 4" stroke="#16a34a" fill="none" stroke-width="1.3"></path>

      <text x="175" y="288" font-size="10" text-anchor="middle" fill="currentColor">tools/call</text>
      <path d="M65 298 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="333" font-size="10" text-anchor="middle" fill="currentColor">工具执行结果</text>
      <path d="M285 343 H65 l6 -4 m-6 4 l6 4" stroke="#16a34a" fill="none" stroke-width="1.3"></path>

  </svg>
```

图4：初始化、能力协商、工具发现、工具执行的简化时序图。

### 7.1 初始化

客户端首先发送 `initialize` 请求，告知服务端自己使用的协议版本、客户端信息和支持的能力。

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "protocolVersion": "2025-11-25",
    "capabilities": {},
    "clientInfo": {
      "name": "enterprise-agent",
      "version": "1.0"
    }
  }
}
```

服务端返回协议版本、服务端信息及支持的能力。

如果版本不兼容，客户端不能直接假设双方能够正常通信。

### 7.2 能力协商

服务端可能返回：

```json
{
  "protocolVersion": "2025-11-25",
  "capabilities": {
    "tools": {}
  },
  "serverInfo": {
    "name": "ticket-server",
    "version": "1.0"
  }
}
```

这里声明了 Server 支持 Tools。

客户端完成初始化后，发送 `notifications/initialized` 通知。

### 7.3 工具发现

客户端发送：

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/list",
  "params": {}
}
```

Server 返回工具定义。

Host 可以根据当前任务、用户权限和上下文预算筛选工具，再将适当的工具提供给模型。

### 7.4 工具调用

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "name": "get_ticket",
    "arguments": {
      "ticket_id": "T1"
    }
  }
}
```

Server 完成业务查询后返回结果：

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "T1: open"
      }
    ],
    "isError": false
  }
}
```

Host 可以将结果交给模型，模型再组织成自然语言回答。

### 7.5 交互实验：亲自体验 MCP 生命周期

MCP 协议通信模拟器

```widget
<div class="d-grid" style="grid-template-columns:repeat(4,minmax(0,1fr));gap:calc(var(--d-unit)*1);"></div>
```

```widget
<div class="d-row" style=""><p class="d-p"><strong>Client 请求</strong></p><div style="flex:1;min-width:4px"></div><button class="d-btn d-btn-ghost" type="button"  data-copy-text=""><span class="d-icon" style="font-size:0.9em;">⧉</span></button></div>
```

```widget
<div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↕️</span></div>
```

**Server 响应**

```widget
<div class="d-row" style=""><button class="d-btn d-btn-outline" type="button"  data-bsid="b1">上一步</button><div style="flex:1;min-width:4px"></div><div class="d-caption">/4</div><div style="flex:1;min-width:4px"></div><button class="d-btn" type="button"  data-bsid="b2">下一步</button></div>
```

教学模拟器，不连接真实 MCP 服务。可在第四步修改工单编号，观察工具执行错误。

## 八、企业案例：统一企业 Agent 工具接入层

假设一家企业已经开发了多个 AI 助手，但不同助手重复对接业务系统，导致开发成本和维护成本越来越高。

我们可以设计一个统一的 MCP 工具服务体系。

```svg
<svg viewBox="0 0 350 355" width="100%">

      <rect x="5" y="5" width="110" height="35" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="60" y="27" font-size="11" text-anchor="middle" fill="currentColor">客服助手</text>
      <path d="M60 40 V55" stroke="#64748b"></path>

      <rect x="120" y="5" width="110" height="35" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="175" y="27" font-size="11" text-anchor="middle" fill="currentColor">运营助手</text>
      <path d="M175 40 V55" stroke="#64748b"></path>

      <rect x="235" y="5" width="110" height="35" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="290" y="27" font-size="11" text-anchor="middle" fill="currentColor">行政助手</text>
      <path d="M290 40 V55" stroke="#64748b"></path>

    <rect x="5" y="55" width="340" height="55" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".08"></rect>
    <text x="175" y="76" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">企业 Agent Runtime</text>
    <text x="175" y="95" font-size="10" text-anchor="middle" fill="currentColor">模型调用 · MCP Client · 工具筛选</text>
    <path d="M175 110 V127" stroke="#64748b"></path>
    <rect x="5" y="127" width="340" height="48" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="175" y="146" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">企业安全控制层</text>
    <text x="175" y="163" font-size="10" text-anchor="middle" fill="currentColor">身份 · RBAC · 审批 · 限流 · 审计</text>

      <path d="M60 175 V200" stroke="#64748b"></path>
      <rect x="5" y="200" width="110" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="60" y="220" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">工单 MCP</text>
      <text x="60" y="237" font-size="9" text-anchor="middle" fill="currentColor">业务权限校验</text>
      <path d="M60 250 V275" stroke="#64748b"></path>
      <rect x="5" y="275" width="110" height="45" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="60" y="302" font-size="11" text-anchor="middle" fill="currentColor">工单 API</text>

      <path d="M175 175 V200" stroke="#64748b"></path>
      <rect x="120" y="200" width="110" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="175" y="220" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">知识库 MCP</text>
      <text x="175" y="237" font-size="9" text-anchor="middle" fill="currentColor">业务权限校验</text>
      <path d="M175 250 V275" stroke="#64748b"></path>
      <rect x="120" y="275" width="110" height="45" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="175" y="302" font-size="11" text-anchor="middle" fill="currentColor">文档存储</text>

      <path d="M290 175 V200" stroke="#64748b"></path>
      <rect x="235" y="200" width="110" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="290" y="220" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">报表 MCP</text>
      <text x="290" y="237" font-size="9" text-anchor="middle" fill="currentColor">业务权限校验</text>
      <path d="M290 250 V275" stroke="#64748b"></path>
      <rect x="235" y="275" width="110" height="45" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="290" y="302" font-size="11" text-anchor="middle" fill="currentColor">数据仓库</text>

    <text x="175" y="344" font-size="10" text-anchor="middle" fill="currentColor">业务服务仍然保留最终的数据访问控制</text>
  </svg>
```

### 8.1 企业工具设计示例

| 工具 | 功能 | 权限策略 |
|---|---|---|
| get_ticket | 查询工单 | 只读、租户隔离 |
| search_knowledge | 检索知识库 | 文档访问权限 |
| get_sales_report | 查询销售报表 | 部门级授权 |
| create_ticket | 创建工单 | 写入授权、幂等控制 |
| approve_expense | 审批报销 | 审批人授权、人工确认 |

MCP 负责提供标准化的能力接口，但业务权限必须由可信程序和业务系统执行。

Agent 不能因为发现了 `approve_expense` 工具，就认为自己有权批准报销。

### 8.2 MCP 是否适合接入大模型网关？

结合你此前研究的大模型网关，可以进一步理解两者的关系。

```svg
<svg viewBox="0 0 340 215" width="100%">
    <rect x="95" y="5" width="150" height="35" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".1"></rect>
    <text x="170" y="27" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Agent Runtime</text>
    <path d="M170 40 V60 H85 V82 M170 60 H255 V82" stroke="#64748b" fill="none"></path>
    <rect x="5" y="82" width="160" height="50" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
    <text x="85" y="102" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Model Gateway</text>
    <text x="85" y="119" font-size="10" text-anchor="middle" fill="currentColor">模型路由 / Token 计费</text>
    <rect x="175" y="82" width="160" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
    <text x="255" y="102" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">MCP 工具接入层</text>
    <text x="255" y="119" font-size="10" text-anchor="middle" fill="currentColor">工具发现 / 调用控制</text>
    <path d="M85 132 V160 M255 132 V160" stroke="#64748b"></path>
    <rect x="5" y="160" width="160" height="38" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="85" y="183" font-size="11" text-anchor="middle" fill="currentColor">不同厂商的大模型</text>
    <rect x="175" y="160" width="160" height="38" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="255" y="183" font-size="11" text-anchor="middle" fill="currentColor">企业 MCP Servers</text>
  </svg>
```

Model Gateway 主要解决模型接入、路由、Token 额度、计费等问题。

MCP 工具接入层主要解决外部能力的发现和调用问题。

两者可以共享任务追踪、租户身份、预算和审计基础设施，但不应该因为都属于 AI 基础设施，就将两者的职责混在一起。

尤其在多 Agent 系统中，模型调用和工具调用可能分别产生费用，因此需要在任务层面进行统一成本归集。

## 九、MCP 的安全边界

MCP 的标准化能力越强，企业就越需要重视安全问题。

| 风险 | 产生原因 | 防护措施 |
|---|---|---|
| 工具越权 | 模型选择未授权工具 | 服务端权限校验 |
| Prompt Injection | 外部资源包含恶意指令 | 数据与指令隔离 |
| 数据泄露 | 将敏感信息传给外部 Server | 数据分类、最小化传输 |
| 工具描述欺骗 | 不可信 Server 提供误导描述 | Server 信任管理 |
| 重复业务操作 | 网络异常后重复调用 | 幂等键、业务状态检查 |
| 无限调用 | Agent 控制循环缺少限制 | 次数、时间和费用预算 |

官方规范也明确强调用户控制、数据隐私、工具安全及授权的重要性。协议本身不能自动落实所有这些安全原则。

### 9.1 交互实验：模拟企业工具权限检查

企业 MCP 权限模拟器
当前用户身份

- 普通员工

- 审批主管

模型请求调用的工具

- 目标数据属于当前租户

- 已完成人工确认

---

---

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">○</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">****</p><div class="d-caption"> </div></div></div>
```

这是简化的教学权限策略，并非生产环境完整 RBAC 实现。

---

## 十、代码实践：从零实现最小 MCP 通信

今天不使用 MCP SDK，而是直接通过 Python 标准库实现 JSON-RPC 消息交换。

这样做的目的，是让你看清 SDK 背后究竟做了什么。

### 10.1 实验环境

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 网络连接 | 不需要 |
| 传输方式 | stdio |
| 业务数据 | Mock 工单 |
| 协议基准 | MCP 2025-11-25 |

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="sandbox:/mnt/data/day48.py" target="_blank" rel="noopener">下载完整实践源码 day48.py</a></strong></p><div class="d-caption">包含 Client、Server、初始化、工具发现、工具调用及测试。</div></div></div>
```

### 10.2 实验架构

```svg
<svg viewBox="0 0 340 185" width="100%">
    <rect x="5" y="10" width="140" height="130" rx="7" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".07"></rect>
    <text x="75" y="33" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Client 进程</text>

      <text x="75" y="57" font-size="11" text-anchor="middle" fill="currentColor">subprocess.Popen</text>

      <text x="75" y="78" font-size="11" text-anchor="middle" fill="currentColor">send()</text>

      <text x="75" y="99" font-size="11" text-anchor="middle" fill="currentColor">JSON 编解码</text>

      <text x="75" y="120" font-size="11" text-anchor="middle" fill="currentColor">测试断言</text>

    <rect x="195" y="10" width="140" height="130" rx="7" stroke="#16a34a" fill="#16a34a" fill-opacity=".07"></rect>
    <text x="265" y="33" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Server 子进程</text>

      <text x="265" y="57" font-size="11" text-anchor="middle" fill="currentColor">serve()</text>

      <text x="265" y="78" font-size="11" text-anchor="middle" fill="currentColor">方法路由</text>

      <text x="265" y="99" font-size="11" text-anchor="middle" fill="currentColor">参数校验</text>

      <text x="265" y="120" font-size="11" text-anchor="middle" fill="currentColor">Mock 工单查询</text>

    <path d="M145 55 H195 l-5 -4 m5 4 l-5 4 M195 105 H145 l5 -4 m-5 4 l5 4" stroke="#64748b" fill="none"></path>
    <text x="170" y="46" font-size="9" text-anchor="middle" fill="currentColor">stdin</text>
    <text x="170" y="96" font-size="9" text-anchor="middle" fill="currentColor">stdout</text>
    <text x="170" y="165" font-size="11" text-anchor="middle" fill="currentColor">两个独立进程通过 JSON 消息通信</text>
  </svg>
```

### 10.3 完整源码

```python
import json
import subprocess
import sys

SCHEMA = {
    "type": "object",
    "properties": {
        "ticket_id": {"type": "string"}
    },
    "required": ["ticket_id"],
    "additionalProperties": False
}

def serve():
    ready = False

    for line in sys.stdin:
        req = json.loads(line)
        method = req["method"]

        if method == "notifications/initialized":
            ready = True
            continue

        result = None
        error = None

        if method == "initialize":
            result = {
                "protocolVersion": "2025-11-25",
                "capabilities": {"tools": {}},
                "serverInfo": {
                    "name": "tickets-demo",
                    "version": "1.0"
                }
            }

        elif not ready:
            error = {
                "code": -32000,
                "message": "Not initialized"
            }

        elif method == "tools/list":
            result = {
                "tools": [{
                    "name": "get_ticket",
                    "description": "Read a demo ticket",
                    "inputSchema": SCHEMA
                }]
            }

        elif method == "tools/call":
            p = req.get("params", {})
            a = p.get("arguments", {})

            if (
                p.get("name") != "get_ticket"
                or not isinstance(a, dict)
                or set(a) != {"ticket_id"}
                or not isinstance(a["ticket_id"], str)
            ):
                error = {
                    "code": -32602,
                    "message": "Invalid tool or arguments"
                }
            else:
                ok = a["ticket_id"] == "T1"
                result = {
                    "content": [{
                        "type": "text",
                        "text": (
                            "T1: open" if ok
                            else "Ticket unavailable"
                        )
                    }],
                    "isError": not ok
                }

        else:
            error = {
                "code": -32601,
                "message": "Method not found"
            }

        response = {
            "jsonrpc": "2.0",
            "id": req["id"]
        }

        response.update(
            {"error": error} if error
            else {"result": result}
        )

        print(json.dumps(response), flush=True)

def demo():
    with subprocess.Popen(
        [sys.executable, __file__, "server"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True
    ) as p:

        def send(method, params=None, ident=None):
            msg = {
                "jsonrpc": "2.0",
                "method": method
            }

            if params is not None:
                msg["params"] = params

            if ident is not None:
                msg["id"] = ident

            p.stdin.write(json.dumps(msg) + "\n")
            p.stdin.flush()

            if ident is not None:
                response = json.loads(
                    p.stdout.readline()
                )
                assert response["id"] == ident
                return response

        init = send("initialize", {
            "protocolVersion": "2025-11-25",
            "capabilities": {},
            "clientInfo": {
                "name": "demo",
                "version": "1.0"
            }
        }, 1)

        assert (
            init["result"]["protocolVersion"]
            == "2025-11-25"
        )

        send("notifications/initialized")

        tools = send(
            "tools/list", {}, 2
        )["result"]["tools"]

        assert tools[0]["name"] == "get_ticket"

        for i, ticket in enumerate(["T1", "T2"], 3):
            r = send("tools/call", {
                "name": "get_ticket",
                "arguments": {
                    "ticket_id": ticket
                }
            }, i)["result"]

            assert r["isError"] == (ticket != "T1")
            print(r)

        assert send("tools/call", {
            "name": "delete_ticket",
            "arguments": {}
        }, 5)["error"]["code"] == -32602

        p.stdin.close()

    print("5 checks passed")

if __name__ == "__main__":
    if sys.argv[1:] == ["server"]:
        serve()
    else:
        demo()
```

### 10.4 关键源码解析

**第一处：启动独立 Server 进程。**

```python
subprocess.Popen(
    [sys.executable, __file__, "server"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    text=True
)
```

这段代码启动一个独立 Python 进程作为 Server。

Client 与 Server 不是直接调用同一个进程中的函数，而是通过管道交换 JSON 消息。

这就是本地 stdio 通信的核心思想。

**第二处：方法路由。**

```text
method = req["method"]

if method == "initialize":
    ...
elif method == "tools/list":
    ...
elif method == "tools/call":
    ...
```

Server 根据 JSON-RPC 的 `method` 字段选择对应处理逻辑。

你可以将它类比为传统 Web 服务中的路由分发器。

**第三处：工具参数校验。**

```text
if (
    p.get("name") != "get_ticket"
    or not isinstance(a, dict)
    or set(a) != {"ticket_id"}
    or not isinstance(a["ticket_id"], str)
):
    ...
```

即使工具参数是模型生成的，也必须经过程序校验。

本实验手动校验了工具名称、参数类型和参数字段。生产环境应使用完善的 Schema 校验机制。

**第四处：区分协议错误与工具执行错误。**

当请求指定不存在的工具或者参数非法时，本实验返回 JSON-RPC 错误。

当工具请求合法，但工单不存在时，则返回：

```json
{
  "content": [
    {
      "type": "text",
      "text": "Ticket unavailable"
    }
  ],
  "isError": true
}
```

这使上层 Agent 能够区分调用本身的问题和实际业务执行的问题，并采取不同的处理策略。

### 10.5 启动与测试

按上文步骤创建代码文件后，在终端执行：

```bash
python3 day48.py
```

本次实际运行输出如下：

```text
{'content': [{'type': 'text', 'text': 'T1: open'}], 'isError': False}
{'content': [{'type': 'text', 'text': 'Ticket unavailable'}], 'isError': True}
5 checks passed
```

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><p class="d-p"><strong>本次实际运行测试</strong></p><div style="flex:1;min-width:4px"></div><span class="d-badge">5/5 通过</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">初始化协议版本检查</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">工具发现检查</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">正常工单查询</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">不存在的工单处理</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">未定义工具拒绝调用</span></div></div>
```

### 10.6 本实验与生产级 MCP 的差距

本实验已经真实运行了两个独立进程之间的通信，但它不是一个完整、经过协议一致性认证的 MCP Server。

它尚未实现完整的版本协商、消息异常处理、分页、取消、超时、并发请求、远程授权和全部协议能力。

因此，本实验适合用于学习底层原理，不建议直接作为生产环境的 MCP 实现。

真实项目中应优先使用经过维护的 MCP SDK。

## 十一、MCP 什么时候值得使用？

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">工具集成复杂度模拟器</div><div class="d-row" style=""><span class="d-label">AI 应用数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">3</span></div><input type="range" class="d-slider-input" min="1" max="20" step="1" value="3" style="--fill:10.53%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">业务系统数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>5</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">5</span></div><input type="range" class="d-slider-input" min="1" max="20" step="1" value="5" style="--fill:21.05%" data-sid="c2" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">独立点对点适配</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>15</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:22px;border-radius:4px;"><div class="d-box d-bar" style="background:#64748b;width:100%;height:100%;border-radius:4px;"></div></div><div class="d-row" style=""><span style="font-size:.86em;">标准化共享适配</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>8</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:22px;border-radius:4px;"><div class="d-box d-bar" style="background:#16a34a;width:53.333333333333336%;height:100%;border-radius:4px;"></div></div></div><div class="d-caption">假设每个应用需要接入所有系统，并且每端只需实现一次通用适配。该模型不代表实际连接数、开发工时或 MCP 独有的收益。</div></div>
```

如果你只有一个 Agent，且只有两三个简单的本地函数，那么直接使用 Function Calling 和普通工具注册机制可能就足够了。

当你拥有多个 AI 应用、大量业务系统、需要复用工具能力或者希望支持第三方 AI 客户端时，MCP 的标准化价值会更加明显。

| 使用场景 | 建议 |
|---|---|
| 单个简单 Agent | 普通工具函数 |
| 固定业务工作流 | 普通 API 或 SDK |
| 多个 Agent 共享工具 | 考虑 MCP |
| IDE 接入外部工具 | MCP |
| 企业统一 AI 工具生态 | MCP + 企业安全控制 |
| 高频、低延迟内部计算 | 评估直接函数调用 |

## 十二、每日作业

```widget
<div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">第48课作业清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5</div></div>
```

提交作业自查记录

## 十三、课后自测

```widget
<div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">MCP 基础知识测试</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5 已答</div></div>
```

提交并查看答案

## 十四、本节知识总结

```svg
<svg viewBox="0 0 350 325" width="100%">
    <rect x="65" y="5" width="220" height="38" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
    <text x="175" y="28" font-size="14" font-weight="bold" text-anchor="middle" fill="currentColor">MCP 知识结构</text>
    <path d="M175 43 V55 H85 V70 M175 55 H265 V70" stroke="#64748b" fill="none"></path>

      <rect x="5" y="70" width="165" height="115" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".05"></rect>
      <text x="87.5" y="90" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">架构组成</text>

        <rect x="13" y="99" width="149" height="22" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="114" font-size="10" text-anchor="middle" fill="currentColor">Host：应用协调</text>

        <rect x="13" y="125" width="149" height="22" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="140" font-size="10" text-anchor="middle" fill="currentColor">Client：协议通信</text>

        <rect x="13" y="151" width="149" height="22" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="166" font-size="10" text-anchor="middle" fill="currentColor">Server：能力提供</text>

      <rect x="180" y="70" width="165" height="115" rx="6" stroke="#16a34a" fill="#16a34a" fill-opacity=".05"></rect>
      <text x="262.5" y="90" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">核心能力</text>

        <rect x="188" y="99" width="149" height="22" rx="4" fill="#16a34a" fill-opacity=".09"></rect>
        <text x="262.5" y="114" font-size="10" text-anchor="middle" fill="currentColor">Tools：工具</text>

        <rect x="188" y="125" width="149" height="22" rx="4" fill="#16a34a" fill-opacity=".09"></rect>
        <text x="262.5" y="140" font-size="10" text-anchor="middle" fill="currentColor">Resources：资源</text>

        <rect x="188" y="151" width="149" height="22" rx="4" fill="#16a34a" fill-opacity=".09"></rect>
        <text x="262.5" y="166" font-size="10" text-anchor="middle" fill="currentColor">Prompts：模板</text>

      <rect x="5" y="195" width="165" height="115" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".05"></rect>
      <text x="87.5" y="215" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">底层机制</text>

        <rect x="13" y="224" width="149" height="22" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="87.5" y="239" font-size="10" text-anchor="middle" fill="currentColor">JSON-RPC 2.0</text>

        <rect x="13" y="250" width="149" height="22" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="87.5" y="265" font-size="10" text-anchor="middle" fill="currentColor">初始化与能力协商</text>

        <rect x="13" y="276" width="149" height="22" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="87.5" y="291" font-size="10" text-anchor="middle" fill="currentColor">stdio / HTTP</text>

      <rect x="180" y="195" width="165" height="115" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".05"></rect>
      <text x="262.5" y="215" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">企业工程保障</text>

        <rect x="188" y="224" width="149" height="22" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="239" font-size="10" text-anchor="middle" fill="currentColor">身份与权限</text>

        <rect x="188" y="250" width="149" height="22" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="265" font-size="10" text-anchor="middle" fill="currentColor">参数与结果校验</text>

        <rect x="188" y="276" width="149" height="22" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="291" font-size="10" text-anchor="middle" fill="currentColor">审计、预算、审批</text>

  </svg>
```

学完本节课，希望你建立起一个完整的认知：

**LLM 提供智能推理能力，Agent Runtime 负责决策和执行控制，MCP 提供标准化的外部能力接入方式，业务系统负责真实操作和数据管理。**

它们不是相互替代的关系，而是共同构成企业 AI 系统的不同技术层次。

## 十五、参考资料

| 资料 | 阅读重点 |
|---|---|
| [MCP 官方协议规范 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25) | 协议架构、核心能力、安全原则 |
| [JSON-RPC 2.0 Specification](https://www.jsonrpc.org/specification) | 请求、响应、通知和错误 |
| [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) | 后续标准化工程实现 |

本次已实际访问 MCP 官方协议规范。其余两项作为延伸阅读资料，未逐页实时核验。本实验未依赖第三方 SDK，因此不存在未经确认的 SDK 接口版本问题。

## 五、MCP 提供哪些核心能力？

MCP Server 主要可以提供 Tools、Resources 和 Prompts 三类能力。客户端也可以支持 Sampling、Roots、Elicitation 等扩展交互能力。

### 5.1 Tools：工具

Tools 表示可以被调用的功能。

例如：

```json
{
  "name": "get_ticket",
  "description": "查询指定工单的处理状态",
  "inputSchema": {
    "type": "object",
    "properties": {
      "ticket_id": {
        "type": "string"
      }
    },
    "required": ["ticket_id"]
  }
}
```

它包含工具名称、功能描述和输入参数约束。

客户端可以通过 `tools/list` 发现工具，再通过 `tools/call` 请求执行。

### 5.2 Resources：资源

Resources 用于向应用提供可读取的上下文数据。

例如：

```text
policy://company/expense
ticket://T1
file:///documents/manual.md
```

这些 URI 是资源标识符的示例，具体支持哪些 URI 由 Server 决定。

客户端可以通过 `resources/list` 发现可列出的资源，并使用 `resources/read` 读取指定资源。

资源适合表达文档、配置、知识库内容和其他上下文信息。

### 5.3 Prompts：提示词模板

Prompts 用于提供可复用的提示词或交互模板。

例如企业可以提供：

```text
weekly_sales_report
customer_complaint_analysis
contract_review
```

客户端可以通过 `prompts/list` 发现模板，并通过 `prompts/get` 获取指定模板。

### 5.4 三种能力如何选择？

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:rgba(59,130,246,0.10);width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🔧</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Tools：执行能力</strong></p><div class="d-caption">查询工单、计算金额、创建任务等操作。</div><span style="font-size:.86em;">解决“可以做什么”的问题。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:rgba(22,163,74,0.10);width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🗄️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Resources：上下文数据</strong></p><div class="d-caption">企业制度、技术文档、业务记录等信息。</div><span style="font-size:.86em;">解决“可以读取什么”的问题。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:rgba(139,92,246,0.10);width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">💬</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Prompts：可复用模板</strong></p><div class="d-caption">报告生成、分析任务、业务审查等模板。</div><span style="font-size:.86em;">解决“如何组织交互”的问题。</span></div></div></div>
```

需要注意，读取数据也可以通过 Tools 实现，并不是所有只读操作都必须定义成 Resources。

例如带有复杂查询参数的工单搜索功能，就很适合设计成 Tool。

## 六、深入理解 MCP 底层通信

### 6.1 JSON-RPC 2.0 是什么？

MCP 的基础消息格式使用 JSON-RPC 2.0。

JSON-RPC 是一种远程过程调用规范，它定义了请求、响应、通知和错误的基本表达方式。

一次典型请求如下：

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/list",
  "params": {}
}
```

各字段含义如下。

| 字段 | 含义 |
|---|---|
| jsonrpc | JSON-RPC 协议版本 |
| id | 请求与响应的关联标识 |
| method | 请求执行的方法 |
| params | 方法所需参数 |

服务端返回：

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "tools": []
  }
}
```

客户端通过 `id` 将响应与原请求关联起来。

这里的 `id` 是 RPC 请求关联标识，不应该直接拿来充当企业业务任务 ID 或跨系统 Trace ID。

### 6.2 请求与通知的区别

请求包含 `id`，通常需要对应响应。

通知不包含 `id`，接收方不应为该通知发送 JSON-RPC 响应。

例如初始化完成通知：

```json
{
  "jsonrpc": "2.0",
  "method": "notifications/initialized"
}
```

### 6.3 MCP 的传输层

JSON-RPC 定义的是消息结构，但消息如何在进程或者网络之间传输，还需要传输层。

MCP 常见的标准传输方式包括 stdio 和 Streamable HTTP。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 2);">
      <strong>stdio</strong>
      <svg viewBox="0 0 150 145" width="100%">
        <rect x="15" y="5" width="120" height="36" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
        <text x="75" y="27" font-size="11" text-anchor="middle" fill="currentColor">Client 进程</text>
        <path d="M45 41 V96 l-4 -5 m4 5 l4 -5 M105 96 V41 l-4 5 m4 -5 l4 5" stroke="#64748b" fill="none"></path>
        <text x="30" y="70" font-size="9" text-anchor="middle" fill="currentColor">stdin</text>
        <text x="122" y="70" font-size="9" text-anchor="middle" fill="currentColor">stdout</text>
        <rect x="15" y="96" width="120" height="36" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".1"></rect>
        <text x="75" y="118" font-size="11" text-anchor="middle" fill="currentColor">Server 子进程</text>
      </svg>
      <div class="d-caption">适合本地工具、IDE、CLI 和进程间通信。</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 2);">
      <strong>Streamable HTTP</strong>
      <svg viewBox="0 0 150 145" width="100%">
        <rect x="15" y="5" width="120" height="36" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
        <text x="75" y="27" font-size="11" text-anchor="middle" fill="currentColor">Client</text>
        <path d="M75 41 V96" stroke="#64748b" stroke-dasharray="4 3"></path>
        <rect x="32" y="55" width="86" height="25" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".1"></rect>
        <text x="75" y="71" font-size="10" text-anchor="middle" fill="currentColor">HTTP / SSE</text>
        <rect x="15" y="96" width="120" height="36" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".1"></rect>
        <text x="75" y="118" font-size="11" text-anchor="middle" fill="currentColor">远程 Server</text>
      </svg>
      <div class="d-caption">适合远程部署、企业共享服务和网络访问。</div>
    </div>
  </div></div>
```

stdio 模式下，客户端通常启动一个 Server 子进程，通过标准输入输出交换消息。

特别需要注意：**Server 不能随意向 stdout 打印调试日志。** 因为 stdout 承载协议消息，普通日志可能破坏消息解析。日志可以输出到 stderr。

Streamable HTTP 则通过 HTTP 进行通信，并可根据协议要求使用 SSE 流式传输。它不等同于早期独立的 HTTP+SSE 传输设计。

## 七、一次完整的 MCP 工具调用如何发生？

```svg
<svg viewBox="0 0 350 400" width="100%">
    <rect x="10" y="5" width="110" height="34" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
    <text x="65" y="26" font-size="12" text-anchor="middle" fill="currentColor">MCP Client</text>
    <rect x="230" y="5" width="110" height="34" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".1"></rect>
    <text x="285" y="26" font-size="12" text-anchor="middle" fill="currentColor">MCP Server</text>
    <path d="M65 39 V380 M285 39 V380" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <text x="175" y="63" font-size="10" text-anchor="middle" fill="currentColor">initialize</text>
      <path d="M65 73 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="108" font-size="10" text-anchor="middle" fill="currentColor">版本与 capabilities</text>
      <path d="M285 118 H65 l6 -4 m-6 4 l6 4" stroke="#16a34a" fill="none" stroke-width="1.3"></path>

      <text x="175" y="153" font-size="10" text-anchor="middle" fill="currentColor">notifications/initialized</text>
      <path d="M65 163 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="198" font-size="10" text-anchor="middle" fill="currentColor">tools/list</text>
      <path d="M65 208 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="243" font-size="10" text-anchor="middle" fill="currentColor">工具名称、描述、Schema</text>
      <path d="M285 253 H65 l6 -4 m-6 4 l6 4" stroke="#16a34a" fill="none" stroke-width="1.3"></path>

      <text x="175" y="288" font-size="10" text-anchor="middle" fill="currentColor">tools/call</text>
      <path d="M65 298 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="333" font-size="10" text-anchor="middle" fill="currentColor">工具执行结果</text>
      <path d="M285 343 H65 l6 -4 m-6 4 l6 4" stroke="#16a34a" fill="none" stroke-width="1.3"></path>

  </svg>
```

图4：初始化、能力协商、工具发现、工具执行的简化时序图。

### 7.1 初始化

客户端首先发送 `initialize` 请求，告知服务端自己使用的协议版本、客户端信息和支持的能力。

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "protocolVersion": "2025-11-25",
    "capabilities": {},
    "clientInfo": {
      "name": "enterprise-agent",
      "version": "1.0"
    }
  }
}
```

服务端返回协议版本、服务端信息及支持的能力。

如果版本不兼容，客户端不能直接假设双方能够正常通信。

### 7.2 能力协商

服务端可能返回：

```json
{
  "protocolVersion": "2025-11-25",
  "capabilities": {
    "tools": {}
  },
  "serverInfo": {
    "name": "ticket-server",
    "version": "1.0"
  }
}
```

这里声明了 Server 支持 Tools。

客户端完成初始化后，发送 `notifications/initialized` 通知。

### 7.3 工具发现

客户端发送：

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/list",
  "params": {}
}
```

Server 返回工具定义。

Host 可以根据当前任务、用户权限和上下文预算筛选工具，再将适当的工具提供给模型。

### 7.4 工具调用

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "name": "get_ticket",
    "arguments": {
      "ticket_id": "T1"
    }
  }
}
```

Server 完成业务查询后返回结果：

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "T1: open"
      }
    ],
    "isError": false
  }
}
```

Host 可以将结果交给模型，模型再组织成自然语言回答。

### 7.5 交互实验：亲自体验 MCP 生命周期

MCP 协议通信模拟器

```widget
<div class="d-grid" style="grid-template-columns:repeat(4,minmax(0,1fr));gap:calc(var(--d-unit)*1);"></div>
```

```widget
<div class="d-row" style=""><p class="d-p"><strong>Client 请求</strong></p><div style="flex:1;min-width:4px"></div><button class="d-btn d-btn-ghost" type="button"  data-copy-text=""><span class="d-icon" style="font-size:0.9em;">⧉</span></button></div>
```

```widget
<div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↕️</span></div>
```

**Server 响应**

```widget
<div class="d-row" style=""><button class="d-btn d-btn-outline" type="button"  data-bsid="b1">上一步</button><div style="flex:1;min-width:4px"></div><div class="d-caption">/4</div><div style="flex:1;min-width:4px"></div><button class="d-btn" type="button"  data-bsid="b2">下一步</button></div>
```

教学模拟器，不连接真实 MCP 服务。可在第四步修改工单编号，观察工具执行错误。

## 八、企业案例：统一企业 Agent 工具接入层

假设一家企业已经开发了多个 AI 助手，但不同助手重复对接业务系统，导致开发成本和维护成本越来越高。

我们可以设计一个统一的 MCP 工具服务体系。

```svg
<svg viewBox="0 0 350 355" width="100%">

      <rect x="5" y="5" width="110" height="35" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="60" y="27" font-size="11" text-anchor="middle" fill="currentColor">客服助手</text>
      <path d="M60 40 V55" stroke="#64748b"></path>

      <rect x="120" y="5" width="110" height="35" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="175" y="27" font-size="11" text-anchor="middle" fill="currentColor">运营助手</text>
      <path d="M175 40 V55" stroke="#64748b"></path>

      <rect x="235" y="5" width="110" height="35" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="290" y="27" font-size="11" text-anchor="middle" fill="currentColor">行政助手</text>
      <path d="M290 40 V55" stroke="#64748b"></path>

    <rect x="5" y="55" width="340" height="55" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".08"></rect>
    <text x="175" y="76" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">企业 Agent Runtime</text>
    <text x="175" y="95" font-size="10" text-anchor="middle" fill="currentColor">模型调用 · MCP Client · 工具筛选</text>
    <path d="M175 110 V127" stroke="#64748b"></path>
    <rect x="5" y="127" width="340" height="48" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="175" y="146" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">企业安全控制层</text>
    <text x="175" y="163" font-size="10" text-anchor="middle" fill="currentColor">身份 · RBAC · 审批 · 限流 · 审计</text>

      <path d="M60 175 V200" stroke="#64748b"></path>
      <rect x="5" y="200" width="110" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="60" y="220" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">工单 MCP</text>
      <text x="60" y="237" font-size="9" text-anchor="middle" fill="currentColor">业务权限校验</text>
      <path d="M60 250 V275" stroke="#64748b"></path>
      <rect x="5" y="275" width="110" height="45" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="60" y="302" font-size="11" text-anchor="middle" fill="currentColor">工单 API</text>

      <path d="M175 175 V200" stroke="#64748b"></path>
      <rect x="120" y="200" width="110" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="175" y="220" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">知识库 MCP</text>
      <text x="175" y="237" font-size="9" text-anchor="middle" fill="currentColor">业务权限校验</text>
      <path d="M175 250 V275" stroke="#64748b"></path>
      <rect x="120" y="275" width="110" height="45" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="175" y="302" font-size="11" text-anchor="middle" fill="currentColor">文档存储</text>

      <path d="M290 175 V200" stroke="#64748b"></path>
      <rect x="235" y="200" width="110" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="290" y="220" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">报表 MCP</text>
      <text x="290" y="237" font-size="9" text-anchor="middle" fill="currentColor">业务权限校验</text>
      <path d="M290 250 V275" stroke="#64748b"></path>
      <rect x="235" y="275" width="110" height="45" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="290" y="302" font-size="11" text-anchor="middle" fill="currentColor">数据仓库</text>

    <text x="175" y="344" font-size="10" text-anchor="middle" fill="currentColor">业务服务仍然保留最终的数据访问控制</text>
  </svg>
```

### 8.1 企业工具设计示例

| 工具 | 功能 | 权限策略 |
|---|---|---|
| get_ticket | 查询工单 | 只读、租户隔离 |
| search_knowledge | 检索知识库 | 文档访问权限 |
| get_sales_report | 查询销售报表 | 部门级授权 |
| create_ticket | 创建工单 | 写入授权、幂等控制 |
| approve_expense | 审批报销 | 审批人授权、人工确认 |

MCP 负责提供标准化的能力接口，但业务权限必须由可信程序和业务系统执行。

Agent 不能因为发现了 `approve_expense` 工具，就认为自己有权批准报销。

### 8.2 MCP 是否适合接入大模型网关？

结合你此前研究的大模型网关，可以进一步理解两者的关系。

```svg
<svg viewBox="0 0 340 215" width="100%">
    <rect x="95" y="5" width="150" height="35" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".1"></rect>
    <text x="170" y="27" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Agent Runtime</text>
    <path d="M170 40 V60 H85 V82 M170 60 H255 V82" stroke="#64748b" fill="none"></path>
    <rect x="5" y="82" width="160" height="50" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
    <text x="85" y="102" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Model Gateway</text>
    <text x="85" y="119" font-size="10" text-anchor="middle" fill="currentColor">模型路由 / Token 计费</text>
    <rect x="175" y="82" width="160" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
    <text x="255" y="102" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">MCP 工具接入层</text>
    <text x="255" y="119" font-size="10" text-anchor="middle" fill="currentColor">工具发现 / 调用控制</text>
    <path d="M85 132 V160 M255 132 V160" stroke="#64748b"></path>
    <rect x="5" y="160" width="160" height="38" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="85" y="183" font-size="11" text-anchor="middle" fill="currentColor">不同厂商的大模型</text>
    <rect x="175" y="160" width="160" height="38" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="255" y="183" font-size="11" text-anchor="middle" fill="currentColor">企业 MCP Servers</text>
  </svg>
```

Model Gateway 主要解决模型接入、路由、Token 额度、计费等问题。

MCP 工具接入层主要解决外部能力的发现和调用问题。

两者可以共享任务追踪、租户身份、预算和审计基础设施，但不应该因为都属于 AI 基础设施，就将两者的职责混在一起。

尤其在多 Agent 系统中，模型调用和工具调用可能分别产生费用，因此需要在任务层面进行统一成本归集。

## 九、MCP 的安全边界

MCP 的标准化能力越强，企业就越需要重视安全问题。

| 风险 | 产生原因 | 防护措施 |
|---|---|---|
| 工具越权 | 模型选择未授权工具 | 服务端权限校验 |
| Prompt Injection | 外部资源包含恶意指令 | 数据与指令隔离 |
| 数据泄露 | 将敏感信息传给外部 Server | 数据分类、最小化传输 |
| 工具描述欺骗 | 不可信 Server 提供误导描述 | Server 信任管理 |
| 重复业务操作 | 网络异常后重复调用 | 幂等键、业务状态检查 |
| 无限调用 | Agent 控制循环缺少限制 | 次数、时间和费用预算 |

官方规范也明确强调用户控制、数据隐私、工具安全及授权的重要性。协议本身不能自动落实所有这些安全原则。

### 9.1 交互实验：模拟企业工具权限检查

企业 MCP 权限模拟器
当前用户身份

- 普通员工

- 审批主管

模型请求调用的工具

- 目标数据属于当前租户

- 已完成人工确认

---

---

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">○</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">****</p><div class="d-caption"> </div></div></div>
```

这是简化的教学权限策略，并非生产环境完整 RBAC 实现。

---

## 十、代码实践：从零实现最小 MCP 通信

今天不使用 MCP SDK，而是直接通过 Python 标准库实现 JSON-RPC 消息交换。

这样做的目的，是让你看清 SDK 背后究竟做了什么。

### 10.1 实验环境

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 网络连接 | 不需要 |
| 传输方式 | stdio |
| 业务数据 | Mock 工单 |
| 协议基准 | MCP 2025-11-25 |

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="sandbox:/mnt/data/day48.py" target="_blank" rel="noopener">下载完整实践源码 day48.py</a></strong></p><div class="d-caption">包含 Client、Server、初始化、工具发现、工具调用及测试。</div></div></div>
```

### 10.2 实验架构

```svg
<svg viewBox="0 0 340 185" width="100%">
    <rect x="5" y="10" width="140" height="130" rx="7" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".07"></rect>
    <text x="75" y="33" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Client 进程</text>

      <text x="75" y="57" font-size="11" text-anchor="middle" fill="currentColor">subprocess.Popen</text>

      <text x="75" y="78" font-size="11" text-anchor="middle" fill="currentColor">send()</text>

      <text x="75" y="99" font-size="11" text-anchor="middle" fill="currentColor">JSON 编解码</text>

      <text x="75" y="120" font-size="11" text-anchor="middle" fill="currentColor">测试断言</text>

    <rect x="195" y="10" width="140" height="130" rx="7" stroke="#16a34a" fill="#16a34a" fill-opacity=".07"></rect>
    <text x="265" y="33" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Server 子进程</text>

      <text x="265" y="57" font-size="11" text-anchor="middle" fill="currentColor">serve()</text>

      <text x="265" y="78" font-size="11" text-anchor="middle" fill="currentColor">方法路由</text>

      <text x="265" y="99" font-size="11" text-anchor="middle" fill="currentColor">参数校验</text>

      <text x="265" y="120" font-size="11" text-anchor="middle" fill="currentColor">Mock 工单查询</text>

    <path d="M145 55 H195 l-5 -4 m5 4 l-5 4 M195 105 H145 l5 -4 m-5 4 l5 4" stroke="#64748b" fill="none"></path>
    <text x="170" y="46" font-size="9" text-anchor="middle" fill="currentColor">stdin</text>
    <text x="170" y="96" font-size="9" text-anchor="middle" fill="currentColor">stdout</text>
    <text x="170" y="165" font-size="11" text-anchor="middle" fill="currentColor">两个独立进程通过 JSON 消息通信</text>
  </svg>
```

### 10.3 完整源码

```python
import json
import subprocess
import sys

SCHEMA = {
    "type": "object",
    "properties": {
        "ticket_id": {"type": "string"}
    },
    "required": ["ticket_id"],
    "additionalProperties": False
}

def serve():
    ready = False

    for line in sys.stdin:
        req = json.loads(line)
        method = req["method"]

        if method == "notifications/initialized":
            ready = True
            continue

        result = None
        error = None

        if method == "initialize":
            result = {
                "protocolVersion": "2025-11-25",
                "capabilities": {"tools": {}},
                "serverInfo": {
                    "name": "tickets-demo",
                    "version": "1.0"
                }
            }

        elif not ready:
            error = {
                "code": -32000,
                "message": "Not initialized"
            }

        elif method == "tools/list":
            result = {
                "tools": [{
                    "name": "get_ticket",
                    "description": "Read a demo ticket",
                    "inputSchema": SCHEMA
                }]
            }

        elif method == "tools/call":
            p = req.get("params", {})
            a = p.get("arguments", {})

            if (
                p.get("name") != "get_ticket"
                or not isinstance(a, dict)
                or set(a) != {"ticket_id"}
                or not isinstance(a["ticket_id"], str)
            ):
                error = {
                    "code": -32602,
                    "message": "Invalid tool or arguments"
                }
            else:
                ok = a["ticket_id"] == "T1"
                result = {
                    "content": [{
                        "type": "text",
                        "text": (
                            "T1: open" if ok
                            else "Ticket unavailable"
                        )
                    }],
                    "isError": not ok
                }

        else:
            error = {
                "code": -32601,
                "message": "Method not found"
            }

        response = {
            "jsonrpc": "2.0",
            "id": req["id"]
        }

        response.update(
            {"error": error} if error
            else {"result": result}
        )

        print(json.dumps(response), flush=True)

def demo():
    with subprocess.Popen(
        [sys.executable, __file__, "server"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True
    ) as p:

        def send(method, params=None, ident=None):
            msg = {
                "jsonrpc": "2.0",
                "method": method
            }

            if params is not None:
                msg["params"] = params

            if ident is not None:
                msg["id"] = ident

            p.stdin.write(json.dumps(msg) + "\n")
            p.stdin.flush()

            if ident is not None:
                response = json.loads(
                    p.stdout.readline()
                )
                assert response["id"] == ident
                return response

        init = send("initialize", {
            "protocolVersion": "2025-11-25",
            "capabilities": {},
            "clientInfo": {
                "name": "demo",
                "version": "1.0"
            }
        }, 1)

        assert (
            init["result"]["protocolVersion"]
            == "2025-11-25"
        )

        send("notifications/initialized")

        tools = send(
            "tools/list", {}, 2
        )["result"]["tools"]

        assert tools[0]["name"] == "get_ticket"

        for i, ticket in enumerate(["T1", "T2"], 3):
            r = send("tools/call", {
                "name": "get_ticket",
                "arguments": {
                    "ticket_id": ticket
                }
            }, i)["result"]

            assert r["isError"] == (ticket != "T1")
            print(r)

        assert send("tools/call", {
            "name": "delete_ticket",
            "arguments": {}
        }, 5)["error"]["code"] == -32602

        p.stdin.close()

    print("5 checks passed")

if __name__ == "__main__":
    if sys.argv[1:] == ["server"]:
        serve()
    else:
        demo()
```

### 10.4 关键源码解析

**第一处：启动独立 Server 进程。**

```python
subprocess.Popen(
    [sys.executable, __file__, "server"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    text=True
)
```

这段代码启动一个独立 Python 进程作为 Server。

Client 与 Server 不是直接调用同一个进程中的函数，而是通过管道交换 JSON 消息。

这就是本地 stdio 通信的核心思想。

**第二处：方法路由。**

```text
method = req["method"]

if method == "initialize":
    ...
elif method == "tools/list":
    ...
elif method == "tools/call":
    ...
```

Server 根据 JSON-RPC 的 `method` 字段选择对应处理逻辑。

你可以将它类比为传统 Web 服务中的路由分发器。

**第三处：工具参数校验。**

```text
if (
    p.get("name") != "get_ticket"
    or not isinstance(a, dict)
    or set(a) != {"ticket_id"}
    or not isinstance(a["ticket_id"], str)
):
    ...
```

即使工具参数是模型生成的，也必须经过程序校验。

本实验手动校验了工具名称、参数类型和参数字段。生产环境应使用完善的 Schema 校验机制。

**第四处：区分协议错误与工具执行错误。**

当请求指定不存在的工具或者参数非法时，本实验返回 JSON-RPC 错误。

当工具请求合法，但工单不存在时，则返回：

```json
{
  "content": [
    {
      "type": "text",
      "text": "Ticket unavailable"
    }
  ],
  "isError": true
}
```

这使上层 Agent 能够区分调用本身的问题和实际业务执行的问题，并采取不同的处理策略。

### 10.5 启动与测试

按上文步骤创建代码文件后，在终端执行：

```bash
python3 day48.py
```

本次实际运行输出如下：

```text
{'content': [{'type': 'text', 'text': 'T1: open'}], 'isError': False}
{'content': [{'type': 'text', 'text': 'Ticket unavailable'}], 'isError': True}
5 checks passed
```

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><p class="d-p"><strong>本次实际运行测试</strong></p><div style="flex:1;min-width:4px"></div><span class="d-badge">5/5 通过</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">初始化协议版本检查</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">工具发现检查</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">正常工单查询</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">不存在的工单处理</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">未定义工具拒绝调用</span></div></div>
```

### 10.6 本实验与生产级 MCP 的差距

本实验已经真实运行了两个独立进程之间的通信，但它不是一个完整、经过协议一致性认证的 MCP Server。

它尚未实现完整的版本协商、消息异常处理、分页、取消、超时、并发请求、远程授权和全部协议能力。

因此，本实验适合用于学习底层原理，不建议直接作为生产环境的 MCP 实现。

真实项目中应优先使用经过维护的 MCP SDK。

## 十一、MCP 什么时候值得使用？

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">工具集成复杂度模拟器</div><div class="d-row" style=""><span class="d-label">AI 应用数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">3</span></div><input type="range" class="d-slider-input" min="1" max="20" step="1" value="3" style="--fill:10.53%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">业务系统数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>5</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">5</span></div><input type="range" class="d-slider-input" min="1" max="20" step="1" value="5" style="--fill:21.05%" data-sid="c2" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">独立点对点适配</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>15</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:22px;border-radius:4px;"><div class="d-box d-bar" style="background:#64748b;width:100%;height:100%;border-radius:4px;"></div></div><div class="d-row" style=""><span style="font-size:.86em;">标准化共享适配</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>8</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:22px;border-radius:4px;"><div class="d-box d-bar" style="background:#16a34a;width:53.333333333333336%;height:100%;border-radius:4px;"></div></div></div><div class="d-caption">假设每个应用需要接入所有系统，并且每端只需实现一次通用适配。该模型不代表实际连接数、开发工时或 MCP 独有的收益。</div></div>
```

如果你只有一个 Agent，且只有两三个简单的本地函数，那么直接使用 Function Calling 和普通工具注册机制可能就足够了。

当你拥有多个 AI 应用、大量业务系统、需要复用工具能力或者希望支持第三方 AI 客户端时，MCP 的标准化价值会更加明显。

| 使用场景 | 建议 |
|---|---|
| 单个简单 Agent | 普通工具函数 |
| 固定业务工作流 | 普通 API 或 SDK |
| 多个 Agent 共享工具 | 考虑 MCP |
| IDE 接入外部工具 | MCP |
| 企业统一 AI 工具生态 | MCP + 企业安全控制 |
| 高频、低延迟内部计算 | 评估直接函数调用 |

## 十二、每日作业

```widget
<div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">第48课作业清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5</div></div>
```

提交作业自查记录

## 十三、课后自测

```widget
<div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">MCP 基础知识测试</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5 已答</div></div>
```

提交并查看答案

## 十四、本节知识总结

```svg
<svg viewBox="0 0 350 325" width="100%">
    <rect x="65" y="5" width="220" height="38" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
    <text x="175" y="28" font-size="14" font-weight="bold" text-anchor="middle" fill="currentColor">MCP 知识结构</text>
    <path d="M175 43 V55 H85 V70 M175 55 H265 V70" stroke="#64748b" fill="none"></path>

      <rect x="5" y="70" width="165" height="115" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".05"></rect>
      <text x="87.5" y="90" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">架构组成</text>

        <rect x="13" y="99" width="149" height="22" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="114" font-size="10" text-anchor="middle" fill="currentColor">Host：应用协调</text>

        <rect x="13" y="125" width="149" height="22" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="140" font-size="10" text-anchor="middle" fill="currentColor">Client：协议通信</text>

        <rect x="13" y="151" width="149" height="22" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="166" font-size="10" text-anchor="middle" fill="currentColor">Server：能力提供</text>

      <rect x="180" y="70" width="165" height="115" rx="6" stroke="#16a34a" fill="#16a34a" fill-opacity=".05"></rect>
      <text x="262.5" y="90" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">核心能力</text>

        <rect x="188" y="99" width="149" height="22" rx="4" fill="#16a34a" fill-opacity=".09"></rect>
        <text x="262.5" y="114" font-size="10" text-anchor="middle" fill="currentColor">Tools：工具</text>

        <rect x="188" y="125" width="149" height="22" rx="4" fill="#16a34a" fill-opacity=".09"></rect>
        <text x="262.5" y="140" font-size="10" text-anchor="middle" fill="currentColor">Resources：资源</text>

        <rect x="188" y="151" width="149" height="22" rx="4" fill="#16a34a" fill-opacity=".09"></rect>
        <text x="262.5" y="166" font-size="10" text-anchor="middle" fill="currentColor">Prompts：模板</text>

      <rect x="5" y="195" width="165" height="115" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".05"></rect>
      <text x="87.5" y="215" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">底层机制</text>

        <rect x="13" y="224" width="149" height="22" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="87.5" y="239" font-size="10" text-anchor="middle" fill="currentColor">JSON-RPC 2.0</text>

        <rect x="13" y="250" width="149" height="22" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="87.5" y="265" font-size="10" text-anchor="middle" fill="currentColor">初始化与能力协商</text>

        <rect x="13" y="276" width="149" height="22" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="87.5" y="291" font-size="10" text-anchor="middle" fill="currentColor">stdio / HTTP</text>

      <rect x="180" y="195" width="165" height="115" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".05"></rect>
      <text x="262.5" y="215" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">企业工程保障</text>

        <rect x="188" y="224" width="149" height="22" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="239" font-size="10" text-anchor="middle" fill="currentColor">身份与权限</text>

        <rect x="188" y="250" width="149" height="22" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="265" font-size="10" text-anchor="middle" fill="currentColor">参数与结果校验</text>

        <rect x="188" y="276" width="149" height="22" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="291" font-size="10" text-anchor="middle" fill="currentColor">审计、预算、审批</text>

  </svg>
```

学完本节课，希望你建立起一个完整的认知：

**LLM 提供智能推理能力，Agent Runtime 负责决策和执行控制，MCP 提供标准化的外部能力接入方式，业务系统负责真实操作和数据管理。**

它们不是相互替代的关系，而是共同构成企业 AI 系统的不同技术层次。

## 十五、参考资料

| 资料 | 阅读重点 |
|---|---|
| [MCP 官方协议规范 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25) | 协议架构、核心能力、安全原则 |
| [JSON-RPC 2.0 Specification](https://www.jsonrpc.org/specification) | 请求、响应、通知和错误 |
| [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) | 后续标准化工程实现 |

本次已实际访问 MCP 官方协议规范。其余两项作为延伸阅读资料，未逐页实时核验。本实验未依赖第三方 SDK，因此不存在未经确认的 SDK 接口版本问题。

## 五、MCP 提供哪些核心能力？

MCP Server 主要可以提供 Tools、Resources 和 Prompts 三类能力。客户端也可以支持 Sampling、Roots、Elicitation 等扩展交互能力。

### 5.1 Tools：工具

Tools 表示可以被调用的功能。

例如：

```json
{
  "name": "get_ticket",
  "description": "查询指定工单的处理状态",
  "inputSchema": {
    "type": "object",
    "properties": {
      "ticket_id": {
        "type": "string"
      }
    },
    "required": ["ticket_id"]
  }
}
```

它包含工具名称、功能描述和输入参数约束。

客户端可以通过 `tools/list` 发现工具，再通过 `tools/call` 请求执行。

### 5.2 Resources：资源

Resources 用于向应用提供可读取的上下文数据。

例如：

```text
policy://company/expense
ticket://T1
file:///documents/manual.md
```

这些 URI 是资源标识符的示例，具体支持哪些 URI 由 Server 决定。

客户端可以通过 `resources/list` 发现可列出的资源，并使用 `resources/read` 读取指定资源。

资源适合表达文档、配置、知识库内容和其他上下文信息。

### 5.3 Prompts：提示词模板

Prompts 用于提供可复用的提示词或交互模板。

例如企业可以提供：

```text
weekly_sales_report
customer_complaint_analysis
contract_review
```

客户端可以通过 `prompts/list` 发现模板，并通过 `prompts/get` 获取指定模板。

### 5.4 三种能力如何选择？

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:rgba(59,130,246,0.10);width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🔧</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Tools：执行能力</strong></p><div class="d-caption">查询工单、计算金额、创建任务等操作。</div><span style="font-size:.86em;">解决“可以做什么”的问题。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:rgba(22,163,74,0.10);width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🗄️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Resources：上下文数据</strong></p><div class="d-caption">企业制度、技术文档、业务记录等信息。</div><span style="font-size:.86em;">解决“可以读取什么”的问题。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:rgba(139,92,246,0.10);width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">💬</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Prompts：可复用模板</strong></p><div class="d-caption">报告生成、分析任务、业务审查等模板。</div><span style="font-size:.86em;">解决“如何组织交互”的问题。</span></div></div></div>
```

需要注意，读取数据也可以通过 Tools 实现，并不是所有只读操作都必须定义成 Resources。

例如带有复杂查询参数的工单搜索功能，就很适合设计成 Tool。

## 六、深入理解 MCP 底层通信

### 6.1 JSON-RPC 2.0 是什么？

MCP 的基础消息格式使用 JSON-RPC 2.0。

JSON-RPC 是一种远程过程调用规范，它定义了请求、响应、通知和错误的基本表达方式。

一次典型请求如下：

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/list",
  "params": {}
}
```

各字段含义如下。

| 字段 | 含义 |
|---|---|
| jsonrpc | JSON-RPC 协议版本 |
| id | 请求与响应的关联标识 |
| method | 请求执行的方法 |
| params | 方法所需参数 |

服务端返回：

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "tools": []
  }
}
```

客户端通过 `id` 将响应与原请求关联起来。

这里的 `id` 是 RPC 请求关联标识，不应该直接拿来充当企业业务任务 ID 或跨系统 Trace ID。

### 6.2 请求与通知的区别

请求包含 `id`，通常需要对应响应。

通知不包含 `id`，接收方不应为该通知发送 JSON-RPC 响应。

例如初始化完成通知：

```json
{
  "jsonrpc": "2.0",
  "method": "notifications/initialized"
}
```

### 6.3 MCP 的传输层

JSON-RPC 定义的是消息结构，但消息如何在进程或者网络之间传输，还需要传输层。

MCP 常见的标准传输方式包括 stdio 和 Streamable HTTP。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 2);">
      <strong>stdio</strong>
      <svg viewBox="0 0 150 145" width="100%">
        <rect x="15" y="5" width="120" height="36" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
        <text x="75" y="27" font-size="11" text-anchor="middle" fill="currentColor">Client 进程</text>
        <path d="M45 41 V96 l-4 -5 m4 5 l4 -5 M105 96 V41 l-4 5 m4 -5 l4 5" stroke="#64748b" fill="none"></path>
        <text x="30" y="70" font-size="9" text-anchor="middle" fill="currentColor">stdin</text>
        <text x="122" y="70" font-size="9" text-anchor="middle" fill="currentColor">stdout</text>
        <rect x="15" y="96" width="120" height="36" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".1"></rect>
        <text x="75" y="118" font-size="11" text-anchor="middle" fill="currentColor">Server 子进程</text>
      </svg>
      <div class="d-caption">适合本地工具、IDE、CLI 和进程间通信。</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 2);">
      <strong>Streamable HTTP</strong>
      <svg viewBox="0 0 150 145" width="100%">
        <rect x="15" y="5" width="120" height="36" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
        <text x="75" y="27" font-size="11" text-anchor="middle" fill="currentColor">Client</text>
        <path d="M75 41 V96" stroke="#64748b" stroke-dasharray="4 3"></path>
        <rect x="32" y="55" width="86" height="25" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".1"></rect>
        <text x="75" y="71" font-size="10" text-anchor="middle" fill="currentColor">HTTP / SSE</text>
        <rect x="15" y="96" width="120" height="36" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".1"></rect>
        <text x="75" y="118" font-size="11" text-anchor="middle" fill="currentColor">远程 Server</text>
      </svg>
      <div class="d-caption">适合远程部署、企业共享服务和网络访问。</div>
    </div>
  </div></div>
```

stdio 模式下，客户端通常启动一个 Server 子进程，通过标准输入输出交换消息。

特别需要注意：**Server 不能随意向 stdout 打印调试日志。** 因为 stdout 承载协议消息，普通日志可能破坏消息解析。日志可以输出到 stderr。

Streamable HTTP 则通过 HTTP 进行通信，并可根据协议要求使用 SSE 流式传输。它不等同于早期独立的 HTTP+SSE 传输设计。

## 七、一次完整的 MCP 工具调用如何发生？

```svg
<svg viewBox="0 0 350 400" width="100%">
    <rect x="10" y="5" width="110" height="34" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
    <text x="65" y="26" font-size="12" text-anchor="middle" fill="currentColor">MCP Client</text>
    <rect x="230" y="5" width="110" height="34" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".1"></rect>
    <text x="285" y="26" font-size="12" text-anchor="middle" fill="currentColor">MCP Server</text>
    <path d="M65 39 V380 M285 39 V380" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <text x="175" y="63" font-size="10" text-anchor="middle" fill="currentColor">initialize</text>
      <path d="M65 73 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="108" font-size="10" text-anchor="middle" fill="currentColor">版本与 capabilities</text>
      <path d="M285 118 H65 l6 -4 m-6 4 l6 4" stroke="#16a34a" fill="none" stroke-width="1.3"></path>

      <text x="175" y="153" font-size="10" text-anchor="middle" fill="currentColor">notifications/initialized</text>
      <path d="M65 163 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="198" font-size="10" text-anchor="middle" fill="currentColor">tools/list</text>
      <path d="M65 208 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="243" font-size="10" text-anchor="middle" fill="currentColor">工具名称、描述、Schema</text>
      <path d="M285 253 H65 l6 -4 m-6 4 l6 4" stroke="#16a34a" fill="none" stroke-width="1.3"></path>

      <text x="175" y="288" font-size="10" text-anchor="middle" fill="currentColor">tools/call</text>
      <path d="M65 298 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="333" font-size="10" text-anchor="middle" fill="currentColor">工具执行结果</text>
      <path d="M285 343 H65 l6 -4 m-6 4 l6 4" stroke="#16a34a" fill="none" stroke-width="1.3"></path>

  </svg>
```

图4：初始化、能力协商、工具发现、工具执行的简化时序图。

### 7.1 初始化

客户端首先发送 `initialize` 请求，告知服务端自己使用的协议版本、客户端信息和支持的能力。

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "protocolVersion": "2025-11-25",
    "capabilities": {},
    "clientInfo": {
      "name": "enterprise-agent",
      "version": "1.0"
    }
  }
}
```

服务端返回协议版本、服务端信息及支持的能力。

如果版本不兼容，客户端不能直接假设双方能够正常通信。

### 7.2 能力协商

服务端可能返回：

```json
{
  "protocolVersion": "2025-11-25",
  "capabilities": {
    "tools": {}
  },
  "serverInfo": {
    "name": "ticket-server",
    "version": "1.0"
  }
}
```

这里声明了 Server 支持 Tools。

客户端完成初始化后，发送 `notifications/initialized` 通知。

### 7.3 工具发现

客户端发送：

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/list",
  "params": {}
}
```

Server 返回工具定义。

Host 可以根据当前任务、用户权限和上下文预算筛选工具，再将适当的工具提供给模型。

### 7.4 工具调用

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "name": "get_ticket",
    "arguments": {
      "ticket_id": "T1"
    }
  }
}
```

Server 完成业务查询后返回结果：

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "T1: open"
      }
    ],
    "isError": false
  }
}
```

Host 可以将结果交给模型，模型再组织成自然语言回答。

### 7.5 交互实验：亲自体验 MCP 生命周期

MCP 协议通信模拟器

```widget
<div class="d-grid" style="grid-template-columns:repeat(4,minmax(0,1fr));gap:calc(var(--d-unit)*1);"></div>
```

```widget
<div class="d-row" style=""><p class="d-p"><strong>Client 请求</strong></p><div style="flex:1;min-width:4px"></div><button class="d-btn d-btn-ghost" type="button"  data-copy-text=""><span class="d-icon" style="font-size:0.9em;">⧉</span></button></div>
```

```widget
<div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↕️</span></div>
```

**Server 响应**

```widget
<div class="d-row" style=""><button class="d-btn d-btn-outline" type="button"  data-bsid="b1">上一步</button><div style="flex:1;min-width:4px"></div><div class="d-caption">/4</div><div style="flex:1;min-width:4px"></div><button class="d-btn" type="button"  data-bsid="b2">下一步</button></div>
```

教学模拟器，不连接真实 MCP 服务。可在第四步修改工单编号，观察工具执行错误。

## 八、企业案例：统一企业 Agent 工具接入层

假设一家企业已经开发了多个 AI 助手，但不同助手重复对接业务系统，导致开发成本和维护成本越来越高。

我们可以设计一个统一的 MCP 工具服务体系。

```svg
<svg viewBox="0 0 350 355" width="100%">

      <rect x="5" y="5" width="110" height="35" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="60" y="27" font-size="11" text-anchor="middle" fill="currentColor">客服助手</text>
      <path d="M60 40 V55" stroke="#64748b"></path>

      <rect x="120" y="5" width="110" height="35" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="175" y="27" font-size="11" text-anchor="middle" fill="currentColor">运营助手</text>
      <path d="M175 40 V55" stroke="#64748b"></path>

      <rect x="235" y="5" width="110" height="35" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="290" y="27" font-size="11" text-anchor="middle" fill="currentColor">行政助手</text>
      <path d="M290 40 V55" stroke="#64748b"></path>

    <rect x="5" y="55" width="340" height="55" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".08"></rect>
    <text x="175" y="76" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">企业 Agent Runtime</text>
    <text x="175" y="95" font-size="10" text-anchor="middle" fill="currentColor">模型调用 · MCP Client · 工具筛选</text>
    <path d="M175 110 V127" stroke="#64748b"></path>
    <rect x="5" y="127" width="340" height="48" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="175" y="146" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">企业安全控制层</text>
    <text x="175" y="163" font-size="10" text-anchor="middle" fill="currentColor">身份 · RBAC · 审批 · 限流 · 审计</text>

      <path d="M60 175 V200" stroke="#64748b"></path>
      <rect x="5" y="200" width="110" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="60" y="220" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">工单 MCP</text>
      <text x="60" y="237" font-size="9" text-anchor="middle" fill="currentColor">业务权限校验</text>
      <path d="M60 250 V275" stroke="#64748b"></path>
      <rect x="5" y="275" width="110" height="45" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="60" y="302" font-size="11" text-anchor="middle" fill="currentColor">工单 API</text>

      <path d="M175 175 V200" stroke="#64748b"></path>
      <rect x="120" y="200" width="110" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="175" y="220" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">知识库 MCP</text>
      <text x="175" y="237" font-size="9" text-anchor="middle" fill="currentColor">业务权限校验</text>
      <path d="M175 250 V275" stroke="#64748b"></path>
      <rect x="120" y="275" width="110" height="45" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="175" y="302" font-size="11" text-anchor="middle" fill="currentColor">文档存储</text>

      <path d="M290 175 V200" stroke="#64748b"></path>
      <rect x="235" y="200" width="110" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="290" y="220" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">报表 MCP</text>
      <text x="290" y="237" font-size="9" text-anchor="middle" fill="currentColor">业务权限校验</text>
      <path d="M290 250 V275" stroke="#64748b"></path>
      <rect x="235" y="275" width="110" height="45" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="290" y="302" font-size="11" text-anchor="middle" fill="currentColor">数据仓库</text>

    <text x="175" y="344" font-size="10" text-anchor="middle" fill="currentColor">业务服务仍然保留最终的数据访问控制</text>
  </svg>
```

### 8.1 企业工具设计示例

| 工具 | 功能 | 权限策略 |
|---|---|---|
| get_ticket | 查询工单 | 只读、租户隔离 |
| search_knowledge | 检索知识库 | 文档访问权限 |
| get_sales_report | 查询销售报表 | 部门级授权 |
| create_ticket | 创建工单 | 写入授权、幂等控制 |
| approve_expense | 审批报销 | 审批人授权、人工确认 |

MCP 负责提供标准化的能力接口，但业务权限必须由可信程序和业务系统执行。

Agent 不能因为发现了 `approve_expense` 工具，就认为自己有权批准报销。

### 8.2 MCP 是否适合接入大模型网关？

结合你此前研究的大模型网关，可以进一步理解两者的关系。

```svg
<svg viewBox="0 0 340 215" width="100%">
    <rect x="95" y="5" width="150" height="35" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".1"></rect>
    <text x="170" y="27" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Agent Runtime</text>
    <path d="M170 40 V60 H85 V82 M170 60 H255 V82" stroke="#64748b" fill="none"></path>
    <rect x="5" y="82" width="160" height="50" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
    <text x="85" y="102" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Model Gateway</text>
    <text x="85" y="119" font-size="10" text-anchor="middle" fill="currentColor">模型路由 / Token 计费</text>
    <rect x="175" y="82" width="160" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
    <text x="255" y="102" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">MCP 工具接入层</text>
    <text x="255" y="119" font-size="10" text-anchor="middle" fill="currentColor">工具发现 / 调用控制</text>
    <path d="M85 132 V160 M255 132 V160" stroke="#64748b"></path>
    <rect x="5" y="160" width="160" height="38" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="85" y="183" font-size="11" text-anchor="middle" fill="currentColor">不同厂商的大模型</text>
    <rect x="175" y="160" width="160" height="38" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="255" y="183" font-size="11" text-anchor="middle" fill="currentColor">企业 MCP Servers</text>
  </svg>
```

Model Gateway 主要解决模型接入、路由、Token 额度、计费等问题。

MCP 工具接入层主要解决外部能力的发现和调用问题。

两者可以共享任务追踪、租户身份、预算和审计基础设施，但不应该因为都属于 AI 基础设施，就将两者的职责混在一起。

尤其在多 Agent 系统中，模型调用和工具调用可能分别产生费用，因此需要在任务层面进行统一成本归集。

## 九、MCP 的安全边界

MCP 的标准化能力越强，企业就越需要重视安全问题。

| 风险 | 产生原因 | 防护措施 |
|---|---|---|
| 工具越权 | 模型选择未授权工具 | 服务端权限校验 |
| Prompt Injection | 外部资源包含恶意指令 | 数据与指令隔离 |
| 数据泄露 | 将敏感信息传给外部 Server | 数据分类、最小化传输 |
| 工具描述欺骗 | 不可信 Server 提供误导描述 | Server 信任管理 |
| 重复业务操作 | 网络异常后重复调用 | 幂等键、业务状态检查 |
| 无限调用 | Agent 控制循环缺少限制 | 次数、时间和费用预算 |

官方规范也明确强调用户控制、数据隐私、工具安全及授权的重要性。协议本身不能自动落实所有这些安全原则。

### 9.1 交互实验：模拟企业工具权限检查

企业 MCP 权限模拟器
当前用户身份

- 普通员工

- 审批主管

模型请求调用的工具

- 目标数据属于当前租户

- 已完成人工确认

---

---

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">○</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">****</p><div class="d-caption"> </div></div></div>
```

这是简化的教学权限策略，并非生产环境完整 RBAC 实现。

---

## 十、代码实践：从零实现最小 MCP 通信

今天不使用 MCP SDK，而是直接通过 Python 标准库实现 JSON-RPC 消息交换。

这样做的目的，是让你看清 SDK 背后究竟做了什么。

### 10.1 实验环境

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 网络连接 | 不需要 |
| 传输方式 | stdio |
| 业务数据 | Mock 工单 |
| 协议基准 | MCP 2025-11-25 |

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="sandbox:/mnt/data/day48.py" target="_blank" rel="noopener">下载完整实践源码 day48.py</a></strong></p><div class="d-caption">包含 Client、Server、初始化、工具发现、工具调用及测试。</div></div></div>
```

### 10.2 实验架构

```svg
<svg viewBox="0 0 340 185" width="100%">
    <rect x="5" y="10" width="140" height="130" rx="7" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".07"></rect>
    <text x="75" y="33" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Client 进程</text>

      <text x="75" y="57" font-size="11" text-anchor="middle" fill="currentColor">subprocess.Popen</text>

      <text x="75" y="78" font-size="11" text-anchor="middle" fill="currentColor">send()</text>

      <text x="75" y="99" font-size="11" text-anchor="middle" fill="currentColor">JSON 编解码</text>

      <text x="75" y="120" font-size="11" text-anchor="middle" fill="currentColor">测试断言</text>

    <rect x="195" y="10" width="140" height="130" rx="7" stroke="#16a34a" fill="#16a34a" fill-opacity=".07"></rect>
    <text x="265" y="33" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Server 子进程</text>

      <text x="265" y="57" font-size="11" text-anchor="middle" fill="currentColor">serve()</text>

      <text x="265" y="78" font-size="11" text-anchor="middle" fill="currentColor">方法路由</text>

      <text x="265" y="99" font-size="11" text-anchor="middle" fill="currentColor">参数校验</text>

      <text x="265" y="120" font-size="11" text-anchor="middle" fill="currentColor">Mock 工单查询</text>

    <path d="M145 55 H195 l-5 -4 m5 4 l-5 4 M195 105 H145 l5 -4 m-5 4 l5 4" stroke="#64748b" fill="none"></path>
    <text x="170" y="46" font-size="9" text-anchor="middle" fill="currentColor">stdin</text>
    <text x="170" y="96" font-size="9" text-anchor="middle" fill="currentColor">stdout</text>
    <text x="170" y="165" font-size="11" text-anchor="middle" fill="currentColor">两个独立进程通过 JSON 消息通信</text>
  </svg>
```

### 10.3 完整源码

```python
import json
import subprocess
import sys

SCHEMA = {
    "type": "object",
    "properties": {
        "ticket_id": {"type": "string"}
    },
    "required": ["ticket_id"],
    "additionalProperties": False
}

def serve():
    ready = False

    for line in sys.stdin:
        req = json.loads(line)
        method = req["method"]

        if method == "notifications/initialized":
            ready = True
            continue

        result = None
        error = None

        if method == "initialize":
            result = {
                "protocolVersion": "2025-11-25",
                "capabilities": {"tools": {}},
                "serverInfo": {
                    "name": "tickets-demo",
                    "version": "1.0"
                }
            }

        elif not ready:
            error = {
                "code": -32000,
                "message": "Not initialized"
            }

        elif method == "tools/list":
            result = {
                "tools": [{
                    "name": "get_ticket",
                    "description": "Read a demo ticket",
                    "inputSchema": SCHEMA
                }]
            }

        elif method == "tools/call":
            p = req.get("params", {})
            a = p.get("arguments", {})

            if (
                p.get("name") != "get_ticket"
                or not isinstance(a, dict)
                or set(a) != {"ticket_id"}
                or not isinstance(a["ticket_id"], str)
            ):
                error = {
                    "code": -32602,
                    "message": "Invalid tool or arguments"
                }
            else:
                ok = a["ticket_id"] == "T1"
                result = {
                    "content": [{
                        "type": "text",
                        "text": (
                            "T1: open" if ok
                            else "Ticket unavailable"
                        )
                    }],
                    "isError": not ok
                }

        else:
            error = {
                "code": -32601,
                "message": "Method not found"
            }

        response = {
            "jsonrpc": "2.0",
            "id": req["id"]
        }

        response.update(
            {"error": error} if error
            else {"result": result}
        )

        print(json.dumps(response), flush=True)

def demo():
    with subprocess.Popen(
        [sys.executable, __file__, "server"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True
    ) as p:

        def send(method, params=None, ident=None):
            msg = {
                "jsonrpc": "2.0",
                "method": method
            }

            if params is not None:
                msg["params"] = params

            if ident is not None:
                msg["id"] = ident

            p.stdin.write(json.dumps(msg) + "\n")
            p.stdin.flush()

            if ident is not None:
                response = json.loads(
                    p.stdout.readline()
                )
                assert response["id"] == ident
                return response

        init = send("initialize", {
            "protocolVersion": "2025-11-25",
            "capabilities": {},
            "clientInfo": {
                "name": "demo",
                "version": "1.0"
            }
        }, 1)

        assert (
            init["result"]["protocolVersion"]
            == "2025-11-25"
        )

        send("notifications/initialized")

        tools = send(
            "tools/list", {}, 2
        )["result"]["tools"]

        assert tools[0]["name"] == "get_ticket"

        for i, ticket in enumerate(["T1", "T2"], 3):
            r = send("tools/call", {
                "name": "get_ticket",
                "arguments": {
                    "ticket_id": ticket
                }
            }, i)["result"]

            assert r["isError"] == (ticket != "T1")
            print(r)

        assert send("tools/call", {
            "name": "delete_ticket",
            "arguments": {}
        }, 5)["error"]["code"] == -32602

        p.stdin.close()

    print("5 checks passed")

if __name__ == "__main__":
    if sys.argv[1:] == ["server"]:
        serve()
    else:
        demo()
```

### 10.4 关键源码解析

**第一处：启动独立 Server 进程。**

```python
subprocess.Popen(
    [sys.executable, __file__, "server"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    text=True
)
```

这段代码启动一个独立 Python 进程作为 Server。

Client 与 Server 不是直接调用同一个进程中的函数，而是通过管道交换 JSON 消息。

这就是本地 stdio 通信的核心思想。

**第二处：方法路由。**

```text
method = req["method"]

if method == "initialize":
    ...
elif method == "tools/list":
    ...
elif method == "tools/call":
    ...
```

Server 根据 JSON-RPC 的 `method` 字段选择对应处理逻辑。

你可以将它类比为传统 Web 服务中的路由分发器。

**第三处：工具参数校验。**

```text
if (
    p.get("name") != "get_ticket"
    or not isinstance(a, dict)
    or set(a) != {"ticket_id"}
    or not isinstance(a["ticket_id"], str)
):
    ...
```

即使工具参数是模型生成的，也必须经过程序校验。

本实验手动校验了工具名称、参数类型和参数字段。生产环境应使用完善的 Schema 校验机制。

**第四处：区分协议错误与工具执行错误。**

当请求指定不存在的工具或者参数非法时，本实验返回 JSON-RPC 错误。

当工具请求合法，但工单不存在时，则返回：

```json
{
  "content": [
    {
      "type": "text",
      "text": "Ticket unavailable"
    }
  ],
  "isError": true
}
```

这使上层 Agent 能够区分调用本身的问题和实际业务执行的问题，并采取不同的处理策略。

### 10.5 启动与测试

按上文步骤创建代码文件后，在终端执行：

```bash
python3 day48.py
```

本次实际运行输出如下：

```text
{'content': [{'type': 'text', 'text': 'T1: open'}], 'isError': False}
{'content': [{'type': 'text', 'text': 'Ticket unavailable'}], 'isError': True}
5 checks passed
```

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><p class="d-p"><strong>本次实际运行测试</strong></p><div style="flex:1;min-width:4px"></div><span class="d-badge">5/5 通过</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">初始化协议版本检查</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">工具发现检查</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">正常工单查询</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">不存在的工单处理</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">未定义工具拒绝调用</span></div></div>
```

### 10.6 本实验与生产级 MCP 的差距

本实验已经真实运行了两个独立进程之间的通信，但它不是一个完整、经过协议一致性认证的 MCP Server。

它尚未实现完整的版本协商、消息异常处理、分页、取消、超时、并发请求、远程授权和全部协议能力。

因此，本实验适合用于学习底层原理，不建议直接作为生产环境的 MCP 实现。

真实项目中应优先使用经过维护的 MCP SDK。

## 十一、MCP 什么时候值得使用？

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">工具集成复杂度模拟器</div><div class="d-row" style=""><span class="d-label">AI 应用数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">3</span></div><input type="range" class="d-slider-input" min="1" max="20" step="1" value="3" style="--fill:10.53%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">业务系统数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>5</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">5</span></div><input type="range" class="d-slider-input" min="1" max="20" step="1" value="5" style="--fill:21.05%" data-sid="c2" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">独立点对点适配</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>15</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:22px;border-radius:4px;"><div class="d-box d-bar" style="background:#64748b;width:100%;height:100%;border-radius:4px;"></div></div><div class="d-row" style=""><span style="font-size:.86em;">标准化共享适配</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>8</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:22px;border-radius:4px;"><div class="d-box d-bar" style="background:#16a34a;width:53.333333333333336%;height:100%;border-radius:4px;"></div></div></div><div class="d-caption">假设每个应用需要接入所有系统，并且每端只需实现一次通用适配。该模型不代表实际连接数、开发工时或 MCP 独有的收益。</div></div>
```

如果你只有一个 Agent，且只有两三个简单的本地函数，那么直接使用 Function Calling 和普通工具注册机制可能就足够了。

当你拥有多个 AI 应用、大量业务系统、需要复用工具能力或者希望支持第三方 AI 客户端时，MCP 的标准化价值会更加明显。

| 使用场景 | 建议 |
|---|---|
| 单个简单 Agent | 普通工具函数 |
| 固定业务工作流 | 普通 API 或 SDK |
| 多个 Agent 共享工具 | 考虑 MCP |
| IDE 接入外部工具 | MCP |
| 企业统一 AI 工具生态 | MCP + 企业安全控制 |
| 高频、低延迟内部计算 | 评估直接函数调用 |

## 十二、每日作业

```widget
<div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">第48课作业清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5</div></div>
```

提交作业自查记录

## 十三、课后自测

```widget
<div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">MCP 基础知识测试</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5 已答</div></div>
```

提交并查看答案

## 十四、本节知识总结

```svg
<svg viewBox="0 0 350 325" width="100%">
    <rect x="65" y="5" width="220" height="38" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
    <text x="175" y="28" font-size="14" font-weight="bold" text-anchor="middle" fill="currentColor">MCP 知识结构</text>
    <path d="M175 43 V55 H85 V70 M175 55 H265 V70" stroke="#64748b" fill="none"></path>

      <rect x="5" y="70" width="165" height="115" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".05"></rect>
      <text x="87.5" y="90" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">架构组成</text>

        <rect x="13" y="99" width="149" height="22" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="114" font-size="10" text-anchor="middle" fill="currentColor">Host：应用协调</text>

        <rect x="13" y="125" width="149" height="22" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="140" font-size="10" text-anchor="middle" fill="currentColor">Client：协议通信</text>

        <rect x="13" y="151" width="149" height="22" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="166" font-size="10" text-anchor="middle" fill="currentColor">Server：能力提供</text>

      <rect x="180" y="70" width="165" height="115" rx="6" stroke="#16a34a" fill="#16a34a" fill-opacity=".05"></rect>
      <text x="262.5" y="90" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">核心能力</text>

        <rect x="188" y="99" width="149" height="22" rx="4" fill="#16a34a" fill-opacity=".09"></rect>
        <text x="262.5" y="114" font-size="10" text-anchor="middle" fill="currentColor">Tools：工具</text>

        <rect x="188" y="125" width="149" height="22" rx="4" fill="#16a34a" fill-opacity=".09"></rect>
        <text x="262.5" y="140" font-size="10" text-anchor="middle" fill="currentColor">Resources：资源</text>

        <rect x="188" y="151" width="149" height="22" rx="4" fill="#16a34a" fill-opacity=".09"></rect>
        <text x="262.5" y="166" font-size="10" text-anchor="middle" fill="currentColor">Prompts：模板</text>

      <rect x="5" y="195" width="165" height="115" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".05"></rect>
      <text x="87.5" y="215" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">底层机制</text>

        <rect x="13" y="224" width="149" height="22" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="87.5" y="239" font-size="10" text-anchor="middle" fill="currentColor">JSON-RPC 2.0</text>

        <rect x="13" y="250" width="149" height="22" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="87.5" y="265" font-size="10" text-anchor="middle" fill="currentColor">初始化与能力协商</text>

        <rect x="13" y="276" width="149" height="22" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="87.5" y="291" font-size="10" text-anchor="middle" fill="currentColor">stdio / HTTP</text>

      <rect x="180" y="195" width="165" height="115" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".05"></rect>
      <text x="262.5" y="215" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">企业工程保障</text>

        <rect x="188" y="224" width="149" height="22" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="239" font-size="10" text-anchor="middle" fill="currentColor">身份与权限</text>

        <rect x="188" y="250" width="149" height="22" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="265" font-size="10" text-anchor="middle" fill="currentColor">参数与结果校验</text>

        <rect x="188" y="276" width="149" height="22" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="291" font-size="10" text-anchor="middle" fill="currentColor">审计、预算、审批</text>

  </svg>
```

学完本节课，希望你建立起一个完整的认知：

**LLM 提供智能推理能力，Agent Runtime 负责决策和执行控制，MCP 提供标准化的外部能力接入方式，业务系统负责真实操作和数据管理。**

它们不是相互替代的关系，而是共同构成企业 AI 系统的不同技术层次。

## 十五、参考资料

| 资料 | 阅读重点 |
|---|---|
| [MCP 官方协议规范 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25) | 协议架构、核心能力、安全原则 |
| [JSON-RPC 2.0 Specification](https://www.jsonrpc.org/specification) | 请求、响应、通知和错误 |
| [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) | 后续标准化工程实现 |

本次已实际访问 MCP 官方协议规范。其余两项作为延伸阅读资料，未逐页实时核验。本实验未依赖第三方 SDK，因此不存在未经确认的 SDK 接口版本问题。

## 五、MCP 提供哪些核心能力？

MCP Server 主要可以提供 Tools、Resources 和 Prompts 三类能力。客户端也可以支持 Sampling、Roots、Elicitation 等扩展交互能力。

### 5.1 Tools：工具

Tools 表示可以被调用的功能。

例如：

```json
{
  "name": "get_ticket",
  "description": "查询指定工单的处理状态",
  "inputSchema": {
    "type": "object",
    "properties": {
      "ticket_id": {
        "type": "string"
      }
    },
    "required": ["ticket_id"]
  }
}
```

它包含工具名称、功能描述和输入参数约束。

客户端可以通过 `tools/list` 发现工具，再通过 `tools/call` 请求执行。

### 5.2 Resources：资源

Resources 用于向应用提供可读取的上下文数据。

例如：

```text
policy://company/expense
ticket://T1
file:///documents/manual.md
```

这些 URI 是资源标识符的示例，具体支持哪些 URI 由 Server 决定。

客户端可以通过 `resources/list` 发现可列出的资源，并使用 `resources/read` 读取指定资源。

资源适合表达文档、配置、知识库内容和其他上下文信息。

### 5.3 Prompts：提示词模板

Prompts 用于提供可复用的提示词或交互模板。

例如企业可以提供：

```text
weekly_sales_report
customer_complaint_analysis
contract_review
```

客户端可以通过 `prompts/list` 发现模板，并通过 `prompts/get` 获取指定模板。

### 5.4 三种能力如何选择？

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:rgba(59,130,246,0.10);width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🔧</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Tools：执行能力</strong></p><div class="d-caption">查询工单、计算金额、创建任务等操作。</div><span style="font-size:.86em;">解决“可以做什么”的问题。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:rgba(22,163,74,0.10);width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🗄️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Resources：上下文数据</strong></p><div class="d-caption">企业制度、技术文档、业务记录等信息。</div><span style="font-size:.86em;">解决“可以读取什么”的问题。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:rgba(139,92,246,0.10);width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">💬</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Prompts：可复用模板</strong></p><div class="d-caption">报告生成、分析任务、业务审查等模板。</div><span style="font-size:.86em;">解决“如何组织交互”的问题。</span></div></div></div>
```

需要注意，读取数据也可以通过 Tools 实现，并不是所有只读操作都必须定义成 Resources。

例如带有复杂查询参数的工单搜索功能，就很适合设计成 Tool。

## 六、深入理解 MCP 底层通信

### 6.1 JSON-RPC 2.0 是什么？

MCP 的基础消息格式使用 JSON-RPC 2.0。

JSON-RPC 是一种远程过程调用规范，它定义了请求、响应、通知和错误的基本表达方式。

一次典型请求如下：

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/list",
  "params": {}
}
```

各字段含义如下。

| 字段 | 含义 |
|---|---|
| jsonrpc | JSON-RPC 协议版本 |
| id | 请求与响应的关联标识 |
| method | 请求执行的方法 |
| params | 方法所需参数 |

服务端返回：

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "tools": []
  }
}
```

客户端通过 `id` 将响应与原请求关联起来。

这里的 `id` 是 RPC 请求关联标识，不应该直接拿来充当企业业务任务 ID 或跨系统 Trace ID。

### 6.2 请求与通知的区别

请求包含 `id`，通常需要对应响应。

通知不包含 `id`，接收方不应为该通知发送 JSON-RPC 响应。

例如初始化完成通知：

```json
{
  "jsonrpc": "2.0",
  "method": "notifications/initialized"
}
```

### 6.3 MCP 的传输层

JSON-RPC 定义的是消息结构，但消息如何在进程或者网络之间传输，还需要传输层。

MCP 常见的标准传输方式包括 stdio 和 Streamable HTTP。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 2);">
      <strong>stdio</strong>
      <svg viewBox="0 0 150 145" width="100%">
        <rect x="15" y="5" width="120" height="36" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
        <text x="75" y="27" font-size="11" text-anchor="middle" fill="currentColor">Client 进程</text>
        <path d="M45 41 V96 l-4 -5 m4 5 l4 -5 M105 96 V41 l-4 5 m4 -5 l4 5" stroke="#64748b" fill="none"></path>
        <text x="30" y="70" font-size="9" text-anchor="middle" fill="currentColor">stdin</text>
        <text x="122" y="70" font-size="9" text-anchor="middle" fill="currentColor">stdout</text>
        <rect x="15" y="96" width="120" height="36" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".1"></rect>
        <text x="75" y="118" font-size="11" text-anchor="middle" fill="currentColor">Server 子进程</text>
      </svg>
      <div class="d-caption">适合本地工具、IDE、CLI 和进程间通信。</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 2);">
      <strong>Streamable HTTP</strong>
      <svg viewBox="0 0 150 145" width="100%">
        <rect x="15" y="5" width="120" height="36" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
        <text x="75" y="27" font-size="11" text-anchor="middle" fill="currentColor">Client</text>
        <path d="M75 41 V96" stroke="#64748b" stroke-dasharray="4 3"></path>
        <rect x="32" y="55" width="86" height="25" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".1"></rect>
        <text x="75" y="71" font-size="10" text-anchor="middle" fill="currentColor">HTTP / SSE</text>
        <rect x="15" y="96" width="120" height="36" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".1"></rect>
        <text x="75" y="118" font-size="11" text-anchor="middle" fill="currentColor">远程 Server</text>
      </svg>
      <div class="d-caption">适合远程部署、企业共享服务和网络访问。</div>
    </div>
  </div></div>
```

stdio 模式下，客户端通常启动一个 Server 子进程，通过标准输入输出交换消息。

特别需要注意：**Server 不能随意向 stdout 打印调试日志。** 因为 stdout 承载协议消息，普通日志可能破坏消息解析。日志可以输出到 stderr。

Streamable HTTP 则通过 HTTP 进行通信，并可根据协议要求使用 SSE 流式传输。它不等同于早期独立的 HTTP+SSE 传输设计。

## 七、一次完整的 MCP 工具调用如何发生？

```svg
<svg viewBox="0 0 350 400" width="100%">
    <rect x="10" y="5" width="110" height="34" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
    <text x="65" y="26" font-size="12" text-anchor="middle" fill="currentColor">MCP Client</text>
    <rect x="230" y="5" width="110" height="34" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".1"></rect>
    <text x="285" y="26" font-size="12" text-anchor="middle" fill="currentColor">MCP Server</text>
    <path d="M65 39 V380 M285 39 V380" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <text x="175" y="63" font-size="10" text-anchor="middle" fill="currentColor">initialize</text>
      <path d="M65 73 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="108" font-size="10" text-anchor="middle" fill="currentColor">版本与 capabilities</text>
      <path d="M285 118 H65 l6 -4 m-6 4 l6 4" stroke="#16a34a" fill="none" stroke-width="1.3"></path>

      <text x="175" y="153" font-size="10" text-anchor="middle" fill="currentColor">notifications/initialized</text>
      <path d="M65 163 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="198" font-size="10" text-anchor="middle" fill="currentColor">tools/list</text>
      <path d="M65 208 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="243" font-size="10" text-anchor="middle" fill="currentColor">工具名称、描述、Schema</text>
      <path d="M285 253 H65 l6 -4 m-6 4 l6 4" stroke="#16a34a" fill="none" stroke-width="1.3"></path>

      <text x="175" y="288" font-size="10" text-anchor="middle" fill="currentColor">tools/call</text>
      <path d="M65 298 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="333" font-size="10" text-anchor="middle" fill="currentColor">工具执行结果</text>
      <path d="M285 343 H65 l6 -4 m-6 4 l6 4" stroke="#16a34a" fill="none" stroke-width="1.3"></path>

  </svg>
```

图4：初始化、能力协商、工具发现、工具执行的简化时序图。

### 7.1 初始化

客户端首先发送 `initialize` 请求，告知服务端自己使用的协议版本、客户端信息和支持的能力。

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "protocolVersion": "2025-11-25",
    "capabilities": {},
    "clientInfo": {
      "name": "enterprise-agent",
      "version": "1.0"
    }
  }
}
```

服务端返回协议版本、服务端信息及支持的能力。

如果版本不兼容，客户端不能直接假设双方能够正常通信。

### 7.2 能力协商

服务端可能返回：

```json
{
  "protocolVersion": "2025-11-25",
  "capabilities": {
    "tools": {}
  },
  "serverInfo": {
    "name": "ticket-server",
    "version": "1.0"
  }
}
```

这里声明了 Server 支持 Tools。

客户端完成初始化后，发送 `notifications/initialized` 通知。

### 7.3 工具发现

客户端发送：

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/list",
  "params": {}
}
```

Server 返回工具定义。

Host 可以根据当前任务、用户权限和上下文预算筛选工具，再将适当的工具提供给模型。

### 7.4 工具调用

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "name": "get_ticket",
    "arguments": {
      "ticket_id": "T1"
    }
  }
}
```

Server 完成业务查询后返回结果：

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "T1: open"
      }
    ],
    "isError": false
  }
}
```

Host 可以将结果交给模型，模型再组织成自然语言回答。

### 7.5 交互实验：亲自体验 MCP 生命周期

MCP 协议通信模拟器

```widget
<div class="d-grid" style="grid-template-columns:repeat(4,minmax(0,1fr));gap:calc(var(--d-unit)*1);"></div>
```

```widget
<div class="d-row" style=""><p class="d-p"><strong>Client 请求</strong></p><div style="flex:1;min-width:4px"></div><button class="d-btn d-btn-ghost" type="button"  data-copy-text=""><span class="d-icon" style="font-size:0.9em;">⧉</span></button></div>
```

```widget
<div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↕️</span></div>
```

**Server 响应**

```widget
<div class="d-row" style=""><button class="d-btn d-btn-outline" type="button"  data-bsid="b1">上一步</button><div style="flex:1;min-width:4px"></div><div class="d-caption">/4</div><div style="flex:1;min-width:4px"></div><button class="d-btn" type="button"  data-bsid="b2">下一步</button></div>
```

教学模拟器，不连接真实 MCP 服务。可在第四步修改工单编号，观察工具执行错误。

## 八、企业案例：统一企业 Agent 工具接入层

假设一家企业已经开发了多个 AI 助手，但不同助手重复对接业务系统，导致开发成本和维护成本越来越高。

我们可以设计一个统一的 MCP 工具服务体系。

```svg
<svg viewBox="0 0 350 355" width="100%">

      <rect x="5" y="5" width="110" height="35" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="60" y="27" font-size="11" text-anchor="middle" fill="currentColor">客服助手</text>
      <path d="M60 40 V55" stroke="#64748b"></path>

      <rect x="120" y="5" width="110" height="35" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="175" y="27" font-size="11" text-anchor="middle" fill="currentColor">运营助手</text>
      <path d="M175 40 V55" stroke="#64748b"></path>

      <rect x="235" y="5" width="110" height="35" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="290" y="27" font-size="11" text-anchor="middle" fill="currentColor">行政助手</text>
      <path d="M290 40 V55" stroke="#64748b"></path>

    <rect x="5" y="55" width="340" height="55" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".08"></rect>
    <text x="175" y="76" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">企业 Agent Runtime</text>
    <text x="175" y="95" font-size="10" text-anchor="middle" fill="currentColor">模型调用 · MCP Client · 工具筛选</text>
    <path d="M175 110 V127" stroke="#64748b"></path>
    <rect x="5" y="127" width="340" height="48" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="175" y="146" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">企业安全控制层</text>
    <text x="175" y="163" font-size="10" text-anchor="middle" fill="currentColor">身份 · RBAC · 审批 · 限流 · 审计</text>

      <path d="M60 175 V200" stroke="#64748b"></path>
      <rect x="5" y="200" width="110" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="60" y="220" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">工单 MCP</text>
      <text x="60" y="237" font-size="9" text-anchor="middle" fill="currentColor">业务权限校验</text>
      <path d="M60 250 V275" stroke="#64748b"></path>
      <rect x="5" y="275" width="110" height="45" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="60" y="302" font-size="11" text-anchor="middle" fill="currentColor">工单 API</text>

      <path d="M175 175 V200" stroke="#64748b"></path>
      <rect x="120" y="200" width="110" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="175" y="220" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">知识库 MCP</text>
      <text x="175" y="237" font-size="9" text-anchor="middle" fill="currentColor">业务权限校验</text>
      <path d="M175 250 V275" stroke="#64748b"></path>
      <rect x="120" y="275" width="110" height="45" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="175" y="302" font-size="11" text-anchor="middle" fill="currentColor">文档存储</text>

      <path d="M290 175 V200" stroke="#64748b"></path>
      <rect x="235" y="200" width="110" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="290" y="220" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">报表 MCP</text>
      <text x="290" y="237" font-size="9" text-anchor="middle" fill="currentColor">业务权限校验</text>
      <path d="M290 250 V275" stroke="#64748b"></path>
      <rect x="235" y="275" width="110" height="45" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="290" y="302" font-size="11" text-anchor="middle" fill="currentColor">数据仓库</text>

    <text x="175" y="344" font-size="10" text-anchor="middle" fill="currentColor">业务服务仍然保留最终的数据访问控制</text>
  </svg>
```

### 8.1 企业工具设计示例

| 工具 | 功能 | 权限策略 |
|---|---|---|
| get_ticket | 查询工单 | 只读、租户隔离 |
| search_knowledge | 检索知识库 | 文档访问权限 |
| get_sales_report | 查询销售报表 | 部门级授权 |
| create_ticket | 创建工单 | 写入授权、幂等控制 |
| approve_expense | 审批报销 | 审批人授权、人工确认 |

MCP 负责提供标准化的能力接口，但业务权限必须由可信程序和业务系统执行。

Agent 不能因为发现了 `approve_expense` 工具，就认为自己有权批准报销。

### 8.2 MCP 是否适合接入大模型网关？

结合你此前研究的大模型网关，可以进一步理解两者的关系。

```svg
<svg viewBox="0 0 340 215" width="100%">
    <rect x="95" y="5" width="150" height="35" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".1"></rect>
    <text x="170" y="27" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Agent Runtime</text>
    <path d="M170 40 V60 H85 V82 M170 60 H255 V82" stroke="#64748b" fill="none"></path>
    <rect x="5" y="82" width="160" height="50" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
    <text x="85" y="102" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Model Gateway</text>
    <text x="85" y="119" font-size="10" text-anchor="middle" fill="currentColor">模型路由 / Token 计费</text>
    <rect x="175" y="82" width="160" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
    <text x="255" y="102" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">MCP 工具接入层</text>
    <text x="255" y="119" font-size="10" text-anchor="middle" fill="currentColor">工具发现 / 调用控制</text>
    <path d="M85 132 V160 M255 132 V160" stroke="#64748b"></path>
    <rect x="5" y="160" width="160" height="38" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="85" y="183" font-size="11" text-anchor="middle" fill="currentColor">不同厂商的大模型</text>
    <rect x="175" y="160" width="160" height="38" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="255" y="183" font-size="11" text-anchor="middle" fill="currentColor">企业 MCP Servers</text>
  </svg>
```

Model Gateway 主要解决模型接入、路由、Token 额度、计费等问题。

MCP 工具接入层主要解决外部能力的发现和调用问题。

两者可以共享任务追踪、租户身份、预算和审计基础设施，但不应该因为都属于 AI 基础设施，就将两者的职责混在一起。

尤其在多 Agent 系统中，模型调用和工具调用可能分别产生费用，因此需要在任务层面进行统一成本归集。

## 九、MCP 的安全边界

MCP 的标准化能力越强，企业就越需要重视安全问题。

| 风险 | 产生原因 | 防护措施 |
|---|---|---|
| 工具越权 | 模型选择未授权工具 | 服务端权限校验 |
| Prompt Injection | 外部资源包含恶意指令 | 数据与指令隔离 |
| 数据泄露 | 将敏感信息传给外部 Server | 数据分类、最小化传输 |
| 工具描述欺骗 | 不可信 Server 提供误导描述 | Server 信任管理 |
| 重复业务操作 | 网络异常后重复调用 | 幂等键、业务状态检查 |
| 无限调用 | Agent 控制循环缺少限制 | 次数、时间和费用预算 |

官方规范也明确强调用户控制、数据隐私、工具安全及授权的重要性。协议本身不能自动落实所有这些安全原则。

### 9.1 交互实验：模拟企业工具权限检查

企业 MCP 权限模拟器
当前用户身份

- 普通员工

- 审批主管

模型请求调用的工具

- 目标数据属于当前租户

- 已完成人工确认

---

---

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">○</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">****</p><div class="d-caption"> </div></div></div>
```

这是简化的教学权限策略，并非生产环境完整 RBAC 实现。

---

## 十、代码实践：从零实现最小 MCP 通信

今天不使用 MCP SDK，而是直接通过 Python 标准库实现 JSON-RPC 消息交换。

这样做的目的，是让你看清 SDK 背后究竟做了什么。

### 10.1 实验环境

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 网络连接 | 不需要 |
| 传输方式 | stdio |
| 业务数据 | Mock 工单 |
| 协议基准 | MCP 2025-11-25 |

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="sandbox:/mnt/data/day48.py" target="_blank" rel="noopener">下载完整实践源码 day48.py</a></strong></p><div class="d-caption">包含 Client、Server、初始化、工具发现、工具调用及测试。</div></div></div>
```

### 10.2 实验架构

```svg
<svg viewBox="0 0 340 185" width="100%">
    <rect x="5" y="10" width="140" height="130" rx="7" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".07"></rect>
    <text x="75" y="33" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Client 进程</text>

      <text x="75" y="57" font-size="11" text-anchor="middle" fill="currentColor">subprocess.Popen</text>

      <text x="75" y="78" font-size="11" text-anchor="middle" fill="currentColor">send()</text>

      <text x="75" y="99" font-size="11" text-anchor="middle" fill="currentColor">JSON 编解码</text>

      <text x="75" y="120" font-size="11" text-anchor="middle" fill="currentColor">测试断言</text>

    <rect x="195" y="10" width="140" height="130" rx="7" stroke="#16a34a" fill="#16a34a" fill-opacity=".07"></rect>
    <text x="265" y="33" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Server 子进程</text>

      <text x="265" y="57" font-size="11" text-anchor="middle" fill="currentColor">serve()</text>

      <text x="265" y="78" font-size="11" text-anchor="middle" fill="currentColor">方法路由</text>

      <text x="265" y="99" font-size="11" text-anchor="middle" fill="currentColor">参数校验</text>

      <text x="265" y="120" font-size="11" text-anchor="middle" fill="currentColor">Mock 工单查询</text>

    <path d="M145 55 H195 l-5 -4 m5 4 l-5 4 M195 105 H145 l5 -4 m-5 4 l5 4" stroke="#64748b" fill="none"></path>
    <text x="170" y="46" font-size="9" text-anchor="middle" fill="currentColor">stdin</text>
    <text x="170" y="96" font-size="9" text-anchor="middle" fill="currentColor">stdout</text>
    <text x="170" y="165" font-size="11" text-anchor="middle" fill="currentColor">两个独立进程通过 JSON 消息通信</text>
  </svg>
```

### 10.3 完整源码

```python
import json
import subprocess
import sys

SCHEMA = {
    "type": "object",
    "properties": {
        "ticket_id": {"type": "string"}
    },
    "required": ["ticket_id"],
    "additionalProperties": False
}

def serve():
    ready = False

    for line in sys.stdin:
        req = json.loads(line)
        method = req["method"]

        if method == "notifications/initialized":
            ready = True
            continue

        result = None
        error = None

        if method == "initialize":
            result = {
                "protocolVersion": "2025-11-25",
                "capabilities": {"tools": {}},
                "serverInfo": {
                    "name": "tickets-demo",
                    "version": "1.0"
                }
            }

        elif not ready:
            error = {
                "code": -32000,
                "message": "Not initialized"
            }

        elif method == "tools/list":
            result = {
                "tools": [{
                    "name": "get_ticket",
                    "description": "Read a demo ticket",
                    "inputSchema": SCHEMA
                }]
            }

        elif method == "tools/call":
            p = req.get("params", {})
            a = p.get("arguments", {})

            if (
                p.get("name") != "get_ticket"
                or not isinstance(a, dict)
                or set(a) != {"ticket_id"}
                or not isinstance(a["ticket_id"], str)
            ):
                error = {
                    "code": -32602,
                    "message": "Invalid tool or arguments"
                }
            else:
                ok = a["ticket_id"] == "T1"
                result = {
                    "content": [{
                        "type": "text",
                        "text": (
                            "T1: open" if ok
                            else "Ticket unavailable"
                        )
                    }],
                    "isError": not ok
                }

        else:
            error = {
                "code": -32601,
                "message": "Method not found"
            }

        response = {
            "jsonrpc": "2.0",
            "id": req["id"]
        }

        response.update(
            {"error": error} if error
            else {"result": result}
        )

        print(json.dumps(response), flush=True)

def demo():
    with subprocess.Popen(
        [sys.executable, __file__, "server"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True
    ) as p:

        def send(method, params=None, ident=None):
            msg = {
                "jsonrpc": "2.0",
                "method": method
            }

            if params is not None:
                msg["params"] = params

            if ident is not None:
                msg["id"] = ident

            p.stdin.write(json.dumps(msg) + "\n")
            p.stdin.flush()

            if ident is not None:
                response = json.loads(
                    p.stdout.readline()
                )
                assert response["id"] == ident
                return response

        init = send("initialize", {
            "protocolVersion": "2025-11-25",
            "capabilities": {},
            "clientInfo": {
                "name": "demo",
                "version": "1.0"
            }
        }, 1)

        assert (
            init["result"]["protocolVersion"]
            == "2025-11-25"
        )

        send("notifications/initialized")

        tools = send(
            "tools/list", {}, 2
        )["result"]["tools"]

        assert tools[0]["name"] == "get_ticket"

        for i, ticket in enumerate(["T1", "T2"], 3):
            r = send("tools/call", {
                "name": "get_ticket",
                "arguments": {
                    "ticket_id": ticket
                }
            }, i)["result"]

            assert r["isError"] == (ticket != "T1")
            print(r)

        assert send("tools/call", {
            "name": "delete_ticket",
            "arguments": {}
        }, 5)["error"]["code"] == -32602

        p.stdin.close()

    print("5 checks passed")

if __name__ == "__main__":
    if sys.argv[1:] == ["server"]:
        serve()
    else:
        demo()
```

### 10.4 关键源码解析

**第一处：启动独立 Server 进程。**

```python
subprocess.Popen(
    [sys.executable, __file__, "server"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    text=True
)
```

这段代码启动一个独立 Python 进程作为 Server。

Client 与 Server 不是直接调用同一个进程中的函数，而是通过管道交换 JSON 消息。

这就是本地 stdio 通信的核心思想。

**第二处：方法路由。**

```text
method = req["method"]

if method == "initialize":
    ...
elif method == "tools/list":
    ...
elif method == "tools/call":
    ...
```

Server 根据 JSON-RPC 的 `method` 字段选择对应处理逻辑。

你可以将它类比为传统 Web 服务中的路由分发器。

**第三处：工具参数校验。**

```text
if (
    p.get("name") != "get_ticket"
    or not isinstance(a, dict)
    or set(a) != {"ticket_id"}
    or not isinstance(a["ticket_id"], str)
):
    ...
```

即使工具参数是模型生成的，也必须经过程序校验。

本实验手动校验了工具名称、参数类型和参数字段。生产环境应使用完善的 Schema 校验机制。

**第四处：区分协议错误与工具执行错误。**

当请求指定不存在的工具或者参数非法时，本实验返回 JSON-RPC 错误。

当工具请求合法，但工单不存在时，则返回：

```json
{
  "content": [
    {
      "type": "text",
      "text": "Ticket unavailable"
    }
  ],
  "isError": true
}
```

这使上层 Agent 能够区分调用本身的问题和实际业务执行的问题，并采取不同的处理策略。

### 10.5 启动与测试

按上文步骤创建代码文件后，在终端执行：

```bash
python3 day48.py
```

本次实际运行输出如下：

```text
{'content': [{'type': 'text', 'text': 'T1: open'}], 'isError': False}
{'content': [{'type': 'text', 'text': 'Ticket unavailable'}], 'isError': True}
5 checks passed
```

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><p class="d-p"><strong>本次实际运行测试</strong></p><div style="flex:1;min-width:4px"></div><span class="d-badge">5/5 通过</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">初始化协议版本检查</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">工具发现检查</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">正常工单查询</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">不存在的工单处理</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">未定义工具拒绝调用</span></div></div>
```

### 10.6 本实验与生产级 MCP 的差距

本实验已经真实运行了两个独立进程之间的通信，但它不是一个完整、经过协议一致性认证的 MCP Server。

它尚未实现完整的版本协商、消息异常处理、分页、取消、超时、并发请求、远程授权和全部协议能力。

因此，本实验适合用于学习底层原理，不建议直接作为生产环境的 MCP 实现。

真实项目中应优先使用经过维护的 MCP SDK。

## 十一、MCP 什么时候值得使用？

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">工具集成复杂度模拟器</div><div class="d-row" style=""><span class="d-label">AI 应用数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">3</span></div><input type="range" class="d-slider-input" min="1" max="20" step="1" value="3" style="--fill:10.53%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">业务系统数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>5</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">5</span></div><input type="range" class="d-slider-input" min="1" max="20" step="1" value="5" style="--fill:21.05%" data-sid="c2" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">独立点对点适配</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>15</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:22px;border-radius:4px;"><div class="d-box d-bar" style="background:#64748b;width:100%;height:100%;border-radius:4px;"></div></div><div class="d-row" style=""><span style="font-size:.86em;">标准化共享适配</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>8</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:22px;border-radius:4px;"><div class="d-box d-bar" style="background:#16a34a;width:53.333333333333336%;height:100%;border-radius:4px;"></div></div></div><div class="d-caption">假设每个应用需要接入所有系统，并且每端只需实现一次通用适配。该模型不代表实际连接数、开发工时或 MCP 独有的收益。</div></div>
```

如果你只有一个 Agent，且只有两三个简单的本地函数，那么直接使用 Function Calling 和普通工具注册机制可能就足够了。

当你拥有多个 AI 应用、大量业务系统、需要复用工具能力或者希望支持第三方 AI 客户端时，MCP 的标准化价值会更加明显。

| 使用场景 | 建议 |
|---|---|
| 单个简单 Agent | 普通工具函数 |
| 固定业务工作流 | 普通 API 或 SDK |
| 多个 Agent 共享工具 | 考虑 MCP |
| IDE 接入外部工具 | MCP |
| 企业统一 AI 工具生态 | MCP + 企业安全控制 |
| 高频、低延迟内部计算 | 评估直接函数调用 |

## 十二、每日作业

```widget
<div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">第48课作业清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5</div></div>
```

提交作业自查记录

## 十三、课后自测

```widget
<div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">MCP 基础知识测试</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5 已答</div></div>
```

提交并查看答案

## 十四、本节知识总结

```svg
<svg viewBox="0 0 350 325" width="100%">
    <rect x="65" y="5" width="220" height="38" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
    <text x="175" y="28" font-size="14" font-weight="bold" text-anchor="middle" fill="currentColor">MCP 知识结构</text>
    <path d="M175 43 V55 H85 V70 M175 55 H265 V70" stroke="#64748b" fill="none"></path>

      <rect x="5" y="70" width="165" height="115" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".05"></rect>
      <text x="87.5" y="90" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">架构组成</text>

        <rect x="13" y="99" width="149" height="22" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="114" font-size="10" text-anchor="middle" fill="currentColor">Host：应用协调</text>

        <rect x="13" y="125" width="149" height="22" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="140" font-size="10" text-anchor="middle" fill="currentColor">Client：协议通信</text>

        <rect x="13" y="151" width="149" height="22" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="166" font-size="10" text-anchor="middle" fill="currentColor">Server：能力提供</text>

      <rect x="180" y="70" width="165" height="115" rx="6" stroke="#16a34a" fill="#16a34a" fill-opacity=".05"></rect>
      <text x="262.5" y="90" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">核心能力</text>

        <rect x="188" y="99" width="149" height="22" rx="4" fill="#16a34a" fill-opacity=".09"></rect>
        <text x="262.5" y="114" font-size="10" text-anchor="middle" fill="currentColor">Tools：工具</text>

        <rect x="188" y="125" width="149" height="22" rx="4" fill="#16a34a" fill-opacity=".09"></rect>
        <text x="262.5" y="140" font-size="10" text-anchor="middle" fill="currentColor">Resources：资源</text>

        <rect x="188" y="151" width="149" height="22" rx="4" fill="#16a34a" fill-opacity=".09"></rect>
        <text x="262.5" y="166" font-size="10" text-anchor="middle" fill="currentColor">Prompts：模板</text>

      <rect x="5" y="195" width="165" height="115" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".05"></rect>
      <text x="87.5" y="215" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">底层机制</text>

        <rect x="13" y="224" width="149" height="22" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="87.5" y="239" font-size="10" text-anchor="middle" fill="currentColor">JSON-RPC 2.0</text>

        <rect x="13" y="250" width="149" height="22" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="87.5" y="265" font-size="10" text-anchor="middle" fill="currentColor">初始化与能力协商</text>

        <rect x="13" y="276" width="149" height="22" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="87.5" y="291" font-size="10" text-anchor="middle" fill="currentColor">stdio / HTTP</text>

      <rect x="180" y="195" width="165" height="115" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".05"></rect>
      <text x="262.5" y="215" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">企业工程保障</text>

        <rect x="188" y="224" width="149" height="22" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="239" font-size="10" text-anchor="middle" fill="currentColor">身份与权限</text>

        <rect x="188" y="250" width="149" height="22" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="265" font-size="10" text-anchor="middle" fill="currentColor">参数与结果校验</text>

        <rect x="188" y="276" width="149" height="22" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="291" font-size="10" text-anchor="middle" fill="currentColor">审计、预算、审批</text>

  </svg>
```

学完本节课，希望你建立起一个完整的认知：

**LLM 提供智能推理能力，Agent Runtime 负责决策和执行控制，MCP 提供标准化的外部能力接入方式，业务系统负责真实操作和数据管理。**

它们不是相互替代的关系，而是共同构成企业 AI 系统的不同技术层次。

## 十五、参考资料

| 资料 | 阅读重点 |
|---|---|
| [MCP 官方协议规范 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25) | 协议架构、核心能力、安全原则 |
| [JSON-RPC 2.0 Specification](https://www.jsonrpc.org/specification) | 请求、响应、通知和错误 |
| [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) | 后续标准化工程实现 |

本次已实际访问 MCP 官方协议规范。其余两项作为延伸阅读资料，未逐页实时核验。本实验未依赖第三方 SDK，因此不存在未经确认的 SDK 接口版本问题。

## 五、MCP 提供哪些核心能力？

MCP Server 主要可以提供 Tools、Resources 和 Prompts 三类能力。客户端也可以支持 Sampling、Roots、Elicitation 等扩展交互能力。

### 5.1 Tools：工具

Tools 表示可以被调用的功能。

例如：

```json
{
  "name": "get_ticket",
  "description": "查询指定工单的处理状态",
  "inputSchema": {
    "type": "object",
    "properties": {
      "ticket_id": {
        "type": "string"
      }
    },
    "required": ["ticket_id"]
  }
}
```

它包含工具名称、功能描述和输入参数约束。

客户端可以通过 `tools/list` 发现工具，再通过 `tools/call` 请求执行。

### 5.2 Resources：资源

Resources 用于向应用提供可读取的上下文数据。

例如：

```text
policy://company/expense
ticket://T1
file:///documents/manual.md
```

这些 URI 是资源标识符的示例，具体支持哪些 URI 由 Server 决定。

客户端可以通过 `resources/list` 发现可列出的资源，并使用 `resources/read` 读取指定资源。

资源适合表达文档、配置、知识库内容和其他上下文信息。

### 5.3 Prompts：提示词模板

Prompts 用于提供可复用的提示词或交互模板。

例如企业可以提供：

```text
weekly_sales_report
customer_complaint_analysis
contract_review
```

客户端可以通过 `prompts/list` 发现模板，并通过 `prompts/get` 获取指定模板。

### 5.4 三种能力如何选择？

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:rgba(59,130,246,0.10);width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🔧</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Tools：执行能力</strong></p><div class="d-caption">查询工单、计算金额、创建任务等操作。</div><span style="font-size:.86em;">解决“可以做什么”的问题。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:rgba(22,163,74,0.10);width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🗄️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Resources：上下文数据</strong></p><div class="d-caption">企业制度、技术文档、业务记录等信息。</div><span style="font-size:.86em;">解决“可以读取什么”的问题。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:rgba(139,92,246,0.10);width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">💬</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Prompts：可复用模板</strong></p><div class="d-caption">报告生成、分析任务、业务审查等模板。</div><span style="font-size:.86em;">解决“如何组织交互”的问题。</span></div></div></div>
```

需要注意，读取数据也可以通过 Tools 实现，并不是所有只读操作都必须定义成 Resources。

例如带有复杂查询参数的工单搜索功能，就很适合设计成 Tool。

## 六、深入理解 MCP 底层通信

### 6.1 JSON-RPC 2.0 是什么？

MCP 的基础消息格式使用 JSON-RPC 2.0。

JSON-RPC 是一种远程过程调用规范，它定义了请求、响应、通知和错误的基本表达方式。

一次典型请求如下：

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/list",
  "params": {}
}
```

各字段含义如下。

| 字段 | 含义 |
|---|---|
| jsonrpc | JSON-RPC 协议版本 |
| id | 请求与响应的关联标识 |
| method | 请求执行的方法 |
| params | 方法所需参数 |

服务端返回：

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "tools": []
  }
}
```

客户端通过 `id` 将响应与原请求关联起来。

这里的 `id` 是 RPC 请求关联标识，不应该直接拿来充当企业业务任务 ID 或跨系统 Trace ID。

### 6.2 请求与通知的区别

请求包含 `id`，通常需要对应响应。

通知不包含 `id`，接收方不应为该通知发送 JSON-RPC 响应。

例如初始化完成通知：

```json
{
  "jsonrpc": "2.0",
  "method": "notifications/initialized"
}
```

### 6.3 MCP 的传输层

JSON-RPC 定义的是消息结构，但消息如何在进程或者网络之间传输，还需要传输层。

MCP 常见的标准传输方式包括 stdio 和 Streamable HTTP。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 2);">
      <strong>stdio</strong>
      <svg viewBox="0 0 150 145" width="100%">
        <rect x="15" y="5" width="120" height="36" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
        <text x="75" y="27" font-size="11" text-anchor="middle" fill="currentColor">Client 进程</text>
        <path d="M45 41 V96 l-4 -5 m4 5 l4 -5 M105 96 V41 l-4 5 m4 -5 l4 5" stroke="#64748b" fill="none"></path>
        <text x="30" y="70" font-size="9" text-anchor="middle" fill="currentColor">stdin</text>
        <text x="122" y="70" font-size="9" text-anchor="middle" fill="currentColor">stdout</text>
        <rect x="15" y="96" width="120" height="36" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".1"></rect>
        <text x="75" y="118" font-size="11" text-anchor="middle" fill="currentColor">Server 子进程</text>
      </svg>
      <div class="d-caption">适合本地工具、IDE、CLI 和进程间通信。</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 2);">
      <strong>Streamable HTTP</strong>
      <svg viewBox="0 0 150 145" width="100%">
        <rect x="15" y="5" width="120" height="36" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
        <text x="75" y="27" font-size="11" text-anchor="middle" fill="currentColor">Client</text>
        <path d="M75 41 V96" stroke="#64748b" stroke-dasharray="4 3"></path>
        <rect x="32" y="55" width="86" height="25" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".1"></rect>
        <text x="75" y="71" font-size="10" text-anchor="middle" fill="currentColor">HTTP / SSE</text>
        <rect x="15" y="96" width="120" height="36" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".1"></rect>
        <text x="75" y="118" font-size="11" text-anchor="middle" fill="currentColor">远程 Server</text>
      </svg>
      <div class="d-caption">适合远程部署、企业共享服务和网络访问。</div>
    </div>
  </div></div>
```

stdio 模式下，客户端通常启动一个 Server 子进程，通过标准输入输出交换消息。

特别需要注意：**Server 不能随意向 stdout 打印调试日志。** 因为 stdout 承载协议消息，普通日志可能破坏消息解析。日志可以输出到 stderr。

Streamable HTTP 则通过 HTTP 进行通信，并可根据协议要求使用 SSE 流式传输。它不等同于早期独立的 HTTP+SSE 传输设计。

## 七、一次完整的 MCP 工具调用如何发生？

```svg
<svg viewBox="0 0 350 400" width="100%">
    <rect x="10" y="5" width="110" height="34" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
    <text x="65" y="26" font-size="12" text-anchor="middle" fill="currentColor">MCP Client</text>
    <rect x="230" y="5" width="110" height="34" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".1"></rect>
    <text x="285" y="26" font-size="12" text-anchor="middle" fill="currentColor">MCP Server</text>
    <path d="M65 39 V380 M285 39 V380" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <text x="175" y="63" font-size="10" text-anchor="middle" fill="currentColor">initialize</text>
      <path d="M65 73 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="108" font-size="10" text-anchor="middle" fill="currentColor">版本与 capabilities</text>
      <path d="M285 118 H65 l6 -4 m-6 4 l6 4" stroke="#16a34a" fill="none" stroke-width="1.3"></path>

      <text x="175" y="153" font-size="10" text-anchor="middle" fill="currentColor">notifications/initialized</text>
      <path d="M65 163 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="198" font-size="10" text-anchor="middle" fill="currentColor">tools/list</text>
      <path d="M65 208 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="243" font-size="10" text-anchor="middle" fill="currentColor">工具名称、描述、Schema</text>
      <path d="M285 253 H65 l6 -4 m-6 4 l6 4" stroke="#16a34a" fill="none" stroke-width="1.3"></path>

      <text x="175" y="288" font-size="10" text-anchor="middle" fill="currentColor">tools/call</text>
      <path d="M65 298 H285 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none" stroke-width="1.3"></path>

      <text x="175" y="333" font-size="10" text-anchor="middle" fill="currentColor">工具执行结果</text>
      <path d="M285 343 H65 l6 -4 m-6 4 l6 4" stroke="#16a34a" fill="none" stroke-width="1.3"></path>

  </svg>
```

图4：初始化、能力协商、工具发现、工具执行的简化时序图。

### 7.1 初始化

客户端首先发送 `initialize` 请求，告知服务端自己使用的协议版本、客户端信息和支持的能力。

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "protocolVersion": "2025-11-25",
    "capabilities": {},
    "clientInfo": {
      "name": "enterprise-agent",
      "version": "1.0"
    }
  }
}
```

服务端返回协议版本、服务端信息及支持的能力。

如果版本不兼容，客户端不能直接假设双方能够正常通信。

### 7.2 能力协商

服务端可能返回：

```json
{
  "protocolVersion": "2025-11-25",
  "capabilities": {
    "tools": {}
  },
  "serverInfo": {
    "name": "ticket-server",
    "version": "1.0"
  }
}
```

这里声明了 Server 支持 Tools。

客户端完成初始化后，发送 `notifications/initialized` 通知。

### 7.3 工具发现

客户端发送：

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/list",
  "params": {}
}
```

Server 返回工具定义。

Host 可以根据当前任务、用户权限和上下文预算筛选工具，再将适当的工具提供给模型。

### 7.4 工具调用

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "name": "get_ticket",
    "arguments": {
      "ticket_id": "T1"
    }
  }
}
```

Server 完成业务查询后返回结果：

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "T1: open"
      }
    ],
    "isError": false
  }
}
```

Host 可以将结果交给模型，模型再组织成自然语言回答。

### 7.5 交互实验：亲自体验 MCP 生命周期

MCP 协议通信模拟器

```widget
<div class="d-grid" style="grid-template-columns:repeat(4,minmax(0,1fr));gap:calc(var(--d-unit)*1);"></div>
```

```widget
<div class="d-row" style=""><p class="d-p"><strong>Client 请求</strong></p><div style="flex:1;min-width:4px"></div><button class="d-btn d-btn-ghost" type="button"  data-copy-text=""><span class="d-icon" style="font-size:0.9em;">⧉</span></button></div>
```

```widget
<div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↕️</span></div>
```

**Server 响应**

```widget
<div class="d-row" style=""><button class="d-btn d-btn-outline" type="button"  data-bsid="b1">上一步</button><div style="flex:1;min-width:4px"></div><div class="d-caption">/4</div><div style="flex:1;min-width:4px"></div><button class="d-btn" type="button"  data-bsid="b2">下一步</button></div>
```

教学模拟器，不连接真实 MCP 服务。可在第四步修改工单编号，观察工具执行错误。

## 八、企业案例：统一企业 Agent 工具接入层

假设一家企业已经开发了多个 AI 助手，但不同助手重复对接业务系统，导致开发成本和维护成本越来越高。

我们可以设计一个统一的 MCP 工具服务体系。

```svg
<svg viewBox="0 0 350 355" width="100%">

      <rect x="5" y="5" width="110" height="35" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="60" y="27" font-size="11" text-anchor="middle" fill="currentColor">客服助手</text>
      <path d="M60 40 V55" stroke="#64748b"></path>

      <rect x="120" y="5" width="110" height="35" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="175" y="27" font-size="11" text-anchor="middle" fill="currentColor">运营助手</text>
      <path d="M175 40 V55" stroke="#64748b"></path>

      <rect x="235" y="5" width="110" height="35" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="290" y="27" font-size="11" text-anchor="middle" fill="currentColor">行政助手</text>
      <path d="M290 40 V55" stroke="#64748b"></path>

    <rect x="5" y="55" width="340" height="55" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".08"></rect>
    <text x="175" y="76" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">企业 Agent Runtime</text>
    <text x="175" y="95" font-size="10" text-anchor="middle" fill="currentColor">模型调用 · MCP Client · 工具筛选</text>
    <path d="M175 110 V127" stroke="#64748b"></path>
    <rect x="5" y="127" width="340" height="48" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="175" y="146" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">企业安全控制层</text>
    <text x="175" y="163" font-size="10" text-anchor="middle" fill="currentColor">身份 · RBAC · 审批 · 限流 · 审计</text>

      <path d="M60 175 V200" stroke="#64748b"></path>
      <rect x="5" y="200" width="110" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="60" y="220" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">工单 MCP</text>
      <text x="60" y="237" font-size="9" text-anchor="middle" fill="currentColor">业务权限校验</text>
      <path d="M60 250 V275" stroke="#64748b"></path>
      <rect x="5" y="275" width="110" height="45" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="60" y="302" font-size="11" text-anchor="middle" fill="currentColor">工单 API</text>

      <path d="M175 175 V200" stroke="#64748b"></path>
      <rect x="120" y="200" width="110" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="175" y="220" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">知识库 MCP</text>
      <text x="175" y="237" font-size="9" text-anchor="middle" fill="currentColor">业务权限校验</text>
      <path d="M175 250 V275" stroke="#64748b"></path>
      <rect x="120" y="275" width="110" height="45" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="175" y="302" font-size="11" text-anchor="middle" fill="currentColor">文档存储</text>

      <path d="M290 175 V200" stroke="#64748b"></path>
      <rect x="235" y="200" width="110" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="290" y="220" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">报表 MCP</text>
      <text x="290" y="237" font-size="9" text-anchor="middle" fill="currentColor">业务权限校验</text>
      <path d="M290 250 V275" stroke="#64748b"></path>
      <rect x="235" y="275" width="110" height="45" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="290" y="302" font-size="11" text-anchor="middle" fill="currentColor">数据仓库</text>

    <text x="175" y="344" font-size="10" text-anchor="middle" fill="currentColor">业务服务仍然保留最终的数据访问控制</text>
  </svg>
```

### 8.1 企业工具设计示例

| 工具 | 功能 | 权限策略 |
|---|---|---|
| get_ticket | 查询工单 | 只读、租户隔离 |
| search_knowledge | 检索知识库 | 文档访问权限 |
| get_sales_report | 查询销售报表 | 部门级授权 |
| create_ticket | 创建工单 | 写入授权、幂等控制 |
| approve_expense | 审批报销 | 审批人授权、人工确认 |

MCP 负责提供标准化的能力接口，但业务权限必须由可信程序和业务系统执行。

Agent 不能因为发现了 `approve_expense` 工具，就认为自己有权批准报销。

### 8.2 MCP 是否适合接入大模型网关？

结合你此前研究的大模型网关，可以进一步理解两者的关系。

```svg
<svg viewBox="0 0 340 215" width="100%">
    <rect x="95" y="5" width="150" height="35" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".1"></rect>
    <text x="170" y="27" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Agent Runtime</text>
    <path d="M170 40 V60 H85 V82 M170 60 H255 V82" stroke="#64748b" fill="none"></path>
    <rect x="5" y="82" width="160" height="50" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
    <text x="85" y="102" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Model Gateway</text>
    <text x="85" y="119" font-size="10" text-anchor="middle" fill="currentColor">模型路由 / Token 计费</text>
    <rect x="175" y="82" width="160" height="50" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
    <text x="255" y="102" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">MCP 工具接入层</text>
    <text x="255" y="119" font-size="10" text-anchor="middle" fill="currentColor">工具发现 / 调用控制</text>
    <path d="M85 132 V160 M255 132 V160" stroke="#64748b"></path>
    <rect x="5" y="160" width="160" height="38" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="85" y="183" font-size="11" text-anchor="middle" fill="currentColor">不同厂商的大模型</text>
    <rect x="175" y="160" width="160" height="38" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="255" y="183" font-size="11" text-anchor="middle" fill="currentColor">企业 MCP Servers</text>
  </svg>
```

Model Gateway 主要解决模型接入、路由、Token 额度、计费等问题。

MCP 工具接入层主要解决外部能力的发现和调用问题。

两者可以共享任务追踪、租户身份、预算和审计基础设施，但不应该因为都属于 AI 基础设施，就将两者的职责混在一起。

尤其在多 Agent 系统中，模型调用和工具调用可能分别产生费用，因此需要在任务层面进行统一成本归集。

## 九、MCP 的安全边界

MCP 的标准化能力越强，企业就越需要重视安全问题。

| 风险 | 产生原因 | 防护措施 |
|---|---|---|
| 工具越权 | 模型选择未授权工具 | 服务端权限校验 |
| Prompt Injection | 外部资源包含恶意指令 | 数据与指令隔离 |
| 数据泄露 | 将敏感信息传给外部 Server | 数据分类、最小化传输 |
| 工具描述欺骗 | 不可信 Server 提供误导描述 | Server 信任管理 |
| 重复业务操作 | 网络异常后重复调用 | 幂等键、业务状态检查 |
| 无限调用 | Agent 控制循环缺少限制 | 次数、时间和费用预算 |

官方规范也明确强调用户控制、数据隐私、工具安全及授权的重要性。协议本身不能自动落实所有这些安全原则。

### 9.1 交互实验：模拟企业工具权限检查

企业 MCP 权限模拟器
当前用户身份

- 普通员工

- 审批主管

模型请求调用的工具

- 目标数据属于当前租户

- 已完成人工确认

---

---

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">○</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">****</p><div class="d-caption"> </div></div></div>
```

这是简化的教学权限策略，并非生产环境完整 RBAC 实现。

---

## 十、代码实践：从零实现最小 MCP 通信

今天不使用 MCP SDK，而是直接通过 Python 标准库实现 JSON-RPC 消息交换。

这样做的目的，是让你看清 SDK 背后究竟做了什么。

### 10.1 实验环境

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 网络连接 | 不需要 |
| 传输方式 | stdio |
| 业务数据 | Mock 工单 |
| 协议基准 | MCP 2025-11-25 |

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="sandbox:/mnt/data/day48.py" target="_blank" rel="noopener">下载完整实践源码 day48.py</a></strong></p><div class="d-caption">包含 Client、Server、初始化、工具发现、工具调用及测试。</div></div></div>
```

### 10.2 实验架构

```svg
<svg viewBox="0 0 340 185" width="100%">
    <rect x="5" y="10" width="140" height="130" rx="7" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".07"></rect>
    <text x="75" y="33" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Client 进程</text>

      <text x="75" y="57" font-size="11" text-anchor="middle" fill="currentColor">subprocess.Popen</text>

      <text x="75" y="78" font-size="11" text-anchor="middle" fill="currentColor">send()</text>

      <text x="75" y="99" font-size="11" text-anchor="middle" fill="currentColor">JSON 编解码</text>

      <text x="75" y="120" font-size="11" text-anchor="middle" fill="currentColor">测试断言</text>

    <rect x="195" y="10" width="140" height="130" rx="7" stroke="#16a34a" fill="#16a34a" fill-opacity=".07"></rect>
    <text x="265" y="33" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Server 子进程</text>

      <text x="265" y="57" font-size="11" text-anchor="middle" fill="currentColor">serve()</text>

      <text x="265" y="78" font-size="11" text-anchor="middle" fill="currentColor">方法路由</text>

      <text x="265" y="99" font-size="11" text-anchor="middle" fill="currentColor">参数校验</text>

      <text x="265" y="120" font-size="11" text-anchor="middle" fill="currentColor">Mock 工单查询</text>

    <path d="M145 55 H195 l-5 -4 m5 4 l-5 4 M195 105 H145 l5 -4 m-5 4 l5 4" stroke="#64748b" fill="none"></path>
    <text x="170" y="46" font-size="9" text-anchor="middle" fill="currentColor">stdin</text>
    <text x="170" y="96" font-size="9" text-anchor="middle" fill="currentColor">stdout</text>
    <text x="170" y="165" font-size="11" text-anchor="middle" fill="currentColor">两个独立进程通过 JSON 消息通信</text>
  </svg>
```

### 10.3 完整源码

```python
import json
import subprocess
import sys

SCHEMA = {
    "type": "object",
    "properties": {
        "ticket_id": {"type": "string"}
    },
    "required": ["ticket_id"],
    "additionalProperties": False
}

def serve():
    ready = False

    for line in sys.stdin:
        req = json.loads(line)
        method = req["method"]

        if method == "notifications/initialized":
            ready = True
            continue

        result = None
        error = None

        if method == "initialize":
            result = {
                "protocolVersion": "2025-11-25",
                "capabilities": {"tools": {}},
                "serverInfo": {
                    "name": "tickets-demo",
                    "version": "1.0"
                }
            }

        elif not ready:
            error = {
                "code": -32000,
                "message": "Not initialized"
            }

        elif method == "tools/list":
            result = {
                "tools": [{
                    "name": "get_ticket",
                    "description": "Read a demo ticket",
                    "inputSchema": SCHEMA
                }]
            }

        elif method == "tools/call":
            p = req.get("params", {})
            a = p.get("arguments", {})

            if (
                p.get("name") != "get_ticket"
                or not isinstance(a, dict)
                or set(a) != {"ticket_id"}
                or not isinstance(a["ticket_id"], str)
            ):
                error = {
                    "code": -32602,
                    "message": "Invalid tool or arguments"
                }
            else:
                ok = a["ticket_id"] == "T1"
                result = {
                    "content": [{
                        "type": "text",
                        "text": (
                            "T1: open" if ok
                            else "Ticket unavailable"
                        )
                    }],
                    "isError": not ok
                }

        else:
            error = {
                "code": -32601,
                "message": "Method not found"
            }

        response = {
            "jsonrpc": "2.0",
            "id": req["id"]
        }

        response.update(
            {"error": error} if error
            else {"result": result}
        )

        print(json.dumps(response), flush=True)

def demo():
    with subprocess.Popen(
        [sys.executable, __file__, "server"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True
    ) as p:

        def send(method, params=None, ident=None):
            msg = {
                "jsonrpc": "2.0",
                "method": method
            }

            if params is not None:
                msg["params"] = params

            if ident is not None:
                msg["id"] = ident

            p.stdin.write(json.dumps(msg) + "\n")
            p.stdin.flush()

            if ident is not None:
                response = json.loads(
                    p.stdout.readline()
                )
                assert response["id"] == ident
                return response

        init = send("initialize", {
            "protocolVersion": "2025-11-25",
            "capabilities": {},
            "clientInfo": {
                "name": "demo",
                "version": "1.0"
            }
        }, 1)

        assert (
            init["result"]["protocolVersion"]
            == "2025-11-25"
        )

        send("notifications/initialized")

        tools = send(
            "tools/list", {}, 2
        )["result"]["tools"]

        assert tools[0]["name"] == "get_ticket"

        for i, ticket in enumerate(["T1", "T2"], 3):
            r = send("tools/call", {
                "name": "get_ticket",
                "arguments": {
                    "ticket_id": ticket
                }
            }, i)["result"]

            assert r["isError"] == (ticket != "T1")
            print(r)

        assert send("tools/call", {
            "name": "delete_ticket",
            "arguments": {}
        }, 5)["error"]["code"] == -32602

        p.stdin.close()

    print("5 checks passed")

if __name__ == "__main__":
    if sys.argv[1:] == ["server"]:
        serve()
    else:
        demo()
```

### 10.4 关键源码解析

**第一处：启动独立 Server 进程。**

```python
subprocess.Popen(
    [sys.executable, __file__, "server"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    text=True
)
```

这段代码启动一个独立 Python 进程作为 Server。

Client 与 Server 不是直接调用同一个进程中的函数，而是通过管道交换 JSON 消息。

这就是本地 stdio 通信的核心思想。

**第二处：方法路由。**

```text
method = req["method"]

if method == "initialize":
    ...
elif method == "tools/list":
    ...
elif method == "tools/call":
    ...
```

Server 根据 JSON-RPC 的 `method` 字段选择对应处理逻辑。

你可以将它类比为传统 Web 服务中的路由分发器。

**第三处：工具参数校验。**

```text
if (
    p.get("name") != "get_ticket"
    or not isinstance(a, dict)
    or set(a) != {"ticket_id"}
    or not isinstance(a["ticket_id"], str)
):
    ...
```

即使工具参数是模型生成的，也必须经过程序校验。

本实验手动校验了工具名称、参数类型和参数字段。生产环境应使用完善的 Schema 校验机制。

**第四处：区分协议错误与工具执行错误。**

当请求指定不存在的工具或者参数非法时，本实验返回 JSON-RPC 错误。

当工具请求合法，但工单不存在时，则返回：

```json
{
  "content": [
    {
      "type": "text",
      "text": "Ticket unavailable"
    }
  ],
  "isError": true
}
```

这使上层 Agent 能够区分调用本身的问题和实际业务执行的问题，并采取不同的处理策略。

### 10.5 启动与测试

按上文步骤创建代码文件后，在终端执行：

```bash
python3 day48.py
```

本次实际运行输出如下：

```text
{'content': [{'type': 'text', 'text': 'T1: open'}], 'isError': False}
{'content': [{'type': 'text', 'text': 'Ticket unavailable'}], 'isError': True}
5 checks passed
```

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><p class="d-p"><strong>本次实际运行测试</strong></p><div style="flex:1;min-width:4px"></div><span class="d-badge">5/5 通过</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">初始化协议版本检查</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">工具发现检查</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">正常工单查询</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">不存在的工单处理</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">未定义工具拒绝调用</span></div></div>
```

### 10.6 本实验与生产级 MCP 的差距

本实验已经真实运行了两个独立进程之间的通信，但它不是一个完整、经过协议一致性认证的 MCP Server。

它尚未实现完整的版本协商、消息异常处理、分页、取消、超时、并发请求、远程授权和全部协议能力。

因此，本实验适合用于学习底层原理，不建议直接作为生产环境的 MCP 实现。

真实项目中应优先使用经过维护的 MCP SDK。

## 十一、MCP 什么时候值得使用？

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">工具集成复杂度模拟器</div><div class="d-row" style=""><span class="d-label">AI 应用数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">3</span></div><input type="range" class="d-slider-input" min="1" max="20" step="1" value="3" style="--fill:10.53%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">业务系统数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>5</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">5</span></div><input type="range" class="d-slider-input" min="1" max="20" step="1" value="5" style="--fill:21.05%" data-sid="c2" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">独立点对点适配</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>15</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:22px;border-radius:4px;"><div class="d-box d-bar" style="background:#64748b;width:100%;height:100%;border-radius:4px;"></div></div><div class="d-row" style=""><span style="font-size:.86em;">标准化共享适配</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>8</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:22px;border-radius:4px;"><div class="d-box d-bar" style="background:#16a34a;width:53.333333333333336%;height:100%;border-radius:4px;"></div></div></div><div class="d-caption">假设每个应用需要接入所有系统，并且每端只需实现一次通用适配。该模型不代表实际连接数、开发工时或 MCP 独有的收益。</div></div>
```

如果你只有一个 Agent，且只有两三个简单的本地函数，那么直接使用 Function Calling 和普通工具注册机制可能就足够了。

当你拥有多个 AI 应用、大量业务系统、需要复用工具能力或者希望支持第三方 AI 客户端时，MCP 的标准化价值会更加明显。

| 使用场景 | 建议 |
|---|---|
| 单个简单 Agent | 普通工具函数 |
| 固定业务工作流 | 普通 API 或 SDK |
| 多个 Agent 共享工具 | 考虑 MCP |
| IDE 接入外部工具 | MCP |
| 企业统一 AI 工具生态 | MCP + 企业安全控制 |
| 高频、低延迟内部计算 | 评估直接函数调用 |

## 十二、每日作业

```widget
<div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">第48课作业清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5</div></div>
```

提交作业自查记录

## 十三、课后自测

```widget
<div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">MCP 基础知识测试</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5 已答</div></div>
```

提交并查看答案

## 十四、本节知识总结

```svg
<svg viewBox="0 0 350 325" width="100%">
    <rect x="65" y="5" width="220" height="38" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
    <text x="175" y="28" font-size="14" font-weight="bold" text-anchor="middle" fill="currentColor">MCP 知识结构</text>
    <path d="M175 43 V55 H85 V70 M175 55 H265 V70" stroke="#64748b" fill="none"></path>

      <rect x="5" y="70" width="165" height="115" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".05"></rect>
      <text x="87.5" y="90" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">架构组成</text>

        <rect x="13" y="99" width="149" height="22" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="114" font-size="10" text-anchor="middle" fill="currentColor">Host：应用协调</text>

        <rect x="13" y="125" width="149" height="22" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="140" font-size="10" text-anchor="middle" fill="currentColor">Client：协议通信</text>

        <rect x="13" y="151" width="149" height="22" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="166" font-size="10" text-anchor="middle" fill="currentColor">Server：能力提供</text>

      <rect x="180" y="70" width="165" height="115" rx="6" stroke="#16a34a" fill="#16a34a" fill-opacity=".05"></rect>
      <text x="262.5" y="90" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">核心能力</text>

        <rect x="188" y="99" width="149" height="22" rx="4" fill="#16a34a" fill-opacity=".09"></rect>
        <text x="262.5" y="114" font-size="10" text-anchor="middle" fill="currentColor">Tools：工具</text>

        <rect x="188" y="125" width="149" height="22" rx="4" fill="#16a34a" fill-opacity=".09"></rect>
        <text x="262.5" y="140" font-size="10" text-anchor="middle" fill="currentColor">Resources：资源</text>

        <rect x="188" y="151" width="149" height="22" rx="4" fill="#16a34a" fill-opacity=".09"></rect>
        <text x="262.5" y="166" font-size="10" text-anchor="middle" fill="currentColor">Prompts：模板</text>

      <rect x="5" y="195" width="165" height="115" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".05"></rect>
      <text x="87.5" y="215" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">底层机制</text>

        <rect x="13" y="224" width="149" height="22" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="87.5" y="239" font-size="10" text-anchor="middle" fill="currentColor">JSON-RPC 2.0</text>

        <rect x="13" y="250" width="149" height="22" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="87.5" y="265" font-size="10" text-anchor="middle" fill="currentColor">初始化与能力协商</text>

        <rect x="13" y="276" width="149" height="22" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="87.5" y="291" font-size="10" text-anchor="middle" fill="currentColor">stdio / HTTP</text>

      <rect x="180" y="195" width="165" height="115" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".05"></rect>
      <text x="262.5" y="215" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">企业工程保障</text>

        <rect x="188" y="224" width="149" height="22" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="239" font-size="10" text-anchor="middle" fill="currentColor">身份与权限</text>

        <rect x="188" y="250" width="149" height="22" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="265" font-size="10" text-anchor="middle" fill="currentColor">参数与结果校验</text>

        <rect x="188" y="276" width="149" height="22" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="291" font-size="10" text-anchor="middle" fill="currentColor">审计、预算、审批</text>

  </svg>
```

学完本节课，希望你建立起一个完整的认知：

**LLM 提供智能推理能力，Agent Runtime 负责决策和执行控制，MCP 提供标准化的外部能力接入方式，业务系统负责真实操作和数据管理。**

它们不是相互替代的关系，而是共同构成企业 AI 系统的不同技术层次。

## 十五、参考资料

| 资料 | 阅读重点 |
|---|---|
| [MCP 官方协议规范 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25) | 协议架构、核心能力、安全原则 |
| [JSON-RPC 2.0 Specification](https://www.jsonrpc.org/specification) | 请求、响应、通知和错误 |
| [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) | 后续标准化工程实现 |

本次已实际访问 MCP 官方协议规范。其余两项作为延伸阅读资料，未逐页实时核验。本实验未依赖第三方 SDK，因此不存在未经确认的 SDK 接口版本问题。
