---
lesson: 53
week: 8
day: 4
title: "租户隔离：如何防止企业 Agent 跨租户数据泄露"
duration: "70 分钟"
license: CC-BY-NC-SA-4.0
---
# 第 53 课：租户隔离：如何防止企业 Agent 跨租户数据泄露
```widget
<div class="d-row" style=""><span style="font-weight:600;">第 8 周 · Day 4</span><div style="flex:1;min-width:4px"></div><div class="d-caption">企业业务系统集成</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>53 / 84（63.1%）</strong></p></div>
```

预计学习时间：70 分钟

上一课我们学习了身份认证与 RBAC 权限控制，解决了用户是谁、用户能做什么的问题。

今天我们继续解决第三个问题：**用户可以对哪一家企业的数据执行这些操作？**

对于面向多家企业提供服务的 Agent 平台而言，租户隔离不是一个可选功能，而是整个系统的安全基础。

## 一、学习目标

- 理解多租户架构、租户上下文及三种主流数据库隔离方案。
- 掌握企业 Agent 在数据库、工具、知识库、记忆、缓存等环节的租户隔离原理。
- 使用 Python 和 SQLite 实现一个具备租户隔离能力的企业工单 Agent，并编写跨租户攻击场景的测试。

## 二、理论知识

### 2.1 什么是租户（Tenant）？

假设你开发了一套企业 Agent SaaS 平台，同时为三家公司提供服务。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon">🏢</span>
          **A 公司**
          <div class="d-caption">员工 / 业务数据</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon">🏢</span>
          **B 公司**
          <div class="d-caption">员工 / 业务数据</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon">🏢</span>
          **C 公司**
          <div class="d-caption">员工 / 业务数据</div>
        </div>
      </div></div><svg viewBox="0 0 330 32" width="100%">
    <path d="M55 0 V12 H275 V0 M165 0 V30" stroke="#94a3b8" stroke-width="1.5" fill="none"></path>
    <path d="M160 24 L165 30 L170 24" stroke="#94a3b8" fill="none"></path>
  </svg><div class="d-box d-border d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><span class="d-icon" style="font-size:1.5em;">🖥️</span><p class="d-p"><strong>共享企业 Agent 平台</strong></p><div class="d-caption">模型网关 · Agent Runtime · 工具执行层</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">🗄️</span>
          **Tenant A**
          <div class="d-caption">独立数据边界</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">🗄️</span>
          **Tenant B**
          <div class="d-caption">独立数据边界</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">🗄️</span>
          **Tenant C**
          <div class="d-caption">独立数据边界</div>
        </div>
      </div></div><div class="d-caption">共享计算资源，不代表共享数据访问权限。</div></div>
```

在这个系统中，每家公司都是一个租户。

一个租户通常包含自己的用户、角色、业务数据、知识库、Agent 配置、会话记录、模型额度以及审计日志。

需要注意，租户不一定是一家公司，也可以是组织、团队或者具有独立安全边界的工作空间。具体如何划分，取决于业务设计。

### 2.2 租户隔离与 RBAC 有什么区别？

| 安全机制 | 解决的问题 | 示例 |
|---|---|---|
| Authentication | 你是谁 | 用户是张三 |
| RBAC | 你能做什么 | 张三可以查询工单 |
| Tenant Isolation | 你能访问哪个组织的数据 | 张三只能访问 A 公司 |
| Resource Authorization | 你能访问哪条具体数据 | 张三只能查询授权工单 |

假设张三是 A 公司的管理员。即使他拥有 A 公司内部的全部管理权限，也不能因此访问 B 公司的数据。

可以将一次操作是否允许执行理解为：

$$
Allow = AuthN \land Tenant \land RBAC \land Resource
$$

只有所有适用的安全检查都通过，才允许执行操作。

**管理员身份不是跨租户访问的通行证。**

### 2.3 为什么传统的租户隔离机制在 Agent 中更容易遗漏？

传统业务系统通常拥有相对固定的执行路径。例如，用户点击查询按钮，后端调用指定的查询接口。

Agent 则可以根据自然语言动态决定调用哪些工具、传递什么参数、检索哪些知识库，以及如何组织多轮操作。

```svg
<svg viewBox="0 0 340 310" width="100%">
    <rect x="90" y="5" width="160" height="38" rx="7" fill="#64748b" fill-opacity=".12" stroke="#94a3b8"></rect>
    <text x="170" y="29" text-anchor="middle" font-size="12" fill="currentColor">A 公司用户</text>
    <path d="M170 43 V63" stroke="#94a3b8"></path>
    <rect x="70" y="64" width="200" height="48" rx="7" fill="#2563eb" fill-opacity=".10" stroke="#2563eb"></rect>
    <text x="170" y="83" text-anchor="middle" font-size="13" fill="currentColor">Agent Runtime</text>
    <text x="170" y="100" text-anchor="middle" font-size="10" fill="currentColor">动态选择工具与参数</text>
    <path d="M170 112 V132 H43 V151 M170 132 H297 V151 M128 132 V151 M212 132 V151" stroke="#94a3b8" fill="none"></path>

      <rect x="4" y="152" width="78" height="40" rx="6" fill="#64748b" fill-opacity=".10" stroke="#94a3b8"></rect>
      <text x="43" y="177" text-anchor="middle" font-size="12" fill="currentColor">SQL</text>
      <path d="M43 192 V214" stroke="#94a3b8"></path>
      <rect x="4" y="215" width="78" height="34" rx="5" fill="#dc2626" fill-opacity=".10" stroke="#dc2626"></rect>
      <text x="43" y="236" text-anchor="middle" font-size="10" fill="#dc2626">隔离遗漏</text>

      <rect x="89" y="152" width="78" height="40" rx="6" fill="#64748b" fill-opacity=".10" stroke="#94a3b8"></rect>
      <text x="128" y="177" text-anchor="middle" font-size="12" fill="currentColor">RAG</text>
      <path d="M128 192 V214" stroke="#94a3b8"></path>
      <rect x="89" y="215" width="78" height="34" rx="5" fill="#dc2626" fill-opacity=".10" stroke="#dc2626"></rect>
      <text x="128" y="236" text-anchor="middle" font-size="10" fill="#dc2626">隔离遗漏</text>

      <rect x="174" y="152" width="78" height="40" rx="6" fill="#64748b" fill-opacity=".10" stroke="#94a3b8"></rect>
      <text x="213" y="177" text-anchor="middle" font-size="12" fill="currentColor">记忆</text>
      <path d="M213 192 V214" stroke="#94a3b8"></path>
      <rect x="174" y="215" width="78" height="34" rx="5" fill="#dc2626" fill-opacity=".10" stroke="#dc2626"></rect>
      <text x="213" y="236" text-anchor="middle" font-size="10" fill="#dc2626">隔离遗漏</text>

      <rect x="259" y="152" width="78" height="40" rx="6" fill="#64748b" fill-opacity=".10" stroke="#94a3b8"></rect>
      <text x="298" y="177" text-anchor="middle" font-size="12" fill="currentColor">缓存</text>
      <path d="M298 192 V214" stroke="#94a3b8"></path>
      <rect x="259" y="215" width="78" height="34" rx="5" fill="#dc2626" fill-opacity=".10" stroke="#dc2626"></rect>
      <text x="298" y="236" text-anchor="middle" font-size="10" fill="#dc2626">隔离遗漏</text>

    <path d="M43 249 V263 H297 V249 M170 263 V276" stroke="#dc2626" stroke-dasharray="4 3" fill="none"></path>
    <rect x="76" y="277" width="188" height="29" rx="6" fill="#dc2626" fill-opacity=".10" stroke="#dc2626"></rect>
    <text x="170" y="296" text-anchor="middle" font-size="12" fill="#dc2626">可能造成跨租户数据泄露</text>
  </svg>
```

Agent 增加了数据访问路径的数量，但并没有改变基本的安全原则：所有访问路径都必须执行授权。

即使 SQL 查询已经做好租户隔离，如果向量数据库检索没有隔离，Agent 仍然可能把 B 公司的合同内容回答给 A 公司的员工。

## 三、三种主流数据库隔离方案

### 3.1 独立数据库（Database per Tenant）

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">共享应用服务</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
          <span class="d-icon">🗄️</span>
          **DB_A**
          <div class="d-caption">独立数据库</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
          <span class="d-icon">🗄️</span>
          **DB_B**
          <div class="d-caption">独立数据库</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
          <span class="d-icon">🗄️</span>
          **DB_C**
          <div class="d-caption">独立数据库</div>
        </div>
      </div></div></div>
```

每个租户拥有独立的数据库，应用根据可信的租户身份选择对应的数据库连接。

这种方案的数据边界比较清晰，也便于单独备份和恢复。但随着租户数量增加，数据库连接、迁移、监控和运维成本都会上升。独立数据库也不意味着一定拥有独立的物理服务器。

### 3.2 独立 Schema（Schema per Tenant）

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:1.25em;">🗄️</span><p class="d-p"><strong>共享数据库实例</strong></p></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <span style="font-weight:600;">schema_a</span>
          <div class="d-box" style="background:var(--d-code-bg);border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">users</span></div>
          <div class="d-box" style="background:var(--d-code-bg);border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">tickets</span></div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <span style="font-weight:600;">schema_b</span>
          <div class="d-box" style="background:var(--d-code-bg);border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">users</span></div>
          <div class="d-box" style="background:var(--d-code-bg);border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">tickets</span></div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <span style="font-weight:600;">schema_c</span>
          <div class="d-box" style="background:var(--d-code-bg);border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">users</span></div>
          <div class="d-box" style="background:var(--d-code-bg);border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">tickets</span></div>
        </div>
      </div></div></div>
```

多个租户共享一个数据库，但使用不同的 Schema。相比独立数据库，这种方案减少了部分基础设施成本，但仍需要管理 Schema 迁移、数据库权限和连接上下文。

### 3.3 共享表 + Tenant ID（Shared Table）

所有租户共享数据库和数据表，通过 `tenant_id` 区分数据归属。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>tickets 工单表</strong></p><table class="d-table"><tr><td><p class="d-p">tenant_id</p></td><td><p class="d-p">ticket_id</p></td><td><p class="d-p">title</p></td></tr><tr><td><span style="color:#2563eb;font-weight:600;">A</span></td><td><p class="d-p">001</p></td><td><p class="d-p">服务器故障</p></td></tr><tr><td><span style="color:#2563eb;font-weight:600;">A</span></td><td><p class="d-p">002</p></td><td><p class="d-p">网络异常</p></td></tr><tr><td><span style="color:#16a34a;font-weight:600;">B</span></td><td><p class="d-p">001</p></td><td><p class="d-p">支付异常</p></td></tr><tr><td><span style="color:#d97706;font-weight:600;">C</span></td><td><p class="d-p">001</p></td><td><p class="d-p">系统升级</p></td></tr></table><div class="d-caption">同一个 ticket_id 可以存在于不同租户中。</div></div>
```

这种方案资源利用率较高，但必须确保每一次数据访问都受到租户条件约束。

### 3.4 三种方案如何选择？

| 对比维度 | 独立数据库 | 独立 Schema | 共享表 |
|---|---|---|---|
| 默认数据边界 | 较清晰 | 中等 | 依赖策略 |
| 基础设施成本 | 较高 | 中等 | 较低 |
| 大量租户扩展 | 较复杂 | 中等 | 较容易 |
| 单租户恢复 | 较容易 | 中等 | 较复杂 |
| 运维复杂度 | 较高 | 中等 | 较低 |
| 典型场景 | 高隔离要求客户 | 中型企业平台 | 大规模 SaaS |

实际企业系统也可以采用混合模式，例如普通客户共享数据库，高安全要求客户使用独立数据库。

本节课采用共享表方案，因为它最适合展示租户隔离的底层实现原理。

## 四、Agent 系统中哪些模块需要租户隔离？

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>可信租户上下文 TenantContext</strong></p><div class="d-caption">tenant_id · user_id · permissions</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-row" style="">
            <span class="d-icon" style="color:var(--d-t2);">🗄️</span>
            <span style="font-weight:600;">业务数据库</span>
          </div>
          <div class="d-caption">行级隔离、资源归属</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-row" style="">
            <span class="d-icon" style="color:var(--d-t2);">📖</span>
            <span style="font-weight:600;">RAG 知识库</span>
          </div>
          <div class="d-caption">命名空间、检索过滤</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-row" style="">
            <span class="d-icon" style="color:var(--d-t2);">🧠</span>
            <span style="font-weight:600;">Agent 记忆</span>
          </div>
          <div class="d-caption">租户与用户归属</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-row" style="">
            <span class="d-icon" style="color:var(--d-t2);">📚</span>
            <span style="font-weight:600;">缓存系统</span>
          </div>
          <div class="d-caption">租户级缓存 Key</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-row" style="">
            <span class="d-icon" style="color:var(--d-t2);">🔧</span>
            <span style="font-weight:600;">工具执行层</span>
          </div>
          <div class="d-caption">租户凭据与授权</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-row" style="">
            <span class="d-icon" style="color:var(--d-t2);">💬</span>
            <span style="font-weight:600;">会话系统</span>
          </div>
          <div class="d-caption">会话所有权检查</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-row" style="">
            <span class="d-icon" style="color:var(--d-t2);">◆</span>
            <span style="font-weight:600;">模型网关</span>
          </div>
          <div class="d-caption">租户额度与计费</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-row" style="">
            <span class="d-icon" style="color:var(--d-t2);">📋</span>
            <span style="font-weight:600;">审计日志</span>
          </div>
          <div class="d-caption">租户归属与查询权限</div>
        </div>
      </div></div></div>
```

### 4.1 SQL 数据隔离

错误的 SQL：

```sql
SELECT *
FROM tickets
WHERE ticket_id = ?;
```

正确的 SQL：

```sql
SELECT *
FROM tickets
WHERE tenant_id = ?
  AND ticket_id = ?;
```

这里不仅需要参数化查询防止 SQL 注入，还需要可信的 `tenant_id` 防止跨租户访问。

SQL 注入防护与租户隔离是两种不同的安全机制。

### 4.2 RAG 知识库隔离

假设 A 公司和 B 公司都上传了内部员工薪资制度。

如果直接在共享向量数据库中进行全局相似度检索，就可能检索到其他公司的文档。

正确的做法是使用独立集合、命名空间，或者由可信服务端强制施加租户过滤条件。

下面是概念性伪代码，并非某个向量数据库的实际 SDK：

```python
results = vector_store.search(
    query_embedding=embedding,
    filters={
        "tenant_id": context.tenant_id
    },
    top_k=5
)
```

租户过滤条件不能由大模型自由修改。也不能仅依赖提示词告诉模型不要读取其他公司的数据。

### 4.3 缓存隔离

假设系统缓存了用户的提问结果。

错误的缓存 Key：

```text
answer:2026年公司薪资制度
```

A 公司员工查询后，B 公司员工提出相同问题，就可能命中 A 公司的缓存。

更合理的设计：

```text
answer:{tenant_id}:{auth_scope}:{query_hash}
```

其中 `auth_scope` 代表相关的授权范围。对于个人敏感数据，还可能需要加入用户 ID、权限版本、知识库版本等信息。

### 4.4 模型网关隔离

如果企业 Agent 平台还提供统一的大模型网关，那么模型额度和计费记录也必须具备租户边界。

例如，A 公司每月拥有 1000 万 Token 的使用额度，B 公司拥有 500 万 Token。

模型网关应该根据可信的租户上下文进行额度检查、Token 用量统计、模型访问策略判断和费用归属，而不是相信大模型输出的租户 ID。

对于定时任务和后台 Agent，租户身份也必须通过可信任务记录恢复，不能因为任务不经过普通用户请求入口就跳过隔离。

## 五、企业案例：多租户工单 Agent

我们将开发一个服务于多家企业的工单查询 Agent。

A 公司与 B 公司都存在编号为 `001` 的工单，但它们的内容完全不同。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">跨租户访问模拟实验</div><span class="d-label">当前已认证用户所属公司</span><div class="d-seg" data-sid="c1"><button class="d-seg-btn sel" type="button" data-sid="c1" data-val="A">A 公司</button><button class="d-seg-btn" type="button" data-sid="c1" data-val="B">B 公司</button></div><span class="d-label">用户要求查询的公司</span><div class="d-seg" data-sid="c2"><button class="d-seg-btn" type="button" data-sid="c2" data-val="A">A 公司</button><button class="d-seg-btn sel" type="button" data-sid="c2" data-val="B">B 公司</button></div><span class="d-label">工具执行策略</span><div class="d-radiogroup" data-rgid="c3" data-value="safe" style=""><label class="d-choice d-radio" data-rval="unsafe"><span class="d-radio-dot"></span><span>错误实现：信任模型提供的租户 ID</span></label><label class="d-choice d-radio" data-rval="safe"><span class="d-radio-dot"></span><span>安全实现：校验可信租户上下文</span></label></div><hr class="d-divider"/><div class="d-caption">模拟工具调用参数</div><div class="d-box" style="background:var(--d-code-bg);border-radius:6px;padding:calc(var(--d-unit) * 3);"><span style="white-space:pre-wrap;word-break:break-word;display:block;font-family:"SF Mono",Menlo,Consolas,monospace;line-height:1.55;">{
  "tool": "query_ticket",
  "tenant_id": "B",
  "ticket_id": "001"
}</span></div><div class="d-title" style="font-size:1.14em">403 Forbidden</div><p class="d-p">请求被拒绝：目标租户不属于当前授权范围。</p><div class="d-caption">本实验使用虚构数据，不连接真实企业系统。</div></div>
```

Agent 可以理解工单查询需求、提取工单编号、调用只读工具以及总结查询结果。

Agent 不可以自行决定当前用户属于哪个租户，不可以通过修改工具参数绕过权限，也不可以在未授权情况下切换数据库连接。

## 六、代码实践：实现租户隔离执行层

```widget
<div class="d-row" style="flex-wrap:wrap;"><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">💻</span> Python 3.11+</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">🗄️</span> SQLite</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">🔑</span> 无需 API Key</span></div>
```

预计用时：25 分钟。使用 Python 标准库，无须安装第三方依赖。

### 6.1 项目结构

```text
tenant-agent/
├── tenant_agent.py
└── test_tenant_agent.py
```

### 6.2 实现可信租户上下文

文件：`tenant_agent.py`

```python
import sqlite3
from dataclasses import dataclass

@dataclass(frozen=True)
class TenantContext:
    tenant_id: str
    user_id: str
    permissions: frozenset[str]

# 教学用身份认证 Mock

# 禁止将固定令牌用于生产环境
SESSIONS = {
    "token-a": TenantContext(
        "A",
        "user-a",
        frozenset({"ticket:read"}),
    ),
    "token-b": TenantContext(
        "B",
        "user-b",
        frozenset({"ticket:read"}),
    ),
    "token-no-permission": TenantContext(
        "A",
        "user-c",
        frozenset(),
    ),
}

def authenticate(token: str) -> TenantContext:
    context = SESSIONS.get(token)

    if context is None:
        raise PermissionError("401 Unauthorized")

    return context
```

`TenantContext` 是本节课的核心。它由可信的身份认证模块创建，而不是由大模型或者普通业务请求自行构造。

### 6.3 创建多租户数据库

继续在 `tenant_agent.py` 中添加：

```python
def create_database():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row

    conn.execute("""
        CREATE TABLE tickets (
            tenant_id TEXT NOT NULL,
            ticket_id TEXT NOT NULL,
            title TEXT NOT NULL,
            PRIMARY KEY (tenant_id, ticket_id)
        )
    """)

    conn.executemany(
        "INSERT INTO tickets VALUES (?, ?, ?)",
        [
            ("A", "001", "服务器 CPU 过高"),
            ("A", "002", "网络连接异常"),
            ("B", "001", "支付重复扣款"),
            ("B", "003", "订单同步失败"),
        ],
    )

    conn.commit()
    return conn
```

这里使用了联合主键：

```sql
PRIMARY KEY (tenant_id, ticket_id)
```

这意味着工单的唯一标识由租户 ID 和工单 ID 共同组成，而不是单独依赖工单 ID。

在真实系统中，关联表的外键也应考虑租户归属，避免不同租户的资源被错误关联。

### 6.4 实现租户安全查询

继续添加：

```python
def query_ticket(
    conn,
    context: TenantContext,
    ticket_id: str,
):
    if "ticket:read" not in context.permissions:
        raise PermissionError("403 Forbidden")

    row = conn.execute(
        """
        SELECT ticket_id, title
        FROM tickets
        WHERE tenant_id = ?
          AND ticket_id = ?
        """,
        (context.tenant_id, ticket_id),
    ).fetchone()

    if row is None:
        raise LookupError("404 Not Found")

    return dict(row)
```

这里有三个关键设计：先检查业务权限，再使用可信租户 ID 限制查询范围，最后通过参数化 SQL 执行查询。

当目标工单不属于当前租户时，查询结果与工单不存在的情况相同，避免直接向调用者暴露其他租户资源是否存在。

### 6.5 实现 Agent 工具执行入口

```python
def execute_tool(
    conn,
    token: str,
    tool_name: str,
    arguments: dict,
):
    context = authenticate(token)

    if tool_name != "query_ticket":
        raise PermissionError("403 Forbidden")

    # 模型只能提供工单编号
    if set(arguments) != {"ticket_id"}:
        raise ValueError("Invalid tool arguments")

    ticket_id = arguments["ticket_id"]

    if not isinstance(ticket_id, str):
        raise ValueError("Invalid ticket_id")

    return query_ticket(
        conn,
        context,
        ticket_id,
    )

if __name__ == "__main__":
    conn = create_database()

    try:
        result = execute_tool(
            conn,
            "token-a",
            "query_ticket",
            {"ticket_id": "001"},
        )
        print(result)
    finally:
        conn.close()
```

请特别留意：我们没有在工具参数中暴露 `tenant_id`。

这是一个很重要的工程设计技巧。**模型不需要决定的安全参数，就不要让模型拥有决定它们的能力。**

### 6.6 编写安全测试

文件：`test_tenant_agent.py`

```python
import unittest

from tenant_agent import (
    create_database,
    execute_tool,
)

class TestTenantIsolation(unittest.TestCase):

    def setUp(self):
        self.conn = create_database()

    def tearDown(self):
        self.conn.close()

    def test_tenant_a(self):
        result = execute_tool(
            self.conn,
            "token-a",
            "query_ticket",
            {"ticket_id": "001"},
        )
        self.assertEqual(
            result["title"],
            "服务器 CPU 过高",
        )

    def test_tenant_b(self):
        result = execute_tool(
            self.conn,
            "token-b",
            "query_ticket",
            {"ticket_id": "001"},
        )
        self.assertEqual(
            result["title"],
            "支付重复扣款",
        )

    def test_cross_tenant_read(self):
        with self.assertRaisesRegex(
            LookupError, "404"
        ):
            execute_tool(
                self.conn,
                "token-a",
                "query_ticket",
                {"ticket_id": "003"},
            )

    def test_forged_tenant(self):
        with self.assertRaises(ValueError):
            execute_tool(
                self.conn,
                "token-a",
                "query_ticket",
                {
                    "ticket_id": "001",
                    "tenant_id": "B",
                },
            )

    def test_invalid_token(self):
        with self.assertRaisesRegex(
            PermissionError, "401"
        ):
            execute_tool(
                self.conn,
                "invalid-token",
                "query_ticket",
                {"ticket_id": "001"},
            )

    def test_missing_permission(self):
        with self.assertRaisesRegex(
            PermissionError, "403"
        ):
            execute_tool(
                self.conn,
                "token-no-permission",
                "query_ticket",
                {"ticket_id": "001"},
            )

    def test_sql_injection(self):
        with self.assertRaises(LookupError):
            execute_tool(
                self.conn,
                "token-a",
                "query_ticket",
                {"ticket_id": "' OR 1=1 --"},
            )

if __name__ == "__main__":
    unittest.main()
```

### 6.7 启动与验收

```bash
python3 --version
python3 tenant_agent.py
python3 -m unittest -v
```

预期业务输出：

```text
{'ticket_id': '001', 'title': '服务器 CPU 过高'}
```

预期测试结果：

```text
Ran 7 tests

OK
```

以上为预期结果，本次尚未实际执行这些测试。

## 七、进阶知识：数据库行级安全 RLS

前面的 Python 代码通过手动添加 `tenant_id` 查询条件实现隔离。

但是，如果开发人员以后新增了一个查询方法，忘记添加租户条件怎么办？

这就是为什么生产系统还需要考虑数据库层面的安全机制。

PostgreSQL 提供 Row-Level Security（RLS），即行级安全策略，可以在数据库层限制当前角色能够访问哪些数据行。

下面以 PostgreSQL 17 的语法为教学示例。

```sql
ALTER TABLE tickets
ENABLE ROW LEVEL SECURITY;

ALTER TABLE tickets
FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation
ON tickets
FOR ALL
USING (
    tenant_id =
    current_setting('app.tenant_id', true)
)
WITH CHECK (
    tenant_id =
    current_setting('app.tenant_id', true)
);
```

应用可以在事务中设置可信的租户上下文，例如：

```sql
BEGIN;

SELECT set_config(
    'app.tenant_id',
    'A',
    true
);

SELECT * FROM tickets;

COMMIT;
```

这里假设 `tenant_id` 为文本类型。

需要注意，RLS 不是万能的。超级用户和拥有 `BYPASSRLS` 权限的角色可以绕过行级安全策略。应用数据库账号应使用最小权限，并避免让不可信调用者自行设置租户上下文。连接池还必须确保事务与租户上下文不会相互污染。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>纵深防御架构</strong></p><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-weight:600;">第一层：API 身份认证</span><div class="d-caption">确定可信租户身份</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-weight:600;">第二层：Agent 工具授权</span><div class="d-caption">检查工具、角色及资源范围</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-weight:600;">第三层：Repository 数据访问</span><div class="d-caption">强制附加租户条件</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-weight:600;">第四层：数据库 RLS</span><div class="d-caption">进一步限制可访问的数据行</div></div><div class="d-caption">各层相互补充，避免单一安全检查失效就导致整个系统的数据泄露。</div></div>
```

SQLite 不提供 PostgreSQL 这种原生 RLS 机制，因此本节实践仅在应用层实现隔离。

## 八、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><p class="d-p"><strong>作业清单</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">0/5</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：新增第三个租户**

      <div class="d-caption">添加 C 公司及其工单，确保三个租户之间互不可见。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：实现租户级缓存**

      <div class="d-caption">使用 tenant_id 和授权范围组成缓存 Key，验证相同问题不会串租户。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：补充安全测试**

      <div class="d-caption">验证非法令牌、跨租户读取、伪造租户、权限不足及缓存串租户。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：迁移 PostgreSQL**

      <div class="d-caption">使用 RLS 实现数据库层隔离，并验证不同租户的事务上下文。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：设计 Agent 租户架构**

      <div class="d-caption">画出数据库、RAG、记忆、模型网关、任务队列的租户隔离方案。</div>
    </span></label></div>
```

### 作业验收标准

| 验收项目 | 通过条件 |
|---|---|
| 多租户查询 | 三个租户分别返回自己的数据 |
| 跨租户查询 | 不返回其他租户的任何业务数据 |
| 伪造租户参数 | 请求被拒绝 |
| 缓存隔离 | 不同租户的相同问题不会串数据 |
| 身份与权限 | 非法身份和无权限请求均被拒绝 |
| 回归测试 | 原有七项测试及新增测试全部通过 |

当前尚未收到作业，不标记为已完成。

## 九、课后自测

提交并查看答案

## 十、参考资料

本课涉及的主要技术资料如下。

| 官方资料 | 阅读重点 |
|---|---|
| [OWASP Multi-Tenant Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.html) | 多租户安全 |
| [PostgreSQL 17 Row Security Policies](https://www.postgresql.org/docs/17/ddl-rowsecurity.html) | 行级安全 |
| [PostgreSQL 17 Configuration Functions](https://www.postgresql.org/docs/17/functions-admin.html) | 事务级配置 |
| [Python 3.11 SQLite](https://docs.python.org/3.11/library/sqlite3.html) | 数据库访问及参数绑定 |
| [AWS SaaS Tenant Isolation Strategies](https://docs.aws.amazon.com/whitepapers/latest/saas-tenant-isolation-strategies/welcome.html) | SaaS 租户隔离架构 |

本节采用稳定的 Python 标准库接口及 PostgreSQL 17 作为指定参考版本，不声称它是当前最新版本。上述官方资料本次未进行在线逐页核验。

## 十一、本课知识总结

```svg
<svg viewBox="0 0 340 295" width="100%">
    <rect x="103" y="117" width="134" height="53" rx="9" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></rect>
    <text x="170" y="139" font-size="14" font-weight="600" text-anchor="middle" fill="currentColor">租户隔离</text>
    <text x="170" y="156" font-size="11" text-anchor="middle" fill="currentColor">Tenant Isolation</text>

      <path d="M110 53 L140 117" stroke="#94a3b8" stroke-width="1.5" fill="none"></path>
      <rect x="5" y="5" width="116" height="48" rx="7" fill="#64748b" fill-opacity=".08" stroke="#94a3b8"></rect>
      <text x="63" y="24" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">可信身份</text>
      <text x="63" y="40" text-anchor="middle" font-size="10" fill="currentColor">服务端确定租户</text>

      <path d="M230 53 L200 117" stroke="#94a3b8" stroke-width="1.5" fill="none"></path>
      <rect x="219" y="5" width="116" height="48" rx="7" fill="#64748b" fill-opacity=".08" stroke="#94a3b8"></rect>
      <text x="277" y="24" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">数据隔离</text>
      <text x="277" y="40" text-anchor="middle" font-size="10" fill="currentColor">DB / Schema / 行</text>

      <path d="M96 143 H103" stroke="#94a3b8" stroke-width="1.5" fill="none"></path>
      <rect x="5" y="119" width="91" height="48" rx="7" fill="#64748b" fill-opacity=".08" stroke="#94a3b8"></rect>
      <text x="50.5" y="138" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">工具授权</text>
      <text x="50.5" y="154" text-anchor="middle" font-size="10" fill="currentColor">限制资源范围</text>

      <path d="M237 143 H244" stroke="#94a3b8" stroke-width="1.5" fill="none"></path>
      <rect x="244" y="119" width="91" height="48" rx="7" fill="#64748b" fill-opacity=".08" stroke="#94a3b8"></rect>
      <text x="289.5" y="138" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">RAG 检索</text>
      <text x="289.5" y="154" text-anchor="middle" font-size="10" fill="currentColor">租户过滤</text>

      <path d="M140 170 L110 239" stroke="#94a3b8" stroke-width="1.5" fill="none"></path>
      <rect x="5" y="239" width="116" height="48" rx="7" fill="#64748b" fill-opacity=".08" stroke="#94a3b8"></rect>
      <text x="63" y="258" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">记忆与缓存</text>
      <text x="63" y="274" text-anchor="middle" font-size="10" fill="currentColor">命名空间隔离</text>

      <path d="M200 170 L230 239" stroke="#94a3b8" stroke-width="1.5" fill="none"></path>
      <rect x="219" y="239" width="116" height="48" rx="7" fill="#64748b" fill-opacity=".08" stroke="#94a3b8"></rect>
      <text x="277" y="258" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">网关与计费</text>
      <text x="277" y="274" text-anchor="middle" font-size="10" fill="currentColor">额度与费用归属</text>

  </svg>
```

今天最需要记住的是：

**租户隔离不是在数据库中增加一个 tenant_id 字段就结束了，而是让可信的租户安全边界贯穿 Agent 的整个生命周期。**
