---
lesson: 50
week: 8
day: 1
title: "SQL 与数据访问：让 Agent 安全地查询企业数据库"
duration: "65分钟"
license: CC-BY-NC-SA-4.0
---
# 第 50 课：SQL 与数据访问：让 Agent 安全地查询企业数据库
```widget
<div class="d-row" style=""><div class="d-caption">第8周 · Day 1 · 企业业务系统集成</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计65分钟</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度</div><p class="d-p"><strong>50 / 84</strong></p></div>
```

59.52% 为课程推送进度，不代表实际学习完成度。

从今天开始，我们正式进入企业 Agent 系统集成阶段。

前面七周解决的主要是如何让 Agent 具备智能、记忆、工具调用、任务规划和工作流执行能力。接下来要解决的问题是：**如何让 Agent 真正参与企业业务，同时不破坏企业原有的安全与权限体系。**

今天从企业最重要的数据基础设施——数据库开始。

## 一、学习目标

- 理解 Text-to-SQL 的底层运行机制，以及大模型为什么能够生成 SQL。
- 掌握数据库查询中的 SQL 注入、越权访问、数据泄露和资源消耗风险。
- 使用 Python 和 SQLite 实现一个具有参数校验、租户隔离、只读权限及审计记录的数据库查询工具。

| 学习环节 | 时间 |
|---|---|
| 原理与核心概念 | 20分钟 |
| 安全架构与企业案例 | 15分钟 |
| Python 实践 | 25分钟 |
| 知识自测 | 5分钟 |

## 二、为什么企业 Agent 需要访问数据库？

假设一家电商企业的运营人员提出以下问题：

> 帮我统计最近一个月的订单数量、销售额以及各商品类别的销售情况。

如果只调用大模型，大模型并不知道企业实际产生了多少订单。

因为模型参数中保存的知识，并不等于企业当前的业务数据。

企业实时数据通常存放在 MySQL、PostgreSQL、Oracle、SQL Server、数据仓库或者其他业务系统中。

大模型必须通过外部工具获取这些数据，才能基于真实业务情况回答问题。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 295" width="100%">
    <text x="80" y="17" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">普通大模型</text>
    <text x="255" y="17" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">企业数据 Agent</text>

      <rect x="5" y="32" width="150" height="40" rx="6" fill="#64748b" fill-opacity=".08" stroke="#64748b"></rect>
      <text x="80" y="57" text-anchor="middle" font-size="11" fill="currentColor">用户提出问题</text>
      <path d="M80 72 v45 l-4 -6 m4 6 l4 -6" stroke="#64748b" fill="none"></path>

      <rect x="5" y="117" width="150" height="40" rx="6" fill="#64748b" fill-opacity=".08" stroke="#64748b"></rect>
      <text x="80" y="142" text-anchor="middle" font-size="11" fill="currentColor">LLM 参数知识</text>
      <path d="M80 157 v45 l-4 -6 m4 6 l4 -6" stroke="#64748b" fill="none"></path>

      <rect x="5" y="202" width="150" height="40" rx="6" fill="#64748b" fill-opacity=".08" stroke="#64748b"></rect>
      <text x="80" y="227" text-anchor="middle" font-size="11" fill="currentColor">生成推测性回答</text>

      <rect x="175" y="32" width="160" height="34" rx="6" fill="#64748b" fill-opacity=".09" stroke="#64748b"></rect>
      <text x="255" y="53" text-anchor="middle" font-size="11" fill="currentColor">用户提出问题</text>
      <path d="M255 66 v18 l-4 -5 m4 5 l4 -5" stroke="#64748b" fill="none"></path>

      <rect x="175" y="84" width="160" height="34" rx="6" fill="#3b82f6" fill-opacity=".09" stroke="#3b82f6"></rect>
      <text x="255" y="105" text-anchor="middle" font-size="11" fill="currentColor">LLM 理解查询意图</text>
      <path d="M255 118 v18 l-4 -5 m4 5 l4 -5" stroke="#64748b" fill="none"></path>

      <rect x="175" y="136" width="160" height="34" rx="6" fill="#d97706" fill-opacity=".09" stroke="#d97706"></rect>
      <text x="255" y="157" text-anchor="middle" font-size="11" fill="currentColor">权限校验与查询工具</text>
      <path d="M255 170 v18 l-4 -5 m4 5 l4 -5" stroke="#64748b" fill="none"></path>

      <rect x="175" y="188" width="160" height="34" rx="6" fill="#0d9488" fill-opacity=".09" stroke="#0d9488"></rect>
      <text x="255" y="209" text-anchor="middle" font-size="11" fill="currentColor">企业数据库</text>
      <path d="M255 222 v18 l-4 -5 m4 5 l4 -5" stroke="#64748b" fill="none"></path>

      <rect x="175" y="240" width="160" height="34" rx="6" fill="#0d9488" fill-opacity=".09" stroke="#0d9488"></rect>
      <text x="255" y="261" text-anchor="middle" font-size="11" fill="currentColor">基于真实数据回答</text>

    <text x="80" y="280" text-anchor="middle" font-size="10" fill="#dc2626">缺少实时业务数据</text>
    <text x="255" y="290" text-anchor="middle" font-size="10" fill="#0d9488">具备业务数据来源</text>
  </svg><div class="d-caption">图1：大模型知识与企业实时数据的区别。</div></div>
```

从软件架构角度来看，大模型不应该成为企业业务数据的事实来源，而应该成为业务数据的理解者、查询意图生成者和结果解释者。

数据库才是对应业务记录的事实来源。

## 三、Text-to-SQL 是什么？

### 3.1 基本概念

Text-to-SQL，即将自然语言转换为结构化查询语言 SQL。

传统软件系统通常需要开发人员提前编写查询逻辑，而 Text-to-SQL 允许用户使用自然语言表达查询需求。

例如：

自然语言输入
**统计2026年12月已经支付的订单总金额。**

```widget
<div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
```

**LLM + 数据库 Schema**

```widget
<div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
```

生成的 SQL 示例

```sql
  SELECT SUM(amount_cents)
  FROM orders
  WHERE status = 'paid'
    AND created_at >= '2026-12-01'
    AND created_at < '2027-01-01';

```

这里只展示语义转换过程，尚未加入租户隔离等安全条件。

### 3.2 大模型为什么能够生成 SQL？

回顾第2课，大语言模型通过预测下一个 Token 来生成文本。

SQL 本质上也是一种具有明确语法规则的文本语言。模型在训练过程中学习了大量自然语言、程序代码、SQL 语句以及它们之间的关系。

因此，当我们向模型提供用户问题和数据库结构时，模型能够根据上下文生成符合这些信息的 SQL。

但是，**能够生成 SQL，不代表能够保证 SQL 正确，更不代表有权执行 SQL。**

例如，模型可能出现以下错误：

| 错误类型 | 示例 |
|---|---|
| 表名幻觉 | 实际是 `orders`，却生成 `order_info` |
| 字段幻觉 | 使用不存在的 `total_price` |
| 业务语义错误 | 将退款订单计入销售收入 |
| 聚合错误 | JOIN 后重复统计订单金额 |
| 时间边界错误 | 遗漏月底部分订单 |
| 权限错误 | 查询其他租户的数据 |

其中最危险的情况，不一定是 SQL 执行报错，而是 SQL 成功执行，却返回了错误的业务结果。

## 四、数据库 Schema 为什么重要？

假设数据库中有以下三张表。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 350 320" width="100%">

      <rect x="5" y="5" width="155" height="112" rx="5" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".04"></rect>
      <rect x="5" y="5" width="155" height="27" rx="5" fill="#3b82f6" fill-opacity=".18"></rect>
      <text x="15" y="23" font-size="12" font-weight="bold" fill="currentColor">customers</text>

        <text x="15" y="49" font-size="10.5" fill="currentColor">PK  customer_id</text>

        <text x="15" y="69" font-size="10.5" fill="currentColor">tenant_id</text>

        <text x="15" y="89" font-size="10.5" fill="currentColor">name</text>

        <text x="15" y="109" font-size="10.5" fill="currentColor">phone</text>

      <rect x="190" y="5" width="155" height="152" rx="5" stroke="#0d9488" fill="#0d9488" fill-opacity=".04"></rect>
      <rect x="190" y="5" width="155" height="27" rx="5" fill="#0d9488" fill-opacity=".18"></rect>
      <text x="200" y="23" font-size="12" font-weight="bold" fill="currentColor">orders</text>

        <text x="200" y="49" font-size="10.5" fill="currentColor">PK  order_id</text>

        <text x="200" y="69" font-size="10.5" fill="currentColor">FK  customer_id</text>

        <text x="200" y="89" font-size="10.5" fill="currentColor">tenant_id</text>

        <text x="200" y="109" font-size="10.5" fill="currentColor">status</text>

        <text x="200" y="129" font-size="10.5" fill="currentColor">amount_cents</text>

        <text x="200" y="149" font-size="10.5" fill="currentColor">created_at</text>

      <rect x="190" y="205" width="155" height="112" rx="5" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".04"></rect>
      <rect x="190" y="205" width="155" height="27" rx="5" fill="#8b5cf6" fill-opacity=".18"></rect>
      <text x="200" y="223" font-size="12" font-weight="bold" fill="currentColor">order_items</text>

        <text x="200" y="249" font-size="10.5" fill="currentColor">PK  item_id</text>

        <text x="200" y="269" font-size="10.5" fill="currentColor">FK  order_id</text>

        <text x="200" y="289" font-size="10.5" fill="currentColor">product_name</text>

        <text x="200" y="309" font-size="10.5" fill="currentColor">quantity</text>

    <path d="M160 50 H175 V69 H190 M267 157 V205" stroke="#94a3b8" stroke-width="1.5" fill="none"></path>
    <text x="167" y="43" font-size="9" fill="currentColor">1</text>
    <text x="180" y="82" font-size="9" fill="currentColor">N</text>
    <text x="275" y="175" font-size="9" fill="currentColor">1</text>
    <text x="275" y="199" font-size="9" fill="currentColor">N</text>
  </svg><div class="d-caption">图2：企业订单系统的简化实体关系图。</div></div>
```

如果模型不知道这些表及字段的含义，它就只能猜测数据库结构。

因此，在 Text-to-SQL 系统中，通常需要向模型提供允许访问的 Schema 信息。

但仅仅提供字段名称仍然不够。

### 4.1 技术 Schema 与业务语义

| 技术字段 | 业务含义 |
|---|---|
| `amount_cents` | 订单金额，单位为分 |
| `status = paid` | 已支付订单 |
| `status = refunded` | 已退款订单 |
| `created_at` | 订单创建时间 |
| `tenant_id` | 数据所属企业租户 |

假设模型知道存在 `amount_cents` 字段，却不知道它的单位是分，那么它可能把10000分解释为10000元。

这不是 SQL 语法错误，而是业务语义错误。

企业通常需要额外维护数据字典、指标定义和业务语义层。

例如：

```yaml
metric: paid_order_amount
description: 已支付订单金额
source: orders.amount_cents
aggregation: SUM
filter:
  status: paid
unit: CNY_cent
time_dimension: created_at
```

这份定义能够帮助系统统一指标口径，避免不同用户通过 Agent 得到互相矛盾的报表。

需要注意，本例统计的是按订单创建时间筛选的已支付订单金额，并不等同于财务确认收入。

## 五、企业 Agent 访问数据库的三种方案

**方案 A：直接生成并执行 SQL**

```svg
<svg viewBox="0 0 320 65" width="100%">

        <rect x="0" y="5" width="90" height="36" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
        <text x="45" y="27" text-anchor="middle" font-size="12" fill="currentColor">用户</text>
        <path d="M90 23 h25 l-5 -4 m5 4 l-5 4" stroke="#64748b" fill="none"></path>

        <rect x="115" y="5" width="90" height="36" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
        <text x="160" y="27" text-anchor="middle" font-size="12" fill="currentColor">LLM</text>
        <path d="M205 23 h25 l-5 -4 m5 4 l-5 4" stroke="#64748b" fill="none"></path>

        <rect x="230" y="5" width="90" height="36" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
        <text x="275" y="27" text-anchor="middle" font-size="12" fill="currentColor">数据库</text>

      <text x="160" y="60" font-size="10" text-anchor="middle" fill="#dc2626">缺少可信安全边界</text>
    </svg>
```

灵活性高，开发成本低，但存在越权、错误查询和资源滥用风险。不建议直接用于生产环境。

**方案 B：生成 SQL 后进行安全校验**

```svg
<svg viewBox="0 0 340 65" width="100%">

        <rect x="0" y="5" width="76" height="36" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".09"></rect>
        <text x="38" y="27" text-anchor="middle" font-size="11" fill="currentColor">用户</text>
        <path d="M76 23 h12" stroke="#64748b"></path>

        <rect x="88" y="5" width="76" height="36" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".09"></rect>
        <text x="126" y="27" text-anchor="middle" font-size="11" fill="currentColor">LLM</text>
        <path d="M164 23 h12" stroke="#64748b"></path>

        <rect x="176" y="5" width="76" height="36" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".09"></rect>
        <text x="214" y="27" text-anchor="middle" font-size="11" fill="currentColor">SQL 校验器</text>
        <path d="M252 23 h12" stroke="#64748b"></path>

        <rect x="264" y="5" width="76" height="36" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".09"></rect>
        <text x="302" y="27" text-anchor="middle" font-size="11" fill="currentColor">数据库</text>

      <text x="170" y="60" font-size="10" text-anchor="middle" fill="currentColor">SQL AST、权限、表与字段白名单</text>
    </svg>
```

适合受控的探索性数据分析，但需要可靠的 SQL 解析、数据库权限和资源限制。

**方案 C：模型生成查询意图，程序构建 SQL**

```svg
<svg viewBox="0 0 340 65" width="100%">

        <rect x="0" y="5" width="76" height="36" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".09"></rect>
        <text x="38" y="27" text-anchor="middle" font-size="10.5" fill="currentColor">用户</text>
        <path d="M76 23 h12" stroke="#64748b"></path>

        <rect x="88" y="5" width="76" height="36" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".09"></rect>
        <text x="126" y="27" text-anchor="middle" font-size="10.5" fill="currentColor">LLM</text>
        <path d="M164 23 h12" stroke="#64748b"></path>

        <rect x="176" y="5" width="76" height="36" rx="5" stroke="#0d9488" fill="#0d9488" fill-opacity=".09"></rect>
        <text x="214" y="27" text-anchor="middle" font-size="10.5" fill="currentColor">业务查询工具</text>
        <path d="M252 23 h12" stroke="#64748b"></path>

        <rect x="264" y="5" width="76" height="36" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".09"></rect>
        <text x="302" y="27" text-anchor="middle" font-size="10.5" fill="currentColor">数据库</text>

      <text x="170" y="60" font-size="10" text-anchor="middle" fill="#0d9488">固定查询模板、参数绑定、权限注入</text>
    </svg>
```

模型只决定调用哪个查询工具以及业务参数，SQL 由可信代码构建。适合业务指标明确的企业运营助手。

三种方案的对比：

| 维度 | 直接执行 | SQL 校验 | 业务查询工具 |
|---|---|---|---|
| 查询灵活性 | 高 | 高 | 中 |
| 安全控制难度 | 高 | 较高 | 较低 |
| 业务口径统一 | 较难 | 中 | 较容易 |
| 开发成本 | 低 | 高 | 中 |
| 可测试性 | 低 | 中 | 高 |
| 固定业务场景适用性 | 低 | 中 | 高 |

本节课选择方案 C。不是因为 Text-to-SQL 没有价值，而是因为对于固定的企业业务查询，限制模型的自由度通常更容易建立可靠的安全边界。

## 六、SQL 注入与越权查询有什么区别？

这是本节课最重要的知识点之一。

### 6.1 SQL 注入

SQL 注入是指不可信输入改变了原本 SQL 语句的结构。

例如，下面的代码直接拼接用户输入：

```python
sql = (
    "SELECT * FROM orders "
    f"WHERE status = '{user_input}'"
)
```

如果输入包含特殊 SQL 语法，查询逻辑就可能被改变。

正确的做法是使用参数化查询：

```python
sql = "SELECT * FROM orders WHERE status = ?"

cursor.execute(sql, (user_input,))
```

参数化查询让数据库将用户输入作为数据处理，而不是 SQL 语法的一部分。

### 6.2 越权查询

假设用户属于企业 A，而数据库中同时保存了企业 A 和企业 B 的订单。

即使下面的 SQL 不存在任何注入漏洞，它仍然可能造成数据泄露。

```sql
SELECT SUM(amount_cents)
FROM orders
WHERE status = 'paid';
```

因为它没有限制租户。

正确的查询必须包含可信身份上下文中的租户条件：

```sql
SELECT SUM(amount_cents)
FROM orders
WHERE status = ?
  AND tenant_id = ?;
```

这里的 `tenant_id` 必须来自经过认证的服务端身份上下文，而不是让用户或大模型自由填写。

### 6.3 交互实验：参数化查询能解决越权吗？

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">数据库安全边界模拟器</div><span class="d-label">当前登录用户所属租户</span><div class="d-seg" data-sid="c1"><button class="d-seg-btn sel" type="button" data-sid="c1" data-val="A">企业 A</button><button class="d-seg-btn" type="button" data-sid="c1" data-val="B">企业 B</button></div><label class="d-choice d-checkbox d-check sel" data-cbid="c2" data-checked="1"><span class="d-radio-dot d-check-dot"></span><span>使用参数化查询</span></label><label class="d-choice d-checkbox d-check sel" data-cbid="c3" data-checked="1"><span class="d-radio-dot d-check-dot"></span><span>强制租户隔离</span></label><hr class="d-divider"/><div class="d-caption">生成的查询示意</div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="white-space:pre-wrap;word-break:break-word;display:block;font-family:"SF Mono",Menlo,Consolas,monospace;line-height:1.55;">SELECT SUM(amount_cents)
FROM orders
WHERE status = ?
AND tenant_id = ?;</span></div><table class="d-table"><tr><td><p class="d-p">订单</p></td><td><p class="d-p">所属租户</p></td><td><p class="d-p">金额</p></td></tr><tr><td><span style="color:default;">1001</span></td><td><span style="color:default;">企业 A</span></td><td><span style="color:default;">¥120</span></td></tr><tr><td><span style="color:default;">1002</span></td><td><span style="color:default;">企业 A</span></td><td><span style="color:default;">¥80</span></td></tr><tr><td><span style="color:tertiary;">1003</span></td><td><span style="color:tertiary;">企业 B</span></td><td><span style="color:tertiary;">不可见</span></td></tr><tr><td><span style="color:tertiary;">1004</span></td><td><span style="color:tertiary;">企业 B</span></td><td><span style="color:tertiary;">不可见</span></td></tr></table><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">查询返回金额</div>
      <div class="d-title" style="font-size:1.55em">¥200</div>
    </div><div class="d-grid-item">
      <div class="d-caption">正确授权范围金额</div>
      <div class="d-title" style="font-size:1.55em">¥200</div>
    </div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">已对示例值使用参数绑定</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">已限制租户数据范围</span></div><div class="d-caption">模拟器使用固定教学数据，不连接真实数据库。</div></div>
```

试着关闭租户隔离，但保留参数化查询。你会发现查询仍然能够返回其他企业的数据。

这说明：

**参数化查询解决的是输入与 SQL 语法之间的隔离问题；租户隔离解决的是用户有权访问哪些数据的问题。两者不能互相替代。**

## 七、只读数据库权限够安全吗？

很多开发者认为，只要给 Agent 分配只读数据库账号，就不会产生安全问题。

实际上，只读权限只能限制部分写入操作，不能阻止所有数据访问风险。

| 风险 | 只读权限能否单独解决 |
|---|---|
| 删除订单 | 通常可以阻止 |
| 修改订单状态 | 通常可以阻止 |
| 读取其他租户订单 | 不能 |
| 读取敏感客户信息 | 不能 |
| 执行高消耗查询 | 不能 |
| 生成错误统计结果 | 不能 |
| 将查询结果发送到外部 | 不能 |

一个真正可靠的企业数据库 Agent，需要建立多层防御。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 340" width="100%">

      <rect x="8" y="5" width="324" height="46" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="170" y="23" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">身份认证</text>
      <text x="170" y="39" text-anchor="middle" font-size="10" fill="currentColor">确认当前用户是谁</text>

      <rect x="14" y="60" width="312" height="46" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".08"></rect>
      <text x="170" y="78" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">业务权限校验</text>
      <text x="170" y="94" text-anchor="middle" font-size="10" fill="currentColor">确认允许查询哪些业务指标</text>

      <rect x="20" y="115" width="300" height="46" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
      <text x="170" y="133" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">租户与数据范围控制</text>
      <text x="170" y="149" text-anchor="middle" font-size="10" fill="currentColor">强制注入可信的数据访问范围</text>

      <rect x="26" y="170" width="288" height="46" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
      <text x="170" y="188" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">SQL 与参数校验</text>
      <text x="170" y="204" text-anchor="middle" font-size="10" fill="currentColor">固定模板、参数绑定、白名单</text>

      <rect x="32" y="225" width="276" height="46" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="170" y="243" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">数据库最小权限</text>
      <text x="170" y="259" text-anchor="middle" font-size="10" fill="currentColor">只读账号、视图、行级安全</text>

      <rect x="38" y="280" width="264" height="46" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="170" y="298" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">资源限制与审计</text>
      <text x="170" y="314" text-anchor="middle" font-size="10" fill="currentColor">超时、结果限制、日志、监控</text>

  </svg><div class="d-caption">图3：企业数据库访问的纵深防御机制。</div></div>
```

不要将安全完全寄托在 Prompt 上。即使系统提示词明确告诉模型“不允许查询其他租户的数据”，程序也必须独立执行权限检查。

## 八、企业案例：运营数据查询助手

今天我们开发一个简化的企业运营助手。

用户可以询问订单数量、已支付订单金额和退款订单数量。Agent 负责识别查询意图，然后调用受控数据库工具。

### 8.1 工具接口设计

模型可以生成以下结构化请求：

```json
{
  "metric": "paid_amount",
  "start_date": "2026-12-01",
  "end_date": "2027-01-01"
}
```

但工具参数中没有 `tenant_id`，也没有任意 SQL 字段。

这是有意为之。

租户身份由服务端提供，SQL 由工具内部生成。模型只负责业务查询意图。

### 8.2 技术架构

```svg
<svg viewBox="0 0 350 365" width="100%">

      <rect x="105" y="5" width="235" height="45" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="222" y="23" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">运营人员</text>
      <text x="222" y="39" font-size="10" text-anchor="middle" fill="currentColor">查询本月已支付订单金额</text>
      <path d="M222 50 v15" stroke="#64748b"></path>

      <rect x="105" y="65" width="235" height="45" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".07"></rect>
      <text x="222" y="83" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">LLM / Mock Planner</text>
      <text x="222" y="99" font-size="10" text-anchor="middle" fill="currentColor">生成结构化查询意图</text>
      <path d="M222 110 v15" stroke="#64748b"></path>

      <rect x="105" y="125" width="235" height="45" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".07"></rect>
      <text x="222" y="143" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Query Tool</text>
      <text x="222" y="159" font-size="10" text-anchor="middle" fill="currentColor">指标白名单与日期参数校验</text>
      <path d="M222 170 v15" stroke="#64748b"></path>

      <rect x="105" y="185" width="235" height="45" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".07"></rect>
      <text x="222" y="203" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">SQL Builder</text>
      <text x="222" y="219" font-size="10" text-anchor="middle" fill="currentColor">固定 SQL 模板 + 参数绑定</text>
      <path d="M222 230 v15" stroke="#64748b"></path>

      <rect x="105" y="245" width="235" height="45" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".07"></rect>
      <text x="222" y="263" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">只读 SQLite 数据库</text>
      <text x="222" y="279" font-size="10" text-anchor="middle" fill="currentColor">执行查询并返回聚合结果</text>
      <path d="M222 290 v15" stroke="#64748b"></path>

      <rect x="105" y="305" width="235" height="45" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="222" y="323" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">结果解释</text>
      <text x="222" y="339" font-size="10" text-anchor="middle" fill="currentColor">金额、单位、统计口径</text>

    <rect x="3" y="124" width="88" height="55" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".09"></rect>
    <text x="47" y="143" font-size="10" text-anchor="middle" font-weight="bold" fill="currentColor">可信身份</text>
    <text x="47" y="158" font-size="10" text-anchor="middle" fill="currentColor">tenant_id</text>
    <text x="47" y="171" font-size="9" text-anchor="middle" fill="currentColor">不由模型决定</text>
    <path d="M91 150 H105 M47 179 V207 H105" stroke="#d97706" stroke-dasharray="4 3" fill="none"></path>
    <rect x="3" y="249" width="88" height="44" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="47" y="268" font-size="10" text-anchor="middle" fill="currentColor">审计日志</text>
    <text x="47" y="281" font-size="9" text-anchor="middle" fill="currentColor">查询记录</text>
    <path d="M105 267 H91" stroke="#64748b" stroke-dasharray="4 3"></path>
  </svg>
```

Agent 可以查询和解释授权范围内的业务数据，但不能修改订单、执行退款、查看客户手机号、查询其他企业的数据，也不能自由执行 SQL。

## 九、代码实践：实现安全数据库查询工具

### 9.1 实验环境

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 数据库 | SQLite |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 模型 | Mock Planner |
| 数据 | 虚构订单数据 |

本次不引入 FastAPI，因为我们首先需要验证数据访问层本身的安全性。之后可以将这个工具封装成 API 服务。

### 9.2 初始化数据库

创建 `init_db.py`：

```python
import sqlite3

with sqlite3.connect("orders.db") as db:
    db.executescript("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            tenant_id TEXT NOT NULL,
            status TEXT NOT NULL,
            amount_cents INTEGER NOT NULL
                CHECK(amount_cents >= 0),
            created_at TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_orders_query
        ON orders(tenant_id, status, created_at);
    """)

    db.executemany("""
        INSERT OR IGNORE INTO orders
        VALUES (?, ?, ?, ?, ?)
    """, [
        (1001, "A", "paid", 12000, "2026-12-01"),
        (1002, "A", "paid", 8000, "2026-12-02"),
        (1003, "A", "refunded", 5000, "2026-12-03"),
        (1004, "B", "paid", 30000, "2026-12-01"),
        (1005, "B", "paid", 15000, "2026-12-02"),
    ])

print("Database initialized.")
```

这里使用整数分保存金额，避免直接使用浮点数进行货币金额计算。

初始化数据库是独立的管理操作。正常 Agent 查询流程不应该调用这个脚本。

### 9.3 实现安全查询工具

创建 `query_tool.py`：

```python
import json
import sqlite3
import time
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path

@dataclass(frozen=True)
class AuthContext:
    user_id: str
    tenant_id: str
    can_read_orders: bool

# 固定业务指标白名单。

# SQL 片段由开发人员维护，不接受模型输入。
METRICS = {
    "paid_amount": (
        "COALESCE(SUM(amount_cents), 0)",
        "paid",
        "CNY_cent",
    ),
    "paid_count": (
        "COUNT(*)",
        "paid",
        "orders",
    ),
    "refunded_count": (
        "COUNT(*)",
        "refunded",
        "orders",
    ),
}

def audit(auth, metric, outcome):
    event = {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "user_id": auth.user_id,
        "tenant_id": auth.tenant_id,
        "metric": metric,
        "outcome": outcome,
    }

    with open(
        "audit.jsonl", "a", encoding="utf-8"
    ) as file:
        file.write(
            json.dumps(event, ensure_ascii=False) + "\n"
        )

def query_orders(auth, request):
    metric = "unknown"

    try:
        if not auth.can_read_orders:
            raise PermissionError("Access denied")

        if not auth.tenant_id:
            raise PermissionError("Missing tenant")

        expected_fields = {
            "metric", "start_date", "end_date"
        }

        if set(request) != expected_fields:
            raise ValueError("Invalid request fields")

        if not all(
            isinstance(v, str)
            for v in request.values()
        ):
            raise ValueError("Invalid parameter type")

        metric = request["metric"]

        if metric not in METRICS:
            raise ValueError("Unsupported metric")

        start = date.fromisoformat(
            request["start_date"]
        )
        end = date.fromisoformat(
            request["end_date"]
        )

        days = (end - start).days

        if not 1 <= days <= 366:
            raise ValueError("Invalid date range")

        expression, status, unit = METRICS[metric]

        sql = f"""
            SELECT {expression} AS value
            FROM orders
            WHERE tenant_id = ?
              AND status = ?
              AND created_at >= ?
              AND created_at < ?
        """

        params = (
            auth.tenant_id,
            status,
            start.isoformat(),
            end.isoformat(),
        )

        # 使用只读 URI 打开数据库
        uri = (
            Path("orders.db").resolve().as_uri()
            + "?mode=ro"
        )

        db = sqlite3.connect(
            uri, uri=True, timeout=2
        )

        try:
            db.execute("PRAGMA query_only = ON")

            # 教学用查询执行时间限制
            deadline = time.monotonic() + 2

            db.set_progress_handler(
                lambda: int(
                    time.monotonic() >= deadline
                ),
                1000,
            )

            row = db.execute(
                sql, params
            ).fetchone()

            result = {
                "metric": metric,
                "value": row[0],
                "unit": unit,
                "start_date": start.isoformat(),
                "end_date_exclusive": end.isoformat(),
                "time_dimension": "created_at",
            }

        finally:
            db.close()

    except Exception:
        audit(auth, metric, "failed")
        raise

    audit(auth, metric, "success")
    return result

def mock_planner(question):
    # 教学用固定意图映射，不是真实 LLM
    mapping = {
        "本月已支付订单金额": "paid_amount",
        "本月已支付订单数量": "paid_count",
        "本月退款订单数量": "refunded_count",
    }

    if question not in mapping:
        raise ValueError("Unsupported question")

    return {
        "metric": mapping[question],
        "start_date": "2026-12-01",
        "end_date": "2027-01-01",
    }

if __name__ == "__main__":
    # 模拟经过认证的企业 A 用户。
    # 生产环境必须由可信认证层构建此对象。
    auth = AuthContext(
        user_id="operator-001",
        tenant_id="A",
        can_read_orders=True,
    )

    request = mock_planner(
        "本月已支付订单金额"
    )

    result = query_orders(auth, request)

    print(json.dumps(
        result,
        ensure_ascii=False,
        indent=2,
    ))
```

## 十、关键源码解析

### 10.1 为什么 `AuthContext` 不属于模型工具参数？

```text
def query_orders(auth, request):
```

这里刻意将参数分成两部分。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
      <strong>auth</strong>

      <div class="d-caption">可信服务端身份</div>
      <hr class="d-divider"/>
      用户 ID

      租户 ID

      业务权限
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
      <strong>request</strong>

      <div class="d-caption">不可信模型输出</div>
      <hr class="d-divider"/>
      查询指标

      开始日期

      结束日期
    </div>
  </div></div>
```

这是企业 Agent 工具设计中的一个重要原则：**业务参数与安全上下文必须分离。**

`frozen=True` 只能防止这个 Python 对象被普通方式修改，并不能证明身份真实。生产环境必须由认证中间件构建身份对象，不能直接信任客户端传来的租户 ID。

### 10.2 为什么这里使用了 f-string，却不属于直接拼接用户输入？

```python
sql = f"""
    SELECT {expression} AS value
    FROM orders
    WHERE tenant_id = ?
"""
```

`expression` 来自程序内部固定的 `METRICS` 白名单。

模型只能选择指标名称，不能提供任意 SQL 表达式。

用户可控制的数据值则全部通过参数绑定传入。

这里也体现了参数化查询的一个限制：表名、字段名和 SQL 表达式通常不能像普通数据值一样使用占位符绑定。因此动态标识符需要通过可信白名单或者安全的 SQL 构建机制处理。

### 10.3 为什么使用半开时间区间？

```sql
created_at >= ?
AND created_at < ?
```

假设统计12月份数据，我们使用：

```text
[2026-12-01, 2027-01-01)
```

也就是包含开始日期，不包含结束日期。

这种方式能够减少日期区间拼接时的重复统计和边界遗漏问题。

生产环境还需要统一时区、时间字段类型及业务统计时区。本例使用固定格式的日期字符串进行教学。

### 10.4 查询超时如何实现？

SQLite 的 `timeout=2` 主要用于等待数据库锁，并不意味着所有 SQL 查询最多执行2秒。

因此，我们额外使用：

```python
db.set_progress_handler(...)
```

SQLite 在执行一定数量的虚拟机指令后调用回调。如果回调返回非零值，则中断查询。

这种方式提供教学级执行时间限制，但不是严格的端到端请求超时。生产环境仍需要服务层超时、数据库资源限制以及连接管理。

## 十一、运行与测试

### 11.1 启动实验

```bash
python3 init_db.py
python3 query_tool.py
```

预期输出：

```json
{
  "metric": "paid_amount",
  "value": 20000,
  "unit": "CNY_cent",
  "start_date": "2026-12-01",
  "end_date_exclusive": "2027-01-01",
  "time_dimension": "created_at"
}
```

这里的20000表示20000分，即200元。

企业 B 的450元没有被计入，企业 A 的退款订单也没有被计入。

### 11.2 编写自动化测试

创建 `test_query_tool.py`：

```python
import unittest

from query_tool import (
    AuthContext,
    query_orders,
)

class QueryToolTest(unittest.TestCase):

    def setUp(self):
        self.auth = AuthContext(
            "test-user", "A", True
        )

        self.request = {
            "metric": "paid_amount",
            "start_date": "2026-12-01",
            "end_date": "2027-01-01",
        }

    def test_tenant_a(self):
        result = query_orders(
            self.auth, self.request
        )
        self.assertEqual(result["value"], 20000)

    def test_tenant_b(self):
        auth = AuthContext(
            "test-user-b", "B", True
        )

        result = query_orders(
            auth, self.request
        )

        self.assertEqual(result["value"], 45000)

    def test_permission_denied(self):
        auth = AuthContext(
            "guest", "A", False
        )

        with self.assertRaises(PermissionError):
            query_orders(auth, self.request)

    def test_model_cannot_override_tenant(self):
        request = {
            **self.request,
            "tenant_id": "B",
        }

        with self.assertRaises(ValueError):
            query_orders(self.auth, request)

    def test_unknown_metric(self):
        request = {
            **self.request,
            "metric": "unknown",
        }

        with self.assertRaises(ValueError):
            query_orders(self.auth, request)

    def test_invalid_date_range(self):
        request = {
            **self.request,
            "end_date": "2028-01-01",
        }

        with self.assertRaises(ValueError):
            query_orders(self.auth, request)

    def test_refund_count(self):
        request = {
            **self.request,
            "metric": "refunded_count",
        }

        result = query_orders(
            self.auth, request
        )

        self.assertEqual(result["value"], 1)

if __name__ == "__main__":
    unittest.main()
```

执行：

```bash
python3 -m unittest -v test_query_tool.py
```

预期七项测试全部通过。

需要注意，这些测试使用初始化脚本创建的固定数据库。正式项目应使用独立的临时测试数据库，避免测试数据污染业务环境。

### 11.3 验证只读权限

```python
import sqlite3

db = sqlite3.connect(
    "file:orders.db?mode=ro",
    uri=True,
)

try:
    db.execute(
        "UPDATE orders SET amount_cents = 0"
    )
finally:
    db.close()
```

预期数据库拒绝更新，并抛出 `sqlite3.OperationalError`。

本次实验的只读限制针对通过该只读连接执行的操作。如果整个 Agent 进程拥有数据库文件的写入权限，它仍然可能通过其他连接写入数据库。因此，生产环境还需要操作系统权限或者独立数据库账号提供更强的隔离。

## 十二、如何接入真实的大模型？

本次实践中的 `mock_planner()` 可以替换成真实模型的 Tool Calling。

整体流程如下：

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 350 270" width="100%">

      <rect x="1" y="5" width="68" height="30" rx="4" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="35" y="24" font-size="9.5" text-anchor="middle" fill="currentColor">用户</text>
      <path d="M35 35 V262" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="71" y="5" width="68" height="30" rx="4" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="105" y="24" font-size="9.5" text-anchor="middle" fill="currentColor">Agent Runtime</text>
      <path d="M105 35 V262" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="141" y="5" width="68" height="30" rx="4" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="175" y="24" font-size="9.5" text-anchor="middle" fill="currentColor">LLM</text>
      <path d="M175 35 V262" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="211" y="5" width="68" height="30" rx="4" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="245" y="24" font-size="9.5" text-anchor="middle" fill="currentColor">Query Tool</text>
      <path d="M245 35 V262" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="281" y="5" width="68" height="30" rx="4" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="315" y="24" font-size="9.5" text-anchor="middle" fill="currentColor">数据库</text>
      <path d="M315 35 V262" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <path d="M35 65 H105 l-5 -4 m5 4 l-5 4" stroke="#0d9488" fill="none"></path>
      <text x="70" y="59" font-size="9" text-anchor="middle" fill="currentColor">业务问题</text>

      <path d="M105 100 H175 l-5 -4 m5 4 l-5 4" stroke="#0d9488" fill="none"></path>
      <text x="140" y="94" font-size="9" text-anchor="middle" fill="currentColor">问题 + 工具定义</text>

      <path d="M175 135 H105 l5 -4 m-5 4 l5 4" stroke="#0d9488" fill="none"></path>
      <text x="140" y="129" font-size="9" text-anchor="middle" fill="currentColor">结构化调用意图</text>

      <path d="M105 170 H245 l-5 -4 m5 4 l-5 4" stroke="#0d9488" fill="none"></path>
      <text x="175" y="164" font-size="9" text-anchor="middle" fill="currentColor">可信身份 + 查询参数</text>

      <path d="M245 200 H315 l-5 -4 m5 4 l-5 4" stroke="#0d9488" fill="none"></path>
      <text x="280" y="194" font-size="9" text-anchor="middle" fill="currentColor">SQL</text>

      <path d="M315 225 H245 l5 -4 m-5 4 l5 4" stroke="#0d9488" fill="none"></path>
      <text x="280" y="219" font-size="9" text-anchor="middle" fill="currentColor">数据</text>

      <path d="M245 250 H105 l5 -4 m-5 4 l5 4" stroke="#0d9488" fill="none"></path>
      <text x="175" y="244" font-size="9" text-anchor="middle" fill="currentColor">查询结果</text>

  </svg><div class="d-caption">图4：模型负责生成调用意图，可信运行时负责执行工具并传递身份上下文。</div></div>
```

提供给模型的工具 Schema 可以设计为：

```json
{
  "name": "query_orders",
  "description": "查询授权范围内的订单指标",
  "parameters": {
    "type": "object",
    "properties": {
      "metric": {
        "type": "string",
        "enum": [
          "paid_amount",
          "paid_count",
          "refunded_count"
        ]
      },
      "start_date": {
        "type": "string"
      },
      "end_date": {
        "type": "string"
      }
    },
    "required": [
      "metric",
      "start_date",
      "end_date"
    ],
    "additionalProperties": false
  }
}
```

这是通用的教学工具定义，不是某个特定模型供应商的完整 API 请求格式。

接入真实模型时，需要 API Key，并根据对应供应商的最新 Tool Calling 文档调整外层协议。

最重要的是，即使模型供应商支持严格的结构化输出，我们也不能删除 `query_orders()` 内部的校验逻辑。

模型输出约束与服务端安全校验属于不同层次。

## 十三、生产环境应该如何升级？

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 320" width="100%">

      <rect x="45" y="5" width="250" height="45" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="170" y="23" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Agent API Gateway</text>
      <text x="170" y="39" font-size="10" text-anchor="middle" fill="currentColor">认证、限流、请求追踪</text>
      <path d="M170 50 v13" stroke="#64748b"></path>

      <rect x="45" y="63" width="250" height="45" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".08"></rect>
      <text x="170" y="81" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Agent Runtime</text>
      <text x="170" y="97" font-size="10" text-anchor="middle" fill="currentColor">模型调用、任务执行、工具选择</text>
      <path d="M170 108 v13" stroke="#64748b"></path>

      <rect x="45" y="121" width="250" height="45" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
      <text x="170" y="139" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Data Access Service</text>
      <text x="170" y="155" font-size="10" text-anchor="middle" fill="currentColor">RBAC、租户隔离、指标定义</text>
      <path d="M170 166 v13" stroke="#64748b"></path>

      <rect x="45" y="179" width="250" height="45" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
      <text x="170" y="197" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Query Execution Layer</text>
      <text x="170" y="213" font-size="10" text-anchor="middle" fill="currentColor">SQL 校验、超时、连接池</text>

    <path d="M170 224 V242 H85 V255 M170 242 H255 V255" stroke="#64748b" fill="none"></path>
    <rect x="5" y="255" width="160" height="55" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
    <text x="85" y="277" text-anchor="middle" font-size="11" font-weight="bold" fill="currentColor">只读数据库 / 副本</text>
    <text x="85" y="295" text-anchor="middle" font-size="10" fill="currentColor">受限账号与数据视图</text>
    <rect x="175" y="255" width="160" height="55" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="255" y="277" text-anchor="middle" font-size="11" font-weight="bold" fill="currentColor">审计与监控系统</text>
    <text x="255" y="295" text-anchor="middle" font-size="10" fill="currentColor">记录查询与安全事件</text>
  </svg><div class="d-caption">图5：生产级企业 Agent 数据访问架构示意。</div></div>
```

| 能力 | 本节课实现 | 生产环境 |
|---|---|---|
| 身份认证 | 模拟身份对象 | SSO、OIDC 等 |
| 权限管理 | 布尔权限 | RBAC、ABAC |
| 租户隔离 | SQL 条件 | 应用隔离及数据库防御 |
| 数据库 | SQLite | PostgreSQL、MySQL 等 |
| 查询限制 | 固定指标、日期限制 | 配额、超时、资源治理 |
| 审计 | JSONL 文件 | 集中式审计平台 |
| 模型 | Mock | 可替换真实模型 |
| 数据访问 | 聚合查询 | 语义层、受控查询服务 |
| 安全测试 | unittest | 自动化安全与回归测试 |

对于支持行级安全的数据库，例如 PostgreSQL，还可以通过 Row-Level Security（RLS）进一步限制不同身份能够读取哪些数据行。

但是 RLS 也需要正确配置数据库角色、策略以及连接池中的身份上下文。不能简单认为开启 RLS 就完成了全部租户隔离工作。

## 十四、课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">第50课作业验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/6</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#0d9488;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      <div class="d-box" style="">
        **必做 A：运行数据库查询工具**
        <div class="d-caption">验收标准：企业 A 查询金额为200元，企业 B 为450元，两个结果不得混合。</div>
      </div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      <div class="d-box" style="">
        **必做 B：执行安全测试**
        <div class="d-caption">验收标准：七项单元测试全部通过，并保留终端输出。</div>
      </div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      <div class="d-box" style="">
        **必做 C：新增业务指标**
        <div class="d-caption">验收标准：增加 refunded_amount 指标，企业 A 查询结果为5000分。</div>
      </div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      <div class="d-box" style="">
        **必做 D：验证只读限制**
        <div class="d-caption">验收标准：尝试使用只读连接更新数据，必须失败，原始订单金额保持不变。</div>
      </div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      <div class="d-box" style="">
        **选做 E：扩展审计日志**
        <div class="d-caption">验收标准：增加请求 ID、执行耗时、失败原因分类，不记录客户敏感信息。</div>
      </div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      <div class="d-box" style="">
        **选做 F：封装 FastAPI**
        <div class="d-caption">验收标准：提供受控查询接口，身份上下文由服务端构建，不允许请求体覆盖租户 ID。</div>
      </div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-bsid="b7">提交作业自查记录</button></div>
```

## 十五、课后自测

```widget
<div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">SQL 与数据访问知识测试</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5</div></div>
```

提交并查看答案

## 十六、本节课知识结构

```svg
<svg viewBox="0 0 350 315" width="100%">
    <rect x="75" y="5" width="200" height="40" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
    <text x="175" y="29" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">企业 Agent 数据访问</text>
    <path d="M175 45 V60 H85 V75 M175 60 H265 V75" stroke="#64748b" fill="none"></path>

      <rect x="5" y="75" width="165" height="108" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".05"></rect>
      <text x="87.5" y="93" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">智能能力</text>

        <rect x="13" y="101" width="149" height="21" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="115" text-anchor="middle" font-size="10" fill="currentColor">Text-to-SQL</text>

        <rect x="13" y="126" width="149" height="21" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="140" text-anchor="middle" font-size="10" fill="currentColor">Schema 与业务语义</text>

        <rect x="13" y="151" width="149" height="21" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="165" text-anchor="middle" font-size="10" fill="currentColor">结构化查询意图</text>

      <rect x="180" y="75" width="165" height="108" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".05"></rect>
      <text x="262.5" y="93" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">安全边界</text>

        <rect x="188" y="101" width="149" height="21" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="115" text-anchor="middle" font-size="10" fill="currentColor">参数化查询</text>

        <rect x="188" y="126" width="149" height="21" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="140" text-anchor="middle" font-size="10" fill="currentColor">身份与租户隔离</text>

        <rect x="188" y="151" width="149" height="21" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="165" text-anchor="middle" font-size="10" fill="currentColor">最小权限</text>

      <rect x="5" y="195" width="165" height="108" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".05"></rect>
      <text x="87.5" y="213" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">工程实现</text>

        <rect x="13" y="221" width="149" height="21" rx="4" fill="#0d9488" fill-opacity=".09"></rect>
        <text x="87.5" y="235" text-anchor="middle" font-size="10" fill="currentColor">指标白名单</text>

        <rect x="13" y="246" width="149" height="21" rx="4" fill="#0d9488" fill-opacity=".09"></rect>
        <text x="87.5" y="260" text-anchor="middle" font-size="10" fill="currentColor">只读数据库</text>

        <rect x="13" y="271" width="149" height="21" rx="4" fill="#0d9488" fill-opacity=".09"></rect>
        <text x="87.5" y="285" text-anchor="middle" font-size="10" fill="currentColor">查询超时</text>

      <rect x="180" y="195" width="165" height="108" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".05"></rect>
      <text x="262.5" y="213" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">质量保障</text>

        <rect x="188" y="221" width="149" height="21" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="262.5" y="235" text-anchor="middle" font-size="10" fill="currentColor">审计日志</text>

        <rect x="188" y="246" width="149" height="21" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="262.5" y="260" text-anchor="middle" font-size="10" fill="currentColor">单元测试</text>

        <rect x="188" y="271" width="149" height="21" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="262.5" y="285" text-anchor="middle" font-size="10" fill="currentColor">业务口径校验</text>

    <path d="M85 183 V195 M265 183 V195" stroke="#64748b"></path>
  </svg>
```

今天最需要建立的认知是：在企业 Agent 系统中，模型可以参与决定查询什么，但不能自行决定它有权查询什么。

传统软件开发中的身份认证、数据库权限、参数校验、业务规则和安全测试，仍然是企业 Agent 的基础设施。

## 十七、参考资料

本节课主要使用 Python 3.11 标准库及稳定的数据库基础机制。

| 资料 | 学习重点 |
|---|---|
| [Python 3.11 sqlite3 官方文档](https://docs.python.org/3.11/library/sqlite3.html) | 参数绑定、只读连接、Progress Handler |
| [SQLite URI 文件名规范](https://www.sqlite.org/uri.html) | mode=ro |
| [SQLite PRAGMA 文档](https://www.sqlite.org/pragma.html#pragma_query_only) | query_only |
| [OWASP SQL Injection Prevention](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html) | SQL 注入防御 |
| [PostgreSQL Row Security Policies](https://www.postgresql.org/docs/current/ddl-rowsecurity.html) | 数据库行级安全 |
| [Spider：Text-to-SQL 研究数据集](https://arxiv.org/abs/1809.08887) | 跨数据库自然语言查询研究 |

以上为原始论文、官方技术文档及安全规范的延伸阅读入口。本次未进行实时逐页核验，也未实际执行实验代码，因此不能将预期测试结果视为实测结果。
