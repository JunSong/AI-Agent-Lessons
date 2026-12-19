---
lesson: 32
week: 5
day: 4
title: "向量数据库：百万级向量如何实现快速检索？"
duration: "65分钟"
license: CC-BY-NC-SA-4.0
---
# 第 32 课：向量数据库：百万级向量如何实现快速检索？
```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">W5 · Day4｜企业知识库与 RAG</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计学习时间：65分钟</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>32 / 84</strong></p></div>
```

38.1% · 推送进度不等于实际学习进度

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">📄</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="sandbox:/mnt/data/Day32-向量数据库.md" target="_blank" rel="noopener">下载本课完整 Markdown 文档</a></strong></p><div class="d-caption">包含 YAML 元数据、Mermaid 图解、源码、作业及答案</div></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="sandbox:/mnt/data/day32.py" target="_blank" rel="noopener">下载 Python 实践源码</a></strong></p><div class="d-caption">已实际运行，3项基础测试全部通过</div></div></div>
```

前面三节课，我们已经学习了 Embedding、向量相似度和 Chunking。

现在假设我们已经将一家企业的所有知识文档处理完毕，生成了1000万个向量。

每当员工提出一个问题，难道系统都要将问题向量与这1000万个向量逐一进行相似度计算吗？

如果同时有1000名员工使用知识库，系统又该如何处理？

这就是今天要解决的工程问题。

## 一、学习目标

- 理解向量数据库的底层作用，以及它与传统关系型数据库的区别。
- 掌握精确搜索、ANN、HNSW、IVF 的基本原理和适用场景。
- 从零实现一个支持租户过滤、相似度排序和 Top-K 检索的向量存储原型。

| 学习内容 | 预计时间 |
|---|---|
| 向量数据库基础与精确搜索 | 15分钟 |
| ANN、HNSW、IVF 原理 | 20分钟 |
| 企业架构与选型 | 10分钟 |
| Python 实践 | 15分钟 |
| 作业与自测 | 5分钟 |

## 二、什么是向量数据库？

### 2.1 向量数据库是为了解决什么问题？

传统数据库主要解决结构化数据的存储、查询、更新等问题。

例如，在 MySQL 中查询员工：

```sql
SELECT *
FROM employees
WHERE department = '技术部'
AND salary > 20000;
```

查询条件是明确的，数据库知道哪些记录符合条件。

但是，如果员工提出这样一个问题：

> 公司允许员工在家办公吗？

知识库中的原文可能是：

> 经部门负责人批准，员工可采用远程办公方式开展工作。

这两段文字没有完全相同的关键词，但表达了相关的语义。

Embedding 可以将两段文字转换为向量，再通过向量相似度判断它们之间的相关性。

而向量数据库负责高效地存储和检索这些向量及相关数据。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">传统查询与向量查询</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-center" style="background:#2563eb10;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
        <strong>传统数据库查询</strong>
        <div class="d-caption">查询明确的字段条件</div>
      </div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">部门 = 技术部</span></div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);">

          <div class="d-row" style="">
            <span style="font-size:.86em;">张三 · 技术部</span>
            <div style="flex:1;min-width:4px"></div>
            <span class="d-icon" style="color:#16a34a;">✓</span>
          </div>

          <div class="d-row" style="">
            <span style="font-size:.86em;">李四 · 财务部</span>
            <div style="flex:1;min-width:4px"></div>
            <span class="d-icon" style="color:var(--d-t2);">✕</span>
          </div>

          <div class="d-row" style="">
            <span style="font-size:.86em;">王五 · 技术部</span>
            <div style="flex:1;min-width:4px"></div>
            <span class="d-icon" style="color:#16a34a;">✓</span>
          </div>

      </div>
      <div class="d-caption">根据条件匹配记录</div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="background:#9333ea10;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
        <strong>向量数据库查询</strong>
        <div class="d-caption">查询向量空间中的近邻</div>
      </div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">能否在家办公？</span></div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <svg viewBox="0 0 160 133" width="100%">
        <rect x="2" y="2" width="156" height="129" rx="6" fill="#94a3b810"></rect>
        <circle cx="52" cy="48" r="30" fill="#16a34a10" stroke="#16a34a" stroke-dasharray="4 3"></circle>

          <circle cx="30" cy="30" r="4" fill="#16a34a"></circle>

          <circle cx="43" cy="65" r="4" fill="#16a34a"></circle>

          <circle cx="67" cy="36" r="4" fill="#16a34a"></circle>

          <circle cx="74" cy="58" r="4" fill="#16a34a"></circle>

          <circle cx="112" cy="90" r="4" fill="#94a3b8"></circle>

          <circle cx="130" cy="42" r="4" fill="#94a3b8"></circle>

          <circle cx="104" cy="113" r="4" fill="#94a3b8"></circle>

          <circle cx="20" cy="108" r="4" fill="#94a3b8"></circle>

          <circle cx="140" cy="116" r="4" fill="#94a3b8"></circle>

        <path d="M52 40 L60 48 L52 56 L44 48 Z" fill="#d97706"></path>
        <text x="52" y="15" font-size="9" fill="currentColor" text-anchor="middle">语义近邻</text>
      </svg>
      <div class="d-caption">根据相似度排序记录</div>
    </div></div><div class="d-caption">两种查询能力并不互斥，关系型数据库也可以通过扩展支持向量检索。</div></div>
```

### 2.2 向量数据库里面存储的是什么？

一个典型的企业知识库向量记录，可以包含以下内容：

```json
{
  "id": "chunk-001",
  "vector": [0.12, -0.35, 0.81, 0.23],
  "text": "员工可申请远程办公。",
  "metadata": {
    "document_id": "employee-handbook",
    "section": "办公制度",
    "tenant_id": "company-a",
    "version": "3.0",
    "active": true
  }
}
```

这里使用4维向量进行教学演示，真实 Embedding 模型通常具有更高的向量维度。

向量数据库的核心组成可以分为以下几部分。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">向量数据库</div></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border" style="background:#2563eb10;border-radius:6px;padding:calc(var(--d-unit) * 3);">
          <span class="d-icon" style="font-size:1.5em;">🔢</span>
          **向量存储**
          <div class="d-caption">保存高维数值向量</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="background:#9333ea10;border-radius:6px;padding:calc(var(--d-unit) * 3);">
          <span class="d-icon" style="font-size:1.5em;">🔗</span>
          **向量索引**
          <div class="d-caption">加速近邻候选查找</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="background:#16a34a10;border-radius:6px;padding:calc(var(--d-unit) * 3);">
          <span class="d-icon" style="font-size:1.5em;">🗄️</span>
          **元数据存储**
          <div class="d-caption">文档、版本、租户、权限</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="background:#d9770610;border-radius:6px;padding:calc(var(--d-unit) * 3);">
          <span class="d-icon" style="font-size:1.5em;">🔍</span>
          **查询引擎**
          <div class="d-caption">过滤、距离计算、Top-K</div>
        </div>
      </div></div></div>
```

需要特别区分三个概念：

| 组件 | 职责 |
|---|---|
| Embedding 模型 | 将文本转换成向量 |
| 向量数据库 | 存储、索引和检索向量 |
| 大语言模型 | 根据问题和检索证据生成答案 |

向量数据库本身通常不负责理解企业业务，也不负责生成最终答案。

## 三、精确向量搜索是怎么工作的？

### 3.1 最简单的方式：暴力搜索

假设数据库只有5条记录，用户查询经过 Embedding 后得到向量 Q。

系统可以计算 Q 与每条记录的余弦相似度，然后进行排序。

Brute-force Search 精确搜索

**查询向量 Q**

```widget
<div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span><div class="d-caption">逐条计算相似度</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-box" style="width:130px;padding:0;margin:0;"><span style="font-size:.86em;"></span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:12px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="height:12px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;"></span></div>
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-box" style="width:130px;padding:0;margin:0;"><span style="font-size:.86em;"></span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:12px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="height:12px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;"></span></div>
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-box" style="width:130px;padding:0;margin:0;"><span style="font-size:.86em;"></span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:12px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="height:12px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;"></span></div>
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-box" style="width:130px;padding:0;margin:0;"><span style="font-size:.86em;"></span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:12px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="height:12px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;"></span></div>
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-box" style="width:130px;padding:0;margin:0;"><span style="font-size:.86em;"></span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:12px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="height:12px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;"></span></div>
```

排序并返回 Top-2

**V1：0.96　V3：0.92**

相似度为教学假设值。

这种方法也被称为 Exact Nearest Neighbor Search，即精确最近邻搜索。

它的优点是不会因为近似索引而遗漏真正的最近邻，可以作为其他检索算法的评测基准。

但它存在明显的规模问题。

### 3.2 为什么数据量大了之后会变慢？

假设数据库有 N 条向量，每条向量有 d 个维度。

计算全部向量相似度的时间复杂度通常为：

$$
O(Nd)
$$

如果使用全量排序，还需要额外的排序开销；使用 Top-K 堆等方法可以减少这部分开销。

以768维向量为例：

| 向量数量 | 单次全量搜索的维度处理规模 |
|---|---|
| 1,000 | 76.8万 |
| 10,000 | 768万 |
| 100,000 | 7,680万 |
| 1,000,000 | 7.68亿 |
| 10,000,000 | 76.8亿 |

这不是实际 CPU 指令数或响应时间，而是用于理解计算规模的近似指标。

```chart
{"chartType":"bar","xKey":"count","series":[{"dataKey":"work","label":"维度处理规模","valueFormat":"compact"}],"data":[{"count":"1万","work":7680000},{"count":"10万","work":76800000},{"count":"100万","work":768000000},{"count":"1000万","work":7680000000}]}
```

当然，精确搜索也可以通过 SIMD、GPU、批量计算等技术进行优化。因此不能简单地认为数据量达到某个固定阈值，就一定要使用近似搜索。

## 四、向量存储到底需要多少内存？

每个 float32 数值占用4字节。

如果有100万个768维向量，仅原始向量所需的空间为：

$$
1,000,000\times768\times4
$$

即3.072 GB，约2.86 GiB。

下面可以自行调整向量数量和维度，观察企业知识库的存储规模。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">向量存储容量计算器</div><div class="d-row" style=""><span class="d-label">向量数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>1,000,000</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">1000000</span></div><input type="range" class="d-slider-input" min="100000" max="10000000" step="100000" value="1000000" style="--fill:9.09%" data-sid="c1" aria-label="滑块"/></div><span class="d-label">向量维度</span><div class="d-seg" data-sid="c2"><button class="d-seg-btn" type="button" data-sid="c2" data-val="384">384</button><button class="d-seg-btn sel" type="button" data-sid="c2" data-val="768">768</button><button class="d-seg-btn" type="button" data-sid="c2" data-val="1536">1536</button><button class="d-seg-btn" type="button" data-sid="c2" data-val="3072">3072</button></div><span class="d-label">数值存储格式</span><div class="d-radiogroup" data-rgid="c3" data-value="4" style="display:flex;flex-direction:row;gap:8px;flex-wrap:wrap;"><label class="d-choice d-radio" data-rval="4"><span class="d-radio-dot"></span><span>float32</span></label><label class="d-choice d-radio" data-rval="2"><span class="d-radio-dot"></span><span>float16</span></label><label class="d-choice d-radio" data-rval="1"><span class="d-radio-dot"></span><span>int8</span></label></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">原始向量容量</div>
      <div class="d-title" style="font-size:1.55em">3.072 GB</div>
    </div><div class="d-grid-item">
      <div class="d-caption">二进制容量</div>
      <div class="d-title" style="font-size:1.55em">2.86 GiB</div>
    </div></div><div class="d-caption">不包含索引、正文、元数据、副本和量化辅助数据。降低数值精度可能影响检索质量。</div></div>
```

这也是为什么企业知识库不能只考虑 LLM 的 Token 成本，还需要考虑 Embedding、向量存储、索引构建和检索资源成本。

## 五、ANN：近似最近邻搜索

### 5.1 为什么允许搜索结果不完全精确？

ANN 的全称是 Approximate Nearest Neighbor，即近似最近邻搜索。

它的核心思想是：

**不必遍历所有向量，而是通过提前建立的索引结构，优先寻找最有可能与查询向量相近的候选记录。**

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <strong>精确搜索</strong>
      <svg viewBox="0 0 160 170" width="100%">

          <line x1="80" y1="78" x2="12" y2="21" stroke="#2563eb" opacity=".17"></line>
          <circle cx="12" cy="21" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="31.56448003223947" y2="12.503118980717145" stroke="#2563eb" opacity=".17"></line>
          <circle cx="31.56448003223947" cy="12.503118980717145" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="48.8823380072043" y2="11.078138274818329" stroke="#2563eb" opacity=".17"></line>
          <circle cx="48.8823380072043" cy="11.078138274818329" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="70.64847394096702" y2="20.761021719902196" stroke="#2563eb" opacity=".17"></line>
          <circle cx="70.64847394096702" cy="20.761021719902196" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="85.85370832799826" y2="14.126999797148319" stroke="#2563eb" opacity=".17"></line>
          <circle cx="85.85370832799826" cy="14.126999797148319" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="109.60115136062846" y2="9.965570825541285" stroke="#2563eb" opacity=".17"></line>
          <circle cx="109.60115136062846" cy="9.965570825541285" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="122.9960510129133" y2="20.06312375239495" stroke="#2563eb" opacity=".17"></line>
          <circle cx="122.9960510129133" cy="20.06312375239495" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="148.34662255414423" y2="15.820423309247001" stroke="#2563eb" opacity=".17"></line>
          <circle cx="148.34662255414423" cy="15.820423309247001" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="8.377686551973504" y2="34.25404311805969" stroke="#2563eb" opacity=".17"></line>
          <circle cx="8.377686551973504" cy="34.25404311805969" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="34.82550371361801" y2="43.96190024946448" stroke="#2563eb" opacity=".17"></line>
          <circle cx="34.82550371361801" cy="43.96190024946448" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="46.04787350362855" y2="42.44849237088035" stroke="#2563eb" opacity=".17"></line>
          <circle cx="46.04787350362855" cy="42.44849237088035" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="72.99964744042907" y2="34.00023504163218" stroke="#2563eb" opacity=".17"></line>
          <circle cx="72.99964744042907" cy="34.00023504163218" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="84.03288458622754" y2="42.54507404402198" stroke="#2563eb" opacity=".17"></line>
          <circle cx="84.03288458622754" cy="42.54507404402198" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="110.85518154513635" y2="43.88151593397184" stroke="#2563eb" opacity=".17"></line>
          <circle cx="110.85518154513635" cy="43.88151593397184" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="122.33391380833747" y2="34.2243648021186" stroke="#2563eb" opacity=".17"></line>
          <circle cx="122.33391380833747" cy="34.2243648021186" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="148.40361409813647" y2="40.925508699325505" stroke="#2563eb" opacity=".17"></line>
          <circle cx="148.40361409813647" cy="40.925508699325505" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="8.926981354705333" y2="70.00534016303907" stroke="#2563eb" opacity=".17"></line>
          <circle cx="8.926981354705333" cy="70.00534016303907" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="33.6809167033735" y2="59.90857835129237" stroke="#2563eb" opacity=".17"></line>
          <circle cx="33.6809167033735" cy="59.90857835129237" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="47.76484380459353" y2="64.23221786223557" stroke="#2563eb" opacity=".17"></line>
          <circle cx="47.76484380459353" cy="64.23221786223557" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="70.74465902099129" y2="70.73044186428376" stroke="#2563eb" opacity=".17"></line>
          <circle cx="70.74465902099129" cy="70.73044186428376" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="86.78075751559113" y2="60.99837163008643" stroke="#2563eb" opacity=".17"></line>
          <circle cx="86.78075751559113" cy="60.99837163008643" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="107.66942280121123" y2="62.60008811006989" stroke="#2563eb" opacity=".17"></line>
          <circle cx="107.66942280121123" cy="62.60008811006989" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="125.89379538390413" y2="70.99905985188614" stroke="#2563eb" opacity=".17"></line>
          <circle cx="125.89379538390413" cy="70.99905985188614" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="144.54086074486725" y2="62.40693233069133" stroke="#2563eb" opacity=".17"></line>
          <circle cx="144.54086074486725" cy="62.40693233069133" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="13.015293451048144" y2="86.1591339631848" stroke="#2563eb" opacity=".17"></line>
          <circle cx="13.015293451048144" cy="86.1591339631848" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="29.44887345836228" y2="95.78979617095268" stroke="#2563eb" opacity=".17"></line>
          <circle cx="29.44887345836228" cy="95.78979617095268" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="52.05591382395014" y2="89.02205531522577" stroke="#2563eb" opacity=".17"></line>
          <circle cx="52.05591382395014" cy="89.02205531522577" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="66.48044802290218" y2="85.0241410028211" stroke="#2563eb" opacity=".17"></line>
          <circle cx="66.48044802290218" cy="85.0241410028211" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="90.93276128029316" y2="95.11932064633551" stroke="#2563eb" opacity=".17"></line>
          <circle cx="90.93276128029316" cy="95.11932064633551" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="103.71272865347672" y2="90.71508081269292" stroke="#2563eb" opacity=".17"></line>
          <circle cx="103.71272865347672" cy="90.71508081269292" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="129.57598665440224" y2="84.28552211750906" stroke="#2563eb" opacity=".17"></line>
          <circle cx="129.57598665440224" cy="84.28552211750906" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="141.2068714349202" y2="94.04104297394152" stroke="#2563eb" opacity=".17"></line>
          <circle cx="141.2068714349202" cy="94.04104297394152" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="15.93435098173738" y2="117.3511433825773" stroke="#2563eb" opacity=".17"></line>
          <circle cx="15.93435098173738" cy="117.3511433825773" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="27.003172663254585" y2="109.0021152642019" stroke="#2563eb" opacity=".17"></line>
          <circle cx="27.003172663254585" cy="109.0021152642019" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="53.979307165433625" y2="117.64085813497624" stroke="#2563eb" opacity=".17"></line>
          <circle cx="53.979307165433625" cy="117.64085813497624" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="65.11785886585007" y2="118.7999152185178" stroke="#2563eb" opacity=".17"></line>
          <circle cx="65.11785886585007" cy="118.7999152185178" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="91.70727402167114" y2="109.1964964703567" stroke="#2563eb" opacity=".17"></line>
          <circle cx="91.70727402167114" cy="109.1964964703567" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="103.54179420555757" y2="116.03030405098467" stroke="#2563eb" opacity=".17"></line>
          <circle cx="103.54179420555757" cy="116.03030405098467" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="129.13992155472525" y2="119.94598798664535" stroke="#2563eb" opacity=".17"></line>
          <circle cx="129.13992155472525" cy="119.94598798664535" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="142.24120823625844" y2="109.85318144053008" stroke="#2563eb" opacity=".17"></line>
          <circle cx="142.24120823625844" cy="109.85318144053008" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="14.322444736849256" y2="139.33767653696572" stroke="#2563eb" opacity=".17"></line>
          <circle cx="14.322444736849256" cy="139.33767653696572" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="29.160386037241636" y2="145.69806618729527" stroke="#2563eb" opacity=".17"></line>
          <circle cx="29.160386037241636" cy="145.69806618729527" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="51.31996330269513" y2="135.91985902647596" stroke="#2563eb" opacity=".17"></line>
          <circle cx="51.31996330269513" cy="135.91985902647596" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="68.22610643184612" y2="137.69780933030154" stroke="#2563eb" opacity=".17"></line>
          <circle cx="68.22610643184612" cy="137.69780933030154" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="88.21233434858424" y2="145.99623970217075" stroke="#2563eb" opacity=".17"></line>
          <circle cx="88.21233434858424" cy="145.99623970217075" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="107.353474744416" y2="137.31155830322498" stroke="#2563eb" opacity=".17"></line>
          <circle cx="107.353474744416" cy="137.31155830322498" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="125.08779096199656" y2="136.24133331253796" stroke="#2563eb" opacity=".17"></line>
          <circle cx="125.08779096199656" cy="136.24133331253796" r="3.5" fill="#2563eb"></circle>

          <line x1="80" y1="78" x2="146.45268546149305" y2="145.81675620001994" stroke="#2563eb" opacity=".17"></line>
          <circle cx="146.45268546149305" cy="145.81675620001994" r="3.5" fill="#2563eb"></circle>

        <circle cx="80" cy="78" r="7" fill="#d97706" stroke="#fff" stroke-width="1.5"></circle>
      </svg>
      <div class="d-caption">检查全部候选向量</div>
    </div><div class="d-grid-item">
      <strong>近似搜索</strong>
      <svg viewBox="0 0 160 170" width="100%">
        <circle cx="80" cy="78" r="39" fill="#16a34a10" stroke="#16a34a" stroke-dasharray="4 3"></circle>

          <circle cx="12" cy="21" r="3.5" fill="#94a3b8"></circle>

          <circle cx="31.56448003223947" cy="12.503118980717145" r="3.5" fill="#94a3b8"></circle>

          <circle cx="48.8823380072043" cy="11.078138274818329" r="3.5" fill="#94a3b8"></circle>

          <circle cx="70.64847394096702" cy="20.761021719902196" r="3.5" fill="#94a3b8"></circle>

          <circle cx="85.85370832799826" cy="14.126999797148319" r="3.5" fill="#94a3b8"></circle>

          <circle cx="109.60115136062846" cy="9.965570825541285" r="3.5" fill="#94a3b8"></circle>

          <circle cx="122.9960510129133" cy="20.06312375239495" r="3.5" fill="#94a3b8"></circle>

          <circle cx="148.34662255414423" cy="15.820423309247001" r="3.5" fill="#94a3b8"></circle>

          <circle cx="8.377686551973504" cy="34.25404311805969" r="3.5" fill="#94a3b8"></circle>

          <circle cx="34.82550371361801" cy="43.96190024946448" r="3.5" fill="#94a3b8"></circle>

          <circle cx="46.04787350362855" cy="42.44849237088035" r="3.5" fill="#94a3b8"></circle>

          <circle cx="72.99964744042907" cy="34.00023504163218" r="3.5" fill="#94a3b8"></circle>

            <line x1="80" y1="78" x2="84.03288458622754" y2="42.54507404402198" stroke="#16a34a" opacity=".5"></line>

          <circle cx="84.03288458622754" cy="42.54507404402198" r="3.5" fill="#16a34a"></circle>

          <circle cx="110.85518154513635" cy="43.88151593397184" r="3.5" fill="#94a3b8"></circle>

          <circle cx="122.33391380833747" cy="34.2243648021186" r="3.5" fill="#94a3b8"></circle>

          <circle cx="148.40361409813647" cy="40.925508699325505" r="3.5" fill="#94a3b8"></circle>

          <circle cx="8.926981354705333" cy="70.00534016303907" r="3.5" fill="#94a3b8"></circle>

          <circle cx="33.6809167033735" cy="59.90857835129237" r="3.5" fill="#94a3b8"></circle>

            <line x1="80" y1="78" x2="47.76484380459353" y2="64.23221786223557" stroke="#16a34a" opacity=".5"></line>

          <circle cx="47.76484380459353" cy="64.23221786223557" r="3.5" fill="#16a34a"></circle>

            <line x1="80" y1="78" x2="70.74465902099129" y2="70.73044186428376" stroke="#16a34a" opacity=".5"></line>

          <circle cx="70.74465902099129" cy="70.73044186428376" r="3.5" fill="#16a34a"></circle>

            <line x1="80" y1="78" x2="86.78075751559113" y2="60.99837163008643" stroke="#16a34a" opacity=".5"></line>

          <circle cx="86.78075751559113" cy="60.99837163008643" r="3.5" fill="#16a34a"></circle>

            <line x1="80" y1="78" x2="107.66942280121123" y2="62.60008811006989" stroke="#16a34a" opacity=".5"></line>

          <circle cx="107.66942280121123" cy="62.60008811006989" r="3.5" fill="#16a34a"></circle>

          <circle cx="125.89379538390413" cy="70.99905985188614" r="3.5" fill="#94a3b8"></circle>

          <circle cx="144.54086074486725" cy="62.40693233069133" r="3.5" fill="#94a3b8"></circle>

          <circle cx="13.015293451048144" cy="86.1591339631848" r="3.5" fill="#94a3b8"></circle>

          <circle cx="29.44887345836228" cy="95.78979617095268" r="3.5" fill="#94a3b8"></circle>

            <line x1="80" y1="78" x2="52.05591382395014" y2="89.02205531522577" stroke="#16a34a" opacity=".5"></line>

          <circle cx="52.05591382395014" cy="89.02205531522577" r="3.5" fill="#16a34a"></circle>

            <line x1="80" y1="78" x2="66.48044802290218" y2="85.0241410028211" stroke="#16a34a" opacity=".5"></line>

          <circle cx="66.48044802290218" cy="85.0241410028211" r="3.5" fill="#16a34a"></circle>

            <line x1="80" y1="78" x2="90.93276128029316" y2="95.11932064633551" stroke="#16a34a" opacity=".5"></line>

          <circle cx="90.93276128029316" cy="95.11932064633551" r="3.5" fill="#16a34a"></circle>

            <line x1="80" y1="78" x2="103.71272865347672" y2="90.71508081269292" stroke="#16a34a" opacity=".5"></line>

          <circle cx="103.71272865347672" cy="90.71508081269292" r="3.5" fill="#16a34a"></circle>

          <circle cx="129.57598665440224" cy="84.28552211750906" r="3.5" fill="#94a3b8"></circle>

          <circle cx="141.2068714349202" cy="94.04104297394152" r="3.5" fill="#94a3b8"></circle>

          <circle cx="15.93435098173738" cy="117.3511433825773" r="3.5" fill="#94a3b8"></circle>

          <circle cx="27.003172663254585" cy="109.0021152642019" r="3.5" fill="#94a3b8"></circle>

          <circle cx="53.979307165433625" cy="117.64085813497624" r="3.5" fill="#94a3b8"></circle>

          <circle cx="65.11785886585007" cy="118.7999152185178" r="3.5" fill="#94a3b8"></circle>

            <line x1="80" y1="78" x2="91.70727402167114" y2="109.1964964703567" stroke="#16a34a" opacity=".5"></line>

          <circle cx="91.70727402167114" cy="109.1964964703567" r="3.5" fill="#16a34a"></circle>

          <circle cx="103.54179420555757" cy="116.03030405098467" r="3.5" fill="#94a3b8"></circle>

          <circle cx="129.13992155472525" cy="119.94598798664535" r="3.5" fill="#94a3b8"></circle>

          <circle cx="142.24120823625844" cy="109.85318144053008" r="3.5" fill="#94a3b8"></circle>

          <circle cx="14.322444736849256" cy="139.33767653696572" r="3.5" fill="#94a3b8"></circle>

          <circle cx="29.160386037241636" cy="145.69806618729527" r="3.5" fill="#94a3b8"></circle>

          <circle cx="51.31996330269513" cy="135.91985902647596" r="3.5" fill="#94a3b8"></circle>

          <circle cx="68.22610643184612" cy="137.69780933030154" r="3.5" fill="#94a3b8"></circle>

          <circle cx="88.21233434858424" cy="145.99623970217075" r="3.5" fill="#94a3b8"></circle>

          <circle cx="107.353474744416" cy="137.31155830322498" r="3.5" fill="#94a3b8"></circle>

          <circle cx="125.08779096199656" cy="136.24133331253796" r="3.5" fill="#94a3b8"></circle>

          <circle cx="146.45268546149305" cy="145.81675620001994" r="3.5" fill="#94a3b8"></circle>

        <circle cx="80" cy="78" r="7" fill="#d97706" stroke="#fff" stroke-width="1.5"></circle>
      </svg>
      <div class="d-caption">优先检查部分候选向量</div>
    </div></div><div class="d-caption">概念示意图。实际 ANN 算法并非简单地画一个圆进行搜索。</div></div>
```

ANN 用可能损失部分检索召回率的代价，换取更快的查询速度。

常见的技术包括 HNSW、IVF，以及与它们组合使用的向量量化技术。

今天重点理解 HNSW 和 IVF。

## 六、HNSW 的底层原理

### 6.1 什么是 HNSW？

HNSW 全称 Hierarchical Navigable Small World，即分层可导航小世界图。

它不是把向量简单地存放在一个数组中，而是让向量之间形成近邻连接，并建立多层图结构。

可以把它类比为一个城市交通网络：

高速公路负责快速接近目标区域，城市主干道负责进一步缩小范围，街道负责最终定位。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">HNSW 多层图索引</div><svg viewBox="0 0 340 325" width="100%">

      <rect x="8" y="12" width="324" height="82" rx="6" fill="#94a3b80b" stroke="#94a3b8" stroke-opacity=".4"></rect>
      <text x="18" y="28" font-size="10" fill="currentColor">Layer 2 · 稀疏导航层</text>

      <rect x="8" y="116" width="324" height="82" rx="6" fill="#94a3b80b" stroke="#94a3b8" stroke-opacity=".4"></rect>
      <text x="18" y="132" font-size="10" fill="currentColor">Layer 1 · 中间导航层</text>

      <rect x="8" y="220" width="324" height="94" rx="6" fill="#94a3b80b" stroke="#94a3b8" stroke-opacity=".4"></rect>
      <text x="18" y="236" font-size="10" fill="currentColor">Layer 0 · 基础近邻图</text>

      <line x1="42" y1="63" x2="167" y2="63" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="167" y1="63" x2="290" y2="63" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="42" y1="63" x2="290" y2="63" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="42" y1="164" x2="94" y2="148" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="94" y1="148" x2="167" y2="164" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="167" y1="164" x2="222" y2="145" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="222" y1="145" x2="290" y2="164" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="94" y1="148" x2="222" y2="145" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="42" y1="164" x2="167" y2="164" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="167" y1="164" x2="290" y2="164" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="30" y1="278" x2="70" y2="254" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="70" y1="254" x2="112" y2="285" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="112" y1="285" x2="154" y2="254" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="154" y1="254" x2="195" y2="284" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="195" y1="284" x2="238" y2="253" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="238" y1="253" x2="278" y2="285" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="278" y1="285" x2="310" y2="250" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="70" y1="254" x2="154" y2="254" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="154" y1="254" x2="238" y2="253" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="112" y1="285" x2="195" y2="284" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="195" y1="284" x2="278" y2="285" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="238" y1="253" x2="310" y2="250" stroke="#94a3b8" stroke-width="1.5"></line>

    <path d="M42 63 H167 H290 V164 L222 145 V207 L238 253 L278 285" stroke="#16a34a" stroke-width="3" fill="none" stroke-linejoin="round"></path>

      <circle cx="42" cy="63" r="6" fill="#2563eb" stroke="#fff" stroke-width="1"></circle>

      <circle cx="167" cy="63" r="6" fill="#2563eb" stroke="#fff" stroke-width="1"></circle>

      <circle cx="290" cy="63" r="6" fill="#2563eb" stroke="#fff" stroke-width="1"></circle>

      <circle cx="42" cy="164" r="6" fill="#2563eb" stroke="#fff" stroke-width="1"></circle>

      <circle cx="94" cy="148" r="6" fill="#2563eb" stroke="#fff" stroke-width="1"></circle>

      <circle cx="167" cy="164" r="6" fill="#2563eb" stroke="#fff" stroke-width="1"></circle>

      <circle cx="222" cy="145" r="6" fill="#2563eb" stroke="#fff" stroke-width="1"></circle>

      <circle cx="290" cy="164" r="6" fill="#2563eb" stroke="#fff" stroke-width="1"></circle>

      <circle cx="30" cy="278" r="6" fill="#2563eb" stroke="#fff" stroke-width="1"></circle>

      <circle cx="70" cy="254" r="6" fill="#2563eb" stroke="#fff" stroke-width="1"></circle>

      <circle cx="112" cy="285" r="6" fill="#2563eb" stroke="#fff" stroke-width="1"></circle>

      <circle cx="154" cy="254" r="6" fill="#2563eb" stroke="#fff" stroke-width="1"></circle>

      <circle cx="195" cy="284" r="6" fill="#2563eb" stroke="#fff" stroke-width="1"></circle>

      <circle cx="238" cy="253" r="6" fill="#2563eb" stroke="#fff" stroke-width="1"></circle>

      <circle cx="278" cy="285" r="6" fill="#2563eb" stroke="#fff" stroke-width="1"></circle>

      <circle cx="310" cy="250" r="6" fill="#2563eb" stroke="#fff" stroke-width="1"></circle>

    <circle cx="42" cy="63" r="7" fill="#d97706"></circle>
    <circle cx="278" cy="285" r="9" fill="#16a34a" stroke="#fff" stroke-width="2"></circle>
    <text x="54" y="50" font-size="9" fill="#d97706">入口</text>
    <text x="278" y="305" font-size="10" text-anchor="middle" fill="#16a34a">候选近邻</text>
  </svg><div class="d-caption">绿色路径表示简化的逐层搜索过程。真实 HNSW 会维护候选集合并探索多个图节点。</div></div>
```

### 6.2 HNSW 如何执行查询？

假设要寻找与查询向量 Q 最相似的向量。

系统首先从上层入口节点开始，沿着图中的连接寻找更接近 Q 的节点。

当上层无法继续找到更好的位置时，就进入下一层继续搜索。

最终在底层图中探索一批候选向量，返回其中距离最近的 Top-K 结果。

简化伪代码如下：

```python
entry = graph.entry_point

for layer in upper_layers:
    entry = greedy_search(
        layer,
        entry,
        query_vector
    )

candidates = search_bottom_layer(
    entry,
    query_vector,
    search_width=ef_search
)

return nearest_k(candidates, k)
```

这不是完整的 HNSW 算法实现，而是帮助理解其查询过程。

### 6.3 HNSW 的三个核心参数

| 参数 | 作用 | 增大后的典型影响 |
|---|---|---|
| M | 控制图连接规模 | 内存增加，检索质量可能提高 |
| efConstruction | 构建索引时的搜索宽度 | 建图更慢，图质量可能提高 |
| efSearch | 查询时的搜索宽度 | 查询更慢，召回率可能提高 |

尤其是 `efSearch`，它是实际工程中经常需要调整的参数。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">搜索宽度与性能之间的权衡</div><svg viewBox="0 0 340 205" width="100%">
    <path d="M32 15 V172 H322" stroke="currentColor" opacity=".5" fill="none"></path>
    <path d="M36 150 C90 74 135 42 318 27" stroke="#16a34a" stroke-width="3" fill="none"></path>
    <path d="M36 162 C130 140 225 100 318 55" stroke="#d97706" stroke-width="3" fill="none"></path>
    <text x="317" y="18" font-size="11" fill="#16a34a" text-anchor="end">召回率潜力</text>
    <text x="317" y="73" font-size="11" fill="#d97706" text-anchor="end">查询开销</text>
    <text x="175" y="195" font-size="11" fill="currentColor" text-anchor="middle">efSearch 逐渐增大 →</text>
  </svg><div class="d-caption">概念趋势图，不是真实性能测试。不同数据分布、索引配置和硬件会产生不同结果。</div></div>
```

HNSW 通常适合对查询延迟和召回率有较高要求、且能够承担图索引内存开销的场景。

它也有代价，包括索引构建时间、内存占用，以及删除和更新操作的实现复杂度。

## 七、IVF 的底层原理

### 7.1 什么是 IVF？

IVF 全称 Inverted File Index，在向量检索场景中，通常利用聚类将向量划分到不同的倒排列表。

假设有100万个向量，系统可以先将它们聚类为1000组。

每次查询时，先判断查询向量与哪些聚类中心最接近，然后只搜索对应的若干组。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">IVF 聚类检索模拟器</div><svg viewBox="0 0 350 255" width="100%">

      <circle cx="65" cy="60" r="45" fill="#2563eb" opacity="0.035"></circle>
      <circle cx="65" cy="60" r="45" fill="none" stroke="#2563eb" stroke-dasharray="4 4" opacity="0.4"></circle>

        <circle cx="78" cy="60" r="3" fill="#2563eb" opacity="0.25"></circle>

        <circle cx="54.01283363843544" cy="70.06440139021215" r="3" fill="#2563eb" opacity="0.25"></circle>

        <circle cx="66.4699829217827" cy="43.26443457155787" r="3" fill="#2563eb" opacity="0.25"></circle>

        <circle cx="76.37616958175317" cy="74.84158905397915" r="3" fill="#2563eb" opacity="0.25"></circle>

        <circle cx="44.715430170640985" cy="56.40886830680662" r="3" fill="#2563eb" opacity="0.25"></circle>

        <circle cx="83.98671407148107" cy="47.927109344990214" r="3" fill="#2563eb" opacity="0.25"></circle>

        <circle cx="58.6604565083844" cy="83.56204974780238" r="3" fill="#2563eb" opacity="0.25"></circle>

        <circle cx="52.884153151081165" cy="36.65698701680643" r="3" fill="#2563eb" opacity="0.25"></circle>

        <circle cx="91.48601377685176" cy="69.68148099272105" r="3" fill="#2563eb" opacity="0.25"></circle>

        <circle cx="37.173399575084986" cy="71.4756397988138" r="3" fill="#2563eb" opacity="0.25"></circle>

        <circle cx="78.5737282347839" cy="31.02149241578804" r="3" fill="#2563eb" opacity="0.25"></circle>

        <circle cx="75.1326390257556" cy="92.35026470330243" r="3" fill="#2563eb" opacity="0.25"></circle>

        <circle cx="34.033362195037185" cy="42.03594302346356" r="3" fill="#2563eb" opacity="0.25"></circle>

        <circle cx="101.82454194137625" cy="51.922679230845034" r="3" fill="#2563eb" opacity="0.25"></circle>

      <rect x="61" y="56" width="8" height="8" fill="#2563eb"></rect>
      <text x="65" y="117" font-size="10" fill="currentColor" text-anchor="middle">Cluster 1</text>

      <circle cx="175" cy="55" r="45" fill="#9333ea" opacity="0.13"></circle>
      <circle cx="175" cy="55" r="45" fill="none" stroke="#9333ea" stroke-dasharray="0" opacity="1"></circle>

        <circle cx="188" cy="55" r="3" fill="#9333ea" opacity="0.95"></circle>

        <circle cx="164.01283363843544" cy="65.06440139021215" r="3" fill="#9333ea" opacity="0.95"></circle>

        <circle cx="176.4699829217827" cy="38.26443457155787" r="3" fill="#9333ea" opacity="0.95"></circle>

        <circle cx="186.37616958175317" cy="69.84158905397915" r="3" fill="#9333ea" opacity="0.95"></circle>

        <circle cx="154.71543017064099" cy="51.40886830680662" r="3" fill="#9333ea" opacity="0.95"></circle>

        <circle cx="193.98671407148106" cy="42.927109344990214" r="3" fill="#9333ea" opacity="0.95"></circle>

        <circle cx="168.6604565083844" cy="78.56204974780238" r="3" fill="#9333ea" opacity="0.95"></circle>

        <circle cx="162.88415315108116" cy="31.656987016806433" r="3" fill="#9333ea" opacity="0.95"></circle>

        <circle cx="201.48601377685176" cy="64.68148099272105" r="3" fill="#9333ea" opacity="0.95"></circle>

        <circle cx="147.17339957508497" cy="66.4756397988138" r="3" fill="#9333ea" opacity="0.95"></circle>

        <circle cx="188.5737282347839" cy="26.02149241578804" r="3" fill="#9333ea" opacity="0.95"></circle>

        <circle cx="185.1326390257556" cy="87.35026470330243" r="3" fill="#9333ea" opacity="0.95"></circle>

        <circle cx="144.03336219503717" cy="37.03594302346356" r="3" fill="#9333ea" opacity="0.95"></circle>

        <circle cx="211.82454194137625" cy="46.922679230845034" r="3" fill="#9333ea" opacity="0.95"></circle>

      <rect x="171" y="51" width="8" height="8" fill="#9333ea"></rect>
      <text x="175" y="112" font-size="10" fill="currentColor" text-anchor="middle">Cluster 2</text>

        <path d="M190 120 L175 55" stroke="#d97706" stroke-width="1.5" stroke-dasharray="4 3"></path>

      <circle cx="280" cy="70" r="45" fill="#0891b2" opacity="0.035"></circle>
      <circle cx="280" cy="70" r="45" fill="none" stroke="#0891b2" stroke-dasharray="4 4" opacity="0.4"></circle>

        <circle cx="293" cy="70" r="3" fill="#0891b2" opacity="0.25"></circle>

        <circle cx="269.01283363843544" cy="80.06440139021215" r="3" fill="#0891b2" opacity="0.25"></circle>

        <circle cx="281.4699829217827" cy="53.26443457155787" r="3" fill="#0891b2" opacity="0.25"></circle>

        <circle cx="291.3761695817532" cy="84.84158905397915" r="3" fill="#0891b2" opacity="0.25"></circle>

        <circle cx="259.71543017064096" cy="66.40886830680662" r="3" fill="#0891b2" opacity="0.25"></circle>

        <circle cx="298.98671407148106" cy="57.927109344990214" r="3" fill="#0891b2" opacity="0.25"></circle>

        <circle cx="273.6604565083844" cy="93.56204974780238" r="3" fill="#0891b2" opacity="0.25"></circle>

        <circle cx="267.8841531510812" cy="46.65698701680643" r="3" fill="#0891b2" opacity="0.25"></circle>

        <circle cx="306.48601377685173" cy="79.68148099272105" r="3" fill="#0891b2" opacity="0.25"></circle>

        <circle cx="252.17339957508497" cy="81.4756397988138" r="3" fill="#0891b2" opacity="0.25"></circle>

        <circle cx="293.5737282347839" cy="41.02149241578804" r="3" fill="#0891b2" opacity="0.25"></circle>

        <circle cx="290.13263902575557" cy="102.35026470330243" r="3" fill="#0891b2" opacity="0.25"></circle>

        <circle cx="249.03336219503717" cy="52.03594302346356" r="3" fill="#0891b2" opacity="0.25"></circle>

        <circle cx="316.82454194137625" cy="61.922679230845034" r="3" fill="#0891b2" opacity="0.25"></circle>

      <rect x="276" y="66" width="8" height="8" fill="#0891b2"></rect>
      <text x="280" y="127" font-size="10" fill="currentColor" text-anchor="middle">Cluster 3</text>

      <circle cx="75" cy="180" r="45" fill="#d97706" opacity="0.035"></circle>
      <circle cx="75" cy="180" r="45" fill="none" stroke="#d97706" stroke-dasharray="4 4" opacity="0.4"></circle>

        <circle cx="88" cy="180" r="3" fill="#d97706" opacity="0.25"></circle>

        <circle cx="64.01283363843544" cy="190.06440139021214" r="3" fill="#d97706" opacity="0.25"></circle>

        <circle cx="76.4699829217827" cy="163.26443457155787" r="3" fill="#d97706" opacity="0.25"></circle>

        <circle cx="86.37616958175317" cy="194.84158905397916" r="3" fill="#d97706" opacity="0.25"></circle>

        <circle cx="54.715430170640985" cy="176.40886830680662" r="3" fill="#d97706" opacity="0.25"></circle>

        <circle cx="93.98671407148107" cy="167.9271093449902" r="3" fill="#d97706" opacity="0.25"></circle>

        <circle cx="68.6604565083844" cy="203.56204974780238" r="3" fill="#d97706" opacity="0.25"></circle>

        <circle cx="62.884153151081165" cy="156.65698701680643" r="3" fill="#d97706" opacity="0.25"></circle>

        <circle cx="101.48601377685176" cy="189.68148099272105" r="3" fill="#d97706" opacity="0.25"></circle>

        <circle cx="47.173399575084986" cy="191.4756397988138" r="3" fill="#d97706" opacity="0.25"></circle>

        <circle cx="88.5737282347839" cy="151.02149241578803" r="3" fill="#d97706" opacity="0.25"></circle>

        <circle cx="85.1326390257556" cy="212.35026470330243" r="3" fill="#d97706" opacity="0.25"></circle>

        <circle cx="44.033362195037185" cy="162.03594302346355" r="3" fill="#d97706" opacity="0.25"></circle>

        <circle cx="111.82454194137625" cy="171.92267923084503" r="3" fill="#d97706" opacity="0.25"></circle>

      <rect x="71" y="176" width="8" height="8" fill="#d97706"></rect>
      <text x="75" y="237" font-size="10" fill="currentColor" text-anchor="middle">Cluster 4</text>

      <circle cx="180" cy="170" r="45" fill="#16a34a" opacity="0.13"></circle>
      <circle cx="180" cy="170" r="45" fill="none" stroke="#16a34a" stroke-dasharray="0" opacity="1"></circle>

        <circle cx="193" cy="170" r="3" fill="#16a34a" opacity="0.95"></circle>

        <circle cx="169.01283363843544" cy="180.06440139021214" r="3" fill="#16a34a" opacity="0.95"></circle>

        <circle cx="181.4699829217827" cy="153.26443457155787" r="3" fill="#16a34a" opacity="0.95"></circle>

        <circle cx="191.37616958175317" cy="184.84158905397916" r="3" fill="#16a34a" opacity="0.95"></circle>

        <circle cx="159.71543017064099" cy="166.40886830680662" r="3" fill="#16a34a" opacity="0.95"></circle>

        <circle cx="198.98671407148106" cy="157.9271093449902" r="3" fill="#16a34a" opacity="0.95"></circle>

        <circle cx="173.6604565083844" cy="193.56204974780238" r="3" fill="#16a34a" opacity="0.95"></circle>

        <circle cx="167.88415315108116" cy="146.65698701680643" r="3" fill="#16a34a" opacity="0.95"></circle>

        <circle cx="206.48601377685176" cy="179.68148099272105" r="3" fill="#16a34a" opacity="0.95"></circle>

        <circle cx="152.17339957508497" cy="181.4756397988138" r="3" fill="#16a34a" opacity="0.95"></circle>

        <circle cx="193.5737282347839" cy="141.02149241578803" r="3" fill="#16a34a" opacity="0.95"></circle>

        <circle cx="190.1326390257556" cy="202.35026470330243" r="3" fill="#16a34a" opacity="0.95"></circle>

        <circle cx="149.03336219503717" cy="152.03594302346355" r="3" fill="#16a34a" opacity="0.95"></circle>

        <circle cx="216.82454194137625" cy="161.92267923084503" r="3" fill="#16a34a" opacity="0.95"></circle>

      <rect x="176" y="166" width="8" height="8" fill="#16a34a"></rect>
      <text x="180" y="227" font-size="10" fill="currentColor" text-anchor="middle">Cluster 5</text>

        <path d="M190 120 L180 170" stroke="#d97706" stroke-width="1.5" stroke-dasharray="4 3"></path>

      <circle cx="285" cy="190" r="45" fill="#64748b" opacity="0.035"></circle>
      <circle cx="285" cy="190" r="45" fill="none" stroke="#64748b" stroke-dasharray="4 4" opacity="0.4"></circle>

        <circle cx="298" cy="190" r="3" fill="#64748b" opacity="0.25"></circle>

        <circle cx="274.01283363843544" cy="200.06440139021214" r="3" fill="#64748b" opacity="0.25"></circle>

        <circle cx="286.4699829217827" cy="173.26443457155787" r="3" fill="#64748b" opacity="0.25"></circle>

        <circle cx="296.3761695817532" cy="204.84158905397916" r="3" fill="#64748b" opacity="0.25"></circle>

        <circle cx="264.71543017064096" cy="186.40886830680662" r="3" fill="#64748b" opacity="0.25"></circle>

        <circle cx="303.98671407148106" cy="177.9271093449902" r="3" fill="#64748b" opacity="0.25"></circle>

        <circle cx="278.6604565083844" cy="213.56204974780238" r="3" fill="#64748b" opacity="0.25"></circle>

        <circle cx="272.8841531510812" cy="166.65698701680643" r="3" fill="#64748b" opacity="0.25"></circle>

        <circle cx="311.48601377685173" cy="199.68148099272105" r="3" fill="#64748b" opacity="0.25"></circle>

        <circle cx="257.173399575085" cy="201.4756397988138" r="3" fill="#64748b" opacity="0.25"></circle>

        <circle cx="298.5737282347839" cy="161.02149241578803" r="3" fill="#64748b" opacity="0.25"></circle>

        <circle cx="295.13263902575557" cy="222.35026470330243" r="3" fill="#64748b" opacity="0.25"></circle>

        <circle cx="254.03336219503717" cy="172.03594302346355" r="3" fill="#64748b" opacity="0.25"></circle>

        <circle cx="321.82454194137625" cy="181.92267923084503" r="3" fill="#64748b" opacity="0.25"></circle>

      <rect x="281" y="186" width="8" height="8" fill="#64748b"></rect>
      <text x="285" y="247" font-size="10" fill="currentColor" text-anchor="middle">Cluster 6</text>

    <path d="M190 112 L198 120 L190 128 L182 120 Z" fill="#dc2626" stroke="#fff"></path>
    <text x="205" y="116" font-size="10" fill="#dc2626">Q</text>
  </svg><div class="d-row" style=""><span class="d-label">nprobe：探查聚类数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>2 / 6</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">2</span></div><input type="range" class="d-slider-input" min="1" max="6" step="1" value="2" style="--fill:20.00%" data-sid="c1" aria-label="滑块"/></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">参与搜索的聚类比例</div>
      <div class="d-title" style="font-size:1.28em">33.3%</div>
    </div><div class="d-grid-item">
      <div class="d-caption">示意候选向量数</div>
      <div class="d-title" style="font-size:1.28em">28</div>
    </div></div><div class="d-caption">模拟假设每个聚类包含14条向量。真实聚类大小可能不均匀，候选数量也会不同。</div></div>
```

### 7.2 IVF 如何建立索引？

以常见的基于 K-means 的 IVF 实现为例。

首先使用一批具有代表性的向量训练聚类中心。然后将数据库中的向量分配到对应的聚类列表。查询时，计算查询向量与各个聚类中心的距离，选择最近的若干个列表进行搜索。

```mermaid
flowchart TD
    A[原始向量集合] --> B[K-means 聚类训练]
    B --> C[生成聚类中心]
    C --> D[向量分配到倒排列表]
    E[查询向量] --> F[查找最近的聚类中心]
    C --> F
    F --> G[选择 nprobe 个列表]
    D --> G
    G --> H[候选向量距离计算]
    H --> I[返回 Top-K]
```

### 7.3 IVF 的两个关键参数

`nlist` 表示聚类列表的数量，`nprobe` 表示每次查询需要探查多少个列表。

假设100万个向量均匀分布在1000个列表中，每个列表平均1000条向量。

当 `nprobe = 10` 时，系统大约需要搜索10000条候选向量，而不是100万条。

但这不意味着速度一定提高100倍，因为还存在聚类中心查找、内存访问、排序等额外开销。

此外，真正最近的向量可能位于没有被选中的列表中，这就是 IVF 可能发生漏检的原因。

## 八、HNSW 和 IVF 有什么区别？

| 对比维度 | HNSW | IVF |
|---|---|---|
| 核心结构 | 多层近邻图 | 聚类与倒排列表 |
| 查询方式 | 沿图连接探索 | 搜索最近的聚类 |
| 索引训练 | 通常无需聚类训练 | 通常需要聚类训练 |
| 内存开销 | 图连接存在额外开销 | 取决于列表和存储方式 |
| 查询调优 | efSearch | nprobe |
| 主要风险 | 图探索不足 | 遗漏相关聚类 |
| 典型用途 | 低延迟近邻检索 | 大规模候选筛选 |

实际选型不能只根据算法名称决定。还要结合向量数量、数据分布、更新频率、内存预算以及过滤条件。

## 九、如何评估向量检索的准确性？

### 9.1 Recall@K

假设精确搜索返回的 Top-5 为 A、B、C、D、E。

近似搜索返回的 Top-5 为 A、B、C、F、G。

两个结果集合只有3个共同元素。

因此：

$$
Recall@5=\frac{3}{5}=60\%
$$

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">近似检索召回率计算</div><div class="d-caption">精确搜索 Top-5</div><div class="d-grid" style="grid-template-columns:repeat(5,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item">
        <div class="d-box d-center" style="background:#16a34a20;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">**A**</div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:#16a34a20;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">**B**</div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:#16a34a20;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">**C**</div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:#dc262615;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">**D**</div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:#dc262615;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">**E**</div>
      </div></div><div class="d-caption">近似搜索 Top-5</div><div class="d-grid" style="grid-template-columns:repeat(5,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item">
        <div class="d-box d-center" style="background:#16a34a20;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">**A**</div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:#16a34a20;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">**B**</div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:#16a34a20;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">**C**</div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-code-bg);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">**F**</div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-code-bg);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">**G**</div>
      </div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">共同命中3条记录</div><div class="d-title" style="font-size:1.55em">60%</div></div><svg viewBox="0 0 100 100" size="85px">
      <circle cx="50" cy="50" r="39" stroke="#94a3b830" stroke-width="10" fill="none"></circle>
      <circle cx="50" cy="50" r="39" stroke="#16a34a" stroke-width="10" fill="none" stroke-dasharray="147 245" transform="rotate(-90 50 50)" stroke-linecap="round"></circle>
      <text x="50" y="55" font-size="18" text-anchor="middle" fill="currentColor">3/5</text>
    </svg></div></div>
```

注意，这里的 Recall@K 衡量的是 ANN 相对于精确向量搜索的召回情况，而不是企业问题的答案正确率。

如果 Embedding 模型本身没有准确表达文本语义，即使 ANN Recall@K 达到100%，也可能检索不到正确的业务证据。

### 9.2 企业系统需要综合评测

| 指标 | 解决的问题 |
|---|---|
| ANN Recall@K | 近似索引漏掉了多少精确近邻 |
| 业务证据命中率 | 是否找到真正需要的业务资料 |
| P95 延迟 | 95%的查询在多长时间内完成 |
| QPS | 单位时间内处理多少查询 |
| 内存占用 | 索引运行需要多少资源 |
| 构建时间 | 数据入库后多久可以检索 |
| 更新成本 | 新增、删除、修改数据的代价 |

## 十、企业案例：多租户财务知识库

假设我们正在开发一个 SaaS 企业财务助手，为不同企业提供报销制度查询。

数据库中存在以下记录：

| 租户 | 制度 | 状态 | 住宿上限 |
|---|---|---|---|
| 企业 A | V3 | 生效 | 400元 |
| 企业 A | V2 | 失效 | 300元 |
| 企业 B | V1 | 生效 | 900元 |

企业 A 的员工提出问题：

> 我出差的住宿费最高可以报销多少？

如果系统只进行全局向量相似度排序，那么企业 B 的制度也可能成为高相似度结果。

这不仅会导致答案错误，还可能造成企业数据泄露。

### 10.1 正确的检索架构

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><span class="d-icon" style="font-size:1.5em;">👤</span><p class="d-p">企业 A 员工</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>身份认证与权限解析</strong></p><div class="d-caption">从可信服务获取 tenant_id = A</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#2563eb10;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>向量检索引擎</strong></p><div class="d-caption">租户 A + 当前生效制度 + 向量相似度</div></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="background:#16a34a12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="color:#16a34a;">✅</span>
          <span style="font-size:.86em;">企业 A · V3</span>
          **400元**
          <div class="d-caption">允许检索</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="background:#dc26260c;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="color:#dc2626;">🛡️</span>
          <span style="font-size:.86em;">企业 A · V2</span>
          **300元**
          <div class="d-caption">排除</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="background:#dc26260c;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="color:#dc2626;">🛡️</span>
          <span style="font-size:.86em;">企业 B · V1</span>
          **900元**
          <div class="d-caption">排除</div>
        </div>
      </div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#16a34a10;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>授权证据 → LLM → 生成答案</strong></p></div></div>
```

在真实 ANN 系统中，元数据过滤可以采用预过滤、搜索过程中过滤、分区索引等方式。具体能力取决于数据库实现。

如果只是先查询全局 Top-K，再排除未授权记录，就可能出现合法记录不足的问题。

更重要的是，权限必须由可信的服务端强制执行，不能交给 LLM 判断。

### 10.2 Agent 应该做什么？

Agent 应当识别员工的问题，调用有权限的知识库检索工具，获取现行制度，生成带有来源的回答。

它不应该自行修改报销额度、批准报销申请、读取其他租户的数据，或者把已经失效的制度当作当前制度。

## 十一、常见向量数据库及选型

| 方案 | 技术定位 | 适用场景 |
|---|---|---|
| pgvector  | PostgreSQL 向量扩展 | 已有 PostgreSQL 的业务系统 |
| Qdrant  | 专用向量数据库 | 独立向量检索服务 |
| Milvus  | 向量数据库 | 大规模向量检索系统 |
| Chroma  | 向量存储与检索 | 原型验证、本地开发 |
| Weaviate  | 向量搜索数据库 | 语义搜索及混合检索 |
| Faiss  | 向量相似度搜索库 | 算法实验、自定义检索引擎 |

Faiss 严格来说是向量搜索库，并不是完整的企业级数据库服务。它不直接提供完整的租户管理、业务权限和数据库事务能力。

对于我们最终要实现的企业 Agent 系统，如果已有 PostgreSQL，可以先评估 pgvector；如果需要独立扩展向量检索服务，再评估专用向量数据库。

本课没有对这些产品进行最新版本的横向性能测试，因此不做性能排名。

## 十二、代码实践：从零实现向量数据库原型

今天先不安装任何第三方向量数据库。

我们使用 SQLite 存储向量与元数据，再使用 Python 实现精确相似度搜索。

这样做是为了理解向量数据库的基本职责，并为以后测试 ANN 索引建立精确搜索基线。

### 12.1 实践架构

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">查询向量 + 租户 ID</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>SQLite</strong></p><div class="d-caption">存储向量、正文、租户、制度状态</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span><div class="d-caption">SQL 元数据过滤</div></div><div class="d-box d-center" style="background:#2563eb10;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Python 精确搜索引擎</strong></p><div class="d-caption">余弦相似度计算 → 排序 → Top-K</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#16a34a10;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">返回授权知识片段</p></div></div>
```

### 12.2 环境要求

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 数据库 | SQLite |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| Embedding | 手工构造的 Mock 向量 |
| 实际测试环境 | Python 3.13.5 |

### 12.3 完整源码

创建 `day32.py`，按上文步骤创建代码文件后。

```python
import sqlite3
import json
import math

def cosine(a, b):
    if len(a) != len(b) or not a:
        raise ValueError("dimension mismatch")

    na = math.hypot(*a)
    nb = math.hypot(*b)

    if not na or not nb:
        raise ValueError("zero vector")

    return sum(
        (x / na) * (y / nb)
        for x, y in zip(a, b)
    )

def search(db, tenant, query, k=2):
    # 先过滤租户及制度状态
    rows = db.execute(
        """
        SELECT id, text, vector
        FROM chunks
        WHERE tenant = ?
        AND active = 1
        """,
        (tenant,)
    )

    # 对授权候选执行精确向量搜索
    scored = [
        (cosine(query, json.loads(v)), i, t)
        for i, t, v in rows
    ]

    return sorted(
        scored,
        key=lambda r: (-r[0], r[1])
    )[:k]

if __name__ == "__main__":
    db = sqlite3.connect(":memory:")

    db.execute("""
        CREATE TABLE chunks(
            id TEXT PRIMARY KEY,
            tenant TEXT,
            active INTEGER,
            text TEXT,
            vector TEXT
        )
    """)

    db.execute("""
        CREATE INDEX scope
        ON chunks(tenant, active)
    """)

    rows = [
        ("a", "A", 1,
         "住宿上限400元", [1, .1]),

        ("b", "A", 1,
         "年假申请", [.1, 1]),

        ("c", "B", 1,
         "住宿上限900元", [1, 0]),

        ("d", "A", 0,
         "旧住宿标准300元", [1, 0])
    ]

    db.executemany(
        "INSERT INTO chunks VALUES (?,?,?,?,?)",
        [
            (i, t, a, s, json.dumps(v))
            for i, t, a, s, v in rows
        ]
    )

    hits = search(db, "A", [1, 0])

    assert [r[1] for r in hits] == ["a", "b"]
    assert search(db, "C", [1, 0]) == []
    assert math.isclose(
        cosine([1, 0], [1, 0]), 1
    )

    print(hits)
    print("3 checks passed")
```

### 12.4 运行方式

```bash
python3 --version
python3 day32.py
```

本次已经在实际执行环境中运行源码，得到以下结果：

```widget
<div class="d-box d-theme-dark" style="background:#15191f;border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><span class="d-icon" style="color:var(--d-t2);">⌨️</span><div class="d-caption">实际终端测试结果</div></div><span style="color:#d1d5db;font-size:.86em;white-space:pre-wrap;word-break:break-word;display:block;font-family:"SF Mono",Menlo,Consolas,monospace;line-height:1.55;">[(0.9950371902099893, 'a', '住宿上限400元'),
 (0.09950371902099893, 'b', '年假申请')]</span><span style="color:#4ade80;font-weight:600;">3 checks passed</span></div>
```

可以看到，企业 B 的900元住宿标准与查询向量的相似度实际上更高，但是由于租户不同，它没有进入检索候选集合。

企业 A 的旧制度也因为 `active = 0` 被排除。

### 12.5 交互实验：验证元数据过滤

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">企业知识库检索实验</div><span class="d-label">当前员工所属企业</span><div class="d-seg" data-sid="c1"><button class="d-seg-btn sel" type="button" data-sid="c1" data-val="A">企业 A</button><button class="d-seg-btn" type="button" data-sid="c1" data-val="B">企业 B</button></div><span class="d-label">查询问题</span><div class="d-radiogroup" data-rgid="c2" data-value="stay" style=""><label class="d-choice d-radio" data-rval="stay"><span class="d-radio-dot"></span><span>住宿费报销上限是多少？</span></label><label class="d-choice d-radio" data-rval="leave"><span class="d-radio-dot"></span><span>如何申请年假？</span></label></div><label class="d-choice d-checkbox d-check sel" data-cbid="c3" data-checked="1"><span class="d-radio-dot d-check-dot"></span><span>启用租户与制度状态过滤</span></label><hr class="d-divider"/><p class="d-p"><strong>Top-2 检索结果</strong></p><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><p class="d-p"><strong>1. 住宿上限400元</strong></p><div style="flex:1;min-width:4px"></div><span style="font-weight:600;font-variant-numeric:tabular-nums;">0.9950</span></div><div class="d-caption">企业 A · 现行制度</div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:99.50371902099893%;height:6px;border-radius:999px;"></div></div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><p class="d-p"><strong>2. 年假申请</strong></p><div style="flex:1;min-width:4px"></div><span style="font-weight:600;font-variant-numeric:tabular-nums;">0.0995</span></div><div class="d-caption">企业 A · 现行制度</div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:9.950371902099892%;height:6px;border-radius:999px;"></div></div></div><div class="d-caption">使用虚构企业数据和手工构造的二维向量，演示过滤与相似度排序的关系。</div></div>
```

建议你关闭过滤条件，观察系统返回了什么结果。

这个实验说明，**相似度最高的内容，不一定是最正确、最有效或最有权限访问的内容。**

### 12.6 当前实现的局限性

这段代码只是一个教学原型，不是真正的高性能向量数据库。

它使用内存 SQLite 数据库，程序退出后数据不会保留；向量以 JSON 形式存储，没有专用向量索引；查询仍然是全量计算与排序；租户身份也尚未接入真实认证系统。

后续开发时，可以保留 `search()` 接口，将底层实现替换为 pgvector、Qdrant 或其他向量数据库。

## 十三、将前四节课串联起来

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">企业 RAG 系统的两条核心链路</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-center" style="background:#2563eb12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><strong>离线入库链路</strong></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;font-weight:600;">企业原始文档</span>
          <div class="d-caption">PDF / Word / Markdown</div>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;font-weight:600;">Chunking</span>
          <div class="d-caption">第31课</div>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;font-weight:600;">Embedding</span>
          <div class="d-caption">第29课</div>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;font-weight:600;">向量数据库</span>
          <div class="d-caption">第32课</div>
        </div>

    </div><div class="d-grid-item">
      <div class="d-box d-center" style="background:#16a34a12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><strong>在线查询链路</strong></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;font-weight:600;">用户提出问题</span>
          <div class="d-caption">自然语言输入</div>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;font-weight:600;">Query Embedding</span>
          <div class="d-caption">第29课</div>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;font-weight:600;">向量相似度检索</span>
          <div class="d-caption">第30、32课</div>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;font-weight:600;">Top-K 知识证据</span>
          <div class="d-caption">准备提供给 LLM</div>
        </div>

    </div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#9333ea12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>RAG 检索增强生成</strong></p><div class="d-caption">下一课：将检索证据与 LLM 结合</div></div></div>
```

到这里，我们已经具备构建企业知识库检索层的基础知识。

下一步就是将这些检索出来的证据真正交给大语言模型，使其能够基于企业私有知识回答问题。

## 十四、课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第32课作业验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/4</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行基础向量检索程序**
      <div class="d-caption">保存运行结果，确认3项基础断言全部通过。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加异常与权限测试**
      <div class="d-caption">验证企业B只返回记录c；零向量、维度不匹配均抛出 ValueError。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：进行向量规模性能实验**
      <div class="d-caption">使用固定随机种子生成1000和10000条768维向量，每组至少执行20次查询，记录中位数和P95延迟。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：对比精确搜索与ANN**
      <div class="d-caption">安装一种支持ANN的数据库，使用相同数据集测量 Recall@10、P95，并记录数据库版本和索引参数。</div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-copy-text="第32课作业记录
- [ ] 运行基础向量检索程序：保存运行结果，确认3项基础断言全部通过。
- [ ] 增加异常与权限测试：验证企业B只返回记录c；零向量、维度不匹配均抛出 ValueError。
- [ ] 进行向量规模性能实验：使用固定随机种子生成1000和10000条768维向量，每组至少执行20次查询，记录中位数和P95延迟。
- [ ] 对比精确搜索与ANN：安装一种支持ANN的数据库，使用相同数据集测量 Recall@10、P95，并记录数据库版本和索引参数。">复制作业记录</button></div>
```

性能实验需要注意，不要直接将本地 Python 教学程序的测试结果外推为生产向量数据库的性能。

## 十五、课后自测

提交自测

## 十六、参考资料

| 资料 | 推荐阅读内容 |
|---|---|
| [HNSW 原始论文，2016](https://arxiv.org/abs/1603.09320) | 多层近邻图的构建与搜索 |
| [Faiss Indexes](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes) | 精确搜索、IVF、HNSW及索引类型 |
| [pgvector 官方仓库](https://github.com/pgvector/pgvector) | 关系型数据库中的向量检索 |
| [Python SQLite 官方文档](https://docs.python.org/3/library/sqlite3.html) | 数据存储与参数化查询 |

本课理论依据经典算法与公开技术资料组织。上述资料本次未进行在线逐页核验，因此没有引用未经确认的最新 SDK 版本或产品性能数据。实践源码仅依赖 Python 标准库，已经实际执行验证。

## 参考答案

| 题号 | 答案 | 核心知识点 |
|---|---|---|
| 1 | B | 高维近邻搜索 |
| 2 | C | 向量存储成本 |
| 3 | A | HNSW 搜索宽度 |
| 4 | D | IVF 聚类漏检 |
| 5 | C | 元数据过滤与权限隔离 |
