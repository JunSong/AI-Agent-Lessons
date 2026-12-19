---
lesson: 59
week: 9
day: 3
title: "敏感数据与 PII：如何防止企业 Agent 泄露敏感信息？"
license: CC-BY-NC-SA-4.0
---
# 第 59 课：敏感数据与 PII：如何防止企业 Agent 泄露敏感信息？
上一课，我们解决了 Agent 的工具权限隔离问题。但即使一个 Agent 的所有工具都是只读的，而且严格遵守权限控制，它仍然可能造成严重的数据泄露。

例如，一个拥有合法查询权限的客服 Agent，将客户的姓名、手机号、身份证号码和订单信息全部发送给外部大模型。

整个过程没有发生越权，也没有修改数据库，但敏感信息已经离开了企业的控制范围。

今天，我们就来解决这个问题。

```widget
<div class="d-row" style=""><p class="d-p"><strong>W9 Day3 · 企业 Agent 安全体系</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">59 / 84 课</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度：70.24%</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计学习：60分钟</div></div>
```

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><span class="d-icon" style="color:var(--d-t2);">📄</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Markdown 课程讲义</strong></p><div class="d-caption">包含 YAML 元数据、Mermaid 图解、理论、完整源码及作业</div><p class="d-p"><a href="sandbox:/mnt/data/Day59-敏感数据与PII.md" target="_blank" rel="noopener">下载 Day59-敏感数据与PII.md</a></p></div></div><hr class="d-divider"/><div class="d-row" style=""><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Python 实践源码</strong></p><div class="d-caption">无需 API Key，6项自动化测试已通过</div><p class="d-p"><a href="sandbox:/mnt/data/day59.py" target="_blank" rel="noopener">下载 day59.py</a></p></div></div></div>
```

## 一、学习目标

| 学习目标 | 建议用时 |
|---|---|
| 理解 PII、敏感个人信息与企业秘密的区别 | 20分钟 |
| 掌握数据最小化、脱敏、假名化和匿名化的原理 | 20分钟 |
| 实现 Agent 数据保护层并验证泄露防护能力 | 20分钟 |

## 二、什么是 PII？

### 2.1 PII 的基本概念

PII 的全称是 Personally Identifiable Information，通常译为个人身份识别信息。

简单来说，就是能够直接识别某个人，或者通过与其他信息组合而识别、关联到某个人的信息。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-box" style="">
        <span class="d-icon">👤</span>
        <strong>直接标识信息</strong>
        <span style="font-size:.86em;">姓名、身份证号、手机号、个人邮箱等。</span>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box" style="">
        <span class="d-icon">🔐</span>
        <strong>间接标识信息</strong>
        <span style="font-size:.86em;">出生日期、工作单位、居住区域、设备标识等。</span>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box" style="">
        <span class="d-icon">💓</span>
        <strong>高度敏感的信息</strong>
        <span style="font-size:.86em;">医疗健康、金融账户、生物识别等信息。</span>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box" style="">
        <span class="d-icon">🏢</span>
        <strong>企业敏感信息</strong>
        <span style="font-size:.86em;">源代码、商业合同、API 密钥、内部报价等。</span>
      </div>
    </div></div><hr class="d-divider"/><div class="d-caption">企业敏感信息不一定属于 PII，但同样需要受到保护。具体法律分类因司法管辖区而异。</div></div>
```

### 2.2 为什么普通信息组合起来也可能成为 PII？

假设某份数据已经删除了姓名和手机号，但仍然保留以下字段：

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon">📅</span><span style="font-size:.86em;">出生日期</span></div><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon">📍</span><span style="font-size:.86em;">居住区域</span></div><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon">💼</span><span style="font-size:.86em;">工作岗位</span></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">结合其他可获取的数据</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><span class="d-icon" style="color:#dc2626;">👤</span><p class="d-p"><strong>可能重新识别个人身份</strong></p></div></div>
```

这就是所谓的重新识别风险（Re-identification Risk）。

因此，删除姓名和身份证号，并不意味着数据已经完成匿名化。

### 2.3 PII 与企业敏感信息的区别

在企业 Agent 开发中，我们不能只关注 PII。

| 数据类型 | 示例 | 主要风险 |
|---|---|---|
| 个人身份信息 | 姓名、手机号 | 隐私泄露 |
| 敏感个人信息 | 医疗记录、金融账户 | 人身或财产权益受损 |
| 商业秘密 | 产品路线图、客户报价 | 商业竞争损失 |
| 系统凭据 | API Key、Access Token | 系统被非法访问 |
| 内部技术资料 | 源代码、架构文档 | 知识产权及安全风险 |
| 经营数据 | 营收、成本、利润 | 商业信息泄露 |

一个成熟的企业 Agent 应当具备统一的数据分类与保护体系，而不是仅仅实现手机号脱敏。

---

## 三、Agent 为什么更容易产生数据泄露？

### 3.1 传统应用与 Agent 的数据流区别

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>传统企业应用</strong>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">用户请求</span>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">企业后端</span>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">企业数据库</span>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">结果过滤</span>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">用户界面</span>
        </div>

      <div class="d-caption">数据通常在预先设计的业务链路中流转。</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>企业 Agent 应用</strong>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">用户请求</span>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">Agent Runtime</span>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">工具与知识库</span>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">模型服务</span>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">日志 / 记忆 / 缓存</span>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">用户界面</span>
        </div>

      <div class="d-caption">数据可能进入更多服务并产生额外副本。</div>
    </div>
  </div></div>
```

传统应用也会发生数据泄露，但 Agent 系统通常增加了新的数据处理环节。

特别是外部模型调用、动态工具调用、长期记忆和上下文管理，使数据流向更加复杂。

### 3.2 Agent 的八个潜在泄露位置

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 2);"><svg viewBox="0 0 350 420" width="100%">
    <defs>
      <marker id="arr59" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker>
    </defs>

      <rect x="100" y="5" width="150" height="40" rx="7" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="175" y="30" font-size="12" text-anchor="middle" fill="currentColor">① 用户输入</text>

      <rect x="100" y="68" width="150" height="40" rx="7" stroke="#2563eb" fill="#64748b" fill-opacity=".06"></rect>
      <text x="175" y="93" font-size="12" text-anchor="middle" fill="currentColor">Agent Runtime</text>

      <rect x="5" y="135" width="150" height="40" rx="7" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="80" y="160" font-size="12" text-anchor="middle" fill="currentColor">② RAG 检索</text>

      <rect x="195" y="135" width="150" height="40" rx="7" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="270" y="160" font-size="12" text-anchor="middle" fill="currentColor">③ 工具返回</text>

      <rect x="100" y="203" width="150" height="40" rx="7" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="175" y="228" font-size="12" text-anchor="middle" fill="currentColor">④ 模型请求</text>

      <rect x="100" y="270" width="150" height="40" rx="7" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="175" y="295" font-size="12" text-anchor="middle" fill="currentColor">⑤ 模型输出</text>

      <rect x="100" y="368" width="150" height="40" rx="7" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="175" y="393" font-size="12" text-anchor="middle" fill="currentColor">最终用户</text>

    <g stroke="#94a3b8" fill="none" marker-end="url(#arr59)">
      <path d="M175 45 V68"></path>
      <path d="M130 108 L80 135"></path>
      <path d="M220 108 L270 135"></path>
      <path d="M80 175 L130 203"></path>
      <path d="M270 175 L220 203"></path>
      <path d="M175 243 V270"></path>
      <path d="M175 310 V368"></path>
    </g>

      <rect x="3" y="325" width="110" height="28" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="58" y="343" font-size="10" text-anchor="middle" fill="currentColor">⑥ 日志 Trace</text>

      <rect x="120" y="325" width="110" height="28" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="175" y="343" font-size="10" text-anchor="middle" fill="currentColor">⑦ 长期记忆</text>

      <rect x="237" y="325" width="110" height="28" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="292" y="343" font-size="10" text-anchor="middle" fill="currentColor">⑧ 缓存备份</text>

    <g stroke="#d97706" stroke-dasharray="4 3" fill="none">
      <path d="M100 88 H0 V339 H3"></path>
      <path d="M250 223 H349 V339 H347"></path>
      <path d="M150 310 V325"></path>
    </g>
  </svg><div class="d-caption">敏感数据可能在 Agent 的整个生命周期中被复制、传输和持久化。</div></div>
```

例如，你开发了一个企业知识库 Agent，并且对最终回答进行了手机号脱敏。

但是，如果原始手机号已经进入了模型请求、调试日志和向量数据库，那么仅仅过滤最终回答是没有用的。

**数据保护必须覆盖完整的数据生命周期，而不是只保护最终输出。**

### 3.3 使用 HTTPS 就能解决数据泄露问题吗？

不能。

HTTPS/TLS 主要保护传输过程，降低第三方窃听和篡改数据的风险。

但模型服务作为数据接收方，通常仍然需要处理请求中的明文内容。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><div class="d-box d-col d-center" style="flex:1 1 0%;text-align:center;"><span class="d-icon">🖥️</span><p class="d-p"><strong>企业服务</strong></p><div class="d-caption">原始数据</div></div><div class="d-box d-col d-center" style="flex:1 1 0%;text-align:center;"><span class="d-icon" style="color:#16a34a;">🔒</span><span style="font-size:.86em;">TLS 加密传输</span><span class="d-icon" style="color:var(--d-t2);">→</span></div><div class="d-box d-col d-center" style="flex:1 1 0%;text-align:center;"><span class="d-icon">🧠</span><p class="d-p"><strong>模型服务</strong></p><div class="d-caption">处理请求内容</div></div></div><hr class="d-divider"/><div class="d-caption">传输加密不等于接收方无法访问数据，也不等于接收方不会留存数据。</div></div>
```

企业还需要考虑模型供应商的数据处理条款、数据留存期限、部署区域、访问控制以及删除机制。

---

## 四、数据保护的五种核心技术

### 4.1 数据最小化（Data Minimization）

数据最小化是指：为了完成特定任务，只处理必要的数据。

假设我们的 Agent 需要判断一个客服工单是否需要人工处理。

原始工单包含以下信息：

```json
{
  "customer_name": "测试用户",
  "email": "demo@example.com",
  "phone": "虚构手机号",
  "address": "虚构地址",
  "category": "delivery",
  "status": "open",
  "notes": "客户沟通记录"
}
```

对于当前任务，模型实际上只需要：

```json
{
  "category": "delivery",
  "status": "open"
}
```

这就叫数据最小化。

从软件开发的角度来看，它类似于数据库查询时，不使用 `SELECT *`，而是明确指定业务需要的字段。

```sql
SELECT category, status
FROM tickets
WHERE tenant_id = ?
  AND ticket_id = ?;
```

如果敏感信息根本没有被读取和发送，那么后续泄露这些信息的风险就会大幅降低。

### 4.2 数据脱敏（Data Masking）

数据脱敏通常通过遮盖、替换或删除部分数据，使原始信息不直接暴露。

| 原始信息（虚构） | 脱敏结果 |
|---|---|
| 13800001234 | 138****1234 |
| demo@example.com | d***@example.com |
| 测试用户 | 测** |
| 2026-12-15 | 2026-12 |
| 某市某区某街道100号 | 某市某区 |

脱敏适合客服展示、日志记录、测试数据和受限的数据分析场景。

但部分遮盖后的信息仍然可能识别个人，因此不能直接将其视为匿名数据。

### 4.3 假名化（Pseudonymization）

假名化是指使用替代标识符代替原始身份信息，同时在受控环境中保留关联能力。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <strong>企业内部数据</strong>
        <hr class="d-divider"/>
        <span style="font-size:.86em;">姓名：测试用户</span>
        <span style="font-size:.86em;">客户编号：10086</span>
        <span style="font-size:.86em;">状态：待处理</span>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <strong>模型接收数据</strong>
        <hr class="d-divider"/>
        <span style="font-size:.86em;">客户：CUST_7F2A</span>
        <span style="font-size:.86em;">状态：待处理</span>
      </div>
    </div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><span class="d-icon" style="font-size:1.5em;">🗄️</span><p class="d-p"><strong>受控身份映射表</strong></p><span style="font-size:.86em;">CUST_7F2A ↔ 10086</span><div class="d-caption">仅授权业务服务可以访问</div></div></div>
```

这样，模型可以在任务中区分不同客户，却不必直接知道客户的真实身份。

需要注意，假名化的数据仍然可能关联到个人，因此通常仍然需要按照个人信息进行保护。

### 4.4 匿名化（Anonymization）

匿名化的目标是让数据在适用的标准下，无法被合理地重新关联到特定个人。

例如，原始订单数据经过聚合后变成：

| 日期 | 订单数量 | 平均配送时间 |
|---|---|---|
| 12月13日 | 1,250 | 28分钟 |
| 12月14日 | 1,380 | 26分钟 |
| 12月15日 | 1,420 | 25分钟 |

这类聚合数据通常比个人级明细更适合提供给报表分析 Agent。

不过，如果统计分组过小，例如某个部门只有一名员工，那么聚合数据也可能暴露个人信息。

匿名化需要结合实际数据、攻击者可获得的信息和重新识别风险进行评估。

### 4.5 哈希（Hashing）与加密（Encryption）

这两个概念你在传统软件开发中应该比较熟悉，但在 Agent 数据保护中有一个容易忽略的问题。

**对手机号进行 SHA-256 哈希，并不等于实现了匿名化。**

因为手机号的取值空间相对有限，攻击者可能通过枚举候选值并比较哈希结果，恢复对应关系。

| 技术 | 能否恢复原值 | 主要用途 |
|---|---|---|
| 遮盖 | 通常不能仅凭遮盖值完整恢复 | 展示保护 |
| 普通哈希 | 无直接逆运算，但可能被枚举 | 完整性验证等 |
| HMAC | 无直接逆运算，依赖密钥 | 受控的稳定标识 |
| 加密 | 持有正确密钥可以解密 | 数据存储和传输保护 |
| 假名映射 | 可通过映射表关联 | 跨记录业务处理 |
| 匿名化 | 在适用标准下不能合理重新识别 | 降低身份识别风险 |

如果 Agent 需要跨多次任务关联同一客户，可以考虑受控的假名映射或带密钥的 HMAC，而不是直接发送真实身份。

---

## 五、交互实验：不同的数据保护策略

下面使用一份完全虚构的客户工单，模拟不同策略下模型能够看到的数据。

Agent 数据保护实验台
业务目标：判断工单是否需要人工处理。

- 直接发送原始数据

- 部分字段脱敏

- 假名化处理

- 数据最小化

---

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">原始字段数量</div>
      <div class="d-title" style="font-size:1.55em">7</div>
    </div><div class="d-grid-item">
      <div class="d-caption">发送给模型的字段数量</div>
      <div class="d-title" style="font-size:1.55em"></div>
    </div></div>
```

实际模型请求内容

```widget
<div class="d-row" style="align-items:start;"><span class="d-icon" style="color:#16a34a;">🛡️</span><span style="font-size:.86em;">只发送任务所需的两个业务字段，不发送客户身份及沟通记录。</span></div>
```

这个实验体现了一个重要的设计原则：**能够不发送的数据，就不必先脱敏再发送。**

---

## 六、企业 Agent 数据保护架构

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 350 600" width="100%">
    <defs>
      <marker id="flow59" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker>
    </defs>

      <rect x="8" y="5" width="250" height="58" rx="8" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="133" y="28" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">用户请求</text>
      <text x="133" y="48" font-size="10" text-anchor="middle" fill="currentColor">任务与身份</text>
      <path d="M133 63 V80" stroke="#94a3b8" marker-end="url(#flow59)"></path>

      <rect x="8" y="80" width="250" height="58" rx="8" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="133" y="103" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">身份与资源授权</text>
      <text x="133" y="123" font-size="10" text-anchor="middle" fill="currentColor">RBAC / Tenant / Task Scope</text>
      <path d="M133 138 V155" stroke="#94a3b8" marker-end="url(#flow59)"></path>

      <rect x="8" y="155" width="250" height="58" rx="8" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="133" y="178" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">数据分类与检索</text>
      <text x="133" y="198" font-size="10" text-anchor="middle" fill="currentColor">识别任务所需数据</text>
      <path d="M133 213 V230" stroke="#94a3b8" marker-end="url(#flow59)"></path>

      <rect x="8" y="230" width="250" height="58" rx="8" stroke="#16a34a" fill="#16a34a" fill-opacity=".07"></rect>
      <text x="133" y="253" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">输入数据保护层</text>
      <text x="133" y="273" font-size="10" text-anchor="middle" fill="currentColor">字段白名单 / 脱敏 / 最小化</text>
      <path d="M133 288 V305" stroke="#94a3b8" marker-end="url(#flow59)"></path>

      <rect x="8" y="305" width="250" height="58" rx="8" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".07"></rect>
      <text x="133" y="328" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">LLM Gateway</text>
      <text x="133" y="348" font-size="10" text-anchor="middle" fill="currentColor">模型路由 / 数据外发策略</text>
      <path d="M133 363 V380" stroke="#94a3b8" marker-end="url(#flow59)"></path>

      <rect x="8" y="380" width="250" height="58" rx="8" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="133" y="403" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">大语言模型</text>
      <text x="133" y="423" font-size="10" text-anchor="middle" fill="currentColor">处理受控数据</text>
      <path d="M133 438 V455" stroke="#94a3b8" marker-end="url(#flow59)"></path>

      <rect x="8" y="455" width="250" height="58" rx="8" stroke="#16a34a" fill="#16a34a" fill-opacity=".07"></rect>
      <text x="133" y="478" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">输出数据保护层</text>
      <text x="133" y="498" font-size="10" text-anchor="middle" fill="currentColor">Schema / 敏感信息 / 权限校验</text>
      <path d="M133 513 V530" stroke="#94a3b8" marker-end="url(#flow59)"></path>

      <rect x="8" y="530" width="250" height="58" rx="8" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="133" y="553" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">业务响应</text>
      <text x="133" y="573" font-size="10" text-anchor="middle" fill="currentColor">返回授权接收者</text>

    <rect x="280" y="155" width="60" height="358" rx="8" stroke="#d97706" fill="#d97706" fill-opacity=".07"></rect>

      <text x="310" y="272" font-size="13" text-anchor="middle" fill="currentColor">数</text>

      <text x="310" y="293" font-size="13" text-anchor="middle" fill="currentColor">据</text>

      <text x="310" y="314" font-size="13" text-anchor="middle" fill="currentColor">保</text>

      <text x="310" y="335" font-size="13" text-anchor="middle" fill="currentColor">护</text>

      <text x="310" y="356" font-size="13" text-anchor="middle" fill="currentColor">审</text>

      <text x="310" y="377" font-size="13" text-anchor="middle" fill="currentColor">计</text>

      <path d="M258 184 H280" stroke="#d97706" stroke-dasharray="3 3"></path>

      <path d="M258 259 H280" stroke="#d97706" stroke-dasharray="3 3"></path>

      <path d="M258 334 H280" stroke="#d97706" stroke-dasharray="3 3"></path>

      <path d="M258 409 H280" stroke="#d97706" stroke-dasharray="3 3"></path>

      <path d="M258 484 H280" stroke="#d97706" stroke-dasharray="3 3"></path>

  </svg><div class="d-caption">企业 Agent 数据保护参考架构</div></div>
```

### 6.1 为什么需要输入和输出两道保护层？

输入保护层主要解决数据是否应该进入模型的问题。

输出保护层主要解决模型生成的内容是否允许返回给用户、写入系统或者发送给其他服务的问题。

两者不能相互替代。

| 保护位置 | 主要职责 |
|---|---|
| 数据检索层 | 资源授权、字段选择 |
| 模型输入层 | 数据最小化、脱敏 |
| 模型网关 | 数据外发策略、供应商限制 |
| 模型输出层 | 结构校验、敏感信息检测 |
| 工具执行层 | 防止未经授权的数据传输 |
| 日志系统 | 避免记录原始敏感数据 |
| 记忆系统 | 存储权限、有效期及删除机制 |

### 6.2 如何检测自由文本中的敏感信息？

结构化数据可以通过字段白名单进行控制，但自由文本更加复杂。

例如，客户在工单描述中可能主动填写自己的联系方式，甚至银行卡信息。

常见的检测方式包括：

| 检测方式 | 优点 | 局限性 |
|---|---|---|
| 正则表达式 | 简单、快速、可解释 | 难以识别复杂语义 |
| 字典匹配 | 适合已知敏感词 | 无法覆盖未知信息 |
| NER 实体识别 | 能识别姓名、地址等实体 | 存在漏检和误检 |
| DLP 数据防泄露系统 | 支持多种策略和审计 | 部署与维护成本较高 |
| 人工审核 | 适合高风险场景 | 效率相对较低 |

NER 是 Named Entity Recognition，即命名实体识别。

DLP 是 Data Loss Prevention，即数据防泄露。

在生产环境中，通常需要结合多种检测方式。对于无法确认安全性的高风险数据，应拒绝外发或转入受控处理流程。

---

## 七、企业案例：客服工单智能分类

假设我们需要为一家电商企业开发客服 Agent，实现工单自动分类及人工处理建议。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><span class="d-icon">🎫</span><p class="d-p"><strong>原始客服工单</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">虚构数据</div></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item"><div class="d-caption">客户姓名</div>测试用户</div><div class="d-grid-item"><div class="d-caption">客户编号</div>10086</div><div class="d-grid-item"><div class="d-caption">邮箱</div>demo@example.com</div><div class="d-grid-item"><div class="d-caption">工单类别</div>配送问题</div><div class="d-grid-item"><div class="d-caption">工单状态</div>待处理</div><div class="d-grid-item"><div class="d-caption">沟通记录</div>包含客户隐私</div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>服务端数据投影</strong></p><div class="d-caption">只保留任务必要字段，并校验字段值</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">模型实际收到</div><span style="font-size:.86em;white-space:pre-wrap;word-break:break-word;display:block;font-family:"SF Mono",Menlo,Consolas,monospace;line-height:1.55;">{
  "category": "delivery",
  "status": "open"
}</span></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>模型建议：转人工处理</strong></p><div class="d-caption">不需要知道客户是谁</div></div></div>
```

### Agent 的业务边界

| 允许做什么 | 不允许做什么 |
|---|---|
| 判断工单类别 | 获取无关客户信息 |
| 建议是否转人工 | 向外部发送客户联系方式 |
| 生成受限的处理建议 | 自行执行退款 |
| 返回规定格式的结果 | 查询其他租户的数据 |
| 记录最小化审计事件 | 将原始工单写入长期记忆 |

如果确实需要联系客户，应由独立的、具有相应授权的业务服务处理，而不是让模型直接掌握全部客户信息。

---

## 八、代码实践：实现 Agent 数据保护层

```widget
<div class="d-row" style="flex-wrap:wrap;"><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">💻</span> Python 3.11+</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">📦</span> 无第三方依赖</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">🔑</span> 无需 API Key</span></div>
```

今天我们实现一个最小的数据保护模块，重点验证数据是否真正进入了模型请求，而不仅仅是最终回答是否安全。

### 8.1 定义字段白名单

```python
def project(ticket):
    category = ticket.get("category")
    status = ticket.get("status")

    if category not in ("delivery", "billing"):
        raise ValueError("invalid ticket fields")

    if status not in ("open", "closed"):
        raise ValueError("invalid ticket fields")

    return {
        "category": category,
        "status": status
    }
```

这里采用的是数据投影（Data Projection）。

与维护敏感字段黑名单不同，我们只主动构建模型需要的字段。

为什么不使用下面这种方式？

```python
ticket.pop("email", None)
ticket.pop("phone", None)
```

因为如果业务系统以后新增了身份证号、家庭住址或其他敏感字段，黑名单可能没有及时更新。

白名单则不会默认发送新增字段。

另外，我们还限制了 `category` 和 `status` 的取值范围，避免敏感自由文本混入合法字段。

### 8.2 实现 Mock 模型

```python
def mock_model(payload):
    return {
        "action": (
            "review"
            if payload["status"] == "open"
            else "none"
        )
    }
```

这个 Mock 不具备真实的语言理解能力，只是模拟模型返回结构化业务建议的过程。

这样做的目的是独立测试数据保护机制，而不是测试模型智能水平。

### 8.3 实现模型输入与输出保护

```python
def handle(ticket, model=mock_model):

    # 输入数据保护
    payload = project(ticket)

    # 调用可替换的模型
    result = model(payload)

    # 输出结构校验
    if (
        type(result) is not dict
        or set(result) != {"action"}
        or result["action"] not in (
            "review", "none"
        )
    ):
        raise ValueError("invalid model output")

    # 最小化审计日志
    audit = {
        "event": "ticket_triage",
        "status": "ok"
    }

    return result, audit
```

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>原始工单</strong></p><div class="d-caption">包含敏感信息</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>project()</strong></p><div class="d-caption">字段白名单 + 枚举校验</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>model()</strong></p><div class="d-caption">仅处理必要数据</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>输出校验</strong></p><div class="d-caption">只允许 review / none</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>返回结果与最小化日志</strong></p><div class="d-caption">不包含原始工单</div></div></div>
```

这里有一个前提：传入的工单已经经过可信业务系统的身份认证和资源授权。

本模块负责数据保护，不负责替代上一课的权限控制模块。

### 8.4 如何测试模型没有收到敏感信息？

我们不能只检查模型最终返回的内容，因为模型可能已经收到敏感信息，只是没有将其输出。

因此，需要使用 Spy 或 Mock 捕获实际发送给模型的数据。

```python
def test_boundary(self):
    seen = []

    def spy_model(payload):
        seen.append(payload)
        return {"action": "review"}

    ticket = {
        "category": "delivery",
        "status": "open",
        "email": "demo@example.com",
        "notes": "private text"
    }

    result, log = handle(ticket, spy_model)

    self.assertEqual(
        seen,
        [{
            "category": "delivery",
            "status": "open"
        }]
    )

    self.assertNotIn(
        "demo@example.com",
        str(log)
    )

    self.assertEqual(
        result,
        {"action": "review"}
    )
```

这个测试验证的是模型调用边界，而不是模型是否愿意遵守隐私提示词。

### 8.5 启动与测试

下载完整源码：[day59.py本课源码（见上文代码块）。

执行：

```bash
python3 --version
python3 day59.py -v
```

本次已实际执行完整源码中的自动化测试。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">实际测试结果</div><div class="d-title" style="font-size:1.55em">6 / 6 通过</div><div class="d-caption">unittest：OK</div></div><svg viewBox="0 0 80 80" size="76px">
      <circle cx="40" cy="40" r="32" stroke="#16a34a" stroke-width="6" fill="none"></circle>
      <text x="40" y="45" text-anchor="middle" font-size="17" font-weight="600" fill="currentColor">100%</text>
    </svg></div><hr class="d-divider"/><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">字段白名单投影</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">模型输入与日志边界</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">非法输入值拒绝</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">非法输出字段拒绝</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">非法业务动作拒绝</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">已关闭工单正常处理</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div></div>
```

本次测试通过只说明教学示例满足这六项测试要求，不代表它已经具备生产级数据防泄露能力。

---

## 九、真实模型接入时需要注意什么？

后续如果将 Mock 模型替换为 OpenAI、DeepSeek、Claude 或其他模型服务，数据保护层不应该被移除。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">企业业务数据</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>统一数据保护层</strong></p><div class="d-caption">与具体模型供应商解耦</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">🧠</span>
          <span style="font-size:.86em;">模型 A</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">🧠</span>
          <span style="font-size:.86em;">模型 B</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">🧠</span>
          <span style="font-size:.86em;">本地模型</span>
        </div>
      </div></div></div>
```

在企业大模型网关中，还可以根据数据分类制定模型路由策略。

| 数据等级（示例） | 模型路由策略 |
|---|---|
| L1：公开数据 | 允许使用经过批准的模型服务 |
| L2：企业内部数据 | 仅允许符合企业数据策略的模型 |
| L3：机密数据 | 受控部署、最小化处理、严格授权 |
| L4：高度敏感数据 | 默认禁止进入通用模型，特殊场景单独审批 |

这是一套教学用的数据分级示例，不是统一的行业标准。

模型网关还需要关注 SDK 调试日志、请求重试、遥测数据、供应商留存策略和模型响应缓存。否则，即使业务代码进行了脱敏，其他组件仍然可能产生数据副本。

## 十、日志与长期记忆中的隐私风险

很多开发者为了排查 Agent 的问题，会将完整的 Prompt 和 Response 写入日志。

例如：

```python
logger.info({
    "prompt": original_prompt,
    "response": model_response
})
```

在开发环境中，这种方式很方便。但在企业生产环境中，它可能让日志系统成为新的敏感数据仓库。

更合理的审计记录可以是：

```json
{
  "trace_id": "trace_demo_001",
  "event": "ticket_triage",
  "model": "approved-model",
  "input_tokens": 120,
  "output_tokens": 30,
  "pii_policy": "minimized",
  "status": "ok"
}
```

以上是目标审计结构示例，其中 Token 数量为虚构值，并非本次 Mock 实验的真实消耗。

我们保留排查问题所需要的元数据，但不默认保存原始业务内容。

长期记忆同样需要控制：

- 哪些信息允许持久化。
- 谁可以读取这些记忆。
- 数据应当保留多长时间。
- 用户删除数据后如何处理索引、缓存和备份。
- 不同租户之间如何隔离记忆。

尤其是向量数据库中的 Embedding，不能因为它是数字向量，就直接认为它已经实现匿名化。

## 十一、常见错误设计

| 错误设计 | 正确理解 |
|---|---|
| 使用 HTTPS 就认为数据安全 | HTTPS 只解决部分传输安全问题 |
| 删除姓名就认为完成匿名化 | 其他字段仍可能重新识别个人 |
| 手机号哈希后直接外发 | 普通哈希可能被枚举 |
| 仅过滤模型最终回答 | 输入、日志、记忆也需要保护 |
| 使用正则识别全部 PII | 正则存在漏检与误检 |
| 所有业务数据直接传给模型 | 应先实施数据最小化 |
| 认为本地模型一定安全 | 本地日志、权限和存储仍有风险 |
| 默认记录完整 Prompt | 可能形成新的敏感数据仓库 |
| 让模型自己判断能否泄露数据 | 应由独立的可信策略层控制 |

## 十二、本课知识结构

```svg
<svg viewBox="0 0 350 365" width="100%">
    <g stroke="#94a3b8" stroke-width="1.2" fill="none">
      <path d="M140 145 L80 65 M210 145 L270 65 M105 175 H100 M245 175 H250 M140 205 L80 290 M210 205 L270 290"></path>
    </g>
    <rect x="105" y="140" width="140" height="70" rx="10" stroke="#2563eb" fill="#2563eb" fill-opacity=".1"></rect>
    <text x="175" y="169" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">Agent 数据保护</text>
    <text x="175" y="189" font-size="10" text-anchor="middle" fill="currentColor">Data Protection</text>

      <rect x="5" y="5" width="145" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="77.5" y="29" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">数据分类</text>
      <text x="77.5" y="48" text-anchor="middle" font-size="10" fill="currentColor">PII / 商业秘密</text>

      <rect x="200" y="5" width="145" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="272.5" y="29" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">数据最小化</text>
      <text x="272.5" y="48" text-anchor="middle" font-size="10" fill="currentColor">只发送必要字段</text>

      <rect x="2" y="145" width="98" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="51" y="169" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">数据脱敏</text>
      <text x="51" y="188" text-anchor="middle" font-size="10" fill="currentColor">遮盖与替换</text>

      <rect x="250" y="145" width="98" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="299" y="169" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">假名化</text>
      <text x="299" y="188" text-anchor="middle" font-size="10" fill="currentColor">受控身份关联</text>

      <rect x="5" y="290" width="145" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="77.5" y="314" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">生命周期保护</text>
      <text x="77.5" y="333" text-anchor="middle" font-size="10" fill="currentColor">日志 / 记忆 / 缓存</text>

      <rect x="200" y="290" width="145" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="272.5" y="314" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">输入输出校验</text>
      <text x="272.5" y="333" text-anchor="middle" font-size="10" fill="currentColor">独立安全边界</text>

  </svg>
```

## 十三、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><p class="d-p"><strong>作业完成清单</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">0 / 5</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证新增敏感字段**

      <div class="d-caption">添加虚构手机号、身份证号、家庭住址，确保模型不会收到这些字段。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证字段值安全**

      <div class="d-caption">尝试在 category 字段中放入敏感自由文本，确保调用被拒绝。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证拒绝路径**

      <div class="d-caption">使用 Spy Model 证明非法输入不会触发模型调用。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证日志安全**

      <div class="d-caption">检查正常和异常处理路径是否记录了原始工单。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：设计假名化服务**

      <div class="d-caption">设计身份映射表、访问权限、有效期及删除流程。</div>
    </span></label></div>
```

### 作业验收标准

| 验收项目 | 通过标准 |
|---|---|
| 原有测试 | 6项测试全部通过 |
| 字段最小化 | 模型仅收到 category 和 status |
| 新增敏感字段 | 不会被自动传入模型 |
| 非法字段值 | 被拒绝且不触发模型调用 |
| 输出校验 | 非法动作及额外字段被拒绝 |
| 日志安全 | 不包含原始敏感数据 |
| 假名化设计（选做） | 能解释访问控制、重新识别风险和删除机制 |

作业请全部使用虚构数据，不要使用真实客户的个人信息。

## 十四、课后自测

提交答案

## 十五、参考资料

| 资料 | 建议阅读内容 |
|---|---|
| [NIST SP 800-122](https://csrc.nist.gov/pubs/sp/800/122/final) | PII 识别及保护 |
| [GDPR 正式法规文本](https://eur-lex.europa.eu/eli/reg/2016/679/oj) | Article 4、Article 5、Recital 26 |
| [OWASP LLM02: Sensitive Information Disclosure](https://genai.owasp.org/llmrisk/llm02-sensitive-information-disclosure/) | 大模型敏感信息泄露风险 |
| [Python unittest](https://docs.python.org/3.11/library/unittest.html) | 数据保护自动化测试 |

本课没有使用频繁变化的第三方模型 SDK。以上为参考阅读入口，本次未在线逐页核验，不作为具体法律合规意见。
