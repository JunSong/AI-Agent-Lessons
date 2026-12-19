---
lesson: 37
week: 6
day: 2
title: "Agent 持久化记忆：如何让 AI 在重启后依然记得过去？"
duration: "70分钟"
license: CC-BY-NC-SA-4.0
---
# 第 37 课：Agent 持久化记忆：如何让 AI 在重启后依然记得过去？
```widget
<div class="d-row" style=""><div class="d-caption">第6周 · Day2 · Agent 记忆与任务管理</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计70分钟</div></div>
```

```widget
<div class="d-row" style=""><span style="font-size:.86em;">课程推送进度</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>37 / 84</strong></p></div>
```

44.05% · 课程推送进度不代表实际学习完成度

上一课，我们使用 Python 实现了 Agent 的短期记忆模块。但那个模块存在一个明显的问题：所有历史信息都保存在内存中，一旦程序重启，记忆就会全部丢失。

今天，我们不仅要解决数据持久化的问题，还要研究一个更深层次的问题：

**Agent 应该记住什么、什么时候记住、如何找到记忆，以及什么时候应该忘记？**

这些问题才是 Agent 记忆系统真正的设计难点。

## 一、学习目标

- 理解持久化记忆、长期记忆、会话持久化和任务检查点之间的区别。
- 掌握记忆提取、存储、检索、更新、注入和遗忘的完整生命周期。
- 使用 Python 和 SQLite 实现支持跨会话记忆、数据隔离、更新删除及过期控制的记忆模块。

| 学习安排 | 时间 |
|---|---|
| 基础理论 | 15分钟 |
| 底层机制与架构 | 20分钟 |
| 企业应用案例 | 10分钟 |
| 编程实践 | 20分钟 |
| 自测与复盘 | 5分钟 |

---

## 二、为什么 Agent 需要持久化记忆？

### 2.1 从一个企业应用场景开始

假设我们开发了一个企业研发助手。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">星期一 · 会话 A</div><div class="d-row" style="justify-content:end;"><div class="d-box" style="background:var(--d-code-bg);border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p">我们团队使用 TypeScript 开发后端，数据库使用 PostgreSQL。以后给我生成代码时，优先采用这个技术栈。</p></div></div><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;">🤖</span><div class="d-box d-border d-col" style="border-radius:8px;flex:1 1 0%;padding:calc(var(--d-unit) * 3);"><p class="d-p">好的，我会按照这个技术栈提供开发建议。</p></div></div><hr class="d-divider"/><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">⏻</span><div class="d-caption">服务重启 · 原会话结束</div></div><hr class="d-divider"/><div class="d-caption">星期三 · 新会话 B</div><div class="d-row" style="justify-content:end;"><div class="d-box" style="background:var(--d-code-bg);border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p">帮我设计一个用户管理模块。</p></div></div><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;">🤖</span><div class="d-box d-border d-col" style="border-radius:8px;flex:1 1 0%;padding:calc(var(--d-unit) * 3);"><p class="d-p">根据你之前提供的团队技术栈，我将使用 TypeScript 和 PostgreSQL 设计用户管理模块。</p></div></div></div>
```

如果 Agent 具备这样的能力，用户就不需要在每次新建会话时重复提供背景信息。

但是，模型如何知道星期一发生的事情？

普通模型推理并不会自动把这段对话写入模型参数。我们需要在模型之外建立一个记忆系统，将值得保留的信息保存下来，并在后续任务中按需恢复。

### 2.2 持久化不等于长期记忆

这是本课第一个必须理解的概念。

| 概念 | 解决的问题 | 示例 |
|---|---|---|
| 会话持久化 | 重启后恢复历史对话 | 恢复昨天的聊天记录 |
| 长期记忆 | 跨会话复用相关信息 | 用户偏好的技术栈 |
| 任务检查点 | 恢复任务执行进度 | 采购流程已执行到第3步 |
| 模型参数 | 保存训练形成的能力 | 语言理解、代码生成 |
| 知识库 | 提供外部领域知识 | 企业报销制度 |

这些机制可以使用同一个数据库，但它们的职责并不相同。

例如，保存一万条历史聊天记录，只能说明系统拥有历史数据，并不意味着它已经具备有效的长期记忆能力。

长期记忆还需要信息提取、组织、检索和使用机制。

---

## 三、Agent 的记忆体系

### 3.1 从模型到应用层记忆

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 350 390" width="100%">
    <rect x="80" y="8" width="190" height="44" rx="8" fill="#3b82f6" fill-opacity=".12" stroke="#3b82f6"></rect>
    <text x="175" y="26" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">用户当前任务</text>
    <text x="175" y="42" text-anchor="middle" font-size="10" fill="currentColor">当前问题与目标</text>
    <path d="M175 52 V75" stroke="#94a3b8" stroke-width="1.5"></path>
    <path d="M170 69 L175 76 L180 69" fill="none" stroke="#94a3b8"></path>
    <rect x="55" y="77" width="240" height="45" rx="8" fill="#8b5cf6" fill-opacity=".1" stroke="#8b5cf6"></rect>
    <text x="175" y="96" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">Context Builder</text>
    <text x="175" y="112" text-anchor="middle" font-size="10" fill="currentColor">选择并组织模型输入</text>

      <rect x="5" y="150" width="106" height="62" rx="7" fill="#3b82f6" fill-opacity=".08" stroke="#3b82f6"></rect>
      <text x="58" y="174" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">短期记忆</text>
      <text x="58" y="193" text-anchor="middle" font-size="10" fill="currentColor">最近对话</text>
      <path d="M58 150 V136 H175 V122" fill="none" stroke="#94a3b8"></path>

      <rect x="122" y="150" width="106" height="62" rx="7" fill="#16a34a" fill-opacity=".08" stroke="#16a34a"></rect>
      <text x="175" y="174" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">长期记忆</text>
      <text x="175" y="193" text-anchor="middle" font-size="10" fill="currentColor">偏好与经验</text>
      <path d="M175 150 V136 H175 V122" fill="none" stroke="#94a3b8"></path>

      <rect x="239" y="150" width="106" height="62" rx="7" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
      <text x="292" y="174" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">外部知识</text>
      <text x="292" y="193" text-anchor="middle" font-size="10" fill="currentColor">文档与业务数据</text>
      <path d="M292 150 V136 H175 V122" fill="none" stroke="#94a3b8"></path>

    <path d="M175 212 V235" stroke="#94a3b8" stroke-dasharray="4 3"></path>
    <rect x="15" y="236" width="320" height="65" rx="8" fill="#64748b" fill-opacity=".08" stroke="#94a3b8"></rect>
    <text x="175" y="258" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">持久化存储层</text>
    <text x="175" y="280" text-anchor="middle" font-size="11" fill="currentColor">SQLite / PostgreSQL / 向量数据库</text>
    <rect x="55" y="326" width="240" height="48" rx="8" fill="#8b5cf6" fill-opacity=".08" stroke="#8b5cf6"></rect>
    <text x="175" y="346" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">LLM 推理层</text>
    <text x="175" y="363" text-anchor="middle" font-size="10" fill="currentColor">使用构建后的上下文生成回答</text>
    <path d="M295 99 H345 V350 H295" fill="none" stroke="#8b5cf6" stroke-width="1.5"></path>
    <path d="M301 345 L295 350 L301 355" fill="none" stroke="#8b5cf6"></path>
  </svg><div class="d-caption">Agent 记忆分层示意。数据库负责保存数据，Context Builder 负责将相关信息组织成模型能够使用的上下文。</div></div>
```

这里需要注意：模型并不是直接连接所有记忆数据库。

通常是 Agent 应用先检索相关信息，再将这些信息提供给模型。这样做能够控制权限、成本、数据范围和信息质量。

### 3.2 长期记忆的三种常见类型

一些 Agent 研究与框架借鉴了认知科学中的记忆分类，将长期记忆分为语义记忆、情景记忆和程序性记忆。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:#3b82f614;width:52px;height:52px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon">📖</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>语义记忆（Semantic Memory）</strong></p><div class="d-caption">记住事实与知识</div><p class="d-p">例如：用户偏好 TypeScript；团队使用 PostgreSQL；项目名称为订单管理系统。</p></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:#16a34a14;width:52px;height:52px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon">🕰️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>情景记忆（Episodic Memory）</strong></p><div class="d-caption">记住过去发生的事件和经验</div><p class="d-p">例如：上一次部署失败的原因是数据库迁移未执行；某次工单最终通过调整连接池得到解决。</p></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:#8b5cf614;width:52px;height:52px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon">🔀</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>程序性记忆（Procedural Memory）</strong></p><div class="d-caption">记住如何完成某类任务</div><p class="d-p">例如：发布前需要运行测试、检查数据库迁移、执行审批，然后才能部署。</p></div></div></div>
```

这是一种有用的工程分类，而不是所有 Agent 必须采用的统一标准。

特别是在企业系统中，经过审核的操作流程和权限规则应该由可信配置、代码或正式制度维护，不能允许模型通过自行修改记忆来改变安全规则。

---

## 四、Agent 记忆是如何形成的？

### 4.1 不应该直接把所有对话当成记忆

假设用户说：

> 我平时使用 TypeScript，不过今天想试试 Python。刚才那个项目已经取消了，以后不用再关注。

这句话中包含不同生命周期的信息。

| 提取的信息 | 是否适合长期保存 |
|---|---|
| 平时使用 TypeScript | 可能适合 |
| 今天想试试 Python | 通常属于临时上下文 |
| 某项目已经取消 | 可能需要更新已有记忆 |
| 以后不用再关注 | 可能需要删除或停用相关记忆 |

如果 Agent 不加判断地保存所有内容，就容易形成大量过期、重复、冲突甚至错误的信息。

因此，一个完整的记忆系统至少需要以下几个环节。

### 4.2 记忆生命周期

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:38px;height:38px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="color:var(--d-t2);font-weight:600;">01</span></div><div class="d-box d-border d-col" style="border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Observe · 观察</strong></p><div class="d-caption">接收用户消息、工具结果与任务事件</div></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:38px;height:38px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="color:var(--d-t2);font-weight:600;">02</span></div><div class="d-box d-border d-col" style="border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Extract · 提取</strong></p><div class="d-caption">识别可能具有长期价值的信息</div></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:38px;height:38px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="color:var(--d-t2);font-weight:600;">03</span></div><div class="d-box d-border d-col" style="border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Validate · 校验</strong></p><div class="d-caption">判断来源、真实性、敏感性和保存权限</div></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:38px;height:38px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="color:var(--d-t2);font-weight:600;">04</span></div><div class="d-box d-border d-col" style="border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Store · 存储</strong></p><div class="d-caption">新增、更新、合并或拒绝记忆</div></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:38px;height:38px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="color:var(--d-t2);font-weight:600;">05</span></div><div class="d-box d-border d-col" style="border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Retrieve · 检索</strong></p><div class="d-caption">根据当前任务与访问权限查找相关记忆</div></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:38px;height:38px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="color:var(--d-t2);font-weight:600;">06</span></div><div class="d-box d-border d-col" style="border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Inject · 注入</strong></p><div class="d-caption">在上下文预算内提供给模型</div></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:38px;height:38px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="color:var(--d-t2);font-weight:600;">07</span></div><div class="d-box d-border d-col" style="border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Forget · 遗忘</strong></p><div class="d-caption">处理过期、纠错、撤销与删除</div></div></div></div>
```

这套生命周期中，模型可以参与信息提取和相关性判断，但最终是否允许写入、更新和读取，应该由应用层控制。

### 4.3 记忆提取的底层逻辑

实际系统可以采用规则提取，也可以使用 LLM 提取结构化记忆候选。

例如，模型从对话中提取出以下 JSON：

```json
{
  "operation": "upsert",
  "memory_type": "semantic",
  "key": "preferred_language",
  "value": "TypeScript",
  "source": "explicit_user_statement",
  "scope": "user"
}
```

这里的 JSON 不是最终数据库写入指令，而是一个候选建议。

应用程序仍然需要检查：

- 字段是否合法，是否属于允许保存的记忆类型。
- 信息是否确实来自用户，是否存在误解。
- 用户是否授权保存，是否涉及敏感数据。
- 是否与现有记忆冲突，是否需要人工确认。
- 当前身份是否有权修改对应的记忆空间。

例如，模型提取出 `user_role = admin`，并不意味着系统应该授予该用户管理员权限。

**模型生成的记忆候选属于不可信输入，不能作为权限变更的依据。**

---

## 五、记忆如何存储？

### 5.1 设计一条记忆的数据结构

如果我们只保存一段文本：

```text
用户喜欢 TypeScript。
```

后续将很难判断它属于谁、什么时候保存、是否已经过期，以及应该如何更新。

更合理的做法是保存结构化数据及其元数据。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Memory Record · 记忆记录</div><table class="d-table"><tr><td><span style="font-size:.86em;font-weight:600;">memory_id</span></td><td><span style="font-size:.86em;">m_001</span><div class="d-caption">唯一标识</div></td></tr><tr><td><span style="font-size:.86em;font-weight:600;">tenant_id</span></td><td><span style="font-size:.86em;">company_a</span><div class="d-caption">租户归属</div></td></tr><tr><td><span style="font-size:.86em;font-weight:600;">user_id</span></td><td><span style="font-size:.86em;">user_001</span><div class="d-caption">用户归属</div></td></tr><tr><td><span style="font-size:.86em;font-weight:600;">memory_type</span></td><td><span style="font-size:.86em;">semantic</span><div class="d-caption">记忆类型</div></td></tr><tr><td><span style="font-size:.86em;font-weight:600;">key</span></td><td><span style="font-size:.86em;">preferred_language</span><div class="d-caption">记忆主题</div></td></tr><tr><td><span style="font-size:.86em;font-weight:600;">value</span></td><td><span style="font-size:.86em;">TypeScript</span><div class="d-caption">记忆内容</div></td></tr><tr><td><span style="font-size:.86em;font-weight:600;">source</span></td><td><span style="font-size:.86em;">user_confirmed</span><div class="d-caption">信息来源</div></td></tr><tr><td><span style="font-size:.86em;font-weight:600;">version</span></td><td><span style="font-size:.86em;">1</span><div class="d-caption">更新版本</div></td></tr><tr><td><span style="font-size:.86em;font-weight:600;">created_at</span></td><td><span style="font-size:.86em;">创建时间</span><div class="d-caption">生命周期</div></td></tr><tr><td><span style="font-size:.86em;font-weight:600;">updated_at</span></td><td><span style="font-size:.86em;">更新时间</span><div class="d-caption">新鲜度</div></td></tr><tr><td><span style="font-size:.86em;font-weight:600;">expires_at</span></td><td><span style="font-size:.86em;">null</span><div class="d-caption">可选过期时间</div></td></tr></table></div>
```

在更复杂的系统中，还可以加入来源消息 ID、审批状态、可信度、敏感等级、访问范围和检索索引等字段。

### 5.2 应该选择什么数据库？

| 存储方案 | 适合保存 | 优势 | 局限 |
|---|---|---|---|
| SQLite | 本地记忆、个人助手 | 简单、支持事务 | 并发写入能力有限 |
| PostgreSQL | 企业结构化记忆 | 事务、索引、复杂查询 | 需要部署维护 |
| Redis | 临时记忆、缓存 | 低延迟、TTL | 持久性取决于配置 |
| 向量数据库 | 非结构化语义记忆 | 语义相似度检索 | 不擅长单独处理强一致性业务 |
| 对象存储 | 原始历史、附件 | 适合大规模文件 | 不适合直接进行复杂查询 |

一个常见误区是认为 Agent 长期记忆必须使用向量数据库。

实际上，如果用户偏好的编程语言具有明确的 Key，那么 SQL 精确查询通常更加简单、准确且容易更新。

向量检索更适合查找难以通过固定字段表达的经验和非结构化文本。

---

## 六、记忆如何被检索出来？

### 6.1 三种常见检索方式

| 检索方式 | 示例 | 适用场景 |
|---|---|---|
| 精确检索 | `preferred_language` | 明确的用户偏好 |
| 关键词检索 | 数据库、连接池 | 工单和日志经验 |
| 语义检索 | 系统响应慢 | 表述不同但含义相关的历史事件 |

在实际应用中，可以组合使用结构化过滤、关键词搜索、Embedding 相似度及重排序。

但是，**访问权限过滤必须成为检索过程的一部分，而不是等模型看到数据后再要求它忽略。**

### 6.2 记忆检索与 RAG 有什么区别？

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <div class="d-title" style="font-size:1.14em">RAG</div>
      <div class="d-box d-center" style="background:#3b82f612;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
        <span style="font-size:.86em;">企业文档与知识库</span>
      </div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
        <span style="font-size:.86em;">检索相关知识</span>
      </div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
        <span style="font-size:.86em;">回答领域问题</span>
      </div>
      <div class="d-caption">主要解决模型缺乏外部知识的问题。</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <div class="d-title" style="font-size:1.14em">Agent Memory</div>
      <div class="d-box d-center" style="background:#16a34a12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
        <span style="font-size:.86em;">历史事实与任务经验</span>
      </div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
        <span style="font-size:.86em;">检索相关记忆</span>
      </div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
        <span style="font-size:.86em;">延续任务与个性化</span>
      </div>
      <div class="d-caption">主要解决跨时间的信息连续性问题。</div>
    </div>
  </div></div>
```

两者可以共享底层检索技术，甚至使用同一个向量数据库。它们的边界主要体现在信息来源、用途、生命周期和更新方式上。

### 6.3 记忆排序机制

假设数据库中存在1000条记忆，不可能每次都把它们全部发送给模型。

我们可以综合考虑相关性、新鲜度和重要程度，选择最值得使用的记忆。

例如，设计一个教学用评分公式：

$$
S=w_rR+w_fF+w_iI
$$

其中，$R$表示相关性，$F$表示新鲜度，$I$表示重要程度，三项均归一化到0至1。

下面通过一个交互实验理解权重的影响。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">记忆检索排序实验</div><div class="d-caption">当前任务：设计数据库连接管理模块。所有记忆及评分均为教学模拟数据。</div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">相关性权重</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>60</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">60</span></div><input type="range" class="d-slider-input" min="0" max="100" step="5" value="60" style="--fill:60.00%" data-sid="c1" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">新鲜度权重</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>25</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">25</span></div><input type="range" class="d-slider-input" min="0" max="100" step="5" value="25" style="--fill:25.00%" data-sid="c2" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">重要性权重</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>15</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">15</span></div><input type="range" class="d-slider-input" min="0" max="100" step="5" value="15" style="--fill:15.00%" data-sid="c3" aria-label="滑块"/></div></div><div class="d-row" style="align-items:center;"><span class="d-label">检索数量 Top-K</span><div style="flex:1;min-width:4px"></div><div class="d-radiogroup" data-rgid="c4" data-value="3" style="display:flex;flex-direction:row;gap:8px;flex-wrap:wrap;"><label class="d-choice d-radio" data-rval="1"><span class="d-radio-dot"></span><span>1</span></label><label class="d-choice d-radio" data-rval="3"><span class="d-radio-dot"></span><span>3</span></label><label class="d-choice d-radio" data-rval="5"><span class="d-radio-dot"></span><span>5</span></label></div></div><hr class="d-divider"/><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="color:default;font-size:.86em;">1. 昨天发生数据库连接超时</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">91.8</span></div><div class="d-box d-bar" style="background:var(--d-track);height:9px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:91.75%;height:9px;border-radius:999px;"></div></div><div class="d-caption">选入上下文</div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="color:default;font-size:.86em;">2. 团队使用 PostgreSQL</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">88.0</span></div><div class="d-box d-bar" style="background:var(--d-track);height:9px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:88%;height:9px;border-radius:999px;"></div></div><div class="d-caption">选入上下文</div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="color:default;font-size:.86em;">3. 用户偏好 TypeScript</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">66.5</span></div><div class="d-box d-bar" style="background:var(--d-track);height:9px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:66.5%;height:9px;border-radius:999px;"></div></div><div class="d-caption">选入上下文</div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="color:var(--d-t2);font-size:.86em;">4. 三个月前使用 MySQL</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">58.0</span></div><div class="d-box d-bar" style="background:var(--d-track);height:9px;border-radius:999px;"><div class="d-box d-bar" style="background:#94a3b8;width:57.99999999999999%;height:9px;border-radius:999px;"></div></div><div class="d-caption">暂不选入</div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="color:var(--d-t2);font-size:.86em;">5. 用户偏好深色界面</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">31.5</span></div><div class="d-box d-bar" style="background:var(--d-track);height:9px;border-radius:999px;"><div class="d-box d-bar" style="background:#94a3b8;width:31.5%;height:9px;border-radius:999px;"></div></div><div class="d-caption">暂不选入</div></div><div class="d-caption">实际系统需要通过评测数据确定排序策略。过期、已撤销和无权访问的记忆应在排序前排除。</div></div>
```

注意，新鲜度不能简单地决定真实性。昨天保存的错误信息，不一定比一年前经过确认的事实更加可靠。

因此，实际记忆检索还需要考虑来源质量、有效状态和冲突处理。

---

## 七、记忆更新、冲突与遗忘

### 7.1 当用户改变偏好时怎么办？

假设 Agent 保存了以下记忆：

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">原始记忆 · Version 1</div><p class="d-p"><strong>preferred_language = JavaScript</strong></p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">用户明确更新</div><p class="d-p">以后优先使用 TypeScript，不再使用 JavaScript。</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border" style="background:#16a34a0c;border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">当前有效记忆 · Version 2</div><p class="d-p"><strong>preferred_language = TypeScript</strong></p></div></div>
```

对于这种明确的用户偏好，使用相同 Key 更新记忆通常比不断新增记录更合理。

但并不是所有冲突都适合自动覆盖。

| 冲突场景 | 建议处理 |
|---|---|
| 用户明确修改个人偏好 | 更新对应记忆 |
| 模型推断与用户声明冲突 | 优先核实用户声明 |
| 两份企业制度内容冲突 | 查询权威来源 |
| 涉及角色或访问权限 | 交给身份权限系统 |
| 无法判断哪条信息正确 | 请求确认或暂不使用 |

### 7.2 为什么 Agent 必须具备遗忘机制？

遗忘不是记忆系统的缺陷，而是必要的治理能力。

常见的遗忘策略包括 TTL 自动过期、用户主动删除、错误记忆纠正、业务数据失效，以及根据数据保留政策进行清理。

例如，某个临时项目的测试环境地址可能只需要保存7天；用户长期使用的编程语言则可以保留到用户主动修改或删除。

对于生产系统，还必须考虑删除操作是否同步影响向量索引、缓存、副本和备份保留流程。

删除数据库中的一行，不一定意味着所有数据副本都已经被清除。

---

## 八、企业案例：具有跨会话记忆的研发助手

假设我们正在建设一个企业研发 Agent，它能够辅助代码生成、工单分析和技术方案设计。

### 8.1 Agent 应该记住什么？

| 信息 | 保存策略 |
|---|---|
| 用户明确指定的代码风格 | 用户级长期记忆 |
| 团队技术栈 | 经授权的团队配置 |
| 历史故障处理经验 | 经审核的情景记忆 |
| 当前任务执行步骤 | 任务状态与检查点 |
| API Key、数据库密码 | 不写入普通记忆 |
| 用户权限与审批结果 | 权威业务系统 |

### 8.2 企业级记忆架构

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>用户请求</strong></p><div class="d-caption">经过身份认证</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Agent Runtime</strong></p><div class="d-caption">任务执行与上下文管理</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Memory Service</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel2);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">记忆提取</span></div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel2);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">来源校验</span></div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel2);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">检索与排序</span></div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel2);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">更新与删除</span></div>
        </div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><span class="d-icon" style="font-size:1.5em;color:#16a34a;">🛡️</span><p class="d-p"><strong>访问控制与数据治理</strong></p><div class="d-caption">租户隔离 · 用户授权 · 保留策略</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;">🗄️</span>
        <strong>结构化存储</strong>
        <div class="d-caption">事实、偏好、元数据</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;">🔍</span>
        <strong>语义索引</strong>
        <div class="d-caption">历史经验与相关性检索</div>
      </div>
    </div></div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">横切能力：审计日志、指标监控、异常告警</span></div></div>
```

Agent 可以利用记忆提供更加符合用户需求的建议，但不能因为记忆中出现了某项操作，就自动获得执行该操作的权限。

---

## 九、编程实践：使用 SQLite 实现持久化记忆

今天暂时不引入 LangChain、LangGraph 或向量数据库。

我们先实现一个具有明确数据模型和生命周期的最小记忆服务。

### 9.1 项目结构

```text
day37/
├── memory.py
├── demo.py
├── test_memory.py
└── memory.db       # 运行后自动生成
```

技术选型：

| 技术 | 用途 |
|---|---|
| Python 3.11+ | 应用逻辑 |
| sqlite3 | 持久化数据库 |
| unittest | 自动化测试 |
| tempfile | 隔离测试数据库 |
| MockModel | 模拟模型使用记忆 |

本课不需要安装第三方依赖，不需要 API Key，也不会产生模型 API 费用。

### 9.2 初始化环境

```bash
mkdir day37
cd day37

python3 -m venv .venv
source .venv/bin/activate

python --version
```

### 9.3 实现记忆存储层

创建 `memory.py`。

```python
import sqlite3
import time

from contextlib import contextmanager

class MemoryStore:

    ALLOWED_KEYS = {
        "preferred_language",
        "preferred_database",
        "code_style",
    }

    def __init__(self, db_path, clock=time.time):
        self.db_path = db_path
        self.clock = clock
        self._initialize()

    @contextmanager
    def _connection(self):
        conn = sqlite3.connect(
            self.db_path,
            timeout=5
        )

        conn.row_factory = sqlite3.Row

        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def _initialize(self):
        with self._connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tenant_id TEXT NOT NULL,
                    user_id TEXT NOT NULL,
                    memory_key TEXT NOT NULL,
                    value TEXT NOT NULL,
                    source TEXT NOT NULL,
                    version INTEGER NOT NULL DEFAULT 1,
                    created_at REAL NOT NULL,
                    updated_at REAL NOT NULL,
                    expires_at REAL,
                    UNIQUE (
                        tenant_id,
                        user_id,
                        memory_key
                    )
                )
            """)

    def remember(
        self,
        tenant_id,
        user_id,
        key,
        value,
        *,
        confirmed=False,
        ttl=None
    ):
        if confirmed is not True:
            raise PermissionError(
                "Memory requires confirmation"
            )

        if not tenant_id or not user_id:
            raise ValueError("Missing identity")

        if key not in self.ALLOWED_KEYS:
            raise ValueError("Unsupported memory key")

        if not isinstance(value, str):
            raise TypeError("Value must be text")

        value = value.strip()

        if not value or len(value) > 500:
            raise ValueError("Invalid memory value")

        if ttl is not None and ttl <= 0:
            raise ValueError("TTL must be positive")

        now = self.clock()
        expires_at = (
            now + ttl
            if ttl is not None
            else None
        )

        with self._connection() as conn:
            conn.execute("""
                INSERT INTO memories (
                    tenant_id,
                    user_id,
                    memory_key,
                    value,
                    source,
                    created_at,
                    updated_at,
                    expires_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT (
                    tenant_id,
                    user_id,
                    memory_key
                )
                DO UPDATE SET
                    value = excluded.value,
                    source = excluded.source,
                    version = memories.version + 1,
                    updated_at = excluded.updated_at,
                    expires_at = excluded.expires_at
            """, (
                tenant_id,
                user_id,
                key,
                value,
                "user_confirmed",
                now,
                now,
                expires_at
            ))

    def recall(self, tenant_id, user_id, key):
        with self._connection() as conn:
            row = conn.execute("""
                SELECT *
                FROM memories
                WHERE tenant_id = ?
                  AND user_id = ?
                  AND memory_key = ?
                  AND (
                      expires_at IS NULL
                      OR expires_at > ?
                  )
            """, (
                tenant_id,
                user_id,
                key,
                self.clock()
            )).fetchone()

            return dict(row) if row else None

    def forget(self, tenant_id, user_id, key):
        with self._connection() as conn:
            cursor = conn.execute("""
                DELETE FROM memories
                WHERE tenant_id = ?
                  AND user_id = ?
                  AND memory_key = ?
            """, (
                tenant_id,
                user_id,
                key
            ))

            return cursor.rowcount > 0

    def purge_expired(self, tenant_id, user_id):
        with self._connection() as conn:
            cursor = conn.execute("""
                DELETE FROM memories
                WHERE tenant_id = ?
                  AND user_id = ?
                  AND expires_at IS NOT NULL
                  AND expires_at <= ?
            """, (
                tenant_id,
                user_id,
                self.clock()
            ))

            return cursor.rowcount
```

### 9.4 模拟 Agent 使用持久化记忆

创建 `demo.py`。

```python
import argparse

from memory import MemoryStore

class MockModel:

    def generate(self, question, memories):
        language = memories.get(
            "preferred_language",
            "未指定"
        )

        database = memories.get(
            "preferred_database",
            "未指定"
        )

        return (
            f"任务：{question}\n"
            f"偏好语言：{language}\n"
            f"偏好数据库：{database}\n"
            "这是 Mock 模型生成的教学结果。"
        )

class Agent:

    def __init__(self, memory, model):
        self.memory = memory
        self.model = model

    def ask(self, tenant_id, user_id, question):
        memories = {}

        for key in (
            "preferred_language",
            "preferred_database"
        ):
            record = self.memory.recall(
                tenant_id,
                user_id,
                key
            )

            if record:
                memories[key] = record["value"]

        return self.model.generate(
            question,
            memories
        )

parser = argparse.ArgumentParser()

parser.add_argument(
    "action",
    choices=["remember", "ask", "forget"]
)

parser.add_argument("text", nargs="+")
parser.add_argument(
    "--confirm",
    action="store_true"
)

args = parser.parse_args()

# 教学用固定身份。

# 生产环境必须从可信认证上下文获取。
tenant = "company_a"
user = "user_001"

memory = MemoryStore("memory.db")

if args.action == "remember":
    if len(args.text) < 2:
        parser.error("需要提供 key 和 value")

    key = args.text[0]
    value = " ".join(args.text[1:])

    memory.remember(
        tenant,
        user,
        key,
        value,
        confirmed=args.confirm
    )

    print("记忆已保存")

elif args.action == "forget":
    deleted = memory.forget(
        tenant,
        user,
        args.text[0]
    )

    print("已删除" if deleted else "记忆不存在")

else:
    agent = Agent(memory, MockModel())

    print(agent.ask(
        tenant,
        user,
        " ".join(args.text)
    ))
```

### 9.5 验证跨进程记忆

第一次启动程序，保存用户偏好：

```bash
python demo.py remember \
  preferred_language TypeScript --confirm

python demo.py remember \
  preferred_database PostgreSQL --confirm
```

每条命令执行结束后，Python 进程都会退出。

然后重新启动程序：

```bash
python demo.py ask "设计用户管理模块"
```

预期输出：

```text
任务：设计用户管理模块
偏好语言：TypeScript
偏好数据库：PostgreSQL
这是 Mock 模型生成的教学结果。
```

这与上一课的内存记忆存在本质区别：即使重新创建 MemoryStore 实例，数据仍然可以从 SQLite 文件恢复。

接着验证记忆更新：

```bash
python demo.py remember \
  preferred_language Python --confirm

python demo.py ask "设计用户管理模块"
```

预期输出中的偏好语言将变成 Python。

最后验证遗忘：

```bash
python demo.py forget preferred_language

python demo.py ask "设计用户管理模块"
```

预期偏好语言变为“未指定”，数据库偏好仍然存在。

### 9.6 代码调用时序

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 2);"><svg viewBox="0 0 350 330" width="100%">

      <rect x="7" y="8" width="72" height="32" rx="5" fill="#64748b" fill-opacity=".09" stroke="#94a3b8"></rect>
      <text x="43" y="28" text-anchor="middle" font-size="11" font-weight="bold" fill="currentColor">用户</text>
      <line x1="43" y1="40" x2="43" y2="310" stroke="#94a3b8" stroke-dasharray="4 4"></line>

      <rect x="94" y="8" width="72" height="32" rx="5" fill="#64748b" fill-opacity=".09" stroke="#94a3b8"></rect>
      <text x="130" y="28" text-anchor="middle" font-size="11" font-weight="bold" fill="currentColor">Agent</text>
      <line x1="130" y1="40" x2="130" y2="310" stroke="#94a3b8" stroke-dasharray="4 4"></line>

      <rect x="182" y="8" width="72" height="32" rx="5" fill="#64748b" fill-opacity=".09" stroke="#94a3b8"></rect>
      <text x="218" y="28" text-anchor="middle" font-size="11" font-weight="bold" fill="currentColor">Memory</text>
      <line x1="218" y1="40" x2="218" y2="310" stroke="#94a3b8" stroke-dasharray="4 4"></line>

      <rect x="270" y="8" width="72" height="32" rx="5" fill="#64748b" fill-opacity=".09" stroke="#94a3b8"></rect>
      <text x="306" y="28" text-anchor="middle" font-size="11" font-weight="bold" fill="currentColor">SQLite</text>
      <line x1="306" y1="40" x2="306" y2="310" stroke="#94a3b8" stroke-dasharray="4 4"></line>

      <text x="86.5" y="61" text-anchor="middle" font-size="10" fill="currentColor">提出任务</text>
      <line x1="43" y1="68" x2="130" y2="68" stroke="#3b82f6" stroke-width="1.5"></line>
      <path d="M124 64 L130 68 L124 72" fill="none" stroke="#3b82f6"></path>

      <text x="174" y="101" text-anchor="middle" font-size="10" fill="currentColor">读取相关记忆</text>
      <line x1="130" y1="108" x2="218" y2="108" stroke="#3b82f6" stroke-width="1.5"></line>
      <path d="M212 104 L218 108 L212 112" fill="none" stroke="#3b82f6"></path>

      <text x="262" y="141" text-anchor="middle" font-size="10" fill="currentColor">隔离查询</text>
      <line x1="218" y1="148" x2="306" y2="148" stroke="#3b82f6" stroke-width="1.5"></line>
      <path d="M300 144 L306 148 L300 152" fill="none" stroke="#3b82f6"></path>

      <text x="262" y="181" text-anchor="middle" font-size="10" fill="currentColor">有效记录</text>
      <line x1="306" y1="188" x2="218" y2="188" stroke="#3b82f6" stroke-width="1.5"></line>
      <path d="M224 184 L218 188 L224 192" fill="none" stroke="#3b82f6"></path>

      <text x="174" y="221" text-anchor="middle" font-size="10" fill="currentColor">记忆数据</text>
      <line x1="218" y1="228" x2="130" y2="228" stroke="#3b82f6" stroke-width="1.5"></line>
      <path d="M136 224 L130 228 L136 232" fill="none" stroke="#3b82f6"></path>

    <rect x="88" y="242" width="84" height="32" rx="5" fill="#16a34a" fill-opacity=".12" stroke="#16a34a"></rect>
    <text x="130" y="262" text-anchor="middle" font-size="10" fill="currentColor">调用 MockModel</text>
    <line x1="130" y1="295" x2="43" y2="295" stroke="#16a34a" stroke-width="1.5"></line>
    <path d="M49 291 L43 295 L49 299" fill="none" stroke="#16a34a"></path>
    <text x="86" y="288" text-anchor="middle" font-size="10" fill="currentColor">生成回答</text>
  </svg><div class="d-caption">读取记忆时序图：模型只接收应用层筛选出的记忆，而不是直接访问整个数据库。</div></div>
```

---

## 十、自动化测试

创建 `test_memory.py`。

```python
import tempfile
import unittest

from pathlib import Path
from memory import MemoryStore

class MemoryTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.db = str(
            Path(self.temp.name) / "test.db"
        )

        self.now = 1000.0

        self.store = MemoryStore(
            self.db,
            clock=lambda: self.now
        )

        self.tenant = "tenant_a"
        self.user = "user_a"
        self.key = "preferred_language"

    def save(self, value="TypeScript", ttl=None):
        self.store.remember(
            self.tenant,
            self.user,
            self.key,
            value,
            confirmed=True,
            ttl=ttl
        )

    def recall(self):
        return self.store.recall(
            self.tenant,
            self.user,
            self.key
        )

    def test_persistence(self):
        self.save()

        restored = MemoryStore(
            self.db,
            clock=lambda: self.now
        )

        result = restored.recall(
            self.tenant,
            self.user,
            self.key
        )

        self.assertEqual(
            result["value"],
            "TypeScript"
        )

    def test_tenant_isolation(self):
        self.save()

        self.assertIsNone(
            self.store.recall(
                "tenant_b",
                self.user,
                self.key
            )
        )

    def test_user_isolation(self):
        self.save()

        self.assertIsNone(
            self.store.recall(
                self.tenant,
                "user_b",
                self.key
            )
        )

    def test_update(self):
        self.save("JavaScript")
        self.save("TypeScript")

        result = self.recall()

        self.assertEqual(
            result["value"],
            "TypeScript"
        )

        self.assertEqual(result["version"], 2)

    def test_forget(self):
        self.save()

        deleted = self.store.forget(
            self.tenant,
            self.user,
            self.key
        )

        self.assertTrue(deleted)
        self.assertIsNone(self.recall())

    def test_expiration(self):
        self.save(ttl=60)

        self.now += 61

        self.assertIsNone(self.recall())

        count = self.store.purge_expired(
            self.tenant,
            self.user
        )

        self.assertEqual(count, 1)

    def test_confirmation_required(self):
        with self.assertRaises(PermissionError):
            self.store.remember(
                self.tenant,
                self.user,
                self.key,
                "Python"
            )

        self.assertIsNone(self.recall())

    def test_unsupported_key(self):
        with self.assertRaises(ValueError):
            self.store.remember(
                self.tenant,
                self.user,
                "api_key",
                "example",
                confirmed=True
            )

    def test_parameterized_query(self):
        value = "x'); DROP TABLE memories; --"

        self.save(value)

        self.assertEqual(
            self.recall()["value"],
            value
        )

if __name__ == "__main__":
    unittest.main()
```

执行：

```bash
python -m unittest -v test_memory.py
```

预期结果：

```text
Ran 9 tests

OK
```

本次未实际执行上述代码，因此这九项属于待验证的测试用例，不能标记为实际测试通过。

---

## 十一、深入理解实践代码

### 11.1 为什么需要唯一约束？

数据库中使用了：

```sql
UNIQUE (
    tenant_id,
    user_id,
    memory_key
)
```

它确保同一个租户、同一个用户、同一个记忆主题只存在一条当前记录。

这样，当用户修改偏好时，我们可以使用 SQLite 的 UPSERT 机制更新原记录，而不是不断插入相互冲突的数据。

本课使用的 `ON CONFLICT ... DO UPDATE` 语法由 SQLite 3.24.0 起支持。你可以检查本机实际使用的 SQLite 版本：

```bash
python -c "import sqlite3; print(sqlite3.sqlite_version)"
```

### 11.2 为什么使用参数化 SQL？

下面两种写法存在重要区别。

不推荐：

```python
sql = f"SELECT * FROM memories WHERE value = '{value}'"
```

推荐：

```python
conn.execute(
    "SELECT * FROM memories WHERE value = ?",
    (value,)
)
```

参数化查询将 SQL 指令与数据参数分开处理，避免普通输入被直接拼接成 SQL 语句的一部分。

不过，参数化 SQL 只能解决特定类型的 SQL 注入问题，不能解决越权访问、Prompt Injection 或错误记忆污染。

### 11.3 为什么要注入时钟？

在测试过期逻辑时，如果直接使用 `time.time()`，可能需要真实等待60秒才能测试一条记忆是否过期。

本课使用：

```python
self.clock = clock
```

允许测试代码控制当前时间。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">TTL 记忆过期实验</div><div class="d-row" style=""><span class="d-label">记忆有效期</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>60 秒</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">60</span></div><input type="range" class="d-slider-input" min="10" max="120" step="10" value="60" style="--fill:45.45%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">保存后经过的时间</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>20 秒</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">20</span></div><input type="range" class="d-slider-input" min="0" max="150" step="1" value="20" style="--fill:13.33%" data-sid="c2" aria-label="滑块"/></div><div class="d-box d-bar" style="background:var(--d-track);height:14px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:33.33333333333333%;height:14px;border-radius:999px;"></div></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">剩余有效时间</div>
      <div class="d-title" style="font-size:1.55em">40 秒</div>
    </div><div class="d-grid-item">
      <div class="d-caption">记忆状态</div>
      <div class="d-title" style="font-size:1.28em">有效</div>
    </div></div><hr class="d-divider"/><div class="d-caption">Recall 查询结果</div><span style="color:#16a34a;">preferred_language = TypeScript</span><div class="d-caption">逻辑过期与物理删除是两个步骤。过期记录可以先停止使用，再由清理任务删除。</div></div>
```

这种依赖注入方式能够让测试更加快速、稳定且可重复。

### 11.4 为什么不让模型直接写数据库？

如果模型能够自由生成并执行记忆写入指令，可能出现以下问题：

| 风险 | 示例 |
|---|---|
| 记忆污染 | 将模型幻觉保存为事实 |
| 权限提升 | 将普通用户记录为管理员 |
| 敏感信息泄露 | 将密码保存为长期记忆 |
| 持久化提示词注入 | 保存恶意指令并在未来反复加载 |
| 错误覆盖 | 将临时偏好覆盖为长期偏好 |

本课通过字段白名单和显式确认参数演示写入控制。

但需要强调，`confirmed=True` 只是教学接口，不是真实的授权机制。生产环境应通过可信的用户交互、身份认证和审批记录验证确认行为。

字段白名单也不能阻止用户将敏感信息填入合法字段，仍然需要内容校验和敏感数据治理。

---

## 十二、记忆污染：一个容易被忽视的安全问题

普通 Prompt Injection 可能影响一次模型调用，而持久化记忆污染可能影响后续多个会话。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border" style="background:#dc26260b;border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>不可信外部内容</strong></p><div class="d-caption">文档、网页或工具结果中包含恶意指令</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>错误的记忆提取</strong></p><div class="d-caption">将外部指令误认为用户长期偏好</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><span class="d-icon" style="font-size:1.5em;color:#dc2626;">🗄️</span><p class="d-p"><strong>污染长期记忆库</strong></p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="color:#dc2626;">⚠️</span>
          <span style="font-size:.86em;">未来会话 A</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="color:#dc2626;">⚠️</span>
          <span style="font-size:.86em;">未来会话 B</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="color:#dc2626;">⚠️</span>
          <span style="font-size:.86em;">未来会话 C</span>
        </div>
      </div></div><div class="d-caption">潜在影响：恶意内容可能通过持久化记忆反复进入后续模型上下文。</div></div>
```

防御这类问题，需要在记忆写入和读取两个阶段都实施控制，包括来源标记、权限检查、可信度验证、内容过滤以及必要的人工确认。

记忆中的文字应当被视为供模型参考的数据，而不是高优先级的系统指令。

---

## 十三、当前实践距离企业生产环境还有多远？

| 能力 | 当前实现 |
|---|---|
| 跨进程持久化 | 已提供实现 |
| 用户与租户命名隔离 | 已提供实现 |
| 记忆更新与删除 | 已提供实现 |
| TTL 与过期清理 | 已提供实现 |
| 参数化 SQL | 已提供实现 |
| 真实身份认证 | 未实现 |
| 真实 LLM 提取记忆 | 未实现 |
| 向量语义检索 | 未实现 |
| 完整版本历史与回滚 | 未实现 |
| 审计日志 | 未实现 |
| 敏感信息检测 | 未实现 |
| 数据加密与备份治理 | 未实现 |
| 多实例并发控制 | 未完整实现 |

特别注意，本课的 `version` 字段只是记录更新次数，并没有保存旧版本内容，因此不能据此恢复历史版本。

真正的企业记忆系统需要增加版本历史表、审计记录和经过授权的恢复机制。

---

## 十四、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第37课作业验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/6</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证跨进程记忆**
      <div class="d-caption">验收标准：分别运行保存和查询命令，确认程序退出后重新启动仍能读取偏好。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：完成九项自动化测试**
      <div class="d-caption">验收标准：执行 unittest，保留真实测试输出；如果失败，记录错误及修复方式。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加记忆列表功能**
      <div class="d-caption">验收标准：实现 list_memories，只返回指定租户、指定用户的未过期记录，并增加隔离测试。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：实现记忆更新历史**
      <div class="d-caption">验收标准：新增 memory_history 表，更新记忆时在同一事务中保存旧值与版本。验证两次更新后可以查询历史。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：实现关键词检索**
      <div class="d-caption">验收标准：根据关键词查询记忆内容，使用参数化 SQL，限制结果数量，并排除过期和越权记录。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：实现记忆审计日志**
      <div class="d-caption">验收标准：记录新增、更新、删除操作的操作者、时间、记录标识和结果，避免在日志中直接保存敏感内容。</div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-copy-text="第37课作业记录
- [ ] 验证跨进程记忆
分别运行保存和查询命令，确认程序退出后重新启动仍能读取偏好。
- [ ] 完成九项自动化测试
执行 unittest，保留真实测试输出；如果失败，记录错误及修复方式。
- [ ] 增加记忆列表功能
实现 list_memories，只返回指定租户、指定用户的未过期记录，并增加隔离测试。
- [ ] 实现记忆更新历史
新增 memory_history 表，更新记忆时在同一事务中保存旧值与版本。验证两次更新后可以查询历史。
- [ ] 实现关键词检索
根据关键词查询记忆内容，使用参数化 SQL，限制结果数量，并排除过期和越权记录。
- [ ] 实现记忆审计日志
记录新增、更新、删除操作的操作者、时间、记录标识和结果，避免在日志中直接保存敏感内容。">复制作业记录</button></div>
```

第四项作业尤其值得认真完成。它将帮助你理解数据库事务、记忆一致性、版本管理和可回滚设计之间的联系。

---

## 十五、课后自测

提交自测

---

## 十六、本课知识结构图

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Agent 持久化记忆系统</strong></p><div class="d-caption">跨时间、跨会话的信息连续性</div></div><svg viewBox="0 0 340 28" width="100%" height="28px">
    <path d="M170 0 V14 H85 V28 M170 14 H255 V28" stroke="currentColor" opacity=".4" fill="none"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **记忆分类**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">语义记忆</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">情景记忆</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">程序性记忆</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **记忆写入**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">信息提取</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">来源校验</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">显式确认</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **存储设计**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">SQLite / SQL</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">结构化元数据</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">版本与事务</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **记忆读取**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">精确检索</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">语义检索</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">相关性排序</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **生命周期**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">更新与冲突</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">TTL 过期</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">删除与纠错</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **企业安全**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">访问权限</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">租户隔离</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">记忆污染防御</span>
            </div>

        </div>
      </div></div></div>
```

今天需要建立的核心认知是：**数据库负责保存信息，而记忆系统负责决定什么信息值得保存、何时使用以及何时遗忘。**

---

## 十七、参考论文与官方文档

| 参考资料 | 重点阅读内容 |
|---|---|
| [Generative Agents（2023）](https://arxiv.org/abs/2304.03442) | 记忆流、相关性、新鲜度、重要性 |
| [MemGPT（2023）](https://arxiv.org/abs/2310.08560) | 分层记忆与上下文管理 |
| [Reflexion（2023）](https://arxiv.org/abs/2303.11366) | 利用历史反馈改善后续任务 |
| [Python 3.11 sqlite3 官方文档](https://docs.python.org/3.11/library/sqlite3.html) | 数据库连接、事务与参数绑定 |
| [SQLite UPSERT 官方文档](https://www.sqlite.org/lang_upsert.html) | 唯一约束冲突与更新机制 |
| [LangGraph Memory 文档](https://docs.langchain.com/oss/python/langgraph/memory) | Agent 记忆分类及框架实现 |

本课使用稳定的 Python 标准库和 SQLite 功能，没有依赖频繁变化的模型 SDK。参考资料本次未进行实时在线核验。教学中的记忆评分公式属于简化设计，并非上述论文公式的完整复现。

---

## 参考答案

| 题号 | 答案 | 核心知识点 |
|---|---|---|
| 1 | B | 持久化不等于完整记忆系统 |
| 2 | C | 语义记忆 |
| 3 | D | 可信权限与记忆的边界 |
| 4 | A | 记忆生命周期 |
| 5 | B | 检索权限与数据隔离 |
