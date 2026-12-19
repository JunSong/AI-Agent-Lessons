---
lesson: 76
week: 11
day: 6
title: "企业 Agent 的监控与告警体系"
duration: "70分钟"
license: CC-BY-NC-SA-4.0
---
# 第 76 课：企业 Agent 的监控与告警体系
上一课，我们学习了如何通过 CI/CD 实现 Agent 的持续集成、行为评测、发布门禁和版本管理。

但即使一个 Agent 通过了所有上线前的测试，也不能保证它上线之后始终正常工作。

例如，某天凌晨，企业客服 Agent 出现了以下问题：模型响应时间从2秒增加到15秒，Token 消耗突然翻倍，部分任务不断重试，知识库检索失败，但 HTTP 接口依然返回 200。

如果没有监控体系，开发人员可能直到客户投诉才发现问题。

**今天要解决的核心问题是：如何让企业 Agent 的运行状态可感知、异常可发现、故障可定位、风险可控制？**

## 一、学习目标

| 学习目标 | 时间 |
|---|---|
| 理解监控、可观测性、SLI、SLO、SLA 的底层逻辑 | 25分钟 |
| 掌握 Agent 监控指标、告警规则与故障定位方法 | 20分钟 |
| 实现一个具有监控能力的 Agent 服务 | 25分钟 |

## 二、监控与可观测性有什么区别？

### 2.1 监控（Monitoring）

监控是通过预先定义的指标，持续观察系统的运行状态。

例如：

- CPU 使用率是否超过80%？
- 模型调用失败率是否超过5%？
- Agent 任务执行时间是否超过30秒？
- 今日 Token 消耗是否超出预算？
- 任务队列是否出现积压？

监控主要回答的是：**系统有没有出现我们已经知道应该关注的问题？**

### 2.2 可观测性（Observability）

可观测性强调通过系统对外输出的信息，理解其内部运行状态，包括事先没有预料到的问题。

假设一个 Agent 请求耗时12秒，你需要进一步知道这12秒究竟消耗在哪里。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">一次 Agent 请求的耗时分布</div><div class="d-row" style="align-items:baseline;"><div class="d-title" style="font-size:1.55em">12.0 s</div><div class="d-caption">端到端总耗时</div></div><div class="d-box d-bar" style="height:24px;border-radius:4px;display:flex;flex-direction:row;overflow:hidden;"><div class="d-box" style="background:#94a3b8;width:2.5%;"></div><div class="d-box" style="background:#0891b2;width:10%;"></div><div class="d-box" style="background:#2563eb;width:37.5%;"></div><div class="d-box" style="background:#d97706;width:16.666666666666664%;"></div><div class="d-box" style="background:#7c3aed;width:31.666666666666664%;"></div><div class="d-box" style="background:#059669;width:1.6666666666666667%;"></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot" style="background:#94a3b8;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">请求解析与鉴权</span></div><div class="d-box d-bar" style="background:var(--d-track);width:28%;height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#94a3b8;width:6.666666666666667%;height:7px;border-radius:999px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.3s</span></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot" style="background:#0891b2;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">知识库检索</span></div><div class="d-box d-bar" style="background:var(--d-track);width:28%;height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#0891b2;width:26.666666666666668%;height:7px;border-radius:999px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">1.2s</span></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot" style="background:#2563eb;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">第一次模型推理</span></div><div class="d-box d-bar" style="background:var(--d-track);width:28%;height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#2563eb;width:100%;height:7px;border-radius:999px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">4.5s</span></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot" style="background:#d97706;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">业务工具调用</span></div><div class="d-box d-bar" style="background:var(--d-track);width:28%;height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#d97706;width:44.44444444444444%;height:7px;border-radius:999px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">2.0s</span></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot" style="background:#7c3aed;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">第二次模型推理</span></div><div class="d-box d-bar" style="background:var(--d-track);width:28%;height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#7c3aed;width:84.44444444444444%;height:7px;border-radius:999px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">3.8s</span></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot" style="background:#059669;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">输出校验</span></div><div class="d-box d-bar" style="background:var(--d-track);width:28%;height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#059669;width:4.444444444444445%;height:7px;border-radius:999px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.2s</span></div><div class="d-caption">教学模拟数据。模型推理合计占总耗时的69.2%。</div></div>
```

如果只有一个总耗时指标，你只能知道系统慢了。如果拥有完整的调用链，就能知道应该优化模型、数据库、知识库还是工具执行器。

| 对比维度 | 监控 | 可观测性 |
|---|---|---|
| 主要目的 | 发现异常 | 理解异常 |
| 问题类型 | 已知问题 | 已知及未知问题 |
| 典型手段 | 指标、仪表盘、告警 | 指标、日志、链路追踪 |
| 典型问题 | 系统是否变慢？ | 系统为什么变慢？ |
| 工程价值 | 及时发现故障 | 缩短故障定位时间 |

两者并不是互相替代的关系。一个成熟的企业 Agent 系统需要同时具备这两种能力。

## 三、可观测性的三大核心信号

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 240" width="100%">
    <rect x="95" y="5" width="150" height="40" rx="6" fill="#64748b" fill-opacity=".09" stroke="#64748b"></rect>
    <text x="170" y="29" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">企业 Agent 服务</text>
    <path d="M170 45 V65 H55 V85 M170 65 V85 M170 65 H285 V85" stroke="#94a3b8" fill="none"></path>

      <rect x="5" y="85" width="100" height="100" rx="6" fill="#2563eb" fill-opacity=".07" stroke="#2563eb"></rect>
      <text x="55" y="105" font-size="12" font-weight="bold" fill="#2563eb" text-anchor="middle">Metrics</text>
      <text x="55" y="123" font-size="11" fill="currentColor" text-anchor="middle">指标</text>
      <text x="55" y="148" font-size="11" fill="currentColor" text-anchor="middle">失败率</text>
      <text x="55" y="169" font-size="11" fill="currentColor" text-anchor="middle">Token 消耗</text>
      <path d="M55 185 V200 H170 V210" stroke="#94a3b8" fill="none"></path>

      <rect x="120" y="85" width="100" height="100" rx="6" fill="#059669" fill-opacity=".07" stroke="#059669"></rect>
      <text x="170" y="105" font-size="12" font-weight="bold" fill="#059669" text-anchor="middle">Logs</text>
      <text x="170" y="123" font-size="11" fill="currentColor" text-anchor="middle">日志</text>
      <text x="170" y="148" font-size="11" fill="currentColor" text-anchor="middle">异常原因</text>
      <text x="170" y="169" font-size="11" fill="currentColor" text-anchor="middle">执行事件</text>
      <path d="M170 185 V200 H170 V210" stroke="#94a3b8" fill="none"></path>

      <rect x="235" y="85" width="100" height="100" rx="6" fill="#7c3aed" fill-opacity=".07" stroke="#7c3aed"></rect>
      <text x="285" y="105" font-size="12" font-weight="bold" fill="#7c3aed" text-anchor="middle">Traces</text>
      <text x="285" y="123" font-size="11" fill="currentColor" text-anchor="middle">链路追踪</text>
      <text x="285" y="148" font-size="11" fill="currentColor" text-anchor="middle">调用关系</text>
      <text x="285" y="169" font-size="11" fill="currentColor" text-anchor="middle">各阶段耗时</text>
      <path d="M285 185 V200 H170 V210" stroke="#94a3b8" fill="none"></path>

    <rect x="80" y="210" width="180" height="27" rx="5" fill="#64748b" fill-opacity=".1"></rect>
    <text x="170" y="228" font-size="12" text-anchor="middle" fill="currentColor">故障发现与根因定位</text>
  </svg><div class="d-caption">图1：Metrics、Logs、Traces 的协同关系。</div></div>
```

### 3.1 Metrics：指标

指标是可以持续统计的数值。

例如：

```text
agent_tasks_total = 10000
agent_failed_tasks_total = 120
agent_input_tokens_total = 8200000
agent_output_tokens_total = 2100000
agent_queue_depth = 32
```

这些数据适合用于趋势分析、仪表盘展示和自动告警。

但是，指标通常不能直接告诉你某个具体任务为什么失败。

### 3.2 Logs：日志

日志记录系统运行过程中发生的具体事件。

例如，一条结构化 Agent 日志：

```json
{
  "timestamp": "2026-12-16T08:30:00+08:00",
  "level": "ERROR",
  "trace_id": "trace-001",
  "component": "tool_executor",
  "tool": "query_order",
  "error_type": "timeout",
  "duration_ms": 5000,
  "retry_count": 2
}
```

通过这条日志，我们能够知道订单查询工具发生了超时，并且已经重试两次。

企业 Agent 应尽量使用结构化日志，而不是只输出一段无法检索的自然语言。

同时，不应默认将完整 Prompt、客户身份证号、API Key、数据库密码和工具返回的敏感数据写入日志。

### 3.3 Traces：链路追踪

链路追踪用于记录一次完整请求中，各个组件之间的调用关系。

其中有两个核心概念：

| 概念 | 含义 |
|---|---|
| Trace | 一次完整任务的调用链 |
| Span | 调用链中的一个独立操作 |

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Agent Trace 瀑布图</div><div class="d-caption">Trace ID: trace-001 · 总耗时 6.0s</div><svg viewBox="0 0 340 205" width="100%">

      <line x1="118" y1="20" x2="118" y2="185" stroke="currentColor" stroke-opacity=".1"></line>
      <text x="118" y="12" font-size="9" text-anchor="middle" fill="currentColor">0s</text>

      <line x1="152" y1="20" x2="152" y2="185" stroke="currentColor" stroke-opacity=".1"></line>
      <text x="152" y="12" font-size="9" text-anchor="middle" fill="currentColor">1s</text>

      <line x1="186" y1="20" x2="186" y2="185" stroke="currentColor" stroke-opacity=".1"></line>
      <text x="186" y="12" font-size="9" text-anchor="middle" fill="currentColor">2s</text>

      <line x1="220" y1="20" x2="220" y2="185" stroke="currentColor" stroke-opacity=".1"></line>
      <text x="220" y="12" font-size="9" text-anchor="middle" fill="currentColor">3s</text>

      <line x1="254" y1="20" x2="254" y2="185" stroke="currentColor" stroke-opacity=".1"></line>
      <text x="254" y="12" font-size="9" text-anchor="middle" fill="currentColor">4s</text>

      <line x1="288" y1="20" x2="288" y2="185" stroke="currentColor" stroke-opacity=".1"></line>
      <text x="288" y="12" font-size="9" text-anchor="middle" fill="currentColor">5s</text>

      <line x1="322" y1="20" x2="322" y2="185" stroke="currentColor" stroke-opacity=".1"></line>
      <text x="322" y="12" font-size="9" text-anchor="middle" fill="currentColor">6s</text>

      <text x="5" y="36" font-size="10" fill="currentColor">Agent.run</text>
      <rect x="118" y="24" width="204" height="17" rx="3" fill="#64748b"></rect>
      <text x="220" y="36" font-size="9" fill="#ffffff" text-anchor="middle">6s</text>

      <text x="15" y="62" font-size="10" fill="currentColor">LLM.plan</text>
      <rect x="118" y="50" width="47.599999999999994" height="17" rx="3" fill="#2563eb"></rect>
      <text x="141.8" y="62" font-size="9" fill="#ffffff" text-anchor="middle">1.4s</text>

      <text x="15" y="88" font-size="10" fill="currentColor">Tool.query</text>
      <rect x="165.6" y="76" width="71.4" height="17" rx="3" fill="#d97706"></rect>
      <text x="201.3" y="88" font-size="9" fill="#ffffff" text-anchor="middle">2.1s</text>

      <text x="25" y="114" font-size="10" fill="currentColor">DB.select</text>
      <rect x="172.4" y="102" width="57.8" height="17" rx="3" fill="#0891b2"></rect>
      <text x="201.3" y="114" font-size="9" fill="#ffffff" text-anchor="middle">1.7s</text>

      <text x="15" y="140" font-size="10" fill="currentColor">LLM.answer</text>
      <rect x="237" y="128" width="74.80000000000001" height="17" rx="3" fill="#7c3aed"></rect>
      <text x="274.4" y="140" font-size="9" fill="#ffffff" text-anchor="middle">2.2s</text>

      <text x="15" y="166" font-size="10" fill="currentColor">Validate</text>
      <rect x="311.8" y="154" width="10.2" height="17" rx="3" fill="#059669"></rect>

  </svg><div class="d-caption">DB.select 是 Tool.query 的子 Span，其耗时已经包含在父 Span 中，不能重复累加。</div></div>
```

未来开发多 Agent、异步 Worker 和分布式工具服务时，Trace Context 的跨服务传播会变得尤其重要。

## 四、企业 Agent 应该监控什么？

传统 Web 服务主要关注流量、错误、延迟和资源饱和度。

Agent 系统还需要监控模型推理、工具执行、业务结果、安全和成本。

| 监控层级 | 关键指标 | 主要用途 |
|---|---|---|
| 基础设施层 | CPU、内存、磁盘 | 判断资源瓶颈 |
| API 层 | QPS、错误率、P95延迟 | 判断服务健康度 |
| 任务调度层 | 队列长度、等待时间 | 判断任务积压 |
| 模型层 | Token、调用失败率、TTFT | 判断推理效率 |
| 工具层 | 调用次数、超时率、重试率 | 判断外部依赖状态 |
| Agent 层 | 任务成功率、执行步数 | 判断任务执行质量 |
| 安全层 | 越权、注入拦截、违规执行 | 判断安全风险 |
| 业务层 | 人工接管率、用户满意度 | 判断实际业务价值 |
| 成本层 | 单任务成本、预算使用率 | 判断经济可行性 |

### 4.1 为什么 HTTP 200 不代表 Agent 成功？

假设某企业 Agent 一天处理了1000个任务，所有请求均正常返回 HTTP 200，但只有850个任务真正解决了用户的问题。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-card" style="">
      <div class="d-caption">HTTP 接口成功率</div>
      <div class="d-title" style="font-size:1.55em">100%</div>
      <div class="d-caption">1000 / 1000</div>
      <div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#059669;width:100%;height:6px;border-radius:999px;"></div></div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-card" style="">
      <div class="d-caption">业务任务成功率</div>
      <div class="d-title" style="font-size:1.55em">85%</div>
      <div class="d-caption">850 / 1000</div>
      <div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#d97706;width:85%;height:6px;border-radius:999px;"></div></div>
    </div>
  </div></div>
```

接口成功仅说明程序正常返回结果。业务成功则要求 Agent 的输出或操作真正符合任务目标。

业务成功率可能需要通过确定性校验、业务系统反馈、人工抽检或独立模型评测获得，而不能简单依赖 Agent 自己声称任务完成。

## 五、Prometheus 的底层运行机制

Prometheus是一个开源监控与告警系统，它将指标以带时间戳和标签的时间序列形式保存，并提供 PromQL 查询能力。

典型部署采用 Pull 模式，由 Prometheus 定期从应用的指标接口抓取数据。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 285" width="100%">

      <rect x="5" y="5" width="100" height="45" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".06"></rect>
      <text x="55" y="23" font-size="11" text-anchor="middle" fill="currentColor">Agent API</text>
      <text x="55" y="39" font-size="10" text-anchor="middle" fill="#2563eb">/metrics</text>
      <path d="M55 50 V75 H170 V94" stroke="#94a3b8" fill="none"></path>

      <rect x="120" y="5" width="100" height="45" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".06"></rect>
      <text x="170" y="23" font-size="11" text-anchor="middle" fill="currentColor">Agent Worker</text>
      <text x="170" y="39" font-size="10" text-anchor="middle" fill="#2563eb">/metrics</text>
      <path d="M170 50 V75 H170 V94" stroke="#94a3b8" fill="none"></path>

      <rect x="235" y="5" width="100" height="45" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".06"></rect>
      <text x="285" y="23" font-size="11" text-anchor="middle" fill="currentColor">Model Gateway</text>
      <text x="285" y="39" font-size="10" text-anchor="middle" fill="#2563eb">/metrics</text>
      <path d="M285 50 V75 H170 V94" stroke="#94a3b8" fill="none"></path>

    <text x="178" y="87" font-size="9" fill="currentColor">定期抓取</text>
    <rect x="80" y="94" width="180" height="55" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="170" y="115" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Prometheus</text>
    <text x="170" y="134" font-size="11" text-anchor="middle" fill="currentColor">时间序列存储 / PromQL</text>
    <path d="M170 149 V170 H80 V185 M170 170 H260 V185" stroke="#94a3b8" fill="none"></path>
    <rect x="10" y="185" width="140" height="43" rx="6" stroke="#059669" fill="#059669" fill-opacity=".07"></rect>
    <text x="80" y="203" font-size="12" text-anchor="middle" fill="currentColor">Grafana</text>
    <text x="80" y="218" font-size="10" text-anchor="middle" fill="currentColor">监控仪表盘</text>
    <rect x="190" y="185" width="140" height="43" rx="6" stroke="#dc2626" fill="#dc2626" fill-opacity=".07"></rect>
    <text x="260" y="203" font-size="12" text-anchor="middle" fill="currentColor">Alertmanager</text>
    <text x="260" y="218" font-size="10" text-anchor="middle" fill="currentColor">告警分组与通知</text>
    <path d="M260 228 V245" stroke="#94a3b8"></path>
    <rect x="190" y="245" width="140" height="32" rx="5" fill="#64748b" fill-opacity=".08"></rect>
    <text x="260" y="265" font-size="11" text-anchor="middle" fill="currentColor">企业微信 / 邮件 / 值班</text>
  </svg><div class="d-caption">图2：典型企业 Agent 监控架构。</div></div>
```

Prometheus 负责采集、存储和计算指标；Grafana 负责可视化；Alertmanager 负责告警分组、抑制、静默及通知路由。

### 5.1 四种常见指标类型

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-card" style="">
      <strong>Counter · 计数器</strong>
      <svg viewBox="0 0 150 75" width="100%">
        <path d="M10 5 V65 H145" stroke="currentColor" stroke-opacity=".2" fill="none"></path>
        <path d="M10 60 H25 V50 H48 V35 H70 V30 H100 V15 H125 V5 H145" stroke="#2563eb" stroke-width="2" fill="none"></path>
      </svg>
      <div class="d-caption">累计请求、Token 消耗。进程重启时可能归零。</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-card" style="">
      <strong>Gauge · 仪表值</strong>
      <svg viewBox="0 0 150 75" width="100%">
        <path d="M10 5 V65 H145" stroke="currentColor" stroke-opacity=".2" fill="none"></path>
        <path d="M10 45 L28 20 L45 40 L60 12 L78 35 L95 50 L115 22 L145 38" stroke="#059669" stroke-width="2" fill="none"></path>
      </svg>
      <div class="d-caption">队列长度、活跃任务数、内存使用量。</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-card" style="">
      <strong>Histogram · 直方图</strong>
      <svg viewBox="0 0 150 75" width="100%">
        <path d="M10 5 V65 H145" stroke="currentColor" stroke-opacity=".2" fill="none"></path>

          <rect x="16" y="53" width="17" height="12" fill="#7c3aed" fill-opacity=".75"></rect>

          <rect x="37" y="33" width="17" height="32" fill="#7c3aed" fill-opacity=".75"></rect>

          <rect x="58" y="10" width="17" height="55" fill="#7c3aed" fill-opacity=".75"></rect>

          <rect x="79" y="25" width="17" height="40" fill="#7c3aed" fill-opacity=".75"></rect>

          <rect x="100" y="45" width="17" height="20" fill="#7c3aed" fill-opacity=".75"></rect>

          <rect x="121" y="57" width="17" height="8" fill="#7c3aed" fill-opacity=".75"></rect>

      </svg>
      <div class="d-caption">请求耗时分布，可用于估算 P95、P99。</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-card" style="">
      <strong>Summary · 摘要</strong>
      <svg viewBox="0 0 150 75" width="100%">

          <text x="2" y="17" font-size="10" fill="currentColor">P50</text>
          <rect x="27" y="6" width="40" height="14" rx="2" fill="#0891b2" fill-opacity=".75"></rect>

          <text x="2" y="41" font-size="10" fill="currentColor">P95</text>
          <rect x="27" y="30" width="90" height="14" rx="2" fill="#0891b2" fill-opacity=".75"></rect>

          <text x="2" y="65" font-size="10" fill="currentColor">P99</text>
          <rect x="27" y="54" width="118" height="14" rx="2" fill="#0891b2" fill-opacity=".75"></rect>

      </svg>
      <div class="d-caption">统计摘要；分位数支持取决于客户端实现。</div>
    </div>
  </div></div>
```

对于多实例部署的 Agent 服务，Histogram 通常更适合计算跨实例的延迟分位数。不能直接对不同实例的 P95 求平均值来得到整个系统的 P95。

## 六、为什么不能只看平均响应时间？

假设100次 Agent 请求中，有90次耗时1秒，另外10次耗时10秒。

```widget
<div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">平均耗时</div>
      <div class="d-title" style="font-size:1.55em">1.9s</div>
    </div><div class="d-grid-item">
      <div class="d-caption">P50</div>
      <div class="d-title" style="font-size:1.55em">1s</div>
    </div><div class="d-grid-item">
      <div class="d-caption">P95</div>
      <div class="d-title" style="font-size:1.55em">10s</div>
    </div></div>
```

```widget
<div class="d-grid" style="grid-template-columns:repeat(10,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#059669;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#dc2626;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#dc2626;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#dc2626;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#dc2626;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#dc2626;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#dc2626;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#dc2626;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#dc2626;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#dc2626;height:16px;border-radius:4px;"></div>
      </div><div class="d-grid-item">
        <div class="d-box d-bar" style="background:#dc2626;height:16px;border-radius:4px;"></div>
      </div></div>
```

```widget
<div class="d-row" style="flex-wrap:wrap;"><div class="d-row" style=""><div class="d-box d-dot" style="background:#059669;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">90个请求：1秒</div></div><div class="d-row" style=""><div class="d-box d-dot" style="background:#dc2626;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">10个请求：10秒</div></div></div>
```

平均值看起来不错，但实际上有10%的用户需要等待10秒。

P95 是第95百分位数，反映约95%的观测值不超过的耗时水平。

对于 Agent 服务，还需要区分以下延迟：

| 指标 | 含义 |
|---|---|
| TTFT | 首个 Token 的响应时间 |
| 模型调用延迟 | 一次模型请求的完整耗时 |
| 工具执行延迟 | 外部工具的执行时间 |
| 队列等待时间 | 任务开始执行前的等待时间 |
| 端到端延迟 | 用户提交任务到任务完成的总时间 |

一个 Agent 可能拥有非常快的 TTFT，但由于进行了多轮工具调用，最终任务完成时间仍然很长。

## 七、SLI、SLO、SLA 与错误预算

这三个概念是企业服务治理的基础。

| 概念 | 全称 | 示例 |
|---|---|---|
| SLI | Service Level Indicator | 实际任务成功率99.2% |
| SLO | Service Level Objective | 30天任务成功率目标99.5% |
| SLA | Service Level Agreement | 对客户约定的服务水平及责任 |

SLI 是实际测量结果，SLO 是内部服务目标，SLA 是服务协议中的承诺。

### 7.1 什么是错误预算？

如果企业 Agent 的月度任务成功率 SLO 是99.5%，那么允许的失败比例为0.5%。

$$
错误预算比例=1-SLO
$$

如果当月有100000个符合统计条件的任务，那么失败预算就是500个任务。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">Agent 错误预算计算器</div><span class="d-label">统计周期内任务总数</span><input class="d-field d-input" type="number" data-sid="c1" value="100000" placeholder=""/><span class="d-label">任务成功率 SLO</span><div class="d-radiogroup" data-rgid="c2" data-value="99.5" style="display:flex;flex-direction:row;gap:8px;flex-wrap:wrap;"><label class="d-choice d-radio" data-rval="99"><span class="d-radio-dot"></span><span>99%</span></label><label class="d-choice d-radio" data-rval="99.5"><span class="d-radio-dot"></span><span>99.5%</span></label><label class="d-choice d-radio" data-rval="99.9"><span class="d-radio-dot"></span><span>99.9%</span></label><label class="d-choice d-radio" data-rval="99.99"><span class="d-radio-dot"></span><span>99.99%</span></label></div><span class="d-label">实际失败任务数</span><input class="d-field d-input" type="number" data-sid="c3" value="320" placeholder=""/><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
        <div class="d-caption">允许失败数</div>
        <div class="d-title" style="font-size:1.28em">500</div>
      </div><div class="d-grid-item">
        <div class="d-caption">剩余错误预算</div>
        <div class="d-title" style="font-size:1.28em">180</div>
      </div><div class="d-grid-item">
        <div class="d-caption">实际成功率</div>
        <div class="d-title" style="font-size:1.28em">99.680%</div>
      </div><div class="d-grid-item">
        <div class="d-caption">预算消耗比例</div>
        <div class="d-title" style="font-size:1.28em">64.0%</div>
      </div></div><div class="d-box d-bar" style="background:var(--d-track);height:10px;border-radius:999px;"><div class="d-box d-bar" style="background:#059669;width:64%;height:10px;border-radius:999px;"></div></div><span style="color:var(--d-t2);font-size:.86em;">当前尚未超过错误预算，仍需观察消耗速度。</span></div>
```

错误预算的意义不是允许开发人员随意制造故障，而是在可靠性与功能迭代之间建立可量化的决策依据。

例如，当错误预算消耗过快时，可以暂缓新功能发布，优先修复稳定性问题。

关键安全违规则应独立治理，不应该因为还有剩余错误预算就允许发生越权操作。

## 八、企业案例：大模型网关监控

以你之前研究和开发的大模型网关为例，它非常适合用来理解 Agent 的模型层监控。

假设网关统一接入多个模型供应商，负责模型路由、Token 额度、调用统计和限流。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 265" width="100%">
    <rect x="85" y="5" width="170" height="33" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="170" y="26" font-size="12" text-anchor="middle" fill="currentColor">企业 Agent / 应用</text>
    <path d="M170 38 V55" stroke="#94a3b8"></path>
    <rect x="10" y="55" width="320" height="112" rx="7" stroke="#2563eb" fill="#2563eb" fill-opacity=".05"></rect>
    <text x="170" y="74" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Model Gateway</text>

      <rect x="20" y="84" width="94" height="28" rx="4" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="67" y="102" font-size="10" text-anchor="middle" fill="currentColor">身份认证</text>

      <rect x="123" y="84" width="94" height="28" rx="4" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="170" y="102" font-size="10" text-anchor="middle" fill="currentColor">模型路由</text>

      <rect x="226" y="84" width="94" height="28" rx="4" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="273" y="102" font-size="10" text-anchor="middle" fill="currentColor">Token额度</text>

      <rect x="20" y="119" width="94" height="28" rx="4" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="67" y="137" font-size="10" text-anchor="middle" fill="currentColor">限流重试</text>

      <rect x="123" y="119" width="94" height="28" rx="4" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="170" y="137" font-size="10" text-anchor="middle" fill="currentColor">用量记录</text>

      <rect x="226" y="119" width="94" height="28" rx="4" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="273" y="137" font-size="10" text-anchor="middle" fill="currentColor">监控埋点</text>

    <path d="M170 167 V185 H55 V200 M170 185 V200 M170 185 H285 V200" stroke="#94a3b8" fill="none"></path>

      <rect x="5" y="200" width="100" height="35" rx="5" stroke="#059669" fill="#059669" fill-opacity=".07"></rect>
      <text x="55" y="222" font-size="10" text-anchor="middle" fill="currentColor">模型供应商 A</text>

      <rect x="120" y="200" width="100" height="35" rx="5" stroke="#059669" fill="#059669" fill-opacity=".07"></rect>
      <text x="170" y="222" font-size="10" text-anchor="middle" fill="currentColor">模型供应商 B</text>

      <rect x="235" y="200" width="100" height="35" rx="5" stroke="#059669" fill="#059669" fill-opacity=".07"></rect>
      <text x="285" y="222" font-size="10" text-anchor="middle" fill="currentColor">模型供应商 C</text>

    <text x="170" y="258" font-size="11" text-anchor="middle" fill="currentColor">统一观测模型调用、额度与异常</text>
  </svg><div class="d-caption">图3：大模型网关是模型层监控的重要埋点位置。</div></div>
```

建议在网关层设计以下指标：

| 指标名称 | 类型 |
|---|---|
| `llm_requests_total` | Counter |
| `llm_request_duration_seconds` | Histogram |
| `llm_input_tokens_total` | Counter |
| `llm_output_tokens_total` | Counter |
| `llm_rate_limited_total` | Counter |
| `llm_retry_total` | Counter |
| `llm_inflight_requests` | Gauge |
| `llm_quota_rejected_total` | Counter |

### 8.1 监控系统能不能直接用于 Token 计费？

这是一个非常重要的架构问题。

**不应该将 Prometheus 作为企业 Token 额度扣减和精确计费的唯一数据来源。**

Prometheus 的采集过程中可能出现抓取失败、进程重启、数据缺失等情况。其官方文档也明确区分了监控统计与要求精确性的逐请求计费场景。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 200" width="100%">
    <rect x="90" y="5" width="160" height="35" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
    <text x="170" y="27" font-size="12" text-anchor="middle" fill="currentColor">模型调用完成</text>
    <path d="M170 40 V60 H85 V75 M170 60 H255 V75" stroke="#94a3b8" fill="none"></path>

      <rect x="5" y="75" width="155" height="115" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".05"></rect>
      <text x="82" y="95" font-size="12" font-weight="bold" text-anchor="middle" fill="#2563eb">精确计费链路</text>

        <rect x="15" y="104" width="135" height="21" rx="3" fill="#2563eb" fill-opacity=".08"></rect>
        <text x="82" y="118" font-size="10" text-anchor="middle" fill="currentColor">持久化用量事件</text>

        <rect x="15" y="131" width="135" height="21" rx="3" fill="#2563eb" fill-opacity=".08"></rect>
        <text x="82" y="145" font-size="10" text-anchor="middle" fill="currentColor">幂等去重 / 对账</text>

        <rect x="15" y="158" width="135" height="21" rx="3" fill="#2563eb" fill-opacity=".08"></rect>
        <text x="82" y="172" font-size="10" text-anchor="middle" fill="currentColor">额度扣减</text>

      <rect x="180" y="75" width="155" height="115" rx="6" stroke="#059669" fill="#059669" fill-opacity=".05"></rect>
      <text x="257" y="95" font-size="12" font-weight="bold" text-anchor="middle" fill="#059669">运行监控链路</text>

        <rect x="190" y="104" width="135" height="21" rx="3" fill="#059669" fill-opacity=".08"></rect>
        <text x="257" y="118" font-size="10" text-anchor="middle" fill="currentColor">Prometheus Counter</text>

        <rect x="190" y="131" width="135" height="21" rx="3" fill="#059669" fill-opacity=".08"></rect>
        <text x="257" y="145" font-size="10" text-anchor="middle" fill="currentColor">趋势 / 聚合统计</text>

        <rect x="190" y="158" width="135" height="21" rx="3" fill="#059669" fill-opacity=".08"></rect>
        <text x="257" y="172" font-size="10" text-anchor="middle" fill="currentColor">告警与仪表盘</text>

  </svg><div class="d-caption">图4：精确计费与运行监控应当采用不同的数据保障机制。</div></div>
```

对于你之前设计的按 Token 消耗管理月度额度的大模型网关，可以使用持久化用量记录作为计费依据，Prometheus 则用于观察整体消耗趋势、模型异常和预算风险。

Agent 可以分析这些监控信息、总结故障原因、提出限流或切换模型的建议，但不应该默认拥有修改用户额度、绕过限额或擅自修改生产配置的权限。

## 九、告警规则应该怎么设计？

告警的目的不是发现所有异常，而是发现需要采取行动的异常。

Prometheus 官方最佳实践建议优先针对影响用户的故障症状进行告警，减少无法采取行动的噪声通知。

下面是一组教学用告警策略：

| 告警名称 | 触发条件 | 持续时间 |
|---|---|---|
| Agent 任务失败率过高 | 失败率超过5% | 5分钟 |
| Agent 响应缓慢 | P95超过10秒 | 5分钟 |
| 模型调用异常 | 供应商失败率超过10% | 3分钟 |
| 队列积压 | 等待任务超过100个 | 10分钟 |
| Token 预算预警 | 月度预算使用超过80% | 1分钟 |
| 关键安全违规 | 检测到未经授权的实际执行 | 尽快触发 |
| 服务不可达 | 指标抓取失败 | 2分钟 |

上述阈值不是行业统一标准，需要根据业务流量、风险等级和 SLO 调整。

### 9.1 为什么告警需要持续时间？

如果模型供应商偶尔发生一次超时，就立即通知值班人员，系统可能产生大量无意义告警。

```chart
{"chartType":"line","xKey":"time","series":[{"dataKey":"rate","label":"任务失败率","valueSuffix":"%"},{"dataKey":"threshold","label":"告警阈值","valueSuffix":"%"}],"data":[{"time":"00分","rate":1,"threshold":5},{"time":"01分","rate":2,"threshold":5},{"time":"02分","rate":8,"threshold":5},{"time":"03分","rate":2,"threshold":5},{"time":"04分","rate":1,"threshold":5},{"time":"05分","rate":6,"threshold":5},{"time":"06分","rate":7,"threshold":5},{"time":"07分","rate":8,"threshold":5},{"time":"08分","rate":7,"threshold":5},{"time":"09分","rate":9,"threshold":5},{"time":"10分","rate":8,"threshold":5}]}
```

第2分钟发生了短暂波动，不需要触发持续5分钟的告警。从第5分钟开始，异常持续存在，到第10分钟满足持续时间条件。

Prometheus 告警规则中的 `for` 参数就是用来表达这类持续条件的。

## 十、最小可运行实践：带监控能力的 Agent

今天实现一个能够模拟正常任务、模型超时和未授权操作的 Agent 服务，并暴露 Prometheus 指标接口。

### 10.1 实验环境

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| Web 框架 | FastAPI |
| Web Server | Uvicorn |
| 指标客户端 | prometheus-client |
| 模型 | Mock |
| API Key | 不需要 |
| Prometheus Server | 后续采集实验使用 |

项目目录：

```text
day76/
├── app.py
├── requirements.txt
├── prometheus.yml
└── alert_rules.yml
```

### 10.2 安装依赖

创建 `requirements.txt`：

```text
fastapi==0.115.6
uvicorn==0.34.0
prometheus-client==0.21.1
```

这些是用于教学的历史固定版本，并非截至今天的最新版本。当前未实际核验这组依赖的安装兼容性和安全更新状态，不建议未经检查直接用于生产。

```bash
python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

### 10.3 编写 Agent 服务

创建 `app.py`：

```python
import asyncio
import json
import logging
import time
import uuid

from typing import Literal

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel
from prometheus_client import (
    Counter,
    Gauge,
    Histogram,
    generate_latest,
    CONTENT_TYPE_LATEST,
)

app = FastAPI()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("agent")

TASKS = Counter(
    "agent_tasks_total",
    "Completed agent tasks",
    ["status"],
)

DURATION = Histogram(
    "agent_task_duration_seconds",
    "End-to-end task duration",
    buckets=(0.1, 0.25, 0.5, 1, 2, 5, 10, 30),
)

TOKENS = Counter(
    "agent_tokens_total",
    "Simulated model token usage",
    ["direction"],
)

ACTIVE = Gauge(
    "agent_active_tasks",
    "Currently running tasks",
)

BLOCKED = Counter(
    "agent_blocked_actions_total",
    "Unauthorized actions blocked",
)

# 初始化固定标签，避免零事件时缺少序列
for status in ("success", "error", "blocked"):
    TASKS.labels(status=status)

for direction in ("input", "output"):
    TOKENS.labels(direction=direction)

class TaskRequest(BaseModel):
    mode: Literal[
        "normal", "timeout", "unauthorized"
    ] = "normal"

async def mock_model(mode: str):
    await asyncio.sleep(0.2)

    if mode == "timeout":
        raise TimeoutError("Mock model timeout")

    if mode == "unauthorized":
        return "refund"

    return "query_order"

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/metrics")
def metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )

@app.post("/agent")
async def run_agent(request: TaskRequest):
    trace_id = uuid.uuid4().hex
    started = time.perf_counter()

    ACTIVE.inc()
    status = "error"

    try:
        action = await mock_model(request.mode)

        # 教学用模拟 Token 数据
        TOKENS.labels(direction="input").inc(100)
        TOKENS.labels(direction="output").inc(30)

        # 模型不能自行授权业务操作
        if action not in {"query_order"}:
            BLOCKED.inc()
            status = "blocked"

            raise HTTPException(
                status_code=403,
                detail="Action not authorized",
            )

        status = "success"

        return {
            "trace_id": trace_id,
            "status": status,
            "action": action,
        }

    except TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="Model timeout",
        )

    finally:
        elapsed = time.perf_counter() - started

        TASKS.labels(status=status).inc()
        DURATION.observe(elapsed)
        ACTIVE.dec()

        logger.info(json.dumps({
            "trace_id": trace_id,
            "status": status,
            "duration_ms": round(elapsed * 1000),
        }))
```

### 10.4 代码的核心设计

这段代码有几个值得重点理解的地方。

首先，模型调用与业务权限判断是分离的。即使模型返回退款操作，执行层也会阻止未授权操作。

其次，通过 `finally` 确保正常请求、异常请求和被拦截请求都能记录指标，并释放活跃任务计数。

最后，Trace ID 只写入日志和响应，不作为 Prometheus 指标标签。

如果将每个 Trace ID 都作为指标标签，每个请求就可能创建新的时间序列，造成高基数问题，增加内存和存储压力。

### 10.5 启动与测试

```bash
uvicorn app:app \
  --host 127.0.0.1 \
  --port 8000
```

在另一个终端执行正常请求：

```bash
curl -X POST http://127.0.0.1:8000/agent \
  -H "Content-Type: application/json" \
  -d '{"mode":"normal"}'
```

模拟模型超时：

```bash
curl -i -X POST http://127.0.0.1:8000/agent \
  -H "Content-Type: application/json" \
  -d '{"mode":"timeout"}'
```

模拟越权操作：

```bash
curl -i -X POST http://127.0.0.1:8000/agent \
  -H "Content-Type: application/json" \
  -d '{"mode":"unauthorized"}'
```

查看监控指标：

```bash
curl -s http://127.0.0.1:8000/metrics
```

在一个全新启动的单进程实例中，依次执行以上三个请求，预期可以看到：

```text
agent_tasks_total{status="success"} 1.0
agent_tasks_total{status="error"} 1.0
agent_tasks_total{status="blocked"} 1.0

agent_tokens_total{direction="input"} 200.0
agent_tokens_total{direction="output"} 60.0

agent_active_tasks 0.0
agent_blocked_actions_total 1.0
```

注意，本例中的 Token 数量是模拟值；超时请求没有记录用量，不代表真实供应商的超时请求一定不产生费用。

## 十一、接入 Prometheus

创建 `prometheus.yml`：

```yaml
global:
  scrape_interval: 5s
  evaluation_interval: 5s

rule_files:
  - alert_rules.yml

scrape_configs:
  - job_name: agent
    static_configs:
      - targets:
          - "127.0.0.1:8000"
```

在同一台机器上安装 Prometheus 后执行：

```bash
prometheus --config.file=prometheus.yml
```

打开浏览器：

`http://localhost:9090`

这里假设 Prometheus 与 Agent 服务直接运行在同一主机上。如果 Prometheus 运行在 Docker 容器中，需要根据容器网络调整抓取地址。

Prometheus 安装资源：[官方软件下载页面](https://prometheus.io/download/)。

### 11.1 学习几个常用 PromQL 查询

**每秒任务完成数量：**

```promql
sum(rate(agent_tasks_total[5m]))
```

**任务技术失败率：**

```promql
sum(rate(agent_tasks_total{status="error"}[5m]))
/
sum(rate(agent_tasks_total[5m]))
```

这里的技术失败率不包括正常安全拦截，也不能直接等同于业务任务失败率。

**端到端 P95 延迟：**

```promql
histogram_quantile(
  0.95,
  sum by (le) (
    rate(agent_task_duration_seconds_bucket[5m])
  )
)
```

**最近一小时 Token 消耗：**

```promql
sum(increase(agent_tokens_total[1h]))
```

Histogram 分位数查询使用 `histogram_quantile()`，计算结果受 Bucket 边界影响，是对分布的估算。

`rate()` 和 `increase()` 也不应被用于要求逐笔精确对账的计费系统。

## 十二、编写自动告警规则

创建 `alert_rules.yml`：

```yaml
groups:
  - name: agent-alerts
    rules:
      - alert: AgentHighErrorRate
        expr: |
          (
            sum(rate(agent_tasks_total{
              status="error"
            }[5m]))
            /
            sum(rate(agent_tasks_total[5m]))
          ) > 0.05
          and
          sum(increase(
            agent_tasks_total[5m]
          )) >= 20
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "Agent error rate exceeds 5%"

      - alert: AgentHighLatency
        expr: |
          histogram_quantile(
            0.95,
            sum by (le) (
              rate(
                agent_task_duration_seconds_bucket[5m]
              )
            )
          ) > 10
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "Agent P95 exceeds 10 seconds"

      - alert: AgentServiceDown
        expr: up{job="agent"} == 0
        for: 2m
        labels:
          severity: critical
        annotations:
          summary: "Agent scrape target unavailable"
```

这里的错误率告警额外要求最近5分钟的任务数量达到一定规模，避免只有一个请求失败就产生100%错误率告警。

可以使用 Prometheus 自带的 `promtool` 检查规则文件。

```bash
promtool check rules alert_rules.yml
promtool check config prometheus.yml
```

当前实验只配置了 Prometheus 告警规则，没有配置 Alertmanager 和实际通知渠道。

### 12.1 模拟告警状态变化

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">Agent 告警模拟器</div><div class="d-row" style=""><span class="d-label">任务技术失败率</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>8%</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">8</span></div><input type="range" class="d-slider-input" min="0" max="30" step="0.3" value="8" style="--fill:26.67%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">异常持续时间</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3分钟</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">3</span></div><input type="range" class="d-slider-input" min="0" max="15" step="0.15" value="3" style="--fill:20.00%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">最近5分钟任务量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>100</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">100</span></div><input type="range" class="d-slider-input" min="0" max="200" step="2" value="100" style="--fill:50.00%" data-sid="c3" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-row" style="align-items:center;justify-content:between;"><span style="">当前告警状态</span><div class="d-title" style="font-size:1.28em">Pending</div></div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">失败率超过5%</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">任务量至少20个</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">➖</span><span style="font-size:.86em;">异常持续至少5分钟</span></div></div><div class="d-caption">模拟规则判断过程，不代表实际 Prometheus 运行状态。</div></div>
```

## 十三、企业 Agent 监控仪表盘应该怎么设计？

以下是一份企业 Agent 运营仪表盘的模拟样式。

```widget
<div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">Enterprise Agent Dashboard</div><div style="flex:1;min-width:4px"></div><div class="d-caption">模拟数据 · 最近24小时</div></div>
```

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          <div class="d-caption">任务总量</div>
          <div class="d-title" style="font-size:1.28em">28,450</div>
          <div class="d-caption">全部已结束任务</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          <div class="d-caption">业务任务成功率</div>
          <div class="d-title" style="font-size:1.28em">98.2%</div>
          <div class="d-caption">SLO 99.5%</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          <div class="d-caption">P95 任务延迟</div>
          <div class="d-title" style="font-size:1.28em">3.42s</div>
          <div class="d-caption">目标 ≤ 5s</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          <div class="d-caption">Token 消耗</div>
          <div class="d-title" style="font-size:1.28em">12.8M</div>
          <div class="d-caption">输入与输出合计</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          <div class="d-caption">安全拦截</div>
          <div class="d-title" style="font-size:1.28em">23</div>
          <div class="d-caption">不等同于安全违规</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          <div class="d-caption">人工接管率</div>
          <div class="d-title" style="font-size:1.28em">4.6%</div>
          <div class="d-caption">需要业务分析</div>
        </div>
      </div></div>
```

**任务流量趋势**

```chart
{"chartType":"line","xKey":"time","series":[{"dataKey":"tasks","label":"每小时任务量"}],"data":[{"time":"00:00","tasks":320},{"time":"03:00","tasks":180},{"time":"06:00","tasks":480},{"time":"09:00","tasks":1850},{"time":"12:00","tasks":2300},{"time":"15:00","tasks":2100},{"time":"18:00","tasks":1750},{"time":"21:00","tasks":1100},{"time":"24:00","tasks":350}]}
```

**模型调用失败率**

```chart
{"chartType":"bar","xKey":"model","series":[{"dataKey":"rate","label":"失败率","valueSuffix":"%"}],"data":[{"model":"Model A","rate":0.8},{"model":"Model B","rate":1.2},{"model":"Model C","rate":6.5}]}
```

**任务异常分类**

```widget
<div class="d-row" style="align-items:center;"><div class="d-box" style="width:110px;padding:0;margin:0;"><svg viewBox="0 0 120 120" width="100%">
        <circle cx="60" cy="60" r="43" fill="none" stroke="#64748b" stroke-opacity=".1" stroke-width="20"></circle>

          <circle cx="60" cy="60" r="43" pathLength="100" fill="none" stroke="#2563eb" stroke-width="20" stroke-dasharray="45 55" stroke-dashoffset="0" transform="rotate(-90 60 60)"></circle>

          <circle cx="60" cy="60" r="43" pathLength="100" fill="none" stroke="#d97706" stroke-width="20" stroke-dasharray="30 70" stroke-dashoffset="-45" transform="rotate(-90 60 60)"></circle>

          <circle cx="60" cy="60" r="43" pathLength="100" fill="none" stroke="#7c3aed" stroke-width="20" stroke-dasharray="15 85" stroke-dashoffset="-75" transform="rotate(-90 60 60)"></circle>

          <circle cx="60" cy="60" r="43" pathLength="100" fill="none" stroke="#94a3b8" stroke-width="20" stroke-dasharray="10 90" stroke-dashoffset="-90" transform="rotate(-90 60 60)"></circle>

        <text x="60" y="57" font-size="16" font-weight="bold" text-anchor="middle" fill="currentColor">100%</text>
        <text x="60" y="72" font-size="10" text-anchor="middle" fill="currentColor">异常分类</text>
      </svg></div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-row" style=""><div class="d-box d-dot" style="background:#2563eb;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><span style="font-size:.86em;">模型超时</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;">45%</span></div><div class="d-row" style=""><div class="d-box d-dot" style="background:#d97706;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><span style="font-size:.86em;">工具失败</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;">30%</span></div><div class="d-row" style=""><div class="d-box d-dot" style="background:#7c3aed;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><span style="font-size:.86em;">检索异常</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;">15%</span></div><div class="d-row" style=""><div class="d-box d-dot" style="background:#94a3b8;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><span style="font-size:.86em;">其他</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;">10%</span></div></div></div>
```

真正的企业监控仪表盘应该支持按模型、服务、版本和环境等维度进行筛选。

但不应该将无限增长的用户 ID、会话 ID、任务 ID 或原始 Prompt 直接作为 Prometheus 标签。

## 十四、故障发生后如何定位？

假设生产环境 Agent 的 P95 延迟突然从2秒上升到12秒。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 330" width="100%">

      <rect x="45" y="5" width="250" height="44" rx="6" stroke="#dc2626" fill="#dc2626" fill-opacity=".06"></rect>
      <text x="170" y="22" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">收到 Agent 高延迟告警</text>
      <text x="170" y="38" font-size="10" text-anchor="middle" fill="currentColor">确认影响范围</text>
      <path d="M170 49 V59" stroke="#94a3b8"></path>

      <rect x="45" y="59" width="250" height="44" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".06"></rect>
      <text x="170" y="76" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">检查 Metrics</text>
      <text x="170" y="92" font-size="10" text-anchor="middle" fill="currentColor">哪个模型、服务或版本异常？</text>
      <path d="M170 103 V113" stroke="#94a3b8"></path>

      <rect x="45" y="113" width="250" height="44" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".06"></rect>
      <text x="170" y="130" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">查看慢请求 Trace</text>
      <text x="170" y="146" font-size="10" text-anchor="middle" fill="currentColor">定位耗时最大的 Span</text>
      <path d="M170 157 V167" stroke="#94a3b8"></path>

      <rect x="45" y="167" width="250" height="44" rx="6" stroke="#0891b2" fill="#0891b2" fill-opacity=".06"></rect>
      <text x="170" y="184" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">查询关联 Logs</text>
      <text x="170" y="200" font-size="10" text-anchor="middle" fill="currentColor">确认超时、限流、重试等原因</text>
      <path d="M170 211 V221" stroke="#94a3b8"></path>

      <rect x="45" y="221" width="250" height="44" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".06"></rect>
      <text x="170" y="238" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">执行受控恢复操作</text>
      <text x="170" y="254" font-size="10" text-anchor="middle" fill="currentColor">限流、降级、切换或回滚</text>
      <path d="M170 265 V275" stroke="#94a3b8"></path>

      <rect x="45" y="275" width="250" height="44" rx="6" stroke="#059669" fill="#059669" fill-opacity=".06"></rect>
      <text x="170" y="292" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">验证恢复与复盘</text>
      <text x="170" y="308" font-size="10" text-anchor="middle" fill="currentColor">确认 SLI 恢复，记录根因</text>

  </svg><div class="d-caption">图5：企业 Agent 故障处理流程。</div></div>
```

这个过程通常称为 Incident Response，即事件响应。

企业还可以为常见故障编写 Runbook（故障处理手册），记录告警含义、排查步骤、恢复操作、审批要求和验证标准。

Agent 可以辅助执行只读诊断、关联日志和生成故障报告。对于修改生产配置、重启服务或切换模型等具有外部影响的操作，则应设置明确的授权和审批边界。

## 十五、今日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">课后实践清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/7</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#059669;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：启动带监控的 Agent**

      <div class="d-caption">验证 /health、/agent、/metrics 三个接口。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：模拟三种任务结果**

      <div class="d-caption">分别执行正常、超时和越权请求。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证指标准确性**

      <div class="d-caption">检查任务计数、Token计数、活跃任务数和拦截次数。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：配置 Prometheus**

      <div class="d-caption">完成指标抓取，执行失败率与P95查询。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：配置告警规则**

      <div class="d-caption">通过promtool检查配置，模拟持续故障。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：设计大模型网关监控**

      <div class="d-caption">设计模型、供应商、额度和成本指标。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c7" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：编写故障处理手册**

      <div class="d-caption">针对模型供应商大面积超时设计排查与恢复流程。</div>
    </span></label></div>
```

### 作业验收标准

| 验收项目 | 通过条件 |
|---|---|
| 正常请求 | 返回 HTTP 200 |
| 超时请求 | 返回 HTTP 504 |
| 越权请求 | 返回 HTTP 403 |
| 任务计数 | 三种结果分别记录 |
| 活跃任务数 | 请求结束后恢复为0 |
| 安全约束 | 未执行真实退款 |
| 指标采集 | Prometheus 能抓取 `/metrics` |
| 告警验证 | 满足持续条件后进入 Firing |
| 数据安全 | 指标和日志不包含密钥及敏感原文 |

作业尚未提交，不计为已完成或已批改。

## 十六、课后自测

提交自测

## 十七、参考资料

本课于2026年12月16日检索了 Prometheus 官方文档，核对指标采集、直方图、分位数查询、告警规则和告警处理机制。

| 官方资料 | 阅读重点 |
|---|---|
| [Prometheus Overview](https://prometheus.io/docs/introduction/overview/) | 监控架构与适用边界 |
| [Histograms and Summaries](https://prometheus.io/docs/practices/histograms/) | 延迟分布与分位数 |
| [Query Functions](https://prometheus.io/docs/prometheus/latest/querying/functions/) | PromQL 查询函数 |
| [Alerting Rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/) | 告警规则 |
| [Alerting Best Practices](https://prometheus.io/docs/practices/alerting/) | 告警设计原则 |
| [Alertmanager Overview](https://prometheus.io/docs/alerting/latest/overview/) | 告警通知管理 |
