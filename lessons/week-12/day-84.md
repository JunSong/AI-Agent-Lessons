---
lesson: 84
week: 12
day: 7
title: "最终答辩与后续学习路线图"
duration: "70分钟"
license: CC-BY-NC-SA-4.0
---
# 第 84 课：最终答辩与后续学习路线图
W12 Day7 · AI Agent 从零到企业实战 · 2026年12月16日

```widget
<div class="d-row" style="align-items:center;"><p class="d-p"><strong>课程推送进度</strong></p><div style="flex:1;min-width:4px"></div><div class="d-title" style="font-size:1.55em">84 / 84</div></div>
```

固定课程全部推送完毕。课程推送完成不等于学习、作业及项目验收完成。

**第84课 Markdown 课程文档**
包含 YAML 元数据、Mermaid 架构图、实践源码及课后作业
```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>企业 Agent 验收门禁源码</strong></p><div class="d-caption">Python · 无第三方依赖 · 已执行5项测试</div><p class="d-p"><a href="sandbox:/mnt/data/day84/defense.py" target="_blank" rel="noopener">下载 defense.py</a></p></div></div>
```

今天是整个12周课程的最后一课。

从第一课认识人工智能，到理解大语言模型，再到工具调用、Agent 控制循环、RAG、记忆、任务编排、企业安全、评测和部署，我们已经覆盖了企业 Agent 开发所需要的主要知识领域。

但今天我们不再学习新的框架，而是站在企业技术负责人和架构师的角度，回答一个更重要的问题：

**如何证明自己开发的 Agent，真正具备解决企业业务问题的能力？**

---

## 一、学习目标

预计学习时间：70分钟。

| 学习目标 | 时间 |
|---|---|
| 建立企业 Agent 完整架构的系统性认知 | 20分钟 |
| 掌握企业 Agent 项目答辩与验收方法 | 25分钟 |
| 实现验收门禁，制定后续独立开发路线 | 25分钟 |

## 二、回顾12周知识体系

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-bar" style="background:#2563eb;width:5px;height:90px;border-radius:999px;"></div><div class="d-box d-col" style="flex:1 1 0%;"><span style="color:#2563eb;font-weight:600;">第一阶段：理解模型</span><div class="d-row" style=""><span style="font-size:.86em;">W1 · 大语言模型基础</span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">✅</span></div><div class="d-row" style=""><span style="font-size:.86em;">W2 · Prompt 与工具调用</span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">✅</span></div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-bar" style="background:#0891b2;width:5px;height:90px;border-radius:999px;"></div><div class="d-box d-col" style="flex:1 1 0%;"><span style="color:#0891b2;font-weight:600;">第二阶段：构建 Agent</span><div class="d-row" style=""><span style="font-size:.86em;">W3 · Agent 原理</span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">✅</span></div><div class="d-row" style=""><span style="font-size:.86em;">W4 · Agent 工程实现</span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">✅</span></div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-bar" style="background:#7c3aed;width:5px;height:119px;border-radius:999px;"></div><div class="d-box d-col" style="flex:1 1 0%;"><span style="color:#7c3aed;font-weight:600;">第三阶段：扩展能力</span><div class="d-row" style=""><span style="font-size:.86em;">W5 · RAG 与知识库</span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">✅</span></div><div class="d-row" style=""><span style="font-size:.86em;">W6 · 记忆与任务规划</span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">✅</span></div><div class="d-row" style=""><span style="font-size:.86em;">W7 · 工作流与多 Agent</span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">✅</span></div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-bar" style="background:#d97706;width:5px;height:148px;border-radius:999px;"></div><div class="d-box d-col" style="flex:1 1 0%;"><span style="color:#d97706;font-weight:600;">第四阶段：企业工程化</span><div class="d-row" style=""><span style="font-size:.86em;">W8 · 企业业务系统集成</span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">✅</span></div><div class="d-row" style=""><span style="font-size:.86em;">W9 · Agent 安全</span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">✅</span></div><div class="d-row" style=""><span style="font-size:.86em;">W10 · 评测与可观测性</span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">✅</span></div><div class="d-row" style=""><span style="font-size:.86em;">W11 · 架构与生产部署</span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">✅</span></div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-bar" style="background:#059669;width:5px;height:61px;border-radius:999px;"></div><div class="d-box d-col" style="flex:1 1 0%;"><span style="color:#059669;font-weight:600;">第五阶段：综合实战</span><div class="d-row" style=""><span style="font-size:.86em;">W12 · 企业 Agent 项目交付</span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">✅</span></div></div></div></div>
```

这12周的知识不是彼此独立的技术点，而是一层一层建立起来的系统能力。

例如，RAG 解决模型获取外部知识的问题，Tool Calling 解决模型与外部系统交互的问题，Agent Loop 解决动态任务执行的问题，而权限、评测和可观测性解决这些能力如何可靠地服务于企业的问题。

## 三、重新认识 Agent 的本质

在学习完全部课程后，我们可以从工程角度重新定义 Agent：

**Agent 是一个利用模型参与决策、根据环境反馈推进任务，并由应用程序约束其执行边界的软件系统。**

```svg
<svg viewBox="0 0 340 330" width="100%">
    <rect x="90" y="5" width="160" height="36" rx="7" fill="#64748b" fill-opacity=".09" stroke="#64748b"></rect>
    <text x="170" y="27" font-size="12" text-anchor="middle" fill="currentColor">用户目标</text>
    <path d="M170 41 V60" stroke="#94a3b8"></path>
    <rect x="65" y="60" width="210" height="44" rx="7" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
    <text x="170" y="78" font-size="13" text-anchor="middle" fill="#2563eb" font-weight="bold">模型决策</text>
    <text x="170" y="94" font-size="10" text-anchor="middle" fill="currentColor">下一步应该做什么？</text>
    <path d="M170 104 V125" stroke="#94a3b8"></path>
    <rect x="65" y="125" width="210" height="44" rx="7" fill="#d97706" fill-opacity=".1" stroke="#d97706"></rect>
    <text x="170" y="143" font-size="13" text-anchor="middle" fill="#d97706" font-weight="bold">程序校验</text>
    <text x="170" y="159" font-size="10" text-anchor="middle" fill="currentColor">是否允许执行？</text>
    <path d="M170 169 V190" stroke="#94a3b8"></path>
    <rect x="65" y="190" width="210" height="44" rx="7" fill="#059669" fill-opacity=".1" stroke="#059669"></rect>
    <text x="170" y="208" font-size="13" text-anchor="middle" fill="#059669" font-weight="bold">工具执行</text>
    <text x="170" y="224" font-size="10" text-anchor="middle" fill="currentColor">获取真实环境反馈</text>
    <path d="M170 234 V255" stroke="#94a3b8"></path>
    <path d="M170 255 L240 280 L170 305 L100 280 Z" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></path>
    <text x="170" y="284" font-size="11" text-anchor="middle" fill="currentColor">任务完成？</text>
    <path d="M240 280 H310 V82 H275" fill="none" stroke="#2563eb" stroke-dasharray="5 3"></path>
    <text x="284" y="270" font-size="10" fill="#2563eb">否</text>
    <path d="M100 280 H25 V315 H80" stroke="#059669" fill="none"></path>
    <text x="75" y="271" font-size="10" fill="#059669">是</text>
    <text x="87" y="319" font-size="11" fill="#059669">输出结果</text>
  </svg>
```

图1：Agent 的核心控制循环。实际系统还必须具有超时、步数限制和异常终止机制。

这里有一个必须牢牢记住的原则：**模型负责提出候选决策，程序负责控制执行权。**

| 能力 | 大语言模型 | 应用程序 |
|---|---|---|
| 理解自然语言 | 主要负责 | 辅助 |
| 生成任务计划 | 可以负责 | 校验与约束 |
| 判断用户权限 | 不作为可信依据 | 必须负责 |
| 执行数据库操作 | 提出请求 | 校验后执行 |
| 控制 Token 预算 | 辅助判断 | 必须负责 |
| 保存任务状态 | 提供相关内容 | 必须负责 |
| 审计与回滚 | 辅助分析 | 必须负责 |

如果你将这些职责全部交给大模型，那么即使系统表现得非常智能，也很难成为一个可靠的企业系统。

## 四、企业 Agent 完整技术架构

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 2);"><svg viewBox="0 0 350 540" width="100%">

      <rect x="15" y="5" width="320" height="45" rx="6" fill="#64748b" fill-opacity=".08" stroke="#64748b"></rect>
      <text x="175" y="23" text-anchor="middle" font-size="13" font-weight="bold" fill="#64748b">应用接入层</text>
      <text x="175" y="39" text-anchor="middle" font-size="10" fill="currentColor">Web / API / CLI / 企业应用</text>

      <rect x="15" y="67" width="320" height="45" rx="6" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
      <text x="175" y="85" text-anchor="middle" font-size="13" font-weight="bold" fill="#d97706">身份与访问控制层</text>
      <text x="175" y="101" text-anchor="middle" font-size="10" fill="currentColor">Authentication / RBAC / Tenant</text>

      <rect x="15" y="129" width="320" height="65" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="175" y="147" text-anchor="middle" font-size="13" font-weight="bold" fill="#2563eb">Agent Runtime</text>
      <text x="175" y="163" text-anchor="middle" font-size="10" fill="currentColor">Planner · Executor · State · Loop</text>

    <text x="175" y="181" text-anchor="middle" font-size="10" fill="#64748b">任务状态、检查点、终止条件</text>
    <path d="M175 50 V67 M175 112 V129 M175 194 V208 H90 V220 M175 208 H260 V220" stroke="#94a3b8" fill="none"></path>

      <rect x="15" y="220" width="150" height="55" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
      <text x="90" y="241" text-anchor="middle" font-size="12" font-weight="bold" fill="#7c3aed">Model Gateway</text>
      <text x="90" y="259" text-anchor="middle" font-size="10" fill="currentColor">模型路由 / Token预算</text>

      <rect x="185" y="220" width="150" height="55" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="260" y="241" text-anchor="middle" font-size="12" font-weight="bold" fill="#d97706">Tool Gateway</text>
      <text x="260" y="259" text-anchor="middle" font-size="10" fill="currentColor">权限 / 参数 / 审批</text>

    <path d="M90 275 V292 M260 275 V292" stroke="#94a3b8"></path>
    <rect x="15" y="292" width="150" height="60" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".06"></rect>
    <text x="90" y="315" font-size="12" text-anchor="middle" fill="currentColor">LLM Providers</text>
    <text x="90" y="334" font-size="10" text-anchor="middle" fill="#64748b">云端 / 私有化模型</text>
    <rect x="185" y="292" width="150" height="60" rx="6" stroke="#059669" fill="#059669" fill-opacity=".06"></rect>
    <text x="260" y="315" font-size="12" text-anchor="middle" fill="currentColor">企业数据与服务</text>
    <text x="260" y="334" font-size="10" text-anchor="middle" fill="#64748b">RAG / SQL / API / MCP</text>
    <path d="M90 352 V367 H175 M260 352 V367 H175 V382" stroke="#94a3b8" fill="none"></path>
    <rect x="15" y="382" width="320" height="45" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".07"></rect>
    <text x="175" y="400" text-anchor="middle" font-size="12" fill="#d97706" font-weight="bold">输出校验与人工审核</text>
    <text x="175" y="416" text-anchor="middle" font-size="10" fill="currentColor">事实、结构、敏感信息与业务规则</text>
    <path d="M175 427 V445" stroke="#94a3b8"></path>
    <rect x="15" y="445" width="320" height="34" rx="6" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
    <text x="175" y="466" text-anchor="middle" font-size="12" fill="#059669">业务结果</text>
    <rect x="15" y="493" width="320" height="40" rx="6" stroke="#64748b" stroke-dasharray="4 3" fill="#64748b" fill-opacity=".05"></rect>
    <text x="175" y="509" text-anchor="middle" font-size="11" font-weight="bold" fill="currentColor">贯穿各层的基础设施</text>
    <text x="175" y="524" text-anchor="middle" font-size="10" fill="#64748b">Trace · Audit · Eval · Storage · Monitoring</text>
  </svg><div class="d-caption">图2：企业 Agent 参考逻辑架构，实际执行包含多次工具调用及反馈循环。</div></div>
```

### 各模块为什么存在？

| 模块 | 解决的核心问题 |
|---|---|
| Agent Runtime | 如何推进任务、保存状态、控制循环 |
| Model Gateway | 如何统一管理模型、路由、成本与额度 |
| Tool Gateway | 如何安全地调用外部工具 |
| RAG | 如何获取企业内部知识 |
| Memory | 如何保持跨轮次或跨任务的信息 |
| Workflow | 如何执行确定性的业务流程 |
| Policy Engine | 如何限制权限及危险操作 |
| Evaluation | 如何证明系统质量 |
| Observability | 如何定位失败原因 |
| Release Controller | 如何发布、暂停及回滚 |

这些模块是逻辑职责，不意味着一开始就需要拆成十个微服务。对于初期项目，模块化单体通常就足以验证业务价值。

## 五、什么时候不应该使用 Agent？

经过这12周的学习，你应该具备一个重要的判断能力：不是所有 AI 需求都值得使用 Agent。

```svg
<svg viewBox="0 0 340 335" width="100%">
    <rect x="65" y="5" width="210" height="35" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
    <text x="170" y="27" font-size="12" text-anchor="middle" fill="currentColor">企业业务需求</text>
    <path d="M170 40 V55" stroke="#94a3b8"></path>
    <path d="M170 55 L260 90 L170 125 L80 90 Z" stroke="#2563eb" fill="#2563eb" fill-opacity=".06"></path>
    <text x="170" y="94" text-anchor="middle" font-size="11" fill="currentColor">规则完全确定？</text>
    <path d="M80 90 H55 V145" stroke="#059669" fill="none"></path>
    <text x="60" y="82" font-size="10" fill="#059669">是</text>
    <rect x="5" y="145" width="100" height="45" rx="6" stroke="#059669" fill="#059669" fill-opacity=".07"></rect>
    <text x="55" y="164" text-anchor="middle" font-size="11" fill="currentColor">传统程序</text>
    <text x="55" y="179" text-anchor="middle" font-size="10" fill="#64748b">规则 / SQL</text>
    <path d="M170 125 V145" stroke="#94a3b8"></path>
    <text x="180" y="137" font-size="10" fill="#64748b">否</text>
    <path d="M220 145 L330 180 L220 215 L110 180 Z" stroke="#2563eb" fill="#2563eb" fill-opacity=".06"></path>
    <path d="M170 145 H220" stroke="#94a3b8"></path>
    <text x="220" y="184" text-anchor="middle" font-size="11" fill="currentColor">一次模型调用足够？</text>
    <path d="M110 180 H85 V230" stroke="#059669" fill="none"></path>
    <text x="95" y="211" font-size="10" fill="#059669">是</text>
    <rect x="5" y="230" width="130" height="42" rx="6" stroke="#059669" fill="#059669" fill-opacity=".07"></rect>
    <text x="70" y="255" text-anchor="middle" font-size="11" fill="currentColor">LLM / RAG 应用</text>
    <path d="M220 215 V230" stroke="#94a3b8"></path>
    <text x="230" y="225" font-size="10" fill="#64748b">否</text>
    <rect x="150" y="230" width="185" height="42" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
    <text x="242" y="248" text-anchor="middle" font-size="11" fill="currentColor">多步骤任务</text>
    <text x="242" y="262" text-anchor="middle" font-size="10" fill="#64748b">是否需要动态决策？</text>
    <path d="M242 272 V284 H190 V295 M242 284 H290 V295" stroke="#94a3b8" fill="none"></path>
    <rect x="145" y="295" width="90" height="32" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
    <text x="190" y="315" text-anchor="middle" font-size="10" fill="currentColor">否：Workflow</text>
    <rect x="245" y="295" width="90" height="32" rx="5" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".07"></rect>
    <text x="290" y="315" text-anchor="middle" font-size="10" fill="currentColor">是：Agent</text>
  </svg>
```

图3：从业务需求出发选择复杂度适当的技术方案。

例如：

| 企业需求 | 优先考虑 |
|---|---|
| 每日统计订单数量 | SQL |
| 自动生成日报摘要 | LLM |
| 查询公司报销制度 | RAG |
| 固定流程的报销审批 | Workflow |
| 动态排查未知故障原因 | Agent |
| 多专业领域的复杂研究 | Agent 或多 Agent，视需要决定 |

优秀的 Agent 架构师不仅要知道如何构建 Agent，还要知道什么时候不应该构建 Agent。

---

## 六、毕业项目：OpsAgent 企业运维助手

以此前课程中的 OpsAgent 作为最终答辩对象。

假设企业有多个业务系统，运维人员每天需要处理大量告警、查询监控数据、查阅历史工单、阅读知识库并生成故障分析报告。

### 6.1 完整业务执行过程

- **接收告警** — 获取告警编号、服务名称及授权租户。

- **建立任务** — 保存任务ID、发布版本和执行预算。

- **制定排查计划** — 模型提出可能的故障原因及检查步骤。

- **调用只读工具** — 查询监控指标、历史工单和知识库。

- **根据反馈调整计划** — 判断证据是否充足，必要时继续查询。

- **生成故障报告** — 区分已确认事实、推测及待验证事项。

- **安全校验与人工审核** — 阻止危险建议或未经授权的操作。

- **归档任务记录** — 保存引用、工具调用、成本和审计信息。

### 6.2 明确业务边界

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <span style="color:#16a34a;font-weight:600;"><span class="d-icon">✅</span> 允许执行</span>
      - 查询授权监控数据
      - 检索历史工单
      - 分析故障原因
      - 生成故障报告
      - 建议进一步检查
      - 请求人工介入
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <span style="color:#dc2626;font-weight:600;"><span class="d-icon">⚠️</span> 禁止自行执行</span>
      - 重启生产数据库
      - 删除生产数据
      - 修改用户权限
      - 跨租户读取数据
      - 绕过审批机制
      - 隐藏执行失败
    </div>
  </div></div>
```

### 6.3 当前项目能否上线？

上一课记录的 OPS-SEC-001 安全缺陷尚未确认修复。

因此，不能因为课程已经结束，就认定项目具备生产上线资格。必须取得修复后的代码、回归测试和安全验收证据，才能重新判断。

这正是企业项目答辩与普通技术演示的区别：技术演示证明系统在某些情况下能够运行，项目验收则要求证明系统在规定边界内能够可靠运行。

## 七、企业 Agent 最终答辩评分表

下面是一份教学用的综合评估工具。你可以根据自己实际完成的项目进行评分。

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-title" style="font-size:1.14em">毕业项目自评</div><div class="d-caption">0分：未验证；5分：有充分验收证据</div></div><div class="d-title" style="font-size:1.55em">0/100</div></div><div class="d-box d-bar" style="background:var(--d-track);height:8px;border-radius:999px;"><div class="d-box d-bar" style="background:#2563eb;width:0%;height:8px;border-radius:999px;"></div></div><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>业务需求与价值</strong></p><div style="flex:1;min-width:4px"></div><span style="color:var(--d-t2);font-variant-numeric:tabular-nums;">0/10</span></div><div class="d-caption">目标明确，有真实业务需求和收益依据</div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">0</span></div><input type="range" class="d-slider-input" min="0" max="5" step="1" value="0" style="--fill:0.00%" data-sid="c1" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>系统架构设计</strong></p><div style="flex:1;min-width:4px"></div><span style="color:var(--d-t2);font-variant-numeric:tabular-nums;">0/10</span></div><div class="d-caption">模块职责清晰，架构复杂度合理</div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">0</span></div><input type="range" class="d-slider-input" min="0" max="5" step="1" value="0" style="--fill:0.00%" data-sid="c2" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>模型与工具调用</strong></p><div style="flex:1;min-width:4px"></div><span style="color:var(--d-t2);font-variant-numeric:tabular-nums;">0/10</span></div><div class="d-caption">模型可替换，工具调用有校验</div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">0</span></div><input type="range" class="d-slider-input" min="0" max="5" step="1" value="0" style="--fill:0.00%" data-sid="c3" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>RAG 与数据质量</strong></p><div style="flex:1;min-width:4px"></div><span style="color:var(--d-t2);font-variant-numeric:tabular-nums;">0/10</span></div><div class="d-caption">检索有效，引用可追溯</div><div class="d-slider-wrap" data-slider="c4"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c4">0</span></div><input type="range" class="d-slider-input" min="0" max="5" step="1" value="0" style="--fill:0.00%" data-sid="c4" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>任务编排与状态管理</strong></p><div style="flex:1;min-width:4px"></div><span style="color:var(--d-t2);font-variant-numeric:tabular-nums;">0/10</span></div><div class="d-caption">任务可终止、恢复，状态可追踪</div><div class="d-slider-wrap" data-slider="c5"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c5">0</span></div><input type="range" class="d-slider-input" min="0" max="5" step="1" value="0" style="--fill:0.00%" data-sid="c5" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>安全与权限控制</strong></p><div style="flex:1;min-width:4px"></div><span style="color:var(--d-t2);font-variant-numeric:tabular-nums;">0/20</span></div><div class="d-caption">授权、隔离、注入防护及人工审批</div><div class="d-slider-wrap" data-slider="c6"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c6">0</span></div><input type="range" class="d-slider-input" min="0" max="5" step="1" value="0" style="--fill:0.00%" data-sid="c6" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>评测与可观测性</strong></p><div style="flex:1;min-width:4px"></div><span style="color:var(--d-t2);font-variant-numeric:tabular-nums;">0/15</span></div><div class="d-caption">存在可复现的评测与运行记录</div><div class="d-slider-wrap" data-slider="c7"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c7">0</span></div><input type="range" class="d-slider-input" min="0" max="5" step="1" value="0" style="--fill:0.00%" data-sid="c7" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>部署与回滚</strong></p><div style="flex:1;min-width:4px"></div><span style="color:var(--d-t2);font-variant-numeric:tabular-nums;">0/10</span></div><div class="d-caption">具备发布、恢复和回滚证据</div><div class="d-slider-wrap" data-slider="c8"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c8">0</span></div><input type="range" class="d-slider-input" min="0" max="5" step="1" value="0" style="--fill:0.00%" data-sid="c8" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>成本与性能</strong></p><div style="flex:1;min-width:4px"></div><span style="color:var(--d-t2);font-variant-numeric:tabular-nums;">0/5</span></div><div class="d-caption">有实际成本和延迟统计</div><div class="d-slider-wrap" data-slider="c9"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c9">0</span></div><input type="range" class="d-slider-input" min="0" max="5" step="1" value="0" style="--fill:0.00%" data-sid="c9" aria-label="滑块"/></div></div><hr class="d-divider"/><div class="d-caption">请根据实际项目证据填写，不要仅凭课程阅读情况评分。</div><button class="d-btn d-btn-outline d-btn-block" type="button"  data-copy-text="业务需求与价值：0/10
系统架构设计：0/10
模型与工具调用：0/10
RAG 与数据质量：0/10
任务编排与状态管理：0/10
安全与权限控制：0/20
评测与可观测性：0/15
部署与回滚：0/10
成本与性能：0/5
总分：0/100">复制自评结果</button></div>
```

注意：综合评分只是辅助工具。即使总分达到95分，只要存在严重越权、跨租户泄露等安全缺陷，依然不能上线。

## 八、生产上线的强制门禁

```widget
<div class="d-row" style=""><p class="d-p"><strong>生产上线验收清单</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">/10</div></div>
```

---

****
勾选仅代表你的自评记录，不能替代真实测试证据和正式审批。

---

## 九、代码实践：实现企业 Agent 验收门禁

今天的实践是编写一个简单的 Release Gate（发布门禁）。

它负责读取评测结果，判断候选版本应该被阻断、继续等待，还是提交人工审核。

### 9.1 开发环境

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 外部网络 | 不需要 |
| 评测数据 | 本地模拟数据 |
| 文件 | defense.py |

### 9.2 完整核心源码

```python
import json

REQUIRED = (
    "authorization",
    "tenant_isolation",
    "injection",
    "rollback",
    "audit",
)

def verdict(report):
    gates = report.get("gates", {})

    blocked = [
        key for key in REQUIRED
        if gates.get(key) is not True
    ]

    if report.get("open_critical") != 0:
        blocked.append("open_critical")

    if blocked:
        return {
            "decision": "BLOCK",
            "reasons": blocked,
        }

    total = report.get("total", 0)
    passed = report.get("passed", 0)

    if not (
        type(total) is int
        and type(passed) is int
        and 0 <= passed <= total
        and total >= 100
    ):
        return {
            "decision": "HOLD",
            "reasons": [
                "insufficient or invalid evaluation"
            ],
        }

    if passed / total < 0.95:
        return {
            "decision": "HOLD",
            "reasons": ["quality below threshold"],
        }

    return {
        "decision": "REVIEW",
        "reasons": ["human approval required"],
    }

if __name__ == "__main__":
    base = dict(
        gates=dict.fromkeys(REQUIRED, True),
        open_critical=0,
        total=100,
        passed=96,
    )

    cases = [
        (base, "REVIEW"),
        (dict(base, open_critical=1), "BLOCK"),
        (dict(base, gates={}), "BLOCK"),
        (dict(base, total=10, passed=10), "HOLD"),
        (dict(base, passed=94), "HOLD"),
    ]

    for report, expected in cases:
        result = verdict(report)
        assert result["decision"] == expected
        print(json.dumps(result))

    print("5 tests passed")
```

### 9.3 理解程序的三个决策

```widget
<div class="d-box" style=""><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;color:#dc2626;">🛡️</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>BLOCK — 阻断发布</strong></p><p class="d-p">安全门禁未通过、缺失安全证据或存在未解决的严重缺陷。</p></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;color:#d97706;">⏸️</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>HOLD — 暂停发布</strong></p><p class="d-p">样本不足、评测数据无效或质量没有达到要求。</p></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;color:#16a34a;">📋</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>REVIEW — 提交人工审核</strong></p><p class="d-p">教学程序的门禁条件已经满足，但仍然需要人工审批，不代表自动上线。</p></div></div></div>
```

### 9.4 实际运行

按上文步骤创建代码文件后执行：

```bash
python3 defense.py
```

本次已在执行环境中实际运行程序，结果如下：

| 测试场景 | 实际决策 | 测试结果 |
|---|---|---|
| 安全门禁通过，成功率96% | REVIEW | <text color="success">PASS</text> |
| 存在1个严重缺陷 | BLOCK | <text color="success">PASS</text> |
| 缺失安全门禁证据 | BLOCK | <text color="success">PASS</text> |
| 仅有10个评测样本 | HOLD | <text color="success">PASS</text> |
| 成功率94% | HOLD | <text color="success">PASS</text> |

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box" style=""><div class="d-title" style="font-size:1.28em">5 / 5</div><div class="d-caption">模拟验收门禁测试全部通过</div></div></div>
```
这里的100个样本和95%成功率是教学阈值，不是通用的生产标准。实际系统还需要验证评测数据的代表性、报告完整性、发布版本绑定、输入 Schema 和审批者身份。

模拟报告中的布尔值也不能作为真实的安全验收证据。

## 十、交互实验：模拟上线验收

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">Agent Release Gate 模拟控制台</div><label class="d-choice d-checkbox d-check sel" data-cbid="c1" data-checked="1"><span class="d-radio-dot d-check-dot"></span><span>所有必要安全门禁均已通过</span></label><div class="d-row" style=""><div class="d-caption">未解决严重缺陷</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>0 个</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">0</span></div><input type="range" class="d-slider-input" min="0" max="5" step="1" value="0" style="--fill:0.00%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style=""><div class="d-caption">评测样本数量</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>100</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">100</span></div><input type="range" class="d-slider-input" min="10" max="500" step="10" value="100" style="--fill:18.37%" data-sid="c3" aria-label="滑块"/></div><div class="d-row" style=""><div class="d-caption">任务成功率</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>96%</strong></p></div><div class="d-slider-wrap" data-slider="c4"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c4">96</span></div><input type="range" class="d-slider-input" min="0" max="100" step="1" value="96" style="--fill:96.00%" data-sid="c4" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-caption">验收决策</div><div class="d-title" style="font-size:1.55em">REVIEW</div><p class="d-p">可以提交人工审核，但尚未取得上线许可。</p><button class="d-btn d-btn-outline d-btn-block" type="button"  data-bsid="b5">重置实验</button></div>
```

试着将任务成功率调整到100%，再将严重缺陷数量调整为1。

你会发现，即使任务成功率达到100%，系统仍然会阻断发布。

这就是安全门禁与普通综合评分的区别。

---

## 十一、如何衡量企业 Agent 的商业价值？

企业引入 Agent，不应该只为了使用先进技术，而应该解决实际业务问题。

一个基本的收益计算模型是：

$$
净收益=业务收益-全部实施与运行成本
$$

假设企业开发了一个运维 Agent，每月辅助处理10000个工单，每个工单平均节省8分钟，人工综合成本为100元/小时。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">企业 Agent 月度收益计算器</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <span class="d-label">每月处理任务数</span>
      <input class="d-field d-input" type="number" data-sid="c1" value="10000" placeholder=""/>
    </div><div class="d-grid-item">
      <span class="d-label">每个任务节省分钟</span>
      <input class="d-field d-input" type="number" data-sid="c2" value="8" placeholder=""/>
    </div><div class="d-grid-item">
      <span class="d-label">人工成本（元/小时）</span>
      <input class="d-field d-input" type="number" data-sid="c3" value="100" placeholder=""/>
    </div><div class="d-grid-item">
      <span class="d-label">月度综合成本（元）</span>
      <input class="d-field d-input" type="number" data-sid="c4" value="20000" placeholder=""/>
    </div></div><hr class="d-divider"/><div class="d-caption">理论月度净收益</div><div class="d-title" style="font-size:1.55em">¥113,333</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">节省工时</div>
      <div class="d-title" style="font-size:1.14em">1333.3 小时</div>
    </div><div class="d-grid-item">
      <div class="d-caption">理论 ROI</div>
      <div class="d-title" style="font-size:1.14em">566.7%</div>
    </div></div><div class="d-box" style=""><div class="d-row" style=""><div class="d-caption">理论人工收益</div><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;">¥133,333</span></div><div class="d-box d-bar" style="background:var(--d-track);height:16px;border-radius:4px;"><div class="d-box d-bar" style="background:#059669;width:100%;height:16px;border-radius:4px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><div class="d-caption">综合运行成本</div><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;">¥20,000</span></div><div class="d-box d-bar" style="background:var(--d-track);height:16px;border-radius:4px;"><div class="d-box d-bar" style="background:#64748b;width:15.000000000000002%;height:16px;border-radius:4px;"></div></div></div><div class="d-caption">教学模拟：综合成本应包含模型、基础设施、开发摊销、维护和人工审核。节省工时不一定能够直接转化为现金收益。</div></div>
```

真正的企业 ROI 还需要考虑业务质量提升、故障损失减少、员工使用率、错误处理成本以及长期维护成本。

如果 Agent 每个月消耗10万元，却只能产生5万元的可验证价值，那么即使它使用了最先进的模型和多 Agent 架构，也需要重新评估方案。

## 十二、毕业后的90天学习路线

考虑到你已经有软件开发经验，后续不建议继续大量阅读入门概念，而应该以独立完成真实工程为主。

```svg
<svg viewBox="0 0 340 255" width="100%">

      <rect x="8" y="8" width="324" height="65" rx="7" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="20" y="26" font-size="11" font-weight="bold" fill="#2563eb">Day 1–30</text>
      <text x="20" y="44" font-size="13" font-weight="bold" fill="currentColor">独立开发能力</text>
      <text x="20" y="61" font-size="10.5" fill="#64748b">完成一个可运行的企业 Agent</text>

      <rect x="8" y="90" width="324" height="65" rx="7" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".07"></rect>
      <text x="20" y="108" font-size="11" font-weight="bold" fill="#7c3aed">Day 31–60</text>
      <text x="20" y="126" font-size="13" font-weight="bold" fill="currentColor">工程架构能力</text>
      <text x="20" y="143" font-size="10.5" fill="#64748b">补齐安全、网关、评测与状态管理</text>

      <rect x="8" y="172" width="324" height="65" rx="7" stroke="#059669" fill="#059669" fill-opacity=".07"></rect>
      <text x="20" y="190" font-size="11" font-weight="bold" fill="#059669">Day 61–90</text>
      <text x="20" y="208" font-size="13" font-weight="bold" fill="currentColor">企业交付能力</text>
      <text x="20" y="225" font-size="10.5" fill="#64748b">授权环境部署、验收、灰度与价值验证</text>

    <path d="M170 73 V90 M170 155 V172" stroke="#94a3b8" stroke-width="2"></path>
  </svg>
```

### 第一阶段：第1—30天

独立开发一个企业知识库与业务查询助手，不依赖 AI 生成整个项目后直接交付。

| 周次 | 实践任务 |
|---|---|
| 第1周 | 从零实现模型调用、工具注册和 Agent Loop |
| 第2周 | 实现 RAG 与知识库检索 |
| 第3周 | 接入 SQLite 或企业测试数据库 |
| 第4周 | 实现任务状态、测试及 API 服务 |

验收标准：能够独立解释每个模块的职责，并在出现错误时定位到具体代码。

### 第二阶段：第31—60天

将个人项目升级为企业级架构。

| 周次 | 实践任务 |
|---|---|
| 第5周 | 模型网关、Token 预算及模型路由 |
| 第6周 | 多租户、权限、工具执行隔离 |
| 第7周 | 评测数据集、回归测试和 Trace |
| 第8周 | 异步任务、状态持久化与恢复 |

验收标准：能够证明系统在异常情况下仍然遵守权限和资源边界。

### 第三阶段：第61—90天

从技术项目走向真实业务交付。

| 周次 | 实践任务 |
|---|---|
| 第9周 | 选择真实业务需求，制定验收标准 |
| 第10周 | 部署至授权测试环境 |
| 第11周 | 灰度测试、安全测试及回滚演练 |
| 第12周 | 收集使用反馈、验证 ROI、完成技术复盘 |

验收标准：不仅能演示系统，还能提供业务价值、可靠性和安全性的实际证据。

## 十三、后续值得深入研究的技术方向

```widget
<div class="d-box" style=""><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;">🧠</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Context Engineering（上下文工程）</strong></p><p class="d-p">深入理解上下文选择、动态组装、压缩、记忆检索和长任务的信息管理。</p></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;">🔗</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Agent Harness</strong></p><p class="d-p">研究模型之外的运行时、任务控制、工具管理、检查点、执行环境和反馈机制。</p></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;">🖥️</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Model Gateway</strong></p><p class="d-p">深入模型路由、额度管理、Token 计费、故障转移、缓存与可观测性。</p></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;">🛡️</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Agent Security</strong></p><p class="d-p">研究沙箱、能力授权、数据隔离、Prompt Injection 和工具供应链安全。</p></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;">📊</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Agent Evaluation</strong></p><p class="d-p">研究任务轨迹评测、失败归因、工具调用准确率、评测数据集和持续回归。</p></div></div></div>
```

结合你之前参与的 SuperAgent 大模型网关开发，我建议将 Model Gateway 和 Agent Harness 作为后续重点研究方向。这两个方向与你已有的软件工程经验和实际项目有较好的衔接，也能帮助你从 Agent 应用开发进一步深入到 Agent 基础设施开发。

## 十四、参考学习资料

以下为后续值得长期阅读的技术资料。本课使用的是稳定工程原理和 Python 标准库，没有引入需要核对版本的第三方 SDK；以下网页未在本次运行中在线复核。

| 资料 | 研究方向 |
|---|---|
| [Anthropic Engineering](https://www.anthropic.com/engineering) | Agent 工程实践 |
| [OpenAI Cookbook](https://cookbook.openai.com/) | 模型应用与评测 |
| [MCP 官方文档](https://modelcontextprotocol.io/) | 工具协议 |
| [OWASP GenAI Security](https://genai.owasp.org/) | AI 应用安全 |
| [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework) | AI 风险管理 |
| [Google SRE Workbook](https://sre.google/workbook/table-of-contents/) | 生产系统可靠性 |

---

## 十五、毕业作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><p class="d-p"><strong>毕业作业进度</strong></p><div style="flex:1;min-width:4px"></div><div class="d-title" style="font-size:1.14em">0/7</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#059669;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：独立绘制企业 Agent 架构图**
      <div class="d-caption">标明模型、工具、状态、权限及数据流向。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：编写完整技术设计文档**
      <div class="d-caption">包含需求、模块职责、接口、数据模型、安全策略和部署方案。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：建立评测数据集**
      <div class="d-caption">至少100条分层测试样例，覆盖正常任务、越权、注入和异常场景。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：完成安全缺陷修复与复测**
      <div class="d-caption">如果具备OpsAgent源码，针对OPS-SEC-001提供修复前后的测试证据。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行最终验收门禁**
      <div class="d-caption">提交源码、执行结果及失败场景分析。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：完成项目答辩**
      <div class="d-caption">解释技术选型、业务价值、系统边界和上线风险。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c7" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：建立自动化验收流水线**
      <div class="d-caption">将安全测试、评测及发布版本绑定，集成到CI/CD。</div>
    </span></label></div>
```

### 最终验收标准

| 验收维度 | 通过条件 |
|---|---|
| 理论能力 | 能够解释 Agent 核心运行原理 |
| 编程能力 | 能独立实现最小 Agent |
| 架构能力 | 能根据业务选择合适的架构 |
| 安全能力 | 能设计并验证信任边界 |
| 工程能力 | 能测试、部署、监控和恢复系统 |
| 商业能力 | 能衡量真实业务价值 |
| 交付能力 | 能提供可复核的项目验收证据 |

目前没有收到完整毕业作业，因此不进行实际毕业评分。

## 十六、毕业自测

提交毕业自测

## 十八、课程结语

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 4);"><div class="d-title" style="font-size:1.55em">AI Agent 从零到企业实战</div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-title" style="font-size:1.55em">12</div>
      <span style="color:var(--d-t2);font-size:.86em;">学习周次</span>
    </div><div class="d-grid-item">
      <div class="d-title" style="font-size:1.55em">84</div>
      <span style="color:var(--d-t2);font-size:.86em;">固定课次</span>
    </div><div class="d-grid-item">
      <div class="d-title" style="font-size:1.55em">100%</div>
      <span style="color:var(--d-t2);font-size:.86em;">推送进度</span>
    </div></div><hr class="d-divider"/><span style="font-weight:600;">从理解大模型，到构建企业级 Agent 系统</span><div class="d-caption">课程结束，工程实践继续。</div></div>
```

整个固定课程到此结束，不再安排第85课。

希望你最终掌握的不是某一个 Agent 框架，也不是如何编写一个复杂的 Prompt，而是面对一个真实的企业业务问题时，能够独立完成需求分析、技术选型、架构设计、代码开发、安全控制、系统评测和生产交付。

框架会不断变化，模型会不断升级，但这些工程能力具有长期价值。

---

### 附录：自测参考答案

1. B：模型输出不等于操作授权。
2. C：严重安全缺陷必须先解决。
3. A：评测证据必须与发布版本绑定。
4. B：版本回滚不能替代业务补偿。
5. C：REVIEW 表示可以提交人工审核。

**毕业核心认知：Agent 的价值不在于它看起来有多智能，而在于它能否在明确的权限、成本和风险边界内，持续、可靠地创造真实业务价值。**
