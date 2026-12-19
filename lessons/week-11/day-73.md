---
lesson: 73
week: 11
day: 3
title: "企业 Agent 的数据库与消息系统设计"
duration: "70分钟"
license: CC-BY-NC-SA-4.0
---
# 第 73 课：企业 Agent 的数据库与消息系统设计
上一课，我们学习了任务队列、Worker、任务状态机、失败重试和幂等性，并使用 SQLite 实现了一个持久化任务队列。

今天，我们继续解决一个企业级 Agent 系统的核心架构问题：

**Agent 运行过程中产生的各种数据，应该存在哪里？不同存储系统之间，又该如何保证数据的一致性？**

这节课不仅适用于 Agent 开发，也适用于传统微服务、分布式系统以及大模型网关的架构设计。

## 一、学习目标

| 学习目标 | 时间 |
|---|---|
| 理解企业 Agent 的数据分类及存储选型 | 20分钟 |
| 掌握双写一致性、Transactional Outbox 和消费幂等原理 | 25分钟 |
| 使用 Python + SQLite 实现可靠事件投递 | 25分钟 |

## 二、为什么 Agent 系统需要不同的存储系统？

假设我们正在开发一个企业级 Agent 平台，支持知识库问答、数据分析、工单处理、定时任务和人工审批。

当用户发起一次任务时，整个系统可能产生十几种不同的数据。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 340" width="100%">
    <rect x="100" y="5" width="140" height="36" rx="7" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></rect>
    <text x="170" y="27" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">企业 Agent Runtime</text>
    <path d="M170 41 V55 M85 55 H255 M85 55 V70 M255 55 V70 M170 55 V302 M85 152 H255 M85 152 V165 M255 152 V165 M85 247 H255 M85 247 V260 M255 247 V260" stroke="#94a3b8" fill="none"></path>

      <rect x="5" y="70" width="150" height="76" rx="7" stroke="#2563eb" fill="#2563eb" fill-opacity=".06"></rect>
      <text x="80" y="91" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">关系型数据库</text>
      <text x="80" y="110" text-anchor="middle" font-size="10" fill="currentColor">任务 · 用户 · 审批</text>
      <text x="80" y="129" text-anchor="middle" font-size="10" fill="#2563eb">PostgreSQL</text>

      <rect x="185" y="70" width="150" height="76" rx="7" stroke="#dc2626" fill="#dc2626" fill-opacity=".06"></rect>
      <text x="260" y="91" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">缓存系统</text>
      <text x="260" y="110" text-anchor="middle" font-size="10" fill="currentColor">热点数据 · 限流</text>
      <text x="260" y="129" text-anchor="middle" font-size="10" fill="#dc2626">Redis</text>

      <rect x="5" y="165" width="150" height="76" rx="7" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".06"></rect>
      <text x="80" y="186" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">向量检索系统</text>
      <text x="80" y="205" text-anchor="middle" font-size="10" fill="currentColor">Embedding · 检索</text>
      <text x="80" y="224" text-anchor="middle" font-size="10" fill="#7c3aed">pgvector / Milvus</text>

      <rect x="185" y="165" width="150" height="76" rx="7" stroke="#d97706" fill="#d97706" fill-opacity=".06"></rect>
      <text x="260" y="186" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">消息系统</text>
      <text x="260" y="205" text-anchor="middle" font-size="10" fill="currentColor">任务 · 事件 · 通知</text>
      <text x="260" y="224" text-anchor="middle" font-size="10" fill="#d97706">RabbitMQ / Kafka</text>

      <rect x="5" y="260" width="150" height="76" rx="7" stroke="#059669" fill="#059669" fill-opacity=".06"></rect>
      <text x="80" y="281" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">对象存储</text>
      <text x="80" y="300" text-anchor="middle" font-size="10" fill="currentColor">PDF · 图片 · 报告</text>
      <text x="80" y="319" text-anchor="middle" font-size="10" fill="#059669">S3 / MinIO</text>

      <rect x="185" y="260" width="150" height="76" rx="7" stroke="#0891b2" fill="#0891b2" fill-opacity=".06"></rect>
      <text x="260" y="281" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">可观测性存储</text>
      <text x="260" y="300" text-anchor="middle" font-size="10" fill="currentColor">日志 · Trace · 指标</text>
      <text x="260" y="319" text-anchor="middle" font-size="10" fill="#0891b2">Loki / Tempo 等</text>

  </svg><div class="d-caption">图1：企业 Agent 系统的六类数据存储职责。并不意味着每个项目都必须部署六套组件。</div></div>
```

不同的存储系统之所以存在，本质上是因为不同的数据具有不同的访问模式、一致性要求、生命周期和性能要求。

例如：

| 数据 | 主要要求 | 推荐存储 |
|---|---|---|
| 用户与权限 | 一致性、事务 | PostgreSQL |
| Agent 任务状态 | 持久化、可恢复 | PostgreSQL |
| Token 消耗账本 | 准确性、可审计 | PostgreSQL |
| 模型响应缓存 | 快速读取、TTL | Redis |
| 知识库向量 | 相似度检索 | pgvector |
| 待执行任务 | 异步消费 | 消息队列 |
| PDF、生成报告 | 大文件存储 | 对象存储 |
| 调用链路 | 可观测、排障 | Trace 存储 |
| 系统性能指标 | 时间序列聚合 | Prometheus 等 |

**存储选型不是技术堆砌，而是根据数据特征选择合适的工具。**

## 三、六类存储系统的底层原理

### 3.1 关系型数据库：保存业务事实

```widget
<div class="d-row" style="align-items:center;"><div class="d-box" style=""><p class="d-p">**</p><p class="d-p">**</p><div class="d-caption">关系型数据库 · 企业业务事实的主要存储</div></div></div>
```

关系型数据库的核心优势并不只是能够执行 SQL，而是能够通过事务、约束、索引和并发控制维护业务数据的正确性。

例如，Agent 执行任务时需要扣减用户的 Token 额度，并记录一笔消费明细。

如果额度扣减成功，但是消费明细写入失败，就会产生无法审计的消费记录。

数据库事务可以将相关操作组织成一个原子操作。

```sql
BEGIN;

UPDATE quotas
SET used_tokens = used_tokens + 1000
WHERE user_id = 'user-001';

INSERT INTO usage_ledger (
    user_id, tokens
)
VALUES ('user-001', 1000);

COMMIT;
```

如果事务中的某个操作失败，可以回滚整个事务。

实际生产环境还需要考虑额度校验、并发竞争、消费记录唯一标识以及模型调用与账本之间的一致性。

### ACID 是什么？

| 属性 | 含义 | Agent 场景 |
|---|---|---|
| Atomicity 原子性 | 一组操作全部成功或全部回滚 | 额度与账本同步更新 |
| Consistency 一致性 | 事务维护已定义的数据约束 | 消费记录不能重复 |
| Isolation 隔离性 | 控制并发事务之间的影响 | 多任务并发扣减额度 |
| Durability 持久性 | 已提交的数据按数据库保证持久保存 | 服务重启后恢复任务 |

注意：数据库事务并不能自动保证业务逻辑正确。错误的业务规则，即使放在事务中，也可能产生错误的结果。

### 3.2 Redis：加速访问，而不是替代所有数据库

Redis 主要通过内存数据结构提供低延迟的数据访问能力，也支持多种持久化机制。

在 Agent 系统中，适合承担热点缓存、限流计数、临时会话状态、短期协调数据等职责。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 195" width="100%">

      <rect x="5" y="15" width="100" height="38" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="55" y="38" text-anchor="middle" font-size="12" fill="currentColor">Agent API</text>

      <rect x="125" y="15" width="100" height="38" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="175" y="38" text-anchor="middle" font-size="12" fill="currentColor">Redis 缓存</text>

      <rect x="125" y="125" width="100" height="38" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="175" y="148" text-anchor="middle" font-size="12" fill="currentColor">PostgreSQL</text>

    <path d="M105 28 H125 M125 43 H105 M175 53 V125 M195 125 V53" stroke="#64748b" fill="none"></path>
    <text x="237" y="28" font-size="11" fill="#059669">缓存命中</text>
    <text x="237" y="43" font-size="10" fill="currentColor">直接返回</text>
    <text x="165" y="89" font-size="10" text-anchor="end" fill="currentColor">未命中</text>
    <text x="205" y="89" font-size="10" fill="currentColor">回填缓存</text>
    <text x="175" y="182" text-anchor="middle" font-size="11" fill="currentColor">数据库保存权威业务记录</text>
  </svg><div class="d-caption">图2：Cache Aside 缓存模式。</div></div>
```

例如，查询用户的模型配置时，优先读取 Redis，未命中时再查询数据库，并将结果写回缓存。

但是，如果 Redis 中的权限信息已经过期，而用户的权限实际上已经被撤销，Agent 就可能发生越权操作。

因此，涉及审批、权限、余额等关键业务判断时，必须根据业务要求设计可靠的一致性策略，而不是盲目信任缓存。

### 3.3 向量数据库：解决语义检索问题

传统数据库擅长精确匹配。

```sql
SELECT *
FROM documents
WHERE title = '员工报销制度';
```

但用户可能提出这样的问题：

> 出差住酒店花了800元，公司能报销多少？

文档中未必出现完全相同的句子。

向量检索系统通过比较文本 Embedding 的相似度，寻找语义上相关的内容。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 210" width="100%">
    <path d="M25 15 V185 H325" stroke="#94a3b8" fill="none"></path>
    <ellipse cx="240" cy="55" rx="73" ry="42" fill="#2563eb" fill-opacity=".07" stroke="#2563eb" stroke-dasharray="4 3"></ellipse>
    <ellipse cx="85" cy="135" rx="48" ry="35" fill="#059669" fill-opacity=".07" stroke="#059669" stroke-dasharray="4 3"></ellipse>
    <ellipse cx="250" cy="150" rx="54" ry="27" fill="#d97706" fill-opacity=".07" stroke="#d97706" stroke-dasharray="4 3"></ellipse>

      <circle cx="215" cy="39" r="4" fill="#64748b"></circle>
      <text x="215" y="31" text-anchor="middle" font-size="10" fill="currentColor">差旅报销</text>

      <circle cx="265" cy="72" r="4" fill="#64748b"></circle>
      <text x="265" y="64" text-anchor="middle" font-size="10" fill="currentColor">住宿标准</text>

      <circle cx="208" cy="78" r="4" fill="#64748b"></circle>
      <text x="208" y="70" text-anchor="middle" font-size="10" fill="currentColor">酒店费用</text>

      <circle cx="62" cy="120" r="4" fill="#64748b"></circle>
      <text x="62" y="112" text-anchor="middle" font-size="10" fill="currentColor">年假制度</text>

      <circle cx="102" cy="150" r="4" fill="#64748b"></circle>
      <text x="102" y="142" text-anchor="middle" font-size="10" fill="currentColor">考勤管理</text>

      <circle cx="225" cy="142" r="4" fill="#64748b"></circle>
      <text x="225" y="134" text-anchor="middle" font-size="10" fill="currentColor">采购审批</text>

      <circle cx="275" cy="164" r="4" fill="#64748b"></circle>
      <text x="275" y="156" text-anchor="middle" font-size="10" fill="currentColor">供应商管理</text>

    <circle cx="245" cy="45" r="6" fill="#dc2626"></circle>
    <path d="M245 45 L215 39 M245 45 L265 72 M245 45 L208 78" stroke="#dc2626" stroke-dasharray="3 3"></path>
    <text x="245" y="17" text-anchor="middle" font-size="11" fill="#dc2626">用户问题</text>
  </svg><div class="d-caption">图3：语义相似度的二维示意。真实 Embedding 通常具有更高维度。</div></div>
```

向量数据库并不保证检索结果一定正确，也不能替代业务权限检查。

企业知识库仍然需要文档版本、租户标识、访问权限、来源引用和删除同步机制。

对于中小型 Agent 系统，可以优先考虑 PostgreSQL + pgvector，而不必一开始就部署独立的向量数据库集群。

### 3.4 消息系统：让不同服务异步协作

消息系统主要解决服务之间的异步通信问题。

这里需要区分两个概念：

- **Command（命令）**：要求某个服务执行操作，例如 `GenerateReport`。
- **Event（事件）**：描述已经发生的事实，例如 `ReportGenerated`。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">命令：要求执行某个操作</div><div class="d-row" style="align-items:center;"><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">API</p></div><span class="d-icon" style="color:var(--d-t2);">→</span><div class="d-box d-col d-center" style="background:var(--d-panel2);border-radius:6px;flex:2 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">GenerateReport</span></div><span class="d-icon" style="color:var(--d-t2);">→</span><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">Worker</p></div></div><hr class="d-divider"/><div class="d-caption">事件：通知多个服务某件事已经发生</div><svg viewBox="0 0 330 125" width="100%">
    <rect x="2" y="42" width="78" height="35" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
    <text x="41" y="64" text-anchor="middle" font-size="11" fill="currentColor">Worker</text>
    <path d="M80 59 H100" stroke="#64748b"></path>
    <rect x="100" y="42" width="115" height="35" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
    <text x="157" y="64" font-size="10" text-anchor="middle" fill="currentColor">ReportGenerated</text>
    <path d="M215 59 H230 V20 H245 M230 59 H245 M230 59 V101 H245" stroke="#64748b" fill="none"></path>

      <rect x="245" y="4" width="83" height="32" rx="4" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="286" y="24" text-anchor="middle" font-size="11" fill="currentColor">通知服务</text>

      <rect x="245" y="45" width="83" height="32" rx="4" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="286" y="65" text-anchor="middle" font-size="11" fill="currentColor">审计服务</text>

      <rect x="245" y="86" width="83" height="32" rx="4" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="286" y="106" text-anchor="middle" font-size="11" fill="currentColor">统计服务</text>

  </svg></div>
```

命令通常具有明确的执行目标，而事件可以被多个相互独立的服务消费。

这就是事件驱动架构的重要思想之一。

### 3.5 对象存储：保存大型非结构化数据

Agent 经常需要处理 PDF、Excel、图片、音频、视频和生成的报告。

如果将所有文件直接存入关系型数据库，可能增加数据库备份、迁移和 I/O 压力。

一种常见设计是：

| PostgreSQL | 对象存储 |
|---|---|
| 文件 ID | 文件实际内容 |
| 文件名称 | PDF、Excel、图片 |
| 租户 ID | 原始文档 |
| 文件大小 | 生成的报告 |
| Object Key | 大型中间产物 |
| 权限与版本 | 文件对象版本 |

数据库保存文件的业务元数据，对象存储保存文件内容。

访问文件时，应用层先进行权限验证，再提供文件访问能力。不能仅仅因为用户知道 Object Key，就允许其读取文件。

### 3.6 可观测性存储：理解 Agent 实际做了什么

企业 Agent 不能只是返回一个答案，还需要回答以下问题：

这个答案调用了什么模型？使用了多少 Token？检索了哪些文档？执行了哪些工具？为什么失败？耗时主要发生在哪个环节？

| 数据类型 | 主要作用 |
|---|---|
| Logs | 记录具体执行事件 |
| Metrics | 统计成功率、延迟、成本 |
| Traces | 串联完整调用链 |
| Audit Logs | 记录具有业务和安全意义的操作 |

特别需要注意，普通运行日志不应该被直接视为可靠的审计账本。审计数据需要额外考虑完整性、访问权限、保留期限及防篡改机制。

## 四、数据库与消息系统之间的一致性问题

这是今天最重要的知识点。

### 4.1 什么是双写问题？

假设用户提交一个 Agent 任务，API Server 需要完成两件事情：

第一，在 PostgreSQL 中创建任务记录。

第二，向消息队列发送任务消息。

最直接的代码可能是：

```python
def create_task(prompt):
    task_id = database.insert_task(prompt)
    message_queue.publish(task_id)
    return task_id
```

看起来没有问题，但实际上，这两个操作分别发生在不同的系统中。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 220" width="100%">

      <rect x="5" y="5" width="100" height="30" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="55" y="24" text-anchor="middle" font-size="10" fill="currentColor">API Server</text>
      <path d="M55 35 V210" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="120" y="5" width="100" height="30" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="170" y="24" text-anchor="middle" font-size="10" fill="currentColor">Database</text>
      <path d="M170 35 V210" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="235" y="5" width="100" height="30" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="285" y="24" text-anchor="middle" font-size="10" fill="currentColor">Message Queue</text>
      <path d="M285 35 V210" stroke="#94a3b8" stroke-dasharray="4 4"></path>

    <path d="M55 65 H170 M170 95 H55" stroke="#059669" fill="none"></path>
    <text x="112" y="58" text-anchor="middle" font-size="10" fill="currentColor">INSERT task</text>
    <text x="112" y="88" text-anchor="middle" font-size="10" fill="#059669">COMMIT 成功</text>
    <rect x="5" y="115" width="100" height="30" rx="4" stroke="#dc2626" fill="#dc2626" fill-opacity=".1"></rect>
    <text x="55" y="134" font-size="11" text-anchor="middle" fill="#dc2626">进程崩溃</text>
    <path d="M55 158 H285" stroke="#dc2626" stroke-dasharray="4 4"></path>
    <text x="170" y="151" text-anchor="middle" font-size="10" fill="#dc2626">消息未发送</text>
    <rect x="110" y="180" width="220" height="30" rx="4" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
    <text x="220" y="199" font-size="11" text-anchor="middle" fill="currentColor">任务永久停留在 PENDING？</text>
  </svg><div class="d-caption">图4：数据库提交成功后、消息发送前发生故障。</div></div>
```

数据库中存在任务，但是消息队列没有收到任务，Worker 就可能永远不会执行它。

反过来，如果先发送消息，再提交数据库事务，也可能出现 Worker 收到消息，却找不到任务记录的情况。

这就是分布式系统中的 **Dual Write Problem（双写问题）**。AWS 的官方架构指南也将其列为 Transactional Outbox 模式所要解决的核心问题。

### 4.2 交互实验：观察双写失败

双写故障模拟器
执行顺序

- 先写数据库，再发送消息

- 先发送消息，再写数据库

故障发生位置

- 第一个操作之前崩溃

- 两个操作之间崩溃

- 无故障

---

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"></div>
```

改变执行顺序，并不能从根本上消除两个系统之间的故障窗口。

## 五、Transactional Outbox：事务发件箱模式

### 5.1 核心思想

既然无法简单地将数据库和消息队列放入同一个本地事务，那么我们可以改变设计：

**不直接向消息队列发送消息，而是在创建业务记录的同时，将待发送事件写入同一个数据库。**

```svg
<svg viewBox="0 0 340 310" width="100%">
    <rect x="105" y="5" width="130" height="33" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
    <text x="170" y="26" font-size="12" text-anchor="middle" fill="currentColor">Agent API</text>
    <path d="M170 38 V60" stroke="#64748b"></path>
    <rect x="10" y="60" width="320" height="105" rx="8" stroke="#059669" fill="#059669" fill-opacity=".05"></rect>
    <text x="170" y="79" font-size="12" text-anchor="middle" font-weight="bold" fill="currentColor">同一个数据库事务</text>
    <rect x="22" y="92" width="140" height="45" rx="5" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
    <rect x="178" y="92" width="140" height="45" rx="5" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
    <text x="92" y="110" text-anchor="middle" font-size="12" fill="currentColor">tasks 表</text>
    <text x="92" y="126" text-anchor="middle" font-size="10" fill="currentColor">创建任务</text>
    <text x="248" y="110" text-anchor="middle" font-size="12" fill="currentColor">outbox 表</text>
    <text x="248" y="126" text-anchor="middle" font-size="10" fill="currentColor">保存待发送事件</text>
    <text x="170" y="155" font-size="10" text-anchor="middle" fill="#059669">同时提交或同时回滚</text>
    <path d="M248 165 V185" stroke="#64748b"></path>
    <rect x="183" y="185" width="130" height="33" rx="5" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
    <text x="248" y="206" text-anchor="middle" font-size="11" fill="currentColor">Outbox Publisher</text>
    <path d="M248 218 V237" stroke="#64748b"></path>
    <rect x="183" y="237" width="130" height="32" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="248" y="257" text-anchor="middle" font-size="11" fill="currentColor">Message Broker</text>
    <path d="M183 253 H145" stroke="#64748b"></path>
    <rect x="15" y="237" width="130" height="32" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
    <text x="80" y="257" text-anchor="middle" font-size="11" fill="currentColor">Agent Worker</text>
    <text x="170" y="293" text-anchor="middle" font-size="11" fill="currentColor">异步投递 · 失败重试 · 消费幂等</text>
  </svg>
```

图5：Transactional Outbox 架构。

数据库事务内部只执行数据库操作：

```sql
BEGIN;

INSERT INTO tasks (...);

INSERT INTO outbox (...);

COMMIT;
```

另一个独立的 Publisher 负责读取已经提交的 Outbox 记录，并将事件发送到消息队列。

即使 Publisher 崩溃，只要待发送事件仍然存在，就可以在恢复后继续处理。

AWS 官方指南介绍了通过 Outbox 表或 CDC（Change Data Capture，变更数据捕获）实现这一模式的方法，同时指出消费者需要处理重复消息。

### 5.2 Outbox 解决了什么，又没有解决什么？

| 问题 | Outbox 能否解决 |
|---|---|
| 任务创建后没有持久化待发送事件 | 可以 |
| 数据库回滚但事件已经发送 | 按正确实现可以避免 |
| Publisher 崩溃后恢复发送 | 可以设计实现 |
| 消息重复投递 | 不能单独消除 |
| 外部业务操作重复执行 | 需要业务幂等 |
| 所有服务之间立即一致 | 不能保证 |
| 任意故障下消息必然送达 | 不能无条件保证 |

Outbox 的重要价值是将一个难以恢复的双写问题，转换成一个可以持久化、重试和监控的消息投递问题。

### 5.3 最终一致性

使用 Outbox 后，数据库任务创建成功与 Worker 收到消息之间，可能存在一定时间差。

这是一种最终一致性的设计。

但最终一致性并不是允许系统无限期地处于错误状态。系统仍需要设置重试机制、积压告警、失败处理和人工修复流程。

## 六、Transactional Inbox：解决重复消费

考虑另一种故障：

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 180" width="100%">

      <rect x="5" y="5" width="100" height="30" rx="4" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="55" y="24" text-anchor="middle" font-size="11" fill="currentColor">Publisher</text>
      <path d="M55 35 V175" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="120" y="5" width="100" height="30" rx="4" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="170" y="24" text-anchor="middle" font-size="11" fill="currentColor">Broker</text>
      <path d="M170 35 V175" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="235" y="5" width="100" height="30" rx="4" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="285" y="24" text-anchor="middle" font-size="11" fill="currentColor">Outbox DB</text>
      <path d="M285 35 V175" stroke="#94a3b8" stroke-dasharray="4 4"></path>

    <path d="M55 55 H170 M170 80 H55" stroke="#059669"></path>
    <text x="112" y="49" text-anchor="middle" font-size="10" fill="currentColor">发送 event-001</text>
    <text x="112" y="74" text-anchor="middle" font-size="10" fill="#059669">发送成功</text>
    <rect x="10" y="94" width="90" height="26" rx="4" stroke="#dc2626" fill="#dc2626" fill-opacity=".08"></rect>
    <text x="55" y="111" font-size="11" text-anchor="middle" fill="#dc2626">进程崩溃</text>
    <path d="M55 133 H285" stroke="#dc2626" stroke-dasharray="4 4"></path>
    <text x="170" y="127" text-anchor="middle" font-size="10" fill="#dc2626">未标记已发送</text>
    <path d="M55 163 H170" stroke="#d97706"></path>
    <text x="112" y="157" text-anchor="middle" font-size="10" fill="#d97706">恢复后重复发送</text>
  </svg><div class="d-caption">图6：消息已发送，但 Publisher 尚未更新 Outbox 状态时崩溃。</div></div>
```

这时，同一个事件可能被发送两次。

消费者可以维护一张 Inbox 表：

```sql
CREATE TABLE inbox (
    event_id TEXT PRIMARY KEY,
    processed_at TIMESTAMP
);
```

消费消息时，在同一个本地事务中完成：

1. 插入事件 ID，利用唯一约束识别重复事件。
2. 如果是首次处理，执行业务数据库更新。
3. 提交事务后，再确认消息消费。

如果业务操作失败，Inbox 记录也必须一起回滚，否则下一次重试时，系统可能错误地认为事件已经处理完成。

对于外部支付、发送邮件等无法纳入本地事务的操作，还需要外部系统提供幂等标识或可靠的状态核对机制。

## 七、企业案例：Agent 模型网关的 Token 计费

结合大模型网关的设计，我们可以进一步理解这些机制的实际价值。

假设 Agent 执行一次任务，调用模型后产生以下用量：

```widget
<div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
      <div class="d-caption">输入 Token</div>
      <div class="d-title" style="font-size:1.28em">2,400</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
      <div class="d-caption">输出 Token</div>
      <div class="d-title" style="font-size:1.28em">600</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
      <div class="d-caption">总消耗</div>
      <div class="d-title" style="font-size:1.28em">3,000</div>
    </div>
  </div></div>
```

模型网关需要更新用户的月度额度、记录消费账本、通知统计系统，并支持后续审计。

```svg
<svg viewBox="0 0 340 300" width="100%">

      <rect x="85" y="5" width="170" height="32" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
      <text x="170" y="25" font-size="12" text-anchor="middle" fill="currentColor">Agent Runtime</text>

      <rect x="85" y="53" width="170" height="32" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
      <text x="170" y="73" font-size="12" text-anchor="middle" fill="currentColor">Model Gateway</text>

      <rect x="85" y="101" width="170" height="32" rx="5" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
      <text x="170" y="121" font-size="12" text-anchor="middle" fill="currentColor">模型响应与 Usage</text>

    <path d="M170 37 V53 M170 85 V101 M170 133 V150" stroke="#64748b"></path>
    <rect x="5" y="150" width="330" height="76" rx="7" stroke="#059669" fill="#059669" fill-opacity=".05"></rect>
    <text x="170" y="166" text-anchor="middle" font-size="11" fill="#059669">数据库事务</text>

      <rect x="13" y="177" width="98" height="36" rx="4" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
      <text x="62" y="199" text-anchor="middle" font-size="11" fill="currentColor">消费账本</text>

      <rect x="121" y="177" width="98" height="36" rx="4" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
      <text x="170" y="199" text-anchor="middle" font-size="11" fill="currentColor">额度更新</text>

      <rect x="229" y="177" width="98" height="36" rx="4" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
      <text x="278" y="199" text-anchor="middle" font-size="11" fill="currentColor">Outbox</text>

    <path d="M278 226 V240 H55 V254 M170 240 V254 M285 240 V254" stroke="#64748b" fill="none"></path>

      <rect x="5" y="254" width="100" height="35" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="55" y="276" text-anchor="middle" font-size="11" fill="currentColor">用量统计</text>

      <rect x="120" y="254" width="100" height="35" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="170" y="276" text-anchor="middle" font-size="11" fill="currentColor">成本分析</text>

      <rect x="235" y="254" width="100" height="35" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="285" y="276" text-anchor="middle" font-size="11" fill="currentColor">告警通知</text>

  </svg>
```

这里可以使用不同标识承担不同职责：

| 标识 | 作用 |
|---|---|
| turn_id | 关联某轮 Agent 执行 |
| model_call_id | 标识一次具体模型调用 |
| usage_id | 标识一条消费账本记录 |
| event_id | 标识一次业务事件 |
| trace_id | 关联完整执行链路 |

同一个 turn 可能产生多次模型调用，因此不能直接使用 turn_id 作为每笔模型消费记录的唯一键。

Agent 可以调用模型、读取授权范围内的额度信息，但不应该自行修改账本、伪造 Token 用量或者绕过额度限制。

还要注意：模型供应商已经完成推理，但网关尚未保存 Usage 时发生崩溃，这属于另一个跨系统一致性问题。仅靠 Outbox 无法完全解决，还需要请求记录、供应商用量核对等补偿机制。

## 八、代码实战：实现 Outbox + Inbox

今天继续使用最少的依赖，避免将学习重点转移到中间件安装上。

| 环境 | 要求 |
|---|---|
| Python | 3.11+ |
| 数据库 | SQLite |
| 第三方依赖 | 无 |
| API 密钥 | 不需要 |
| 消息系统 | SQLite 模拟持久化 Broker |
| 模型调用 | Mock |

### 8.1 项目结构

```text
day73/
├── demo.py
├── business.db
└── broker.db
```

我们使用两个独立的数据库文件，模拟业务数据库与消息系统之间不存在共享本地事务的情况。

### 8.2 初始化数据表

创建 `demo.py`：

```python
import sqlite3
import uuid
import json
from contextlib import closing

BUSINESS = "business.db"
BROKER = "broker.db"

def init():
    with closing(sqlite3.connect(BUSINESS)) as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                prompt TEXT NOT NULL,
                status TEXT NOT NULL,
                result TEXT
            );

            CREATE TABLE IF NOT EXISTS outbox (
                event_id TEXT PRIMARY KEY,
                payload TEXT NOT NULL,
                sent INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS inbox (
                event_id TEXT PRIMARY KEY
            );
        """)

    with closing(sqlite3.connect(BROKER)) as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id TEXT NOT NULL,
                payload TEXT NOT NULL,
                acked INTEGER NOT NULL DEFAULT 0
            );
        """)
```

注意，Broker 中的 `event_id` 没有设置唯一约束。

这是故意设计的，因为我们需要模拟重复消息投递，而不是在 Broker 层提前消除重复消息。

### 8.3 原子创建任务与事件

```python
def create_task(prompt, crash=False):
    task_id = str(uuid.uuid4())
    event_id = str(uuid.uuid4())

    payload = json.dumps({
        "task_id": task_id,
        "type": "TaskCreated"
    })

    with closing(sqlite3.connect(BUSINESS)) as db, db:
        db.execute("""
            INSERT INTO tasks
            (id, prompt, status)
            VALUES (?, ?, 'PENDING')
        """, (task_id, prompt))

        if crash:
            raise RuntimeError("模拟事务中途失败")

        db.execute("""
            INSERT INTO outbox
            (event_id, payload)
            VALUES (?, ?)
        """, (event_id, payload))

    return task_id
```

`with db` 会在正常退出时提交事务，在异常退出时回滚事务。

因此，如果任务记录已经插入，但 Outbox 尚未插入时发生异常，两条记录都不会被提交。

### 8.4 实现 Publisher

```python
def publish(crash=False):
    with closing(sqlite3.connect(BUSINESS)) as db:
        events = db.execute("""
            SELECT event_id, payload
            FROM outbox
            WHERE sent = 0
        """).fetchall()

    for event_id, payload in events:

        with closing(sqlite3.connect(BROKER)) as mq, mq:
            mq.execute("""
                INSERT INTO messages
                (event_id, payload)
                VALUES (?, ?)
            """, (event_id, payload))

        if crash:
            raise RuntimeError(
                "消息已发送，Outbox 尚未更新"
            )

        with closing(sqlite3.connect(BUSINESS)) as db, db:
            db.execute("""
                UPDATE outbox
                SET sent = 1
                WHERE event_id = ?
            """, (event_id,))
```

这段代码故意保留了发送消息成功、更新 Outbox 失败的故障窗口。

因为这个窗口在真实的分布式系统中同样需要面对。

### 8.5 实现幂等消费者

```python
def consume(crash=False):
    with closing(sqlite3.connect(BROKER)) as mq:
        messages = mq.execute("""
            SELECT id, event_id, payload
            FROM messages
            WHERE acked = 0
            ORDER BY id
        """).fetchall()

    for msg_id, event_id, payload in messages:
        task_id = json.loads(payload)["task_id"]

        with closing(sqlite3.connect(BUSINESS)) as db, db:
            cursor = db.execute("""
                INSERT INTO inbox (event_id)
                VALUES (?)
                ON CONFLICT(event_id) DO NOTHING
            """, (event_id,))

            if cursor.rowcount == 1:
                task = db.execute("""
                    SELECT prompt
                    FROM tasks
                    WHERE id = ?
                """, (task_id,)).fetchone()

                if task is None:
                    raise RuntimeError("任务不存在")

                # Mock Agent：不调用真实模型
                result = f"报告生成完成：{task[0]}"

                db.execute("""
                    UPDATE tasks
                    SET status = 'SUCCEEDED',
                        result = ?
                    WHERE id = ?
                """, (result, task_id))

                print("首次处理:", event_id)
            else:
                print("跳过重复事件:", event_id)

        if crash:
            raise RuntimeError(
                "业务事务已提交，消息尚未确认"
            )

        with closing(sqlite3.connect(BROKER)) as mq, mq:
            mq.execute("""
                UPDATE messages
                SET acked = 1
                WHERE id = ?
            """, (msg_id,))
```

这里的关键是 Inbox 记录和任务状态更新处于同一个事务中。

真实的长时间 Agent 执行不应该直接放在这样的数据库写事务中。今天的 Mock 只执行短时间的本地操作，以便演示消费幂等的原理。

### 8.6 编写故障测试

```python
def scalar(path, sql):
    with closing(sqlite3.connect(path)) as db:
        return db.execute(sql).fetchone()[0]

def expect_failure(fn):
    try:
        fn(crash=True)
    except RuntimeError as exc:
        print("预期故障:", exc)
    else:
        raise AssertionError("未触发预期故障")

if __name__ == "__main__":
    init()

    # 请在全新的实验数据库中执行
    assert scalar(
        BUSINESS, "SELECT COUNT(*) FROM tasks"
    ) == 0

    # 测试1：创建任务时事务失败
    expect_failure(
        lambda crash: create_task("测试回滚", crash)
    )

    assert scalar(
        BUSINESS, "SELECT COUNT(*) FROM tasks"
    ) == 0

    assert scalar(
        BUSINESS, "SELECT COUNT(*) FROM outbox"
    ) == 0

    # 测试2：创建正常任务
    task_id = create_task("生成月度经营报告")

    # 测试3：发送消息后 Publisher 崩溃
    expect_failure(publish)

    assert scalar(
        BROKER, "SELECT COUNT(*) FROM messages"
    ) == 1

    # 恢复发送，产生重复消息
    publish()

    assert scalar(
        BROKER, "SELECT COUNT(*) FROM messages"
    ) == 2

    # 测试4：消费成功后、确认前崩溃
    expect_failure(consume)

    # 恢复消费
    consume()

    assert scalar(
        BUSINESS, "SELECT COUNT(*) FROM inbox"
    ) == 1

    assert scalar(
        BUSINESS,
        "SELECT COUNT(*) FROM tasks "
        "WHERE status = 'SUCCEEDED'"
    ) == 1

    assert scalar(
        BROKER,
        "SELECT COUNT(*) FROM messages WHERE acked = 0"
    ) == 0

    print("所有故障测试通过")
```

### 8.7 启动实验

将以上代码按照顺序保存到同一个 `demo.py` 文件中，在一个全新的实验目录执行：

```bash
python3 --version
python3 demo.py
```

预期结果：

```text
预期故障: 模拟事务中途失败
预期故障: 消息已发送，Outbox 尚未更新
首次处理: ...
预期故障: 业务事务已提交，消息尚未确认
跳过重复事件: ...
跳过重复事件: ...
所有故障测试通过
```

以上为根据源码逻辑推导的预期输出，本次尚未实际运行这段完整程序。

## 九、交互实验：消息重复与业务幂等

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">消费幂等模拟器</div><div class="d-row" style="align-items:center;"><span class="d-label">同一个事件的投递次数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3 次</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">3</span></div><input type="range" class="d-slider-input" min="1" max="10" step="1" value="3" style="--fill:22.22%" data-sid="c1" aria-label="滑块"/></div><label class="d-choice d-checkbox d-check sel" data-cbid="c2" data-checked="1"><span class="d-radio-dot d-check-dot"></span><span>启用 Inbox 幂等检查</span></label><hr class="d-divider"/><div class="d-caption">消息投递记录</div><div class="d-box" style="display:flex;flex-direction:row;"><div class="d-box d-border d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon" style="color:#16a34a;">✉️</span><span style="font-size:.86em;">E001</span><div class="d-caption">执行</div></div><div class="d-box d-border d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon" style="color:var(--d-t2);">✉️</span><span style="font-size:.86em;">E001</span><div class="d-caption">跳过</div></div><div class="d-box d-border d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon" style="color:var(--d-t2);">✉️</span><span style="font-size:.86em;">E001</span><div class="d-caption">跳过</div></div></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">消息投递次数</div>
      <div class="d-title" style="font-size:1.55em">3</div>
    </div><div class="d-grid-item">
      <div class="d-caption">业务操作次数</div>
      <div class="d-title" style="font-size:1.55em">1</div>
    </div></div><span style="color:var(--d-t2);font-size:.86em;">重复消息仍然存在，但受本地事务保护的业务操作只产生一次效果。</span></div>
```

## 十、企业 Agent 的存储选型路线

不建议在项目刚启动时，就引入 PostgreSQL、Redis、Kafka、Milvus、Elasticsearch 等全部组件。

应该根据真实需求逐步演进。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:40px;height:40px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">💻</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>阶段一：原型验证</strong></p><div class="d-caption">Python + SQLite + 本地文件</div><p class="d-p">验证 Agent 能否解决真实业务问题。</p></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:40px;height:40px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🖥️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>阶段二：小规模企业应用</strong></p><div class="d-caption">PostgreSQL + pgvector + 对象存储</div><p class="d-p">支持多用户、持久化、知识库和文件管理。按需求引入任务执行组件。</p></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:40px;height:40px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🔗</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>阶段三：分布式企业平台</strong></p><div class="d-caption">增加 Redis、消息中间件、独立 Worker</div><p class="d-p">解决并发、异步任务、限流和服务解耦问题。</p></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:40px;height:40px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">📈</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>阶段四：规模化治理</strong></p><div class="d-caption">按需引入 CDC、专业检索集群、可观测性平台</div><p class="d-p">解决吞吐量、可靠性、灾难恢复及运维治理问题。</p></div></div></div>
```

### 常见消息技术对比

| 技术 | 主要定位 | 适合场景 |
|---|---|---|
| RabbitMQ | 消息代理 | 任务分发、业务消息路由 |
| Kafka | 分布式事件流平台 | 大规模事件流、日志、事件回放 |
| Redis Streams | 流式数据结构 | 相对轻量的消息消费 |
| Celery | 分布式任务执行框架 | Python 后台任务 |
| Temporal | 持久化工作流平台 | 长周期、可恢复的复杂任务 |

这些技术不是完全等价的替代品。选型时要考虑消息保留、重放能力、消费确认、顺序要求、吞吐量以及团队的运维能力。

## 十一、生产环境需要补齐的能力

今天的教学实现不能直接投入生产。

| 能力 | 生产环境要求 |
|---|---|
| Publisher 并发控制 | 防止多个发布器无控制地竞争 |
| 消息确认 | 使用真实 Broker 的可靠发布确认 |
| 重试 | 指数退避、最大次数、随机抖动 |
| 死信处理 | 保存异常事件并支持人工修复 |
| 事件顺序 | 必要时引入业务版本号 |
| Schema 演进 | 事件版本与兼容性管理 |
| 多租户隔离 | 校验租户与数据访问权限 |
| 数据安全 | 避免在消息中携带不必要的敏感信息 |
| 可观测性 | 监控 Outbox 积压、失败率、消费延迟 |
| 数据清理 | 合理保留 Outbox 和 Inbox 历史 |
| 灾难恢复 | 备份、恢复与故障演练 |

特别是 Inbox 的历史记录不能随意删除。如果消息仍然可能被重新投递，而对应的幂等记录已经被清理，业务操作就可能再次执行。

## 十二、今日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">课后实践清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/6</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#059669;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行完整实验**

      <div class="d-caption">保存代码并观察四种故障测试结果。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：解释双写问题**

      <div class="d-caption">分别画出先写数据库和先发消息的失败流程。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证消费幂等**

      <div class="d-caption">制造重复事件，确认业务记录只更新一次。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：设计 Agent 数据存储架构**

      <div class="d-caption">标明每类数据的权威来源、一致性要求和存储位置。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：增加 Outbox 重试机制**

      <div class="d-caption">增加 attempts、last_error、next_retry_at 字段。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：设计 Token 消费事件**

      <div class="d-caption">明确 model_call_id、usage_id、turn_id 和 event_id 的职责。</div>
    </span></label></div>
```

### 验收标准

| 验收项目 | 通过条件 |
|---|---|
| 事务回滚 | tasks 和 outbox 均无残留记录 |
| 正常提交 | 任务与待发送事件同时存在 |
| Publisher 故障恢复 | 未标记发送的事件可以重新发送 |
| 重复消息 | Broker 中允许出现重复事件 |
| 消费幂等 | Inbox 中同一事件只有一条记录 |
| 消费恢复 | 业务提交后、ACK 前崩溃可以恢复 |
| 存储架构设计 | 能解释每种存储组件存在的必要性 |

作业状态：待提交，未批改。

## 十三、课后自测

提交自测

## 十四、参考资料

本次于2026年12月16日检索了 AWS 官方架构资料，核对了 Outbox、重复消息和消费幂等的核心原理。

| 参考资料 | 阅读重点 |
|---|---|
| [AWS Transactional Outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html) | 双写问题与事务发件箱 |
| [AWS Idempotent Operations](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel04-bp04.html) | 业务操作幂等 |
| [Python 3.11 sqlite3](https://docs.python.org/3.11/library/sqlite3.html) | Python 数据库事务 |
| [SQLite Transactions](https://www.sqlite.org/lang_transaction.html) | 数据库事务机制 |
| [PostgreSQL Documentation](https://www.postgresql.org/docs/) | 关系型数据库 |
| [pgvector](https://github.com/pgvector/pgvector) | PostgreSQL 向量检索 |

后四项为延伸阅读入口，本次未逐一在线核验。实践没有使用变化较快的第三方 SDK。
