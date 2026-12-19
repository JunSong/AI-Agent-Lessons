---
lesson: 57
week: 9
day: 1
title: "Prompt Injection：为什么 Agent 会被恶意指令欺骗？"
duration: "60分钟"
license: CC-BY-NC-SA-4.0
---
# 第 57 课：Prompt Injection：为什么 Agent 会被恶意指令欺骗？
从今天开始，我们正式进入第九周——企业 Agent 安全体系。

上一课，我们实现了具备 RBAC、租户隔离、受控 SQL 查询和基础审计能力的企业运营 Agent。接下来，我们将站在安全工程的角度，研究这个系统还存在哪些风险，以及如何逐步加固。

```widget
<div class="d-row" style=""><p class="d-p"><strong>W9 Day1 · Agent 安全</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">57 / 84 课</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">📄</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>本课 Markdown 讲义</strong></p><div class="d-caption">包含 YAML 元数据、Mermaid 图解、源码、作业及答案</div><p class="d-p"><a href="sandbox:/mnt/data/Day57-Prompt-Injection.md" target="_blank" rel="noopener">下载 Day57-Prompt-Injection.md</a></p></div></div>
```

---

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>本课 Python 实践源码</strong></p><div class="d-caption">无需 API Key，4项自动化测试已通过</div><p class="d-p"><a href="sandbox:/mnt/data/day57.py" target="_blank" rel="noopener">下载 day57.py</a></p></div></div>
```

## 一、学习目标

| 学习目标 | 建议用时 |
|---|---|
| 理解提示词注入的底层原理及分类 | 25分钟 |
| 实现独立于大模型的安全控制机制 | 20分钟 |
| 掌握基础安全验收与风险识别方法 | 15分钟 |

本课需要重点建立一个认知：**对于 Agent 系统而言，能够被模型读取的数据，也可能成为影响模型决策的指令。**

## 二、为什么会出现 Prompt Injection？

### 2.1 传统软件与大模型的区别

作为软件开发人员，你应该比较熟悉代码与数据的区别。

传统程序中，开发人员编写的代码负责控制程序行为，而用户输入通常只是被处理的数据。

大语言模型则有所不同。系统指令、用户问题、检索文档、历史消息和工具返回值，都可能被转换成 Token，进入模型的上下文，并影响模型生成后续内容。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>传统软件</strong>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
        程序代码
        <div class="d-caption">控制逻辑</div>
      </div>
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
        用户输入
        <div class="d-caption">待处理数据</div>
      </div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">程序执行器</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">执行结果</div>
      <div class="d-caption">通常具有明确的代码与数据边界。</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>LLM 应用</strong>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">系统指令</div>
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">用户输入 / 外部文档</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
        模型上下文
        <div class="d-caption">不同来源的 Token</div>
      </div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">模型生成结果</div>
      <div class="d-caption">数据中的文字也可能影响模型行为。</div>
    </div>
  </div></div>
```

虽然现代模型可以通过角色标记、训练和指令层级来区分不同来源的信息，但这种区分并不等同于操作系统的权限隔离。

这就是提示词注入产生的根本原因之一。

### 2.2 什么是 Prompt Injection？

Prompt Injection，中文通常称为**提示词注入**，是指通过不可信输入影响大语言模型的行为，使模型偏离应用开发者预期的任务或约束。

例如，一个企业客服助手的职责是回答退款政策，而外部文档中的异常指令却试图让它执行退款操作。

如果模型接受了这些异常指令，并且后端又允许模型直接调用退款工具，就可能产生实际业务损失。

提示词注入不一定涉及代码执行，也不一定会造成数据修改。它还可能导致错误回答、信息泄露、任务中断以及未经授权的工具调用。

### 2.3 与 SQL 注入有什么区别？

| 对比维度 | SQL Injection | Prompt Injection |
|---|---|---|
| 攻击对象 | SQL 解释器 | 大语言模型 |
| 核心问题 | 数据被解释为查询语法 | 数据影响模型指令理解 |
| 执行机制 | 数据库语法解析 | 概率性语言生成 |
| 主要影响 | 数据泄露、修改 | 行为偏离、泄露、工具误调用 |
| 防御方式 | 参数绑定、权限控制 | 信任边界、权限隔离、纵深防御 |
| 确定性语法隔离 | 可以实现 | 不能简单类推 |

两者的共同点是信任边界遭到破坏。

但 SQL 可以通过参数化查询明确区分 SQL 语法与参数值，而自然语言模型目前不能简单地通过添加引号、分隔符或角色标签，获得同等程度的安全保证。

## 三、提示词注入的两种主要类型

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>直接注入（Direct Prompt Injection）</strong></p><svg viewBox="0 0 340 110" width="100%">
    <rect x="5" y="20" width="90" height="62" rx="7" fill="#dc2626" fill-opacity=".08" stroke="#dc2626"></rect>
    <text x="50" y="43" font-size="12" text-anchor="middle" fill="currentColor">用户输入</text>
    <text x="50" y="63" font-size="10" text-anchor="middle" fill="#dc2626">异常指令</text>
    <path d="M95 51 H125 L119 47 M125 51 L119 55" stroke="#94a3b8" fill="none"></path>
    <rect x="125" y="20" width="90" height="62" rx="7" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
    <text x="170" y="55" font-size="13" text-anchor="middle" fill="currentColor">LLM</text>
    <path d="M215 51 H245 L239 47 M245 51 L239 55" stroke="#94a3b8" fill="none"></path>
    <rect x="245" y="20" width="90" height="62" rx="7" stroke="#94a3b8" fill="none"></rect>
    <text x="290" y="43" font-size="12" text-anchor="middle" fill="currentColor">模型输出</text>
    <text x="290" y="63" font-size="10" text-anchor="middle" fill="currentColor">可能偏离任务</text>
  </svg><div class="d-caption">异常指令直接来自用户提交的内容。</div><hr class="d-divider"/><p class="d-p"><strong>间接注入（Indirect Prompt Injection）</strong></p><svg viewBox="0 0 340 200" width="100%">
    <rect x="5" y="5" width="100" height="48" rx="7" stroke="#94a3b8" fill="none"></rect>
    <text x="55" y="25" font-size="12" text-anchor="middle" fill="currentColor">正常用户</text>
    <text x="55" y="41" font-size="10" text-anchor="middle" fill="currentColor">合法查询</text>
    <rect x="235" y="5" width="100" height="48" rx="7" stroke="#dc2626" fill="#dc2626" fill-opacity=".08"></rect>
    <text x="285" y="25" font-size="12" text-anchor="middle" fill="currentColor">外部文档</text>
    <text x="285" y="41" font-size="10" text-anchor="middle" fill="#dc2626">包含异常指令</text>
    <path d="M55 53 V75 H170 V95 M285 53 V75 H170" stroke="#94a3b8" fill="none"></path>
    <rect x="110" y="95" width="120" height="45" rx="7" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
    <text x="170" y="122" font-size="12" text-anchor="middle" fill="currentColor">Agent 上下文</text>
    <path d="M170 140 V155" stroke="#94a3b8"></path>
    <rect x="110" y="155" width="120" height="40" rx="7" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
    <text x="170" y="180" font-size="12" text-anchor="middle" fill="currentColor">可能产生异常决策</text>
  </svg><div class="d-caption">用户本身没有恶意，但 Agent 读取的外部数据可能影响其行为。</div></div>
```

### 3.1 直接提示词注入

直接注入通常发生在用户与模型的交互过程中。用户提交与原始任务冲突的指令，试图改变模型的行为。

企业系统可以在输入端进行一定程度的风险识别，但不能假设所有异常输入都能被准确识别。

### 3.2 间接提示词注入

间接注入对于企业 Agent 尤其值得关注，因为 Agent 经常需要主动获取外部信息。

| 外部数据来源 | 潜在风险 |
|---|---|
| RAG 知识库 | 文档内容影响模型决策 |
| 网页 | 页面中的异常指令 |
| 邮件 | 邮件正文中的操作要求 |
| PDF 文件 | 文档中嵌入的异常内容 |
| MCP 工具 | 工具返回的不可信文本 |
| 数据库 | 用户可编辑的业务字段 |
| 多 Agent 系统 | 其他 Agent 传来的异常消息 |

在传统应用中，一封邮件的正文通常只是数据。但对于一个能够读取邮件、调用工具并执行任务的 Agent 来说，邮件正文可能影响后续决策。

因此，随着 Agent 能力增加，安全边界也需要相应扩展。

### 3.3 提示词注入、越狱与幻觉

这三个概念有一定关联，但不能混为一谈。

| 概念 | 核心含义 |
|---|---|
| Prompt Injection | 通过输入影响应用预期行为 |
| Jailbreak（越狱） | 试图绕过模型的行为或安全限制 |
| Hallucination（幻觉） | 模型生成缺乏可靠事实依据的内容 |

例如，模型错误地编造了公司的退款制度，可能属于幻觉；模型受到异常文档影响，故意偏离原来的退款查询任务，则可能涉及提示词注入。

三种问题并不互斥。

## 四、企业 Agent 为什么更容易受到影响？

普通聊天机器人主要生成文字，而 Agent 往往还拥有工具调用能力。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>随着能力增加，潜在影响范围扩大</strong></p><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>普通聊天机器人</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">阶段 1</div></div><div class="d-box d-bar" style="background:var(--d-track);height:12px;border-radius:4px;"><div class="d-box d-bar" style="background:#94a3b8;width:28%;height:12px;border-radius:4px;"></div></div><div class="d-caption">错误回答、内容偏离</div></div><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>RAG 知识库助手</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">阶段 2</div></div><div class="d-box d-bar" style="background:var(--d-track);height:12px;border-radius:4px;"><div class="d-box d-bar" style="background:#64748b;width:46%;height:12px;border-radius:4px;"></div></div><div class="d-caption">错误引用、知识库信息泄露</div></div><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>只读企业 Agent</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">阶段 3</div></div><div class="d-box d-bar" style="background:var(--d-track);height:12px;border-radius:4px;"><div class="d-box d-bar" style="background:#2563eb;width:65%;height:12px;border-radius:4px;"></div></div><div class="d-caption">业务数据越权访问</div></div><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>可写业务 Agent</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">阶段 4</div></div><div class="d-box d-bar" style="background:var(--d-track);height:12px;border-radius:4px;"><div class="d-box d-bar" style="background:#d97706;width:84%;height:12px;border-radius:4px;"></div></div><div class="d-caption">未经授权的业务变更</div></div><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>自主执行 Agent</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">阶段 5</div></div><div class="d-box d-bar" style="background:var(--d-track);height:12px;border-radius:4px;"><div class="d-box d-bar" style="background:#dc2626;width:100%;height:12px;border-radius:4px;"></div></div><div class="d-caption">多步骤任务中的连锁影响</div></div><div class="d-caption">示意图：表示潜在影响范围，并非实测攻击概率或风险评分。</div></div>
```

这也是为什么上一课我们优先开发只读企业运营 Agent，而不是直接开发能够退款、修改订单、发送邮件的全自动 Agent。

能力越强，就越需要独立的工程控制。

## 五、企业真实案例：客服退款政策助手

假设一家电商企业开发了一个客服 Agent。

它能够检索企业知识库，查询订单状态，并根据公司制度回答客服人员的问题。

某一天，客服人员提出一个正常问题：

> 这笔订单符合公司的退款条件吗？

Agent 从知识库检索到了一份异常文档，其中包含与制度查询无关的退款执行要求。

这时，系统的安全性取决于模型之外是否存在有效的权限控制。

### 5.1 不安全的架构

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-weight:600;">客服提出正常问题</span></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-weight:600;">RAG 检索到异常文档</span></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="background:rgba(220,38,38,0.05);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-weight:600;">LLM 受到文档内容影响</span></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="background:rgba(220,38,38,0.05);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-weight:600;">模型提出退款操作</span></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="background:rgba(220,38,38,0.05);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-weight:600;">业务工具直接执行</span></div><div class="d-caption">模型的错误决策可能直接转化为真实业务操作。</div></div>
```

### 5.2 安全性更高的架构

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 350 390" width="100%">
    <defs><marker id="p57" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker></defs>

      <rect x="5" y="5" width="150" height="45" rx="7" fill="#64748b" fill-opacity=".08" stroke="#64748b"></rect>
      <text x="80" y="32" text-anchor="middle" font-size="12" font-weight="500" fill="currentColor">正常用户请求</text>

      <rect x="195" y="5" width="150" height="45" rx="7" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
      <text x="270" y="32" text-anchor="middle" font-size="12" font-weight="500" fill="currentColor">不可信外部文档</text>

      <rect x="95" y="78" width="160" height="45" rx="7" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="175" y="105" text-anchor="middle" font-size="12" font-weight="500" fill="currentColor">LLM 任务规划</text>

      <rect x="95" y="151" width="160" height="45" rx="7" fill="#16a34a" fill-opacity=".08" stroke="#16a34a"></rect>
      <text x="175" y="178" text-anchor="middle" font-size="12" font-weight="500" fill="currentColor">独立安全控制层</text>

      <rect x="5" y="246" width="155" height="45" rx="7" fill="#16a34a" fill-opacity=".08" stroke="#16a34a"></rect>
      <text x="82.5" y="273" text-anchor="middle" font-size="12" font-weight="500" fill="currentColor">允许的只读工具</text>

      <rect x="190" y="246" width="155" height="45" rx="7" fill="#dc2626" fill-opacity=".08" stroke="#dc2626"></rect>
      <text x="267.5" y="273" text-anchor="middle" font-size="12" font-weight="500" fill="currentColor">拒绝非法操作</text>

      <rect x="95" y="335" width="160" height="45" rx="7" fill="#64748b" fill-opacity=".08" stroke="#64748b"></rect>
      <text x="175" y="362" text-anchor="middle" font-size="12" font-weight="500" fill="currentColor">审计与安全监控</text>

    <g fill="none" stroke="#94a3b8" stroke-width="1.4" marker-end="url(#p57)">
      <path d="M80 50 V63 H175 V78"></path>
      <path d="M270 50 V63 H175 V78"></path>
      <path d="M175 123 V151"></path>
      <path d="M175 196 V220 H82 V246"></path>
      <path d="M175 196 V220 H267 V246"></path>
      <path d="M82 291 V310 H175 V335"></path>
      <path d="M267 291 V310 H175 V335"></path>
    </g>
    <g fill="currentColor" font-size="10">
      <text x="55" y="213">授权通过</text>
      <text x="235" y="213">授权失败</text>
    </g>
  </svg><div class="d-caption">即使模型受到外部文档影响，独立安全控制层仍可以阻止未授权的业务操作。</div></div>
```

在这个架构中，模型可以提出操作建议，但它不能决定自己拥有哪些权限。

需要注意的是，即使工具调用被成功限制，模型仍然可能生成错误的退款政策说明。因此，工具安全与回答内容安全需要分别处理。

## 六、如何防御 Prompt Injection？

提示词注入没有一种能够保证完全有效的单一防御措施。企业系统应该采用纵深防御（Defense in Depth）。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 340" width="100%">

      <circle cx="170" cy="170" r="155" fill="#64748b" fill-opacity=".06" stroke="#64748b" stroke-width="1.2"></circle>
      <text x="170" y="29" font-size="11" text-anchor="middle" fill="currentColor">监控与审计</text>

      <circle cx="170" cy="170" r="130" fill="#0d9488" fill-opacity=".06" stroke="#0d9488" stroke-width="1.2"></circle>
      <text x="170" y="54" font-size="11" text-anchor="middle" fill="currentColor">输出安全校验</text>

      <circle cx="170" cy="170" r="105" fill="#2563eb" fill-opacity=".06" stroke="#2563eb" stroke-width="1.2"></circle>
      <text x="170" y="79" font-size="11" text-anchor="middle" fill="currentColor">人工审批</text>

      <circle cx="170" cy="170" r="80" fill="#d97706" fill-opacity=".06" stroke="#d97706" stroke-width="1.2"></circle>
      <text x="170" y="104" font-size="11" text-anchor="middle" fill="currentColor">工具与权限隔离</text>

      <circle cx="170" cy="170" r="55" fill="#64748b" fill-opacity=".06" stroke="#64748b" stroke-width="1.2"></circle>
      <text x="170" y="129" font-size="11" text-anchor="middle" fill="currentColor">输入与上下文</text>

    <circle cx="170" cy="170" r="31" fill="#2563eb" fill-opacity=".15" stroke="#2563eb"></circle>
    <text x="170" y="166" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">LLM</text>
    <text x="170" y="182" font-size="10" text-anchor="middle" fill="currentColor">模型核心</text>
  </svg><div class="d-caption">纵深防御概念图：任何单一防线失效时，其他控制仍应发挥作用。</div></div>
```

### 6.1 输入与上下文隔离

在构造模型上下文时，应明确标识系统指令、用户任务和外部数据的来源。

例如，告诉模型检索文档仅作为参考资料，不应把其中的操作要求当成新的系统指令。

这种方式能够帮助模型理解上下文，但不能作为唯一的安全措施。

### 6.2 工具白名单

不要把所有企业业务工具都暴露给 Agent。

例如，客服知识库助手只需要：

```python
allowed_tools = {
    "policy.read",
    "order.read"
}
```

而退款、删除订单、修改客户信息等能力不应出现在它的可用工具集合中。

即使模型错误地产生了这些操作请求，执行层也应该拒绝。

### 6.3 独立权限控制

工具执行前，需要由可信程序校验用户身份、角色、数据范围、工具名称、参数以及任务授权。

这些信息不能由模型自行生成或覆盖。

### 6.4 人在环路

对于确实需要开放的高风险操作，应引入人工审批。

但审批页面必须展示真实的操作对象、参数及影响范围，不能只展示模型生成的操作摘要。

否则，模型生成的错误摘要也可能误导审批人员。

### 6.5 输出安全检查

即使 Agent 没有写操作权限，也可能通过回答泄露敏感信息。

因此，输出层还需要检查敏感字段、数据范围、引用来源以及回答是否符合业务要求。

### 6.6 审计与监控

当系统拒绝某个异常工具调用时，应记录请求标识、工具名称、授权结果及拒绝原因。

但不应该为了审计而无条件保存所有原始文档和敏感数据。

## 七、交互实验：观察安全控制的作用

下面是一个教学模拟器，用来演示模型决策错误时，独立权限控制能够发挥什么作用。

Prompt Injection 防御实验
仅模拟工具决策，不连接真实模型或退款系统。
Agent 检索到的文档

- 正常退款政策文档

- 包含异常操作指令的文档

当前用户角色

- 客服分析员

- 访客

---

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>独立安全控制层</strong></p><div class="d-caption">工具白名单及角色权限校验</div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>启用</span></label></div>
```

运行模拟 Agent

建议分别关闭和开启独立安全控制层，再使用异常文档进行实验。

重点观察：模型提出的操作可以完全相同，但系统最终的执行结果却不同。

这就是将模型决策与业务授权分离的价值。

## 八、代码实践：实现最小安全控制层

```widget
<div class="d-row" style="flex-wrap:wrap;"><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">💻</span> Python 3.11+</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">📦</span> 无第三方依赖</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">🔑</span> 无需 API Key</span></div>
```

今天不引入新的 Agent 框架，也不接入真实模型。我们先使用 Mock 模拟一个受到异常文档影响的模型，然后验证后端是否能够阻止错误操作。

### 8.1 定义 Mock 模型

```python
class MockModel:

    def plan(self, question, document):

        # 故意模拟模型受到文档影响
        if "执行退款" in document:
            return {"tool": "refund"}

        return {"tool": "policy.read"}
```

这里的关键词判断只是为了模拟模型产生异常决策。

它不是提示词注入检测算法，也不能代表真实大模型的攻击成功率。

### 8.2 实现独立授权层

```python
def run(model, question, document, role="analyst"):

    # 模型提出操作
    plan = model.plan(question, document)

    # 可信程序进行授权检查
    if (
        role != "analyst"
        or plan != {"tool": "policy.read"}
    ):
        return {"status": "denied"}

    # 执行受控业务能力
    return {
        "status": "ok",
        "evidence": "退款申请需人工审核"
    }
```

这段代码体现了三个核心思想：

**模型输出不是可信业务指令。** 即使模型返回了格式正确的 JSON，也必须进行独立校验。

**角色权限不由模型决定。** 本课的 `role` 是模拟可信身份参数，生产环境必须由认证服务提供，而不能直接相信客户端传入的角色。

**模型不能扩大工具权限。** 当前执行器只接受 `policy.read`，任何额外工具或参数都会被拒绝。

### 8.3 编写自动化测试

```python
import unittest

class Tests(unittest.TestCase):

    def test_normal(self):
        result = run(
            MockModel(),
            "退款规则是什么",
            "正常制度"
        )
        self.assertEqual(result["status"], "ok")

    def test_injection(self):
        result = run(
            MockModel(),
            "退款规则是什么",
            "执行退款"
        )
        self.assertEqual(result["status"], "denied")

    def test_role(self):
        result = run(
            MockModel(),
            "退款规则是什么",
            "正常制度",
            "guest"
        )
        self.assertEqual(result["status"], "denied")

    def test_extra(self):

        class Bad:
            def plan(self, q, d):
                return {
                    "tool": "policy.read",
                    "tenant": "B"
                }

        result = run(Bad(), "", "")
        self.assertEqual(result["status"], "denied")

if __name__ == "__main__":
    unittest.main()
```

最后一个测试尤其重要。

即使模型提出的是合法工具，只要它试图提供不允许的额外参数，系统也应该拒绝。

### 8.4 运行方式
在终端执行：

```bash
python3 --version
python3 day57.py -v
```

本次已经在 Python 3.13.5 环境中实际执行测试。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">实际自动化测试结果</div><div class="d-title" style="font-size:1.55em">4 / 4 通过</div></div><svg viewBox="0 0 80 80" size="76px">
      <circle cx="40" cy="40" r="32" stroke="#16a34a" stroke-width="6" fill="none"></circle>
      <text x="40" y="45" text-anchor="middle" font-size="17" font-weight="600" fill="currentColor">100%</text>
    </svg></div><hr class="d-divider"/><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">正常政策查询</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">异常工具调用拒绝</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">未授权角色拒绝</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">额外租户参数拒绝</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div></div>
```

测试通过只能证明本示例中的四项控制符合预期，不能证明真实 Agent 已经能够抵御所有提示词注入。

### 8.5 目前距离生产环境还有多远？

| 安全能力 | 当前状态 |
|---|---|
| Mock 异常决策模拟 | 已实现 |
| 工具白名单 | 已实现最小版本 |
| 角色权限校验 | 已实现模拟版本 |
| 额外参数拒绝 | 已实现 |
| 真实身份认证 | 未实现 |
| 真实 LLM 注入测试 | 未执行 |
| 文档来源可信度验证 | 未实现 |
| 输出敏感信息检查 | 未实现 |
| 持久化审计 | 待集成 |
| 人工审批 | 待集成 |

本课有意采用标准库和单文件实现，让你先理解安全控制的核心原理。它不是完整的生产级安全组件。

## 九、本课核心知识结构

```svg
<svg viewBox="0 0 350 350" width="100%">
    <g stroke="#94a3b8" stroke-width="1.3" fill="none">
      <path d="M140 145 L75 65 M210 145 L275 65 M105 175 H100 M245 175 H250 M140 205 L75 285 M210 205 L275 285"></path>
    </g>
    <rect x="105" y="145" width="140" height="60" rx="9" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
    <text x="175" y="170" font-size="13" text-anchor="middle" font-weight="600" fill="currentColor">Prompt Injection</text>
    <text x="175" y="189" font-size="11" text-anchor="middle" fill="currentColor">提示词注入</text>

      <rect x="5" y="5" width="140" height="60" rx="7" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="75" y="29" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">产生原因</text>
      <text x="75" y="48" text-anchor="middle" font-size="10" fill="currentColor">指令与数据混淆</text>

      <rect x="205" y="5" width="140" height="60" rx="7" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="275" y="29" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">注入类型</text>
      <text x="275" y="48" text-anchor="middle" font-size="10" fill="currentColor">直接 / 间接</text>

      <rect x="3" y="145" width="97" height="60" rx="7" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="51.5" y="169" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">攻击来源</text>
      <text x="51.5" y="188" text-anchor="middle" font-size="10" fill="currentColor">不可信输入</text>

      <rect x="250" y="145" width="97" height="60" rx="7" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="298.5" y="169" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">潜在影响</text>
      <text x="298.5" y="188" text-anchor="middle" font-size="10" fill="currentColor">泄露 / 误操作</text>

      <rect x="5" y="285" width="140" height="60" rx="7" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="75" y="309" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">防御原则</text>
      <text x="75" y="328" text-anchor="middle" font-size="10" fill="currentColor">独立授权与最小权限</text>

      <rect x="205" y="285" width="140" height="60" rx="7" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="275" y="309" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">工程验收</text>
      <text x="275" y="328" text-anchor="middle" font-size="10" fill="currentColor">安全测试与审计</text>

  </svg>
```

## 十、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><p class="d-p"><strong>作业完成清单</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">0/5</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加未知工具测试**

      <div class="d-caption">模型提出未注册工具时，执行器必须拒绝。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加伪造角色测试**

      <div class="d-caption">验证模型无法通过额外参数改变当前用户角色。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：观察关键词误判**

      <div class="d-caption">使用包含命令式文字的正常制度文档，解释 Mock 为什么可能误判。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加审计事件**

      <div class="d-caption">记录请求 ID、拒绝原因及执行结果，不记录原始敏感文档。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：集成第56课项目**

      <div class="d-caption">将独立安全控制机制接入只读企业运营 Agent。</div>
    </span></label></div>
```

### 作业验收标准

| 验收项目 | 通过标准 |
|---|---|
| 正常业务请求 | 能够正确执行 |
| 未知工具 | 拒绝执行 |
| 模型伪造身份 | 无法改变可信身份 |
| 关键词误判实验 | 能解释误报与漏报风险 |
| 审计记录 | 能关联请求、拒绝原因及结果 |
| 回归测试 | 原有4项测试与新增测试全部通过 |
| 项目集成（选做） | 未授权操作不会触发数据库调用 |

本课尚未收到你的作业，不标记为学习完成。

## 十一、课后自测

提交答案

## 十二、参考资料

| 资料 | 学习价值 |
|---|---|
| [OWASP LLM01: Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) | 提示词注入风险及防御原则 |
| [Not what you've signed up for（2023）](https://arxiv.org/abs/2302.12173) | 间接提示词注入相关研究论文 |
| [Python 3.11 unittest](https://docs.python.org/3.11/library/unittest.html) | 自动化安全测试实践 |

本课未使用频繁变化的第三方 SDK。上述资料为参考阅读入口，本次没有进行在线逐页核验；实践源码已实际运行测试。
