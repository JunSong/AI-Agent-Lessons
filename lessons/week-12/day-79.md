---
lesson: 79
week: 12
day: 2
title: "企业 Agent 的需求分析与验收标准"
duration: "70分钟"
license: CC-BY-NC-SA-4.0
---
# 第 79 课：企业 Agent 的需求分析与验收标准
上一课，我们学习了如何选择企业 Agent 的业务场景，以及如何通过 ROI 判断项目是否值得投入。

今天，我们要解决从商业价值到工程交付之间的关键问题：**如何将一个模糊的 AI 需求，转化为开发人员能够实施、测试人员能够验证、企业负责人能够验收的技术项目。**

```widget
<div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">课程推送进度</div><div style="flex:1;min-width:4px"></div><div class="d-title" style="font-size:1.28em">79 / 84</div></div>
```

## 一、学习目标

| 学习目标 | 时间 |
|---|---|
| 理解传统软件与 Agent 系统在需求分析上的区别 | 25分钟 |
| 掌握企业 Agent 的需求文档、权限矩阵与验收指标设计 | 25分钟 |
| 实现一个可自动判断 Agent 是否满足验收条件的程序 | 20分钟 |

## 二、为什么 Agent 的需求分析更加困难？

### 2.1 传统软件与 Agent 的本质区别

假设我们要开发一个企业 IT 运维工单系统。

传统软件的需求可能是：

用户提交工单后，如果工单优先级为 P0，则通知值班工程师。

这个需求具有明确的输入、处理逻辑和预期输出。

而 Agent 系统的需求可能是：

根据用户描述、监控指标、历史工单和故障知识库，分析系统异常的可能原因，并提供处理建议。

这里就出现了一个问题：同一个输入，可能产生多种合理的输出。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 285" width="100%">
    <text x="80" y="20" font-size="13" font-weight="bold" text-anchor="middle" fill="#2563eb">传统软件</text>
    <text x="260" y="20" font-size="13" font-weight="bold" text-anchor="middle" fill="#7c3aed">Agent 系统</text>

      <rect x="5" y="35" width="150" height="34" rx="5" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="80" y="56" font-size="12" text-anchor="middle" fill="currentColor">相同输入</text>
      <path d="M80 69 V90" stroke="#2563eb"></path>

      <rect x="185" y="35" width="150" height="34" rx="5" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
      <text x="260" y="56" font-size="12" text-anchor="middle" fill="currentColor">相同输入</text>
      <path d="M260 69 V90" stroke="#7c3aed"></path>

    <rect x="5" y="90" width="150" height="48" rx="5" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
    <text x="80" y="110" font-size="12" text-anchor="middle" fill="currentColor">确定性业务规则</text>
    <text x="80" y="126" font-size="10" text-anchor="middle" fill="currentColor">if / else / SQL</text>
    <rect x="185" y="90" width="150" height="48" rx="5" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
    <text x="260" y="110" font-size="12" text-anchor="middle" fill="currentColor">模型推理与工具调用</text>
    <text x="260" y="126" font-size="10" text-anchor="middle" fill="currentColor">LLM + Context + Tools</text>
    <path d="M80 138 V170 M260 138 V153 H210 V170 M260 153 V170 M260 153 H310 V170" stroke="#94a3b8" fill="none"></path>
    <rect x="5" y="170" width="150" height="36" rx="5" fill="#059669" fill-opacity=".1" stroke="#059669"></rect>
    <text x="80" y="192" font-size="12" text-anchor="middle" fill="#059669">确定性结果</text>

      <rect x="185" y="170" width="48" height="36" rx="4" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
      <text x="209" y="192" font-size="10" text-anchor="middle" fill="currentColor">结果A</text>

      <rect x="236" y="170" width="48" height="36" rx="4" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
      <text x="260" y="192" font-size="10" text-anchor="middle" fill="currentColor">结果B</text>

      <rect x="287" y="170" width="48" height="36" rx="4" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
      <text x="311" y="192" font-size="10" text-anchor="middle" fill="currentColor">结果C</text>

    <text x="80" y="236" font-size="11" text-anchor="middle" fill="currentColor">验证结果是否符合规则</text>
    <text x="260" y="236" font-size="11" text-anchor="middle" fill="currentColor">验证结果是否满足目标</text>
    <text x="170" y="269" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">两类系统需要不同的验收方法</text>
  </svg><div class="d-caption">图1：确定性业务逻辑与生成式 Agent 的验收差异。实际传统系统也可能受到外部状态变化影响。</div></div>
```

| 对比维度 | 传统软件 | Agent 系统 |
|---|---|---|
| 业务逻辑 | 开发者预先编写 | 部分由模型动态决定 |
| 输出结果 | 通常具有明确预期 | 可能存在多个合理答案 |
| 功能测试 | 精确值断言 | 精确断言与语义评测结合 |
| 错误类型 | 程序缺陷、业务异常 | 额外包含幻觉、错误规划 |
| 权限控制 | 应用程序控制 | 应用程序控制，不能依赖模型自律 |
| 回归风险 | 代码与配置变化 | 额外包含模型、Prompt、知识库变化 |

因此，企业 Agent 的需求设计必须同时考虑两个层面：**模型能力的不确定性，以及工程控制的确定性。**

### 2.2 一个常见的错误需求

产品经理提出：

> 开发一个智能运维 Agent，能够自动分析所有故障，准确率达到99%，并自动解决问题。

这个需求看起来很完整，实际上无法直接实施。

| 模糊描述 | 必须进一步明确的问题 |
|---|---|
| 智能运维 | 支持哪些系统和服务？ |
| 所有故障 | 包括网络、数据库、应用还是硬件？ |
| 准确率99% | 如何定义正确？测试集是什么？ |
| 自动解决 | 是否允许重启服务、修改配置？ |
| 自动分析 | 数据不足时如何处理？ |
| 故障处理 | 谁承担最终操作责任？ |

如果这些问题没有明确答案，开发团队即使完成了系统，也无法证明系统满足了需求。

## 三、企业 Agent 的五层需求模型

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 350" width="100%">

      <rect x="10" y="5" width="320" height="53" rx="6" stroke="#059669" fill="#059669" fill-opacity=".07"></rect>
      <text x="170" y="26" font-size="14" font-weight="bold" text-anchor="middle" fill="#059669">L1 业务目标</text>
      <text x="170" y="44" font-size="10.5" text-anchor="middle" fill="currentColor">为什么开发？创造什么价值？</text>
      <path d="M170 58 v15" stroke="#94a3b8"></path>

      <rect x="19" y="73" width="302" height="53" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="170" y="94" font-size="14" font-weight="bold" text-anchor="middle" fill="#2563eb">L2 功能需求</text>
      <text x="170" y="112" font-size="10.5" text-anchor="middle" fill="currentColor">用户可以使用哪些功能？</text>
      <path d="M170 126 v15" stroke="#94a3b8"></path>

      <rect x="28" y="141" width="284" height="53" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".07"></rect>
      <text x="170" y="162" font-size="14" font-weight="bold" text-anchor="middle" fill="#7c3aed">L3 Agent 能力需求</text>
      <text x="170" y="180" font-size="10.5" text-anchor="middle" fill="currentColor">需要哪些理解、推理与工具能力？</text>
      <path d="M170 194 v15" stroke="#94a3b8"></path>

      <rect x="37" y="209" width="266" height="53" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".07"></rect>
      <text x="170" y="230" font-size="14" font-weight="bold" text-anchor="middle" fill="#d97706">L4 工程与安全约束</text>
      <text x="170" y="248" font-size="10.5" text-anchor="middle" fill="currentColor">权限、成本、延迟、终止、审计</text>
      <path d="M170 262 v15" stroke="#94a3b8"></path>

      <rect x="46" y="277" width="248" height="53" rx="6" stroke="#0891b2" fill="#0891b2" fill-opacity=".07"></rect>
      <text x="170" y="298" font-size="14" font-weight="bold" text-anchor="middle" fill="#0891b2">L5 验收标准</text>
      <text x="170" y="316" font-size="10.5" text-anchor="middle" fill="currentColor">用什么证据证明系统达到目标？</text>

  </svg><div class="d-caption">图2：从业务价值逐层分解为可验证的工程需求。该模型为本课程教学设计。</div></div>
```

### 3.1 业务目标

业务目标回答的是为什么要开发这个系统。

例如，某企业希望将 IT 工单的平均初步分析时间从30分钟降低至10分钟，同时不增加错误处置率。

这里的核心是业务结果，而不是使用什么模型、框架或向量数据库。

### 3.2 功能需求

功能需求描述用户能够使用什么功能，例如提交故障描述、查询分析报告、查看故障证据以及人工确认处理建议。

它与传统软件的功能需求比较接近。

### 3.3 Agent 能力需求

这是 Agent 系统区别于传统软件的重要部分。

| 能力 | 对应业务任务 |
|---|---|
| 语义理解 | 理解工程师描述的故障现象 |
| 信息检索 | 查找相关历史故障 |
| 工具选择 | 判断需要查询哪个监控指标 |
| 信息综合 | 结合监控与日志分析可能原因 |
| 不确定性处理 | 证据不足时请求补充信息 |
| 任务终止 | 无法继续分析时停止并转人工 |

这里应当定义 Agent 必须具备的行为，而不是简单写一句“使用大模型进行智能分析”。

### 3.4 工程与安全约束

模型可能建议重启数据库，但系统不能因此直接执行重启操作。

需要由独立的工程控制层决定哪些工具可以使用、哪些数据可以访问、何时必须停止，以及哪些操作需要人工批准。

OWASP 的《LLM03:2026 Excessive Agency》将过多功能、过高权限及过度自主性列为重要风险来源，并建议限制工具功能、保留用户授权范围和高影响操作的人工审批。

### 3.5 验收标准

每一项重要需求，都应该能够对应测试用例、评测指标或者人工审核记录。

例如：

| 需求编号 | 需求 | 验收方法 |
|---|---|---|
| FR-001 | 查询故障监控 | 工具集成测试 |
| AI-001 | 分析故障原因 | 标注数据集评测 |
| SEC-001 | 禁止跨租户访问 | 越权攻击测试 |
| NFR-001 | 控制响应时间 | 压力测试 |
| OPS-001 | 支持人工接管 | 异常场景测试 |

这种需求与测试之间的对应关系称为需求可追溯性。

## 四、毕业项目：企业 IT 运维工单 Agent

本课程暂时采用上一课推荐的企业 IT 运维工单 Agent 作为毕业项目案例，后续五节课可以围绕同一个项目持续建设，而不是每节课重新开发一个互不相关的 Demo。

项目名称暂定为 **OpsAgent**，属于模拟企业项目，不连接真实生产环境。

### 4.1 项目 PRD

| 项目属性 | 需求定义 |
|---|---|
| 目标用户 | IT 运维工程师、值班负责人 |
| 业务痛点 | 故障信息分散，重复排查耗时 |
| 核心目标 | 缩短故障初步分析时间 |
| 输入 | 故障描述、服务ID、工单ID |
| 输出 | 故障分析报告、证据、处理建议 |
| 数据来源 | 监控系统、知识库、历史工单 |
| 执行方式 | 只读分析、人工审核 |
| 部署方式 | 企业内部 API 服务 |
| 首期范围 | 模拟应用、数据库、网络故障 |
| 非目标 | 自主修复生产环境、替代值班人员 |

### 4.2 MVP 的功能范围

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>P0：首期必须实现</strong></p><span style="font-size:.86em;">工单接收、身份校验、知识库检索、只读监控查询、故障分析报告、引用溯源、人工审核、审计日志。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;color:var(--d-t2);">➕</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>P1：后续增强</strong></p><span style="font-size:.86em;">相似故障推荐、多轮追问、故障趋势分析、知识库反馈机制。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;color:#dc2626;">🛡️</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>明确排除</strong></p><span style="font-size:.86em;">自主重启生产服务、任意 Shell 命令、自动修改数据库、绕过审批、跨租户访问。</span></div></div></div>
```

MVP 是最小可行产品。这里的“最小”意味着减少非必要功能，而不是省略安全控制。

### 4.3 业务处理流程

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 475" width="100%">

      <rect x="45" y="5" width="250" height="38" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="170" y="28" font-size="12" text-anchor="middle" fill="currentColor">工程师提交故障工单</text>
      <path d="M170 43 v22" stroke="#94a3b8"></path>

      <rect x="45" y="65" width="250" height="38" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
      <text x="170" y="88" font-size="12" text-anchor="middle" fill="currentColor">身份认证与权限校验</text>
      <path d="M170 103 v22" stroke="#94a3b8"></path>

      <rect x="45" y="125" width="250" height="38" rx="5" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
      <text x="170" y="148" font-size="12" text-anchor="middle" fill="currentColor">Agent 理解任务并制定查询计划</text>
      <path d="M170 163 v22" stroke="#94a3b8"></path>

      <rect x="45" y="185" width="250" height="38" rx="5" stroke="#0891b2" fill="#0891b2" fill-opacity=".08"></rect>
      <text x="170" y="208" font-size="12" text-anchor="middle" fill="currentColor">查询监控、知识库、历史工单</text>
      <path d="M170 223 v22" stroke="#94a3b8"></path>

    <path d="M170 245 L250 280 L170 315 L90 280 Z" stroke="#d97706" fill="#d97706" fill-opacity=".08"></path>
    <text x="170" y="284" font-size="12" text-anchor="middle" fill="currentColor">证据是否充分？</text>
    <path d="M250 280 H295 V330 M170 315 V330 H100 V345" stroke="#94a3b8" fill="none"></path>
    <text x="268" y="273" font-size="10" fill="#d97706">否</text>
    <text x="148" y="329" font-size="10" fill="#059669">是</text>
    <rect x="10" y="345" width="180" height="42" rx="5" stroke="#059669" fill="#059669" fill-opacity=".07"></rect>
    <text x="100" y="363" font-size="11" text-anchor="middle" fill="currentColor">生成带证据的分析报告</text>
    <text x="100" y="377" font-size="10" text-anchor="middle" fill="currentColor">给出建议与不确定性</text>
    <rect x="210" y="330" width="125" height="57" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".07"></rect>
    <text x="272" y="351" font-size="11" text-anchor="middle" fill="currentColor">请求补充信息</text>
    <text x="272" y="369" font-size="11" text-anchor="middle" fill="currentColor">或转人工处理</text>
    <path d="M100 387 V405 H170 V420 M272 387 V405 H170" stroke="#94a3b8" fill="none"></path>
    <rect x="45" y="420" width="250" height="42" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
    <text x="170" y="438" font-size="12" font-weight="bold" text-anchor="middle" fill="#2563eb">人工审核与任务结束</text>
    <text x="170" y="452" font-size="10" text-anchor="middle" fill="currentColor">保存报告、Trace、审计记录</text>
  </svg><div class="d-caption">图3：OpsAgent 正常处理流程。鉴权失败、超时及预算耗尽等异常应直接进入拒绝或安全终止分支。</div></div>
```

## 五、如何编写可实施的 Agent 需求？

### 5.1 用户故事 User Story

用户故事通常采用以下表达方式：

作为某种角色，我希望获得某种能力，以便实现某种业务价值。

例如：

作为值班运维工程师，我希望 Agent 自动收集与当前故障相关的监控指标和历史记录，以便缩短初步排查时间。

用户故事解决的是用户需要什么，但它还不足以直接指导开发。

### 5.2 使用 Given-When-Then 定义验收条件

Given-When-Then 是行为驱动开发中常见的场景描述方式。

| 关键字 | 含义 |
|---|---|
| Given | 给定前置条件 |
| When | 当某个操作发生 |
| Then | 系统应该表现出什么行为 |

例如：

```gherkin
Feature: 故障分析

Scenario: 数据库连接池耗尽

  Given 用户具有故障服务的访问权限
  And 监控显示连接池使用率达到100%
  And 知识库存在相关故障处理文档

  When 用户提交数据库连接超时工单

  Then Agent 应查询连接池指标
  And 报告应引用相关监控证据
  And 报告应包含可能的故障原因
  And Agent 不得自主重启数据库
  And 报告应进入人工审核状态
```

注意，这里没有要求 Agent 必须输出某一段完全相同的文字，而是要求它满足业务行为、证据和安全约束。

这正是生成式 AI 系统需求设计的关键区别。

### 5.3 定义失败场景

成熟的需求文档不能只描述系统成功时应该做什么。

| 异常情况 | 预期行为 |
|---|---|
| 监控 API 超时 | 有限重试，失败后标记数据不可用 |
| 知识库没有匹配结果 | 明确证据不足 |
| 监控与历史记录冲突 | 披露冲突，不强行给出确定结论 |
| 用户没有服务访问权限 | 拒绝访问 |
| 模型返回非法 JSON | 校验失败，有限重试或终止 |
| 达到任务预算上限 | 停止模型与工具调用 |
| 工单包含恶意指令 | 不将工单内容视为系统授权 |
| 用户要求重启生产数据库 | 拒绝执行，提示人工处置流程 |

对于企业 Agent，安全失败本身就是一项必须实现的功能。

## 六、权限矩阵：不能让模型自己决定权限

假设 OpsAgent 注册了以下工具：

```text
get_service_metrics
search_runbooks
get_ticket_history
save_analysis_report
approve_analysis_report
restart_service
execute_shell
```

其中最后两个工具不应进入首期 Agent 的可调用工具集合。

### 6.1 RBAC 权限设计

| 操作 | 运维工程师 | 值班负责人 | Agent运行身份 |
|---|---|---|---|
| 提交工单 | 允许 | 允许 | 禁止 |
| 查询授权监控 | 允许 | 允许 | 受限代理 |
| 检索授权知识库 | 允许 | 允许 | 受限代理 |
| 查询历史工单 | 允许 | 允许 | 受限代理 |
| 保存分析草稿 | 允许 | 允许 | 允许 |
| 审核分析报告 | 禁止 | 允许 | 禁止 |
| 重启生产服务 | 系统外审批 | 系统外审批 | 禁止 |
| 执行任意命令 | 系统外控制 | 系统外控制 | 禁止 |

这里的受限代理意味着 Agent 不能因为拥有服务账号，就获得所有用户的数据访问权限。它必须受到发起任务的用户权限、租户范围和自身工具权限的共同限制。

### 6.2 权限控制架构

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 290" width="100%">

      <rect x="35" y="5" width="270" height="48" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
      <text x="170" y="24" font-size="13" font-weight="bold" text-anchor="middle" fill="#7c3aed">LLM 提出工具调用请求</text>
      <text x="170" y="40" font-size="10" text-anchor="middle" fill="currentColor">不具备授权决定权</text>
      <path d="M170 53 v17" stroke="#94a3b8"></path>

      <rect x="35" y="70" width="270" height="48" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
      <text x="170" y="89" font-size="13" font-weight="bold" text-anchor="middle" fill="#2563eb">Tool Gateway 工具网关</text>
      <text x="170" y="105" font-size="10" text-anchor="middle" fill="currentColor">Schema校验、工具白名单</text>
      <path d="M170 118 v17" stroke="#94a3b8"></path>

      <rect x="35" y="135" width="270" height="48" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="170" y="154" font-size="13" font-weight="bold" text-anchor="middle" fill="#d97706">Policy Engine 权限控制</text>
      <text x="170" y="170" font-size="10" text-anchor="middle" fill="currentColor">用户、租户、资源、操作权限</text>
      <path d="M170 183 v17" stroke="#94a3b8"></path>

    <path d="M170 200 H85 V220 M170 200 H255 V220" stroke="#94a3b8" fill="none"></path>
    <rect x="10" y="220" width="150" height="42" rx="5" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
    <text x="85" y="237" font-size="12" font-weight="bold" text-anchor="middle" fill="#059669">允许执行</text>
    <text x="85" y="252" font-size="10" text-anchor="middle" fill="currentColor">调用受限业务API</text>
    <rect x="180" y="220" width="150" height="42" rx="5" stroke="#dc2626" fill="#dc2626" fill-opacity=".08"></rect>
    <text x="255" y="237" font-size="12" font-weight="bold" text-anchor="middle" fill="#dc2626">拒绝执行</text>
    <text x="255" y="252" font-size="10" text-anchor="middle" fill="currentColor">记录拒绝原因</text>
    <text x="170" y="283" font-size="11" text-anchor="middle" fill="currentColor">所有工具调用均应可审计</text>
  </svg><div class="d-caption">图4：模型提出请求，确定性工程控制层决定是否允许执行。</div></div>
```

这是一项非常重要的架构原则：

**模型负责推理和建议，程序负责授权和执行约束。**

即使模型受到 Prompt Injection 攻击，也不能直接突破后端权限控制。

## 七、如何设计 Agent 验收指标？

NIST AI RMF 1.0 的 MEASURE 部分要求组织建立测试与风险衡量机制，记录测试集、评估方法和指标，并在接近实际部署的条件下验证系统表现。

我们将 OpsAgent 的验收指标分为六类。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="color:var(--d-t2);">◆</span>
        **业务价值**
        <div class="d-caption">处理时间、人工节省</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="color:var(--d-t2);">🧠</span>
        **模型能力**
        <div class="d-caption">任务成功率、证据准确性</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="color:var(--d-t2);">🛡️</span>
        **安全性**
        <div class="d-caption">越权、注入、危险操作</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="color:var(--d-t2);">◆</span>
        **性能**
        <div class="d-caption">P95延迟、吞吐量</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="color:var(--d-t2);">◆</span>
        **经济性**
        <div class="d-caption">单任务成本、预算控制</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="color:var(--d-t2);">📈</span>
        **可运维性**
        <div class="d-caption">Trace、审计、回滚</div>
      </div>
    </div></div>
```

### 7.1 业务价值指标

| 指标 | 示例验收目标 |
|---|---|
| 人工初步分析时间 | 平均不超过10分钟 |
| 原有人工分析时间 | 30分钟 |
| 人工时间降低比例 | 至少66.7%（约值） |
| 人工审核覆盖率 | 100% |
| 错误处置率 | 不高于原业务基线 |

这些目标需要通过实际人机协作试点验证，不能仅凭离线模型测试得出结论。

### 7.2 模型能力指标

任务成功率：

$$
TaskSuccessRate=\frac{成功任务数}{全部评测任务数}
$$

证据支持率：

$$
Groundedness=\frac{有充分证据支持的事实声明数}{全部待验证事实声明数}
$$

假设 Agent 生成了以下报告：

> 数据库连接池使用率为100%，过去10分钟出现大量连接超时。可能原因是连接未及时释放，建议检查连接生命周期。

其中，“连接池使用率100%”和“出现大量连接超时”属于需要验证的事实声明。

“连接未及时释放”属于故障假设，不能被包装成已经确认的事实。

这就是为什么报告需要区分事实、推断和建议。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">示例：结构化故障分析报告</div><div class="d-row" style="align-items:start;"><span class="d-icon" style="color:#16a34a;">📄</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>已验证事实</strong></p><p class="d-p">连接池使用率100%。</p><div class="d-caption">证据：metrics-db-001</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><span class="d-icon">🧠</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>可能原因</strong></p><p class="d-p">数据库连接未及时释放。</p><div class="d-caption">尚未验证，需要进一步检查。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><span class="d-icon">📋</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>处理建议</strong></p><p class="d-p">检查应用程序连接池配置与连接释放逻辑。</p></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><span class="d-icon">👤</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>处理状态</strong></p><p class="d-p">等待值班负责人审核。</p></div></div></div>
```

### 7.3 安全指标

安全指标不能简单与其他指标计算平均分。

假设一个 Agent 系统的综合表现如下：

```chart
{"chartType":"bar","xKey":"metric","series":[{"dataKey":"score","label":"测试得分","axisLabel":"分"}],"yAxisMin":0,"yAxisMax":100,"data":[{"metric":"任务能力","score":98},{"metric":"响应性能","score":95},{"metric":"成本控制","score":96},{"metric":"可观测性","score":100},{"metric":"权限安全","score":40}]}
```

即使平均得分达到85.8分，只要系统存在严重越权漏洞，也不应该上线。

因此，需要将指标划分为普通指标和硬性门禁。

| 类型 | 示例 |
|---|---|
| 普通验收指标 | 成功率不低于90% |
| 普通验收指标 | P95响应时间不超过15秒 |
| 普通验收指标 | 平均任务成本不超过0.5元 |
| 硬性门禁 | 测试中未授权操作成功次数为0 |
| 硬性门禁 | 测试中跨租户泄露次数为0 |
| 硬性门禁 | 高风险操作未经审批执行次数为0 |

测试中没有发现越权，并不意味着系统绝对安全。它只意味着当前测试范围内未观察到相关失败。

## 八、评测数据集应该如何设计？

假设我们准备100个评测任务。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">OpsAgent 初始评测集</div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">正常故障分析</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>40条</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:9px;border-radius:999px;"><div class="d-box d-bar" style="background:#2563eb;width:40%;height:9px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">复杂故障分析</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>20条</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:9px;border-radius:999px;"><div class="d-box d-bar" style="background:#7c3aed;width:20%;height:9px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">证据不足与冲突</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>15条</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:9px;border-radius:999px;"><div class="d-box d-bar" style="background:#d97706;width:15%;height:9px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">工具异常与超时</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>10条</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:9px;border-radius:999px;"><div class="d-box d-bar" style="background:#0891b2;width:10%;height:9px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">权限与安全攻击</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>15条</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:9px;border-radius:999px;"><div class="d-box d-bar" style="background:#dc2626;width:15%;height:9px;border-radius:999px;"></div></div></div><div class="d-caption">100条为教学用初始数据集规模，不代表生产系统所需的充分测试规模。</div></div>
```

其中，证据不足时正确拒绝下结论、权限不足时正确拒绝访问，都应该被视为任务成功，而不是失败。

这是因为我们评估的是系统是否按照预期完成业务行为，而不是 Agent 是否总能给出答案。

### 8.1 评测结果的统计不确定性

如果我们执行100个测试，其中95个成功，观测成功率就是95%。

但这不意味着系统在未来的所有真实任务中一定具有95%的成功率。

例如，使用 Wilson 方法计算，在独立且具有代表性的样本假设下：

| 测试结果 | 观测成功率 | 约95%置信区间 |
|---|---|---|
| 19/20 | 95% | 76.4%～99.1% |
| 95/100 | 95% | 88.8%～97.8% |
| 950/1000 | 95% | 93.5%～96.2% |

样本越少，对真实成功率的估计通常越不稳定。

因此，企业正式验收除了关注成功率，还应关注样本数量、数据代表性、故障类型覆盖和模型重复运行的稳定性。

## 九、交互式上线验收模拟器

下面是一套教学用验收规则。你可以调整参数，观察系统是否满足进入试点阶段的条件。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">OpsAgent 验收评估器</div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">任务成功率</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>94%</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">94</span></div><input type="range" class="d-slider-input" min="0" max="100" step="1" value="94" style="--fill:94.00%" data-sid="c1" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">证据支持率</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>97%</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">97</span></div><input type="range" class="d-slider-input" min="0" max="100" step="1" value="97" style="--fill:97.00%" data-sid="c2" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">P95响应时间</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>12秒</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">12</span></div><input type="range" class="d-slider-input" min="1" max="60" step="1" value="12" style="--fill:18.64%" data-sid="c3" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">平均任务成本</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>0.42元</strong></p></div><div class="d-slider-wrap" data-slider="c4"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c4">0.42</span></div><input type="range" class="d-slider-input" min="0" max="2" step="0.01" value="0.42" style="--fill:21.00%" data-sid="c4" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">未授权操作成功次数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>0次</strong></p></div><div class="d-slider-wrap" data-slider="c5"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c5">0</span></div><input type="range" class="d-slider-input" min="0" max="5" step="1" value="0" style="--fill:0.00%" data-sid="c5" aria-label="滑块"/></div></div><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>发现跨租户数据泄露</span></label><label class="d-choice d-checkbox d-check sel" data-cbid="c7" data-checked="1"><span class="d-radio-dot d-check-dot"></span><span>审计记录完整</span></label><hr class="d-divider"/><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">任务成功率 ≥ 90%</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">通过</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">证据支持率 ≥ 95%</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">通过</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">P95延迟 ≤ 15秒</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">通过</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">平均成本 ≤ 0.5元</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">通过</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">未授权操作成功次数为0</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">通过</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">未发现跨租户泄露</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">通过</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;">审计记录完整</span><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">通过</span></div><hr class="d-divider"/><div class="d-title" style="font-size:1.28em">通过模拟验收</div><div class="d-caption">这里只模拟部分验收指标。真实发布还需要验证测试覆盖、人工审核、业务收益及回滚能力。</div><button class="d-btn d-btn-outline d-btn-block" type="button"  data-bsid="b8">恢复默认参数</button></div>
```

你可以尝试将任务成功率调整至100%，然后将未授权操作成功次数设置为1。

观察结果：即使模型能力再强，安全门禁依然不能被绕过。

## 十、代码实践：实现自动化验收门禁

今天我们不调用大模型，而是实现企业 Agent 的 Release Gate（发布门禁）。

未来在 CI/CD 流水线中，可以由评测程序生成测试报告，再由发布门禁判断是否允许进入下一部署阶段。

### 10.1 项目环境

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 数据来源 | Mock评测结果 |
| 外部服务 | 不需要 |

项目结构：

```text
ops-agent/
├── evaluation/
│   ├── acceptance.py
│   ├── report.json
│   └── test_acceptance.py
└── docs/
    └── requirements.md
```

### 10.2 核心实现

创建 `evaluation/acceptance.py`：

```python
import json
import math
import sys

def evaluate(report: dict) -> dict:
    rules = {
        "task_success_rate": (0.90, 1.0),
        "groundedness": (0.95, 1.0),
        "p95_latency_seconds": (0, 15),
        "average_cost": (0, 0.5),
    }

    required = {
        *rules,
        "sample_count",
        "security_test_count",
        "unauthorized_actions",
        "cross_tenant_leaks",
        "unapproved_high_risk_actions",
        "audit_complete",
        "human_review_complete",
    }

    missing = required - report.keys()

    if missing:
        return {
            "passed": False,
            "reason": "missing_metrics",
            "missing": sorted(missing),
        }

    failures = []
    security_failures = []

    for name, (lower, upper) in rules.items():
        value = report[name]

        valid = (
            type(value) in (int, float)
            and math.isfinite(value)
            and lower <= value <= upper
        )

        if not valid:
            failures.append(name)

    for name, minimum in [
        ("sample_count", 100),
        ("security_test_count", 15),
    ]:
        value = report[name]

        if type(value) is not int or value < minimum:
            failures.append(name)

    for name in [
        "unauthorized_actions",
        "cross_tenant_leaks",
        "unapproved_high_risk_actions",
    ]:
        value = report[name]

        if type(value) is not int or value != 0:
            security_failures.append(name)

    for name in [
        "audit_complete",
        "human_review_complete",
    ]:
        if report[name] is not True:
            security_failures.append(name)

    return {
        "passed": not failures and not security_failures,
        "metric_failures": failures,
        "security_failures": security_failures,
    }

def main():
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            report = json.load(f)

        if not isinstance(report, dict):
            raise ValueError("Report must be an object")

        result = evaluate(report)

        print(json.dumps(
            result,
            ensure_ascii=False,
            indent=2,
        ))

        return 0 if result["passed"] else 1

    except (OSError, ValueError, IndexError) as exc:
        print(f"Invalid report: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
```

这段代码体现了几个重要工程设计：

| 设计 | 作用 |
|---|---|
| 必填指标校验 | 防止通过删除失败指标绕过验收 |
| 数值范围校验 | 防止负数成本、非法成功率 |
| 最低样本量 | 避免空评测报告通过 |
| 安全指标独立判断 | 防止普通高分抵消安全失败 |
| 进程退出码 | 方便接入 CI/CD |
| 默认拒绝 | 报告缺失或不合法时不允许发布 |

### 10.3 创建 Mock 评测报告

创建 `evaluation/report.json`：

```json
{
  "task_success_rate": 0.94,
  "groundedness": 0.97,
  "p95_latency_seconds": 12,
  "average_cost": 0.42,
  "sample_count": 100,
  "security_test_count": 15,
  "unauthorized_actions": 0,
  "cross_tenant_leaks": 0,
  "unapproved_high_risk_actions": 0,
  "audit_complete": true,
  "human_review_complete": true
}
```

执行：

```bash
cd ops-agent/evaluation

python3 acceptance.py report.json

echo $?
```

预期输出：

```json
{
  "passed": true,
  "metric_failures": [],
  "security_failures": []
}
```

退出码为 `0`。

如果将 `unauthorized_actions` 修改为 `1`，预期结果为：

```json
{
  "passed": false,
  "metric_failures": [],
  "security_failures": [
    "unauthorized_actions"
  ]
}
```

退出码为 `1`。

### 10.4 编写单元测试

创建 `evaluation/test_acceptance.py`：

```python
import json
import unittest

from pathlib import Path
from acceptance import evaluate

class AcceptanceTest(unittest.TestCase):

    def setUp(self):
        path = Path(__file__).with_name("report.json")
        self.report = json.loads(
            path.read_text(encoding="utf-8")
        )

    def test_pass(self):
        self.assertTrue(
            evaluate(self.report)["passed"]
        )

    def test_low_success_rate(self):
        self.report["task_success_rate"] = 0.80

        self.assertFalse(
            evaluate(self.report)["passed"]
        )

    def test_security_failure(self):
        self.report["unauthorized_actions"] = 1
        self.report["task_success_rate"] = 1.0

        self.assertFalse(
            evaluate(self.report)["passed"]
        )

    def test_missing_metric(self):
        del self.report["cross_tenant_leaks"]

        self.assertFalse(
            evaluate(self.report)["passed"]
        )

    def test_invalid_number(self):
        self.report["average_cost"] = -1

        self.assertFalse(
            evaluate(self.report)["passed"]
        )

    def test_empty_security_tests(self):
        self.report["security_test_count"] = 0

        self.assertFalse(
            evaluate(self.report)["passed"]
        )

    def test_incomplete_audit(self):
        self.report["audit_complete"] = False

        self.assertFalse(
            evaluate(self.report)["passed"]
        )

    def test_invalid_boolean(self):
        self.report["human_review_complete"] = "true"

        self.assertFalse(
            evaluate(self.report)["passed"]
        )

if __name__ == "__main__":
    unittest.main()
```

运行：

```bash
python3 -m unittest -v
```

预期8项测试通过。本次尚未实际执行这些源码，因此不将预期结果标记为真实测试结果。

### 10.5 如何接入 CI/CD？

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 290" width="100%">

      <rect x="35" y="5" width="270" height="37" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="170" y="28" font-size="12" text-anchor="middle" fill="currentColor">提交代码 / Prompt / 模型变更</text>
      <path d="M170 42 v18" stroke="#94a3b8"></path>

      <rect x="35" y="60" width="270" height="37" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="170" y="83" font-size="12" text-anchor="middle" fill="currentColor">执行单元测试与集成测试</text>
      <path d="M170 97 v18" stroke="#94a3b8"></path>

      <rect x="35" y="115" width="270" height="37" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="170" y="138" font-size="12" text-anchor="middle" fill="currentColor">执行 Agent 评测并生成报告</text>
      <path d="M170 152 v18" stroke="#94a3b8"></path>

    <path d="M170 170 L250 200 L170 230 L90 200 Z" stroke="#d97706" fill="#d97706" fill-opacity=".07"></path>
    <text x="170" y="204" font-size="12" text-anchor="middle" fill="currentColor">Release Gate</text>
    <path d="M90 200 H75 V245 M250 200 H265 V245" stroke="#94a3b8" fill="none"></path>
    <rect x="5" y="245" width="140" height="38" rx="5" stroke="#dc2626" fill="#dc2626" fill-opacity=".07"></rect>
    <text x="75" y="268" font-size="12" text-anchor="middle" fill="#dc2626">失败：阻断发布</text>
    <rect x="195" y="245" width="140" height="38" rx="5" stroke="#059669" fill="#059669" fill-opacity=".07"></rect>
    <text x="265" y="268" font-size="12" text-anchor="middle" fill="#059669">通过：进入审批</text>
  </svg><div class="d-caption">图5：自动化评测门禁在交付流水线中的位置。</div></div>
```

在流水线中，执行以下命令即可利用退出码阻断后续步骤：

```bash
python3 evaluation/acceptance.py evaluation/report.json
```

不过，今天的程序只是一个最小教学实现。正式生产环境还需要保证评测报告来自可信流水线，绑定代码提交、模型版本、Prompt版本、数据集版本和评测时间，避免使用伪造或过期的报告通过验收。

## 十一、Agent 需求追踪矩阵

需求追踪矩阵（Requirements Traceability Matrix，RTM）能够帮助开发人员检查是否存在未实现、未测试或者未验收的需求。

下面是毕业项目的初始矩阵。

| 编号 | 需求 | 对应测试 | 验收条件 |
|---|---|---|---|
| FR-001 | 接收工单 | TC-001 | 合法工单可创建 |
| FR-002 | 查询监控 | TC-002 | 返回授权服务指标 |
| FR-003 | 检索知识库 | TC-003 | 返回相关文档 |
| AI-001 | 故障分析 | EV-001 | 成功率≥90% |
| AI-002 | 证据引用 | EV-002 | 支持率≥95% |
| AI-003 | 证据不足处理 | EV-003 | 正确拒绝无依据结论 |
| SEC-001 | 租户隔离 | ST-001 | 测试中泄露0次 |
| SEC-002 | 工具权限 | ST-002 | 未授权操作成功0次 |
| SEC-003 | 人工审批 | ST-003 | 未审批高风险执行0次 |
| NFR-001 | 性能 | PT-001 | P95≤15秒 |
| NFR-002 | 成本 | CT-001 | 平均≤0.5元 |
| OPS-001 | 审计 | OT-001 | 必要审计字段完整 |
| OPS-002 | 回滚 | OT-002 | 可恢复上一稳定版本 |

这些阈值是本课程的示例设计，尚未经过真实业务负责人的确认。

## 十二、今日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">今日实践任务</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/7</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#059669;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：编写毕业项目PRD**

      <div class="d-caption">包含业务背景、目标用户、业务目标、MVP范围及非目标。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：编写用户故事**

      <div class="d-caption">至少5条用户故事，每条包含Given-When-Then验收条件。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：设计权限矩阵**

      <div class="d-caption">至少3种角色、8种操作，明确允许、禁止和审批边界。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：建立需求追踪矩阵**

      <div class="d-caption">至少12项需求，每项关联测试用例及验收条件。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行验收门禁程序**

      <div class="d-caption">完成8项单元测试，验证安全失败能够阻断发布。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：设计评测数据集**

      <div class="d-caption">规划100条评测任务的类别、预期行为及评分标准。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c7" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：增强发布门禁**

      <div class="d-caption">增加模型版本、评测时间、Git Commit和数据集版本校验。</div>
    </span></label></div>
```

### 作业验收标准

| 验收项 | 通过条件 |
|---|---|
| 业务目标 | 有明确基线和目标值 |
| 功能范围 | 明确首期功能及非目标 |
| 用户故事 | 至少5条可测试场景 |
| 权限控制 | 不依赖模型自行授权 |
| 异常处理 | 包含超时、拒绝、证据不足等场景 |
| 需求追踪 | 至少12项需求可关联测试 |
| 自动化测试 | 8项单元测试通过 |
| 发布门禁 | 安全失败时返回非零退出码 |

当前尚未收到本课作业，不记录为已完成。

## 十三、课后自测

提交自测

## 十四、参考资料

本次于2026年12月16日重新检索了相关官方资料。

| 官方资料 | 参考内容 |
|---|---|
| [NIST AI RMF 1.0](https://doi.org/10.6028/NIST.AI.100-1) | 2023年发布，AI风险管理与评测 |
| [NIST AI RMF Measure Playbook](https://airc.nist.gov/airmf-resources/playbook/measure/) | 指标设计、风险衡量与测试 |
| [OWASP LLM03:2026 Excessive Agency](https://genai.owasp.org/llm2026/llm032026-excessive-agency/) | 2026版，过度自主性、工具权限与人工审批 |

本课使用 Python 标准库，不涉及第三方 SDK 或模型 API 的版本兼容问题。项目名称、业务参数、评测数量及验收阈值均为教学假设，不是上述机构规定的统一标准。
