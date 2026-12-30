---
lesson: 9
week: 2
day: 2
title: "Few-shot Prompting——大模型如何通过示例学习任务"
license: CC-BY-NC-SA-4.0
---
# 第 09 课：Few-shot Prompting——大模型如何通过示例学习任务

```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">W2 · Day 2 · Prompt 与工具调用</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>09 / 84 课</strong></p></div>
```

```widget
<div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
    <div class="d-caption">学习时间</div>
    <strong>65 分钟</strong>
  </div><div class="d-grid-item">
    <div class="d-caption">学习难度</div>
    <strong>基础进阶</strong>
  </div><div class="d-grid-item">
    <div class="d-caption">实践项目</div>
    <strong>工单分类评测</strong>
  </div></div>
```

上一课，我们通过角色、任务、上下文、约束、输入和输出六个组成部分，将一个模糊的业务需求转换成了结构化 Prompt。

但在实际开发中，你很快就会发现，有些业务规则很难通过自然语言描述清楚，却很容易通过几个例子表达出来。

今天我们就来研究这种能力，以及如何将它应用于企业 Agent 系统。

## 一、学习目标

- 理解 Zero-shot、One-shot、Few-shot 与 In-context Learning 的关系及底层原理。
- 掌握示例选择、示例顺序、边界样本设计和测试数据隔离的方法。
- 在 Day 08 工单助手的基础上，实现支持不同示例数量的 Prompt Builder，并建立对照评测程序。

---

## 二、从一个编程问题开始

假设公司有一套历史遗留的工单分类编码：

| 编码 | 业务含义 |
|---|---|
| A17 | 网络连接故障 |
| B29 | 账号权限故障 |
| C43 | 硬件设备故障 |
| D56 | 信息不足或其他问题 |

这些编码是公司内部定义的，并不属于大模型必然知道的通用知识。

现在，我们要求模型处理以下工单：

> 出差期间，员工无法通过 VPN 访问公司内网。

如果不给模型提供编码规则，它就没有可靠依据判断应该输出 A17。

但是，我们可以在 Prompt 中提供几个示例：

```text
输入：办公室无法连接无线网络
输出：A17

输入：员工忘记登录密码
输出：B29

输入：显示器无法正常开机
输出：C43

输入：电脑好像有点问题
输出：D56

输入：出差期间无法通过VPN访问公司内网
输出：
```

模型就可能根据前面的示例，推断出当前输入对应的编码。

这个过程中，我们没有重新训练模型，也没有修改模型参数。

这种通过在提示词中提供少量示例来引导模型完成任务的方法，就是 **Few-shot Prompting（少样本提示）**。

## 三、Zero-shot、One-shot 和 Few-shot

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box" style=""><p class="d-p"><strong>Zero-shot · 零样本</strong></p><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p">任务：判断工单故障类别。</p><p class="d-p">输入：VPN 无法连接。</p></div><div class="d-row" style="align-items:center;justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p">输出：network</p></div><div class="d-caption">只有任务指令，没有参考示例。</div></div><hr class="d-divider"/><div class="d-box" style=""><p class="d-p"><strong>One-shot · 单样本</strong></p><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p">任务：判断工单故障类别。</p><div class="d-box" style="background:#0d948815;border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">示例：Wi-Fi 断开 → network</p></div><p class="d-p">输入：VPN 无法连接。</p></div><div class="d-row" style="align-items:center;justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p">输出：network</p></div><div class="d-caption">提供一个参考示例。</div></div><hr class="d-divider"/><div class="d-box" style=""><p class="d-p"><strong>Few-shot · 少样本</strong></p><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p">任务：判断工单故障类别。</p><div class="d-box" style="background:#0d948815;border-radius:4px;padding:calc(var(--d-unit) * 2);"><p class="d-p">示例 1：Wi-Fi 断开 → network</p><p class="d-p">示例 2：忘记密码 → account</p><p class="d-p">示例 3：显示器黑屏 → hardware</p></div><p class="d-p">输入：VPN 无法连接。</p></div><div class="d-row" style="align-items:center;justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p">输出：network</p></div><div class="d-caption">提供多个参考示例，引导模型识别任务模式。</div></div></div>
```

| 对比维度 | Zero-shot | One-shot | Few-shot |
|---|---|---|---|
| 示例数量 | 0 | 1 | 少量多个 |
| 输入成本 | 较低 | 略高 | 通常较高 |
| 格式引导 | 依赖指令 | 有参考 | 多个参考 |
| 复杂业务边界 | 较难表达 | 部分表达 | 可覆盖多个边界 |
| 是否更新权重 | 否 | 否 | 否 |

这里讨论的是推理阶段的 Few-shot Prompting，不要将其与传统机器学习中可能涉及参数训练的 Few-shot Learning 完全等同。

---

## 四、底层原理：In-context Learning

### 4.1 什么是上下文学习？

In-context Learning，简称 ICL，即上下文学习，是指模型通过当前输入上下文中的信息和示例，表现出完成特定任务的能力，而不需要在本次推理中更新模型权重。

```svg
<svg viewBox="0 0 340 360" width="100%">
    <rect x="20" y="8" width="300" height="35" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
    <text x="170" y="30" text-anchor="middle" font-size="13" fill="currentColor">任务指令</text>

      <rect x="20" y="53" width="300" height="35" rx="6" fill="#0d9488" fill-opacity=".08" stroke="#0d9488"></rect>
      <text x="170" y="75" text-anchor="middle" font-size="12" fill="currentColor">示例 1：输入 A → 输出 A</text>

      <rect x="20" y="98" width="300" height="35" rx="6" fill="#0d9488" fill-opacity=".08" stroke="#0d9488"></rect>
      <text x="170" y="120" text-anchor="middle" font-size="12" fill="currentColor">示例 2：输入 B → 输出 B</text>

      <rect x="20" y="143" width="300" height="35" rx="6" fill="#0d9488" fill-opacity=".08" stroke="#0d9488"></rect>
      <text x="170" y="165" text-anchor="middle" font-size="12" fill="currentColor">当前输入：C → ？</text>

    <path d="M170 178 V205 l-4 -5 m4 5 l4 -5" stroke="#94a3b8" fill="none"></path>
    <rect x="20" y="205" width="300" height="72" rx="8" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
    <text x="170" y="226" text-anchor="middle" font-size="14" font-weight="bold" fill="currentColor">预训练 Transformer</text>
    <text x="170" y="246" text-anchor="middle" font-size="11" fill="currentColor">利用上下文计算隐藏状态</text>
    <text x="170" y="263" text-anchor="middle" font-size="11" fill="#7c3aed">模型权重保持不变</text>
    <path d="M170 277 V300 l-4 -5 m4 5 l4 -5" stroke="#94a3b8" fill="none"></path>
    <rect x="65" y="300" width="210" height="40" rx="7" fill="#0d9488" fill-opacity=".1" stroke="#0d9488"></rect>
    <text x="170" y="325" text-anchor="middle" font-size="13" fill="currentColor">生成符合任务模式的输出</text>
  </svg>
```

假设模型参数为 $\theta$，任务指令为 $I$，示例集合为 $D$，当前输入为 $x$。

Zero-shot 的生成过程可以简化表示为：

$$
P_\theta(y\mid I,x)
$$

Few-shot 的生成过程则为：

$$
P_\theta(y\mid I,D,x)
$$

两者的模型参数 $\theta$没有改变。

改变的是条件信息，从而影响模型计算出的输出概率分布。

### 4.2 示例是如何参与计算的？

回顾第二课的 Transformer 生成过程。

当示例进入模型后，大致经历以下步骤：

1. 示例文本被转换为 Token。
2. Token 被映射为向量表示。
3. Transformer 各层通过注意力机制和其他网络组件处理上下文。
4. 当前待生成位置的隐藏状态受到前面任务指令和示例的影响。
5. 模型根据隐藏状态计算后续 Token 的概率。

因此，示例并不是一个独立运行的训练程序，而是参与了模型的前向推理计算。

需要注意，目前不能将所有模型的 ICL 能力归结为某一种已经完全证实的内部学习机制。注意力机制提供了利用上下文的计算基础，但这不意味着我们已经完全解释了模型如何从示例中归纳任务。

### 4.3 示例到底提供了什么信息？

2022 年，Min 等人在论文《Rethinking the Role of Demonstrations》中研究了示例对于上下文学习的作用。

研究发现，在其测试的部分分类与多选任务中，示例提供的标签空间、输入分布和输出格式具有重要作用。某些实验中，随机替换示例标签并没有造成预期中的大幅性能下降。

这说明示例的价值并不只是提供正确答案，还包括告诉模型：

- 这是什么类型的任务。
- 输入通常是什么样的。
- 输出允许使用哪些类别。
- 结果应该采用什么格式。
- 输入与输出之间可能存在怎样的关系。

但不能据此得出“错误示例也没有关系”的结论。企业内部编码、复杂业务规则和特定映射任务仍然需要准确标注。

---

## 五、Few-shot 与微调有什么区别？

```svg
<svg viewBox="0 0 340 245" width="100%">
    <text x="83" y="17" text-anchor="middle" font-size="13" font-weight="bold" fill="#2563eb">Few-shot</text>
    <text x="257" y="17" text-anchor="middle" font-size="13" font-weight="bold" fill="#7c3aed">Fine-tuning</text>

        <rect x="8" y="30" width="150" height="36" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
        <text x="83" y="52" text-anchor="middle" font-size="11" fill="currentColor">少量示例</text>

          <path d="M83 66 v17 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

        <rect x="8" y="83" width="150" height="36" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
        <text x="83" y="105" text-anchor="middle" font-size="11" fill="currentColor">放入 Prompt</text>

          <path d="M83 119 v17 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

        <rect x="8" y="136" width="150" height="36" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
        <text x="83" y="158" text-anchor="middle" font-size="11" fill="currentColor">模型推理</text>

          <path d="M83 172 v17 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

        <rect x="8" y="189" width="150" height="36" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
        <text x="83" y="211" text-anchor="middle" font-size="11" fill="currentColor">权重不变</text>

        <rect x="182" y="30" width="150" height="36" rx="6" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
        <text x="257" y="52" text-anchor="middle" font-size="11" fill="currentColor">训练数据</text>

          <path d="M257 66 v17 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

        <rect x="182" y="83" width="150" height="36" rx="6" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
        <text x="257" y="105" text-anchor="middle" font-size="11" fill="currentColor">训练过程</text>

          <path d="M257 119 v17 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

        <rect x="182" y="136" width="150" height="36" rx="6" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
        <text x="257" y="158" text-anchor="middle" font-size="11" fill="currentColor">更新模型或适配器</text>

          <path d="M257 172 v17 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

        <rect x="182" y="189" width="150" height="36" rx="6" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
        <text x="257" y="211" text-anchor="middle" font-size="11" fill="currentColor">使用新参数推理</text>

  </svg>
```

| 维度 | Few-shot Prompting | Fine-tuning |
|---|---|---|
| 生效阶段 | 推理阶段 | 训练后 |
| 参数更新 | 不需要 | 需要 |
| 数据需求 | 少量示例 | 视任务而定，通常更多 |
| 修改业务规则 | 修改示例或指令 | 可能需要重新训练 |
| 持续生效 | 依赖上下文 | 保存在训练后的参数中 |
| 主要成本 | 推理输入成本 | 训练及推理成本 |

可以将 Few-shot 类比为调用函数时传入不同的配置和参考数据，而微调更像是改变函数内部的实现。

这个类比不是严格的数学等价关系，但对于有软件开发经验的学习者而言，有助于理解两者的工程区别。

---

## 六、企业案例：为什么有规则还需要示例？

继续使用上一课的 IT 工单助手。

公司规定：

| 优先级 | 定义 |
|---|---|
| high | 多人或整个部门业务中断 |
| medium | 单个员工正常工作受到影响 |
| low | 非紧急咨询或轻微影响 |

现在有四条工单：

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box" style=""><span style="font-weight:600;">我的VPN无法连接，暂时无法办公。</span><div class="d-row" style="align-items:center;"><span style="color:#d97706;font-weight:600;">medium</span><span style="color:var(--d-t2);font-size:.86em;">单个员工工作受到影响。</span></div></div><div class="d-box" style=""><span style="font-weight:600;">整个财务部门无法连接VPN。</span><div class="d-row" style="align-items:center;"><span style="color:#dc2626;font-weight:600;">high</span><span style="color:var(--d-t2);font-size:.86em;">部门级业务中断。</span></div></div><div class="d-box" style=""><span style="font-weight:600;">想咨询一下VPN客户端怎么下载。</span><div class="d-row" style="align-items:center;"><span style="color:#0d9488;font-weight:600;">low</span><span style="color:var(--d-t2);font-size:.86em;">普通咨询，没有发生业务中断。</span></div></div><div class="d-box" style=""><span style="font-weight:600;">VPN偶尔断开，但目前可以正常办公。</span><div class="d-row" style="align-items:center;"><span style="color:#0d9488;font-weight:600;">low</span><span style="color:var(--d-t2);font-size:.86em;">影响轻微，当前工作未中断。</span></div></div></div>
```

如果只给模型一个抽象的优先级定义，它可能将所有包含“VPN 故障”的工单都判断为 medium。

提供上述示例后，模型就有机会识别：

**故障类别和业务影响程度是两个独立的判断维度。**

这正是企业 Few-shot 设计的价值：不仅提供常见答案，更要展示业务决策边界。

当前组件只负责生成分类建议，不执行故障修复、不修改工单状态，也不直接触发企业审批。

---

## 七、如何设计高质量示例？

### 7.1 示例需要覆盖业务边界

如果你提供五条示例，而五条都是网络故障，那么即使示例数量增加，也不代表任务覆盖范围得到改善。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>覆盖不足</strong>

        <div class="d-box" style="background:#2563eb18;border-radius:4px;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">网络故障</span>
        </div>

        <div class="d-box" style="background:#2563eb18;border-radius:4px;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">网络故障</span>
        </div>

        <div class="d-box" style="background:#2563eb18;border-radius:4px;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">网络故障</span>
        </div>

        <div class="d-box" style="background:#2563eb18;border-radius:4px;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">网络故障</span>
        </div>

        <div class="d-box" style="background:#2563eb18;border-radius:4px;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">网络故障</span>
        </div>

      <div class="d-caption">数量多，但缺乏多样性。</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>覆盖多种边界</strong>

        <div class="d-box" style="background:#2563eb18;border-radius:4px;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">网络故障</span>
        </div>

        <div class="d-box" style="background:#7c3aed18;border-radius:4px;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">账号故障</span>
        </div>

        <div class="d-box" style="background:#0d948818;border-radius:4px;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">硬件故障</span>
        </div>

        <div class="d-box" style="background:#64748b18;border-radius:4px;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">信息不足</span>
        </div>

        <div class="d-box" style="background:#d9770618;border-radius:4px;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">规则冲突</span>
        </div>

      <div class="d-caption">覆盖类别与异常场景。</div>
    </div>
  </div></div>
```

### 7.2 示例顺序也可能影响结果

Lu 等人在 2022 年 ACL 论文中发现，即使示例内容完全相同，仅改变排列顺序，也可能使模型在某些分类任务中的表现产生明显差异。而某个模型表现较好的排列顺序，未必适用于另一个模型。

因此，不存在适用于所有模型的最佳示例顺序。

企业应用应当通过开发集选择示例及顺序，再使用独立测试集评估最终效果。

### 7.3 示例不能和测试数据混用

```svg
<svg viewBox="0 0 340 235" width="100%">
    <rect x="60" y="5" width="220" height="35" rx="6" fill="#64748b" fill-opacity=".1" stroke="#64748b"></rect>
    <text x="170" y="27" text-anchor="middle" font-size="13" fill="currentColor">已标注企业工单数据</text>
    <path d="M170 40 V58 H57 V77 M170 58 V77 M170 58 H283 V77" fill="none" stroke="#94a3b8"></path>

      <rect x="5" y="77" width="104" height="55" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="57" y="98" text-anchor="middle" font-size="13" fill="currentColor">示例池</text>
      <text x="57" y="116" text-anchor="middle" font-size="10" fill="currentColor">构建 Prompt</text>

      <rect x="118" y="77" width="104" height="55" rx="6" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
      <text x="170" y="98" text-anchor="middle" font-size="13" fill="currentColor">开发集</text>
      <text x="170" y="116" text-anchor="middle" font-size="10" fill="currentColor">优化示例</text>

      <rect x="231" y="77" width="104" height="55" rx="6" fill="#0d9488" fill-opacity=".08" stroke="#0d9488"></rect>
      <text x="283" y="98" text-anchor="middle" font-size="13" fill="currentColor">测试集</text>
      <text x="283" y="116" text-anchor="middle" font-size="10" fill="currentColor">最终验收</text>

    <path d="M57 132 V158 H170 V132 M170 158 V180 H283 V132" fill="none" stroke="#94a3b8" stroke-dasharray="4 4"></path>
    <rect x="15" y="190" width="310" height="36" rx="6" fill="#dc2626" fill-opacity=".06" stroke="#dc2626"></rect>
    <text x="170" y="212" text-anchor="middle" font-size="12" fill="#dc2626">禁止把最终测试样本放进示例池</text>
  </svg>
```

如果测试题已经出现在 Prompt 的示例中，那么模型答对测试题，并不能充分证明它具备处理新工单的能力。

这属于一种评测数据泄漏。

真实项目还需要防止语义近似的重复样本跨集合出现，而不只是检查字符串是否完全相同。

---

## 八、交互实验：构建 Few-shot Prompt

下面可以直观观察示例数量和排列顺序如何改变模型的输入。

```widget
<div class="d-box d-card" style=""><span class="d-label">示例数量</span><div class="d-seg" data-sid="c1"><button class="d-seg-btn" type="button" data-sid="c1" data-val="0">0-shot</button><button class="d-seg-btn" type="button" data-sid="c1" data-val="1">1-shot</button><button class="d-seg-btn sel" type="button" data-sid="c1" data-val="3">3-shot</button><button class="d-seg-btn" type="button" data-sid="c1" data-val="6">6-shot</button></div><span class="d-label">示例顺序</span><div class="d-radiogroup" data-rgid="c2" data-value="normal" style=""><label class="d-choice d-radio" data-rval="normal"><span class="d-radio-dot"></span><span>正序</span></label><label class="d-choice d-radio" data-rval="reverse"><span class="d-radio-dot"></span><span>逆序</span></label></div><span class="d-label">待处理工单</span><textarea class="d-field d-textarea" data-sid="c3" rows="2" placeholder="">财务部门所有员工都无法连接VPN</textarea><hr class="d-divider"/><div class="d-row" style="align-items:center;"><p class="d-p"><strong>生成的 Prompt</strong></p><div style="flex:1;min-width:4px"></div><button class="d-btn d-btn-ghost" type="button"  data-copy-text="任务：分类IT工单，判断业务优先级。
仅返回category和priority字段。

示例 1
输入：办公室Wi-Fi无法连接
输出：{&quot;category&quot;:&quot;network&quot;,&quot;priority&quot;:&quot;medium&quot;}

示例 2
输入：忘记登录密码
输出：{&quot;category&quot;:&quot;account&quot;,&quot;priority&quot;:&quot;medium&quot;}

示例 3
输入：显示器无法开机
输出：{&quot;category&quot;:&quot;hardware&quot;,&quot;priority&quot;:&quot;medium&quot;}

当前输入：财务部门所有员工都无法连接VPN
输出："><span class="d-icon" style="font-size:0.9em;">⧉</span> 复制</button></div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><span style="font-size:.86em;white-space:pre-wrap;word-break:break-word;display:block;font-family:"SF Mono",Menlo,Consolas,monospace;line-height:1.55;">任务：分类IT工单，判断业务优先级。
仅返回category和priority字段。

示例 1
输入：办公室Wi-Fi无法连接
输出：{"category":"network","priority":"medium"}

示例 2
输入：忘记登录密码
输出：{"category":"account","priority":"medium"}

示例 3
输入：显示器无法开机
输出：{"category":"hardware","priority":"medium"}

当前输入：财务部门所有员工都无法连接VPN
输出：</span></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">示例数量</div>
      <div class="d-title" style="font-size:1.28em">3</div>
    </div><div class="d-grid-item">
      <div class="d-caption">覆盖的故障类别</div>
      <div class="d-title" style="font-size:1.28em">3 / 4</div>
    </div><div class="d-grid-item">
      <div class="d-caption">覆盖的优先级</div>
      <div class="d-title" style="font-size:1.28em">1 / 3</div>
    </div><div class="d-grid-item">
      <div class="d-caption">文本字符数（非 Token）</div>
      <div class="d-title" style="font-size:1.28em">263</div>
    </div></div><div class="d-caption">本实验实际构建 Prompt 并计算覆盖范围，不调用真实模型，也不模拟或虚构模型准确率。</div></div>
```

观察 3-shot 和 6-shot 的区别：增加的三个示例不仅增加了文本长度，也覆盖了信息不足、高优先级和低优先级场景。

---

## 九、动手实践：实现 Few-shot Prompt Builder

### 9.1 项目结构

今天继续复用 Day 08 的 `prompts.py`、`ticket.py` 和 Day 07 的模型 Provider 接口。

```text
ai-agent-course/
├── day07/
│   └── cli.py
├── day08/
│   ├── prompts.py
│   ├── ticket.py
│   └── test_ticket.py
└── day09/
    ├── examples.py
    ├── fewshot.py
    ├── evaluate.py
    └── test_fewshot.py
```

Python 3.11+，无需安装额外依赖。Mock 实验不需要 API Key。

### 9.2 创建示例数据

新建 `day09/examples.py`：

```python
def example(text, category, priority):
    return {
        "input": text,
        "output": {
            "category": category,
            "priority": priority,
            "summary": text,
            "requires_human": True,
        },
    }

EXAMPLES = [
    example(
        "办公室Wi-Fi无法连接",
        "network", "medium"
    ),
    example(
        "忘记登录密码",
        "account", "medium"
    ),
    example(
        "显示器无法开机",
        "hardware", "medium"
    ),
    example(
        "电脑有点问题",
        "other", "medium"
    ),
    example(
        "整个部门VPN中断",
        "network", "high"
    ),
    example(
        "咨询VPN安装方法",
        "network", "low"
    ),
]

# 独立评测数据，不参与 Prompt 构建
TEST_CASES = [
    ("VPN无法连接", "network", "medium"),
    ("登录密码失效", "account", "medium"),
    ("显示器黑屏", "hardware", "medium"),
    ("系统好像有问题", "other", "medium"),
    ("整个部门VPN故障", "network", "high"),
    ("请问VPN怎么安装", "network", "low"),
]
```

示例数据与评测数据分别维护。正式项目中还应该为每条数据增加唯一 ID、标注人、业务规则版本及审核状态。

### 9.3 实现 Prompt Builder

新建 `day09/fewshot.py`：

```python
import json

from examples import EXAMPLES
from prompts import build_messages
from ticket import validate

PROMPT_VERSION = "ticket-fewshot-v1.0.0"

def build_fewshot_messages(
    ticket: str,
    shots: int = 3,
    reverse: bool = False,
):
    if type(shots) is not int:
        raise TypeError("shots必须是整数")

    if not 0 <= shots <= len(EXAMPLES):
        raise ValueError("示例数量超出范围")

    base = build_messages(ticket)
    selected = EXAMPLES[:shots]

    if reverse:
        selected = selected[::-1]

    messages = [base[0]]

    for example in selected:
        output = json.dumps(
            example["output"],
            ensure_ascii=False,
        )

        # 复用上一课的输出校验器
        validate(output)

        messages.extend([
            {
                "role": "user",
                "content": example["input"],
            },
            {
                "role": "assistant",
                "content": output,
            },
        ])

    messages.append(base[-1])

    return messages

def classify(
    ticket,
    provider,
    shots=3,
    reverse=False,
):
    messages = build_fewshot_messages(
        ticket, shots, reverse
    )

    raw, input_units, output_units = provider(
        messages, 256
    )

    return {
        "prompt_version": PROMPT_VERSION,
        "shots": shots,
        "reverse": reverse,
        "result": validate(raw),
        "input_units": input_units,
        "output_units": output_units,
    }
```

这里使用交替的 user 和 assistant 消息表达示例，最终一条 user 消息才是本次真正需要处理的工单。

以 3-shot 为例，消息结构如下：

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><div class="d-box" style="background:#7c3aed18;width:90px;border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="color:#7c3aed;font-size:.86em;">developer</span></div><div class="d-box d-col" style="background:var(--d-panel2);border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">固定业务规则</span></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="background:#2563eb18;width:90px;border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="color:#2563eb;font-size:.86em;">user</span></div><div class="d-box d-col" style="background:var(--d-panel2);border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">示例输入 1</span></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="background:#0d948818;width:90px;border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="color:#0d9488;font-size:.86em;">assistant</span></div><div class="d-box d-col" style="background:var(--d-panel2);border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">示例答案 1</span></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="background:#2563eb18;width:90px;border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="color:#2563eb;font-size:.86em;">user</span></div><div class="d-box d-col" style="background:var(--d-panel2);border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">示例输入 2</span></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="background:#0d948818;width:90px;border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="color:#0d9488;font-size:.86em;">assistant</span></div><div class="d-box d-col" style="background:var(--d-panel2);border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">示例答案 2</span></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="background:#2563eb18;width:90px;border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="color:#2563eb;font-size:.86em;">user</span></div><div class="d-box d-col" style="background:var(--d-panel2);border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">示例输入 3</span></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="background:#0d948818;width:90px;border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="color:#0d9488;font-size:.86em;">assistant</span></div><div class="d-box d-col" style="background:var(--d-panel2);border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">示例答案 3</span></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="background:#d9770618;width:90px;border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="color:#d97706;font-size:.86em;">user</span></div><div class="d-box d-col" style="background:var(--d-panel2);border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">本次真实工单</span></div></div><div class="d-caption">示例由应用程序维护，不应直接信任未经审核的用户历史消息。</div></div>
```

消息角色是否被支持，需要由实际模型 Provider 负责适配。本课沿用上一课的接口，不新增或假定任何最新 SDK 方法。

---

## 十、实现对照评测程序

新建 `day09/evaluate.py`：

```python
import json

from examples import TEST_CASES
from fewshot import classify
from ticket import mock_provider

def evaluate(provider, shots, reverse=False):
    total = len(TEST_CASES)
    valid = 0
    category_correct = 0
    priority_correct = 0
    joint_correct = 0
    input_units = 0
    failures = []

    for text, category, priority in TEST_CASES:
        try:
            response = classify(
                text,
                provider,
                shots=shots,
                reverse=reverse,
            )

            result = response["result"]

            valid += 1
            input_units += response["input_units"]

            c_ok = result["category"] == category
            p_ok = result["priority"] == priority

            category_correct += int(c_ok)
            priority_correct += int(p_ok)
            joint_correct += int(c_ok and p_ok)

            if not (c_ok and p_ok):
                failures.append({
                    "input": text,
                    "expected": [category, priority],
                    "actual": result,
                })

        except Exception as exc:
            failures.append({
                "input": text,
                "error": str(exc),
            })

    return {
        "shots": shots,
        "reverse": reverse,
        "valid_rate": valid / total,
        "category_accuracy": category_correct / total,
        "priority_accuracy": priority_correct / total,
        "joint_accuracy": joint_correct / total,
        "avg_input_units_valid": (
            input_units / valid if valid else None
        ),
        "failures": failures,
    }

if __name__ == "__main__":
    for shots, reverse in [
        (0, False),
        (1, False),
        (3, False),
        (6, False),
        (6, True),
    ]:
        report = evaluate(
            mock_provider,
            shots,
            reverse,
        )

        print(json.dumps(
            report,
            ensure_ascii=False,
            indent=2,
        ))
```

### 10.1 为什么需要联合准确率？

假设某个模型将故障类别判断正确，但将高优先级工单错误标记为低优先级。

从分类准确率看，它答对了；从业务角度看，它仍然可能造成严重问题。

因此，我们增加联合准确率：

$$
Accuracy_{joint}=\frac{类别与优先级均正确的样本数}{全部样本数}
$$

这就是企业 AI 评测与单纯观察模型回答之间的区别。

### 10.2 运行程序

在项目根目录执行：

```bash
PYTHONPATH=day08:day09 \
python3 day09/evaluate.py
```

如果使用 Day 08 原版 Mock Provider，预计得到以下结果：

| 实验 | 分类准确率 | 优先级准确率 | 联合准确率 |
|---|---|---|---|
| 0-shot | 100% | 83.3% | 83.3% |
| 1-shot | 100% | 83.3% | 83.3% |
| 3-shot | 100% | 83.3% | 83.3% |
| 6-shot | 100% | 83.3% | 83.3% |
| 6-shot 逆序 | 100% | 83.3% | 83.3% |

以上是根据上一课 Mock 的关键词逻辑推导出的预期结果，不是实际运行测量结果。

你可能会问：为什么增加示例后准确率没有提升？

因为上一课的 Mock Provider 根本没有学习示例的能力。它只读取最后一条消息，并执行固定的关键词判断。

这个实验恰好说明：

**Mock 可以验证工程流程，却不能验证 Few-shot 对真实大模型的影响。**

---

## 十一、实现自动化测试

新建 `day09/test_fewshot.py`：

```python
import unittest

from examples import EXAMPLES, TEST_CASES
from fewshot import build_fewshot_messages
from evaluate import evaluate
from ticket import mock_provider

class FewShotTests(unittest.TestCase):

    def test_zero_shot(self):
        messages = build_fewshot_messages(
            "VPN故障", 0
        )
        self.assertEqual(len(messages), 2)

    def test_three_shot(self):
        messages = build_fewshot_messages(
            "VPN故障", 3
        )
        self.assertEqual(len(messages), 8)

    def test_current_input_is_last(self):
        messages = build_fewshot_messages(
            "当前工单", 6
        )
        self.assertEqual(
            messages[-1]["content"],
            "当前工单",
        )

    def test_reverse_order(self):
        messages = build_fewshot_messages(
            "VPN故障", 3, True
        )
        self.assertEqual(
            messages[1]["content"],
            EXAMPLES[2]["input"],
        )

    def test_invalid_shots(self):
        with self.assertRaises(ValueError):
            build_fewshot_messages("VPN故障", 99)

    def test_no_exact_data_leakage(self):
        example_inputs = {
            item["input"] for item in EXAMPLES
        }
        test_inputs = {
            item[0] for item in TEST_CASES
        }
        self.assertFalse(
            example_inputs & test_inputs
        )

    def test_mock_evaluation(self):
        report = evaluate(mock_provider, 3)

        self.assertEqual(
            report["valid_rate"], 1.0
        )
        self.assertAlmostEqual(
            report["joint_accuracy"], 5 / 6
        )

if __name__ == "__main__":
    unittest.main()
```

执行：

```bash
PYTHONPATH=day08:day09 \
python3 -m unittest discover \
-s day09 -v
```

预期输出：

```text
Ran 7 tests

OK
```

本次未实际执行上述测试，因此不能将预期输出视为测试通过报告。

---

## 十二、接入真实大模型

如果 Day 07 的真实模型适配器已经准备好，可以复用上一课的 Provider 调用约定。

```bash
PYTHONPATH=day07:day08:day09 \
python3 - <<'PY'
import json

from cli import real
from evaluate import evaluate

for shots in [0, 1, 3, 6]:
    result = evaluate(real, shots)

    print(json.dumps(
        result,
        ensure_ascii=False,
        indent=2,
    ))
PY
```

此步骤需要上一课配置的 API Key 和模型 ID，可能产生调用费用。跨课程适配器尚未进行实际联调。

进行真实评测时，应尽量固定模型版本、生成参数、业务规则、测试样本和输出校验器，只改变示例数量或排列顺序。

### Few-shot 成本计算实验

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;"><span class="d-label">原始输入 Token</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>350</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">350</span></div><input type="range" class="d-slider-input" min="100" max="2000" step="50" value="350" style="--fill:13.16%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><span class="d-label">单个示例平均 Token</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>100</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">100</span></div><input type="range" class="d-slider-input" min="20" max="500" step="10" value="100" style="--fill:16.67%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><span class="d-label">示例数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>6</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">6</span></div><input type="range" class="d-slider-input" min="0" max="20" step="1" value="6" style="--fill:30.00%" data-sid="c3" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><span class="d-label">每日请求量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>10,000</strong></p></div><div class="d-slider-wrap" data-slider="c4"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c4">10000</span></div><input type="range" class="d-slider-input" min="1000" max="100000" step="1000" value="10000" style="--fill:9.09%" data-sid="c4" aria-label="滑块"/></div><span class="d-label">每百万输入 Token 单价（元）</span><input class="d-field d-input" type="number" data-sid="c5" value="2" placeholder=""/><hr class="d-divider"/><div class="d-row" style="align-items:center;"><span style="font-size:.86em;">Zero-shot</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>350 Token</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:20px;border-radius:4px;"><div class="d-box d-bar" style="background:#64748b;width:36.84210526315789%;height:100%;border-radius:4px;"></div></div><div class="d-row" style="align-items:center;"><span style="font-size:.86em;">Few-shot</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>950 Token</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:20px;border-radius:4px;"><div class="d-box d-bar" style="background:#2563eb;width:100%;height:100%;border-radius:4px;"></div></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">每日新增输入 Token</div>
      <div class="d-title" style="font-size:1.28em">6,000,000</div>
    </div><div class="d-grid-item">
      <div class="d-caption">每月新增输入成本</div>
      <div class="d-title" style="font-size:1.28em">¥360.00</div>
    </div></div><div class="d-caption">按30天计算。价格为自定义教学参数，不代表任何厂商实际报价；未考虑缓存、输出Token和其他计费项目。</div></div>
```

在企业 Agent 中，每一次模型调用都可能携带示例。如果 Agent 需要多轮调用模型，额外成本还会进一步累积。

因此，示例数量应该通过效果和成本评测来决定，而不是盲目增加。

---

## 十三、什么时候适合使用 Few-shot？

| 业务场景 | 适用程度 | 原因 |
|---|---|---|
| 企业工单分类 | 高 | 类别和边界可通过示例表达 |
| 内部编码转换 | 高 | 可展示特定映射关系 |
| 文本信息提取 | 高 | 可以明确输出格式 |
| 客服回复风格 | 高 | 可展示语言风格和措辞 |
| 最新企业制度查询 | 有限 | 需要真实知识来源 |
| 实时库存查询 | 不适用作数据来源 | 需要调用业务系统 |
| 权限控制 | 不适用作安全机制 | 必须由程序强制执行 |
| 大规模精确计算 | 不宜单独依赖 | 应使用确定性计算工具 |

Few-shot 的主要价值是帮助模型理解任务模式，而不是替代数据库、计算器、权限系统或者企业业务 API。

---

## 十四、常见失败模式

| 失败模式 | 表现 | 改进方法 |
|---|---|---|
| 示例过于单一 | 模型偏向某个类别 | 增加类别覆盖 |
| 示例标注错误 | 模型模仿错误规则 | 人工审核示例 |
| 示例互相矛盾 | 同类输入产生不同判断 | 统一业务规则 |
| 示例顺序敏感 | 调整顺序后效果变化 | 对照评测 |
| 示例过多 | 成本增加、上下文拥挤 | 精简或动态选择 |
| 测试数据泄漏 | 离线成绩虚高 | 隔离数据集 |
| 业务规则已更新 | 模型仍参考旧示例 | 版本管理与回归测试 |
| 示例含敏感信息 | 企业数据泄露风险 | 脱敏和访问控制 |

特别是在企业场景中，不要直接将包含客户手机号、员工密码、访问令牌等敏感数据的历史工单作为 Few-shot 示例。

---

## 十五、今日知识结构图

```svg
<svg viewBox="0 0 340 345" width="100%">
    <rect x="55" y="5" width="230" height="38" rx="7" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
    <text x="170" y="29" text-anchor="middle" font-size="14" font-weight="bold" fill="currentColor">Few-shot Prompting</text>
    <path d="M170 43 V62 H85 V80 M170 62 H255 V80" fill="none" stroke="#94a3b8"></path>

      <rect x="5" y="80" width="160" height="48" rx="6" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
      <text x="85" y="99" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">底层机制</text>
      <text x="85" y="116" text-anchor="middle" font-size="10" fill="currentColor">上下文学习 ICL</text>

      <rect x="175" y="80" width="160" height="48" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="255" y="99" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">示例设计</text>
      <text x="255" y="116" text-anchor="middle" font-size="10" fill="currentColor">数量 · 质量 · 覆盖</text>

      <rect x="5" y="147" width="160" height="48" rx="6" fill="#64748b" fill-opacity=".08" stroke="#64748b"></rect>
      <text x="85" y="166" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">能力边界</text>
      <text x="85" y="183" text-anchor="middle" font-size="10" fill="currentColor">不更新模型权重</text>

      <rect x="175" y="147" width="160" height="48" rx="6" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
      <text x="255" y="166" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">示例管理</text>
      <text x="255" y="183" text-anchor="middle" font-size="10" fill="currentColor">顺序 · 版本 · 脱敏</text>

      <rect x="5" y="214" width="160" height="48" rx="6" fill="#0d9488" fill-opacity=".08" stroke="#0d9488"></rect>
      <text x="85" y="233" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">独立评测</text>
      <text x="85" y="250" text-anchor="middle" font-size="10" fill="currentColor">防止数据泄漏</text>

      <rect x="175" y="214" width="160" height="48" rx="6" fill="#0d9488" fill-opacity=".08" stroke="#0d9488"></rect>
      <text x="255" y="233" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">成本控制</text>
      <text x="255" y="250" text-anchor="middle" font-size="10" fill="currentColor">Token · 延迟 · 效果</text>

    <path d="M85 128 V147 M255 128 V147 M85 195 V214 M255 195 V214 M85 262 V278 H170 V294 M255 262 V278 H170" stroke="#94a3b8" fill="none"></path>
    <rect x="20" y="294" width="300" height="43" rx="7" fill="#0d9488" fill-opacity=".1" stroke="#0d9488"></rect>
    <text x="170" y="311" text-anchor="middle" font-size="12" font-weight="bold" fill="#0d9488">可评测的企业任务示例组件</text>
    <text x="170" y="327" text-anchor="middle" font-size="10" fill="currentColor">用数据验证，而不是凭感觉优化</text>
  </svg>
```

## 十六、课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;"><p class="d-p"><strong>必做作业</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">0 / 5</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#0d9488;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **实现 Few-shot Builder**

      <div class="d-caption">验收标准：支持0、1、3、6个示例，真实工单始终位于最后一条消息。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **完成自动化测试**

      <div class="d-caption">验收标准：7项测试全部通过，并保存实际终端输出。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **扩充示例池**

      <div class="d-caption">验收标准：至少12条示例，覆盖全部故障类别、优先级和异常场景。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **建立独立测试集**

      <div class="d-caption">验收标准：至少20条工单，不与示例池重复，并人工标注预期结果。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **运行对照评测**

      <div class="d-caption">验收标准：输出不同shot数量的合法率、分类准确率、优先级准确率、联合准确率和失败样本。</div>
    </span></label></div>
```

### 选做作业

使用真实模型完成 0-shot、1-shot、3-shot、6-shot 及 6-shot 逆序五组对照实验。

分析增加示例后是否真的提升了业务准确率，以及每提升一个百分点需要增加多少输入 Token。

如果没有 API Key，可以暂时跳过真实模型实验，但不要用 Mock 结果代替真实模型评测结论。

---

## 十七、知识自测

提交并查看答案

## 十八、参考资料

本课资料检索日期：2026 年 12 月 12 日。

| 论文及资料 | 阅读重点 |
|---|---|
| [Rethinking the Role of Demonstrations（2022）](https://aclanthology.org/2022.emnlp-main.759/) | 示例为什么有效、标签空间、输入分布与格式 |
| [Fantastically Ordered Prompts（2022）](https://aclanthology.org/2022.acl-long.556/) | 示例顺序敏感性 |
| [Language Models are Few-Shot Learners（2020）](https://arxiv.org/abs/2005.14165) | GPT-3 与上下文学习的经典研究 |
| [OpenAI Prompt Engineering](https://developers.openai.com/api/docs/guides/prompt-engineering) | 工程化提示词设计 |

前两篇论文为本次实际检索的研究资料，后两项为延伸阅读，未在本次重新核查全文。
