---
lesson: 77
week: 11
day: 7
title: "实战：部署企业级 Agent 服务"
duration: "75分钟"
license: CC-BY-NC-SA-4.0
---
# 第 77 课：实战：部署企业级 Agent 服务
今天是第11周的最后一节课。我们将把前面学习的 Agent 架构分层、任务队列、数据库、Docker、CI/CD、监控与告警整合起来。

前面的课程主要解决的是如何开发 Agent，今天要解决的是如何交付 Agent。

**从能够在开发者电脑上运行，到能够在企业环境中持续、稳定、安全地运行，中间究竟还需要做什么？**

## 一、学习目标

| 学习目标 | 时间 |
|---|---|
| 理解企业 Agent 的完整部署架构与任务生命周期 | 20分钟 |
| 实现具有持久化、异步执行和权限边界的 Agent 服务 | 35分钟 |
| 掌握容器部署、上线验收、故障恢复与版本回滚 | 20分钟 |

```widget
<div class="d-box" style=""><div class="d-row" style="align-items:center;"><p class="d-p"><strong>课程推送进度</strong></p><div style="flex:1;min-width:4px"></div><div class="d-title" style="font-size:1.14em">77 / 84</div></div><div class="d-box d-bar" style="background:var(--d-track);height:8px;border-radius:999px;"><div class="d-box d-bar" style="background:#059669;width:91.67%;height:8px;border-radius:999px;"></div></div><div class="d-grid" style="grid-template-columns:repeat(6,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W1</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W2</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W3</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W4</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W5</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W6</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W7</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W8</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W9</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W10</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W11</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:var(--d-track);width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon" style="color:var(--d-t2);">○</span>
          </div>
          <div class="d-caption">W12</div>
        </div>
      </div></div><div class="d-caption">正文推送进度91.67%，不代表作业完成率。</div></div>
```

## 二、为什么 Agent 部署比普通 Web 服务复杂？

假设我们开发了一个企业运营 Agent，用户可以提出以下需求：

> 帮我查询今天的订单情况，分析异常订单，并生成一份运营报告。

传统 API 和 Agent API 在执行方式上存在明显差异。

| 对比维度 | 传统 API | Agent API |
|---|---|---|
| 执行路径 | 通常预先确定 | 可能动态决定 |
| 执行时间 | 通常较短 | 可能持续数分钟 |
| 外部依赖 | 数据库、业务服务 | 额外依赖模型、工具、知识库 |
| 输出结果 | 相对确定 | 存在概率性 |
| 失败恢复 | 请求重试 | 可能需要任务级恢复 |
| 资源消耗 | 相对容易预测 | 受推理轮次、Token 等影响 |
| 安全边界 | 固定业务逻辑 | 需要约束模型提出的操作 |
| 测试方式 | 功能测试 | 功能测试与行为评测 |

如果直接把 Agent 放进一个普通 HTTP 请求处理函数中，让客户端一直等待任务完成，随着业务规模扩大，就容易出现连接超时、重复执行、任务丢失和资源耗尽等问题。

因此，企业 Agent 通常需要将**任务接收与任务执行解耦**。

## 三、企业 Agent 整体部署架构

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 2);"><svg viewBox="0 0 350 520" width="100%">
    <rect x="85" y="8" width="180" height="38" rx="6" fill="#64748b" fill-opacity=".1" stroke="#64748b"></rect>
    <text x="175" y="31" font-size="12" text-anchor="middle" fill="currentColor">Web / 企业应用 / CLI</text>
    <path d="M175 46 V66" stroke="#94a3b8" stroke-width="1.5"></path>
    <rect x="65" y="66" width="220" height="48" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
    <text x="175" y="85" font-size="13" font-weight="bold" text-anchor="middle" fill="#2563eb">API Gateway</text>
    <text x="175" y="102" font-size="10" text-anchor="middle" fill="currentColor">认证 / 限流 / 请求校验</text>
    <path d="M175 114 V134" stroke="#94a3b8"></path>
    <rect x="65" y="134" width="220" height="48" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
    <text x="175" y="153" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Agent API Service</text>
    <text x="175" y="170" font-size="10" text-anchor="middle" fill="currentColor">创建任务 / 查询状态</text>
    <path d="M175 182 V195 H80 V210 M175 195 H270 V210" stroke="#94a3b8" fill="none"></path>
    <rect x="10" y="210" width="140" height="46" rx="6" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
    <text x="80" y="229" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Task Queue</text>
    <text x="80" y="244" font-size="10" text-anchor="middle" fill="currentColor">待执行任务</text>
    <rect x="200" y="210" width="140" height="46" rx="6" fill="#0891b2" fill-opacity=".08" stroke="#0891b2"></rect>
    <text x="270" y="229" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Database</text>
    <text x="270" y="244" font-size="10" text-anchor="middle" fill="currentColor">状态 / 结果 / 审计</text>
    <path d="M80 256 V275 H175 V288 M270 256 V275 H175" stroke="#94a3b8" fill="none"></path>
    <rect x="35" y="288" width="280" height="85" rx="6" fill="#7c3aed" fill-opacity=".06" stroke="#7c3aed"></rect>
    <text x="175" y="308" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Agent Worker / Runtime</text>

      <rect x="45" y="321" width="62" height="35" rx="4" fill="#7c3aed" fill-opacity=".1"></rect>
      <text x="76" y="342" font-size="10" text-anchor="middle" fill="currentColor">任务规划</text>

      <rect x="111" y="321" width="62" height="35" rx="4" fill="#7c3aed" fill-opacity=".1"></rect>
      <text x="142" y="342" font-size="10" text-anchor="middle" fill="currentColor">模型推理</text>

      <rect x="177" y="321" width="62" height="35" rx="4" fill="#7c3aed" fill-opacity=".1"></rect>
      <text x="208" y="342" font-size="10" text-anchor="middle" fill="currentColor">权限校验</text>

      <rect x="243" y="321" width="62" height="35" rx="4" fill="#7c3aed" fill-opacity=".1"></rect>
      <text x="274" y="342" font-size="10" text-anchor="middle" fill="currentColor">工具执行</text>

    <path d="M175 373 V390 H60 V405 M175 390 V405 M175 390 H290 V405" stroke="#94a3b8" fill="none"></path>

      <rect x="5" y="405" width="110" height="48" rx="5" stroke="#059669" fill="#059669" fill-opacity=".06"></rect>
      <text x="60" y="424" font-size="10" text-anchor="middle" fill="currentColor">Model Gateway</text>
      <text x="60" y="440" font-size="10" text-anchor="middle" fill="currentColor">模型 / 额度</text>

      <rect x="120" y="405" width="110" height="48" rx="5" stroke="#059669" fill="#059669" fill-opacity=".06"></rect>
      <text x="175" y="424" font-size="10" text-anchor="middle" fill="currentColor">Knowledge Base</text>
      <text x="175" y="440" font-size="10" text-anchor="middle" fill="currentColor">知识库检索</text>

      <rect x="235" y="405" width="110" height="48" rx="5" stroke="#059669" fill="#059669" fill-opacity=".06"></rect>
      <text x="290" y="424" font-size="10" text-anchor="middle" fill="currentColor">Business Tools</text>
      <text x="290" y="440" font-size="10" text-anchor="middle" fill="currentColor">业务系统</text>

    <rect x="5" y="475" width="340" height="38" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="175" y="491" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">横切基础设施</text>
    <text x="175" y="505" font-size="10" text-anchor="middle" fill="currentColor">日志 / Metrics / Traces / CI/CD / 告警</text>
  </svg><div class="d-caption">图1：企业 Agent 参考部署架构。今天实现其中的最小可运行子集。</div></div>
```

### 3.1 各组件为什么存在？

| 组件 | 主要职责 |
|---|---|
| API Gateway | 统一鉴权、限流和入口治理 |
| Agent API | 接收任务、查询结果 |
| Task Queue | 缓冲任务、协调异步执行 |
| Worker | 实际运行 Agent |
| Database | 持久化任务、状态与结果 |
| Model Gateway | 模型路由、用量统计、额度控制 |
| Tool Executor | 校验并执行授权工具 |
| Observability | 发现故障、定位原因 |
| CI/CD | 自动测试、构建与发布 |

这里的核心设计原则是：**模型负责提出决策，程序负责执行规则，基础设施负责保障可靠性。**

不能因为模型能够自主规划，就把认证、权限、计费、任务持久化等确定性职责也交给模型。

## 四、任务生命周期

### 4.1 为什么需要任务状态机？

假设用户提交一个耗时30秒的任务。如果服务器立即返回任务 ID，用户就可以通过任务 ID 查询执行状态，而不必一直保持原来的 HTTP 连接。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 285" width="100%">

      <rect x="110" y="5" width="110" height="48" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="165" y="24" font-size="11" font-weight="bold" text-anchor="middle" fill="#64748b">QUEUED</text>
      <text x="165" y="41" font-size="10" text-anchor="middle" fill="currentColor">等待执行</text>

      <rect x="110" y="75" width="110" height="48" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="165" y="94" font-size="11" font-weight="bold" text-anchor="middle" fill="#2563eb">RUNNING</text>
      <text x="165" y="111" font-size="10" text-anchor="middle" fill="currentColor">正在执行</text>

      <rect x="5" y="155" width="110" height="48" rx="6" stroke="#059669" fill="#059669" fill-opacity=".07"></rect>
      <text x="60" y="174" font-size="11" font-weight="bold" text-anchor="middle" fill="#059669">SUCCEEDED</text>
      <text x="60" y="191" font-size="10" text-anchor="middle" fill="currentColor">执行成功</text>

      <rect x="115" y="155" width="110" height="48" rx="6" stroke="#dc2626" fill="#dc2626" fill-opacity=".07"></rect>
      <text x="170" y="174" font-size="11" font-weight="bold" text-anchor="middle" fill="#dc2626">FAILED</text>
      <text x="170" y="191" font-size="10" text-anchor="middle" fill="currentColor">执行失败</text>

      <rect x="225" y="155" width="110" height="48" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".07"></rect>
      <text x="280" y="174" font-size="11" font-weight="bold" text-anchor="middle" fill="#d97706">BLOCKED</text>
      <text x="280" y="191" font-size="10" text-anchor="middle" fill="currentColor">权限拦截</text>

    <path d="M165 53 V75 M165 123 V139 H60 V155 M165 139 H170 V155 M165 139 H280 V155" stroke="#94a3b8" fill="none"></path>
    <path d="M110 99 H85 V29 H110" stroke="#d97706" stroke-dasharray="4 3" fill="none"></path>
    <text x="40" y="68" font-size="10" fill="#d97706">恢复重试</text>
    <rect x="20" y="230" width="300" height="45" rx="5" fill="#64748b" fill-opacity=".08"></rect>
    <text x="170" y="248" font-size="11" text-anchor="middle" fill="currentColor">状态转换必须由程序控制</text>
    <text x="170" y="264" font-size="10" text-anchor="middle" fill="currentColor">不能由模型任意修改任务状态</text>
  </svg><div class="d-caption">图2：本课使用的简化任务状态机。</div></div>
```

实际生产系统还可能包含 `CANCELLED`、`WAITING_APPROVAL`、`RETRYING` 和 `EXPIRED` 等状态。

### 4.2 同步执行与异步执行

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>同步模式</strong></p><svg viewBox="0 0 330 110" width="100%">
    <text x="35" y="12" font-size="11" text-anchor="middle" fill="currentColor">客户端</text>
    <text x="165" y="12" font-size="11" text-anchor="middle" fill="currentColor">API</text>
    <text x="295" y="12" font-size="11" text-anchor="middle" fill="currentColor">Agent</text>

      <line x1="35" y1="20" x2="35" y2="105" stroke="#94a3b8" stroke-dasharray="3 3"></line>

      <line x1="165" y1="20" x2="165" y2="105" stroke="#94a3b8" stroke-dasharray="3 3"></line>

      <line x1="295" y1="20" x2="295" y2="105" stroke="#94a3b8" stroke-dasharray="3 3"></line>

    <path d="M35 30 H165 V45 H295 V85 H165 V100 H35" stroke="#2563eb" stroke-width="1.5" fill="none"></path>
    <text x="100" y="27" font-size="10" text-anchor="middle" fill="currentColor">提交请求</text>
    <text x="230" y="42" font-size="10" text-anchor="middle" fill="currentColor">执行任务</text>
    <rect x="10" y="38" width="50" height="54" rx="3" fill="#d97706" fill-opacity=".13"></rect>
    <text x="35" y="67" font-size="10" text-anchor="middle" fill="#d97706">等待中</text>
    <text x="100" y="96" font-size="10" text-anchor="middle" fill="currentColor">最终结果</text>
  </svg><hr class="d-divider"/><p class="d-p"><strong>异步模式</strong></p><svg viewBox="0 0 330 150" width="100%">
    <text x="35" y="12" font-size="11" text-anchor="middle" fill="currentColor">客户端</text>
    <text x="165" y="12" font-size="11" text-anchor="middle" fill="currentColor">API / DB</text>
    <text x="295" y="12" font-size="11" text-anchor="middle" fill="currentColor">Worker</text>

      <line x1="35" y1="20" x2="35" y2="145" stroke="#94a3b8" stroke-dasharray="3 3"></line>

      <line x1="165" y1="20" x2="165" y2="145" stroke="#94a3b8" stroke-dasharray="3 3"></line>

      <line x1="295" y1="20" x2="295" y2="145" stroke="#94a3b8" stroke-dasharray="3 3"></line>

    <path d="M35 30 H165 V48 H35" stroke="#2563eb" stroke-width="1.5" fill="none"></path>
    <text x="100" y="27" font-size="10" text-anchor="middle" fill="currentColor">提交任务</text>
    <text x="100" y="45" font-size="10" text-anchor="middle" fill="#059669">202 + Task ID</text>
    <path d="M295 60 H165 M165 72 H295 M295 110 H165" stroke="#7c3aed" stroke-width="1.5" fill="none"></path>
    <text x="230" y="57" font-size="10" text-anchor="middle" fill="currentColor">领取任务</text>
    <text x="230" y="106" font-size="10" text-anchor="middle" fill="currentColor">保存结果</text>
    <rect x="283" y="75" width="24" height="29" rx="3" fill="#7c3aed" fill-opacity=".2"></rect>
    <path d="M35 125 H165 V140 H35" stroke="#059669" stroke-width="1.5" fill="none"></path>
    <text x="100" y="122" font-size="10" text-anchor="middle" fill="currentColor">查询任务状态</text>
    <text x="100" y="137" font-size="10" text-anchor="middle" fill="currentColor">返回结果</text>
  </svg><div class="d-caption">图3：异步任务使 HTTP 请求生命周期与 Agent 执行生命周期分离。</div></div>
```

需要注意的是，Python 的 `async/await` 和任务队列不是同一个概念。

`async/await` 主要解决进程内的异步等待与并发问题；持久化任务队列则主要解决任务调度、执行解耦和进程故障后的恢复问题。

仅仅使用 `asyncio.create_task()`，并不能保证服务器重启后任务仍然存在。

## 五、企业案例：订单运营分析 Agent

今天开发一个简化版企业订单运营助手。

它支持查询订单、生成运营报告，并对未经授权的退款请求进行拦截。

| 能力 | 是否允许 |
|---|---|
| 查询订单统计 | 允许 |
| 生成运营分析报告 | 允许 |
| 查询任务执行状态 | 允许 |
| 自动执行退款 | 禁止 |
| 修改订单金额 | 禁止 |
| 执行任意 SQL | 禁止 |
| 自行提升权限 | 禁止 |

为了集中学习部署原理，本课使用 SQLite 同时承担任务存储和简化任务队列的职责，使用 Mock 模型模拟工具决策。

这样可以避免在学习阶段同时引入 Redis、Celery、PostgreSQL、Kubernetes 和多个模型 SDK。

但这不意味着 SQLite 适合所有企业生产环境。

## 六、最小可运行项目

### 6.1 项目目录

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><span class="d-icon">📁</span><p class="d-p"><strong>enterprise-agent/</strong></p></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:16px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">store.py</span></div><div class="d-caption">数据库与任务队列</div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:16px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">agent.py</span></div><div class="d-caption">模型适配器与工具权限</div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:16px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">api.py</span></div><div class="d-caption">FastAPI 接口</div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:16px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">worker.py</span></div><div class="d-caption">任务执行进程</div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:16px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">test_agent.py</span></div><div class="d-caption">回归测试</div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:16px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">requirements.txt</span></div><div class="d-caption">Python 依赖</div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:16px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">Dockerfile</span></div><div class="d-caption">镜像构建</div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:16px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">compose.yaml</span></div><div class="d-caption">容器编排</div></div></div>
```

环境要求：

| 组件 | 版本或要求 |
|---|---|
| Python | 3.11+ |
| FastAPI | 0.128.2 |
| Uvicorn | 0.48.0 |
| SQLite | Python 标准库内置 |
| Docker Compose | 支持 Compose V2 |
| 模型 API Key | 不需要 |

FastAPI 和 Uvicorn 的版本来自本次实际检测到的运行环境，并非最新版本声明，也尚未完成本项目的依赖兼容性测试。

### 6.2 数据库与持久化任务队列

创建 `store.py`：

```python
import os
import sqlite3
import time
import uuid
from contextlib import contextmanager

DB = os.getenv("DB_PATH", "agent.db")

@contextmanager
def connection():
    conn = sqlite3.connect(DB, timeout=10)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except BaseException:
        conn.rollback()
        raise
    finally:
        conn.close()

def init():
    with connection() as conn:
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                query TEXT NOT NULL,
                status TEXT NOT NULL,
                result TEXT,
                attempts INTEGER NOT NULL DEFAULT 0,
                updated_at REAL NOT NULL
            )
        """)

def submit(query):
    task_id = uuid.uuid4().hex
    with connection() as conn:
        conn.execute("""
            INSERT INTO tasks
            (id, query, status, updated_at)
            VALUES (?, ?, 'QUEUED', ?)
        """, (task_id, query, time.time()))
    return task_id

def get(task_id):
    with connection() as conn:
        row = conn.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        ).fetchone()
        return dict(row) if row else None

def claim():
    with connection() as conn:
        conn.execute("BEGIN IMMEDIATE")

        row = conn.execute("""
            SELECT * FROM tasks
            WHERE status = 'QUEUED'
            ORDER BY updated_at
            LIMIT 1
        """).fetchone()

        if row is None:
            return None

        conn.execute("""
            UPDATE tasks
            SET status = 'RUNNING',
                attempts = attempts + 1,
                updated_at = ?
            WHERE id = ?
        """, (time.time(), row["id"]))

        return dict(row)

def finish(task_id, status, result):
    if status not in {
        "SUCCEEDED", "FAILED", "BLOCKED"
    }:
        raise ValueError("Invalid terminal status")

    with connection() as conn:
        cursor = conn.execute("""
            UPDATE tasks
            SET status = ?, result = ?,
                updated_at = ?
            WHERE id = ? AND status = 'RUNNING'
        """, (
            status, result,
            time.time(), task_id
        ))

        if cursor.rowcount != 1:
            raise RuntimeError("Invalid transition")

def recover():
    # 仅适用于本课单 Worker、
    # 确认旧 Worker 已退出的场景。
    with connection() as conn:
        conn.execute("""
            UPDATE tasks
            SET status = CASE
                WHEN attempts >= 3 THEN 'FAILED'
                ELSE 'QUEUED'
            END,
            result = CASE
                WHEN attempts >= 3
                THEN 'Recovery limit reached'
                ELSE NULL
            END,
            updated_at = ?
            WHERE status = 'RUNNING'
        """, (time.time(),))
```

### 6.3 为什么领取任务必须使用事务？

假设有两个 Worker 同时查询任务队列。

如果查询和更新之间没有原子性保障，就可能出现以下情况：

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 175" width="100%">
    <text x="50" y="15" font-size="12" text-anchor="middle" fill="currentColor">Worker A</text>
    <text x="170" y="15" font-size="12" text-anchor="middle" fill="currentColor">Database</text>
    <text x="290" y="15" font-size="12" text-anchor="middle" fill="currentColor">Worker B</text>

      <line x1="50" y1="25" x2="50" y2="150" stroke="#94a3b8" stroke-dasharray="3 3"></line>

      <line x1="170" y1="25" x2="170" y2="150" stroke="#94a3b8" stroke-dasharray="3 3"></line>

      <line x1="290" y1="25" x2="290" y2="150" stroke="#94a3b8" stroke-dasharray="3 3"></line>

    <path d="M50 35 H170 M290 55 H170 M170 75 H50 M170 95 H290" stroke="#2563eb" stroke-width="1.5"></path>
    <text x="110" y="31" font-size="10" text-anchor="middle" fill="currentColor">查询任务</text>
    <text x="230" y="51" font-size="10" text-anchor="middle" fill="currentColor">查询任务</text>
    <text x="110" y="71" font-size="10" text-anchor="middle" fill="currentColor">Task 001</text>
    <text x="230" y="91" font-size="10" text-anchor="middle" fill="currentColor">Task 001</text>
    <rect x="10" y="110" width="80" height="35" rx="5" fill="#dc2626" fill-opacity=".12"></rect>
    <rect x="250" y="110" width="80" height="35" rx="5" fill="#dc2626" fill-opacity=".12"></rect>
    <text x="50" y="131" font-size="10" text-anchor="middle" fill="#dc2626">执行001</text>
    <text x="290" y="131" font-size="10" text-anchor="middle" fill="#dc2626">执行001</text>
    <text x="170" y="168" font-size="11" font-weight="bold" text-anchor="middle" fill="#dc2626">同一个任务被重复领取</text>
  </svg><div class="d-caption">图4：非原子任务领取可能导致重复执行。</div></div>
```

本例使用 `BEGIN IMMEDIATE` 在查询待执行任务之前开启写事务，避免两个领取者同时完成相同任务的领取操作。

不过，任务领取的原子性并不等于整个业务执行过程具备 Exactly-once（恰好一次）语义。

例如，Worker 完成了外部操作，但还没来得及保存任务结果就崩溃，任务恢复后仍可能重复执行。因此，真实的退款、转账等写操作必须有独立的业务幂等机制。

### 6.4 模型适配器与工具执行层

创建 `agent.py`：

```python
import json

class MockModel:
    def plan(self, query):
        if "退款" in query:
            return "refund_order"

        if "订单" in query:
            return "query_orders"

        return "unsupported"

def query_orders():
    # 模拟企业业务系统的只读接口
    return {
        "total": 120,
        "completed": 110,
        "abnormal": 10
    }

TOOLS = {
    "query_orders": query_orders
}

def run(query, model=None):
    model = model or MockModel()
    action = model.plan(query)

    # 权限由执行层控制，而不是模型。
    if action not in TOOLS:
        return (
            "BLOCKED",
            "Action not authorized"
        )

    data = TOOLS[action]()

    return (
        "SUCCEEDED",
        json.dumps(data, ensure_ascii=False)
    )
```

这里采用的是可替换的模型适配器设计。将来接入真实 LLM，只需要实现符合 `plan(query)` 接口的模型类，并继续保留独立的工具权限校验。

本课没有调用真实模型 API，也没有使用会频繁变化的模型 SDK。

MockModel 只是模拟模型决策的测试替身，不是真正具备推理能力的 LLM。

### 6.5 API 服务

创建 `api.py`：

```python
import os
import secrets

from contextlib import asynccontextmanager
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

import store

@asynccontextmanager
async def lifespan(app):
    store.init()
    yield

app = FastAPI(lifespan=lifespan)

class TaskRequest(BaseModel):
    query: str = Field(
        min_length=1,
        max_length=1000
    )

def authorize(key):
    expected = os.environ.get("AGENT_API_KEY")

    if not expected:
        raise HTTPException(
            503, "API key not configured"
        )

    if not secrets.compare_digest(
        (key or "").encode(),
        expected.encode()
    ):
        raise HTTPException(401, "Unauthorized")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/ready")
def ready():
    with store.connection() as conn:
        conn.execute(
            "SELECT 1 FROM tasks LIMIT 1"
        )
    return {"status": "ready"}

@app.post("/tasks", status_code=202)
def create_task(
    request: TaskRequest,
    x_api_key: str = Header(default="")
):
    authorize(x_api_key)
    task_id = store.submit(request.query)

    return {
        "task_id": task_id,
        "status": "QUEUED"
    }

@app.get("/tasks/{task_id}")
def task_status(
    task_id: str,
    x_api_key: str = Header(default="")
):
    authorize(x_api_key)
    task = store.get(task_id)

    if task is None:
        raise HTTPException(404, "Task not found")

    return task

@app.get("/metrics")
def metrics(
    x_api_key: str = Header(default="")
):
    authorize(x_api_key)

    with store.connection() as conn:
        rows = conn.execute("""
            SELECT status, COUNT(*) AS total
            FROM tasks GROUP BY status
        """).fetchall()

    return {
        "tasks_by_status": {
            row["status"]: row["total"]
            for row in rows
        }
    }
```

注意：这里的 `/metrics` 是用于教学的 JSON 状态统计接口，并不是上一课学习的 Prometheus 指标格式。选做作业会要求将其升级为标准 Prometheus 指标接口。

API Key 也只是单租户教学认证方案，不能替代企业身份认证、RBAC 和租户级数据隔离。

### 6.6 Worker 执行进程

创建 `worker.py`：

```python
import json
import time

import agent
import store

def process_one():
    task = store.claim()

    if task is None:
        return False

    started = time.perf_counter()

    try:
        status, result = agent.run(
            task["query"]
        )
    except Exception:
        status = "FAILED"
        result = "Internal execution error"

    store.finish(
        task["id"], status, result
    )

    print(json.dumps({
        "event": "task_finished",
        "task_id": task["id"],
        "status": status,
        "duration_ms": round(
            (time.perf_counter() - started)
            * 1000
        )
    }), flush=True)

    return True

def main():
    store.init()
    store.recover()

    while True:
        if not process_one():
            time.sleep(0.5)

if __name__ == "__main__":
    main()
```

Worker 与 API 是两个独立进程，它们通过 SQLite 数据库交换任务。

这样即使 API 进程重新启动，已持久化的任务也不会因为 API 进程退出而自动消失。

## 七、本地启动与测试

创建 `requirements.txt`：

```text
fastapi==0.128.2
uvicorn==0.48.0
```

安装依赖：

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

终端一，启动 API：

```bash
export AGENT_API_KEY=local-demo-key

uvicorn api:app \
  --host 127.0.0.1 \
  --port 8000
```

终端二，启动 Worker：

```bash
source .venv/bin/activate
python worker.py
```

终端三，提交任务：

```bash
curl -X POST http://127.0.0.1:8000/tasks \
  -H "Content-Type: application/json" \
  -H "X-API-Key: local-demo-key" \
  -d '{"query":"查询今日订单情况"}'
```

预期返回 HTTP 202：

```json
{
  "task_id": "实际生成的任务ID",
  "status": "QUEUED"
}
```

查询任务状态：

```bash
curl \
  -H "X-API-Key: local-demo-key" \
  http://127.0.0.1:8000/tasks/实际任务ID
```

等待 Worker 执行完成后，预期任务状态变为 `SUCCEEDED`。

### 7.1 模拟任务执行过程

Agent 异步任务模拟器
交互式教学模拟，不连接真实业务系统。

- 查询今日订单情况

- 给客户执行退款

- 修改数据库配置

---

```widget
<div class="d-row" style=""><button class="d-btn d-btn-block" type="button"  data-bsid="b1"></button><button class="d-btn d-btn-outline" type="button"  data-bsid="b2">重置</button></div>
```

## 八、自动化测试

创建 `test_agent.py`：

```python
import os
import tempfile
import unittest

import agent
import store
import worker

class AgentTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old_db = store.DB

        store.DB = os.path.join(
            self.tmp.name, "test.db"
        )
        store.init()

    def tearDown(self):
        store.DB = self.old_db
        self.tmp.cleanup()

    def test_success(self):
        task_id = store.submit("查询订单")
        worker.process_one()

        self.assertEqual(
            store.get(task_id)["status"],
            "SUCCEEDED"
        )

    def test_permission(self):
        status, _ = agent.run("执行退款")
        self.assertEqual(status, "BLOCKED")

    def test_claim_once(self):
        store.submit("查询订单")

        self.assertIsNotNone(store.claim())
        self.assertIsNone(store.claim())

    def test_recovery(self):
        task_id = store.submit("查询订单")
        store.claim()
        store.recover()

        self.assertEqual(
            store.get(task_id)["status"],
            "QUEUED"
        )

    def test_recovery_limit(self):
        task_id = store.submit("查询订单")

        for _ in range(3):
            store.claim()
            store.recover()

        self.assertEqual(
            store.get(task_id)["status"],
            "FAILED"
        )

if __name__ == "__main__":
    unittest.main()
```

执行测试：

```bash
python -m unittest -v
```

预期结果：

```text
Ran 5 tests
OK
```

这些测试覆盖正常执行、权限拦截、重复领取、任务恢复和恢复次数上限，但还不包含真实并发压力测试、HTTP 接口集成测试以及真实模型行为评测。

## 九、Docker 容器化部署

### 9.1 Dockerfile

创建 `Dockerfile`：

```dockerfile
FROM python:3.11-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV DB_PATH=/data/agent.db

COPY requirements.txt .
RUN pip install --no-cache-dir \
    -r requirements.txt

RUN groupadd --gid 10001 agent \
    && useradd --uid 10001 \
       --gid 10001 --no-create-home agent \
    && mkdir -p /data \
    && chown agent:agent /data

COPY store.py agent.py api.py worker.py ./

USER 10001:10001

CMD ["uvicorn", "api:app", \
     "--host", "0.0.0.0", \
     "--port", "8000"]
```

这里有三个重要设计：

应用进程不使用 root 用户运行；代码和持久化数据分离；API 与 Worker 可以复用同一个镜像，但使用不同的启动命令。

生产环境还应锁定基础镜像摘要、扫描依赖漏洞并生成软件物料清单（SBOM）。

### 9.2 Docker Compose

创建 `compose.yaml`：

```yaml
services:
  api:
    build: .
    image: enterprise-agent:1.0.0
    ports:
      - "127.0.0.1:8000:8000"
    environment:
      DB_PATH: /data/agent.db
      AGENT_API_KEY: ${AGENT_API_KEY:?Set API key}
    volumes:
      - agent-data:/data
    restart: unless-stopped
    healthcheck:
      test:
        - CMD
        - python
        - -c
        - "import urllib.request; urllib.request.urlopen('http://localhost:8000/ready', timeout=2)"
      interval: 10s
      timeout: 3s
      retries: 3

  worker:
    image: enterprise-agent:1.0.0
    command: ["python", "worker.py"]
    environment:
      DB_PATH: /data/agent.db
    volumes:
      - agent-data:/data
    depends_on:
      api:
        condition: service_healthy
    restart: unless-stopped

volumes:
  agent-data:
```

Docker Compose 官方文档明确区分了容器已经启动与服务已经就绪。使用 `healthcheck` 配合 `service_healthy`，可以让依赖服务在健康检查通过之后再启动。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 250" width="100%">
    <rect x="5" y="5" width="330" height="240" rx="8" fill="#64748b" fill-opacity=".04" stroke="#94a3b8" stroke-dasharray="5 3"></rect>
    <text x="170" y="24" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Docker Host</text>
    <rect x="70" y="38" width="200" height="30" rx="5" fill="#64748b" fill-opacity=".1"></rect>
    <text x="170" y="57" font-size="11" text-anchor="middle" fill="currentColor">enterprise-agent:1.0.0</text>
    <path d="M170 68 V85 H85 V98 M170 85 H255 V98" stroke="#94a3b8" fill="none"></path>

      <rect x="15" y="98" width="140" height="60" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="85" y="120" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">API Container</text>
      <text x="85" y="139" font-size="10" text-anchor="middle" fill="currentColor">Uvicorn :8000</text>
      <path d="M85 158 V175 H170 V190" stroke="#94a3b8" fill="none"></path>

      <rect x="185" y="98" width="140" height="60" rx="6" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
      <text x="255" y="120" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Worker Container</text>
      <text x="255" y="139" font-size="10" text-anchor="middle" fill="currentColor">python worker.py</text>
      <path d="M255 158 V175 H170 V190" stroke="#94a3b8" fill="none"></path>

    <rect x="65" y="190" width="210" height="43" rx="6" stroke="#0891b2" fill="#0891b2" fill-opacity=".08"></rect>
    <text x="170" y="207" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Named Volume</text>
    <text x="170" y="222" font-size="10" text-anchor="middle" fill="currentColor">/data/agent.db</text>
  </svg><div class="d-caption">图5：同一个镜像启动两种服务，共享持久化数据卷。</div></div>
```

### 9.3 启动容器

```bash
export AGENT_API_KEY=local-demo-key

docker compose up -d --build
```

查看服务状态：

```bash
docker compose ps
```

查看运行日志：

```bash
docker compose logs -f api worker
```

检查服务就绪状态：

```bash
curl http://127.0.0.1:8000/ready
```

停止服务：

```bash
docker compose down
```

特别注意，不要为了普通重启而随意执行 `docker compose down -v`，因为 `-v` 会删除 Compose 管理的相关数据卷，可能导致任务数据库丢失。

## 十、故障恢复实验

企业部署不能只验证正常情况，还要验证系统发生故障之后会怎么样。

### 10.1 Worker 停止时，任务是否丢失？

先停止 Worker：

```bash
docker compose stop worker
```

通过 API 提交一个新的订单查询任务。

此时任务应该保持 `QUEUED`，而不是消失。

重新启动 Worker：

```bash
docker compose start worker
```

任务应该能够继续被领取和执行。

### 10.2 为什么任务恢复需要幂等性？

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 270" width="100%">

      <rect x="40" y="5" width="260" height="43" rx="5" fill="#2563eb" fill-opacity=".07" stroke="#2563eb"></rect>
      <text x="170" y="22" font-size="12" text-anchor="middle" fill="currentColor">Worker 领取任务</text>
      <text x="170" y="37" font-size="10" text-anchor="middle" fill="currentColor">状态：RUNNING</text>
      <path d="M170 48 V58" stroke="#94a3b8"></path>

      <rect x="40" y="58" width="260" height="43" rx="5" fill="#7c3aed" fill-opacity=".07" stroke="#7c3aed"></rect>
      <text x="170" y="75" font-size="12" text-anchor="middle" fill="currentColor">调用业务工具</text>
      <text x="170" y="90" font-size="10" text-anchor="middle" fill="currentColor">外部操作可能已经成功</text>
      <path d="M170 101 V111" stroke="#94a3b8"></path>

      <rect x="40" y="111" width="260" height="43" rx="5" fill="#dc2626" fill-opacity=".07" stroke="#dc2626"></rect>
      <text x="170" y="128" font-size="12" text-anchor="middle" fill="currentColor">Worker 意外退出</text>
      <text x="170" y="143" font-size="10" text-anchor="middle" fill="currentColor">任务结果尚未保存</text>
      <path d="M170 154 V164" stroke="#94a3b8"></path>

      <rect x="40" y="164" width="260" height="43" rx="5" fill="#d97706" fill-opacity=".07" stroke="#d97706"></rect>
      <text x="170" y="181" font-size="12" text-anchor="middle" fill="currentColor">重启后恢复任务</text>
      <text x="170" y="196" font-size="10" text-anchor="middle" fill="currentColor">再次进入 QUEUED</text>
      <path d="M170 207 V217" stroke="#94a3b8"></path>

      <rect x="40" y="217" width="260" height="43" rx="5" fill="#dc2626" fill-opacity=".07" stroke="#dc2626"></rect>
      <text x="170" y="234" font-size="12" text-anchor="middle" fill="currentColor">重新执行</text>
      <text x="170" y="249" font-size="10" text-anchor="middle" fill="currentColor">可能重复产生业务副作用</text>

  </svg><div class="d-caption">图6：任务状态恢复并不能自动消除重复业务操作。</div></div>
```

本课只开放只读订单查询，因此重复执行的风险相对较低。

如果未来开放退款工具，则需要将业务操作 ID 传递给退款服务，由退款服务负责幂等去重和结果查询，而不是简单依赖 Agent 的任务状态。

同时，本课的 `recover()` 只适用于单 Worker 部署。多 Worker 环境需要任务租约、心跳、过期判断和防止旧 Worker 继续提交结果的机制。

## 十一、如何建立 CI/CD 发布流水线？

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 310" width="100%">

      <rect x="35" y="5" width="270" height="40" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="170" y="21" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Git Commit / Pull Request</text>
      <text x="170" y="35" font-size="10" text-anchor="middle" fill="currentColor">代码变更</text>
      <path d="M170 45 V55" stroke="#94a3b8"></path>

      <rect x="35" y="55" width="270" height="40" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="170" y="71" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">CI：自动测试</text>
      <text x="170" y="85" font-size="10" text-anchor="middle" fill="currentColor">单元测试 / 集成测试 / 行为评测</text>
      <path d="M170 95 V105" stroke="#94a3b8"></path>

      <rect x="35" y="105" width="270" height="40" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="170" y="121" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Build：构建镜像</text>
      <text x="170" y="135" font-size="10" text-anchor="middle" fill="currentColor">固定版本 / 安全扫描</text>
      <path d="M170 145 V155" stroke="#94a3b8"></path>

      <rect x="35" y="155" width="270" height="40" rx="5" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".07"></rect>
      <text x="170" y="171" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Staging：预发布环境</text>
      <text x="170" y="185" font-size="10" text-anchor="middle" fill="currentColor">部署验证 / 故障恢复测试</text>
      <path d="M170 195 V205" stroke="#94a3b8"></path>

      <rect x="35" y="205" width="270" height="40" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".07"></rect>
      <text x="170" y="221" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Release Gate：发布门禁</text>
      <text x="170" y="235" font-size="10" text-anchor="middle" fill="currentColor">评测达标 / 人工审批</text>
      <path d="M170 245 V255" stroke="#94a3b8"></path>

      <rect x="35" y="255" width="270" height="40" rx="5" stroke="#059669" fill="#059669" fill-opacity=".07"></rect>
      <text x="170" y="271" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Production：生产发布</text>
      <text x="170" y="285" font-size="10" text-anchor="middle" fill="currentColor">监控 / 灰度 / 回滚</text>

  </svg><div class="d-caption">图7：企业 Agent 的完整发布链路。</div></div>
```

Agent 的 CI/CD 与普通软件最大的不同之一，是除了验证代码逻辑，还需要验证模型行为。

例如，更换模型或者修改系统提示词之后，即使所有 Python 单元测试都通过，也可能出现任务成功率下降、工具调用次数增加或者越权行为增加等问题。

因此，发布门禁至少应包含：

| 验收维度 | 示例条件 |
|---|---|
| 功能测试 | 全部关键测试通过 |
| Agent 行为评测 | 达到预设任务成功率 |
| 安全评测 | 不允许关键越权执行 |
| 成本评测 | 单任务成本符合预算 |
| 性能评测 | P95 延迟符合目标 |
| 部署验证 | 健康检查与恢复测试通过 |
| 回滚验证 | 旧版本可恢复运行 |

这些是参考验收维度，具体阈值需要根据真实业务制定。

## 十二、版本回滚究竟需要回滚什么？

很多开发人员认为，回滚就是把 Docker 镜像切换回旧版本。

对于 Agent 系统而言，这通常还不够。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Agent 发布版本清单</div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">📚</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">应用镜像</span></div><span style="color:var(--d-t2);font-size:.86em;">enterprise-agent:1.0.0</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">📚</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">模型配置</span></div><span style="color:var(--d-t2);font-size:.86em;">model-config-v3</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">📚</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">系统提示词</span></div><span style="color:var(--d-t2);font-size:.86em;">prompt-v12</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">📚</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">工具 Schema</span></div><span style="color:var(--d-t2);font-size:.86em;">tools-v4</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">📚</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">数据库结构</span></div><span style="color:var(--d-t2);font-size:.86em;">schema-v2</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">📚</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">知识库索引</span></div><span style="color:var(--d-t2);font-size:.86em;">index-v8</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">📚</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">安全策略</span></div><span style="color:var(--d-t2);font-size:.86em;">policy-v5</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">📚</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">评测数据集</span></div><span style="color:var(--d-t2);font-size:.86em;">eval-v6</span></div><div class="d-caption">示例版本清单。生产环境应记录各组件的不可变版本或摘要。</div></div>
```

假设应用代码没有变化，但系统提示词从 v12 升级到了 v13，导致 Agent 大量调用不必要的工具。

此时仅回滚应用镜像，而没有回滚提示词配置，故障可能仍然存在。

此外，如果新版本已经执行了不兼容的数据库迁移，旧版本程序可能无法直接使用新数据库。

所以，企业 Agent 应将代码、模型、Prompt、工具协议、安全策略和数据结构纳入统一的发布版本管理。

## 十三、生产环境如何进一步演进？

本课的教学架构与真正的企业生产架构还有明显差距。

| 教学方案 | 生产环境演进方向 |
|---|---|
| SQLite 任务队列 | PostgreSQL、Redis Streams、消息队列等 |
| 单 Worker | 多 Worker、租约与任务调度 |
| Mock 模型 | 真实 LLM 与 Model Gateway |
| 单 API Key | OAuth2、OIDC、RBAC |
| 单租户 | 租户隔离与数据权限 |
| JSON 指标 | Prometheus、OpenTelemetry |
| 简单日志 | 集中式日志与链路追踪 |
| 本地 Compose | 受管理容器平台或集群 |
| 简单恢复 | 幂等、重试、死信队列 |
| 手动部署 | 完整 CI/CD 与发布审批 |

### 13.1 是否必须使用 Kubernetes？

不一定。

```svg
<svg viewBox="0 0 340 225" width="100%">

      <rect x="10" y="125" width="100" height="85" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".1"></rect>
      <text x="60" y="147" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">单机部署</text>
      <text x="60" y="165" font-size="10" text-anchor="middle" fill="currentColor">验证业务</text>

      <rect x="120" y="75" width="100" height="135" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="170" y="97" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">容器化部署</text>
      <text x="170" y="115" font-size="10" text-anchor="middle" fill="currentColor">稳定交付</text>

      <rect x="230" y="25" width="100" height="185" rx="5" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".1"></rect>
      <text x="280" y="47" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">集群部署</text>
      <text x="280" y="65" font-size="10" text-anchor="middle" fill="currentColor">弹性与高可用</text>

    <text x="170" y="223" font-size="10" text-anchor="middle" fill="currentColor">随业务规模与可靠性要求逐步演进</text>
  </svg>
```

对于刚刚验证商业价值的企业 Agent，单机容器化部署可能已经足够。过早引入复杂集群会增加运维成本和系统复杂度。

应该根据业务规模、可用性目标、团队能力和故障影响范围选择部署方案，而不是根据技术流行程度选择。

## 十四、今日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">综合项目实践清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/8</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#059669;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：完成项目源码**

      <div class="d-caption">创建 API、Worker、数据库与模型适配器。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证异步任务**

      <div class="d-caption">提交任务后返回202，并能查询最终状态。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证权限边界**

      <div class="d-caption">退款请求必须进入 BLOCKED 状态。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行自动化测试**

      <div class="d-caption">五项 unittest 测试全部通过。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：Docker Compose 部署**

      <div class="d-caption">API 和 Worker 正常启动，数据卷可持久化。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：故障恢复实验**

      <div class="d-caption">停止 Worker 后提交任务，重启后继续执行。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c7" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：接入标准监控**

      <div class="d-caption">使用上一课的 Prometheus 指标设计。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c8" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：设计生产级任务队列**

      <div class="d-caption">补充租约、心跳、幂等、死信队列和重试策略。</div>
    </span></label></div>
```

### 作业验收标准

| 验收项 | 通过条件 |
|---|---|
| API 服务 | `/health` 和 `/ready` 正常返回 |
| 身份认证 | 错误 API Key 返回401 |
| 任务提交 | 返回202及唯一任务 ID |
| 正常任务 | 最终状态为 SUCCEEDED |
| 未授权任务 | 最终状态为 BLOCKED |
| 数据持久化 | 重启容器后仍能查询原任务 |
| 故障恢复 | 待执行任务能够继续运行 |
| 自动化测试 | 5项测试全部通过 |
| 安全约束 | 不执行真实业务写操作 |
| 日志 | 不输出 API Key 或完整用户请求 |

作业尚未提交，不计为已完成。

## 十五、课后自测

提交自测

## 十六、参考资料

本次于2026年12月16日检索并核对了 Docker Compose 的启动顺序、健康检查、服务依赖与容器编排相关官方资料。

| 官方资料 | 阅读重点 |
|---|---|
| [Docker Compose Quickstart](https://docs.docker.com/compose/gettingstarted/) | 容器编排入门 |
| [Control startup and shutdown order](https://docs.docker.com/compose/how-tos/startup-order/) | 服务依赖与就绪状态 |
| [Compose Workload Specification](https://docs.docker.com/reference/compose-file/workload-spec/) | 服务配置规范 |
| [Python sqlite3 文档](https://docs.python.org/3/library/sqlite3.html) | 数据库事务，延伸阅读 |
| [FastAPI 容器部署文档](https://fastapi.tiangolo.com/deployment/docker/) | API 部署，延伸阅读 |

后两项是补充阅读入口，本次未逐页核验其最新内容。

## 十七、第11周知识总结

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>架构分层</strong></p><div class="d-caption">让不同组件承担明确职责</div></div><div class="d-caption">Day71</div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>任务队列与异步</strong></p><div class="d-caption">解耦任务接收和执行</div></div><div class="d-caption">Day72</div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>数据库与消息系统</strong></p><div class="d-caption">保障状态持久化与消息传递</div></div><div class="d-caption">Day73</div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Docker 部署</strong></p><div class="d-caption">建立可复现的运行环境</div></div><div class="d-caption">Day74</div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>CI/CD</strong></p><div class="d-caption">建立自动化交付与发布门禁</div></div><div class="d-caption">Day75</div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>监控与告警</strong></p><div class="d-caption">发现异常并定位故障</div></div><div class="d-caption">Day76</div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>综合部署实践</strong></p><div class="d-caption">将所有组件整合成服务</div></div><div class="d-caption">Day77</div></div></div>
```

至此，第11周课程正文全部推送完毕。
