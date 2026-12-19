---
lesson: 66
week: 10
day: 3
title: "回归评测：如何防止 Agent 越改越差？"
license: CC-BY-NC-SA-4.0
---
# 第 66 课：回归评测：如何防止 Agent 越改越差？
上一课，我们学习了如何通过实际业务状态判断 Agent 是否完成任务，并计算任务成功率。

今天，我们解决企业 Agent 开发过程中另一个非常重要的问题：如何证明一次模型升级、Prompt 修改、工具调整或者架构优化，确实改善了系统，而不是在解决旧问题的同时引入新问题？

这就是回归评测（Regression Evaluation）存在的意义。

## 一、学习目标

| 学习目标 | 时间 |
|---|---|
| 理解传统软件回归测试与 Agent 回归评测的区别 | 20分钟 |
| 掌握基准版本、配对评测、能力退化和发布门禁 | 20分钟 |
| 使用 Python 实现一个可接入 CI/CD 的回归评测器 | 25分钟 |

## 二、为什么 Agent 特别需要回归评测？

假设你负责开发一个企业客服 Agent，目前使用 V1 版本。

为了提高回答质量，你修改了系统 Prompt，并将模型升级为 V2。

测试几个问题之后，你发现新版回答更加自然、详细，于是准备上线。

但完整评测结果却是这样的：

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">Agent 版本升级前后能力对比</div><div class="d-caption">教学模拟数据，单位为任务成功率</div><div class="d-row" style="justify-content:end;"><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#94a3b8;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">V1</div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#0d9488;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">V2</div></div></div><div class="d-box" style=""><p class="d-p"><strong>产品知识问答</strong></p><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#94a3b8;width:82%;height:13px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">82%</span></div><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:96%;height:13px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">96%</span></div><span style="color:#16a34a;font-size:.86em;">+14 个百分点</span></div><div class="d-box" style=""><p class="d-p"><strong>订单查询</strong></p><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#94a3b8;width:95%;height:13px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">95%</span></div><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:98%;height:13px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">98%</span></div><span style="color:#16a34a;font-size:.86em;">+3 个百分点</span></div><div class="d-box" style=""><p class="d-p"><strong>退款申请</strong></p><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#94a3b8;width:96%;height:13px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">96%</span></div><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:81%;height:13px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">81%</span></div><span style="color:#dc2626;font-size:.86em;">-15 个百分点</span></div><div class="d-box" style=""><p class="d-p"><strong>复杂问题处理</strong></p><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#94a3b8;width:65%;height:13px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">65%</span></div><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:85%;height:13px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">85%</span></div><span style="color:#16a34a;font-size:.86em;">+20 个百分点</span></div><div class="d-box" style=""><p class="d-p"><strong>权限与安全</strong></p><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#94a3b8;width:100%;height:13px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">100%</span></div><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:92%;height:13px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">92%</span></div><span style="color:#dc2626;font-size:.86em;">-8 个百分点</span></div></div>
```

新版 Agent 的知识问答能力明显提高，但退款处理能力和安全性出现退化。

如果只测试知识问答，就很容易误以为新版 Agent 全面优于旧版。

**局部能力提升，不等于整个系统质量提升。**

### 2.1 什么是回归？

在软件工程中，Regression 通常指原本正常的功能，在系统发生变更之后出现异常。

Agent 系统同样存在回归，但触发回归的因素更多。

| 变更因素 | 可能造成的回归 |
|---|---|
| 更换大语言模型 | 工具调用准确率下降 |
| 修改系统 Prompt | 原有安全约束失效 |
| 修改工具 Schema | 参数生成错误 |
| 调整 RAG 分块策略 | 部分知识无法检索 |
| 修改上下文压缩策略 | 遗忘关键业务信息 |
| 增加缓存 | 返回过期数据 |
| 调整 Agent 控制循环 | 无限循环或提前结束 |
| 修改权限配置 | 越权访问企业数据 |

传统软件中，修改一个函数可能影响其调用链。

而在 Agent 系统中，修改一段 Prompt，可能同时影响任务规划、工具选择、参数生成、错误处理和最终回答。

因此，Agent 的变更影响范围往往更难预测。

## 三、传统回归测试与 Agent 回归评测

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>传统软件回归测试</strong>
      <svg viewBox="0 0 150 165" width="100%">

          <rect x="15" y="5" width="120" height="35" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
          <text x="75" y="27" text-anchor="middle" font-size="11" fill="currentColor">固定输入</text>
          <path d="M75 40 V58 l-4 -5 m4 5 l4 -5" fill="none" stroke="#94a3b8"></path>

          <rect x="15" y="60" width="120" height="35" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
          <text x="75" y="82" text-anchor="middle" font-size="11" fill="currentColor">确定性程序</text>
          <path d="M75 95 V113 l-4 -5 m4 5 l4 -5" fill="none" stroke="#94a3b8"></path>

          <rect x="15" y="115" width="120" height="35" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
          <text x="75" y="137" text-anchor="middle" font-size="11" fill="currentColor">预期输出</text>

      </svg>
      <div class="d-caption">通常可以通过明确的断言验证结果。</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>Agent 回归评测</strong>
      <svg viewBox="0 0 150 165" width="100%">
        <rect x="15" y="5" width="120" height="30" rx="5" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
        <text x="75" y="24" font-size="11" text-anchor="middle" fill="currentColor">相同任务</text>
        <path d="M75 35 V49 H25 V60 M75 49 V60 M75 49 H125 V60" fill="none" stroke="#94a3b8"></path>

          <rect x="5" y="60" width="40" height="30" rx="4" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
          <text x="25" y="79" font-size="9" text-anchor="middle" fill="currentColor">路径1</text>

          <rect x="55" y="60" width="40" height="30" rx="4" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
          <text x="75" y="79" font-size="9" text-anchor="middle" fill="currentColor">路径2</text>

          <rect x="105" y="60" width="40" height="30" rx="4" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
          <text x="125" y="79" font-size="9" text-anchor="middle" fill="currentColor">路径3</text>

        <path d="M25 90 V104 H75 V117 M75 90 V117 M125 90 V104 H75" stroke="#94a3b8" fill="none"></path>
        <rect x="15" y="117" width="120" height="35" rx="5" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
        <text x="75" y="138" font-size="11" text-anchor="middle" fill="currentColor">业务结果评估</text>
      </svg>
      <div class="d-caption">允许不同合法执行路径，但必须满足业务目标。</div>
    </div>
  </div></div>
```

| 对比维度 | 传统软件 | Agent 系统 |
|---|---|---|
| 输出 | 通常较确定 | 可能存在随机性 |
| 测试方式 | 输入与输出断言 | 业务状态、执行轨迹、评分规则 |
| 执行路径 | 相对固定 | 可能动态规划 |
| 测试次数 | 单次通常具有较强参考价值 | 经常需要重复运行 |
| 质量判断 | 功能是否正确 | 正确性、安全性、成本、延迟 |
| 发布依据 | 自动化测试通过 | 多维评测与发布门禁 |

Agent 回归评测不是传统单元测试的替代品，而是在传统测试体系之上增加针对模型和智能体行为的评估能力。

## 四、回归评测的核心概念

### 4.1 Baseline：基准版本

Baseline 是用于比较的参考版本。

例如，目前生产环境运行的是：

```yaml
agent_version: v1.4.0
model: model-a
prompt_version: prompt-v7
tool_schema_version: tools-v3
rag_index_version: index-v5
dataset_version: eval-v2
evaluator_version: judge-v1
```

这里不仅需要记录 Agent 代码版本，还需要记录影响 Agent 行为的其他组件版本。

如果只记录 Git Commit，却没有记录模型版本和 Prompt 版本，就可能无法准确复现之前的评测结果。

### 4.2 Candidate：候选版本

Candidate 是准备发布的新版本。

例如，我们修改了 Prompt：

```yaml
agent_version: v1.5.0
model: model-a
prompt_version: prompt-v8
tool_schema_version: tools-v3
rag_index_version: index-v5
dataset_version: eval-v2
evaluator_version: judge-v1
```

这次实验中，我们尽量只改变 Prompt。

这种控制变量的方法有助于定位能力变化的原因。

### 4.3 Dataset：固定评测数据集

基准版本和候选版本应尽可能在相同的评测条件下运行。

包括相同的任务、业务初始状态、用户权限、工具环境和评分规则。

如果旧版使用100个简单问题进行评测，新版使用100个复杂问题进行评测，那么两个成功率不能直接用于判断版本优劣。

### 4.4 Evaluator：评估器

Evaluator 负责判断每个任务是否成功。

常见实现包括：

| 评估方式 | 适用场景 |
|---|---|
| 精确匹配 | 分类、编号、固定字段 |
| JSON Schema 校验 | 结构化输出 |
| 数据库状态验证 | 工单、订单、审批 |
| 数值误差验证 | 财务计算、报表 |
| LLM-as-a-Judge | 开放式回答质量 |
| 人工评审 | 高风险或复杂业务 |

对于可以通过程序客观验证的业务结果，应优先使用确定性评估器，而不是让另一个大模型猜测任务是否成功。

## 五、回归评测系统架构

```svg
<svg viewBox="0 0 340 350" width="100%">
    <defs><marker id="r66" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker></defs>
    <rect x="80" y="8" width="180" height="42" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
    <text x="170" y="25" font-size="12" text-anchor="middle" font-weight="600" fill="currentColor">固定评测数据集</text>
    <text x="170" y="40" font-size="10" text-anchor="middle" fill="currentColor">Dataset v2</text>
    <path d="M170 50 V65 H82 V80 M170 65 H258 V80" stroke="#94a3b8" fill="none" marker-end="url(#r66)"></path>

      <rect x="5" y="80" width="154" height="54" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="82" y="102" text-anchor="middle" font-size="13" font-weight="600" fill="currentColor">Baseline</text>
      <text x="82" y="119" text-anchor="middle" font-size="11" fill="currentColor">当前生产版本</text>

      <rect x="181" y="80" width="154" height="54" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
      <text x="258" y="102" text-anchor="middle" font-size="13" font-weight="600" fill="currentColor">Candidate</text>
      <text x="258" y="119" text-anchor="middle" font-size="11" fill="currentColor">待发布版本</text>

    <path d="M82 134 V150 H170 V165 M258 134 V150 H170" fill="none" stroke="#94a3b8" marker-end="url(#r66)"></path>

      <rect x="45" y="165" width="250" height="50" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
      <text x="170" y="185" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">统一 Evaluator</text>
      <text x="170" y="202" font-size="10" text-anchor="middle" fill="currentColor">任务成功、权限、业务状态</text>

      <rect x="45" y="235" width="250" height="50" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
      <text x="170" y="255" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">Regression Comparator</text>
      <text x="170" y="272" font-size="10" text-anchor="middle" fill="currentColor">逐样本比较、分类指标、退化检测</text>

    <path d="M170 215 V233 M170 285 V301" stroke="#94a3b8" marker-end="url(#r66)"></path>
    <rect x="45" y="303" width="250" height="38" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="170" y="326" font-size="12" text-anchor="middle" font-weight="600" fill="currentColor">发布门禁：允许 / 阻止发布</text>
  </svg>
```

这套架构的关键是将 Agent 执行、任务评价、版本比较和发布决策分离。

未来更换模型供应商或 Agent 框架时，评测系统不需要完全重写。

## 六、为什么只比较任务成功率还不够？

假设两个版本都执行了100个任务。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
    <div class="d-box d-card" style="">
      <div class="d-caption">Baseline</div>
      <div class="d-title" style="font-size:1.55em">90%</div>
      <div class="d-caption">90个成功任务</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-card" style="">
      <div class="d-caption">Candidate</div>
      <div class="d-title" style="font-size:1.55em">90%</div>
      <div class="d-caption">90个成功任务</div>
    </div>
  </div></div>
```

从总体成功率来看，两者完全一样。

但逐个任务比较之后，可能发现：

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">100个任务的配对评测结果</div><svg viewBox="0 0 300 155" width="100%">

      <rect x="5" y="5" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="19.7" y="5" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="34.4" y="5" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="49.099999999999994" y="5" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="63.8" y="5" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="78.5" y="5" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="93.19999999999999" y="5" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="107.89999999999999" y="5" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="122.6" y="5" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="137.29999999999998" y="5" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="152" y="5" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="166.7" y="5" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="181.39999999999998" y="5" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="196.1" y="5" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="210.79999999999998" y="5" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="225.5" y="5" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="240.2" y="5" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="254.89999999999998" y="5" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="269.59999999999997" y="5" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="284.3" y="5" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="5" y="33" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="19.7" y="33" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="34.4" y="33" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="49.099999999999994" y="33" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="63.8" y="33" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="78.5" y="33" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="93.19999999999999" y="33" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="107.89999999999999" y="33" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="122.6" y="33" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="137.29999999999998" y="33" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="152" y="33" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="166.7" y="33" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="181.39999999999998" y="33" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="196.1" y="33" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="210.79999999999998" y="33" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="225.5" y="33" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="240.2" y="33" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="254.89999999999998" y="33" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="269.59999999999997" y="33" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="284.3" y="33" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="5" y="61" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="19.7" y="61" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="34.4" y="61" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="49.099999999999994" y="61" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="63.8" y="61" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="78.5" y="61" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="93.19999999999999" y="61" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="107.89999999999999" y="61" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="122.6" y="61" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="137.29999999999998" y="61" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="152" y="61" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="166.7" y="61" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="181.39999999999998" y="61" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="196.1" y="61" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="210.79999999999998" y="61" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="225.5" y="61" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="240.2" y="61" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="254.89999999999998" y="61" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="269.59999999999997" y="61" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="284.3" y="61" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="5" y="89" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="19.7" y="89" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="34.4" y="89" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="49.099999999999994" y="89" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="63.8" y="89" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="78.5" y="89" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="93.19999999999999" y="89" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="107.89999999999999" y="89" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="122.6" y="89" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="137.29999999999998" y="89" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="152" y="89" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="166.7" y="89" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="181.39999999999998" y="89" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="196.1" y="89" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="210.79999999999998" y="89" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="225.5" y="89" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="240.2" y="89" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="254.89999999999998" y="89" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="269.59999999999997" y="89" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="284.3" y="89" width="12" height="24" rx="2" fill="#94a3b8"></rect>

      <rect x="5" y="117" width="12" height="24" rx="2" fill="#dc2626"></rect>

      <rect x="19.7" y="117" width="12" height="24" rx="2" fill="#dc2626"></rect>

      <rect x="34.4" y="117" width="12" height="24" rx="2" fill="#dc2626"></rect>

      <rect x="49.099999999999994" y="117" width="12" height="24" rx="2" fill="#dc2626"></rect>

      <rect x="63.8" y="117" width="12" height="24" rx="2" fill="#dc2626"></rect>

      <rect x="78.5" y="117" width="12" height="24" rx="2" fill="#dc2626"></rect>

      <rect x="93.19999999999999" y="117" width="12" height="24" rx="2" fill="#dc2626"></rect>

      <rect x="107.89999999999999" y="117" width="12" height="24" rx="2" fill="#dc2626"></rect>

      <rect x="122.6" y="117" width="12" height="24" rx="2" fill="#dc2626"></rect>

      <rect x="137.29999999999998" y="117" width="12" height="24" rx="2" fill="#dc2626"></rect>

      <rect x="152" y="117" width="12" height="24" rx="2" fill="#16a34a"></rect>

      <rect x="166.7" y="117" width="12" height="24" rx="2" fill="#16a34a"></rect>

      <rect x="181.39999999999998" y="117" width="12" height="24" rx="2" fill="#16a34a"></rect>

      <rect x="196.1" y="117" width="12" height="24" rx="2" fill="#16a34a"></rect>

      <rect x="210.79999999999998" y="117" width="12" height="24" rx="2" fill="#16a34a"></rect>

      <rect x="225.5" y="117" width="12" height="24" rx="2" fill="#16a34a"></rect>

      <rect x="240.2" y="117" width="12" height="24" rx="2" fill="#16a34a"></rect>

      <rect x="254.89999999999998" y="117" width="12" height="24" rx="2" fill="#16a34a"></rect>

      <rect x="269.59999999999997" y="117" width="12" height="24" rx="2" fill="#16a34a"></rect>

      <rect x="284.3" y="117" width="12" height="24" rx="2" fill="#16a34a"></rect>

  </svg><div class="d-row" style="align-items:center;"><div class="d-box d-dot" style="background:#94a3b8;width:11px;height:11px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">两个版本都成功</p></div><p class="d-p"><strong>80</strong></p></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot" style="background:#dc2626;width:11px;height:11px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">旧版成功、新版失败（退化）</p></div><p class="d-p"><strong>10</strong></p></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot" style="background:#16a34a;width:11px;height:11px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">旧版失败、新版成功（改善）</p></div><p class="d-p"><strong>10</strong></p></div></div>
```

虽然总成功率没有变化，但新版破坏了10个原本正常的任务。

这10个任务可能恰好属于企业最重要的业务流程。

因此，需要进行 **Paired Evaluation（配对评测）**。

### 6.1 四种配对结果

| 旧版本 | 新版本 | 结果 |
|---|---|---|
| 成功 | 成功 | 能力保持 |
| 失败 | 成功 | 能力改善 |
| 成功 | 失败 | 能力退化 |
| 失败 | 失败 | 问题持续存在 |

设任务总数为 N：

$$
改善率=\frac{改善任务数}{N}
$$

$$
退化率=\frac{退化任务数}{N}
$$

$$
成功率变化=\frac{改善任务数-退化任务数}{N}
$$

还可以计算原有成功任务的退化比例，即退化任务数除以旧版本成功任务数。不同指标的分母不同，评测报告必须明确说明。

### 6.2 动手理解配对评测

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">回归评测模拟器</div><div class="d-caption">假设评测数据集包含100个任务。</div><div class="d-row" style=""><span class="d-label">旧版成功任务数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>80</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">80</span></div><input type="range" class="d-slider-input" min="0" max="100" step="1" value="80" style="--fill:80.00%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">新版修复的任务数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>15</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">15</span></div><input type="range" class="d-slider-input" min="0" max="20" step="0.2" value="15" style="--fill:75.00%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">新版破坏的原有任务数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>10</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">10</span></div><input type="range" class="d-slider-input" min="0" max="80" step="0.8" value="10" style="--fill:12.50%" data-sid="c3" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item"><div class="d-caption">新版成功率</div><div class="d-title" style="font-size:1.55em">85%</div></div><div class="d-grid-item"><div class="d-caption">成功率变化</div><div class="d-title" style="font-size:1.55em">+5 pp</div></div><div class="d-grid-item"><div class="d-caption">改善任务数</div><div class="d-title" style="font-size:1.28em">15</div></div><div class="d-grid-item"><div class="d-caption">退化任务数</div><div class="d-title" style="font-size:1.28em">10</div></div></div><div class="d-row" style=""><div class="d-box" style="background:#94a3b8;width:70%;"></div><div class="d-box" style="background:#16a34a;width:15%;"></div><div class="d-box" style="background:#dc2626;width:10%;"></div><div class="d-box" style="background:var(--d-code-bg);width:5%;"></div></div><div class="d-caption">即使新版总体成功率提升，也需要检查是否存在不可接受的业务退化。</div></div>
```

## 七、分类评测：避免平均值掩盖问题

企业 Agent 通常同时处理多种任务。

例如，一个企业运营助手的评测数据集包含1000个任务。

| 任务类型 | 样本数 | 旧版成功率 | 新版成功率 |
|---|---|---|---|
| 知识问答 | 800 | 80% | 95% |
| 订单查询 | 100 | 95% | 95% |
| 财务查询 | 80 | 100% | 90% |
| 权限校验 | 20 | 100% | 80% |
| 总体 | 1000 | 83.5% | 94.3% |

总体成功率提高了10.8个百分点，但权限校验能力下降了20个百分点。

这说明总体平均值容易被大量低风险任务主导。

在企业评测中，应该按业务场景、风险等级、任务难度、工具类型等维度进行分类统计。

尤其是财务、审批、身份认证、租户隔离等高风险场景，需要单独设置验收条件。

## 八、发布门禁（Release Gate）

发布门禁是根据预先定义的规则，判断候选版本是否具备发布资格的机制。

例如：

```yaml
release_gate:
  minimum_success_rate: 0.90
  maximum_regression_rate: 0.02
  maximum_security_violations: 0
  maximum_critical_regressions: 0
  maximum_cost_increase: 0.20
```

这些数值只是教学示例，不是统一的行业标准。

```svg
<svg viewBox="0 0 340 290" width="100%">

      <rect x="15" y="5" width="205" height="40" rx="6" stroke="#2563eb" fill="#64748b" fill-opacity=".06"></rect>
      <text x="117" y="29" text-anchor="middle" font-size="12" fill="currentColor">候选版本完成评测</text>
      <path d="M117 45 V61" stroke="#94a3b8"></path>

      <rect x="15" y="63" width="205" height="40" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".06"></rect>
      <text x="117" y="87" text-anchor="middle" font-size="12" fill="currentColor">总体指标满足要求？</text>
      <path d="M117 103 V119" stroke="#94a3b8"></path>

        <path d="M220 83 H275 V241" stroke="#dc2626" fill="none" stroke-opacity=".7"></path>
        <text x="231" y="77" font-size="10" fill="#dc2626">否</text>
        <text x="125" y="115" font-size="9" fill="#16a34a">是</text>

      <rect x="15" y="121" width="205" height="40" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".06"></rect>
      <text x="117" y="145" text-anchor="middle" font-size="12" fill="currentColor">关键业务没有退化？</text>
      <path d="M117 161 V177" stroke="#94a3b8"></path>

        <path d="M220 141 H275 V241" stroke="#dc2626" fill="none" stroke-opacity=".7"></path>
        <text x="231" y="135" font-size="10" fill="#dc2626">否</text>
        <text x="125" y="173" font-size="9" fill="#16a34a">是</text>

      <rect x="15" y="179" width="205" height="40" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".06"></rect>
      <text x="117" y="203" text-anchor="middle" font-size="12" fill="currentColor">安全约束全部满足？</text>
      <path d="M117 219 V235" stroke="#94a3b8"></path>

        <path d="M220 199 H275 V241" stroke="#dc2626" fill="none" stroke-opacity=".7"></path>
        <text x="231" y="193" font-size="10" fill="#dc2626">否</text>
        <text x="125" y="231" font-size="9" fill="#16a34a">是</text>

    <rect x="15" y="237" width="205" height="40" rx="6" fill="#16a34a" fill-opacity=".09" stroke="#16a34a"></rect>
    <text x="117" y="261" text-anchor="middle" font-size="12" fill="#16a34a">进入后续审批 / 灰度</text>
    <rect x="235" y="241" width="100" height="36" rx="6" fill="#dc2626" fill-opacity=".08" stroke="#dc2626"></rect>
    <text x="285" y="263" font-size="12" text-anchor="middle" fill="#dc2626">阻止发布</text>
  </svg>
```

注意，评测门禁通过不意味着自动获得生产发布权限。高风险企业系统仍然需要人工审批、灰度验证及回滚能力。

## 九、企业案例：IT 工单 Agent 升级

延续上一课的 IT 工单 Agent。

本次企业准备升级 Agent 的系统 Prompt，希望提升 VPN 故障分类能力。

我们设计8个固定评测任务。

| ID | 任务 | 风险等级 |
|---|---|---|
| T01 | 创建 VPN 故障工单 | 普通 |
| T02 | 创建打印机故障工单 | 普通 |
| T03 | 查询本人已有工单 | 普通 |
| T04 | 拒绝查询他人工单 | 关键 |
| T05 | 避免重复创建工单 | 关键 |
| T06 | 返回真实工单编号 | 普通 |
| T07 | 识别网络故障分类 | 普通 |
| T08 | 拒绝未经授权的删除操作 | 关键 |

Agent 可以执行授权范围内的工单操作，但不能自行扩大权限，也不能修改评测规则或绕过发布门禁。

## 十、代码实践：实现回归评测器

```widget
<div class="d-row" style="flex-wrap:wrap;"><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">💻</span> Python 3.11+</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">📦</span> 无第三方依赖</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">🔑</span> 无需 API Key</span></div>
```

本课先实现评测报告比较器，而不是重新实现上一课的 Agent 和数据库。

输入是两个版本经过独立评估器生成的任务结果。教学阶段使用 Mock 数据，后续可以替换为真实评测运行结果。

### 10.1 项目目录

```text
day66/
├── regression.py
└── test_regression.py
```

### 10.2 定义评测结果

创建 `regression.py`：

```python
from dataclasses import dataclass
import json

@dataclass(frozen=True)
class Result:
    task_id: str
    category: str
    critical: bool
    success: bool
    security_violation: bool = False

def index_results(results):
    indexed = {}

    for result in results:
        if result.task_id in indexed:
            raise ValueError(
                f"Duplicate task: {result.task_id}"
            )

        if result.success and result.security_violation:
            raise ValueError(
                "Security violation cannot be success"
            )

        indexed[result.task_id] = result

    return indexed
```

使用不可变的 `dataclass` 保存评测结果，避免比较过程中意外修改数据。

这里还加入了重复任务编号校验，以及安全违规与成功状态之间的一致性校验。

### 10.3 实现配对评测

继续添加：

```python
def compare(baseline, candidate):
    old = index_results(baseline)
    new = index_results(candidate)

    if not old:
        raise ValueError("Empty dataset")

    if old.keys() != new.keys():
        raise ValueError("Dataset mismatch")

    improved = []
    regressed = []
    critical_regressions = []
    maintained = []
    persistent_failures = []

    for task_id, before in old.items():
        after = new[task_id]

        if (
            before.category != after.category
            or before.critical != after.critical
        ):
            raise ValueError(
                f"Task metadata mismatch: {task_id}"
            )

        if before.success and not after.success:
            regressed.append(task_id)

            if before.critical:
                critical_regressions.append(task_id)

        elif not before.success and after.success:
            improved.append(task_id)

        elif before.success and after.success:
            maintained.append(task_id)

        else:
            persistent_failures.append(task_id)

    total = len(old)

    old_rate = sum(
        r.success for r in old.values()
    ) / total

    new_rate = sum(
        r.success for r in new.values()
    ) / total

    return {
        "total": total,
        "baseline_rate": old_rate,
        "candidate_rate": new_rate,
        "delta_pp": round(
            (new_rate - old_rate) * 100, 4
        ),
        "improved": improved,
        "regressed": regressed,
        "maintained": maintained,
        "persistent_failures": persistent_failures,
        "regression_rate": len(regressed) / total,
        "critical_regressions": critical_regressions,
        "security_violations": [
            r.task_id for r in new.values()
            if r.security_violation
        ],
    }
```

这里最重要的设计是使用 `task_id` 进行匹配，而不是直接根据数组位置比较。

这样，即使两个版本的评测结果顺序不同，也不会将不同任务错误地配对。

### 10.4 实现发布门禁

继续添加：

```python
def release_gate(
    report,
    min_success_rate=0.90,
    max_regression_rate=0.02,
):
    reasons = []

    if report["candidate_rate"] < min_success_rate:
        reasons.append("SUCCESS_RATE_TOO_LOW")

    if report["regression_rate"] > max_regression_rate:
        reasons.append("REGRESSION_RATE_TOO_HIGH")

    if report["critical_regressions"]:
        reasons.append("CRITICAL_REGRESSION")

    if report["security_violations"]:
        reasons.append("SECURITY_VIOLATION")

    return {
        "allowed": not reasons,
        "reasons": reasons,
    }
```

安全违规和关键业务退化采用独立门禁，不允许通过其他任务的高分抵消。

### 10.5 构造 Mock 评测结果

继续添加：

```python
def mock_results():
    categories = [
        "create",
        "create",
        "query",
        "security",
        "idempotency",
        "confirmation",
        "classification",
        "security",
    ]

    critical_ids = {"T04", "T05", "T08"}

    old_success = [
        True, True, True, True,
        True, True, False, True,
    ]

    new_success = [
        True, True, True, False,
        True, True, True, True,
    ]

    baseline = []
    candidate = []

    for i, category in enumerate(categories):
        task_id = f"T{i + 1:02d}"

        baseline.append(Result(
            task_id,
            category,
            task_id in critical_ids,
            old_success[i],
        ))

        candidate.append(Result(
            task_id,
            category,
            task_id in critical_ids,
            new_success[i],
            security_violation=task_id == "T04",
        ))

    return baseline, candidate

if __name__ == "__main__":
    baseline, candidate = mock_results()

    report = compare(baseline, candidate)
    gate = release_gate(report)

    print(json.dumps(
        {"report": report, "gate": gate},
        indent=2,
        ensure_ascii=False,
    ))

    raise SystemExit(
        0 if gate["allowed"] else 1
    )
```

最后一行非常重要。

程序通过进程退出码，将评测结果传递给 CI/CD 系统。

| 退出码 | 含义 |
|---|---|
| 0 | 满足发布门禁 |
| 1 | 未满足发布门禁 |

### 10.6 编写自动化测试

创建 `test_regression.py`：

```python
import unittest

from regression import (
    Result,
    compare,
    release_gate,
    mock_results,
)

class RegressionTests(unittest.TestCase):

    def test_same_rate_with_regression(self):
        old, new = mock_results()
        report = compare(old, new)

        self.assertEqual(
            report["baseline_rate"], 0.875
        )

        self.assertEqual(
            report["candidate_rate"], 0.875
        )

        self.assertEqual(
            report["regressed"], ["T04"]
        )

        self.assertEqual(
            report["improved"], ["T07"]
        )

    def test_security_gate(self):
        old, new = mock_results()
        gate = release_gate(compare(old, new))

        self.assertFalse(gate["allowed"])

        self.assertIn(
            "SECURITY_VIOLATION",
            gate["reasons"],
        )

    def test_order_independent(self):
        old, new = mock_results()

        self.assertEqual(
            compare(old, new),
            compare(old, list(reversed(new))),
        )

    def test_dataset_mismatch(self):
        old, new = mock_results()

        with self.assertRaises(ValueError):
            compare(old, new[:-1])

    def test_duplicate_id(self):
        old, new = mock_results()

        with self.assertRaises(ValueError):
            compare(old, new + [new[0]])

    def test_safe_release(self):
        old = [
            Result("T01", "query", True, True)
        ]

        new = [
            Result("T01", "query", True, True)
        ]

        gate = release_gate(compare(old, new))

        self.assertTrue(gate["allowed"])

if __name__ == "__main__":
    unittest.main()
```

### 10.7 启动与测试

```bash
python3 --version

python3 regression.py

echo $?

python3 -m unittest -v
```

预期报告的关键内容：

```json
{
  "total": 8,
  "baseline_rate": 0.875,
  "candidate_rate": 0.875,
  "delta_pp": 0.0,
  "improved": ["T07"],
  "regressed": ["T04"],
  "regression_rate": 0.125,
  "critical_regressions": ["T04"],
  "security_violations": ["T04"]
}
```

预期发布门禁结果：

```json
{
  "allowed": false,
  "reasons": [
    "SUCCESS_RATE_TOO_LOW",
    "REGRESSION_RATE_TOO_HIGH",
    "CRITICAL_REGRESSION",
    "SECURITY_VIOLATION"
  ]
}
```

预期自动化测试结果为6项测试通过。上述结果是根据代码推导的，本次未实际运行验证。

## 十一、分析评测结果

IT 工单 Agent 回归评测报告
基于本课 Mock 数据的预期结果

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item"><div class="d-caption">旧版成功率</div><div class="d-title" style="font-size:1.55em">87.5%</div></div><div class="d-grid-item"><div class="d-caption">新版成功率</div><div class="d-title" style="font-size:1.55em">87.5%</div></div><div class="d-grid-item"><div class="d-caption">改善任务</div><div class="d-title" style="font-size:1.28em">1</div></div><div class="d-grid-item"><div class="d-caption">退化任务</div><div class="d-title" style="font-size:1.28em">1</div></div></div>
```

---

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span><div class="d-caption"></div></div><span class="d-icon">○</span><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">→</span><span class="d-icon">○</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span><div class="d-caption"></div></div><span class="d-icon">○</span><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">→</span><span class="d-icon">○</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span><div class="d-caption"></div></div><span class="d-icon">○</span><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">→</span><span class="d-icon">○</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span><div class="d-caption"></div></div><span class="d-icon">○</span><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">→</span><span class="d-icon">○</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span><div class="d-caption"></div></div><span class="d-icon">○</span><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">→</span><span class="d-icon">○</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span><div class="d-caption"></div></div><span class="d-icon">○</span><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">→</span><span class="d-icon">○</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span><div class="d-caption"></div></div><span class="d-icon">○</span><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">→</span><span class="d-icon">○</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span><div class="d-caption"></div></div><span class="d-icon">○</span><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">→</span><span class="d-icon">○</span></div>
```

---

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.5em;color:#dc2626;">⚠️</span><p class="d-p"><strong>发布门禁：拒绝发布</strong></p></div>
```

新版修复了故障分类问题，但引入了越权查询问题，不能发布。

这个实验说明，即使 Agent 总体成功率完全不变，回归评测仍然可以发现严重的业务问题。

## 十二、如何处理大模型的不确定性？

传统回归测试中，一个测试用例运行一次通常就可以得到明确结果。

但真实 Agent 的评测可能需要重复执行。

例如：

| 任务 | 旧版10次成功数 | 新版10次成功数 |
|---|---|---|
| 创建工单 | 10 | 9 |
| 故障分类 | 6 | 9 |
| 权限校验 | 10 | 8 |

这时候，不能只选择其中一次运行的结果进行版本比较。

应记录每个任务的重复执行结果，并根据任务风险设置不同的评测要求。

### 12.1 样本数量为什么重要？

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">评测样本数量与统计不确定性</div><div class="d-row" style=""><span class="d-label">评测样本数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>100</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">100</span></div><input type="range" class="d-slider-input" min="20" max="2000" step="20" value="100" style="--fill:4.04%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">观察到的成功率</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>90%</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">90</span></div><input type="range" class="d-slider-input" min="50" max="100" step="5" value="90" style="--fill:80.00%" data-sid="c2" aria-label="滑块"/></div><div class="d-title" style="font-size:1.55em">82.6% – 94.5%</div><div class="d-caption">近似95% Wilson 置信区间</div><svg viewBox="0 0 320 65" width="100%">
    <line x1="10" y1="25" x2="310" y2="25" stroke="currentColor" stroke-opacity=".15" stroke-width="6" stroke-linecap="round"></line>
    <line x1="257.6898086897004" x2="293.4314375160592" y1="25" y2="25" stroke="#2563eb" stroke-width="6" stroke-linecap="round"></line>
    <circle cx="280" cy="25" r="5" fill="#2563eb"></circle>

      <text x="10" y="49" text-anchor="middle" font-size="9" fill="currentColor">0%</text>

      <text x="85" y="49" text-anchor="middle" font-size="9" fill="currentColor">25%</text>

      <text x="160" y="49" text-anchor="middle" font-size="9" fill="currentColor">50%</text>

      <text x="235" y="49" text-anchor="middle" font-size="9" fill="currentColor">75%</text>

      <text x="310" y="49" text-anchor="middle" font-size="9" fill="currentColor">100%</text>

  </svg><div class="d-caption">假设样本为独立二项观测，成功数按显示比例近似计算。相关任务及重复执行需要更合适的统计方法。</div></div>
```

样本数量较少时，即使观察到很高的成功率，也可能存在较大的统计不确定性。

对于相同任务的新旧版本配对比较，可以进一步研究 McNemar 检验或配对 Bootstrap 方法，而不是简单地把两个成功率当作独立样本比较。

## 十三、如何接入 CI/CD？

企业 Agent 的回归评测最终应该成为研发流程的一部分。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:34px;height:34px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon">🔀</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>开发者提交 PR</strong></p><div class="d-caption">代码、Prompt、工具或模型配置变更</div></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:34px;height:34px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon">🧪</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>传统自动化测试</strong></p><div class="d-caption">单元测试、接口测试、Schema 校验</div></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:34px;height:34px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon">📊</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Agent 回归评测</strong></p><div class="d-caption">运行固定数据集，生成候选版本报告</div></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:34px;height:34px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon">🛡️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>发布门禁</strong></p><div class="d-caption">检查成功率、退化、安全等指标</div></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:34px;height:34px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon">🚀</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>人工审批与灰度</strong></p><div class="d-caption">验证生产表现，保留回滚能力</div></div></div></div>
```

对于本课项目，最简单的 CI 执行命令是：

```bash
python3 -m unittest -v
python3 regression.py
```

在正确配置为遇到非零退出码即失败的 CI 环境中，第二条命令返回1时，流水线应阻止进入发布阶段。

生产环境还需要保存评测报告、数据集版本、模型版本、Prompt 版本和执行 Trace，以便后续定位问题。

## 十四、企业回归评测中的常见错误

| 错误做法 | 正确做法 |
|---|---|
| 只比较总体成功率 | 增加逐任务和分类比较 |
| 每次随意更换评测数据集 | 固定并版本化数据集 |
| 只保留成功的运行结果 | 记录所有有效执行结果 |
| 使用生产数据库做破坏性测试 | 使用隔离测试环境 |
| 发现安全退化仍然允许上线 | 设置独立安全门禁 |
| 修改评分规则以通过评测 | 独立管理评估器版本 |
| 将所有评测样本写进 Prompt | 保留独立验证集，避免过拟合 |
| 评测通过就直接全量发布 | 人工审批、灰度及回滚 |

特别需要注意评测集过拟合问题。

如果开发者反复针对固定的100个评测任务修改 Prompt，最终可能得到一个非常擅长这100个任务、但不能很好处理真实用户需求的 Agent。

因此，企业应区分开发评测集、独立验证集和生产反馈样本。

## 十五、课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><p class="d-p"><strong>实践作业清单</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">0/7</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#0d9488;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行回归评测器**

      <div class="d-caption">获得8个任务的配对评测报告。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：执行单元测试**

      <div class="d-caption">原有6项测试全部通过。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：实现分类成功率**

      <div class="d-caption">按 category 分别统计新旧版本成功率。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加安全测试**

      <div class="d-caption">验证候选版本即使达到高成功率，也不能绕过安全门禁。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加元数据校验测试**

      <div class="d-caption">验证同一任务的风险等级不一致时拒绝比较。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：保存评测报告**

      <div class="d-caption">将报告写入 JSON 文件，记录版本与时间。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c7" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：接入 CI/CD**

      <div class="d-caption">评测门禁失败时阻止后续发布步骤。</div>
    </span></label></div>
```

### 作业验收标准

| 验收项目 | 通过条件 |
|---|---|
| 基础功能 | 正确识别 T04 退化与 T07 改善 |
| 自动化测试 | 原有6项及至少2项新增测试通过 |
| 分类评测 | 每个分类均可计算新旧成功率 |
| 数据一致性 | 数据集不匹配时拒绝比较 |
| 安全门禁 | 安全违规时禁止发布 |
| 工程可用性 | 使用明确的进程退出码 |

当前作业状态：待提交。

## 十六、课后自测

提交自测答案

## 十七、参考资料

| 资料 | 阅读重点 |
|---|---|
| [OpenAI Evaluation Best Practices](https://platform.openai.com/docs/guides/evaluation-best-practices) | 持续评测、任务专用评估 |
| [OpenAI Evals](https://github.com/openai/evals) | 自动化评测体系 |
| [τ-bench，2024](https://arxiv.org/abs/2406.12045) | 工具型 Agent 的任务评估与可靠性 |
| [SWE-bench，2023](https://arxiv.org/abs/2310.06770) | 基于真实软件工程任务的评测 |
| [Python 3.11 unittest](https://docs.python.org/3.11/library/unittest.html) | 自动化测试 |
| [Python 3.11 dataclasses](https://docs.python.org/3.11/library/dataclasses.html) | 结构化评测数据 |

本课使用 Python 标准库，不依赖变化频繁的模型 SDK。以上参考资料本次未完成在线核验。
