---
lesson: 46
week: 7
day: 4
title: "Agent 状态持久化与断点恢复"
duration: "65分钟"
license: CC-BY-NC-SA-4.0
---
# 第 46 课：Agent 状态持久化与断点恢复
```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">第7周 · Day 4 · 工作流编排</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计65分钟</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度</div><p class="d-p"><strong>46 / 84</strong></p></div>
```
```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">📄</span><div class="d-box" style=""><p class="d-p"><strong>本节课程 Markdown 文档</strong></p><div class="d-caption">包含 YAML 元数据、Mermaid 图解、源码及课后作业</div><p class="d-p"><a href="sandbox:/mnt/data/Day46-Agent状态持久化与断点恢复.md" target="_blank" rel="noopener">下载第46课 Markdown</a></p></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">📜</span><div class="d-box" style=""><p class="d-p"><strong>Python 实践源码</strong></p><div class="d-caption">无需 API Key，无第三方依赖，已实际运行测试</div><p class="d-p"><a href="sandbox:/mnt/data/day46.py" target="_blank" rel="noopener">下载 day46.py</a></p></div></div>
```

上一节课，我们学习了 LangGraph 与自研 Agent 执行引擎的区别，其中提到了一个非常重要的能力：Checkpoint（检查点）。

今天，我们不依赖任何 Agent 框架，而是从底层原理出发，亲手实现一个能够跨进程恢复的工作流。

假设一个企业 Agent 正在执行一项需要30分钟的任务，执行到第29分钟时，服务器突然重启了。

**重启之后，Agent 应该从头开始执行，还是从中断的位置继续执行？系统又是如何知道之前执行到了哪里？**

这就是本节课要解决的问题。

## 一、学习目标

- 理解状态持久化出现的原因，区分 State、Checkpoint、Memory 和执行日志。
- 掌握断点恢复、事务、任务重放和幂等性之间的关系。
- 使用 Python 和 SQLite 实现一个可跨进程恢复的工作流，并验证其行为。

## 二、为什么 Agent 需要状态持久化？

### 2.1 普通程序是如何保存执行状态的？

假设我们开发了一个企业研究报告 Agent：

```python
def research_agent(question):
    documents = search(question)
    analysis = analyze(documents)
    report = generate_report(analysis)
    return report
```

这段代码看起来没有问题，但它隐含了一个前提：程序能够连续运行直至结束。

其中的 `documents`、`analysis` 和 `report` 都是运行期间产生的变量。

当进程退出时，内存中的变量和调用栈也随之消失。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 270" width="100%">
    <rect x="5" y="5" width="330" height="157" rx="8" fill="#3b82f6" fill-opacity=".05" stroke="#3b82f6"></rect>
    <text x="20" y="25" font-size="12" font-weight="bold" fill="currentColor">进程 A · 内存</text>

      <rect x="20" y="39" width="140" height="30" rx="5" fill="#16a34a" fill-opacity=".1" stroke="#16a34a"></rect>
      <text x="90" y="58" font-size="11" text-anchor="middle" fill="currentColor">检索资料</text>
      <text x="177" y="58" font-size="11" fill="#16a34a">已执行完成</text>

      <rect x="20" y="78" width="140" height="30" rx="5" fill="#16a34a" fill-opacity=".1" stroke="#16a34a"></rect>
      <text x="90" y="97" font-size="11" text-anchor="middle" fill="currentColor">分析资料</text>
      <text x="177" y="97" font-size="11" fill="#16a34a">已执行完成</text>

      <rect x="20" y="117" width="140" height="30" rx="5" fill="#dc2626" fill-opacity=".1" stroke="#dc2626"></rect>
      <text x="90" y="136" font-size="11" text-anchor="middle" fill="currentColor">生成报告</text>
      <text x="177" y="136" font-size="11" fill="#dc2626">执行中，突然崩溃</text>

    <path d="M170 162 V185" stroke="#dc2626" stroke-width="2" stroke-dasharray="4 3"></path>
    <text x="185" y="178" font-size="10" fill="#dc2626">进程重启</text>
    <rect x="5" y="190" width="330" height="73" rx="8" fill="#64748b" fill-opacity=".06" stroke="#64748b"></rect>
    <text x="20" y="212" font-size="12" font-weight="bold" fill="currentColor">进程 B · 新内存</text>
    <text x="170" y="234" font-size="12" text-anchor="middle" fill="#dc2626">之前的执行位置和中间结果丢失</text>
    <text x="170" y="251" font-size="10" text-anchor="middle" fill="currentColor">无法直接从原来的位置继续</text>
  </svg><div class="d-caption">图1：没有持久化机制的 Agent 在进程重启后丢失执行状态。</div></div>
```

传统 Web 应用中的一次请求通常持续几百毫秒到几秒钟，失败后客户端可以重新发起请求。

但是 Agent 的任务可能持续几分钟、几小时甚至几天，中间还可能需要调用多个模型、执行工具、等待人工审批。

重新执行整个任务不仅浪费时间，还可能产生额外的 Token 成本，甚至重复触发企业业务操作。

### 2.2 有了持久化之后会发生什么？

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 290" width="100%">
    <rect x="5" y="5" width="330" height="145" rx="7" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".04"></rect>
    <text x="18" y="23" font-size="11" font-weight="bold" fill="currentColor">进程 A</text>

      <rect x="15" y="34" width="120" height="29" rx="4" fill="#3b82f6" fill-opacity=".09" stroke="#3b82f6"></rect>
      <text x="75" y="52" font-size="11" text-anchor="middle" fill="currentColor">检索资料</text>

      <rect x="15" y="72" width="120" height="29" rx="4" fill="#3b82f6" fill-opacity=".09" stroke="#3b82f6"></rect>
      <text x="75" y="90" font-size="11" text-anchor="middle" fill="currentColor">分析资料</text>

      <rect x="15" y="110" width="120" height="29" rx="4" fill="#3b82f6" fill-opacity=".09" stroke="#3b82f6"></rect>
      <text x="75" y="128" font-size="11" text-anchor="middle" fill="currentColor">生成报告</text>

    <rect x="195" y="40" width="128" height="88" rx="7" stroke="#16a34a" fill="#16a34a" fill-opacity=".09"></rect>
    <text x="259" y="59" font-size="12" text-anchor="middle" font-weight="bold" fill="currentColor">持久化存储</text>
    <text x="259" y="78" font-size="10" text-anchor="middle" fill="currentColor">检索结果</text>
    <text x="259" y="93" font-size="10" text-anchor="middle" fill="currentColor">分析结果</text>
    <text x="259" y="108" font-size="10" text-anchor="middle" fill="currentColor">next: 生成报告</text>
    <path d="M135 48 H195 M135 86 H195" stroke="#16a34a" stroke-width="1.5"></path>
    <text x="165" y="42" font-size="9" text-anchor="middle" fill="#16a34a">保存</text>
    <text x="165" y="80" font-size="9" text-anchor="middle" fill="#16a34a">保存</text>
    <path d="M135 124 H169" stroke="#dc2626" stroke-dasharray="3 3"></path>
    <text x="174" y="128" font-size="10" fill="#dc2626">崩溃</text>
    <path d="M170 150 V183" stroke="#64748b" stroke-dasharray="4 3"></path>
    <text x="183" y="170" font-size="10" fill="currentColor">重启</text>
    <rect x="5" y="185" width="330" height="98" rx="7" stroke="#16a34a" fill="#16a34a" fill-opacity=".05"></rect>
    <text x="18" y="205" font-size="11" font-weight="bold" fill="currentColor">进程 B</text>
    <rect x="17" y="220" width="140" height="40" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".09"></rect>
    <text x="87" y="244" font-size="11" text-anchor="middle" fill="currentColor">加载检查点</text>
    <path d="M157 240 H182 l-5 -4 m5 4 l-5 4" stroke="#16a34a" fill="none"></path>
    <rect x="182" y="220" width="140" height="40" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".09"></rect>
    <text x="252" y="244" font-size="11" text-anchor="middle" fill="currentColor">继续生成报告</text>
    <path d="M323 84 H337 V177 H87 V220" stroke="#16a34a" stroke-dasharray="4 3" fill="none"></path>
  </svg><div class="d-caption">图2：通过持久化检查点恢复任务，已经提交的步骤不必重新执行。</div></div>
```

状态持久化的本质，是将恢复任务所需要的数据保存到独立于当前进程生命周期的存储系统中。

这个存储系统可以是 SQLite、PostgreSQL，也可以是满足持久性要求的其他存储服务。

---

## 三、理解四个容易混淆的核心概念

### 3.1 State、Checkpoint、Memory、Log

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:#3b82f615;width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">📚</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>State · 当前状态</strong></p><p class="d-p">描述任务现在拥有什么数据，以及处于什么业务阶段。</p><div class="d-caption">例如：已经检索到5份文档。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:#16a34a15;width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">💾</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Checkpoint · 检查点</strong></p><p class="d-p">保存某个一致执行边界上的状态和恢复信息。</p><div class="d-caption">例如：检索完成，下一步执行分析。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:#8b5cf615;width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🧠</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Memory · 记忆</strong></p><p class="d-p">保存可以在当前或未来任务中复用的信息。</p><div class="d-caption">例如：用户偏好使用中文生成报告。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:#d9770615;width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">📄</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Log · 执行日志</strong></p><p class="d-p">记录任务曾经发生过的事件，用于追踪和排查问题。</p><div class="d-caption">例如：检索工具调用耗时350毫秒。</div></div></div></div>
```

| 概念 | 解决的核心问题 | 主要用途 |
|---|---|---|
| State | 现在是什么状态？ | 任务执行 |
| Checkpoint | 从哪里继续执行？ | 故障恢复 |
| Memory | 未来需要记住什么？ | 信息复用 |
| Log | 之前发生了什么？ | 审计与排查 |

保存了聊天历史，并不意味着实现了断点恢复。

聊天历史可能记录用户说了什么、模型回复了什么，却不一定记录工具是否执行成功、哪个步骤已经提交、下一步应该执行什么。

### 3.2 一个完整的 Checkpoint 应该保存什么？

下面是一个企业 Agent 检查点的概念性设计：

```json
{
  "task_id": "task_1001",
  "tenant_id": "company_001",
  "workflow_version": "1.0",
  "state_version": 3,
  "status": "running",
  "next_node": "generate_report",
  "state": {
    "question": "分析本月销售情况",
    "documents": ["doc_001", "doc_002"],
    "analysis": "销售额同比增长8%"
  },
  "retry_count": 0,
  "token_used": 5200,
  "external_operation_refs": []
}
```

这里的字段不是某个框架的固定规范，而是用于理解企业级检查点设计的教学示例。

| 字段 | 为什么需要 |
|---|---|
| task_id | 唯一识别任务 |
| tenant_id | 区分租户，辅助数据隔离 |
| workflow_version | 避免使用不兼容的工作流恢复 |
| state_version | 辅助并发控制 |
| status | 判断运行、等待、完成或失败 |
| next_node | 确定下一步执行位置 |
| state | 保存业务中间结果 |
| retry_count | 防止无限重试 |
| token_used | 恢复后继续执行预算控制 |
| external_operation_refs | 辅助外部操作对账 |

检查点不是把整个 Python 进程复制到数据库中，而是保存足够的信息，让新的执行器能够重建任务执行上下文。

API 密钥、无关个人信息和不必要的大体积数据，不应直接存入检查点。

## 四、深入理解 Checkpoint 的运行机制

### 4.1 状态持久化的执行循环

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 385" width="100%">

      <rect x="35" y="5" width="210" height="36" rx="5" fill="#3b82f6" fill-opacity=".08" stroke="#3b82f6"></rect>
      <text x="140" y="27" font-size="12" text-anchor="middle" fill="currentColor">启动或恢复任务</text>

      <rect x="35" y="57" width="210" height="36" rx="5" fill="#3b82f6" fill-opacity=".08" stroke="#3b82f6"></rect>
      <text x="140" y="79" font-size="12" text-anchor="middle" fill="currentColor">读取最近一次检查点</text>

      <rect x="35" y="171" width="210" height="36" rx="5" fill="#3b82f6" fill-opacity=".08" stroke="#3b82f6"></rect>
      <text x="140" y="193" font-size="12" text-anchor="middle" fill="currentColor">执行当前节点</text>

      <rect x="35" y="223" width="210" height="36" rx="5" fill="#3b82f6" fill-opacity=".08" stroke="#3b82f6"></rect>
      <text x="140" y="245" font-size="12" text-anchor="middle" fill="currentColor">更新业务状态</text>

      <rect x="35" y="275" width="210" height="36" rx="5" fill="#3b82f6" fill-opacity=".08" stroke="#3b82f6"></rect>
      <text x="140" y="297" font-size="12" text-anchor="middle" fill="currentColor">事务提交状态与下一节点</text>

    <path d="M140 41 V57 M140 93 V108" stroke="#64748b"></path>
    <path d="M140 108 L210 133 L140 158 L70 133 Z" stroke="#d97706" fill="#d97706" fill-opacity=".08"></path>
    <text x="140" y="137" font-size="11" text-anchor="middle" fill="currentColor">任务已完成？</text>
    <path d="M140 158 V171 M140 207 V223 M140 259 V275" stroke="#64748b"></path>
    <text x="151" y="168" font-size="9" fill="currentColor">否</text>
    <path d="M210 133 H276 V165" stroke="#16a34a" fill="none"></path>
    <text x="233" y="125" font-size="10" fill="#16a34a">是</text>
    <rect x="250" y="165" width="80" height="34" rx="5" fill="#16a34a" fill-opacity=".1" stroke="#16a34a"></rect>
    <text x="290" y="186" font-size="11" text-anchor="middle" fill="currentColor">返回结果</text>
    <path d="M140 311 V337 H15 V75 H35" stroke="#16a34a" fill="none"></path>
    <text x="140" y="354" font-size="11" text-anchor="middle" fill="#16a34a">进入下一轮执行</text>
    <path d="M245 189 H315 V75 H245" stroke="#dc2626" stroke-dasharray="4 3" fill="none"></path>
    <text x="276" y="92" font-size="9" text-anchor="middle" fill="#dc2626">未提交时</text>
    <text x="276" y="104" font-size="9" text-anchor="middle" fill="#dc2626">崩溃恢复</text>
  </svg><div class="d-caption">图3：检查点驱动的工作流执行循环。</div></div>
```

将这个过程抽象成伪代码：

```python
state = load_checkpoint(task_id)

while not state.finished:
    result = execute(state.next_node)

    state = update_state(state, result)

    save_checkpoint(state)
```

这已经具备了一个持久化 Agent 执行器的基本思想。

但要用于生产环境，还需要解决事务一致性、并发执行、外部副作用和版本兼容等问题。

### 4.2 为什么保存检查点必须考虑事务？

假设我们将状态更新拆成两次数据库操作：

```python
save_result(result)

# 此时服务器突然崩溃

save_next_node("generate_report")
```

第一次操作成功了，但第二次没有执行。

数据库中的结果已经是最新的，执行位置却仍然指向旧节点。

恢复之后，Agent 可能再次执行已经完成的步骤。

反过来，如果先保存执行位置，再保存结果，就可能出现跳过尚未完成的步骤的问题。

正确的基本思路是将这两项更新放入同一个数据库事务。

```sql
BEGIN;

UPDATE jobs
SET
    result = '分析完成',
    next_node = 'generate_report'
WHERE id = 'task_1001';

COMMIT;
```

这样，业务结果与执行位置要么一起提交，要么一起回滚。

这就是数据库事务的原子性在 Agent 系统中的具体应用。

### 4.3 交互实验：在不同位置发生崩溃

模拟检查点提交与故障恢复
假设 Agent 正在执行第二个节点，选择服务器崩溃的时机。

- 节点执行前崩溃

- 节点执行完成，但事务尚未提交

- 事务提交后崩溃

```widget
<div class="d-box" style=""><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*2);"><span class="d-icon">○</span><div class="d-box d-col" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">读取旧检查点</span></div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*2);"><span class="d-icon">○</span><div class="d-box d-col" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">执行第二个节点</span></div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*2);"><span class="d-icon">○</span><div class="d-box d-col" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">提交新检查点</span></div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*2);"><span class="d-icon">○</span><div class="d-box d-col" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">开始第三个节点</span></div></div></div>
```

---

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">数据库中的检查点</div>
      <div class="d-title" style="font-size:1.28em"></div>
    </div><div class="d-grid-item">
      <div class="d-caption">重启后的执行位置</div>
      <div class="d-title" style="font-size:1.28em"></div>
    </div></div>
```

第二个节点尚未执行，恢复后正常开始执行。

## 五、企业 Agent 最容易踩的坑：重复执行

### 5.1 Checkpoint 能保证工具只执行一次吗？

不能。

假设一个经过人工审批的退款工作流调用了企业退款 API。

```svg
<svg viewBox="0 0 340 275" width="100%">
    <text x="70" y="17" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Agent</text>
    <text x="270" y="17" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">退款服务</text>
    <path d="M70 26 V265 M270 26 V265" stroke="#94a3b8" stroke-dasharray="4 4"></path>
    <path d="M70 52 H270 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" stroke-width="1.5" fill="none"></path>
    <text x="170" y="44" font-size="11" text-anchor="middle" fill="currentColor">请求退款</text>
    <rect x="228" y="63" width="84" height="27" rx="4" stroke="#16a34a" fill="#16a34a" fill-opacity=".1"></rect>
    <text x="270" y="80" font-size="10" text-anchor="middle" fill="#16a34a">退款成功</text>
    <path d="M270 104 H70 l6 -4 m-6 4 l6 4" stroke="#16a34a" fill="none"></path>
    <text x="170" y="96" font-size="10" text-anchor="middle" fill="currentColor">返回成功结果</text>
    <rect x="5" y="117" width="130" height="31" rx="5" fill="#dc2626" fill-opacity=".1" stroke="#dc2626"></rect>
    <text x="70" y="136" font-size="10" text-anchor="middle" fill="#dc2626">保存检查点前崩溃</text>
    <rect x="5" y="165" width="130" height="30" rx="5" fill="#64748b" fill-opacity=".08" stroke="#64748b"></rect>
    <text x="70" y="184" font-size="11" text-anchor="middle" fill="currentColor">恢复旧检查点</text>
    <path d="M70 218 H270 l-6 -4 m6 4 l-6 4" stroke="#dc2626" stroke-width="1.5" fill="none"></path>
    <text x="170" y="210" font-size="11" text-anchor="middle" fill="#dc2626">再次请求退款</text>
    <rect x="211" y="232" width="118" height="30" rx="5" stroke="#dc2626" fill="#dc2626" fill-opacity=".1"></rect>
    <text x="270" y="251" font-size="11" text-anchor="middle" fill="#dc2626">存在重复退款风险</text>
  </svg>
```

图4：本地检查点无法自动保证外部业务操作只执行一次。

退款服务与 Agent 的检查点数据库是两个不同的系统。

Agent 数据库中的事务无法自动撤销退款服务已经执行的操作。

这也是为什么生产级 Agent 不能仅仅依赖 LangGraph 或其他工作流框架提供的持久化能力。

### 5.2 什么是幂等性？

幂等性（Idempotency）是指同一个操作重复执行多次，其预期业务效果与执行一次相同。

例如：

| 操作 | 是否天然具有幂等性 |
|---|---|
| 查询订单详情 | 通常具有 |
| 将订单状态设置为已关闭 | 取决于业务副作用 |
| 账户余额增加100元 | 不具有 |
| 创建一条新工单 | 通常不具有 |
| 发送一封邮件 | 通常不具有 |

对于不具有天然幂等性的操作，可以设计业务幂等键。

```python
idempotency_key = (
    f"refund:{order_id}:{request_id}"
)
```

同一个退款请求在失败重试或者断点恢复时，必须使用相同的幂等键。

由退款服务持久化该标识，并确保同一业务操作不会重复产生资金变动。

仅仅在 Agent 端生成一个字符串，并不能真正实现幂等性。

### 5.3 模拟有无幂等机制的区别

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">业务幂等性实验</div><div class="d-caption">模拟同一笔100元退款请求因故障被重复调用。</div><div class="d-seg" data-sid="c1"><button class="d-seg-btn" type="button" data-sid="c1" data-val="no">无幂等保护</button><button class="d-seg-btn sel" type="button" data-sid="c1" data-val="yes">有幂等保护</button></div><div class="d-row" style=""><span class="d-label">同一请求的调用次数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3 次</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">3</span></div><input type="range" class="d-slider-input" min="1" max="5" step="1" value="3" style="--fill:50.00%" data-sid="c2" aria-label="滑块"/><div class="d-slider-marks"><span class="d-slider-mark" style="left:0%">1次</span><span class="d-slider-mark" style="left:100%">5次</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">第1次请求</span><div style="flex:1;min-width:4px"></div><span style="color:default;font-size:.86em;">执行退款 ¥100</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">🛡️</span><span style="font-size:.86em;">第2次请求</span><div style="flex:1;min-width:4px"></div><span style="color:var(--d-t2);font-size:.86em;">返回已有结果</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">🛡️</span><span style="font-size:.86em;">第3次请求</span><div style="flex:1;min-width:4px"></div><span style="color:var(--d-t2);font-size:.86em;">返回已有结果</span></div><hr class="d-divider"/><div class="d-caption">实际累计退款金额</div><div class="d-title" style="font-size:1.55em">¥100</div><div class="d-caption">教学模拟，不调用真实退款服务。</div></div>
```

### 5.4 其他生产环境常用机制

除了幂等键，还需要了解以下机制。

| 机制 | 主要解决的问题 |
|---|---|
| 状态版本号 | 防止旧执行者覆盖新状态 |
| Lease（租约） | 协调多个 Worker 对任务的执行权 |
| Fencing Token | 防止租约过期的旧执行者继续写入 |
| Transactional Outbox | 原子保存本地状态与待发送事件 |
| 对账机制 | 确认外部操作是否实际成功 |
| 人工介入 | 处理无法安全自动恢复的情况 |

这些机制各自解决不同的问题，并不能相互完全替代。例如 Outbox 能解决本地状态与待发送事件的一致性，但消息消费者通常仍需要去重。

---

## 六、企业案例：可恢复的客服工单 Agent

假设一家电商企业正在建设客服工单处理系统。

业务流程包括接收工单、分析用户问题、生成回复草稿、等待人工审核、完成处理。

人工审核可能持续数小时，期间 Agent 服务可能进行升级或重启。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 340" width="100%">

      <rect x="10" y="8" width="190" height="45" rx="6" fill="#3b82f6" fill-opacity=".08" stroke="#3b82f6"></rect>
      <text x="105" y="26" font-size="12" text-anchor="middle" fill="currentColor">接收工单</text>
      <text x="105" y="42" font-size="10" text-anchor="middle" fill="currentColor">received</text>
      <path d="M200 30 H238" stroke="#16a34a" stroke-dasharray="4 3"></path>

        <path d="M105 53 v20 l-4 -4 m4 4 l4 -4" stroke="#64748b" fill="none"></path>

      <rect x="10" y="73" width="190" height="45" rx="6" fill="#3b82f6" fill-opacity=".08" stroke="#3b82f6"></rect>
      <text x="105" y="91" font-size="12" text-anchor="middle" fill="currentColor">分析问题</text>
      <text x="105" y="107" font-size="10" text-anchor="middle" fill="currentColor">analyzed</text>
      <path d="M200 95 H238" stroke="#16a34a" stroke-dasharray="4 3"></path>

        <path d="M105 118 v20 l-4 -4 m4 4 l4 -4" stroke="#64748b" fill="none"></path>

      <rect x="10" y="138" width="190" height="45" rx="6" fill="#3b82f6" fill-opacity=".08" stroke="#3b82f6"></rect>
      <text x="105" y="156" font-size="12" text-anchor="middle" fill="currentColor">生成回复草稿</text>
      <text x="105" y="172" font-size="10" text-anchor="middle" fill="currentColor">drafted</text>
      <path d="M200 160 H238" stroke="#16a34a" stroke-dasharray="4 3"></path>

        <path d="M105 183 v20 l-4 -4 m4 4 l4 -4" stroke="#64748b" fill="none"></path>

      <rect x="10" y="203" width="190" height="45" rx="6" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
      <text x="105" y="221" font-size="12" text-anchor="middle" fill="currentColor">等待人工审核</text>
      <text x="105" y="237" font-size="10" text-anchor="middle" fill="currentColor">waiting_approval</text>
      <path d="M200 225 H238" stroke="#16a34a" stroke-dasharray="4 3"></path>

        <path d="M105 248 v20 l-4 -4 m4 4 l4 -4" stroke="#64748b" fill="none"></path>

      <rect x="10" y="268" width="190" height="45" rx="6" fill="#3b82f6" fill-opacity=".08" stroke="#3b82f6"></rect>
      <text x="105" y="286" font-size="12" text-anchor="middle" fill="currentColor">完成处理</text>
      <text x="105" y="302" font-size="10" text-anchor="middle" fill="currentColor">completed</text>
      <path d="M200 290 H238" stroke="#16a34a" stroke-dasharray="4 3"></path>

    <rect x="238" y="8" width="96" height="305" rx="7" stroke="#16a34a" fill="#16a34a" fill-opacity=".07"></rect>
    <text x="286" y="28" font-size="11" text-anchor="middle" font-weight="bold" fill="currentColor">状态数据库</text>

      <rect x="245" y="42" width="82" height="32" rx="4" fill="#16a34a" fill-opacity=".1"></rect>
      <text x="286" y="62" font-size="9" text-anchor="middle" fill="currentColor">Checkpoint 1</text>

      <rect x="245" y="95" width="82" height="32" rx="4" fill="#16a34a" fill-opacity=".1"></rect>
      <text x="286" y="115" font-size="9" text-anchor="middle" fill="currentColor">Checkpoint 2</text>

      <rect x="245" y="148" width="82" height="32" rx="4" fill="#16a34a" fill-opacity=".1"></rect>
      <text x="286" y="168" font-size="9" text-anchor="middle" fill="currentColor">Checkpoint 3</text>

      <rect x="245" y="201" width="82" height="32" rx="4" fill="#16a34a" fill-opacity=".1"></rect>
      <text x="286" y="221" font-size="9" text-anchor="middle" fill="currentColor">Checkpoint 4</text>

      <rect x="245" y="254" width="82" height="32" rx="4" fill="#16a34a" fill-opacity=".1"></rect>
      <text x="286" y="274" font-size="9" text-anchor="middle" fill="currentColor">Checkpoint 5</text>

  </svg><div class="d-caption">图5：企业工单工作流在不同执行边界保存检查点。</div></div>
```

| Agent 可以做什么 | Agent 不可以做什么 |
|---|---|
| 分析工单内容 | 擅自修改订单 |
| 生成客服回复草稿 | 绕过人工审批 |
| 保存当前任务进度 | 恢复时绕过权限验证 |
| 从已提交状态继续执行 | 盲目重试资金操作 |
| 提供执行记录 | 读取其他租户的任务 |

尤其需要注意，任务恢复时不能默认之前的用户权限仍然有效。涉及敏感数据和业务操作时，必须重新验证身份、授权范围及审批状态。

## 七、代码实践：从零实现可恢复工作流

### 7.1 实验环境

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 数据库 | SQLite |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 模型调用 | 确定性 Mock |
| 实践时间 | 约20分钟 |

今天不使用 LangGraph，也不使用任何第三方 Agent 框架。

我们的目标是理解持久化执行器的基本原理，而不是学习某个框架的接口。

### 7.2 创建数据库表

首先设计一个最小任务状态表：

```sql
CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY,
    step INTEGER NOT NULL,
    draft TEXT
);
```

字段含义如下：

| 字段 | 含义 |
|---|---|
| id | 任务唯一标识 |
| step | 当前已经提交的执行阶段 |
| draft | 生成的客服回复草稿 |

定义三个状态：

```svg
<svg viewBox="0 0 340 100" width="100%">

      <rect x="5" y="15" width="100" height="65" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".09"></rect>
      <text x="55" y="40" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Step 0</text>
      <text x="55" y="59" font-size="11" text-anchor="middle" fill="currentColor">尚未处理</text>

        <path d="M105 47 h15 l-5 -4 m5 4 l-5 4" stroke="#64748b" fill="none"></path>

      <rect x="120" y="15" width="100" height="65" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".09"></rect>
      <text x="170" y="40" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Step 1</text>
      <text x="170" y="59" font-size="11" text-anchor="middle" fill="currentColor">草稿已保存</text>

        <path d="M220 47 h15 l-5 -4 m5 4 l-5 4" stroke="#64748b" fill="none"></path>

      <rect x="235" y="15" width="100" height="65" rx="6" stroke="#16a34a" fill="#16a34a" fill-opacity=".09"></rect>
      <text x="285" y="40" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Step 2</text>
      <text x="285" y="59" font-size="11" text-anchor="middle" fill="currentColor">任务已完成</text>

  </svg>
```

这里使用整数表示执行位置，是为了降低学习难度。复杂工作流通常需要节点名称、版本号、状态数据以及更丰富的执行元信息。

### 7.3 完整实践源码

创建 `day46.py`：

```python
import sqlite3
import sys
from contextlib import closing

def run(path, job, limit=2):
    with closing(sqlite3.connect(path)) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY,
                step INTEGER NOT NULL,
                draft TEXT
            )
        """)
        db.commit()

        for _ in range(limit):
            with db:
                db.execute("BEGIN IMMEDIATE")

                db.execute(
                    "INSERT OR IGNORE INTO jobs "
                    "VALUES (?, 0, NULL)",
                    (job,)
                )

                step, draft = db.execute(
                    "SELECT step, draft FROM jobs "
                    "WHERE id = ?",
                    (job,)
                ).fetchone()

                # 已完成任务不再重复执行
                if step == 2:
                    return step, draft

                # Step 0 -> Step 1
                if step == 0:
                    # 模拟大模型生成草稿
                    draft = "模拟：请人工核实订单物流"

                # 原子保存结果与执行位置
                db.execute(
                    "UPDATE jobs "
                    "SET step = ?, draft = ? "
                    "WHERE id = ?",
                    (step + 1, draft, job)
                )

            # 离开 with db 后事务已提交
            print("committed", step + 1)

        return step + 1, draft

if __name__ == "__main__":
    print(
        run(
            sys.argv[1],
            sys.argv[2],
            int(sys.argv[3])
            if len(sys.argv) > 3
            else 2
        )
    )
```

### 7.4 逐步理解关键代码

**第一处：初始化任务**

```sql
INSERT OR IGNORE INTO jobs
VALUES (?, 0, NULL)
```

如果任务不存在，则创建初始状态。如果任务已经存在，则保留原来的执行进度。

**第二处：加载检查点**

```python
step, draft = db.execute(
    "SELECT step, draft FROM jobs WHERE id=?",
    (job,)
).fetchone()
```

程序每次运行时都从数据库获取当前执行位置，而不是假定任务一定从第一步开始。

**第三处：原子更新**

```sql
UPDATE jobs
SET step = ?, draft = ?
WHERE id = ?
```

执行位置和业务数据在同一个事务内更新。

**第四处：并发控制**

```python
db.execute("BEGIN IMMEDIATE")
```

SQLite 提前开启写事务，使本实验中的写入操作串行化，避免两个执行者同时推进同一个任务。

不过，这种方式不适合在事务内部执行耗时很长的真实 LLM 调用，因为它可能长时间占用数据库写锁。

**第五处：完成状态检查**

```python
if step == 2:
    return step, draft
```

已经完成的任务直接返回结果，不再继续执行节点。

### 7.5 启动与恢复测试

使用一个新的数据库文件进行测试。

第一次启动，只允许执行一个步骤：

```bash
python day46.py demo.db ticket1 1
```

预期输出：

```text
committed 1
(1, '模拟：请人工核实订单物流')
```

此时进程结束，但任务尚未完成。

第二次启动：

```bash
python day46.py demo.db ticket1
```

预期输出：

```text
committed 2
(2, '模拟：请人工核实订单物流')
```

可以看到，程序没有重新提交 Step 1，而是直接继续执行 Step 2。

第三次启动：

```bash
python day46.py demo.db ticket1
```

预期输出：

```text
(2, '模拟：请人工核实订单物流')
```

没有新的 `committed` 输出，说明已经完成的任务不会继续推进。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><p class="d-p"><strong>本次实际运行测试</strong></p><div style="flex:1;min-width:4px"></div><span class="d-badge">通过</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>首次进程启动</strong></p><div class="d-caption">Step 0 → Step 1</div></div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>第二次独立进程启动</strong></p><div class="d-caption">Step 1 → Step 2</div></div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>第三次独立进程启动</strong></p><div class="d-caption">Step 2 → 直接返回</div></div></div><hr class="d-divider"/><div class="d-caption">实际测试环境：Python 3.13.5。三次独立进程运行均符合预期。本次模拟的是正常退出后的恢复，尚未执行强制杀死进程的故障注入测试。</div></div>
```

### 7.6 交互式工作流模拟

亲手操作一个可恢复的 Agent

Agent 进程

****

持久化检查点
Step

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">○</span><div class="d-box d-col" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;"></span></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">○</span><div class="d-box d-col" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;"></span></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">○</span><div class="d-box d-col" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;"></span></div></div>
```

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <button class="d-btn d-btn-block" type="button"  data-bsid="b1">执行下一步</button>
    </div><div class="d-grid-item">
      <button class="d-btn d-btn-outline d-btn-block" type="button"  data-bsid="b2">模拟进程停止</button>
    </div><div class="d-grid-item">
      <button class="d-btn d-btn-outline d-btn-block" type="button"  data-bsid="b3">重启并恢复</button>
    </div><div class="d-grid-item">
      <button class="d-btn d-btn-ghost d-btn-block" type="button"  data-bsid="b4">重置实验</button>
    </div></div>
```

---

模拟执行日志

这是用于理解状态变化的交互模拟，并非实际数据库进程。

建议你先执行一步，然后停止进程，再点击重启并恢复。观察已经保存的检查点是否发生变化。

---

## 八、从教学 Demo 到企业级执行引擎

### 8.1 为什么不能直接把今天的代码用于生产环境？

虽然我们已经实现了最基本的跨进程恢复，但企业 Agent 还需要处理更多复杂情况。

| 能力 | 本节 Demo | 企业生产系统 |
|---|---|---|
| 状态持久化 | SQLite | 持久化数据库及备份 |
| 断点恢复 | 支持基本恢复 | 完整故障恢复策略 |
| 并发控制 | SQLite 写事务 | 租约、版本控制等 |
| 外部操作幂等 | 未实现 | 必须按业务实现 |
| 人工审批 | 未实现 | 持久化审批生命周期 |
| 工作流版本 | 未实现 | 版本管理与迁移 |
| 租户隔离 | 未实现 | 身份认证与授权 |
| Token 预算 | 未实现 | 持久化计量与限制 |
| 可观测性 | 简单日志 | Trace、指标与审计 |

本节代码的定位是教学用最小执行器，而不是生产级 Agent 运行时。

### 8.2 推荐的企业级持久化架构

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 390" width="100%">
    <rect x="10" y="5" width="320" height="37" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="170" y="28" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">API Gateway / 企业应用</text>
    <path d="M170 42 V57" stroke="#64748b"></path>
    <rect x="10" y="57" width="320" height="40" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".08"></rect>
    <text x="170" y="73" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">任务管理服务</text>
    <text x="170" y="87" font-size="10" text-anchor="middle" fill="currentColor">创建 / 查询 / 取消 / 恢复</text>
    <path d="M170 97 V112" stroke="#64748b"></path>
    <rect x="10" y="112" width="320" height="35" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="170" y="134" font-size="12" text-anchor="middle" fill="currentColor">任务队列 · Queue</text>
    <path d="M170 147 V160 H62 V175 M170 160 V175 M170 160 H278 V175" stroke="#64748b" fill="none"></path>

      <rect x="10" y="175" width="104" height="42" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="62" y="193" font-size="11" text-anchor="middle" fill="currentColor">Worker A</text>
      <text x="62" y="207" font-size="9" text-anchor="middle" fill="currentColor">Agent Runtime</text>
      <path d="M62 217 V232 H170 V245" stroke="#64748b" fill="none"></path>

      <rect x="118" y="175" width="104" height="42" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="170" y="193" font-size="11" text-anchor="middle" fill="currentColor">Worker B</text>
      <text x="170" y="207" font-size="9" text-anchor="middle" fill="currentColor">Agent Runtime</text>
      <path d="M170 217 V232 H170 V245" stroke="#64748b" fill="none"></path>

      <rect x="226" y="175" width="104" height="42" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="278" y="193" font-size="11" text-anchor="middle" fill="currentColor">Worker C</text>
      <text x="278" y="207" font-size="9" text-anchor="middle" fill="currentColor">Agent Runtime</text>
      <path d="M278 217 V232 H170 V245" stroke="#64748b" fill="none"></path>

    <rect x="10" y="245" width="320" height="67" rx="6" stroke="#16a34a" fill="#16a34a" fill-opacity=".07"></rect>
    <text x="170" y="264" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">持久化与协调层</text>

      <rect x="18" y="275" width="96" height="25" rx="4" fill="#16a34a" fill-opacity=".12"></rect>
      <text x="66" y="291" font-size="10" text-anchor="middle" fill="currentColor">Checkpoint</text>

      <rect x="122" y="275" width="96" height="25" rx="4" fill="#16a34a" fill-opacity=".12"></rect>
      <text x="170" y="291" font-size="10" text-anchor="middle" fill="currentColor">任务租约</text>

      <rect x="226" y="275" width="96" height="25" rx="4" fill="#16a34a" fill-opacity=".12"></rect>
      <text x="274" y="291" font-size="10" text-anchor="middle" fill="currentColor">版本控制</text>

    <path d="M170 312 V327" stroke="#64748b"></path>
    <rect x="10" y="327" width="320" height="45" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="170" y="345" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">持久化基础设施</text>
    <text x="170" y="360" font-size="10" text-anchor="middle" fill="currentColor">PostgreSQL / Redis / 对象存储</text>
  </svg><div class="d-caption">图6：企业级持久化 Agent 的概念架构，具体组件应根据业务规模选择。</div></div>
```

采用这种架构后，Worker A 执行到一半发生故障，Worker B 可以在获得合法执行权后，读取持久化检查点并继续任务。

这也是为什么企业级 Agent 通常不应将全部任务状态绑定到某一个服务实例。

### 8.3 检查点的保存粒度如何选择？

保存得越频繁，不一定越好。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>高频保存</strong>

      <svg viewBox="0 0 145 70" width="100%">
        <path d="M8 30 H137" stroke="#64748b"></path>

          <circle cx="10" cy="30" r="4" fill="#16a34a"></circle>

          <circle cx="28" cy="30" r="4" fill="#16a34a"></circle>

          <circle cx="46" cy="30" r="4" fill="#16a34a"></circle>

          <circle cx="64" cy="30" r="4" fill="#16a34a"></circle>

          <circle cx="82" cy="30" r="4" fill="#16a34a"></circle>

          <circle cx="100" cy="30" r="4" fill="#16a34a"></circle>

          <circle cx="118" cy="30" r="4" fill="#16a34a"></circle>

          <circle cx="136" cy="30" r="4" fill="#16a34a"></circle>

        <text x="72" y="52" font-size="10" text-anchor="middle" fill="currentColor">每个小步骤保存</text>
      </svg>
      <div class="d-caption">恢复时重复执行较少，但存储与写入开销较高。</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>低频保存</strong>

      <svg viewBox="0 0 145 70" width="100%">
        <path d="M8 30 H137" stroke="#64748b"></path>

          <circle cx="10" cy="30" r="4" fill="#16a34a"></circle>

          <circle cx="28" cy="30" r="4" fill="#94a3b8"></circle>

          <circle cx="46" cy="30" r="4" fill="#94a3b8"></circle>

          <circle cx="64" cy="30" r="4" fill="#94a3b8"></circle>

          <circle cx="82" cy="30" r="4" fill="#94a3b8"></circle>

          <circle cx="100" cy="30" r="4" fill="#94a3b8"></circle>

          <circle cx="118" cy="30" r="4" fill="#94a3b8"></circle>

          <circle cx="136" cy="30" r="4" fill="#16a34a"></circle>

        <text x="72" y="52" font-size="10" text-anchor="middle" fill="currentColor">阶段性保存</text>
      </svg>
      <div class="d-caption">写入开销较低，但故障后可能重复执行更多任务。</div>
    </div>
  </div></div>
```

一般应优先考虑在昂贵的模型调用完成后、重要工具调用边界、人工审批前后、业务阶段切换时以及任务结束时保存状态。

涉及外部副作用时，仍然需要独立设计幂等和对账机制。

## 九、每日作业

```widget
<div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">第46课作业清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5</div></div>
```

提交作业自查记录

目前尚未收到本节课的作业，不标记为学习完成。

## 十、课后自测

```widget
<div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">知识掌握测试</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5 已答</div></div>
```

提交并查看答案

## 十一、本节知识总结

```svg
<svg viewBox="0 0 340 320" width="100%">
    <rect x="65" y="5" width="210" height="36" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
    <text x="170" y="27" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Agent 状态持久化</text>
    <path d="M170 41 V57 H85 V70 M170 57 H255 V70" stroke="#64748b" fill="none"></path>

      <rect x="5" y="70" width="160" height="112" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".05"></rect>
      <text x="85" y="89" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">保存什么</text>

        <rect x="15" y="99" width="140" height="21" rx="4" fill="#3b82f6" fill-opacity=".1"></rect>
        <text x="85" y="113" font-size="11" text-anchor="middle" fill="currentColor">业务状态</text>

        <rect x="15" y="124" width="140" height="21" rx="4" fill="#3b82f6" fill-opacity=".1"></rect>
        <text x="85" y="138" font-size="11" text-anchor="middle" fill="currentColor">执行位置</text>

        <rect x="15" y="149" width="140" height="21" rx="4" fill="#3b82f6" fill-opacity=".1"></rect>
        <text x="85" y="163" font-size="11" text-anchor="middle" fill="currentColor">工作流版本</text>

      <rect x="175" y="70" width="160" height="112" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".05"></rect>
      <text x="255" y="89" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">如何保存</text>

        <rect x="185" y="99" width="140" height="21" rx="4" fill="#8b5cf6" fill-opacity=".1"></rect>
        <text x="255" y="113" font-size="11" text-anchor="middle" fill="currentColor">Checkpoint</text>

        <rect x="185" y="124" width="140" height="21" rx="4" fill="#8b5cf6" fill-opacity=".1"></rect>
        <text x="255" y="138" font-size="11" text-anchor="middle" fill="currentColor">数据库事务</text>

        <rect x="185" y="149" width="140" height="21" rx="4" fill="#8b5cf6" fill-opacity=".1"></rect>
        <text x="255" y="163" font-size="11" text-anchor="middle" fill="currentColor">状态版本控制</text>

      <rect x="5" y="192" width="160" height="112" rx="6" stroke="#16a34a" fill="#16a34a" fill-opacity=".05"></rect>
      <text x="85" y="211" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">如何恢复</text>

        <rect x="15" y="221" width="140" height="21" rx="4" fill="#16a34a" fill-opacity=".1"></rect>
        <text x="85" y="235" font-size="11" text-anchor="middle" fill="currentColor">加载检查点</text>

        <rect x="15" y="246" width="140" height="21" rx="4" fill="#16a34a" fill-opacity=".1"></rect>
        <text x="85" y="260" font-size="11" text-anchor="middle" fill="currentColor">校验版本与权限</text>

        <rect x="15" y="271" width="140" height="21" rx="4" fill="#16a34a" fill-opacity=".1"></rect>
        <text x="85" y="285" font-size="11" text-anchor="middle" fill="currentColor">继续未完成步骤</text>

      <rect x="175" y="192" width="160" height="112" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".05"></rect>
      <text x="255" y="211" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">如何保证安全</text>

        <rect x="185" y="221" width="140" height="21" rx="4" fill="#d97706" fill-opacity=".1"></rect>
        <text x="255" y="235" font-size="11" text-anchor="middle" fill="currentColor">业务幂等</text>

        <rect x="185" y="246" width="140" height="21" rx="4" fill="#d97706" fill-opacity=".1"></rect>
        <text x="255" y="260" font-size="11" text-anchor="middle" fill="currentColor">并发控制</text>

        <rect x="185" y="271" width="140" height="21" rx="4" fill="#d97706" fill-opacity=".1"></rect>
        <text x="255" y="285" font-size="11" text-anchor="middle" fill="currentColor">对账与人工介入</text>

  </svg>
```

本节课最重要的三个认知是：

**持久化不等于记忆。** 持久化执行状态的目的是让任务可以恢复，记忆的主要目的是让信息可以复用。

**断点恢复不等于恰好执行一次。** 外部业务操作可能因为故障恢复而被重复调用，必须考虑幂等性。

**检查点不等于分布式事务。** 保存 Agent 状态并不能自动保证所有外部业务系统的数据一致性。

理解这三点之后，你就能够更深入地理解 Agent 框架为什么需要 Checkpointer、Durable Execution 和 Human-in-the-loop 等机制。

## 十二、参考资料

```widget
<div class="d-box" style=""><div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="https://www.sqlite.org/lang_transaction.html" target="_blank" rel="noopener">SQLite — Transaction</a></strong></p><div class="d-caption">事务类型、读写事务、BEGIN IMMEDIATE 与提交机制。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="https://docs.python.org/3.11/library/sqlite3.html" target="_blank" rel="noopener">Python 3.11 — sqlite3</a></strong></p><div class="d-caption">SQLite 数据库连接、事务管理和 Python 标准库接口。</div></div></div></div>
```

本课未使用变化频繁的第三方 SDK。以上为官方延伸阅读资料，本次未实时访问网页；实践代码已经通过本地运行验证。
