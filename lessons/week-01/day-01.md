---
lesson: 1
week: 1
day: 1
title: "认识 AI、机器学习、深度学习与生成式 AI"
license: CC-BY-NC-SA-4.0
---
# 第 01 课：认识 AI、机器学习、深度学习与生成式 AI
```widget
<div class="d-row" style="align-items:center;"><span class="d-badge">W1 · Day 1</span><div class="d-caption">基础理论篇 · 2026.12.10</div></div>
```

```widget
<div class="d-row" style="align-items:center;justify-content:between;"><div class="d-caption">总课程进度</div><span style="color:var(--d-t2);font-size:.86em;">1 / 84</span></div>
```

```widget
<div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">学习时间</div>
      <strong>60 分钟</strong>
    </div><div class="d-grid-item">
      <div class="d-caption">课程难度</div>
      <strong>入门</strong>
    </div><div class="d-grid-item">
      <div class="d-caption">API 费用</div>
      <strong>0 元</strong>
    </div></div>
```

今天我们先不学习任何 Agent 框架，也不急着调用大模型 API。作为一名软件开发者，你首先需要理解 AI 系统和传统软件系统在设计思想上的区别。

否则，即使能够借助框架快速搭建一个 Agent，也很难判断它的能力边界，更难解决企业实际落地过程中遇到的问题。

## 一、学习目标

完成本节课后，你应该能够：

- 理解 AI、机器学习、深度学习、生成式 AI、LLM 之间的关系。
- 理解传统编程与机器学习在解决问题上的本质区别。
- 初步理解大模型与 Agent 的区别，以及它们在企业软件系统中的位置。

---

## 二、理论知识

### 2.1 什么是人工智能（AI）？

AI（Artificial Intelligence）是一类让计算机具备某些类似人类智能能力的技术，包括感知、学习、推理、决策、规划和内容生成。

AI 并不是某一个具体的软件框架，也不是某一种算法，而是一个广泛的技术领域。

```svg
<svg viewBox="0 0 340 340" width="100%">
    <rect x="5" y="5" width="330" height="330" rx="14" fill="#64748b" fill-opacity=".09" stroke="#64748b"></rect>
    <text x="20" y="29" font-size="15" font-weight="bold" fill="currentColor">人工智能 AI</text>
    <text x="20" y="49" font-size="10" fill="currentColor">规则系统、搜索、规划等</text>
    <rect x="25" y="65" width="290" height="252" rx="12" fill="#3b82f6" fill-opacity=".10" stroke="#3b82f6"></rect>
    <text x="40" y="87" font-size="14" font-weight="bold" fill="#3b82f6">机器学习 ML</text>
    <text x="40" y="105" font-size="10" fill="currentColor">决策树、线性回归等</text>
    <rect x="45" y="119" width="250" height="180" rx="10" fill="#8b5cf6" fill-opacity=".11" stroke="#8b5cf6"></rect>
    <text x="60" y="141" font-size="14" font-weight="bold" fill="#8b5cf6">深度学习 DL</text>
    <text x="60" y="159" font-size="10" fill="currentColor">多层神经网络</text>
    <rect x="65" y="173" width="210" height="108" rx="9" fill="#0d9488" fill-opacity=".13" stroke="#0d9488"></rect>
    <text x="80" y="194" font-size="13" font-weight="bold" fill="#0d9488">现代生成式 AI</text>
    <rect x="82" y="209" width="90" height="55" rx="6" fill="#0d9488" fill-opacity=".16" stroke="#0d9488"></rect>
    <text x="127" y="232" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">LLM</text>
    <text x="127" y="249" font-size="10" text-anchor="middle" fill="currentColor">大语言模型</text>
    <rect x="181" y="209" width="80" height="55" rx="6" fill="#0d9488" fill-opacity=".06" stroke="#0d9488"></rect>
    <text x="221" y="232" font-size="11" text-anchor="middle" fill="currentColor">其他模型</text>
    <text x="221" y="249" font-size="10" text-anchor="middle" fill="currentColor">图像、音频等</text>
  </svg>
```

主流现代 AI 技术关系简化图。生成式 AI 并不严格局限于深度学习，部分早期生成模型也使用其他方法。

| 概念 | 英文简称 | 主要作用 |
|---|---|---|
| 人工智能 | AI | 实现智能行为 |
| 机器学习 | ML | 从数据中学习规律 |
| 深度学习 | DL | 利用多层神经网络学习复杂规律 |
| 生成式人工智能 | GenAI | 生成文本、图片、音频等内容 |
| 大语言模型 | LLM | 建模语言及生成、处理文本等内容 |
| 智能体 | Agent | 围绕目标进行决策与行动 |

注意：Agent 没有放在上面的包含关系图中，因为 Agent 是一种智能系统形态，不是某一种模型训练技术。

### 2.2 传统编程与机器学习的区别

假设公司需要开发一个垃圾邮件识别系统。

作为传统软件开发者，你可能会编写以下代码：

```python
def is_spam(email):
    keywords = ["免费领取", "中奖", "点击链接"]
    return any(word in email for word in keywords)
```

这个系统的判断规则是由程序员明确编写的。如果垃圾邮件换一种表达方式，程序员可能就需要重新修改规则。

机器学习则采用另一种思路：提供大量已经标注为正常邮件或垃圾邮件的样本，通过训练算法学习其中的规律。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>传统编程</strong></p><svg viewBox="0 0 320 142" width="100%">
    <rect x="8" y="4" width="140" height="34" rx="6" fill="#64748b" fill-opacity=".12" stroke="#64748b"></rect>
    <rect x="172" y="4" width="140" height="34" rx="6" fill="#64748b" fill-opacity=".12" stroke="#64748b"></rect>
    <text x="78" y="25" font-size="12" fill="currentColor" text-anchor="middle">输入数据</text>
    <text x="242" y="25" font-size="12" fill="currentColor" text-anchor="middle">人工编写规则</text>
    <path d="M78 38 V48 H160 V59 M242 38 V48 H160" stroke="#64748b" fill="none"></path>
    <path d="M155 54 L160 60 L165 54" fill="none" stroke="#64748b"></path>
    <rect x="90" y="60" width="140" height="30" rx="6" fill="#64748b" fill-opacity=".12" stroke="#64748b"></rect>
    <text x="160" y="79" font-size="12" fill="currentColor" text-anchor="middle">程序执行</text>
    <path d="M160 90 V104 M155 99 L160 105 L165 99" stroke="#64748b" fill="none"></path>
    <rect x="90" y="106" width="140" height="30" rx="6" fill="#64748b" fill-opacity=".12" stroke="#64748b"></rect>
    <text x="160" y="125" font-size="12" fill="currentColor" text-anchor="middle">输出结果</text>
  </svg><hr class="d-divider"/><p class="d-p"><strong>机器学习：训练阶段</strong></p><svg viewBox="0 0 320 142" width="100%">
    <rect x="8" y="4" width="140" height="34" rx="6" fill="#3b82f6" fill-opacity=".10" stroke="#3b82f6"></rect>
    <rect x="172" y="4" width="140" height="34" rx="6" fill="#3b82f6" fill-opacity=".10" stroke="#3b82f6"></rect>
    <text x="78" y="25" font-size="12" fill="currentColor" text-anchor="middle">训练数据</text>
    <text x="242" y="25" font-size="12" fill="currentColor" text-anchor="middle">已知正确标签</text>
    <path d="M78 38 V48 H160 V59 M242 38 V48 H160" stroke="#3b82f6" fill="none"></path>
    <path d="M155 54 L160 60 L165 54" fill="none" stroke="#3b82f6"></path>
    <rect x="90" y="60" width="140" height="30" rx="6" fill="#3b82f6" fill-opacity=".10" stroke="#3b82f6"></rect>
    <text x="160" y="79" font-size="12" fill="currentColor" text-anchor="middle">训练算法</text>
    <path d="M160 90 V104 M155 99 L160 105 L165 99" stroke="#3b82f6" fill="none"></path>
    <rect x="90" y="106" width="140" height="30" rx="6" fill="#3b82f6" fill-opacity=".16" stroke="#3b82f6"></rect>
    <text x="160" y="125" font-size="12" fill="currentColor" text-anchor="middle">训练好的模型</text>
  </svg><p class="d-p"><strong>机器学习：推理阶段</strong></p><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">新数据</span></div><span class="d-icon" style="color:var(--d-t2);">→</span><div class="d-box d-theme-dark d-col d-center" style="background:#3b82f6;border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">模型</span></div><span class="d-icon" style="color:var(--d-t2);">→</span><div class="d-box d-border d-col d-center" style="border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">预测结果</span></div></div></div>
```

上图采用的是监督学习的例子。机器学习还有无监督学习、强化学习等其他方式。

这里需要记住两个重要概念：

**Training（训练）：** 通过数据调整模型参数，使模型学会某种规律。

**Inference（推理）：** 使用已经训练好的模型处理新数据，得到预测或生成结果。

未来你开发 Agent 时，调用大模型 API 通常属于推理阶段，而不是训练阶段。

### 2.3 什么是深度学习？

深度学习是机器学习的一个分支，主要使用具有多层结构的神经网络。

神经网络可以通过多层计算，对输入数据进行逐步变换，从而学习复杂的特征。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 2);"><svg viewBox="0 0 340 220" width="100%">

      <line x1="35" y1="65" x2="125" y2="43" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="35" y1="65" x2="125" y2="87" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="35" y1="65" x2="125" y2="131" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="35" y1="65" x2="125" y2="175" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="35" y1="110" x2="125" y2="43" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="35" y1="110" x2="125" y2="87" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="35" y1="110" x2="125" y2="131" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="35" y1="110" x2="125" y2="175" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="35" y1="155" x2="125" y2="43" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="35" y1="155" x2="125" y2="87" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="35" y1="155" x2="125" y2="131" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="35" y1="155" x2="125" y2="175" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="125" y1="43" x2="215" y2="43" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="125" y1="43" x2="215" y2="87" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="125" y1="43" x2="215" y2="131" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="125" y1="43" x2="215" y2="175" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="125" y1="87" x2="215" y2="43" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="125" y1="87" x2="215" y2="87" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="125" y1="87" x2="215" y2="131" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="125" y1="87" x2="215" y2="175" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="125" y1="131" x2="215" y2="43" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="125" y1="131" x2="215" y2="87" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="125" y1="131" x2="215" y2="131" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="125" y1="131" x2="215" y2="175" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="125" y1="175" x2="215" y2="43" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="125" y1="175" x2="215" y2="87" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="125" y1="175" x2="215" y2="131" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="125" y1="175" x2="215" y2="175" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="215" y1="43" x2="305" y2="82" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="215" y1="43" x2="305" y2="137" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="215" y1="87" x2="305" y2="82" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="215" y1="87" x2="305" y2="137" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="215" y1="131" x2="305" y2="82" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="215" y1="131" x2="305" y2="137" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="215" y1="175" x2="305" y2="82" stroke="#94a3b8" stroke-opacity=".45"></line>

      <line x1="215" y1="175" x2="305" y2="137" stroke="#94a3b8" stroke-opacity=".45"></line>

      <circle cx="35" cy="65" r="12" fill="#3b82f6" stroke="#2563eb"></circle>

      <circle cx="35" cy="110" r="12" fill="#3b82f6" stroke="#2563eb"></circle>

      <circle cx="35" cy="155" r="12" fill="#3b82f6" stroke="#2563eb"></circle>

      <circle cx="125" cy="43" r="12" fill="#8b5cf6" stroke="#7c3aed"></circle>
      <circle cx="215" cy="43" r="12" fill="#8b5cf6" stroke="#7c3aed"></circle>

      <circle cx="125" cy="87" r="12" fill="#8b5cf6" stroke="#7c3aed"></circle>
      <circle cx="215" cy="87" r="12" fill="#8b5cf6" stroke="#7c3aed"></circle>

      <circle cx="125" cy="131" r="12" fill="#8b5cf6" stroke="#7c3aed"></circle>
      <circle cx="215" cy="131" r="12" fill="#8b5cf6" stroke="#7c3aed"></circle>

      <circle cx="125" cy="175" r="12" fill="#8b5cf6" stroke="#7c3aed"></circle>
      <circle cx="215" cy="175" r="12" fill="#8b5cf6" stroke="#7c3aed"></circle>

      <circle cx="305" cy="82" r="12" fill="#0d9488" stroke="#0f766e"></circle>

      <circle cx="305" cy="137" r="12" fill="#0d9488" stroke="#0f766e"></circle>

    <text x="35" y="204" text-anchor="middle" font-size="12" fill="currentColor">输入层</text>
    <text x="125" y="204" text-anchor="middle" font-size="12" fill="currentColor">隐藏层 1</text>
    <text x="215" y="204" text-anchor="middle" font-size="12" fill="currentColor">隐藏层 2</text>
    <text x="305" y="204" text-anchor="middle" font-size="12" fill="currentColor">输出层</text>
  </svg><div class="d-caption">简化的多层神经网络示意图。真实大语言模型的结构比这个复杂得多。</div></div>
```

以图片识别为例，神经网络可能逐步学习边缘、纹理、局部形状和物体相关特征，最终判断图片中的内容。

目前主流的大语言模型通常基于 Transformer 或其变体架构，这也是深度学习的重要应用。

现阶段不需要你掌握反向传播、矩阵运算或者模型训练的全部数学细节。我们的学习重点是 Agent 应用开发与企业工程落地。

### 2.4 什么是生成式 AI？

传统的判别式模型主要解决分类、识别等问题，而生成式 AI 可以根据输入生成新的内容。

| 任务 | 典型输出 | 类型 |
|---|---|---|
| 判断邮件是否为垃圾邮件 | 是 / 否 | 分类 |
| 预测下个月销售额 | 预测数值 | 回归 |
| 根据描述生成一封邮件 | 邮件正文 | 生成 |
| 根据需求生成代码 | 程序源码 | 生成 |
| 根据文字生成图片 | 图片 | 生成 |

大语言模型（LLM）就是现代生成式 AI 的重要组成部分。它能够完成问答、翻译、摘要、代码生成以及各种语言相关任务。

但生成能力并不等于事实正确性，也不等于执行能力。

**大模型可以生成一条 SQL 语句，却不意味着它已经连接数据库并执行了这条 SQL。**

这个区别对于理解 Agent 非常重要。

---

## 三、从 LLM 到 AI Agent

假设你向一个 AI 系统提出要求：

> 帮我查询公司本月销售额，分析同比下降的原因，并生成一份经营分析报告。

单纯的大模型如果没有公司数据，无法可靠地完成这个任务。

一个具备相关工具和权限的 Agent，则可以尝试通过多步骤执行完成任务。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">普通 LLM 应用</div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">用户输入问题</p></div><div class="d-box d-center" style="text-align:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">LLM 生成回答</p></div><div class="d-box d-center" style="text-align:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">返回文本</p></div><hr class="d-divider"/><div class="d-title" style="font-size:1.14em">具备工具的 AI Agent</div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">用户提出业务目标</p></div><div class="d-box d-center" style="text-align:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><svg viewBox="0 0 320 205" width="100%">
    <rect x="65" y="5" width="190" height="42" rx="8" fill="#3b82f6" fill-opacity=".13" stroke="#3b82f6"></rect>
    <text x="160" y="22" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">LLM 决策</text>
    <text x="160" y="37" text-anchor="middle" font-size="10" fill="currentColor">决定下一步操作</text>
    <path d="M160 47 V64 M155 59 L160 65 L165 59" stroke="#64748b" fill="none"></path>
    <rect x="65" y="65" width="190" height="42" rx="8" fill="#8b5cf6" fill-opacity=".12" stroke="#8b5cf6"></rect>
    <text x="160" y="82" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">权限检查与工具执行</text>
    <text x="160" y="97" text-anchor="middle" font-size="10" fill="currentColor">查询 SQL / API / 知识库</text>
    <path d="M160 107 V124 M155 119 L160 125 L165 119" stroke="#64748b" fill="none"></path>
    <rect x="65" y="125" width="190" height="35" rx="8" fill="#0d9488" fill-opacity=".12" stroke="#0d9488"></rect>
    <text x="160" y="147" text-anchor="middle" font-size="12" fill="currentColor">观察结果、判断任务进度</text>
    <path d="M255 142 H301 V26 H255 M261 21 L255 26 L261 31" fill="none" stroke="#3b82f6" stroke-width="1.5"></path>
    <text x="293" y="85" font-size="10" fill="#3b82f6" text-anchor="middle" transform="rotate(-90 293 85)">需要时继续执行</text>
    <path d="M160 160 V181 M155 176 L160 182 L165 176" stroke="#64748b" fill="none"></path>
    <text x="160" y="198" text-anchor="middle" font-size="11" fill="currentColor">完成 / 失败 / 请求人工协助</text>
  </svg><div class="d-box d-center" style="background:var(--d-panel2);border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">返回有数据依据的报告</p></div></div>
```

你可以先用一个简化的工程公式理解 Agent：

$$
\text{Agent}\approx\text{LLM}+\text{Tools}+\text{State}+\text{Control Loop}
$$

这不是严格的数学公式，也不是所有 Agent 的统一定义，而是我们后续开发 LLM Agent 时采用的基本心智模型。

| 组件 | 类比 | 实际作用 |
|---|---|---|
| LLM | 大脑 | 理解任务、生成决策 |
| Tools | 手和脚 | 与外部系统交互 |
| State | 工作记录 | 保存任务状态与上下文 |
| Memory | 记忆 | 保存和检索相关历史信息 |
| Control Loop | 行动机制 | 控制执行、反馈和终止 |
| Guardrails | 安全制度 | 限制权限和行为边界 |

从软件工程角度看，LLM 只是 Agent 系统中的一个组件，Agent 本身仍然需要大量传统软件工程能力。

---

## 四、企业实际案例：IT 智能工单助手

假设你所在的企业有一个 IT 服务中心，每天收到大量员工工单。

例如：

- 我的 VPN 连不上了。
- 办公电脑无法访问内部系统。
- 我需要申请数据库权限。
- 帮我查询昨天提交的工单进度。

同一个业务，可以有四种不同的实现方案。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;color:var(--d-t2);">💻</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>方案 A：传统规则系统</strong></p><p class="d-p">根据关键词匹配，将工单分配给不同部门。</p><div class="d-caption">优点：行为确定、成本低、容易测试。缺点：复杂语义处理能力有限。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;color:var(--d-t2);">🔗</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>方案 B：机器学习系统</strong></p><p class="d-p">利用历史工单训练分类模型，自动预测工单类型。</p><div class="d-caption">优点：能够学习数据中的规律。缺点：依赖训练数据，任务范围较固定。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;color:var(--d-t2);">💬</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>方案 C：LLM 应用</strong></p><p class="d-p">理解员工的自然语言，提取故障信息，生成解决建议。</p><div class="d-caption">优点：自然语言理解能力较强。缺点：没有工具时无法实际查询或处理工单。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;color:var(--d-t2);">🤖</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>方案 D：AI Agent</strong></p><p class="d-p">理解问题、查询内部知识库、检查工单状态、调用授权工具，必要时转交人工。</p><div class="d-caption">优点：能够处理多步骤任务。缺点：系统复杂度、安全风险和测试成本更高。</div></div></div></div>
```

在真实企业中，通常不是用方案 D 全面替代前三种方案，而是将它们组合起来。

例如，权限验证必须由确定性的代码执行，而不是由大模型决定某个员工是否拥有数据库权限。

**能用确定性代码可靠解决的问题，不必强行交给 AI。**

---

## 五、交互实验：理解模型的判断过程

下面是一个简化的工单分类模型实验。假设模型已经为每条工单计算了一个属于网络故障的分数，我们通过阈值决定是否将它分配给网络部门。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">工单分类模拟器</div><div class="d-caption">教学模拟数据，非真实模型推理结果</div><div class="d-row" style="align-items:center;justify-content:between;"><span style="font-size:.86em;font-weight:600;">分类阈值</span><div class="d-title" style="font-size:1.28em">0.50</div></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">0.5</span></div><input type="range" class="d-slider-input" min="0" max="1" step="0.01" value="0.5" style="--fill:50.00%" data-sid="c1" aria-label="滑块"/><div class="d-slider-marks"><span class="d-slider-mark" style="left:0%">0</span><span class="d-slider-mark" style="left:50%">0.5</span><span class="d-slider-mark" style="left:100%">1.0</span></div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="font-size:.86em;">VPN 无法连接</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.95</span><div class="d-box" style="width:72px;padding:0;margin:0;text-align:right;"><span style="color:#16a34a;font-size:.86em;">网络工单</span></div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;overflow:hidden;"><div class="d-box d-bar" style="background:#0d9488;width:95%;height:7px;border-radius:999px;"></div></div><div class="d-caption">真实类别：网络故障</div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="font-size:.86em;">Wi-Fi 经常掉线</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.91</span><div class="d-box" style="width:72px;padding:0;margin:0;text-align:right;"><span style="color:#16a34a;font-size:.86em;">网络工单</span></div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;overflow:hidden;"><div class="d-box d-bar" style="background:#0d9488;width:91%;height:7px;border-radius:999px;"></div></div><div class="d-caption">真实类别：网络故障</div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="font-size:.86em;">无法访问内部网站</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.78</span><div class="d-box" style="width:72px;padding:0;margin:0;text-align:right;"><span style="color:#16a34a;font-size:.86em;">网络工单</span></div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;overflow:hidden;"><div class="d-box d-bar" style="background:#0d9488;width:78%;height:7px;border-radius:999px;"></div></div><div class="d-caption">真实类别：网络故障</div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="font-size:.86em;">电脑显示连接异常</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.62</span><div class="d-box" style="width:72px;padding:0;margin:0;text-align:right;"><span style="color:#16a34a;font-size:.86em;">网络工单</span></div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;overflow:hidden;"><div class="d-box d-bar" style="background:#0d9488;width:62%;height:7px;border-radius:999px;"></div></div><div class="d-caption">真实类别：非网络故障 · 分类错误</div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="font-size:.86em;">远程桌面连接超时</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.48</span><div class="d-box" style="width:72px;padding:0;margin:0;text-align:right;"><span style="color:var(--d-t2);font-size:.86em;">其他工单</span></div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;overflow:hidden;"><div class="d-box d-bar" style="background:#94a3b8;width:48%;height:7px;border-radius:999px;"></div></div><div class="d-caption">真实类别：网络故障 · 分类错误</div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="font-size:.86em;">数据库权限申请</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.24</span><div class="d-box" style="width:72px;padding:0;margin:0;text-align:right;"><span style="color:var(--d-t2);font-size:.86em;">其他工单</span></div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;overflow:hidden;"><div class="d-box d-bar" style="background:#94a3b8;width:24%;height:7px;border-radius:999px;"></div></div><div class="d-caption">真实类别：非网络故障</div></div><div class="d-box" style=""><div class="d-row" style="align-items:center;"><span style="font-size:.86em;">打印机缺少驱动</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.12</span><div class="d-box" style="width:72px;padding:0;margin:0;text-align:right;"><span style="color:var(--d-t2);font-size:.86em;">其他工单</span></div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;overflow:hidden;"><div class="d-box d-bar" style="background:#94a3b8;width:12%;height:7px;border-radius:999px;"></div></div><div class="d-caption">真实类别：非网络故障</div></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">准确率</div>
      <div class="d-title" style="font-size:1.28em">71.4%</div>
    </div><div class="d-grid-item">
      <div class="d-caption">精确率</div>
      <div class="d-title" style="font-size:1.28em">75.0%</div>
    </div><div class="d-grid-item">
      <div class="d-caption">召回率</div>
      <div class="d-title" style="font-size:1.28em">75.0%</div>
    </div></div><button class="d-btn d-btn-outline d-btn-block" type="button"  data-bsid="b2">重置实验</button></div>
```

尝试将阈值分别调整到 0.3、0.5 和 0.8，观察分类结果。

你会发现，阈值越高，模型越倾向于谨慎地将工单判定为网络故障，但也可能漏掉真正的网络故障。

这说明 AI 系统并不是简单的对与错，还需要结合业务需求选择判断标准。

在第 10 周，我们会系统学习如何评测模型和 Agent 的表现。

---

## 六、动手实践：编写你的第一个机器学习程序

今天不使用任何大模型，也不使用第三方机器学习框架。我们通过 Python 标准库实现一个简单的朴素贝叶斯文本分类器，亲自体验机器学习的训练和推理过程。

### 6.1 环境准备

使用 Python 3.11 或更高版本，不需要安装额外依赖，不需要 API Key，也不需要 GPU。

```bash
mkdir -p ai-agent-course/day01
cd ai-agent-course/day01

python3 --version
touch main.py
```

### 6.2 编写核心代码

将以下代码保存到 `main.py`。

```python
import math
from collections import Counter

# 1. 准备训练数据
TRAIN_DATA = [
    ("vpn 连接 失败", "network"),
    ("wifi 无法 连接", "network"),
    ("网络 访问 超时", "network"),
    ("vpn 网络 异常", "network"),
    ("账号 密码 忘记", "account"),
    ("账号 无法 登录", "account"),
    ("密码 需要 重置", "account"),
    ("账号 权限 申请", "account"),
]

# 2. 定义一个简单的分类模型
class NaiveBayes:
    def __init__(self):
        self.doc_counts = Counter()
        self.word_counts = {}
        self.vocab = set()
        self.total_docs = 0

    def fit(self, dataset):
        # 训练时重新初始化模型状态
        self.__init__()

        for text, label in dataset:
            words = text.lower().split()

            self.doc_counts[label] += 1
            self.total_docs += 1

            if label not in self.word_counts:
                self.word_counts[label] = Counter()

            self.word_counts[label].update(words)
            self.vocab.update(words)

    def predict(self, text):
        if not self.total_docs:
            raise ValueError("模型尚未训练")

        words = [
            word for word in text.lower().split()
            if word in self.vocab
        ]

        if not words:
            return "unknown"

        scores = {}

        for label, doc_count in self.doc_counts.items():
            score = math.log(
                doc_count / self.total_docs
            )

            counts = self.word_counts[label]
            total = sum(counts.values())

            for word in words:
                probability = (
                    (counts[word] + 1)
                    / (total + len(self.vocab))
                )
                score += math.log(probability)

            scores[label] = score

        return max(scores, key=scores.get)

# 3. 训练模型
model = NaiveBayes()
model.fit(TRAIN_DATA)

# 4. 使用新数据进行推理
test_cases = [
    ("vpn 无法 连接", "network"),
    ("账号 密码 重置", "account"),
    ("wifi 网络 超时", "network"),
    ("权限 申请", "account"),
    ("打印机 卡纸", "unknown"),
]

correct = 0

for text, expected in test_cases:
    result = model.predict(text)
    passed = result == expected
    correct += int(passed)

    print(
        f"{text} => {result} "
        f"[{'PASS' if passed else 'FAIL'}]"
    )

print(
    f"测试通过: {correct}/{len(test_cases)}"
)
```

### 6.3 运行程序

```bash
python3 main.py
```

预期输出：

```widget
<div class="d-box d-theme-dark" style="background:#111827;border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">⌨️</span><div class="d-caption">Terminal · 预期结果</div></div><span style="font-size:.86em;white-space:pre-wrap;word-break:break-word;display:block;font-family:"SF Mono",Menlo,Consolas,monospace;line-height:1.55;">vpn 无法 连接 =&gt; network [PASS]

账号 密码 重置 =&gt; account [PASS]

wifi 网络 超时 =&gt; network [PASS]

权限 申请 =&gt; account [PASS]

打印机 卡纸 =&gt; unknown [PASS]</span><hr class="d-divider"/><span style="color:#4ade80;font-size:.86em;font-weight:600;">测试通过: 5/5</span></div>
```

### 6.4 这段代码到底做了什么？

| 代码 | AI 概念 |
|---|---|
| `TRAIN_DATA` | 训练数据集 |
| `fit()` | 模型训练 |
| `word_counts` | 学习得到的词频统计 |
| `predict()` | 模型推理 |
| `test_cases` | 简单测试数据集 |
| `unknown` | 人工设计的未知输入处理策略 |

请注意，我们并没有编写 `if "vpn" in text` 这样的分类规则，而是让模型从带标签的训练数据中统计规律。

朴素贝叶斯模型通过类别先验概率和词语条件概率计算分类分数。代码使用对数避免多个小概率相乘导致数值过小，并使用加一平滑处理未在某个类别中出现的词语。

这个程序虽然简单，但已经具备了一个基础机器学习系统的训练、推理和测试流程。

**实践局限：** 这是教学用模型，不是大语言模型，也不是 Agent。中文文本使用人工空格分词，训练数据量很小，`unknown` 仅处理没有已知词语的情况，并不是可靠的未知类别检测机制。上述运行结果是根据代码推导的预期输出，本节没有实际执行验证。

---

## 七、今日课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;justify-content:between;"><p class="d-p"><strong>必做作业</strong></p><div class="d-caption">0 / 5 已完成</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **运行并理解基础分类器**

      <div class="d-caption">运行 main.py，确认 5 个测试用例均通过。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **扩展模型分类能力**

      <div class="d-caption">增加 hardware 硬件故障类别，至少补充 5 条带标签的训练样本。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **编写独立测试用例**

      <div class="d-caption">新增至少 6 条未直接出现在训练集中的测试数据，覆盖三个类别。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **分析模型失败的原因**

      <div class="d-caption">构造一个分类错误或语义模糊的工单，并记录实际结果及原因。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **绘制技术关系图**

      <div class="d-caption">解释 AI、ML、DL、LLM、Agent 的区别与联系。</div>
    </span></label><hr class="d-divider"/><p class="d-p"><strong>选做作业</strong></p><p class="d-p">将训练数据从 Python 代码中分离出来，保存为 JSON 文件，并实现从文件加载训练数据的功能。</p></div>
```

### 作业验收标准

| 验收项 | 通过标准 |
|---|---|
| 程序可运行 | 无异常退出 |
| 原始测试 | 5/5 通过 |
| 分类能力 | 支持 network、account、hardware |
| 新增测试 | 至少 6 条独立样本 |
| 问题分析 | 能解释至少一个失败案例 |
| 理论理解 | 能用自己的语言区分 LLM 与 Agent |

建议你建立一个独立的 Git 仓库来管理未来 84 天的学习代码，逐渐形成自己的 AI Agent 工程实践项目。

```text
ai-agent-course/
├── README.md
├── day01/
│   ├── main.py
│   ├── train_data.json
│   └── notes.md
├── day02/
├── day03/
└── ...
```

---

## 八、课后知识自测

先独立完成以下五道题，再查看参考答案。

提交答案并查看解析

---

## 九、今日知识总结

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 320 325" width="100%">

      <rect x="30" y="5" width="260" height="48" rx="8" fill="#64748b" fill-opacity=".10" stroke="#64748b"></rect>
      <text x="160" y="24" text-anchor="middle" font-size="13" font-weight="bold" fill="#64748b">AI 人工智能</text>
      <text x="160" y="41" text-anchor="middle" font-size="11" fill="currentColor">让机器具备智能行为</text>

      <rect x="30" y="70" width="260" height="48" rx="8" fill="#3b82f6" fill-opacity=".10" stroke="#3b82f6"></rect>
      <text x="160" y="89" text-anchor="middle" font-size="13" font-weight="bold" fill="#3b82f6">ML 机器学习</text>
      <text x="160" y="106" text-anchor="middle" font-size="11" fill="currentColor">从数据中学习规律</text>

      <rect x="30" y="135" width="260" height="48" rx="8" fill="#8b5cf6" fill-opacity=".10" stroke="#8b5cf6"></rect>
      <text x="160" y="154" text-anchor="middle" font-size="13" font-weight="bold" fill="#8b5cf6">DL 深度学习</text>
      <text x="160" y="171" text-anchor="middle" font-size="11" fill="currentColor">使用多层神经网络</text>

      <rect x="30" y="200" width="260" height="48" rx="8" fill="#0d9488" fill-opacity=".10" stroke="#0d9488"></rect>
      <text x="160" y="219" text-anchor="middle" font-size="13" font-weight="bold" fill="#0d9488">LLM 大语言模型</text>
      <text x="160" y="236" text-anchor="middle" font-size="11" fill="currentColor">理解与生成语言内容</text>

      <rect x="30" y="270" width="260" height="48" rx="8" fill="#d97706" fill-opacity=".10" stroke="#d97706"></rect>
      <text x="160" y="289" text-anchor="middle" font-size="13" font-weight="bold" fill="#d97706">AI Agent 智能体系统</text>
      <text x="160" y="306" text-anchor="middle" font-size="11" fill="currentColor">结合模型、工具、状态与控制逻辑</text>

      <path d="M160 53 V69 M155 64 L160 69 L165 64" stroke="#94a3b8" fill="none"></path>

      <path d="M160 118 V134 M155 129 L160 134 L165 129" stroke="#94a3b8" fill="none"></path>

      <path d="M160 183 V199 M155 194 L160 199 L165 194" stroke="#94a3b8" fill="none"></path>

      <path d="M160 248 V264 M155 259 L160 264 L165 259" stroke="#94a3b8" fill="none"></path>

  </svg><div class="d-caption">从基础 AI 技术到 LLM Agent 应用的学习路径，并非严格的技术包含关系。</div></div>
```

今天最重要的是建立以下认知：

**大模型不等于 Agent，Agent 也不等于企业 AI 系统。**

大模型提供语言理解、生成与一定的推理能力；Agent 将这些能力与外部工具、状态管理和执行机制结合起来；企业 AI 系统还需要权限、安全、数据治理、可观测性、评测以及部署运维体系。

这些就是未来 12 周我们要逐步掌握的知识。

---

```widget
<div class="d-box" style=""><div class="d-caption">下一课预告 · W1 Day 2</div><div class="d-title" style="font-size:1.28em">大语言模型到底是怎么生成文字的？</div><p class="d-p">下一节课将讲解语言模型、Next Token Prediction、概率分布、自回归生成、Temperature，以及为什么大模型会产生幻觉。我们还会使用 Python 实现一个简单的文本生成模型，亲自体验文字是如何逐步生成的。</p></div>
```

## 参考答案

1.B、2.C、3.D、4.B、5.C。
