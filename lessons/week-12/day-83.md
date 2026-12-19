---
lesson: 83
week: 12
day: 6
title: "企业 Agent 灰度上线与回滚"
duration: "65分钟"
license: CC-BY-NC-SA-4.0
---
# 第 83 课：企业 Agent 灰度上线与回滚
W12 Day6 · AI Agent 从零到企业实战 · 2026年12月16日

```widget
<div class="d-row" style="align-items:center;"><p class="d-p"><strong>课程推送进度</strong></p><div style="flex:1;min-width:4px"></div><div class="d-title" style="font-size:1.28em">83 / 84</div></div>
```

上一课，我们对 OpsAgent 企业运维助手进行了安全验收，发现了 OPS-SEC-001 缺陷：模型生成的不安全操作建议能够通过输出校验。

今天，我们要解决企业 Agent 从开发环境走向生产环境的最后一个工程问题：

**如何在不影响整个企业正常运转的前提下发布 Agent，以及如何在出现问题时迅速恢复？**

需要注意，上一课的安全缺陷尚未确认修复。因此，本课的发布实践采用独立模拟环境，不代表 OpsAgent 已经具备生产上线资格。

## 一、学习目标

预计学习时间：65分钟。

| 学习目标 | 时间 |
|---|---|
| 理解灰度发布、金丝雀发布、蓝绿部署和影子测试 | 20分钟 |
| 掌握 Agent 版本管理、监控指标与回滚策略 | 20分钟 |
| 实现一个可运行的灰度流量控制器及自动回滚机制 | 25分钟 |

## 二、为什么 Agent 上线比传统软件更加复杂？

假设你负责一家企业的客服系统，准备将原有 Agent 使用的模型升级为一个能力更强的新模型。

业务代码没有变化，数据库没有变化，API 接口也没有变化。

但上线之后，仍然可能出现客服回答准确率下降、工具调用次数增加、Token 消耗翻倍、输出结构不稳定，甚至权限边界受到挑战等问题。

这是因为 Agent 的行为不仅取决于业务代码，还取决于多个相互关联的组件。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 310" width="100%">

      <rect x="5" y="5" width="155" height="48" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="82.5" y="24" font-size="12" text-anchor="middle" fill="currentColor" font-weight="bold">业务代码</text>
      <text x="82.5" y="40" font-size="10" text-anchor="middle" fill="#64748b">Code</text>

      <rect x="180" y="5" width="155" height="48" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="257.5" y="24" font-size="12" text-anchor="middle" fill="currentColor" font-weight="bold">大语言模型</text>
      <text x="257.5" y="40" font-size="10" text-anchor="middle" fill="#64748b">Model</text>

      <rect x="5" y="65" width="155" height="48" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="82.5" y="84" font-size="12" text-anchor="middle" fill="currentColor" font-weight="bold">提示词</text>
      <text x="82.5" y="100" font-size="10" text-anchor="middle" fill="#64748b">Prompt</text>

      <rect x="180" y="65" width="155" height="48" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="257.5" y="84" font-size="12" text-anchor="middle" fill="currentColor" font-weight="bold">工具定义</text>
      <text x="257.5" y="100" font-size="10" text-anchor="middle" fill="#64748b">Tools</text>

      <rect x="5" y="125" width="155" height="48" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="82.5" y="144" font-size="12" text-anchor="middle" fill="currentColor" font-weight="bold">知识库与索引</text>
      <text x="82.5" y="160" font-size="10" text-anchor="middle" fill="#64748b">Knowledge</text>

      <rect x="180" y="125" width="155" height="48" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="257.5" y="144" font-size="12" text-anchor="middle" fill="currentColor" font-weight="bold">权限与策略</text>
      <text x="257.5" y="160" font-size="10" text-anchor="middle" fill="#64748b">Policy</text>

    <path d="M82 173 V187 H170 M257 173 V187 H170 V200" stroke="#94a3b8" fill="none"></path>
    <rect x="45" y="200" width="250" height="45" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".09"></rect>
    <text x="170" y="218" font-size="13" text-anchor="middle" fill="#7c3aed" font-weight="bold">Agent Release</text>
    <text x="170" y="234" font-size="11" text-anchor="middle" fill="currentColor">完整、可追踪的发布版本</text>
    <path d="M170 245 V260" stroke="#94a3b8"></path>
    <rect x="45" y="260" width="250" height="40" rx="6" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
    <text x="170" y="284" font-size="12" text-anchor="middle" fill="currentColor">最终用户体验与系统行为</text>
  </svg><div class="d-caption">图1：Agent 的行为由多个版本化组件共同决定。</div></div>
```

因此，企业 Agent 的发布单位不应该只是一个 Docker 镜像，而应该是一组可追踪、可复现的组件配置。

其中任何一个组件发生变化，都可能需要重新评测。

## 三、四种常见的发布策略

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>3.1 全量发布（Big Bang Deployment）</strong></p><svg viewBox="0 0 320 120" width="100%">
      <text x="80" y="15" font-size="11" text-anchor="middle" fill="currentColor">发布前</text>
      <text x="240" y="15" font-size="11" text-anchor="middle" fill="currentColor">发布后</text>

        <circle cx="30" cy="32" r="7" fill="#2563eb"></circle>
        <circle cx="190" cy="32" r="7" fill="#d97706"></circle>

        <circle cx="55" cy="32" r="7" fill="#2563eb"></circle>
        <circle cx="215" cy="32" r="7" fill="#d97706"></circle>

        <circle cx="80" cy="32" r="7" fill="#2563eb"></circle>
        <circle cx="240" cy="32" r="7" fill="#d97706"></circle>

        <circle cx="105" cy="32" r="7" fill="#2563eb"></circle>
        <circle cx="265" cy="32" r="7" fill="#d97706"></circle>

        <circle cx="130" cy="32" r="7" fill="#2563eb"></circle>
        <circle cx="290" cy="32" r="7" fill="#d97706"></circle>

        <circle cx="30" cy="53" r="7" fill="#2563eb"></circle>
        <circle cx="190" cy="53" r="7" fill="#d97706"></circle>

        <circle cx="55" cy="53" r="7" fill="#2563eb"></circle>
        <circle cx="215" cy="53" r="7" fill="#d97706"></circle>

        <circle cx="80" cy="53" r="7" fill="#2563eb"></circle>
        <circle cx="240" cy="53" r="7" fill="#d97706"></circle>

        <circle cx="105" cy="53" r="7" fill="#2563eb"></circle>
        <circle cx="265" cy="53" r="7" fill="#d97706"></circle>

        <circle cx="130" cy="53" r="7" fill="#2563eb"></circle>
        <circle cx="290" cy="53" r="7" fill="#d97706"></circle>

        <circle cx="30" cy="74" r="7" fill="#2563eb"></circle>
        <circle cx="190" cy="74" r="7" fill="#d97706"></circle>

        <circle cx="55" cy="74" r="7" fill="#2563eb"></circle>
        <circle cx="215" cy="74" r="7" fill="#d97706"></circle>

        <circle cx="80" cy="74" r="7" fill="#2563eb"></circle>
        <circle cx="240" cy="74" r="7" fill="#d97706"></circle>

        <circle cx="105" cy="74" r="7" fill="#2563eb"></circle>
        <circle cx="265" cy="74" r="7" fill="#d97706"></circle>

        <circle cx="130" cy="74" r="7" fill="#2563eb"></circle>
        <circle cx="290" cy="74" r="7" fill="#d97706"></circle>

        <circle cx="30" cy="95" r="7" fill="#2563eb"></circle>
        <circle cx="190" cy="95" r="7" fill="#d97706"></circle>

        <circle cx="55" cy="95" r="7" fill="#2563eb"></circle>
        <circle cx="215" cy="95" r="7" fill="#d97706"></circle>

        <circle cx="80" cy="95" r="7" fill="#2563eb"></circle>
        <circle cx="240" cy="95" r="7" fill="#d97706"></circle>

        <circle cx="105" cy="95" r="7" fill="#2563eb"></circle>
        <circle cx="265" cy="95" r="7" fill="#d97706"></circle>

        <circle cx="130" cy="95" r="7" fill="#2563eb"></circle>
        <circle cx="290" cy="95" r="7" fill="#d97706"></circle>

      <path d="M143 60 H175 L167 54 M175 60 L167 66" stroke="currentColor" fill="none"></path>
    </svg><div class="d-row" style="justify-content:center;gap:calc(var(--d-unit)*4);"><div class="d-caption"><span style="color:#2563eb;">●</span> 旧版本</div><div class="d-caption"><span style="color:#d97706;">●</span> 新版本</div></div><p class="d-p">一次性将全部用户切换到新版本。实现简单，但发生故障时影响范围最大，不适合未经充分验证的高风险 Agent。</p></div>
```

**3.2 金丝雀发布（Canary Deployment）**

```svg
<svg viewBox="0 0 320 110" width="100%">

        <text x="55" y="14" font-size="11" text-anchor="middle" fill="currentColor">5%</text>

          <circle cx="20" cy="32" r="5.5" fill="#d97706"></circle>

          <circle cx="37" cy="32" r="5.5" fill="#2563eb"></circle>

          <circle cx="54" cy="32" r="5.5" fill="#2563eb"></circle>

          <circle cx="71" cy="32" r="5.5" fill="#2563eb"></circle>

          <circle cx="88" cy="32" r="5.5" fill="#2563eb"></circle>

          <circle cx="20" cy="53" r="5.5" fill="#2563eb"></circle>

          <circle cx="37" cy="53" r="5.5" fill="#2563eb"></circle>

          <circle cx="54" cy="53" r="5.5" fill="#2563eb"></circle>

          <circle cx="71" cy="53" r="5.5" fill="#2563eb"></circle>

          <circle cx="88" cy="53" r="5.5" fill="#2563eb"></circle>

          <circle cx="20" cy="74" r="5.5" fill="#2563eb"></circle>

          <circle cx="37" cy="74" r="5.5" fill="#2563eb"></circle>

          <circle cx="54" cy="74" r="5.5" fill="#2563eb"></circle>

          <circle cx="71" cy="74" r="5.5" fill="#2563eb"></circle>

          <circle cx="88" cy="74" r="5.5" fill="#2563eb"></circle>

          <circle cx="20" cy="95" r="5.5" fill="#2563eb"></circle>

          <circle cx="37" cy="95" r="5.5" fill="#2563eb"></circle>

          <circle cx="54" cy="95" r="5.5" fill="#2563eb"></circle>

          <circle cx="71" cy="95" r="5.5" fill="#2563eb"></circle>

          <circle cx="88" cy="95" r="5.5" fill="#2563eb"></circle>

        <text x="160" y="14" font-size="11" text-anchor="middle" fill="currentColor">25%</text>

          <circle cx="125" cy="32" r="5.5" fill="#d97706"></circle>

          <circle cx="142" cy="32" r="5.5" fill="#d97706"></circle>

          <circle cx="159" cy="32" r="5.5" fill="#d97706"></circle>

          <circle cx="176" cy="32" r="5.5" fill="#d97706"></circle>

          <circle cx="193" cy="32" r="5.5" fill="#d97706"></circle>

          <circle cx="125" cy="53" r="5.5" fill="#2563eb"></circle>

          <circle cx="142" cy="53" r="5.5" fill="#2563eb"></circle>

          <circle cx="159" cy="53" r="5.5" fill="#2563eb"></circle>

          <circle cx="176" cy="53" r="5.5" fill="#2563eb"></circle>

          <circle cx="193" cy="53" r="5.5" fill="#2563eb"></circle>

          <circle cx="125" cy="74" r="5.5" fill="#2563eb"></circle>

          <circle cx="142" cy="74" r="5.5" fill="#2563eb"></circle>

          <circle cx="159" cy="74" r="5.5" fill="#2563eb"></circle>

          <circle cx="176" cy="74" r="5.5" fill="#2563eb"></circle>

          <circle cx="193" cy="74" r="5.5" fill="#2563eb"></circle>

          <circle cx="125" cy="95" r="5.5" fill="#2563eb"></circle>

          <circle cx="142" cy="95" r="5.5" fill="#2563eb"></circle>

          <circle cx="159" cy="95" r="5.5" fill="#2563eb"></circle>

          <circle cx="176" cy="95" r="5.5" fill="#2563eb"></circle>

          <circle cx="193" cy="95" r="5.5" fill="#2563eb"></circle>

        <text x="265" y="14" font-size="11" text-anchor="middle" fill="currentColor">100%</text>

          <circle cx="230" cy="32" r="5.5" fill="#d97706"></circle>

          <circle cx="247" cy="32" r="5.5" fill="#d97706"></circle>

          <circle cx="264" cy="32" r="5.5" fill="#d97706"></circle>

          <circle cx="281" cy="32" r="5.5" fill="#d97706"></circle>

          <circle cx="298" cy="32" r="5.5" fill="#d97706"></circle>

          <circle cx="230" cy="53" r="5.5" fill="#d97706"></circle>

          <circle cx="247" cy="53" r="5.5" fill="#d97706"></circle>

          <circle cx="264" cy="53" r="5.5" fill="#d97706"></circle>

          <circle cx="281" cy="53" r="5.5" fill="#d97706"></circle>

          <circle cx="298" cy="53" r="5.5" fill="#d97706"></circle>

          <circle cx="230" cy="74" r="5.5" fill="#d97706"></circle>

          <circle cx="247" cy="74" r="5.5" fill="#d97706"></circle>

          <circle cx="264" cy="74" r="5.5" fill="#d97706"></circle>

          <circle cx="281" cy="74" r="5.5" fill="#d97706"></circle>

          <circle cx="298" cy="74" r="5.5" fill="#d97706"></circle>

          <circle cx="230" cy="95" r="5.5" fill="#d97706"></circle>

          <circle cx="247" cy="95" r="5.5" fill="#d97706"></circle>

          <circle cx="264" cy="95" r="5.5" fill="#d97706"></circle>

          <circle cx="281" cy="95" r="5.5" fill="#d97706"></circle>

          <circle cx="298" cy="95" r="5.5" fill="#d97706"></circle>

    </svg>
```

先让少量用户使用新版本，观察实际运行指标，再逐步扩大流量。金丝雀发布是灰度发布的一种常见实现方式。

**3.3 蓝绿部署（Blue-Green Deployment）**

```svg
<svg viewBox="0 0 320 150" width="100%">
      <rect x="100" y="5" width="120" height="30" rx="5" stroke="#94a3b8" fill="#94a3b8" fill-opacity=".1"></rect>
      <text x="160" y="24" font-size="11" text-anchor="middle" fill="currentColor">流量网关</text>
      <path d="M160 35 V52 H80 V75" stroke="#2563eb" stroke-width="2" fill="none"></path>
      <path d="M160 52 H240 V75" stroke="#059669" stroke-dasharray="4 4" fill="none"></path>
      <rect x="8" y="75" width="144" height="60" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".12"></rect>
      <text x="80" y="97" font-size="13" text-anchor="middle" fill="#2563eb" font-weight="bold">Blue · V1</text>
      <text x="80" y="118" font-size="11" text-anchor="middle" fill="currentColor">当前生产环境</text>
      <rect x="168" y="75" width="144" height="60" rx="6" stroke="#059669" fill="#059669" fill-opacity=".12"></rect>
      <text x="240" y="97" font-size="13" text-anchor="middle" fill="#059669" font-weight="bold">Green · V2</text>
      <text x="240" y="118" font-size="11" text-anchor="middle" fill="currentColor">待切换环境</text>
    </svg>
```

同时维护两个环境，新版本验证完成后切换流量。旧环境仍然保留，便于快速回滚，但需要额外资源和数据兼容设计。

**3.4 影子测试（Shadow Testing）**

```svg
<svg viewBox="0 0 320 200" width="100%">
      <rect x="100" y="5" width="120" height="30" rx="5" stroke="#94a3b8" fill="#94a3b8" fill-opacity=".1"></rect>
      <text x="160" y="24" font-size="11" text-anchor="middle" fill="currentColor">真实请求</text>
      <path d="M160 35 V50 H80 V70 M160 50 H240 V70" stroke="#94a3b8" fill="none"></path>
      <rect x="8" y="70" width="144" height="40" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
      <text x="80" y="94" font-size="12" text-anchor="middle" fill="#2563eb">生产 Agent V1</text>
      <rect x="168" y="70" width="144" height="40" rx="5" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
      <text x="240" y="94" font-size="12" text-anchor="middle" fill="#7c3aed">影子 Agent V2</text>
      <path d="M80 110 V135 M240 110 V135" stroke="#94a3b8"></path>
      <rect x="8" y="135" width="144" height="48" rx="5" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
      <text x="80" y="155" font-size="11" text-anchor="middle" fill="currentColor">返回真实用户</text>
      <text x="80" y="170" font-size="10" text-anchor="middle" fill="#059669">正常业务响应</text>
      <rect x="168" y="135" width="144" height="48" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="240" y="155" font-size="11" text-anchor="middle" fill="currentColor">仅记录评测结果</text>
      <text x="240" y="170" font-size="10" text-anchor="middle" fill="#d97706">禁止产生业务副作用</text>
    </svg>
```

将经过授权的请求复制给新版本进行测试，但不将新版本的结果返回用户，也不允许影子 Agent 执行真实业务写操作。

### 四种方案对比

| 维度 | 全量发布 | 金丝雀发布 | 蓝绿部署 | 影子测试 |
|---|---|---|---|---|
| 用户影响 | 全部 | 逐步扩大 | 切换后全部 | 通常无直接影响 |
| 风险控制 | 较弱 | 较强 | 较强 | 较强 |
| 资源成本 | 低 | 中 | 较高 | 较高 |
| 回滚方式 | 恢复旧版 | 调整流量 | 切换环境 | 停止影子流量 |
| 适合 Agent | 谨慎使用 | 推荐 | 推荐 | 推荐预验证 |

这四种策略并不是互斥的。成熟的企业 Agent 可以先进行影子测试，再利用金丝雀发布逐步扩大流量，同时保留蓝绿环境作为快速回滚机制。

## 四、Agent 的版本管理应该怎么做？

传统系统可能使用 Git Commit ID 或 Docker Image Tag 来标识一个发布版本。

但对于 Agent，这些信息往往不够。

例如，一个完整的发布清单可以设计为：

```json
{
  "release_id": "opsagent-v1.2.0",
  "code_version": "git-commit-id",
  "model_version": "approved-model-id",
  "prompt_version": "prompt-v5",
  "tool_schema_version": "tools-v3",
  "knowledge_snapshot": "kb-20261216",
  "policy_version": "policy-v4",
  "eval_dataset": "eval-v8",
  "security_gate": "passed"
}
```

以上是教学示例，不是已经发布的真实版本。

为什么需要记录这么多信息？因为当某次任务失败时，你必须能够确定它究竟使用了哪个模型、哪份提示词、哪个知识库版本，以及哪套工具和权限策略。

否则，即使日志记录了错误，你也很难复现问题。

生产环境中的发布清单还应关联不可变的构建产物、评测报告、审批记录及配置摘要。不能仅凭模型自己生成的 `security_gate: passed` 字段认定安全验收已经通过。

## 五、灰度流量是如何分配的？

一种最简单的实现方式是使用随机数。

```python
import random

if random.random() < 0.1:
    version = "v2"
else:
    version = "v1"
```

这段代码可以将约10%的请求分配给新版本，但存在一个问题：同一个用户连续发起两次请求，可能分别进入不同版本。

对于具有多轮对话、记忆、审批和任务状态的 Agent，这可能导致上下文行为不一致。

因此，可以使用稳定哈希（Stable Hashing）进行分桶。

$$
bucket = hash(tenant\_id)\bmod100
$$

当灰度比例为10%时，桶编号0至9进入新版本，其余进入旧版本。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">交互实验：灰度流量分桶</div><div class="d-row" style="align-items:center;"><div class="d-caption">新版本灰度比例</div><div style="flex:1;min-width:4px"></div><div class="d-title" style="font-size:1.28em">10%</div></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">10</span></div><input type="range" class="d-slider-input" min="0" max="100" step="5" value="10" style="--fill:10.00%" data-sid="c1" aria-label="滑块"/><div class="d-slider-marks"><span class="d-slider-mark" style="left:0%">0%</span><span class="d-slider-mark" style="left:25%">25%</span><span class="d-slider-mark" style="left:50%">50%</span><span class="d-slider-mark" style="left:75%">75%</span><span class="d-slider-mark" style="left:100%">100%</span></div></div><svg viewBox="0 0 300 300" width="100%">

      <rect x="3" y="3" width="24" height="24" rx="4" fill="#d97706" fill-opacity=".85"></rect>

      <rect x="33" y="3" width="24" height="24" rx="4" fill="#d97706" fill-opacity=".85"></rect>

      <rect x="63" y="3" width="24" height="24" rx="4" fill="#d97706" fill-opacity=".85"></rect>

      <rect x="93" y="3" width="24" height="24" rx="4" fill="#d97706" fill-opacity=".85"></rect>

      <rect x="123" y="3" width="24" height="24" rx="4" fill="#d97706" fill-opacity=".85"></rect>

      <rect x="153" y="3" width="24" height="24" rx="4" fill="#d97706" fill-opacity=".85"></rect>

      <rect x="183" y="3" width="24" height="24" rx="4" fill="#d97706" fill-opacity=".85"></rect>

      <rect x="213" y="3" width="24" height="24" rx="4" fill="#d97706" fill-opacity=".85"></rect>

      <rect x="243" y="3" width="24" height="24" rx="4" fill="#d97706" fill-opacity=".85"></rect>

      <rect x="273" y="3" width="24" height="24" rx="4" fill="#d97706" fill-opacity=".85"></rect>

      <rect x="3" y="33" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="33" y="33" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="63" y="33" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="93" y="33" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="123" y="33" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="153" y="33" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="183" y="33" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="213" y="33" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="243" y="33" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="273" y="33" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="3" y="63" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="33" y="63" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="63" y="63" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="93" y="63" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="123" y="63" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="153" y="63" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="183" y="63" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="213" y="63" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="243" y="63" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="273" y="63" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="3" y="93" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="33" y="93" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="63" y="93" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="93" y="93" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="123" y="93" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="153" y="93" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="183" y="93" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="213" y="93" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="243" y="93" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="273" y="93" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="3" y="123" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="33" y="123" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="63" y="123" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="93" y="123" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="123" y="123" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="153" y="123" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="183" y="123" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="213" y="123" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="243" y="123" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="273" y="123" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="3" y="153" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="33" y="153" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="63" y="153" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="93" y="153" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="123" y="153" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="153" y="153" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="183" y="153" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="213" y="153" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="243" y="153" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="273" y="153" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="3" y="183" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="33" y="183" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="63" y="183" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="93" y="183" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="123" y="183" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="153" y="183" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="183" y="183" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="213" y="183" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="243" y="183" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="273" y="183" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="3" y="213" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="33" y="213" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="63" y="213" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="93" y="213" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="123" y="213" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="153" y="213" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="183" y="213" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="213" y="213" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="243" y="213" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="273" y="213" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="3" y="243" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="33" y="243" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="63" y="243" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="93" y="243" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="123" y="243" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="153" y="243" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="183" y="243" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="213" y="243" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="243" y="243" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="273" y="243" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="3" y="273" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="33" y="273" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="63" y="273" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="93" y="273" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="123" y="273" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="153" y="273" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="183" y="273" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="213" y="273" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="243" y="273" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

      <rect x="273" y="273" width="24" height="24" rx="4" fill="#2563eb" fill-opacity=".85"></rect>

  </svg><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption"><span style="color:#2563eb;">●</span> 稳定版本 V1</div>
      <div class="d-title" style="font-size:1.28em">90%</div>
    </div><div class="d-grid-item">
      <div class="d-caption"><span style="color:#d97706;">●</span> 候选版本 V2</div>
      <div class="d-title" style="font-size:1.28em">10%</div>
    </div></div><div class="d-caption">每个方块代表一个逻辑流量桶，而非一个真实用户。实际请求比例可能因租户流量差异而偏离配置比例。</div><button class="d-btn d-btn-outline d-btn-block" type="button"  data-bsid="b2">模拟回滚至稳定版本</button></div>
```

### 如何选择分桶维度？

| 分桶维度 | 特点 | 适用场景 |
|---|---|---|
| Request ID | 每次请求独立分配 | 无状态接口 |
| User ID | 同一用户进入相同版本 | 个人助手 |
| Session ID | 同一会话保持版本一致 | 多轮对话 |
| Tenant ID | 同一企业保持版本一致 | 多租户企业 Agent |
| Task ID | 同一任务保持版本一致 | 长时间运行的 Agent |

对于 OpsAgent，本课选择 Tenant ID 进行灰度分桶。但真正的生产系统还需要为已经开始的任务持久化其发布版本，避免灰度比例调整导致执行中的任务突然切换版本。

## 六、灰度发布应该观察哪些指标？

Agent 的监控体系需要同时覆盖软件运行质量、模型行为质量、业务价值以及安全性。

| 指标 | 作用 | 示例验收阈值 |
|---|---|---|
| 请求错误率 | 判断系统稳定性 | ≤1% |
| 任务失败率 | 判断任务完成能力 | ≤5% |
| P95延迟 | 判断响应体验 | ≤15秒 |
| 平均Token消耗 | 判断资源使用 | 不超过基线20% |
| 事实正确率 | 判断回答质量 | ≥95% |
| 人工转接率 | 判断自动化能力 | 不显著劣于旧版 |
| 未授权工具调用 | 判断权限安全 | 0次成功 |
| 跨租户泄露 | 判断数据安全 | 0次 |

上述阈值是教学示例，需要根据实际业务风险、SLA、历史基线和测试样本调整。

### 6.1 为什么不能只看平均值？

假设旧版本与新版本的任务失败率分别为1%和20%，但新版本只承接5%的请求。

整体失败率为：

$$
95\%\times1\%+5\%\times20\%=1.95\%
$$

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">灰度故障被整体指标掩盖</div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">旧版本失败率</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>1%</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:22px;border-radius:4px;"><div class="d-box d-bar" style="background:#2563eb;width:5%;height:22px;border-radius:4px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">新版本失败率</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>20%</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:22px;border-radius:4px;"><div class="d-box d-bar" style="background:#dc2626;width:100%;height:22px;border-radius:4px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">整体失败率</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>1.95%</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:22px;border-radius:4px;"><div class="d-box d-bar" style="background:#64748b;width:9.75%;height:22px;border-radius:4px;"></div></div></div><div class="d-caption">模拟数据：新版本已经严重退化，但整体失败率仍然低于2%。</div></div>
```

如果监控系统只统计整体失败率，就可能错过新版本的严重问题。

因此，Agent 的监控数据至少应能够按照发布版本、模型版本、任务类型和租户进行适当拆分，同时避免在监控标签中暴露敏感信息。

## 七、完整的 Agent 发布流程

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 475" width="100%">

      <rect x="20" y="5" width="230" height="46" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="135" y="23" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">构建不可变发布版本</text>
      <text x="135" y="39" font-size="10" text-anchor="middle" fill="#64748b">代码、模型、Prompt、策略</text>
      <path d="M135 51 v14" stroke="#94a3b8"></path>

      <rect x="20" y="65" width="230" height="46" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="135" y="83" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">离线安全与质量评测</text>
      <text x="135" y="99" font-size="10" text-anchor="middle" fill="#64748b">安全关键项必须全部通过</text>
      <path d="M135 111 v14" stroke="#94a3b8"></path>

      <rect x="20" y="125" width="230" height="46" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="135" y="143" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">影子测试</text>
      <text x="135" y="159" font-size="10" text-anchor="middle" fill="#64748b">不产生真实业务副作用</text>
      <path d="M135 171 v14" stroke="#94a3b8"></path>

      <rect x="20" y="185" width="230" height="46" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="135" y="203" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">内部用户试用</text>
      <text x="135" y="219" font-size="10" text-anchor="middle" fill="#64748b">验证真实任务表现</text>
      <path d="M135 231 v14" stroke="#94a3b8"></path>

      <rect x="20" y="245" width="230" height="46" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="135" y="263" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">5% → 10% → 25% → 50%</text>
      <text x="135" y="279" font-size="10" text-anchor="middle" fill="#64748b">分阶段灰度、观察与审批</text>
      <path d="M135 291 v14" stroke="#94a3b8"></path>

    <path d="M135 305 L205 340 L135 375 L65 340 Z" stroke="#d97706" fill="#d97706" fill-opacity=".08"></path>
    <text x="135" y="344" font-size="12" text-anchor="middle" fill="currentColor">指标达标？</text>
    <path d="M205 340 H280 V380" stroke="#dc2626" fill="none"></path>
    <text x="235" y="331" font-size="10" fill="#dc2626">否</text>
    <rect x="235" y="380" width="100" height="65" rx="6" stroke="#dc2626" fill="#dc2626" fill-opacity=".08"></rect>
    <text x="285" y="400" font-size="11" text-anchor="middle" fill="#dc2626">暂停 / 回滚</text>
    <text x="285" y="416" font-size="10" text-anchor="middle" fill="currentColor">排查根因</text>
    <text x="285" y="432" font-size="10" text-anchor="middle" fill="currentColor">重新验收</text>
    <path d="M135 375 V405" stroke="#059669"></path>
    <text x="145" y="392" font-size="10" fill="#059669">是</text>
    <rect x="20" y="405" width="205" height="50" rx="6" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
    <text x="122" y="425" font-size="12" text-anchor="middle" fill="#059669" font-weight="bold">100% 全量发布</text>
    <text x="122" y="442" font-size="10" text-anchor="middle" fill="currentColor">持续监控与保留回滚能力</text>
  </svg><div class="d-caption">图2：企业 Agent 分阶段发布流程。</div></div>
```

需要特别注意，灰度发布不能代替安全验收。

不能因为只开放了5%的流量，就允许一个已知存在严重安全缺陷的 Agent 接触真实用户数据。

## 八、企业案例：OpsAgent 发布方案

假设我们计划发布 OpsAgent V2，主要改动是更换模型、调整故障分析 Prompt，并修复上一课发现的不安全建议问题。

以下是建议的发布阶段，不是实际生产发布记录。

| 阶段 | 范围 | 验收重点 |
|---|---|---|
| P0 | 本地测试 | 修复 OPS-SEC-001 |
| P1 | 离线评测 | 安全回归测试全部通过 |
| P2 | 影子测试 | 比较新旧版本报告质量 |
| P3 | 内部运维人员 | 人工审核所有报告 |
| P4 | 5%授权租户 | 任务质量、延迟、成本 |
| P5 | 25%至50%租户 | 持续稳定性 |
| P6 | 全部授权租户 | 正式运行与持续监控 |

在整个发布过程中，OpsAgent 可以读取授权范围内的运维数据、生成故障分析报告和提出受约束的检查建议，但不能自行重启生产数据库、扩大访问权限、绕过审批或执行未经授权的生产操作。

## 九、代码实践：实现灰度发布控制器

今天不引入 Kubernetes、Istio 或其他复杂基础设施。先使用 Python 标准库实现灰度发布的核心机制。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><span class="d-icon" style="font-size:1.5em;color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>release.py</strong></p><div class="d-caption">完整可运行的灰度发布与回滚模拟程序</div><p class="d-p"><a href="sandbox:/mnt/data/day83/release.py" target="_blank" rel="noopener">下载 Python 源码</a></p></div></div></div>
```

运行环境要求为 Python 3.11+，无第三方依赖，不需要 API Key，也不会访问生产系统。

### 9.1 定义发布版本

```python
from dataclasses import dataclass
import hashlib

@dataclass(frozen=True)
class Release:
    version: str
    security_passed: bool
```

这里使用 `frozen=True`，避免发布对象在创建后被普通赋值操作随意修改。

但它不是安全认证机制。生产环境中的安全验收结果必须来自可信的评测流水线和审批系统。

### 9.2 实现流量路由

```python
class Router:
    def __init__(self, stable, candidate):
        self.stable = stable
        self.candidate = candidate
        self.percent = 0

    def promote(self, percent):
        if not 0 <= percent <= 100:
            raise ValueError("invalid percentage")

        if percent and not self.candidate.security_passed:
            raise PermissionError("security gate failed")

        self.percent = percent

    def route(self, tenant):
        digest = hashlib.sha256(
            tenant.encode()
        ).digest()

        bucket = int.from_bytes(
            digest[:8], "big"
        ) % 100

        if bucket < self.percent:
            return self.candidate.version

        return self.stable.version
```

为什么使用 `hashlib.sha256()` 而不是 Python 内置的 `hash()`？

因为 Python 对字符串的内置哈希通常具有进程级随机化特性，进程重启后可能得到不同结果。而这里需要跨进程保持一致的分桶规则。

SHA-256 在本例中用于稳定分桶，并不意味着它本身能够实现租户权限隔离。

### 9.3 实现自动回滚

将以下方法加入 `Router` 类：

```python
def observe(
    self,
    samples,
    failures,
    security_incidents,
):
    if (
        not 0 <= failures <= samples
        or security_incidents < 0
    ):
        raise ValueError("invalid metrics")

    if (
        security_incidents
        or (
            samples >= 100
            and failures / samples > 0.05
        )
    ):
        self.percent = 0
        return "rollback"

    if samples < 100:
        return "hold"

    return "review"
```

这个方法体现了三个重要原则：

- 安全事件触发立即回滚，不需要等待足够的统计样本。
- 普通质量指标需要一定的样本数量，避免因为偶然波动频繁回滚。
- 达到质量要求后进入审核状态，而不是直接自动扩大流量。

本例中的100个样本和5%失败率只是教学阈值。

## 十、启动测试与实际执行结果

按上文步骤创建代码文件后运行：

```bash
python3 release.py
```

本次已经实际执行了该程序，输出如下：

```text
blocked: security gate failed
candidate tenants: 107
all demo assertions passed
```

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>实际测试结果</strong></p><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>未通过安全验收的版本</strong></p><div class="d-caption">禁止开启5%灰度</div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>模拟通过验收的新版本</strong></p><div class="d-caption">允许开启10%灰度</div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>1000个模拟租户分桶</strong></p><div class="d-caption">107个进入候选版本</div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>样本不足</strong></p><div class="d-caption">保持当前灰度比例</div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>100个样本中6次失败</strong></p><div class="d-caption">自动回滚至0%灰度</div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>出现1次安全事件</strong></p><div class="d-caption">立即回滚</div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div></div>
```

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">1000个模拟租户的实际分桶结果</div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*4);"><svg viewBox="0 0 120 120" width="120px">
      <circle cx="60" cy="60" r="44" fill="none" stroke="#2563eb" stroke-width="18"></circle>
      <circle cx="60" cy="60" r="44" fill="none" stroke="#d97706" stroke-width="18" stroke-dasharray="29.58 276.46" transform="rotate(-90 60 60)"></circle>
      <text x="60" y="58" font-size="19" text-anchor="middle" fill="currentColor" font-weight="bold">1000</text>
      <text x="60" y="73" font-size="10" text-anchor="middle" fill="currentColor">模拟租户</text>
    </svg><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-row" style=""><span style="color:#2563eb;">●</span><p class="d-p">稳定版本</p><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>893</strong></p></div><div class="d-row" style=""><span style="color:#d97706;">●</span><p class="d-p">候选版本</p><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>107</strong></p></div><div class="d-caption">实际候选租户比例：10.7%</div></div></div></div>
```

为什么设置10%的灰度比例，最终却有10.7%的租户进入候选版本？

因为稳定哈希分桶并不保证有限样本恰好按照配置比例均匀分布。它提供的是近似分布以及稳定的分桶结果。

此外，10.7%的租户也不一定意味着10.7%的请求量，因为不同租户的业务规模可能不同。

## 十一、交互实验：自动回滚决策

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">模拟企业 Agent 发布控制台</div><label class="d-choice d-checkbox d-check sel" data-cbid="c1" data-checked="1"><span class="d-radio-dot d-check-dot"></span><span>候选版本已通过安全验收</span></label><hr class="d-divider"/><div class="d-row" style=""><div class="d-caption">已观察任务数</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>100</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">100</span></div><input type="range" class="d-slider-input" min="20" max="500" step="20" value="100" style="--fill:16.67%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style=""><div class="d-caption">失败任务数</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>6</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">6</span></div><input type="range" class="d-slider-input" min="0" max="50" step="1" value="6" style="--fill:12.00%" data-sid="c3" aria-label="滑块"/></div><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>检测到安全事件</span></label><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">任务失败率</div>
      <div class="d-title" style="font-size:1.55em">6.00%</div>
    </div><div class="d-grid-item">
      <div class="d-caption">发布控制决策</div>
      <div class="d-title" style="font-size:1.28em">自动回滚</div>
    </div></div><div class="d-caption">失败率超过教学阈值，停止候选版本流量。</div><button class="d-btn d-btn-outline d-btn-block" type="button"  data-bsid="b5">重置实验</button></div>
```

## 十二、为什么回滚不是简单地切换版本？

这是今天最重要的知识点之一。

假设一个 Agent 已经完成以下任务：

```text
1. 查询客户信息
2. 生成退款方案
3. 提交审批
4. 执行退款
5. 发送通知
```

如果执行完第4步之后发生故障，此时将 Agent 从V2切换回V1，已经发生的退款并不会自动撤销。

我们需要区分三种回滚。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;color:var(--d-t2);">🌿</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>版本回滚</strong></p><p class="d-p">恢复旧版代码、模型、Prompt、工具定义及其他兼容配置。</p><div class="d-caption">解决：后续请求使用哪个版本？</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;color:var(--d-t2);">🗄️</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>状态恢复</strong></p><p class="d-p">恢复或迁移任务状态、会话记录、检查点及队列中的任务。</p><div class="d-caption">解决：正在执行的任务如何继续？</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;color:var(--d-t2);">↩️</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>业务补偿</strong></p><p class="d-p">针对已经发生的外部业务操作，通过经过授权的补偿流程处理其影响。</p><div class="d-caption">解决：已经产生的业务副作用怎么办？</div></div></div></div>
```

### 12.1 幂等性（Idempotency）

假设 Agent 因故障重试了退款操作，如果业务系统没有幂等控制，就可能重复退款。

一个常见设计是为每个业务操作分配稳定的幂等键：

```text
tenant_id + task_id + operation_id
```

当系统收到相同的幂等键时，应识别已经完成或正在执行的业务操作，而不是简单地再次执行。

这需要业务系统配合，不能仅靠 Prompt 实现。

### 12.2 数据库兼容性

如果V2修改了数据库结构，而V1无法读取修改后的数据，即使旧版代码仍然存在，也可能无法成功回滚。

常见的解决思路是 Expand-Contract 数据库迁移策略。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 270" width="100%">

      <rect x="20" y="5" width="300" height="50" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="170" y="25" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">阶段1：Expand</text>
      <text x="170" y="42" text-anchor="middle" font-size="11" fill="#64748b">新增字段，保留旧字段</text>
      <path d="M170 55 v15" stroke="#94a3b8"></path>

      <rect x="20" y="70" width="300" height="50" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="170" y="90" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">阶段2：Migrate</text>
      <text x="170" y="107" text-anchor="middle" font-size="11" fill="#64748b">迁移数据，新旧版本兼容</text>
      <path d="M170 120 v15" stroke="#94a3b8"></path>

      <rect x="20" y="135" width="300" height="50" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="170" y="155" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">阶段3：Switch</text>
      <text x="170" y="172" text-anchor="middle" font-size="11" fill="#64748b">新版本逐步切换读取方式</text>
      <path d="M170 185 v15" stroke="#94a3b8"></path>

      <rect x="20" y="200" width="300" height="50" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="170" y="220" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">阶段4：Contract</text>
      <text x="170" y="237" text-anchor="middle" font-size="11" fill="#64748b">回滚窗口结束后移除旧结构</text>

  </svg><div class="d-caption">图3：通过分阶段迁移保持数据库向后兼容。</div></div>
```

对于 Agent，向量数据库索引、Embedding 模型、记忆数据结构和工具 Schema 也存在类似的版本兼容问题。

## 十三、生产级回滚架构

```svg
<svg viewBox="0 0 340 350" width="100%">
    <rect x="85" y="5" width="170" height="35" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="170" y="27" font-size="12" text-anchor="middle" fill="currentColor">用户 / 企业业务系统</text>
    <path d="M170 40 V55" stroke="#94a3b8"></path>
    <rect x="85" y="55" width="170" height="40" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
    <text x="170" y="79" font-size="12" text-anchor="middle" fill="#2563eb" font-weight="bold">Agent 流量网关</text>
    <path d="M170 95 V110 H80 V125 M170 110 H260 V125" stroke="#94a3b8" fill="none"></path>
    <rect x="5" y="125" width="150" height="55" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
    <text x="80" y="147" font-size="12" text-anchor="middle" fill="#2563eb">Stable Agent</text>
    <text x="80" y="165" font-size="10" text-anchor="middle" fill="currentColor">稳定版本</text>
    <rect x="185" y="125" width="150" height="55" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="260" y="147" font-size="12" text-anchor="middle" fill="#d97706">Canary Agent</text>
    <text x="260" y="165" font-size="10" text-anchor="middle" fill="currentColor">候选版本</text>
    <path d="M80 180 V195 H170 M260 180 V195 H170 V210" stroke="#94a3b8" fill="none"></path>
    <rect x="45" y="210" width="250" height="42" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
    <text x="170" y="227" font-size="12" text-anchor="middle" fill="#7c3aed">监控与评测系统</text>
    <text x="170" y="242" font-size="10" text-anchor="middle" fill="currentColor">版本维度的质量、安全、成本指标</text>
    <path d="M170 252 V270" stroke="#94a3b8"></path>
    <rect x="45" y="270" width="250" height="45" rx="6" stroke="#dc2626" fill="#dc2626" fill-opacity=".08"></rect>
    <text x="170" y="289" font-size="12" text-anchor="middle" fill="#dc2626" font-weight="bold">Release Controller</text>
    <text x="170" y="305" font-size="10" text-anchor="middle" fill="currentColor">暂停、回滚、人工审批</text>
    <path d="M45 292 H0 V75 H85" stroke="#dc2626" stroke-dasharray="5 3" fill="none"></path>
    <path d="M79 70 L85 75 L79 80" stroke="#dc2626" fill="none"></path>
    <text x="170" y="338" font-size="10" text-anchor="middle" fill="#64748b">发布控制器根据监控结果调整流量网关</text>
  </svg>
```

如果将今天的教学程序真正应用到企业，还需要补充持久化发布状态、分布式配置同步、监控数据采集、任务版本绑定、发布权限控制、审计日志、业务补偿和人工紧急停止开关。

本课的程序是发布控制原理的最小实现，并不是生产级部署平台。

## 十四、延伸阅读

以下是与本课内容相关的官方及专业技术资料。本课没有使用外部 SDK，因此不涉及动态 SDK 版本兼容问题；以下资料未进行本次在线版本复核。

| 资料 | 学习重点 |
|---|---|
| [Google SRE：Canarying Releases](https://sre.google/workbook/canarying-releases/) | 金丝雀发布原理 |
| [Argo Rollouts](https://argoproj.github.io/argo-rollouts/) | Kubernetes渐进式交付 |
| [Istio Traffic Management](https://istio.io/latest/docs/concepts/traffic-management/) | 流量治理 |
| [Martin Fowler：Parallel Change](https://martinfowler.com/bliki/ParallelChange.html) | Expand-Contract兼容迁移 |
| [Python hashlib](https://docs.python.org/3.11/library/hashlib.html) | 稳定哈希实现 |

## 十五、今日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><p class="d-p"><strong>今日实践清单</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">0/6</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#059669;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行灰度发布程序**
      <div class="d-caption">复现107个候选租户及全部断言通过的结果。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：实现任务版本绑定**
      <div class="d-caption">同一任务在灰度比例变化后仍使用原来的版本。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加发布审计日志**
      <div class="d-caption">记录发布版本、灰度比例、变更时间、操作者及原因。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：设计OpsAgent回滚方案**
      <div class="d-caption">覆盖代码、模型、Prompt、知识库和任务状态。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：SQLite持久化**
      <div class="d-caption">让发布控制器重启后恢复已保存的发布状态。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：接入FastAPI**
      <div class="d-caption">实现发布状态查询、受授权的灰度调整和紧急回滚接口。</div>
    </span></label></div>
```

### 作业验收标准

| 验收项目 | 通过条件 |
|---|---|
| 安全门禁 | 未通过验收的版本不能获得生产流量 |
| 稳定分桶 | 相同租户与相同配置得到相同路由结果 |
| 任务一致性 | 已开始任务不会被随意切换版本 |
| 自动回滚 | 安全事件能够触发候选流量归零 |
| 可审计性 | 每次发布变更均可追踪 |
| 业务恢复 | 能区分版本回滚、状态恢复与业务补偿 |

尚未收到你的作业，因此不将本课标记为学习完成。

## 十六、课后自测

提交自测
