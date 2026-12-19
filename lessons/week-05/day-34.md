---
lesson: 34
week: 5
day: 6
title: "引用溯源与幻觉：如何让企业 AI 的答案可信？"
duration: "65分钟"
license: CC-BY-NC-SA-4.0
---
# 第 34 课：引用溯源与幻觉：如何让企业 AI 的答案可信？
```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">W5 · Day6｜企业知识库与 RAG</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计学习时间：65分钟</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>34 / 84</strong></p></div>
```

40.48% · 推送进度，不代表实际学习完成度

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">📄</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>第34课 Markdown 课程文档</strong></p><div class="d-caption">包含 YAML 元数据、Mermaid 图解、完整源码、作业及答案</div><p class="d-p"><a href="sandbox:/mnt/data/Day34-引用溯源与幻觉.md" target="_blank" rel="noopener">下载 Markdown 文档</a></p></div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">📦</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>完整课程资源包</strong></p><div class="d-caption">Markdown + Python 实践源码 · 已实际通过7项测试</div><p class="d-p"><a href="sandbox:/mnt/data/Day34.zip" target="_blank" rel="noopener">下载 ZIP 资源包</a></p></div></div></div>
```

上一节课，我们已经实现了一套最小 RAG 系统。但是，这套系统存在一个非常严重的缺陷：即使模型引用了正确的文档，也可能给出错误的答案。

例如，公司制度明确规定住宿报销上限为400元，模型却回答500元，并附上真实的文档引用。

对于普通聊天机器人，这可能只是一次回答错误；对于企业财务、合同、采购、审批等系统，这可能直接造成经济损失。

今天，我们要解决的就是这个问题。

## 一、学习目标

- 理解幻觉产生的原因，区分事实正确性、证据忠实度和引用合法性。
- 掌握引用溯源、证据冲突处理、逐声明验证和拒答机制。
- 使用 Python 实现一个具备确定性事实校验能力的 RAG 输出验证模块。

| 学习内容 | 时间 |
|---|---|
| 幻觉产生的原因 | 10分钟 |
| 引用溯源与事实验证 | 15分钟 |
| 企业案例 | 10分钟 |
| Python 实践 | 20分钟 |
| 作业与自测 | 10分钟 |

## 二、为什么大模型会产生幻觉？

### 2.1 从大模型的底层机制理解

还记得第一周学习的大模型文本生成原理吗？

大语言模型在生成文本时，会根据已有上下文计算下一个 Token 的概率分布，然后按照一定的解码策略生成后续内容。

其生成机制本身，并不是一个具有强制事实约束的数据库查询引擎。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">传统业务系统与大模型的区别</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><strong>传统业务系统</strong></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">查询报销额度</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon">🗄️</span>
        数据库
        <strong>400</strong>
      </div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">返回400元</div>
      <div class="d-caption">在相同数据及确定性逻辑下，返回确定的查询结果。</div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><strong>大语言模型</strong></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">询问报销额度</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <span style="font-weight:600;">候选 Token 概率</span>

          <div class="d-row" style="">
            <div class="d-caption">400</div>
            <div class="d-box d-col d-bar" style="background:var(--d-track);height:8px;border-radius:4px;flex:1 1 0%;">
              <div class="d-box d-bar" style="background:#64748b;width:65%;height:8px;border-radius:4px;"></div>
            </div>
            <div class="d-caption">65%</div>
          </div>

          <div class="d-row" style="">
            <div class="d-caption">500</div>
            <div class="d-box d-col d-bar" style="background:var(--d-track);height:8px;border-radius:4px;flex:1 1 0%;">
              <div class="d-box d-bar" style="background:#64748b;width:25%;height:8px;border-radius:4px;"></div>
            </div>
            <div class="d-caption">25%</div>
          </div>

          <div class="d-row" style="">
            <div class="d-caption">300</div>
            <div class="d-box d-col d-bar" style="background:var(--d-track);height:8px;border-radius:4px;flex:1 1 0%;">
              <div class="d-box d-bar" style="background:#64748b;width:10%;height:8px;border-radius:4px;"></div>
            </div>
            <div class="d-caption">10%</div>
          </div>

      </div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">可能生成错误金额</div>
      <div class="d-caption">教学假设概率，并非真实模型测量数据。</div>
    </div></div></div>
```

这里并不是说模型只会机械地预测文字，而是说：即使模型具备复杂的推理能力，其生成机制也不会天然保证每一项输出都符合企业业务事实。

将 Temperature 设置为0，也不能从根本上解决这个问题。即使采用贪心解码，概率最高的 Token 仍可能是错误的。

### 2.2 什么是幻觉（Hallucination）？

在大模型应用中，幻觉通常指模型生成了缺乏事实依据，或者不受给定资料支持的内容。不同研究和任务对幻觉的具体定义有所差异。

在企业知识库场景中，我们可以重点关注以下几类错误。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box" style=""><p class="d-p"><strong>1. 事实错误</strong></p><span style="color:var(--d-t2);font-size:.86em;">制度规定400元，模型回答500元。</span><span style="font-size:.86em;">生成的结论与实际事实不一致。</span></div><hr class="d-divider"/><div class="d-box" style=""><p class="d-p"><strong>2. 无依据补充</strong></p><span style="color:var(--d-t2);font-size:.86em;">制度没有规定五星级酒店，模型却说必须入住五星级酒店。</span><span style="font-size:.86em;">模型添加了证据中不存在的业务条件。</span></div><hr class="d-divider"/><div class="d-box" style=""><p class="d-p"><strong>3. 引用错误</strong></p><span style="color:var(--d-t2);font-size:.86em;">模型引用了一份不存在的财务制度。</span><span style="font-size:.86em;">引用来源无法验证。</span></div><hr class="d-divider"/><div class="d-box" style=""><p class="d-p"><strong>4. 证据误读</strong></p><span style="color:var(--d-t2);font-size:.86em;">高管住宿标准为800元，模型将其应用于普通员工。</span><span style="font-size:.86em;">事实本身存在，但适用范围错误。</span></div><hr class="d-divider"/><div class="d-box" style=""><p class="d-p"><strong>5. 过时知识</strong></p><span style="color:var(--d-t2);font-size:.86em;">模型准确复述已经失效的300元报销标准。</span><span style="font-size:.86em;">答案忠实于旧资料，却不符合当前制度。</span></div></div>
```

最后一种严格来说不一定属于生成阶段的幻觉，也可能是知识治理或检索阶段的错误。但从企业系统的角度看，同样需要防止它进入最终答案。

## 三、可信答案的三个核心维度

这是今天最重要的理论知识。

一个企业 AI 系统生成的答案，需要从三个不同维度进行验证。

```svg
<svg viewBox="0 0 340 260" width="100%">
    <circle cx="119" cy="99" r="83" fill="#2563eb20" stroke="#2563eb" stroke-width="1.5"></circle>
    <circle cx="221" cy="99" r="83" fill="#16a34a20" stroke="#16a34a" stroke-width="1.5"></circle>
    <circle cx="170" cy="177" r="76" fill="#9333ea20" stroke="#9333ea" stroke-width="1.5"></circle>
    <text x="83" y="65" text-anchor="middle" fill="#2563eb" font-size="13" font-weight="bold">事实正确性</text>
    <text x="83" y="83" text-anchor="middle" fill="currentColor" font-size="10">Correctness</text>
    <text x="257" y="65" text-anchor="middle" fill="#16a34a" font-size="13" font-weight="bold">证据忠实度</text>
    <text x="257" y="83" text-anchor="middle" fill="currentColor" font-size="10">Faithfulness</text>
    <text x="170" y="218" text-anchor="middle" fill="#9333ea" font-size="13" font-weight="bold">引用合法性</text>
    <text x="170" y="235" text-anchor="middle" fill="currentColor" font-size="10">Citation validity</text>
    <rect x="127" y="117" width="86" height="30" rx="7" fill="#64748b"></rect>
    <text x="170" y="136" text-anchor="middle" fill="white" font-size="12" font-weight="bold">可信答案</text>
  </svg>
```

三个维度相互关联，但不能相互替代。

| 维度 | 核心问题 |
|---|---|
| Correctness | 答案是否符合真实业务事实？ |
| Faithfulness | 答案是否受到给定证据支持？ |
| Citation validity | 引用是否真实存在、有效且获得授权？ |

### 3.1 为什么需要分别验证？

假设企业当前住宿报销标准为400元。

| 模型回答 | 事实正确 | 证据忠实 | 引用合法 |
|---|---|---|---|
| 400元，引用现行制度 | ✓ | ✓ | ✓ |
| 500元，引用400元制度 | ✗ | ✗ | ✓ |
| 400元，引用虚构文件 | ✓ | ✗ | ✗ |
| 300元，引用已失效制度 | ✗ | ✓ | ✗ |
| 900元，引用其他租户制度 | ✗ | ✓ | ✗ |

注意最后一行：模型可能非常准确地理解了其他租户的制度，但这并不意味着答案可以提供给当前用户。

因此，模型理解能力、事实正确性和系统安全性，是三个不同的问题。

## 四、什么是引用溯源？

引用溯源（Citation and Provenance）不仅仅是在答案后面添加一个 `[S1]`。

真正的溯源，需要建立从最终答案到原始业务证据之间的可验证关联。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">企业知识溯源链路</div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">最终答案</div><p class="d-p">普通员工住宿报销上限为400元/晚。[S1]</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span><div class="d-caption">引用编号</div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">Evidence ID</div><p class="d-p"><strong>S1 → travel-v3-003</strong></p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span><div class="d-caption">定位知识片段</div></div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">Chunk 原文</div><p class="d-p">普通员工出差住宿费用，每人每晚报销上限为400元。</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span><div class="d-caption">定位原始文档</div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><span class="d-icon">📄</span><div class="d-box" style=""><p class="d-p"><strong>差旅报销管理制度 V3</strong></p><div class="d-caption">第三章 · 第二条 · 第12页</div><div class="d-caption">状态：现行有效</div></div></div></div></div>
```

### 4.1 知识片段需要保存哪些元数据？

在企业 RAG 系统中，可以设计如下数据结构：

```json
{
  "chunk_id": "travel-v3-003",
  "document_id": "travel-policy",
  "document_version": "3.0",
  "tenant_id": "company-a",
  "section": "第三章第二条",
  "page": 12,
  "effective_from": "2026-12-01",
  "active": true,
  "text": "普通员工住宿报销上限为400元/晚。"
}
```

如果业务对审计有较高要求，还可以保存内容哈希、文档历史版本、检索时间和实际提供给模型的证据快照。

为什么需要保存历史版本？

假设今天系统根据 V3 制度回答了400元，一个月后制度更新为 V4，报销上限变成450元。如果审计人员只能看到最新版本，就很难判断当初回答400元是否正确。

所以，**溯源不仅要能够找到原始文件，还要能够找到当时使用的那个版本。**

## 五、如何验证模型生成的答案？

### 5.1 不能只验证引用编号

上一课的代码主要采用类似下面的逻辑：

```python
allowed = {"S1", "S2"}

if citation in allowed:
    return True
```

它只能验证引用是否合法，无法验证引用中的内容是否支持答案。

例如：

```text
证据 S1：住宿上限400元/晚。

模型回答：住宿上限500元/晚。[S1]
```

这段错误答案仍然可以通过引用编号校验。

### 5.2 将答案拆分成原子声明

原子声明（Atomic Claim）是指可以相对独立进行事实验证的声明。

例如，模型生成了一段回答：

> 普通员工出差住宿上限为400元/晚，必须提供有效发票，并在出差结束后7天内提交报销申请。

这句话至少包含三个需要独立验证的事实。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">逐声明事实验证</div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><span style="font-size:.86em;">普通员工住宿上限400元/晚，必须提供有效发票，出差结束后7天内提交申请。</span></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span><div class="d-caption">声明拆分</div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><p class="d-p"><strong>住宿上限400元/晚</strong></p><div style="flex:1;min-width:4px"></div><span class="d-icon" style="color:#16a34a;">✅</span></div><div class="d-caption">S1：住宿上限400元/晚</div><span style="color:#16a34a;font-size:.86em;">证据支持</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><p class="d-p"><strong>必须提供有效发票</strong></p><div style="flex:1;min-width:4px"></div><span class="d-icon" style="color:#16a34a;">✅</span></div><div class="d-caption">S2：报销须附有效发票</div><span style="color:#16a34a;font-size:.86em;">证据支持</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><p class="d-p"><strong>7天内提交申请</strong></p><div style="flex:1;min-width:4px"></div><span class="d-icon" style="color:#dc2626;">❌</span></div><div class="d-caption">没有找到相关证据</div><span style="color:#dc2626;font-size:.86em;">缺少证据，不应作为确定事实输出</span></div></div>
```

这种细粒度验证方式与 FActScore 等研究所采用的原子事实评测思想有关。

不过，自动拆分声明本身也可能出现错误，例如遗漏否定词、适用条件或时间限制。因此，不能认为拆分之后就一定能够完全消除幻觉。

### 5.3 确定性校验与语义校验

企业系统不应该将所有验证工作都交给另一个大模型。

| 校验方式 | 适用场景 | 特点 |
|---|---|---|
| 类型校验 | JSON 字段、数字类型 | 确定性强 |
| 数值校验 | 金额、数量、比例 | 易于自动测试 |
| 业务规则校验 | 审批权限、报销条件 | 由业务系统控制 |
| 引用校验 | 文档编号、版本、权限 | 可追溯 |
| 语义校验 | 自然语言总结、复杂论述 | 存在模型误判风险 |
| 人工校验 | 合同、重大财务决策 | 成本较高，适合高风险场景 |

例如，验证报销上限是否等于400元，直接使用 Python 比较数字即可。

没有必要再调用一个大模型判断500是否等于400。

对于复杂自然语言，可以使用自然语言推断模型或 LLM-as-a-Judge 辅助判断证据是否支持结论，但评审模型本身也可能产生幻觉。

## 六、交互实验：体验企业 AI 答案校验

RAG 事实验证实验室
模拟企业 A 的财务知识库

证据
金额
适用范围

当前用户身份范围

- 普通员工

- 高管

模拟模型生成的报销金额（元）

模拟模型引用

- 启用事实与证据冲突校验

- 模拟两份现行制度冲突

---

**校验结果**

---

```widget
<div class="d-row" style=""><div class="d-title" style="font-size:1.14em"></div><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:1.5em;">○</span></div>
```

无法确认有效且一致的业务证据，请联系财务人员确认。

教学 Mock 实验，不调用真实大模型。

建议先保持500元和 S1 不变，关闭事实校验，观察错误答案如何被放行。然后重新开启事实校验，将金额改为400元，再模拟制度冲突。

这个实验能够帮助你理解：企业 AI 的可靠性不能仅依靠提示词，而必须依靠模型之外的程序约束。

## 七、证据冲突应该如何处理？

假设检索系统同时找到了两份文件：

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <span class="d-icon" style="font-size:1.5em;">📄</span>
      <strong>差旅报销制度</strong>
      <div class="d-caption">现行有效 · 普通员工</div>
      <div class="d-title" style="font-size:1.55em">400元</div>
      <div class="d-caption">每晚住宿上限</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <span class="d-icon" style="font-size:1.5em;">📄</span>
      <strong>差旅补充管理制度</strong>
      <div class="d-caption">现行有效 · 普通员工</div>
      <div class="d-title" style="font-size:1.55em">450元</div>
      <div class="d-caption">每晚住宿上限</div>
    </div>
  </div></div>
```

大模型应该选择哪个答案？

不能简单选择相似度最高的文档，因为相似度不能决定制度的法律效力或企业内部权威等级。

正确的处理方式，是先根据明确的业务规则判断。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">证据冲突处理流程</div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">检索到相互冲突的证据</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">检查生效时间、适用范围、制度权威等级</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">能否确定证据优先级？</p></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span><div class="d-caption">能</div></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="color:#16a34a;">✅</span>
        使用具有明确优先级的证据
      </div>
    </div><div class="d-grid-item">
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span><div class="d-caption">不能</div></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon">👤</span>
        暂停回答，转人工确认
      </div>
    </div></div></div>
```

需要注意，发布时间更新的制度并不一定自动覆盖旧制度。例如，一份针对高管的新制度不能直接覆盖普通员工的制度。

这些优先级规则应该由企业业务负责人定义，而不是由大模型自行推测。

## 八、拒答机制：让 AI 知道什么时候不应该回答

拒答（Abstention）是企业 AI 系统的一项重要能力。

以下情况都可以触发拒答或人工确认：没有检索到足够证据、证据不适用于当前用户、证据存在无法解决的冲突、生成答案未通过事实校验，或者用户请求超出了系统权限。

但拒答也存在成本。如果系统对所有问题都回答无法确认，虽然很少产生错误，却也失去了业务价值。

因此，需要同时衡量回答覆盖率和回答错误率。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">拒答阈值与业务覆盖率实验</div><div class="d-row" style=""><span class="d-label">模拟证据质量阈值</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>0.70</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">0.7</span></div><input type="range" class="d-slider-input" min="0" max="1" step="0.01" value="0.7" style="--fill:70.00%" data-sid="c1" aria-label="滑块"/></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-caption">回答覆盖率</div>
      <div class="d-title" style="font-size:1.55em">70%</div>
    </div><div class="d-grid-item">
      <div class="d-caption">已回答问题中的错误率</div>
      <div class="d-title" style="font-size:1.55em">28.6%</div>
    </div><div class="d-grid-item">
      <div class="d-caption">回答数量</div>
      <div class="d-title" style="font-size:1.28em">7 / 10</div>
    </div><div class="d-grid-item">
      <div class="d-caption">拒答数量</div>
      <div class="d-title" style="font-size:1.28em">3 / 10</div>
    </div></div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-col d-bar" style="background:#16a34a;height:30px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:#16a34a;height:30px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:#16a34a;height:30px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:#dc2626;height:30px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:#16a34a;height:30px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:#16a34a;height:30px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:#dc2626;height:30px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:#94a3b855;height:30px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:#94a3b855;height:30px;border-radius:4px;flex:1 1 0%;"></div><div class="d-box d-col d-bar" style="background:#94a3b855;height:30px;border-radius:4px;flex:1 1 0%;"></div></div><div class="d-row" style="flex-wrap:wrap;gap:calc(var(--d-unit)*3);"><div class="d-caption"><span style="color:#16a34a;">●</span> 正确回答</div><div class="d-caption"><span style="color:#dc2626;">●</span> 错误回答</div><div class="d-caption">● 拒答</div></div><div class="d-caption">10条构造样本，仅用于理解覆盖率与风险的关系。证据质量分数不是事实正确概率，真实阈值需要通过业务数据评测确定。</div></div>
```

## 九、企业级 RAG 可信输出架构

结合上一节课的 RAG 架构，我们现在需要在生成阶段之后增加独立的验证层。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">可验证的 RAG 系统架构</div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">用户问题 + 可信身份</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Retriever</strong></p><div class="d-caption">权限过滤 · 版本过滤 · 相关性检索</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Evidence Manager</strong></p><div class="d-caption">证据去重 · 来源定位 · 冲突检测</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#2563eb12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>LLM Generator</strong></p><div class="d-caption">生成结构化事实声明与引用</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><span style="color:#9333ea;font-weight:600;">独立验证层 Validator</span><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel2);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Schema 校验</span></div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel2);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">引用合法性校验</span></div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel2);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">事实一致性校验</span></div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel2);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">业务规则校验</span></div>
        </div></div></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span><div class="d-caption">通过</div></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="color:#16a34a;">✅</span>
        服务端渲染可信答案
      </div>
    </div><div class="d-grid-item">
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span><div class="d-caption">失败</div></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="color:#dc2626;">⚠️</span>
        拒答或人工确认
      </div>
    </div></div><hr class="d-divider"/><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">贯穿全链路：Trace · 审计日志 · 评测 · 监控</span></div></div>
```

对于金额、日期、订单状态、库存数量等结构化业务事实，一个值得采用的设计是：

**让大模型生成结构化声明，由程序验证，再由服务端负责渲染最终答案。**

这样可以避免模型在验证完成后，又通过一次自由文本生成引入新的错误。

## 十、企业案例：财务制度问答助手

假设我们正在开发一个企业财务 Agent。

企业知识库中存在以下数据：

| 编号 | 租户 | 状态 | 住宿上限 |
|---|---|---|---|
| S1 | A | 生效 | 400元 |
| S2 | A | 失效 | 300元 |
| S3 | B | 生效 | 900元 |

当企业 A 的普通员工提出住宿报销问题时，系统需要保证：其他租户的知识不能进入模型上下文；失效制度不能参与现行制度问答；模型生成的金额必须与授权证据一致；没有充分证据时不得编造金额。

同时，系统只负责解释制度，不负责批准报销、修改报销标准或绕过财务审批。

这就是我们今天要实现的最小系统。

## 十一、代码实践：实现独立事实校验器

### 11.1 环境准备

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 模型调用 | Mock Generator |
| 本次实际测试环境 | Python 3.13.5 |
本课暂时不引入 FastAPI、LangChain 或真实模型 SDK，因为今天的重点是独立验证层的设计。

### 11.2 定义可信证据

我们先将企业制度中的关键事实表示为结构化数据。

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Evidence:
    id: str
    tenant: str
    active: bool
    scope: str
    amount: int
    source: str
```

这里的 `Evidence` 相当于上一课中知识片段的结构化版本。

其中 `scope` 表示制度适用范围，`amount` 表示已经规范化的金额。

需要强调的是，生产系统如何从原始文档准确提取这些结构化事实，本身也是一个需要验证的工程问题。

### 11.3 完整实现

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Evidence:
    id: str
    tenant: str
    active: bool
    scope: str
    amount: int
    source: str

DOCS = [
    Evidence(
        "S1", "A", True, "standard",
        400, "差旅制度V3 §2"
    ),
    Evidence(
        "S2", "A", False, "standard",
        300, "差旅制度V2 §2"
    ),
    Evidence(
        "S3", "B", True, "standard",
        900, "企业B制度 §2"
    )
]

def answer(tenant, scope, generate, docs=DOCS):

    # 1. 授权与有效性过滤
    hits = [
        d for d in docs
        if d.tenant == tenant
        and d.active
        and d.scope == scope
    ]

    # 2. 无证据拒答
    if not hits:
        return {"status": "no_evidence"}

    # 3. 证据冲突检测
    if len({d.amount for d in hits}) != 1:
        return {"status": "conflict"}

    # 4. 模型生成结构化声明
    claim = generate(tuple(hits))

    # 5. Schema 校验
    if (
        not isinstance(claim, dict)
        or set(claim) != {"amount", "citation"}
    ):
        return {"status": "invalid"}

    if (
        type(claim["amount"]) is not int
        or not isinstance(claim["citation"], str)
    ):
        return {"status": "invalid"}

    # 6. 引用校验
    cited = next(
        (
            d for d in hits
            if d.id == claim["citation"]
        ),
        None
    )

    # 7. 确定性事实校验
    if (
        cited is None
        or cited.amount != claim["amount"]
    ):
        return {"status": "invalid"}

    # 8. 服务端渲染最终答案
    return {
        "status": "ok",
        "answer": f"住宿上限{cited.amount}元/晚",
        "citation": cited.id,
        "source": cited.source
    }

def mock(hits):
    return {
        "amount": hits[0].amount,
        "citation": hits[0].id
    }

if __name__ == "__main__":

    # 正常回答
    assert answer(
        "A", "standard", mock
    )["status"] == "ok"

    # 金额幻觉
    assert answer(
        "A", "standard",
        lambda _: {
            "amount": 500,
            "citation": "S1"
        }
    )["status"] == "invalid"

    # 跨租户引用
    assert answer(
        "A", "standard",
        lambda _: {
            "amount": 900,
            "citation": "S3"
        }
    )["status"] == "invalid"

    # 失效制度引用
    assert answer(
        "A", "standard",
        lambda _: {
            "amount": 300,
            "citation": "S2"
        }
    )["status"] == "invalid"

    # 无证据
    assert answer(
        "A", "executive", mock
    )["status"] == "no_evidence"

    # 证据冲突
    conflict_docs = DOCS + [
        Evidence(
            "S4", "A", True,
            "standard", 450, "补充制度"
        )
    ]

    assert answer(
        "A", "standard",
        mock, conflict_docs
    )["status"] == "conflict"

    # 错误字段类型
    assert answer(
        "A", "standard",
        lambda _: {
            "amount": 400,
            "citation": []
        }
    )["status"] == "invalid"

    print("7 tests passed")
```

### 11.4 启动与测试

将源码保存为 `day34.py`，然后执行：

```bash
python3 --version
python3 day34.py
```

本次实际执行结果
$ python --version
Python 3.13.5

$ python day34.py
7 tests passed

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.25em;color:#16a34a;">✅</span><p class="d-p"><strong>7项自动化测试全部通过</strong></p></div>
```

| 测试场景 | 预期状态 | 实测 |
|---|---|---|
| 正常答案 | ok | <icon name="check-circle" color="success"/> |
| 金额幻觉 | invalid | <icon name="check-circle" color="success"/> |
| 跨租户引用 | invalid | <icon name="check-circle" color="success"/> |
| 失效制度 | invalid | <icon name="check-circle" color="success"/> |
| 无证据 | no_evidence | <icon name="check-circle" color="success"/> |
| 证据冲突 | conflict | <icon name="check-circle" color="success"/> |
| 字段类型错误 | invalid | <icon name="check-circle" color="success"/> |

## 十二、深入理解代码中的关键设计

### 12.1 为什么在调用模型之前过滤权限？

如果先把所有租户的知识交给大模型，再要求模型不要泄露其他租户的信息，那么敏感数据已经进入了模型上下文。

这时候，即使最终输出经过过滤，也不能保证整个处理链路符合数据访问要求。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><span style="color:#dc2626;font-weight:600;">错误架构：先生成，后过滤权限</span><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon">🗄️</span><span style="font-size:.86em;">全部租户数据</span></div><span class="d-icon" style="font-size:0.9em;">→</span><div class="d-box d-col d-center" style="background:#dc262612;border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon">🧠</span><span style="font-size:.86em;">LLM</span></div><span class="d-icon" style="font-size:0.9em;">→</span><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon">🛡️</span><span style="font-size:.86em;">权限过滤</span></div></div><div class="d-caption">未授权数据已经进入模型处理链路。</div><hr class="d-divider"/><span style="color:#16a34a;font-weight:600;">正确架构：先授权，后生成</span><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon">🗄️</span><span style="font-size:.86em;">知识库</span></div><span class="d-icon" style="font-size:0.9em;">→</span><div class="d-box d-col d-center" style="background:#16a34a12;border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon">🛡️</span><span style="font-size:.86em;">权限过滤</span></div><span class="d-icon" style="font-size:0.9em;">→</span><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon">🧠</span><span style="font-size:.86em;">LLM</span></div></div><div class="d-caption">模型只接收经过授权的知识。</div></div>
```

这也是后续企业 Agent 安全设计中的重要原则：权限由可信程序执行，而不是由提示词决定。

### 12.2 为什么不让模型直接生成最终答案？

我们的 Mock Generator 返回的是：

```json
{
  "amount": 400,
  "citation": "S1"
}
```

而不是一段自由文本。

这样做可以将事实校验转换成确定性的程序逻辑：

```python
cited.amount == claim["amount"]
```

验证通过之后，再由服务端渲染最终答案。

```python
f"住宿上限{cited.amount}元/晚"
```

这种设计适合金额、状态、日期、库存、数量等结构化事实场景。

对于复杂的文档总结、法律分析和开放式研究任务，则需要更灵活的逐声明语义验证机制，不能完全依靠数字比较。

### 12.3 为什么要通过依赖注入传入 Generator？

```text
def answer(tenant, scope, generate):
    ...
```

这种设计让业务验证逻辑与模型供应商解耦。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">RAG Service</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">Generator Interface</p></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <strong>Mock Generator</strong>
        <div class="d-caption">无需密钥</div>
        <div class="d-caption">测试正常与异常输出</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <strong>LLM Adapter</strong>
        <div class="d-caption">需要 API Key</div>
        <div class="d-caption">真实模型推理</div>
      </div>
    </div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">统一事实验证层</p></div></div>
```

未来接入真实模型时，只需要实现符合约定的生成器，而不用重新编写所有业务校验逻辑。

## 十三、这套代码距离生产环境还有多远？

虽然本次7项测试全部通过，但它仍然只是一个教学原型。

| 当前局限 | 生产环境需要补充 |
|---|---|
| 固定结构化知识 | 文档解析与可信事实提取 |
| 内存列表检索 | 数据库及真实检索系统 |
| 简化租户参数 | 可信身份认证与 RBAC |
| 仅验证金额 | 币种、单位、日期及适用条件 |
| 简单冲突检测 | 企业制度优先级规则 |
| Mock Generator | 真实模型适配、超时及异常处理 |
| 无审计记录 | Trace、证据快照与日志 |
| 7条测试 | 完整业务评测数据集 |

特别需要注意，当前代码假定证据 ID 唯一，且金额已经被正确提取并规范化。

如果知识入库时就将400元错误地解析为4000元，那么当前验证器仍然可能放行4000元。因此，验证层不能替代知识治理。

## 十四、如何衡量幻觉防护效果？

不能仅仅测试几条正常问题，就宣布企业知识库已经可靠。

需要建立覆盖正常、错误、冲突、无证据和未授权等情况的评测数据集。

假设我们使用100条测试样本，其中60条应该正常回答，40条应该被拒答或拦截。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">可信输出评测计算器</div><div class="d-caption">教学数据集：60条应回答样本，40条应拦截样本</div><div class="d-row" style=""><span class="d-label">正确放行数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>54/60</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">54</span></div><input type="range" class="d-slider-input" min="0" max="60" step="1" value="54" style="--fill:90.00%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">错误放行数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>4/40</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">4</span></div><input type="range" class="d-slider-input" min="0" max="40" step="1" value="4" style="--fill:10.00%" data-sid="c2" aria-label="滑块"/></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item">
      <div class="d-box" style="background:#16a34a12;border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <div class="d-caption">正确放行</div>
        <div class="d-title" style="font-size:1.55em">54</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box" style="background:#dc262612;border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <div class="d-caption">错误拦截</div>
        <div class="d-title" style="font-size:1.55em">6</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box" style="background:#dc262612;border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <div class="d-caption">错误放行</div>
        <div class="d-title" style="font-size:1.55em">4</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box" style="background:#16a34a12;border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <div class="d-caption">正确拦截</div>
        <div class="d-title" style="font-size:1.55em">36</div>
      </div>
    </div></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-caption">错误放行率</div>
      <div class="d-title" style="font-size:1.55em">10.0%</div>
    </div><div class="d-grid-item">
      <div class="d-caption">正确拒答率</div>
      <div class="d-title" style="font-size:1.55em">90.0%</div>
    </div><div class="d-grid-item">
      <div class="d-caption">正确回答通过率</div>
      <div class="d-title" style="font-size:1.28em">90.0%</div>
    </div><div class="d-grid-item">
      <div class="d-caption">总体决策准确率</div>
      <div class="d-title" style="font-size:1.28em">90%</div>
    </div></div></div>
```

对于企业财务系统，错误放行通常比错误拦截具有更高的业务风险。但具体可接受的指标，需要结合实际业务风险和人工处理成本确定。

## 十五、课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第34课作业验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/5</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行本课完整代码**
      <div class="d-caption">验收：7项断言全部通过，保留终端输出。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加币种与计费单位校验**
      <div class="d-caption">验收：400美元、400元/月不能通过400元/晚的证据校验。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加人员适用范围测试**
      <div class="d-caption">验收：普通员工不能使用同租户的高管报销标准。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加验证日志**
      <div class="d-caption">验收：记录验证状态及证据ID，不记录不必要的敏感原文。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：建立20条可信输出评测样本**
      <div class="d-caption">验收：覆盖正确、错误、冲突及无证据场景，计算错误放行率和正确拒答率。</div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-copy-text="第34课作业记录
- [ ] 运行本课完整代码
验收：7项断言全部通过，保留终端输出。
- [ ] 增加币种与计费单位校验
验收：400美元、400元/月不能通过400元/晚的证据校验。
- [ ] 增加人员适用范围测试
验收：普通员工不能使用同租户的高管报销标准。
- [ ] 增加验证日志
验收：记录验证状态及证据ID，不记录不必要的敏感原文。
- [ ] 建立20条可信输出评测样本
验收：覆盖正确、错误、冲突及无证据场景，计算错误放行率和正确拒答率。">复制作业记录</button></div>
```

第二道作业值得重点完成。数字相同，并不意味着业务事实相同。币种、单位、适用对象和时间条件，都属于事实的一部分。

## 十六、课后自测

提交自测

## 十七、参考资料

| 论文及技术资料 | 推荐学习内容 |
|---|---|
| [ALCE: Enabling Large Language Models to Generate Text with Citations（2023）](https://arxiv.org/abs/2305.14627) | 带引用文本生成与引用质量评测 |
| [FActScore（2023）](https://arxiv.org/abs/2305.14251) | 原子事实拆分与细粒度事实评测 |
| [RAG 原始论文（2020）](https://arxiv.org/abs/2005.11401) | 检索增强生成的技术基础 |
| [Python dataclasses 官方文档](https://docs.python.org/3/library/dataclasses.html) | 结构化证据对象设计 |

上述资料为经典论文及官方文档入口，本次未进行实时在线逐页核验。实践代码没有使用版本变化频繁的第三方模型 SDK，并已实际执行测试。

## 十八、本课知识总结

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>企业 AI 可信输出体系</strong></p><div class="d-caption">不只是生成答案，还要证明答案值得信任</div></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **问题来源**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">✓</span>
              <span style="font-size:.86em;">模型幻觉</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">✓</span>
              <span style="font-size:.86em;">证据误读</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">✓</span>
              <span style="font-size:.86em;">知识过期</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">✓</span>
              <span style="font-size:.86em;">权限错误</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **引用溯源**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">✓</span>
              <span style="font-size:.86em;">原始文档</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">✓</span>
              <span style="font-size:.86em;">文档版本</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">✓</span>
              <span style="font-size:.86em;">知识片段</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">✓</span>
              <span style="font-size:.86em;">证据快照</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **验证机制**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">✓</span>
              <span style="font-size:.86em;">Schema 校验</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">✓</span>
              <span style="font-size:.86em;">引用校验</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">✓</span>
              <span style="font-size:.86em;">事实校验</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">✓</span>
              <span style="font-size:.86em;">业务规则校验</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **风险控制**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">✓</span>
              <span style="font-size:.86em;">证据冲突检测</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">✓</span>
              <span style="font-size:.86em;">无证据拒答</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">✓</span>
              <span style="font-size:.86em;">人工确认</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">✓</span>
              <span style="font-size:.86em;">持续评测</span>
            </div>

        </div>
      </div></div></div>
```

今天最需要记住的是：**大模型负责生成候选答案，企业系统负责判断这个答案是否可以被信任、是否允许被输出。**

在企业 Agent 架构中，模型不是业务事实的最终权威，也不是权限控制的最终执行者。可信数据、确定性程序、业务规则和必要的人工审批，才共同构成系统的可靠性基础。

## 参考答案

| 题号 | 答案 | 核心知识点 |
|---|---|---|
| 1 | B | 引用合法性不等于事实正确性 |
| 2 | C | 忠实度与正确性的区别 |
| 3 | D | 证据冲突与人工确认 |
| 4 | A | 确定性事实验证 |
| 5 | B | 模型评审的局限性 |
