---
lesson: 30
week: 5
day: 2
title: "向量相似度：计算机如何衡量语义距离？"
duration: "60分钟"
license: CC-BY-NC-SA-4.0
---
# 第 30 课：向量相似度：计算机如何衡量语义距离？
```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">W5 · Day2｜企业知识库与 RAG</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计学习时间：60分钟</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>30 / 84</strong></p></div>
```

35.7% · 学习完成情况以作业验收为准

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">📄</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>本课 Markdown 文档</strong></p><div class="d-caption">包含 YAML 元数据、Mermaid 图解、实践源码、作业及答案</div><p class="d-p"><a href="sandbox:/mnt/data/Day30-向量相似度.md" target="_blank" rel="noopener">下载 Day30-向量相似度.md</a></p></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Python 实践源码</strong></p><div class="d-caption">已实际运行，7项检查全部通过</div><p class="d-p"><a href="sandbox:/mnt/data/day30.py" target="_blank" rel="noopener">下载 day30.py</a></p></div></div>
```

上一课我们学习了 Embedding，知道了如何将文本转换为向量，以及模型如何通过训练学习语义关系。

但是，将文本转换为向量只是解决了信息表示的问题。

如果企业知识库中有100万条文档向量，我们如何判断哪条文档与用户的问题最相关？又如何将这些文档按照相关程度进行排序？

这就是今天要学习的核心内容：**向量相似度（Vector Similarity）。**

---

## 一、学习目标

- 理解余弦相似度、点积、欧氏距离的数学原理与适用场景。
- 理解向量归一化，以及为什么不同的相似度算法会产生不同的检索结果。
- 使用 Python 实现一个支持多种度量方式的向量检索排序模块。

| 学习环节 | 时间 |
|---|---|
| 数学与几何原理 | 15分钟 |
| 归一化与算法选择 | 10分钟 |
| 企业案例 | 10分钟 |
| 代码实践 | 15分钟 |
| 作业与自测 | 10分钟 |

## 二、为什么需要向量相似度？

假设我们已经通过 Embedding 模型，将企业知识库中的文档转换为向量。

当员工提出问题时，我们使用兼容的 Embedding 模型将问题也转换为向量。

接下来，需要计算查询向量与各个文档向量之间的相关程度。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><div class="d-caption">员工提问</div><p class="d-p"><strong>我的笔记本电脑无法开机怎么办？</strong></p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#2563eb12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Embedding 模型</strong></p><div class="d-caption">将查询转换为向量</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">查询向量 [0.82, 0.36, 0.51, …]</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#9333ea12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>向量相似度计算</strong></p><div class="d-caption">与授权范围内的文档向量进行比较</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box" style=""><div class="d-row" style=""><div class="d-caption">1.</div><span style="font-size:.86em;">办公设备维修申请流程</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>0.95</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:10px;border-radius:4px;"><div class="d-box d-bar" style="background:#16a34a;width:95%;height:10px;border-radius:4px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><div class="d-caption">2.</div><span style="font-size:.86em;">办公电脑采购流程</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>0.72</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:10px;border-radius:4px;"><div class="d-box d-bar" style="background:#64748b;width:72%;height:10px;border-radius:4px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><div class="d-caption">3.</div><span style="font-size:.86em;">企业 VPN 配置指南</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>0.31</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:10px;border-radius:4px;"><div class="d-box d-bar" style="background:#64748b;width:31%;height:10px;border-radius:4px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><div class="d-caption">4.</div><span style="font-size:.86em;">员工休假管理制度</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>0.12</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:10px;border-radius:4px;"><div class="d-box d-bar" style="background:#64748b;width:12%;height:10px;border-radius:4px;"></div></div></div><div class="d-caption">教学示意数据，并非真实模型输出。相似度分数不等于答案正确率。</div></div>
```

这个过程与传统数据库查询存在明显区别。

传统数据库通常根据明确条件进行筛选，例如 `WHERE status = 'active'`。而向量检索通常需要根据相关程度进行排序，返回最相关的若干条记录。

这个数量通常称为 **Top-K**。

例如，Top-3 表示返回相关程度最高的三条文档，但并不保证这三条文档一定能够回答用户的问题。

---

## 三、理解向量的两个基本属性

在学习相似度算法之前，首先需要理解向量的方向和长度。

假设存在一个二维向量：

$$
A=(3,4)
$$

它的长度为：

$$
\|A\|=\sqrt{3^2+4^2}=5
$$

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 260" width="100%">

      <path d="M45 220 H300 M45 20 V220" stroke="currentColor" opacity=".08"></path>
      <text x="45" y="238" font-size="11" text-anchor="middle" fill="currentColor">0</text>

      <path d="M45 182 H300 M83 20 V220" stroke="currentColor" opacity=".08"></path>
      <text x="83" y="238" font-size="11" text-anchor="middle" fill="currentColor">1</text>
      <text x="30" y="186" font-size="11" text-anchor="middle" fill="currentColor">1</text>

      <path d="M45 144 H300 M121 20 V220" stroke="currentColor" opacity=".08"></path>
      <text x="121" y="238" font-size="11" text-anchor="middle" fill="currentColor">2</text>
      <text x="30" y="148" font-size="11" text-anchor="middle" fill="currentColor">2</text>

      <path d="M45 106 H300 M159 20 V220" stroke="currentColor" opacity=".08"></path>
      <text x="159" y="238" font-size="11" text-anchor="middle" fill="currentColor">3</text>
      <text x="30" y="110" font-size="11" text-anchor="middle" fill="currentColor">3</text>

      <path d="M45 68 H300 M197 20 V220" stroke="currentColor" opacity=".08"></path>
      <text x="197" y="238" font-size="11" text-anchor="middle" fill="currentColor">4</text>
      <text x="30" y="72" font-size="11" text-anchor="middle" fill="currentColor">4</text>

      <path d="M45 30 H300 M235 20 V220" stroke="currentColor" opacity=".08"></path>
      <text x="235" y="238" font-size="11" text-anchor="middle" fill="currentColor">5</text>
      <text x="30" y="34" font-size="11" text-anchor="middle" fill="currentColor">5</text>

    <path d="M45 15 V220 H310" stroke="currentColor" fill="none"></path>
    <path d="M45 220 L159 220 L159 68" stroke="#94a3b8" stroke-dasharray="5 4" fill="none"></path>
    <path d="M45 220 L159 68" stroke="#2563eb" stroke-width="3.5"></path>
    <path d="M146 74 L159 68 L156 82" stroke="#2563eb" stroke-width="3" fill="none"></path>
    <circle cx="159" cy="68" r="4" fill="#2563eb"></circle>
    <text x="170" y="60" font-size="13" fill="#2563eb">A = (3, 4)</text>
    <text x="85" y="125" font-size="13" fill="#2563eb" transform="rotate(-53 85 125)">长度 = 5</text>
    <text x="100" y="213" font-size="12" fill="currentColor">3</text>
    <text x="169" y="150" font-size="12" fill="currentColor">4</text>
    <path d="M85 220 Q85 200 69 188" stroke="#d97706" stroke-width="2" fill="none"></path>
    <text x="90" y="199" font-size="13" fill="#d97706">θ</text>
    <text x="315" y="224" font-size="12" fill="currentColor">x</text>
    <text x="40" y="12" font-size="12" fill="currentColor">y</text>
  </svg><div class="d-caption">向量具有方向和长度。不同度量算法对这两个属性的关注程度不同。</div></div>
```

对于真实的 Embedding 模型，向量可能有768维、1536维甚至更多维度。虽然人类无法直接绘制高维空间，但这些数学计算仍然适用。

需要注意的是，真实 Embedding 向量的某个维度通常并不直接对应一个明确的语义属性。

## 四、三种核心向量度量算法

### 4.1 欧氏距离（Euclidean Distance）

欧氏距离是最容易理解的一种距离计算方式，它表示空间中两个点之间的直线距离。

二维空间中的计算公式：

$$
d(A,B)=\sqrt{(a_1-b_1)^2+(a_2-b_2)^2}
$$

推广到 N 维空间：

$$
d(A,B)=\sqrt{\sum_{i=1}^{n}(a_i-b_i)^2}
$$

```svg
<svg viewBox="0 0 340 220" width="100%">

      <path d="M35 190 H310 M35 20 V190" stroke="currentColor" opacity=".08"></path>

      <path d="M35 158 H310 M80 20 V190" stroke="currentColor" opacity=".08"></path>

      <path d="M35 126 H310 M125 20 V190" stroke="currentColor" opacity=".08"></path>

      <path d="M35 94 H310 M170 20 V190" stroke="currentColor" opacity=".08"></path>

      <path d="M35 62 H310 M215 20 V190" stroke="currentColor" opacity=".08"></path>

      <path d="M35 30 H310 M260 20 V190" stroke="currentColor" opacity=".08"></path>

    <path d="M35 15 V190 H320" stroke="currentColor" fill="none"></path>
    <circle cx="80" cy="158" r="6" fill="#2563eb"></circle>
    <circle cx="215" cy="62" r="6" fill="#16a34a"></circle>
    <path d="M80 158 H215 V62" stroke="#94a3b8" stroke-dasharray="4 4" fill="none"></path>
    <path d="M80 158 L215 62" stroke="#d97706" stroke-width="3"></path>
    <text x="45" y="145" font-size="12" fill="#2563eb">A (1,1)</text>
    <text x="225" y="57" font-size="12" fill="#16a34a">B (4,4)</text>
    <text x="130" y="95" font-size="13" fill="#d97706">距离 4.24</text>
    <text x="140" y="176" font-size="12" fill="currentColor">Δx = 3</text>
    <text x="224" y="120" font-size="12" fill="currentColor">Δy = 3</text>
  </svg>
```

欧氏距离的特点是距离越小，两个向量在空间中的位置越接近。完全相同的向量距离为0，距离没有固定上限。

它常用于聚类、空间距离计算以及采用 L2 距离训练或检索的向量模型。

但如果向量的长度差异很大，即使方向完全相同，欧氏距离也可能很大。

### 4.2 点积（Dot Product）

点积又称内积，在这里指常见的实数向量内积。

计算公式：

$$
A\cdot B=\sum_{i=1}^{n}a_i b_i
$$

例如：

$$
A=(1,2,3)
$$

$$
B=(4,5,6)
$$

那么：

$$
A\cdot B=1\times4+2\times5+3\times6=32
$$

点积还有一个非常重要的几何表达式：

$$
A\cdot B=\|A\|\|B\|\cos\theta
$$

这意味着点积的大小同时受到三个因素影响：向量 A 的长度、向量 B 的长度，以及两个向量之间的夹角。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">为什么点积可能偏好较长的向量？</div><svg viewBox="0 0 340 220" width="100%">
    <path d="M35 190 H320 M35 190 V15" stroke="currentColor" opacity=".5" fill="none"></path>
    <path d="M35 190 L115 110" stroke="#2563eb" stroke-width="5"></path>
    <path d="M35 190 L285 35" stroke="#d97706" stroke-width="3"></path>
    <path d="M35 190 L155 70" stroke="#16a34a" stroke-width="2" stroke-dasharray="5 4"></path>
    <circle cx="115" cy="110" r="5" fill="#2563eb"></circle>
    <circle cx="155" cy="70" r="5" fill="#16a34a"></circle>
    <circle cx="285" cy="35" r="5" fill="#d97706"></circle>
    <text x="62" y="101" font-size="12" fill="#2563eb">查询 Q</text>
    <text x="110" y="58" font-size="12" fill="#16a34a">文档 A</text>
    <text x="245" y="23" font-size="12" fill="#d97706">文档 B</text>
  </svg><div class="d-caption">虽然 A 与查询方向一致，但 B 的长度更大，仍可能获得更高的点积分数。</div></div>
```

在深度学习中，点积是一种非常基础的运算。神经网络中的矩阵乘法、Transformer 的注意力分数计算，以及许多检索系统都涉及点积。

不过，向量检索使用的点积与注意力机制中的缩放点积虽然有数学联系，却不是完全相同的业务过程。

### 4.3 余弦相似度（Cosine Similarity）

余弦相似度衡量的是两个非零向量之间的方向关系。

$$
\cos\theta=
\frac{A\cdot B}{\|A\|\|B\|}
$$

它通过除以两个向量的长度，消除了向量长度对计算结果的直接影响。

```widget
<div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
        <svg viewBox="0 0 110 105" width="100%">
          <path d="M5 55 H105 M55 5 V100" stroke="currentColor" opacity=".15"></path>
          <path d="M55 55 H99" stroke="#2563eb" stroke-width="5"></path>
          <g transform="rotate(0 55 55)">
            <path d="M55 55 H89" stroke="#16a34a" stroke-width="2.5"></path>
            <path d="M82 51 L89 55 L82 59" fill="#16a34a"></path>
          </g>
          <circle cx="55" cy="55" r="3" fill="currentColor"></circle>
          <text x="55" y="97" font-size="12" text-anchor="middle" fill="currentColor">0°</text>
        </svg>
        <div class="d-title" style="font-size:1.28em">1</div>
        <div class="d-caption">方向相同</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
        <svg viewBox="0 0 110 105" width="100%">
          <path d="M5 55 H105 M55 5 V100" stroke="currentColor" opacity=".15"></path>
          <path d="M55 55 H99" stroke="#2563eb" stroke-width="5"></path>
          <g transform="rotate(-90 55 55)">
            <path d="M55 55 H89" stroke="#16a34a" stroke-width="2.5"></path>
            <path d="M82 51 L89 55 L82 59" fill="#16a34a"></path>
          </g>
          <circle cx="55" cy="55" r="3" fill="currentColor"></circle>
          <text x="55" y="97" font-size="12" text-anchor="middle" fill="currentColor">90°</text>
        </svg>
        <div class="d-title" style="font-size:1.28em">0</div>
        <div class="d-caption">相互正交</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
        <svg viewBox="0 0 110 105" width="100%">
          <path d="M5 55 H105 M55 5 V100" stroke="currentColor" opacity=".15"></path>
          <path d="M55 55 H99" stroke="#2563eb" stroke-width="5"></path>
          <g transform="rotate(-180 55 55)">
            <path d="M55 55 H89" stroke="#16a34a" stroke-width="2.5"></path>
            <path d="M82 51 L89 55 L82 59" fill="#16a34a"></path>
          </g>
          <circle cx="55" cy="55" r="3" fill="currentColor"></circle>
          <text x="55" y="97" font-size="12" text-anchor="middle" fill="currentColor">180°</text>
        </svg>
        <div class="d-title" style="font-size:1.28em">-1</div>
        <div class="d-caption">方向相反</div>
      </div>
    </div></div>
```

余弦相似度的数学取值范围为 -1 到 1。

但在真实的语义向量空间中，负数不一定代表语义相反，0也不一定代表文本完全无关。具体分数的业务含义取决于模型训练方式及数据分布。

另外，零向量没有明确方向，因此不能直接计算余弦相似度。

---

## 五、交互实验：三种算法究竟有什么区别？

下面是一个可以直接操作的向量实验。你可以调整向量 B 的方向和长度，观察三种计算结果如何变化。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">向量相似度实验室</div><div class="d-row" style="flex-wrap:wrap;align-items:center;"><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#2563eb;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;"></div><div class="d-caption">向量 A = (2, 0)</div></div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#16a34a;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;"></div><div class="d-caption">向量 B</div></div></div><svg viewBox="0 0 340 250" width="100%">

      <path d="M62 10 V240 M45 17 H295" stroke="currentColor" opacity=".07"></path>

      <path d="M89 10 V240 M45 44 H295" stroke="currentColor" opacity=".07"></path>

      <path d="M116 10 V240 M45 71 H295" stroke="currentColor" opacity=".07"></path>

      <path d="M143 10 V240 M45 98 H295" stroke="currentColor" opacity=".07"></path>

      <path d="M170 10 V240 M45 125 H295" stroke="currentColor" opacity=".07"></path>

      <path d="M197 10 V240 M45 152 H295" stroke="currentColor" opacity=".07"></path>

      <path d="M224 10 V240 M45 179 H295" stroke="currentColor" opacity=".07"></path>

      <path d="M251 10 V240 M45 206 H295" stroke="currentColor" opacity=".07"></path>

      <path d="M278 10 V240 M45 233 H295" stroke="currentColor" opacity=".07"></path>

    <path d="M20 125 H320 M170 10 V240" stroke="currentColor" opacity=".35"></path>
    <path d="M170 125 H224" stroke="#2563eb" stroke-width="4"></path>
    <path d="M216 120 L224 125 L216 130" fill="#2563eb"></path>
    <path d="M170 125 L240.14805770653953 84.5" stroke="#16a34a" stroke-width="3.5"></path>
    <g transform="translate(240.14805770653953 84.5) rotate(-30)">
      <path d="M-8 -5 L0 0 L-8 5" fill="#16a34a"></path>
    </g>
    <path d="M224 125 L240.14805770653953 84.5" stroke="#d97706" stroke-dasharray="5 4" stroke-width="1.8"></path>

      <path d="M197 125 A27 27 0 0 0 193.38268590217984 111.5" stroke="#9333ea" stroke-width="1.5" fill="none"></path>

    <text x="232" y="140" font-size="12" fill="#2563eb">A</text>
    <text x="248.14805770653953" y="76.5" font-size="12" fill="#16a34a">B</text>
    <text x="175" y="141" font-size="10" fill="currentColor">O</text>
    <text x="315" y="118" font-size="10" fill="currentColor">x</text>
    <text x="177" y="14" font-size="10" fill="currentColor">y</text>
  </svg><div class="d-row" style=""><span class="d-label">向量夹角</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>30°</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">30</span></div><input type="range" class="d-slider-input" min="0" max="180" step="5" value="30" style="--fill:16.67%" data-sid="c1" aria-label="滑块"/><div class="d-slider-marks"><span class="d-slider-mark" style="left:0%">0°</span><span class="d-slider-mark" style="left:50%">90°</span><span class="d-slider-mark" style="left:100%">180°</span></div></div><div class="d-row" style=""><span class="d-label">向量 B 的长度</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3.0</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">3</span></div><input type="range" class="d-slider-input" min="0.5" max="4" step="0.1" value="3" style="--fill:71.43%" data-sid="c2" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-caption">余弦相似度</div>
      <div class="d-title" style="font-size:1.28em">0.866</div>
    </div><div class="d-grid-item">
      <div class="d-caption">点积</div>
      <div class="d-title" style="font-size:1.28em">5.196</div>
    </div><div class="d-grid-item">
      <div class="d-caption">欧氏距离</div>
      <div class="d-title" style="font-size:1.28em">1.615</div>
    </div></div><div class="d-caption">向量 B = (2.598, 1.500)</div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p">保持夹角不变，只调整向量长度，观察哪个指标始终不变。</p></div><button class="d-btn d-btn-outline d-btn-block" type="button"  data-bsid="b3">重置实验</button></div>
```

建议你重点观察夹角为0°时的情况。

这能够帮助你理解为什么两个方向完全一致的向量，可能具有不同的点积和欧氏距离，却拥有相同的余弦相似度。

## 六、向量归一化是什么？

向量归一化（Normalization）是向量检索系统中非常重要的一个概念。

这里主要讨论 L2 归一化，即在不改变向量方向的前提下，将非零向量的长度转换为1。

假设：

$$
A=(3,4)
$$

其长度为5，归一化后：

$$
\hat A=\frac{A}{\|A\|}=(0.6,0.8)
$$

此时：

$$
\|\hat A\|=\sqrt{0.6^2+0.8^2}=1
$$

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">归一化前后对比</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <strong>归一化前</strong>
        <svg viewBox="0 0 160 170" width="100%">
          <path d="M20 150 H150 M20 150 V10" stroke="currentColor" opacity=".4"></path>
          <path d="M20 150 L110 30" stroke="#2563eb" stroke-width="3"></path>
          <path d="M100 35 L110 30 L108 42" fill="#2563eb"></path>
          <path d="M20 150 L110 150 L110 30" stroke="currentColor" opacity=".2" stroke-dasharray="4 4" fill="none"></path>
          <text x="80" y="18" font-size="12" fill="#2563eb">(3, 4)</text>
          <text x="38" y="85" font-size="12" fill="#2563eb">长度 5</text>
        </svg>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <strong>归一化后</strong>
        <svg viewBox="0 0 160 170" width="100%">
          <path d="M20 150 H150 M20 150 V10" stroke="currentColor" opacity=".4"></path>
          <path d="M20 150 L110 30" stroke="currentColor" opacity=".15" stroke-dasharray="4 4"></path>
          <path d="M20 150 L38 126" stroke="#16a34a" stroke-width="3"></path>
          <circle cx="20" cy="150" r="30" stroke="#16a34a" stroke-dasharray="3 3" fill="none" opacity=".5"></circle>
          <text x="45" y="117" font-size="12" fill="#16a34a">(0.6, 0.8)</text>
          <text x="45" y="135" font-size="11" fill="#16a34a">长度 1</text>
        </svg>
      </div>
    </div></div><div class="d-caption">使用相同坐标比例绘制。归一化改变向量长度，不改变方向。</div></div>
```

### 6.1 为什么归一化后可以用点积代替余弦相似度？

因为两个向量归一化之后：

$$
\|\hat A\|=\|\hat B\|=1
$$

代入余弦相似度公式：

$$
\cos\theta=
\frac{\hat A\cdot\hat B}{1\times1}
=\hat A\cdot\hat B
$$

因此，对于单位向量，点积与余弦相似度在数学上相等。

### 6.2 欧氏距离与余弦相似度的关系

对于单位向量：

$$
\|\hat A-\hat B\|^2
=\|\hat A\|^2+\|\hat B\|^2-2\hat A\cdot\hat B
$$

因为两个向量的长度均为1，所以：

$$
d^2=2-2\cos\theta
$$

这个公式告诉我们，对于经过 L2 归一化的非零向量：

- 余弦相似度越大，点积越大。
- 余弦相似度越大，欧氏距离越小。
- 使用这三种指标进行精确排序时，理论上的排序结果一致，忽略并列和数值误差。

但是，如果向量没有归一化，这个结论就不一定成立。

### 6.3 是不是所有 Embedding 都应该归一化？

不是。

某些模型的训练目标可能有意利用向量长度携带的信息。如果擅自归一化，就可能丢失这部分信息，导致检索效果下降。

在真实项目中，应当首先确认 Embedding 模型推荐的相似度计算方式，再配置向量数据库，而不是默认所有模型都使用余弦相似度。

---

## 七、不同算法如何影响检索结果？

我们构造一个简单的检索任务。

查询向量：

$$
Q=(1,1)
$$

三个候选文档向量：

| 文档 | 向量 |
|---|---|
| A | (1, 1) |
| B | (10, 8) |
| C | (1, 0) |

分别计算三种度量方式：

| 文档 | 余弦相似度 ↑ | 点积 ↑ | 欧氏距离 ↓ |
|---|---|---|---|
| A | 1.000 | 2 | 0.000 |
| B | 0.994 | 18 | 11.402 |
| C | 0.707 | 1 | 1.000 |

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">交互式检索排序实验</div><div class="d-seg" data-sid="c1"><button class="d-seg-btn sel" type="button" data-sid="c1" data-val="cosine">余弦</button><button class="d-seg-btn" type="button" data-sid="c1" data-val="dot">点积</button><button class="d-seg-btn" type="button" data-sid="c1" data-val="distance">欧氏距离</button></div><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>对查询和文档向量进行 L2 归一化</span></label><hr class="d-divider"/><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:36px;height:36px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><p class="d-p"><strong>1</strong></p></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>文档 A</strong></p><div class="d-caption">[1, 1]</div></div><div class="d-title" style="font-size:1.14em">1.0000</div></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:36px;height:36px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><p class="d-p"><strong>2</strong></p></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>文档 B</strong></p><div class="d-caption">[10, 8]</div></div><div class="d-title" style="font-size:1.14em">0.9939</div></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:36px;height:36px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><p class="d-p"><strong>3</strong></p></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>文档 C</strong></p><div class="d-caption">[1, 0]</div></div><div class="d-title" style="font-size:1.14em">0.7071</div></div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><span class="d-cond" data-cond="normalized" data-on="0"><span class="d-cond-t" style="display:none"><p class="d-p">归一化后，三种算法均得到 A → B → C 的排序结果。</p><p class="d-p">点积受到向量长度影响，因此长度较大的 B 排在第一位。</p><p class="d-p">欧氏距离衡量空间位置差异，排序结果为 A → C → B。</p></span><span class="d-cond-f" style="display:inline"><p class="d-p">余弦相似度关注向量方向，排序结果为 A → B → C。</p></span></span></div></div>
```

这个实验揭示了一个非常重要的工程问题：

**即使使用同一个 Embedding 模型和同一批文档，只要改变向量检索的度量方式，就可能改变最终检索结果。**

因此，度量方式也应该纳入系统配置管理和回归评测范围。

---

## 八、企业案例：IT 知识库检索服务

假设我们正在开发企业内部 IT 助手。系统中已经存储了10万条知识库文档片段。

当员工询问“电脑无法开机怎么办”时，系统需要执行以下流程。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">员工提交问题</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>身份认证与权限检查</strong></p><div class="d-caption">确定可访问的文档范围</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-center" style="background:#2563eb12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;">🖥️</span>
        <strong>查询向量</strong>
        <div class="d-caption">Embedding 模型</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="background:#16a34a12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;">🗄️</span>
        <strong>文档向量</strong>
        <div class="d-caption">授权范围内的索引</div>
      </div>
    </div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#9333ea12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>相似度计算与 Top-K 排序</strong></p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">相关性评估与证据检查</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-center" style="background:#16a34a12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <strong>证据充分</strong>
        <div class="d-caption">组织答案并引用来源</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="background:#d9770612;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <strong>证据不足</strong>
        <div class="d-caption">继续检索或转人工</div>
      </div>
    </div></div></div>
```

### 8.1 Agent 应该做什么？

Agent 可以理解员工的问题、选择合适的检索工具、根据检索结果决定是否继续查询，并结合可信资料组织回答。

但是，Agent 不应该绕过权限检查、将相似度分数当成事实正确率，或者根据检索到的维修文档擅自执行涉及设备管理权限的操作。

向量检索服务应该负责检索，业务系统应该负责授权，Agent 应该负责在允许的边界内协调任务。

### 8.2 相似度超过0.8就可以直接回答吗？

不可以直接这样规定。

假设某个模型对五条查询产生以下结果：

| 查询 | 最高相似度 | 实际是否相关 |
|---|---|---|
| 电脑无法开机 | 0.94 | 是 |
| 如何申请年假 | 0.88 | 是 |
| 如何撤销报销 | 0.86 | 否 |
| VPN 认证失败 | 0.76 | 是 |
| 今天食堂吃什么 | 0.42 | 否 |

这些是假设的教学数据。

如果简单设置0.8为阈值，就会错误接受第三条结果，同时拒绝第四条正确结果。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">企业检索阈值实验</div><div class="d-row" style=""><span class="d-label">最低相似度阈值</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>0.80</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">0.8</span></div><input type="range" class="d-slider-input" min="0" max="1" step="0.01" value="0.8" style="--fill:80.00%" data-sid="c1" aria-label="滑块"/></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">电脑无法开机</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.94</span><span class="d-icon" style="color:#16a34a;">✅</span></div><div class="d-box d-bar" style="background:var(--d-track);height:9px;border-radius:4px;"><div class="d-box d-bar" style="background:#16a34a;width:94%;height:9px;border-radius:4px;"></div></div><div class="d-caption">接受 · 实际相关</div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">如何申请年假</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.88</span><span class="d-icon" style="color:#16a34a;">✅</span></div><div class="d-box d-bar" style="background:var(--d-track);height:9px;border-radius:4px;"><div class="d-box d-bar" style="background:#16a34a;width:88%;height:9px;border-radius:4px;"></div></div><div class="d-caption">接受 · 实际相关</div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">如何撤销报销</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.86</span><span class="d-icon" style="color:#dc2626;">✅</span></div><div class="d-box d-bar" style="background:var(--d-track);height:9px;border-radius:4px;"><div class="d-box d-bar" style="background:#dc2626;width:86%;height:9px;border-radius:4px;"></div></div><div class="d-caption">接受 · 实际不相关</div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">VPN 认证失败</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.76</span><span class="d-icon" style="color:#dc2626;">❌</span></div><div class="d-box d-bar" style="background:var(--d-track);height:9px;border-radius:4px;"><div class="d-box d-bar" style="background:#dc2626;width:76%;height:9px;border-radius:4px;"></div></div><div class="d-caption">拒绝 · 实际相关</div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">今天食堂吃什么</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.42</span><span class="d-icon" style="color:#16a34a;">❌</span></div><div class="d-box d-bar" style="background:var(--d-track);height:9px;border-radius:4px;"><div class="d-box d-bar" style="background:#16a34a;width:42%;height:9px;border-radius:4px;"></div></div><div class="d-caption">拒绝 · 实际不相关</div></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">精确率 Precision</div>
      <div class="d-title" style="font-size:1.28em">67%</div>
    </div><div class="d-grid-item">
      <div class="d-caption">召回率 Recall</div>
      <div class="d-title" style="font-size:1.28em">67%</div>
    </div><div class="d-grid-item">
      <div class="d-caption">错误接受</div>
      <div class="d-title" style="font-size:1.28em">1 条</div>
    </div></div><div class="d-caption">教学模拟数据，仅用于展示阈值与精确率、召回率之间的关系，不代表真实模型性能。</div></div>
```

企业应该通过真实业务标注数据，选择适合自身场景的阈值。

对于高风险业务，例如财务制度、法律合规和审批权限，还应增加规则校验、证据核查以及必要的人工审核。

---

## 九、代码实践：实现向量相似度检索模块

今天继续采用无框架的方式开发。

### 9.1 环境要求

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 网络连接 | 不需要 |
| 实际测试环境 | Python 3.13.5 |
| 模型输入 | 人工构造的 Mock 向量 |

本次不调用真实 Embedding API，目的是独立验证检索算法的数学逻辑，避免模型输出差异干扰实验。

### 9.2 完整源码

文件：`day30.py`

```python
import math

def metrics(a, b):
    """计算两组非零向量的三种度量。"""

    if (
        not a
        or len(a) != len(b)
        or not all(
            math.isfinite(x)
            for x in a + b
        )
    ):
        raise ValueError("invalid vectors")

    dot = math.fsum(
        x * y for x, y in zip(a, b)
    )

    na = math.hypot(*a)
    nb = math.hypot(*b)

    if not na or not nb:
        raise ValueError("zero vector")

    return {
        "cosine": dot / (na * nb),
        "dot": dot,
        "distance": math.dist(a, b)
    }

def rank(q, docs, metric):
    """根据指定的度量方式排序。"""

    if metric not in (
        "cosine", "dot", "distance"
    ):
        raise ValueError("invalid metric")

    return sorted(
        (
            (name, metrics(q, v)[metric])
            for name, v in docs.items()
        ),
        key=lambda x: x[1],
        reverse=metric != "distance"
    )

if __name__ == "__main__":

    docs = {
        "A": [1, 1],
        "B": [10, 8],
        "C": [1, 0]
    }

    for m in ("cosine", "dot", "distance"):
        print(m, rank([1, 1], docs, m))

    # 1. 余弦相似度排序
    assert rank(
        [1, 1], docs, "cosine"
    )[0][0] == "A"

    # 2. 点积排序
    assert rank(
        [1, 1], docs, "dot"
    )[0][0] == "B"

    # 3. 欧氏距离排序
    assert rank(
        [1, 1], docs, "distance"
    )[0][0] == "A"

    # 4. 正交向量
    assert math.isclose(
        metrics([1, 0], [0, 1])["cosine"],
        0
    )

    # 5-7. 非法输入检查
    for a, b in [
        ([0, 0], [1, 1]),
        ([1], [1, 2]),
        ([float("nan")], [1])
    ]:
        try:
            metrics(a, b)
        except ValueError:
            pass
        else:
            raise AssertionError(
                "invalid input accepted"
            )

    print("7 checks passed")
```

### 9.3 启动程序

按上文步骤创建代码文件后将以上代码保存为 `day30.py`，在终端执行：

```bash
python3 day30.py
```

### 9.4 实际测试结果

7 / 7 项检查通过

本次已实际执行 Python 源码

---

余弦相似度排序

PASS

点积排序

PASS

欧氏距离排序

PASS

正交向量计算

PASS

零向量异常处理

PASS

维度不一致处理

PASS

NaN 非法数值处理

PASS

实际运行结果整理如下：

```text
cosine:
A  1.000000
B  0.993884
C  0.707107

dot:
B  18.0
A  2.0
C  1.0

distance:
A  0.0
C  1.0
B  11.401754

7 checks passed
```

由于浮点数计算误差，实际输出中 A 的余弦相似度可能为 `0.9999999999999998`，而不是严格的1。

这也是为什么浮点数测试通常需要使用 `math.isclose()` 或允许一定误差，而不是直接进行相等判断。

### 9.5 当前实现距离生产环境还有多远？

当前代码属于教学级实现，已经能够正确演示三种度量方式及排序差异，但没有实现真实模型接入、向量数据库、权限过滤、大规模索引及性能优化。

此外，为了简化教学，代码统一拒绝零向量。实际上，零向量可以参与欧氏距离和点积计算，只是不能参与余弦相似度计算。生产代码可以根据不同度量方式分别处理，并增加极端浮点数值范围检查。

---

## 十、大规模向量检索为什么需要专门的数据库？

假设企业有100万条文档向量，每条向量768维。

如果采用暴力检索，每次查询都需要与100万条向量进行比较。

对于点积计算，仅乘法操作就大约需要：

$$
1,000,000\times768
=768,000,000
$$

即7.68亿次乘法，此外还有求和、数据读取、排序等操作。

向量检索计算规模估算
文档向量数量

- 1万

- 10万

- 100万

- 1000万

向量维度

- 384

- 768

- 1536

- 3072

---

单次暴力点积检索的乘法数量
次
原始 Float32 向量大小
GiB
这是理论计算规模，不是实际运行耗时。实际性能取决于硬件、内存带宽、并行计算、索引和实现方式。

为了降低大规模检索的成本，工程上经常采用 ANN（Approximate Nearest Neighbor，近似最近邻搜索）技术。

例如 HNSW、IVF 等索引方法，可以通过不同的搜索策略减少需要比较的候选向量数量，在检索速度、内存开销与召回率之间进行权衡。

我们将在第32课系统学习向量数据库及其索引机制。

## 十一、三种度量方式如何选择？

| 对比维度 | 余弦相似度 | 点积 | 欧氏距离 |
|---|---|---|---|
| 关注重点 | 方向 | 方向与长度 | 空间位置 |
| 排序方向 | 降序 | 降序 | 升序 |
| 数学范围 | [-1,1] | 无固定范围 | [0,+∞) |
| 受长度影响 | 否 | 是 | 是 |
| 单位向量排序 | 等价 | 等价 | 等价 |
| 常见应用 | 文本语义检索 | 检索、推荐 | 聚类、距离检索 |

工程上的选择优先级应该是：首先遵循模型的训练目标和官方使用规范，其次确认向量索引的度量配置，最后通过业务评测数据验证检索效果。

不要仅凭算法名称或者某几个成功的案例决定生产系统的配置。

## 十二、本课知识结构

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:#2563eb12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">向量相似度</div><div class="d-caption">衡量向量之间的关系</div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style=""><div class="d-box d-bar" style="background:#2563eb;width:4px;height:19px;border-radius:999px;"></div><p class="d-p"><strong>数学基础</strong></p></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item">
            <div class="d-box d-center" style="background:#2563eb12;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">向量长度</span>
            </div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#2563eb12;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">向量方向</span>
            </div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#2563eb12;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">向量夹角</span>
            </div>
          </div></div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style=""><div class="d-box d-bar" style="background:#9333ea;width:4px;height:19px;border-radius:999px;"></div><p class="d-p"><strong>核心算法</strong></p></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item">
            <div class="d-box d-center" style="background:#9333ea12;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">余弦相似度</span>
            </div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#9333ea12;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">点积</span>
            </div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#9333ea12;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">欧氏距离</span>
            </div>
          </div></div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style=""><div class="d-box d-bar" style="background:#d97706;width:4px;height:19px;border-radius:999px;"></div><p class="d-p"><strong>预处理</strong></p></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item">
            <div class="d-box d-center" style="background:#d9770612;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">L2归一化</span>
            </div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#d9770612;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">维度校验</span>
            </div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#d9770612;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">零向量处理</span>
            </div>
          </div></div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style=""><div class="d-box d-bar" style="background:#16a34a;width:4px;height:19px;border-radius:999px;"></div><p class="d-p"><strong>检索策略</strong></p></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item">
            <div class="d-box d-center" style="background:#16a34a12;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">Top-K</span>
            </div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#16a34a12;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">阈值过滤</span>
            </div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#16a34a12;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">候选排序</span>
            </div>
          </div></div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style=""><div class="d-box d-bar" style="background:#64748b;width:4px;height:19px;border-radius:999px;"></div><p class="d-p"><strong>企业工程</strong></p></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item">
            <div class="d-box d-center" style="background:#64748b12;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">权限控制</span>
            </div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#64748b12;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">质量评测</span>
            </div>
          </div><div class="d-grid-item">
            <div class="d-box d-center" style="background:#64748b12;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">ANN索引</span>
            </div>
          </div></div></div></div>
```

如果将上一课和今天的课程结合起来，我们已经初步掌握了语义检索的两个核心组成部分：Embedding 负责学习和生成向量表示，相似度算法负责比较向量并进行排序。

## 十三、课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第30课作业验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/6</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：手工计算三种向量度量**
      <div class="d-caption">使用本课 Q、A、B、C 四个向量进行计算，与程序结果误差小于0.001。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行 Python 实践程序**
      <div class="d-caption">7项检查全部通过，保留终端运行结果。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：实现 L2 归一化函数**
      <div class="d-caption">归一化后的非零向量长度约等于1，零向量有明确异常处理。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：扩充检索候选集**
      <div class="d-caption">新增至少5条向量，对比归一化前后的三种排序结果并解释原因。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：建立业务检索评测集**
      <div class="d-caption">构造至少10条带正确文档标注的查询，比较不同策略的Top-1命中率。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：研究真实模型的检索配置**
      <div class="d-caption">选择一个Embedding模型，查阅其官方文档，确认推荐的度量方式和归一化要求。</div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-copy-text="第30课作业记录
- [ ] 手工计算三种向量度量：使用本课 Q、A、B、C 四个向量进行计算，与程序结果误差小于0.001。
- [ ] 运行 Python 实践程序：7项检查全部通过，保留终端运行结果。
- [ ] 实现 L2 归一化函数：归一化后的非零向量长度约等于1，零向量有明确异常处理。
- [ ] 扩充检索候选集：新增至少5条向量，对比归一化前后的三种排序结果并解释原因。
- [ ] 建立业务检索评测集：构造至少10条带正确文档标注的查询，比较不同策略的Top-1命中率。
- [ ] 研究真实模型的检索配置：选择一个Embedding模型，查阅其官方文档，确认推荐的度量方式和归一化要求。">复制作业记录</button></div>
```

## 十四、课后自测

提交自测

## 十五、参考学习资料

| 资料 | 学习重点 |
|---|---|
| [Introduction to Information Retrieval — Stanford](https://nlp.stanford.edu/IR-book/html/htmledition/dot-products-1.html) | 向量空间检索与点积 |
| [Faiss — MetricType and distances](https://github.com/facebookresearch/faiss/wiki/MetricType-and-distances) | 向量度量与归一化 |
| [Python math 标准库文档](https://docs.python.org/3/library/math.html) | 数学计算与浮点数处理 |

本课主要依据稳定的数学定义展开，并实际执行了 Python 实践代码。上述参考资料本次未在线逐页复核；由于实践不涉及第三方 SDK，因此不存在未经核实的模型 API 版本依赖。

## 参考答案

| 题号 | 答案 | 核心知识点 |
|---|---|---|
| 1 | B | 余弦相似度与向量方向 |
| 2 | C | 点积与向量长度 |
| 3 | A | 归一化后的度量关系 |
| 4 | B | 相似度不等于正确率 |
| 5 | D | 零向量异常处理 |
