---
lesson: 78
week: 12
day: 1
title: "企业 AI Agent 的业务场景选择与 ROI"
duration: "65分钟"
license: CC-BY-NC-SA-4.0
---
# 第 78 课：企业 AI Agent 的业务场景选择与 ROI
从今天开始，我们进入最后一周的学习。前面11周主要解决的是技术问题，而最后一周，我们要站在企业经营者、产品负责人和技术架构师的角度，完成一个真正具备落地价值的 Agent 系统。

今天先解决一个非常重要的问题：

**企业为什么要开发 Agent？什么业务值得使用 Agent？又如何证明开发出来的 Agent 能够为企业创造价值？**

```widget
<div class="d-box" style=""><div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">课程推送进度</div><div style="flex:1;min-width:4px"></div><div class="d-title" style="font-size:1.28em">78 / 84</div></div><div class="d-box d-bar" style="background:var(--d-track);height:8px;border-radius:999px;"><div class="d-box d-bar" style="background:#059669;width:92.86%;height:8px;border-radius:999px;"></div></div><div class="d-grid" style="grid-template-columns:repeat(6,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W1</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W2</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W3</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W4</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W5</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W6</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W7</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W8</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W9</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W10</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#059669;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">✓</span>
          </div>
          <div class="d-caption">W11</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="text-align:center;">
          <div class="d-box d-bar d-center" style="background:#2563eb;width:100%;height:30px;border-radius:4px;text-align:center;">
            <span class="d-icon">📖</span>
          </div>
          <div class="d-caption">W12</div>
        </div>
```

## 一、学习目标

| 学习目标 | 时间 |
|---|---|
| 掌握企业 AI Agent 的业务场景筛选方法 | 20分钟 |
| 理解业务价值、投入产出比、总拥有成本及其计算方法 | 25分钟 |
| 实现一个可运行的 Agent 项目价值评估工具 | 20分钟 |

## 二、为什么企业需要 AI Agent？

### 2.1 企业购买的不是 AI，而是业务结果

假设你是一家拥有500名员工的企业的技术负责人，有两个团队向你提出项目申请。

|  | A团队 | B团队 |
|---|---|---|
| 项目 | 通用多智能体平台 | 客服工单处理助手 |
| 技术 | 多Agent、自主规划、长期记忆 | RAG、工具调用、固定工作流 |
| 开发预算 | 50万元 | 10万元 |
| 业务目标 | 提升企业智能化水平 | 缩短工单处理时间 |
| 验收标准 | 支持多个Agent协作 | 平均处理时间从15分钟降至6分钟 |
| 价值验证 | 尚未明确 | 可以通过业务数据验证 |

如果你是企业负责人，B团队的项目通常更容易获得立项批准，因为它的业务问题、投入和预期收益更加明确。

这并不代表通用 Agent 平台没有价值，而是平台建设同样需要证明其服务对象、复用价值和长期收益。

### 2.2 从技术驱动转向价值驱动

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 310" width="100%">
    <text x="80" y="18" font-size="13" font-weight="bold" fill="#dc2626" text-anchor="middle">技术驱动</text>
    <text x="260" y="18" font-size="13" font-weight="bold" fill="#059669" text-anchor="middle">价值驱动</text>

        <rect x="5" y="35" width="150" height="39" rx="6" fill="#dc2626" fill-opacity=".07" stroke="#dc2626"></rect>
        <text x="80" y="59" text-anchor="middle" font-size="12" fill="currentColor">发现新技术</text>

          <path d="M80 74 v17 m-4 -5 l4 5 l4 -5" fill="none" stroke="#dc2626"></path>

        <rect x="5" y="94" width="150" height="39" rx="6" fill="#dc2626" fill-opacity=".07" stroke="#dc2626"></rect>
        <text x="80" y="118" text-anchor="middle" font-size="12" fill="currentColor">搭建Agent平台</text>

          <path d="M80 133 v17 m-4 -5 l4 5 l4 -5" fill="none" stroke="#dc2626"></path>

        <rect x="5" y="153" width="150" height="39" rx="6" fill="#dc2626" fill-opacity=".07" stroke="#dc2626"></rect>
        <text x="80" y="177" text-anchor="middle" font-size="12" fill="currentColor">寻找应用场景</text>

          <path d="M80 192 v17 m-4 -5 l4 5 l4 -5" fill="none" stroke="#dc2626"></path>

        <rect x="5" y="212" width="150" height="39" rx="6" fill="#dc2626" fill-opacity=".07" stroke="#dc2626"></rect>
        <text x="80" y="236" text-anchor="middle" font-size="12" fill="currentColor">尝试证明价值</text>

        <rect x="185" y="35" width="150" height="39" rx="6" fill="#059669" fill-opacity=".07" stroke="#059669"></rect>
        <text x="260" y="59" text-anchor="middle" font-size="12" fill="currentColor">发现业务痛点</text>

          <path d="M260 74 v17 m-4 -5 l4 5 l4 -5" fill="none" stroke="#059669"></path>

        <rect x="185" y="94" width="150" height="39" rx="6" fill="#059669" fill-opacity=".07" stroke="#059669"></rect>
        <text x="260" y="118" text-anchor="middle" font-size="12" fill="currentColor">量化问题成本</text>

          <path d="M260 133 v17 m-4 -5 l4 5 l4 -5" fill="none" stroke="#059669"></path>

        <rect x="185" y="153" width="150" height="39" rx="6" fill="#059669" fill-opacity=".07" stroke="#059669"></rect>
        <text x="260" y="177" text-anchor="middle" font-size="12" fill="currentColor">选择合适技术</text>

          <path d="M260 192 v17 m-4 -5 l4 5 l4 -5" fill="none" stroke="#059669"></path>

        <rect x="185" y="212" width="150" height="39" rx="6" fill="#059669" fill-opacity=".07" stroke="#059669"></rect>
        <text x="260" y="236" text-anchor="middle" font-size="12" fill="currentColor">验证业务收益</text>

    <text x="80" y="280" font-size="11" fill="#dc2626" text-anchor="middle">容易出现技术与需求脱节</text>
    <text x="260" y="280" font-size="11" fill="#059669" text-anchor="middle">更容易形成商业闭环</text>
  </svg><div class="d-caption">图1：两种企业 AI 项目立项思路。</div></div>
```

NIST 发布的 AI 风险管理框架 AI RMF 1.0 中，MAP 1.4 也强调应明确 AI 系统的业务价值或使用场景，MAP 1.5 则要求明确组织的风险容忍度。企业 AI 项目不应该脱离业务目标和风险约束独立建设。

## 三、什么样的业务适合使用 Agent？

### 3.1 企业自动化的四个层次

不是所有自动化需求都需要大模型，更不是所有大模型应用都需要 Agent。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 290" width="100%">

      <rect x="80" y="8" width="180" height="52" rx="5" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".09"></rect>
      <text x="170" y="29" text-anchor="middle" font-size="13" font-weight="bold" fill="#7c3aed">自主 Agent</text>
      <text x="170" y="47" text-anchor="middle" font-size="10" fill="currentColor">动态规划、选择工具、调整路径</text>

      <rect x="55" y="72" width="230" height="52" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".09"></rect>
      <text x="170" y="93" text-anchor="middle" font-size="13" font-weight="bold" fill="#2563eb">LLM 工作流</text>
      <text x="170" y="111" text-anchor="middle" font-size="10" fill="currentColor">固定流程中的语义理解与生成</text>

      <rect x="30" y="136" width="280" height="52" rx="5" stroke="#0891b2" fill="#0891b2" fill-opacity=".09"></rect>
      <text x="170" y="157" text-anchor="middle" font-size="13" font-weight="bold" fill="#0891b2">传统自动化 / RPA</text>
      <text x="170" y="175" text-anchor="middle" font-size="10" fill="currentColor">确定性规则与重复操作</text>

      <rect x="5" y="200" width="330" height="52" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".09"></rect>
      <text x="170" y="221" text-anchor="middle" font-size="13" font-weight="bold" fill="#64748b">人工处理</text>
      <text x="170" y="239" text-anchor="middle" font-size="10" fill="currentColor">复杂判断、责任承担、例外处理</text>

    <text x="170" y="278" text-anchor="middle" font-size="11" fill="currentColor">根据业务需要选择，而不是一味追求自主性</text>
  </svg><div class="d-caption">图2：企业自动化技术选型层次示意。</div></div>
```

| 业务需求 | 优先考虑的技术 |
|---|---|
| 每天定时发送报表 | 定时任务 |
| 根据固定规则审批报销 | 规则引擎 |
| 批量录入系统数据 | RPA或业务API |
| 自动分类客服工单 | 分类模型或LLM |
| 根据企业制度回答问题 | RAG |
| 综合多个系统分析异常原因 | Agent |
| 自主选择调查路径并生成报告 | Agent |
| 最终决定大额资金支付 | 人工审批与确定性业务系统 |

一个成熟的 Agent 工程师，不仅需要知道什么时候使用 Agent，还需要知道什么时候不应该使用 Agent。

### 3.2 Agent 场景选择的六个维度

| 评估维度 | 核心问题 |
|---|---|
| 业务频率 | 每天有多少类似任务？ |
| 人工成本 | 当前任务消耗多少人力？ |
| 任务复杂度 | 是否需要语义理解和动态决策？ |
| 数据可用性 | 是否有足够的知识库和业务接口？ |
| 结果可验证性 | 能否判断 Agent 的结果是否正确？ |
| 风险可控性 | 错误发生后能否拦截、恢复或回滚？ |

例如，企业客服工单处理具有较高频率、较多重复操作、相对明确的验收标准，因此往往是值得优先验证的场景。

而让 Agent 完全自主决定公司战略、招聘录用或者大额资金支出，即使潜在收益很高，也不能仅凭收益预期忽略风险和责任边界。

### 3.3 业务场景筛选评估器

下面是一套教学用的加权评分模型，并非行业统一标准。你可以调整各项评分，观察不同业务场景是否值得进入 PoC（概念验证）阶段。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">业务场景可行性评估</div><div class="d-seg" data-sid="c1"><button class="d-seg-btn sel" type="button" data-sid="c1" data-val="客服工单助手">客服工单</button><button class="d-seg-btn" type="button" data-sid="c1" data-val="知识库问答">知识库</button><button class="d-seg-btn" type="button" data-sid="c1" data-val="自动退款">自动退款</button></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="font-weight:600;">业务频率</span><div class="d-caption">权重 20%</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>5/5</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">5</span></div><input type="range" class="d-slider-input" min="1" max="5" step="1" value="5" style="--fill:100.00%" data-sid="c2" aria-label="滑块"/></div><div class="d-caption">任务是否高频发生</div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="font-weight:600;">人工成本</span><div class="d-caption">权重 20%</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>4/5</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">4</span></div><input type="range" class="d-slider-input" min="1" max="5" step="1" value="4" style="--fill:75.00%" data-sid="c3" aria-label="滑块"/></div><div class="d-caption">当前处理成本是否较高</div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="font-weight:600;">Agent能力匹配度</span><div class="d-caption">权重 15%</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>4/5</strong></p></div><div class="d-slider-wrap" data-slider="c4"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c4">4</span></div><input type="range" class="d-slider-input" min="1" max="5" step="1" value="4" style="--fill:75.00%" data-sid="c4" aria-label="滑块"/></div><div class="d-caption">是否确实需要动态决策</div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="font-weight:600;">数据可用性</span><div class="d-caption">权重 15%</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>4/5</strong></p></div><div class="d-slider-wrap" data-slider="c5"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c5">4</span></div><input type="range" class="d-slider-input" min="1" max="5" step="1" value="4" style="--fill:75.00%" data-sid="c5" aria-label="滑块"/></div><div class="d-caption">知识库和接口是否完善</div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="font-weight:600;">结果可验证性</span><div class="d-caption">权重 15%</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>5/5</strong></p></div><div class="d-slider-wrap" data-slider="c6"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c6">5</span></div><input type="range" class="d-slider-input" min="1" max="5" step="1" value="5" style="--fill:100.00%" data-sid="c6" aria-label="滑块"/></div><div class="d-caption">是否存在明确验收标准</div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="font-weight:600;">风险可控性</span><div class="d-caption">权重 15%</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>4/5</strong></p></div><div class="d-slider-wrap" data-slider="c7"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c7">4</span></div><input type="range" class="d-slider-input" min="1" max="5" step="1" value="4" style="--fill:75.00%" data-sid="c7" aria-label="滑块"/></div><div class="d-caption">错误能否被拦截或恢复</div></div><label class="d-choice d-checkbox d-check" data-cbid="c8" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>存在尚未解决的重大安全或合规风险</span></label><hr class="d-divider"/><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">综合评分</div><div class="d-title" style="font-size:1.55em">87 / 100</div></div><div class="d-box" style="width:110px;padding:0;margin:0;"><svg viewBox="0 0 110 65" width="100%">
        <path d="M10 55 A45 45 0 0 1 100 55" stroke="#94a3b8" stroke-opacity=".2" stroke-width="10" fill="none" stroke-linecap="round"></path>
        <path d="M10 55 A45 45 0 0 1 100 55" pathLength="100" stroke="#059669" stroke-width="10" fill="none" stroke-dasharray="87 100" stroke-linecap="round"></path>
        <text x="55" y="53" font-size="15" text-anchor="middle" font-weight="bold" fill="currentColor">87</text>
      </svg></div></div><p class="d-p"><strong>建议进入PoC验证</strong></p><div class="d-caption">评分仅用于辅助决策，不能代替安全审查、实际业务测试和成本测算。</div></div>
```

注意，即使综合评分达到95分，只要存在无法接受的重大安全风险，也应该暂缓项目。

**风险门禁不应该被其他高分指标抵消。**

## 四、理解 ROI：投入产出比

### 4.1 什么是 ROI？

ROI（Return on Investment）指投资回报率，用来衡量投入的资源最终创造了多少净收益。

$$
ROI=\frac{总收益-总成本}{总成本}\times100\%
$$

例如，一个 Agent 项目第一年投入10万元，产生了25万元的可实现收益。

$$
ROI=\frac{25-10}{10}\times100\%=150\%
$$

这意味着每投入1元，获得2.5元的总收益，其中1.5元是扣除投入后的净收益。

但计算 ROI 时，最困难的往往不是公式，而是如何确定真实收益与完整成本。

### 4.2 企业 Agent 的收益来源

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
        <div class="d-box" style="">
          <span class="d-icon">⏱️</span>
          **效率提升**
          <div class="d-caption">减少人工处理时间</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box" style="">
          <span class="d-icon">👛</span>
          **成本降低**
          <div class="d-caption">减少重复劳动与返工</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box" style="">
          <span class="d-icon">◆</span>
          **收入增长**
          <div class="d-caption">提升转化率与服务能力</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box" style="">
          <span class="d-icon">🛡️</span>
          **损失减少**
          <div class="d-caption">降低错误与风险事件</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box" style="">
          <span class="d-icon">👥</span>
          **体验改善**
          <div class="d-caption">缩短客户等待时间</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box" style="">
          <span class="d-icon">🗄️</span>
          **知识沉淀**
          <div class="d-caption">减少组织知识流失</div>
        </div>
      </div></div></div>
```

其中有些收益容易货币化，有些则需要长期观察。

例如，客户满意度提高并不意味着企业已经增加了收入。必须进一步验证满意度提升是否带来了更高的续费率、复购率或者更低的客户流失率。

### 4.3 节省时间不等于节省现金

这是企业 AI 项目 ROI 计算中非常常见的认知偏差。

假设企业有10名客服，每人每月工作160小时。引入 Agent 后，理论上可以节省30%的工作时间。

$$
10\times160\times30\%=480小时
$$

相当于3名全职员工的月工作时间。

但这并不意味着企业立即节省了3名员工的工资。如果10名员工仍然正常领取工资，那么企业获得的首先是额外的工作容量，而不是已经实现的现金成本下降。

| 节省时间的实际用途 | 可能产生的价值 |
|---|---|
| 减少加班 | 直接降低加班成本 |
| 避免新增招聘 | 避免未来人力支出 |
| 服务更多客户 | 增加业务容量 |
| 处理复杂工单 | 改善服务质量 |
| 员工没有其他工作安排 | 收益可能无法兑现 |

因此，我们需要引入一个参数：**收益兑现率**。

它表示理论节省的人工时间，有多少真正转化为企业可衡量的经济价值。

## 五、TCO：Agent 的总拥有成本

很多开发者在计算 AI 项目成本时，只考虑模型 API 的 Token 费用。这远远不够。

TCO（Total Cost of Ownership）指一个系统在整个使用周期内产生的总成本。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 280" width="100%">
    <rect x="132" y="8" width="76" height="38" rx="5" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></rect>
    <text x="170" y="31" text-anchor="middle" font-size="12" font-weight="bold" fill="#2563eb">模型费用</text>
    <path d="M0 63 Q42 55 85 63 T170 63 T255 63 T340 63 V280 H0Z" fill="#0891b2" fill-opacity=".08"></path>
    <path d="M0 63 Q42 55 85 63 T170 63 T255 63 T340 63" fill="none" stroke="#0891b2" stroke-dasharray="5 4"></path>
    <text x="8" y="53" font-size="10" fill="#64748b">显性成本</text>
    <text x="8" y="82" font-size="10" fill="#0891b2">容易被忽略的成本</text>
    <path d="M132 46 H208 L307 240 H33 Z" fill="#2563eb" fill-opacity=".06" stroke="#2563eb" stroke-opacity=".4"></path>

      <text x="170" y="95" font-size="12" text-anchor="middle" fill="currentColor">应用开发与系统集成</text>

      <text x="170" y="120" font-size="12" text-anchor="middle" fill="currentColor">数据清洗与知识库维护</text>

      <text x="170" y="145" font-size="12" text-anchor="middle" fill="currentColor">工具调用与基础设施</text>

      <text x="170" y="170" font-size="12" text-anchor="middle" fill="currentColor">人工审核与异常处理</text>

      <text x="170" y="195" font-size="12" text-anchor="middle" fill="currentColor">安全治理与持续评测</text>

      <text x="170" y="220" font-size="12" text-anchor="middle" fill="currentColor">运维、监控与版本升级</text>

    <text x="170" y="265" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">Agent 成本冰山</text>
  </svg><div class="d-caption">图3：模型调用费用只是 Agent 总拥有成本的一部分，图形不代表实际成本比例。</div></div>
```

### 5.1 一次性成本与持续性成本

| 成本类型 | 具体项目 |
|---|---|
| 一次性投入 | 需求分析、开发、系统集成、初始数据治理 |
| 固定运营成本 | 服务器、数据库、监控、运维人员 |
| 可变运营成本 | Token、工具调用、第三方API |
| 人工监督成本 | 人工审核、异常接管、质量抽检 |
| 风险成本 | 错误处理、数据泄露防护、合规审查 |
| 持续改进成本 | 评测、Prompt维护、模型升级 |

对于 Agent 系统，尤其需要关注单任务平均成本，因为一个业务任务可能触发多轮模型推理和多次工具调用。

不能简单地把一次模型调用费用视为整个 Agent 任务的成本。

## 六、企业案例：客服工单处理 Agent

### 6.1 业务背景

假设某电商企业每月处理10,000张客服工单。

客服需要阅读客户描述、查询订单、检索售后政策、分析问题原因，并撰写回复。

这些工作涉及自然语言理解、知识检索和业务系统查询，具备使用 LLM 与 Agent 的条件。

### 6.2 改造前后业务流程

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 340" width="100%">
    <text x="80" y="17" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">传统人工流程</text>
    <text x="260" y="17" font-size="13" font-weight="bold" text-anchor="middle" fill="#2563eb">Agent辅助流程</text>

        <rect x="5" y="30" width="150" height="32" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
        <text x="80" y="50" font-size="11" text-anchor="middle" fill="currentColor">阅读工单</text>
        <path d="M80 62 v13" stroke="#64748b"></path>

        <rect x="5" y="75" width="150" height="32" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
        <text x="80" y="95" font-size="11" text-anchor="middle" fill="currentColor">查询订单</text>
        <path d="M80 107 v13" stroke="#64748b"></path>

        <rect x="5" y="120" width="150" height="32" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
        <text x="80" y="140" font-size="11" text-anchor="middle" fill="currentColor">查阅售后制度</text>
        <path d="M80 152 v13" stroke="#64748b"></path>

        <rect x="5" y="165" width="150" height="32" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
        <text x="80" y="185" font-size="11" text-anchor="middle" fill="currentColor">分析问题</text>
        <path d="M80 197 v13" stroke="#64748b"></path>

        <rect x="5" y="210" width="150" height="32" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
        <text x="80" y="230" font-size="11" text-anchor="middle" fill="currentColor">撰写回复</text>
        <path d="M80 242 v13" stroke="#64748b"></path>

        <rect x="5" y="255" width="150" height="32" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
        <text x="80" y="275" font-size="11" text-anchor="middle" fill="currentColor">提交处理结果</text>

        <rect x="185" y="30" width="150" height="32" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
        <text x="260" y="50" font-size="11" text-anchor="middle" fill="currentColor">Agent理解工单</text>
        <path d="M260 62 v13" stroke="#2563eb"></path>

        <rect x="185" y="75" width="150" height="32" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
        <text x="260" y="95" font-size="11" text-anchor="middle" fill="currentColor">调用只读订单API</text>
        <path d="M260 107 v13" stroke="#2563eb"></path>

        <rect x="185" y="120" width="150" height="32" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
        <text x="260" y="140" font-size="11" text-anchor="middle" fill="currentColor">RAG检索制度</text>
        <path d="M260 152 v13" stroke="#2563eb"></path>

        <rect x="185" y="165" width="150" height="32" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
        <text x="260" y="185" font-size="11" text-anchor="middle" fill="currentColor">生成处理建议</text>
        <path d="M260 197 v13" stroke="#2563eb"></path>

        <rect x="185" y="210" width="150" height="32" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
        <text x="260" y="230" font-size="11" text-anchor="middle" fill="currentColor">人工审核回复</text>
        <path d="M260 242 v13" stroke="#2563eb"></path>

        <rect x="185" y="255" width="150" height="32" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
        <text x="260" y="275" font-size="11" text-anchor="middle" fill="currentColor">提交处理结果</text>

    <text x="80" y="320" font-size="16" font-weight="bold" text-anchor="middle" fill="#64748b">15分钟</text>
    <text x="260" y="320" font-size="16" font-weight="bold" text-anchor="middle" fill="#059669">6分钟</text>
  </svg><div class="d-caption">图4：假设性业务改造案例，处理时间需要通过实际试点验证。</div></div>
```

### 6.3 Agent 的职责边界

| 操作 | Agent权限 |
|---|---|
| 理解客户问题 | 允许 |
| 查询授权范围内的订单 | 允许 |
| 检索售后制度 | 允许 |
| 生成处理建议 | 允许 |
| 撰写客服回复草稿 | 允许 |
| 修改订单金额 | 禁止 |
| 自主执行退款 | 禁止 |
| 自行修改企业制度 | 禁止 |
| 最终批准高风险操作 | 交给授权人员 |

这里的目标不是完全替代客服，而是减少客服在信息检索和内容整理上的重复劳动。

### 6.4 ROI 测算

假设以下业务参数：

| 指标 | 假设值 |
|---|---|
| 每月工单数量 | 10,000张 |
| Agent适用比例 | 70% |
| 员工实际使用率 | 80% |
| Agent辅助成功率 | 90% |
| 人工处理时间 | 15分钟 |
| Agent辅助成功后的人工时间 | 6分钟 |
| 人工综合小时成本 | 60元 |
| 收益兑现率 | 60% |
| 单次Agent尝试成本 | 0.5元 |
| 每月固定运营成本 | 5,000元 |
| 初始开发投入 | 100,000元 |

为简化计算，假设失败任务回到原有人工流程，不产生额外人工时间；实际项目还应计入失败后的返工损失。

计算过程如下：

实际每月尝试使用 Agent 的工单数：

$$
10000\times70\%\times80\%=5600
$$

成功辅助的工单数：

$$
5600\times90\%=5040
$$

每月节省人工时间：

$$
5040\times(15-6)\div60=756小时
$$

每月兑现收益：

$$
756\times60\times60\%=27216元
$$

每月运营成本：

$$
5600\times0.5+5000=7800元
$$

每月净收益：

$$
27216-7800=19416元
$$

投资回收期：

$$
100000\div19416\approx5.15个月
$$

第一年 ROI：

$$
\frac{326592-193600}{193600}
\approx68.69\%
$$

这些都是假设参数下的测算结果，不是实际企业运营数据。

## 七、交互式 Agent ROI 计算器

你可以修改下面的参数，模拟不同业务规模、模型成本和成功率对项目经济性的影响。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">企业 Agent 投资回报模拟器</div><div class="d-caption">单位：人民币。假设业务量稳定，不考虑折现、税费和失败额外返工成本。</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
        <div class="d-box" style="">
          <span class="d-label">每月任务量</span>
          <input class="d-field d-input" type="number" data-sid="c1" value="10000" placeholder=""/>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box" style="">
          <span class="d-label">初始投入（元）</span>
          <input class="d-field d-input" type="number" data-sid="c2" value="100000" placeholder=""/>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box" style="">
          <span class="d-label">原人工耗时（分钟）</span>
          <input class="d-field d-input" type="number" data-sid="c3" value="15" placeholder=""/>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box" style="">
          <span class="d-label">辅助后耗时（分钟）</span>
          <input class="d-field d-input" type="number" data-sid="c4" value="6" placeholder=""/>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box" style="">
          <span class="d-label">人工小时成本（元）</span>
          <input class="d-field d-input" type="number" data-sid="c5" value="60" placeholder=""/>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box" style="">
          <span class="d-label">单次尝试成本（元）</span>
          <input class="d-field d-input" type="number" data-sid="c6" value="0.5" placeholder=""/>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box" style="">
          <span class="d-label">月固定成本（元）</span>
          <input class="d-field d-input" type="number" data-sid="c7" value="5000" placeholder=""/>
        </div>
      </div></div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">Agent适用比例</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>70%</strong></p></div><div class="d-slider-wrap" data-slider="c8"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c8">70</span></div><input type="range" class="d-slider-input" min="0" max="100" step="5" value="70" style="--fill:70.00%" data-sid="c8" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">实际使用率</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>80%</strong></p></div><div class="d-slider-wrap" data-slider="c9"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c9">80</span></div><input type="range" class="d-slider-input" min="0" max="100" step="5" value="80" style="--fill:80.00%" data-sid="c9" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">任务成功率</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>90%</strong></p></div><div class="d-slider-wrap" data-slider="c10"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c10">90</span></div><input type="range" class="d-slider-input" min="0" max="100" step="5" value="90" style="--fill:90.00%" data-sid="c10" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">收益兑现率</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>60%</strong></p></div><div class="d-slider-wrap" data-slider="c11"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c11">60</span></div><input type="range" class="d-slider-input" min="0" max="100" step="5" value="60" style="--fill:60.00%" data-sid="c11" aria-label="滑块"/></div></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-caption">每月兑现收益</div>
      <div class="d-title" style="font-size:1.28em">¥27,216</div>
    </div><div class="d-grid-item">
      <div class="d-caption">每月运营成本</div>
      <div class="d-title" style="font-size:1.28em">¥7,800</div>
    </div><div class="d-grid-item">
      <div class="d-caption">每月净收益</div>
      <div class="d-title" style="font-size:1.28em">¥19,416</div>
    </div><div class="d-grid-item">
      <div class="d-caption">第一年ROI</div>
      <div class="d-title" style="font-size:1.28em">68.7%</div>
    </div><div class="d-grid-item">
      <div class="d-caption">投资回收期</div>
      <div class="d-title" style="font-size:1.14em">5.2个月</div>
    </div><div class="d-grid-item">
      <div class="d-caption">每月节省人工时间</div>
      <div class="d-title" style="font-size:1.14em">756.0 小时</div>
    </div></div><hr class="d-divider"/><p class="d-p"><strong>累计净现金价值预测</strong></p><svg viewBox="0 0 340 215" width="100%">

      <line x1="62" x2="325" y1="15" y2="15" stroke="currentColor" stroke-opacity=".09"></line>
      <text x="55" y="19" text-anchor="end" font-size="9" fill="currentColor">13.3万</text>

      <line x1="62" x2="325" y1="55" y2="55" stroke="currentColor" stroke-opacity=".09"></line>
      <text x="55" y="59" text-anchor="end" font-size="9" fill="currentColor">7.5万</text>

      <line x1="62" x2="325" y1="95" y2="95" stroke="currentColor" stroke-opacity=".09"></line>
      <text x="55" y="99" text-anchor="end" font-size="9" fill="currentColor">1.6万</text>

      <line x1="62" x2="325" y1="135" y2="135" stroke="currentColor" stroke-opacity=".09"></line>
      <text x="55" y="139" text-anchor="end" font-size="9" fill="currentColor">-4.2万</text>

      <line x1="62" x2="325" y1="175" y2="175" stroke="currentColor" stroke-opacity=".09"></line>
      <text x="55" y="179" text-anchor="end" font-size="9" fill="currentColor">-10.0万</text>

    <line x1="62" x2="325" y1="106.32811427001785" y2="106.32811427001785" stroke="#94a3b8" stroke-dasharray="4 3"></line>
    <polyline points="62,175 83.91666666666667,161.66666666666666 105.83333333333334,148.33333333333334 127.75,135 149.66666666666669,121.66666666666667 171.58333333333331,108.33333333333333 193.5,95 215.41666666666666,81.66666666666667 237.33333333333334,68.33333333333334 259.25,55 281.16666666666663,41.66666666666667 303.08333333333337,28.333333333333336 325,15" fill="none" stroke="#059669" stroke-width="2.5"></polyline>

      <circle cx="62" cy="175" r="3" fill="#059669"></circle>
      <text x="62" y="194" font-size="10" text-anchor="middle" fill="currentColor">0月</text>

      <circle cx="127.75" cy="135" r="3" fill="#059669"></circle>
      <text x="127.75" y="194" font-size="10" text-anchor="middle" fill="currentColor">3月</text>

      <circle cx="193.5" cy="95" r="3" fill="#059669"></circle>
      <text x="193.5" y="194" font-size="10" text-anchor="middle" fill="currentColor">6月</text>

      <circle cx="259.25" cy="55" r="3" fill="#059669"></circle>
      <text x="259.25" y="194" font-size="10" text-anchor="middle" fill="currentColor">9月</text>

      <circle cx="325" cy="15" r="3" fill="#059669"></circle>
      <text x="325" y="194" font-size="10" text-anchor="middle" fill="currentColor">12月</text>

  </svg><div class="d-caption">累计价值＝累计兑现收益－累计运营成本－初始投入。只有兑现收益属于实际现金流时，才可直接视为现金流预测。</div><button class="d-btn d-btn-outline d-btn-block" type="button"  data-bsid="b12">恢复案例默认参数</button></div>
```

建议你重点观察收益兑现率、员工实际使用率和任务成功率这三个参数。

它们往往比单纯降低 Token 价格更值得业务负责人关注。

## 八、敏感性分析：不要只计算最理想的情况

企业在立项时，不应该只计算一份乐观的 ROI。

保持其他参数不变，仅改变收益兑现率：

```chart
{"chartType":"bar","xKey":"scenario","series":[{"dataKey":"benefit","label":"月兑现收益","valuePrefix":"¥"},{"dataKey":"cost","label":"月运营成本","valuePrefix":"¥"}],"data":[{"scenario":"悲观20%","benefit":9072,"cost":7800},{"scenario":"基准60%","benefit":27216,"cost":7800},{"scenario":"乐观90%","benefit":40824,"cost":7800}]}
```

| 情景 | 月净收益 | 回收期 | 首年ROI |
|---|---|---|---|
| 悲观：20% | ¥1,272 | 78.6个月 | -43.8% |
| 基准：60% | ¥19,416 | 5.2个月 | 68.7% |
| 乐观：90% | ¥33,024 | 3.0个月 | 153.0% |

这就是敏感性分析：观察关键参数变化后，项目结果是否仍然能够接受。

一个项目即使在乐观情况下非常赚钱，也可能在稍微偏离预期时变成亏损项目。

### 8.1 盈亏平衡点

以当前案例为例，如果希望第一年收回全部初始投入，那么每月需要兑现的收益至少为：

$$
7800+\frac{100000}{12}
=16133.33元
$$

理论人工时间价值为：

$$
756\times60=45360元
$$

因此第一年盈亏平衡所需的最低收益兑现率约为：

$$
16133.33\div45360=35.57\%
$$

这个数字可以成为 PoC 阶段重点验证的业务指标之一。

## 九、如何验证 Agent 真的创造了价值？

### 9.1 建立业务基线

Baseline（基线）是引入 Agent 之前的业务表现。

没有基线，就无法准确判断 Agent 带来的改善。

| 指标 | 改造前基线 | 试点目标 |
|---|---|---|
| 平均人工处理时间 | 15分钟 | 6分钟 |
| 工单正确处理率 | 95% | 不低于95% |
| 客户满意度 | 90% | 不低于90% |
| 单次Agent尝试成本 | 不适用 | 不高于0.5元 |
| 未授权业务操作 | 0次 | 0次 |
| 人工审核 | 原有流程 | 保留必要审核 |

不能只看处理速度。如果 Agent 让客服工作速度提升一倍，却导致投诉率显著增加，项目可能并没有创造净价值。

### 9.2 从 PoC 到正式上线

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 365" width="100%">

      <rect x="35" y="5" width="270" height="45" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="170" y="23" font-size="13" font-weight="bold" text-anchor="middle" fill="#64748b">业务调研</text>
      <text x="170" y="39" font-size="10" text-anchor="middle" fill="currentColor">确定痛点、成本、基线</text>
      <path d="M170 50 v15" stroke="#94a3b8"></path>

      <rect x="35" y="65" width="270" height="45" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="170" y="83" font-size="13" font-weight="bold" text-anchor="middle" fill="#2563eb">PoC 概念验证</text>
      <text x="170" y="99" font-size="10" text-anchor="middle" fill="currentColor">验证技术能力与基本可行性</text>
      <path d="M170 110 v15" stroke="#94a3b8"></path>

      <rect x="35" y="125" width="270" height="45" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".07"></rect>
      <text x="170" y="143" font-size="13" font-weight="bold" text-anchor="middle" fill="#7c3aed">Shadow Mode 影子运行</text>
      <text x="170" y="159" font-size="10" text-anchor="middle" fill="currentColor">生成结果但不执行真实操作</text>
      <path d="M170 170 v15" stroke="#94a3b8"></path>

      <rect x="35" y="185" width="270" height="45" rx="6" stroke="#0891b2" fill="#0891b2" fill-opacity=".07"></rect>
      <text x="170" y="203" font-size="13" font-weight="bold" text-anchor="middle" fill="#0891b2">小规模业务试点</text>
      <text x="170" y="219" font-size="10" text-anchor="middle" fill="currentColor">人工审核、对照实验</text>
      <path d="M170 230 v15" stroke="#94a3b8"></path>

      <rect x="35" y="245" width="270" height="45" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".07"></rect>
      <text x="170" y="263" font-size="13" font-weight="bold" text-anchor="middle" fill="#d97706">业务与安全验收</text>
      <text x="170" y="279" font-size="10" text-anchor="middle" fill="currentColor">收益、质量、风险、成本</text>
      <path d="M170 290 v15" stroke="#94a3b8"></path>

      <rect x="35" y="305" width="270" height="45" rx="6" stroke="#059669" fill="#059669" fill-opacity=".07"></rect>
      <text x="170" y="323" font-size="13" font-weight="bold" text-anchor="middle" fill="#059669">灰度上线</text>
      <text x="170" y="339" font-size="10" text-anchor="middle" fill="currentColor">逐步扩大流量并持续监控</text>

  </svg><div class="d-caption">图5：企业 Agent 从业务验证到正式上线的推荐路径。</div></div>
```

Shadow Mode 是一种很有价值的验证方式：真实业务仍然由原系统和人工处理，Agent 在旁路生成建议，但不直接影响真实业务。

通过比较 Agent 建议和人工实际处理结果，可以提前发现错误、知识缺失、权限问题和成本问题。

不过，影子运行本身并不能完整证明实际人工时间能够节省多少。时间收益仍需要通过真实的人机协作试点来验证。

NIST AI RMF 1.0 同样强调在部署前以及运行期间持续测试和衡量 AI 系统的风险与可信表现。

## 十、最小可运行实践：开发 Agent 项目 ROI 评估工具

今天不需要调用真实模型。ROI 计算属于确定性业务逻辑，应该使用普通程序实现，而不是交给 LLM 自行计算。

这也是本课需要建立的重要工程认知。

### 10.1 项目环境

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 外部模型 | 不需要 |
| 输入数据 | 模拟业务统计数据 |

项目目录：

```text
agent-roi/
├── roi.py
├── scenarios.json
└── test_roi.py
```

### 10.2 实现核心计算逻辑

创建 `roi.py`：

```python
import json
import math
import sys

from dataclasses import dataclass, replace

@dataclass(frozen=True)
class Scenario:
    monthly_volume: int = 10000
    eligible_rate: float = 0.7
    adoption_rate: float = 0.8
    success_rate: float = 0.9

    before_minutes: float = 15
    after_minutes: float = 6
    failure_extra_minutes: float = 0

    hourly_cost: float = 60
    realization_rate: float = 0.6

    attempt_cost: float = 0.5
    monthly_fixed_cost: float = 5000
    initial_cost: float = 100000

def evaluate(s: Scenario):
    for value in vars(s).values():
        if not math.isfinite(value) or value < 0:
            raise ValueError("Invalid numeric value")

    rates = [
        s.eligible_rate,
        s.adoption_rate,
        s.success_rate,
        s.realization_rate,
    ]

    if any(not 0 <= r <= 1 for r in rates):
        raise ValueError("Rates must be within [0, 1]")

    attempts = (
        s.monthly_volume
        * s.eligible_rate
        * s.adoption_rate
    )

    successes = attempts * s.success_rate
    failures = attempts - successes

    saved_hours = (
        successes
        * (s.before_minutes - s.after_minutes)
        - failures * s.failure_extra_minutes
    ) / 60

    theoretical_value = saved_hours * s.hourly_cost

    # 负收益不通过兑现率人为缩小
    benefit = (
        theoretical_value * s.realization_rate
        if theoretical_value >= 0
        else theoretical_value
    )

    monthly_cost = (
        attempts * s.attempt_cost
        + s.monthly_fixed_cost
    )

    monthly_net = benefit - monthly_cost

    annual_cost = (
        s.initial_cost + monthly_cost * 12
    )

    annual_benefit = benefit * 12

    annual_roi = (
        (annual_benefit - annual_cost)
        / annual_cost * 100
        if annual_cost > 0
        else None
    )

    payback = (
        s.initial_cost / monthly_net
        if monthly_net > 0
        else None
    )

    return {
        "monthly_attempts": attempts,
        "monthly_successes": successes,
        "saved_hours": saved_hours,
        "monthly_benefit": benefit,
        "monthly_cost": monthly_cost,
        "monthly_net": monthly_net,
        "annual_roi_percent": annual_roi,
        "payback_months": payback,
    }

def sensitivity(s: Scenario):
    return {
        name: evaluate(
            replace(s, realization_rate=rate)
        )
        for name, rate in [
            ("pessimistic", 0.2),
            ("baseline", s.realization_rate),
            ("optimistic", 0.9),
        ]
    }

if __name__ == "__main__":
    path = sys.argv[1]

    with open(path, encoding="utf-8") as f:
        config = json.load(f)

    scenario = Scenario(**config)

    print(json.dumps(
        sensitivity(scenario),
        ensure_ascii=False,
        indent=2,
        allow_nan=False
    ))
```

代码中额外加入了 `failure_extra_minutes`，用于衡量 Agent 处理失败之后产生的额外人工返工成本。

例如，Agent 错误分析了一张工单，客服不仅需要重新处理，还需要额外花费3分钟检查错误，那么这3分钟也必须计入项目成本。

### 10.3 创建业务配置

创建 `scenarios.json`：

```json
{
  "monthly_volume": 10000,
  "eligible_rate": 0.7,
  "adoption_rate": 0.8,
  "success_rate": 0.9,
  "before_minutes": 15,
  "after_minutes": 6,
  "failure_extra_minutes": 0,
  "hourly_cost": 60,
  "realization_rate": 0.6,
  "attempt_cost": 0.5,
  "monthly_fixed_cost": 5000,
  "initial_cost": 100000
}
```

启动程序：

```bash
python3 roi.py scenarios.json
```

基准情景的预期输出如下，浮点数显示可能存在微小差异：

```json
{
  "monthly_attempts": 5600,
  "monthly_successes": 5040,
  "saved_hours": 756,
  "monthly_benefit": 27216,
  "monthly_cost": 7800,
  "monthly_net": 19416,
  "annual_roi_percent": 68.69,
  "payback_months": 5.15
}
```

程序实际会同时输出悲观、基准和乐观三组结果。

### 10.4 编写自动化测试

创建 `test_roi.py`：

```python
import unittest

from dataclasses import replace
from roi import Scenario, evaluate

class ROITest(unittest.TestCase):

    def test_baseline(self):
        result = evaluate(Scenario())

        self.assertAlmostEqual(
            result["saved_hours"], 756
        )

        self.assertAlmostEqual(
            result["monthly_net"], 19416
        )

        self.assertAlmostEqual(
            result["annual_roi_percent"],
            68.694214876,
            places=5
        )

    def test_zero_adoption(self):
        result = evaluate(
            replace(Scenario(), adoption_rate=0)
        )

        self.assertEqual(
            result["monthly_benefit"], 0
        )

        self.assertEqual(
            result["monthly_net"], -5000
        )

        self.assertIsNone(
            result["payback_months"]
        )

    def test_failed_attempts_cost_money(self):
        result = evaluate(
            replace(Scenario(), success_rate=0)
        )

        self.assertAlmostEqual(
            result["monthly_cost"], 7800
        )

    def test_rework_reduces_value(self):
        baseline = evaluate(Scenario())

        result = evaluate(
            replace(
                Scenario(),
                failure_extra_minutes=3
            )
        )

        self.assertLess(
            result["monthly_net"],
            baseline["monthly_net"]
        )

    def test_invalid_rate(self):
        with self.assertRaises(ValueError):
            evaluate(
                replace(
                    Scenario(),
                    success_rate=1.5
                )
            )

if __name__ == "__main__":
    unittest.main()
```

运行测试：

```bash
python3 -m unittest -v
```

预期五项测试全部通过。本次未实际执行上述源码，因此不能将预期结果标记为已经通过测试。

## 十一、毕业项目选题

接下来6节课，我们将围绕一个完整企业 Agent 项目展开。

以下四个场景都可以作为毕业项目候选。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🖥️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>企业IT运维工单Agent</strong></p><span style="font-size:.86em;">查询监控、检索故障知识库、分析原因、生成处理方案。</span><div class="d-caption">RAG + Tool Calling + 审批 · 难度：较高</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🎧</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>企业客服工单Agent</strong></p><span style="font-size:.86em;">理解客户诉求、查询订单、检索售后政策、生成回复建议。</span><div class="d-caption">RAG + 业务API + 人工审核 · 难度：中等</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">📊</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>企业运营分析Agent</strong></p><span style="font-size:.86em;">查询经营数据、分析异常、生成运营报告。</span><div class="d-caption">SQL + 数据工具 + Agent · 难度：较高</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">📖</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>企业内部知识助手</strong></p><span style="font-size:.86em;">检索制度、回答员工问题、提供可追溯的知识来源。</span><div class="d-caption">RAG + RBAC + 引用溯源 · 难度：中等</div></div></div></div>
```

考虑到你已经具备软件开发经验，我建议优先选择**企业 IT 运维工单 Agent**。

这个场景能够覆盖过去11周学习的大部分核心技术，同时能够通过 Mock 企业接口构建完整实践环境，不需要一开始就接入真实企业生产系统。

它的毕业项目架构可以设计为：

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 345" width="100%">
    <rect x="90" y="5" width="160" height="35" rx="5" fill="#64748b" fill-opacity=".1" stroke="#64748b"></rect>
    <text x="170" y="27" font-size="12" text-anchor="middle" fill="currentColor">企业IT工单</text>
    <path d="M170 40 V55" stroke="#94a3b8"></path>
    <rect x="65" y="55" width="210" height="45" rx="5" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
    <text x="170" y="74" font-size="13" font-weight="bold" text-anchor="middle" fill="#2563eb">Agent API + RBAC</text>
    <text x="170" y="90" font-size="10" text-anchor="middle" fill="currentColor">身份认证与任务管理</text>
    <path d="M170 100 V115" stroke="#94a3b8"></path>
    <rect x="65" y="115" width="210" height="45" rx="5" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
    <text x="170" y="134" font-size="13" font-weight="bold" text-anchor="middle" fill="#7c3aed">Agent Runtime</text>
    <text x="170" y="150" font-size="10" text-anchor="middle" fill="currentColor">规划、推理、工具选择</text>
    <path d="M170 160 V175 H55 V190 M170 175 V190 M170 175 H285 V190" fill="none" stroke="#94a3b8"></path>

      <rect x="5" y="190" width="100" height="45" rx="5" fill="#059669" fill-opacity=".07" stroke="#059669"></rect>
      <text x="55" y="208" font-size="11" text-anchor="middle" fill="currentColor">故障知识库</text>
      <text x="55" y="224" font-size="10" text-anchor="middle" fill="currentColor">RAG检索</text>
      <path d="M55 235 V250 H170 V265" stroke="#94a3b8" fill="none"></path>

      <rect x="120" y="190" width="100" height="45" rx="5" fill="#059669" fill-opacity=".07" stroke="#059669"></rect>
      <text x="170" y="208" font-size="11" text-anchor="middle" fill="currentColor">监控工具</text>
      <text x="170" y="224" font-size="10" text-anchor="middle" fill="currentColor">只读指标查询</text>
      <path d="M170 235 V250 H170 V265" stroke="#94a3b8" fill="none"></path>

      <rect x="235" y="190" width="100" height="45" rx="5" fill="#059669" fill-opacity=".07" stroke="#059669"></rect>
      <text x="285" y="208" font-size="11" text-anchor="middle" fill="currentColor">工单系统</text>
      <text x="285" y="224" font-size="10" text-anchor="middle" fill="currentColor">只读历史记录</text>
      <path d="M285 235 V250 H170 V265" stroke="#94a3b8" fill="none"></path>

    <rect x="65" y="265" width="210" height="40" rx="5" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
    <text x="170" y="282" font-size="12" font-weight="bold" text-anchor="middle" fill="#d97706">故障分析报告 + 人工审核</text>
    <text x="170" y="297" font-size="10" text-anchor="middle" fill="currentColor">不自主修改生产环境</text>
    <rect x="5" y="320" width="330" height="22" rx="4" fill="#64748b" fill-opacity=".08"></rect>
    <text x="170" y="335" font-size="10" text-anchor="middle" fill="currentColor">日志 · 评测 · 计费 · 监控 · 审计</text>
  </svg><div class="d-caption">图6：建议的毕业项目架构，尚未正式确定选题。</div></div>
```

## 十二、今日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">毕业项目立项作业</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/7</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#059669;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：完成业务选题**

      <div class="d-caption">选择一个真实或模拟的企业业务，明确当前人工流程。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：建立业务基线**

      <div class="d-caption">记录任务量、人工耗时、人工成本、错误率等至少5项指标。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行ROI评估工具**

      <div class="d-caption">完成源码并运行全部5项单元测试。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：完成敏感性分析**

      <div class="d-caption">分别计算悲观、基准和乐观情景。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：定义Agent权限边界**

      <div class="d-caption">明确允许操作、禁止操作以及需要人工审批的操作。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：计算盈亏平衡点**

      <div class="d-caption">计算最低使用率、成功率或收益兑现率。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c7" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：设计业务验证实验**

      <div class="d-caption">设计对照组、实验组、评估周期及验收指标。</div>
    </span></label></div>
```

### 作业验收标准

| 验收项目 | 通过条件 |
|---|---|
| 业务问题 | 能够用具体业务指标描述 |
| 技术选型 | 能解释为什么需要Agent，而不是普通自动化 |
| 成本测算 | 包含一次性成本、固定成本和可变成本 |
| 收益测算 | 区分理论时间节省与实际兑现收益 |
| 风险控制 | 存在明确的权限边界与风险门禁 |
| 实践代码 | 5项单元测试通过 |
| 投资分析 | 至少包含三种情景和投资回收期 |

当前作业尚未提交，不标记为已完成。

## 十三、课后自测

提交自测

## 十四、参考资料

本次于2026年12月16日检索了 NIST 官方资料，主要参考其关于业务场景、风险容忍度和持续衡量的相关内容。

| 资料 | 发布日期 |
|---|---|
| [NIST AI RMF 1.0](https://doi.org/10.6028/NIST.AI.100-1) | 2023-01-26 |
| [NIST Generative AI Profile](https://doi.org/10.6028/NIST.AI.600-1) | 2024-07-26 |
| [NIST AI RMF Measure Playbook](https://airc.nist.gov/airmf-resources/playbook/measure/) | 持续维护 |

本课的场景评分权重、ROI 示例参数及验收阈值均为教学设计，不是 NIST 规定的标准，也不是实际企业经营数据。

实践代码只使用 Python 标准库，不涉及需要核对最新版本的第三方模型 SDK。
