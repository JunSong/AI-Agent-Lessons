---
lesson: 35
week: 5
day: 7
title: "周实践：构建企业知识库问答系统"
duration: "75分钟"
license: CC-BY-NC-SA-4.0
---
# 第 35 课：周实践：构建企业知识库问答系统
```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>35 / 84</strong></p></div>
```

41.67% · 课程推送进度，不代表实际学习完成度

过去六节课，我们分别学习了 Embedding、向量相似度、Chunking、向量数据库、RAG 和引用溯源。

今天不再孤立地学习某个技术概念，而是站在企业软件开发者的角度，将这些知识串联起来，理解如何从零搭建一个能够解决实际业务问题的知识库问答系统。

这个系统也将成为我们未来开发企业 Agent 的知识检索模块。

## 一、学习目标

- 理解企业知识库从文档入库到用户问答的完整生命周期。
- 掌握知识管理、检索、模型生成、权限过滤和答案验证之间的职责划分。
- 使用 Python 和 SQLite 实现一个可持久化、可测试、可替换模型的知识库问答原型。

| 学习内容 | 时间 |
|---|---|
| 需求与系统设计 | 10分钟 |
| 技术架构与运行原理 | 20分钟 |
| 代码实践 | 30分钟 |
| 测试与验收 | 10分钟 |
| 自测与复盘 | 5分钟 |

## 二、为什么企业需要知识库问答系统？

假设一家拥有1000名员工的公司，内部积累了大量业务文档，包括员工手册、财务制度、产品说明、技术文档和采购流程。

员工每天都在重复询问类似的问题：

| 部门 | 常见问题 |
|---|---|
| 人力资源 | 年假怎么计算？ |
| 财务 | 出差住宿报销标准是多少？ |
| IT | 如何申请生产环境权限？ |
| 采购 | 超过多少钱需要额外审批？ |
| 客服 | 产品出现故障如何处理？ |

传统搜索系统能够帮助员工找到相关文件，但员工仍需要阅读文件、定位条款、理解适用条件。

直接使用大语言模型又存在另外的问题：模型不知道企业内部制度，也无法保证回答符合最新版本。

RAG 的价值就在于连接这两种能力。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <span class="d-icon" style="color:var(--d-t2);">🔍</span>
        <strong>传统搜索</strong>
        <div class="d-caption">返回相关文件</div>
        <div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">员工自行阅读和理解</span>
        </div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <span class="d-icon" style="color:var(--d-t2);">🧠</span>
        <strong>纯 LLM</strong>
        <div class="d-caption">直接生成答案</div>
        <div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">缺少企业内部事实</span>
        </div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <span class="d-icon" style="color:#16a34a;">🗄️</span>
        <strong>RAG 系统</strong>
        <div class="d-caption">检索证据再回答</div>
        <div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">结合内部知识与语言能力</span>
        </div>
      </div>
    </div></div></div>
```

需要注意，RAG 不是把所有企业文档交给大模型，也不是让大模型永久记住企业知识，而是在每次请求时，动态检索相关资料并提供给模型。

## 三、企业知识库的完整技术架构

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">企业知识库问答系统架构</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><strong>知识入库链路</strong></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">企业原始文档</span></div>

        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div>
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">文档解析与清洗</span></div>

        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div>
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Chunking 文档分块</span></div>

        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div>
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Embedding 向量化</span></div>

        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div>
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">保存权限与版本信息</span></div>

    </div><div class="d-grid-item">
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><strong>在线问答链路</strong></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">用户提出问题</span></div>

        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div>
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">身份认证与授权</span></div>

        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div>
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">问题向量化</span></div>

        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div>
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">检索相关知识</span></div>

        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div>
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">构建证据上下文</span></div>

    </div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span><div style="flex:1;min-width:4px"></div><span class="d-icon">↑</span></div><div class="d-box d-border d-center" style="background:#64748b12;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><span class="d-icon">🗄️</span><p class="d-p"><strong>知识存储层</strong></p><div class="d-caption">原文 · 向量索引 · 元数据 · 文档版本</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span><div class="d-caption">授权检索结果进入生成阶段</div></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>LLM Generator</strong></p><div class="d-caption">依据证据生成候选答案</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Answer Validator</strong></p><div class="d-caption">引用校验 · 事实校验 · 业务规则</div></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="color:#16a34a;">✅</span>
        返回答案与引用
      </div>
    </div><div class="d-grid-item">
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="color:#d97706;">⚠️</span>
        拒答或人工确认
      </div>
    </div></div><hr class="d-divider"/><div class="d-caption">横切能力：日志 · Trace · 评测 · 权限管理 · 成本监控</div></div>
```

整个系统可以分成两条独立的处理链路。

### 3.1 知识入库链路（Indexing Pipeline）

知识入库的目标，是将原始文档转换成适合机器检索的知识单元。

例如，一份20页的财务制度，经过解析和分块后可能产生几十个知识片段。每个片段都应该保存自己的原文、向量、所属文档、版本及权限信息。

知识入库不需要在每次用户提问时重新执行。只有新增文档、修改文档、更新索引策略或更换 Embedding 模型时，才需要执行相应的索引更新。

### 3.2 在线问答链路（Query Pipeline）

用户每次提出问题时，系统需要识别用户身份，确定可访问的知识范围，检索相关内容，并将授权证据交给模型生成答案。

两条链路分离的意义在于：可以独立扩展知识处理和在线问答的计算资源，也可以避免每次提问都重复处理所有原始文档。

## 四、核心模块如何划分？

对于有软件开发经验的人，可以把 RAG 理解成一种由多个服务组件组成的应用架构，而不是某个独立的大模型。

| 模块 | 主要职责 |
|---|---|
| Document Loader | 读取原始文档 |
| Chunker | 将文档切分成知识片段 |
| Embedder | 将文本转换成向量 |
| Knowledge Repository | 持久化知识和元数据 |
| Retriever | 检索授权范围内的相关证据 |
| Generator | 根据证据生成候选答案 |
| Validator | 验证答案和引用 |
| Knowledge Service | 编排整个问答流程 |
| API Layer | 对外提供服务接口 |

其中，最值得关注的是 Embedder、Retriever 和 Generator 的解耦。

未来我们可以将本地 Embedding 模型替换成云端模型，将 SQLite 替换成向量数据库，将 Mock Generator 替换成真实 LLM，而不必重写整个系统。

## 五、从一份文档到一个可信答案

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">知识数据的转换过程</div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">原始文档：差旅管理制度 V3</div><p class="d-p">普通员工住宿上限400元/晚。</p><p class="d-p">高管住宿上限800元/晚。</p><p class="d-p">报销须提供有效发票。</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span><div class="d-caption">按业务语义分块</div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-caption">C1 · 知识片段</div><p class="d-p"><strong>普通员工住宿上限400元/晚</strong></p><span style="color:var(--d-t2);font-size:.86em;">[0.82, 0.35, 0.12, …]</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-caption">C2 · 知识片段</div><p class="d-p"><strong>高管住宿上限800元/晚</strong></p><span style="color:var(--d-t2);font-size:.86em;">[0.79, 0.41, 0.16, …]</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-caption">C3 · 知识片段</div><p class="d-p"><strong>报销须提供有效发票</strong></p><span style="color:var(--d-t2);font-size:.86em;">[0.23, 0.91, 0.32, …]</span></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span><div class="d-caption">身份过滤与相似度检索</div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">用户问题</div><p class="d-p">普通员工出差住宿可以报销多少钱？</p><hr class="d-divider"/><div class="d-caption">检索证据</div><p class="d-p">C1：普通员工住宿上限400元/晚。</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span><div class="d-caption">生成与验证</div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>普通员工住宿报销上限为400元/晚。</strong></p><div class="d-caption">来源：差旅管理制度 V3 · C1</div></div><div class="d-caption">向量数值为教学示意，不是真实模型计算结果。</div></div>
```

这里有一个很容易被忽略的细节：C1 和 C2 在语义上非常相似，但它们对应的适用人群不同。

如果仅仅依靠向量相似度检索，模型很可能同时获得400元和800元两个答案。

因此，**语义相似度负责判断相关性，业务元数据负责判断适用性。**

这两种能力不能相互替代。

## 六、交互实验：模拟企业知识检索

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">企业知识库检索实验室</div><div class="d-caption">使用虚构制度与预设相似度，观察过滤条件对检索结果的影响。</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <span class="d-label">当前租户</span>
      <div class="d-radiogroup" data-rgid="c1" data-value="A" style="display:flex;flex-direction:row;gap:8px;flex-wrap:wrap;">
        <label class="d-choice d-radio" data-rval="A"><span class="d-radio-dot"></span><span>企业 A</span></label>
        <label class="d-choice d-radio" data-rval="B"><span class="d-radio-dot"></span><span>企业 B</span></label>
      </div>
    </div><div class="d-grid-item">
      <span class="d-label">员工身份</span>
      <div class="d-radiogroup" data-rgid="c2" data-value="employee" style="display:flex;flex-direction:row;gap:8px;flex-wrap:wrap;">
        <label class="d-choice d-radio" data-rval="employee"><span class="d-radio-dot"></span><span>普通员工</span></label>
        <label class="d-choice d-radio" data-rval="executive"><span class="d-radio-dot"></span><span>高管</span></label>
      </div>
    </div></div><span class="d-label">用户问题</span><div class="d-radiogroup" data-rgid="c3" data-value="hotel" style=""><label class="d-choice d-radio" data-rval="hotel"><span class="d-radio-dot"></span><span>住宿报销上限是多少？</span></label><label class="d-choice d-radio" data-rval="invoice"><span class="d-radio-dot"></span><span>报销需要什么发票？</span></label></div><label class="d-choice d-checkbox d-check sel" data-cbid="c4" data-checked="1"><span class="d-radio-dot d-check-dot"></span><span>启用租户与角色权限过滤</span></label><label class="d-choice d-checkbox d-check sel" data-cbid="c5" data-checked="1"><span class="d-radio-dot d-check-dot"></span><span>过滤失效文档</span></label><div class="d-row" style=""><span class="d-label">Top-K 检索数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3</strong></p></div><div class="d-slider-wrap" data-slider="c6"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c6">3</span></div><input type="range" class="d-slider-input" min="1" max="6" step="1" value="3" style="--fill:40.00%" data-sid="c6" aria-label="滑块"/></div><hr class="d-divider"/><p class="d-p"><strong>检索结果：1 条</strong></p><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><p class="d-p"><strong>C1</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">相似度 0.96</div></div><p class="d-p">普通员工住宿上限400元/晚</p><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#64748b;width:96%;height:6px;border-radius:999px;"></div></div><div class="d-caption">企业 A · 普通员工 · 现行有效</div></div><hr class="d-divider"/><p class="d-p"><strong>模拟生成结果</strong></p><p class="d-p">普通员工住宿上限400元/晚。来源：C1。</p></div>
```

建议你分别关闭版本过滤和权限过滤，观察检索结果如何变化。

即使将 Top-K 设置为1，也无法保证选中的第一条证据就是正确答案。因为向量检索并不理解企业制度的生效规则。

## 七、实践项目：确定最小可行产品

今天的项目暂时不追求一个完整的企业知识管理平台，而是先实现最核心的闭环。

| 功能 | 本课实现 |
|---|---|
| 文档入库 | 支持预定义文本 |
| 文档分块 | 按段落切分 |
| 文本向量化 | 本地教学向量 |
| 知识存储 | SQLite |
| 相似度检索 | 余弦相似度 |
| 租户与角色过滤 | 支持 |
| 文档有效性过滤 | 支持 |
| 模型生成 | 可替换 Mock |
| 引用校验 | 支持 |
| 无证据拒答 | 支持 |
| Web API | 后续扩展 |
| 真实身份认证 | 后续扩展 |

这里特意不引入 LangChain、LlamaIndex 等框架，因为你需要先理解这些框架背后的核心实现。

本课使用字符频次向量模拟检索，并不是实际的神经网络 Embedding。它能够帮助我们理解完整的数据流，但不能代表生产环境中的语义检索效果。

## 八、代码实践

### 8.1 环境准备

使用 Python 3.11 或更高版本，整个原型只依赖 Python 标准库。

```bash
mkdir day35
cd day35

python3 -m venv .venv
source .venv/bin/activate
```

本课不需要 API Key，不需要安装第三方依赖，也不需要下载大模型。

### 8.2 实现文本向量化与余弦相似度

```python
from collections import Counter
from math import sqrt

def embed(text):
    return dict(
        Counter(
            c for c in text.lower()
            if c.isalnum()
        )
    )

def cosine(a, b):
    dot = sum(
        value * b.get(key, 0)
        for key, value in a.items()
    )

    norm_a = sqrt(sum(v * v for v in a.values()))
    norm_b = sqrt(sum(v * v for v in b.values()))

    if not norm_a or not norm_b:
        return 0.0

    return dot / (norm_a * norm_b)
```

这段代码使用稀疏字典表示向量，每个字符对应一个维度。

例如：

```python
embed("住宿住宿报销")
```

会得到：

```json
{
  "住": 2,
  "宿": 2,
  "报": 1,
  "销": 1
}
```

它可以计算文字重合程度，却不具备真正的语义理解能力。例如，“住宿补贴”和“酒店费用”可能具有相近的业务含义，但字符频次向量不一定能识别这种关系。

### 8.3 实现完整知识库

将下面的代码保存为 `day35.py`。其中包含向量计算、SQLite 存储、知识入库、检索、生成、验证和自动化测试。

```python
import json
import sqlite3
from collections import Counter
from math import sqrt

def embed(text):
    return dict(Counter(
        c for c in text.lower()
        if c.isalnum()
    ))

def cosine(a, b):
    dot = sum(
        v * b.get(k, 0)
        for k, v in a.items()
    )
    na = sqrt(sum(v * v for v in a.values()))
    nb = sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0

class KnowledgeBase:

    def __init__(self, path="knowledge.db"):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row

        self.db.execute("""
            CREATE TABLE IF NOT EXISTS chunks (
                id INTEGER PRIMARY KEY,
                tenant TEXT NOT NULL,
                role TEXT NOT NULL,
                source TEXT NOT NULL,
                version INTEGER NOT NULL,
                active INTEGER NOT NULL,
                content TEXT NOT NULL,
                vector TEXT NOT NULL
            )
        """)
        self.db.commit()

    def ingest(
        self, tenant, role, source,
        version, text, active=True
    ):
        # 教学版：按非空段落分块
        chunks = [
            p.strip()
            for p in text.split("\n")
            if p.strip()
        ]

        with self.db:
            for chunk in chunks:
                self.db.execute("""
                    INSERT INTO chunks (
                        tenant, role, source,
                        version, active,
                        content, vector
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    tenant, role, source,
                    version, int(active),
                    chunk,
                    json.dumps(embed(chunk))
                ))

        return len(chunks)

    def retrieve(
        self, question, tenant, role,
        top_k=3, threshold=0.2
    ):
        if not question.strip():
            return []

        # 先过滤授权范围，再计算相似度
        rows = self.db.execute("""
            SELECT * FROM chunks
            WHERE tenant = ?
              AND (role = ? OR role = 'all')
              AND active = 1
        """, (tenant, role)).fetchall()

        q = embed(question)
        hits = []

        for row in rows:
            score = cosine(
                q, json.loads(row["vector"])
            )

            if score >= threshold:
                hits.append({
                    "id": row["id"],
                    "content": row["content"],
                    "source": row["source"],
                    "version": row["version"],
                    "score": score
                })

        hits.sort(
            key=lambda x: (-x["score"], x["id"])
        )

        return hits[:top_k]

    def close(self):
        self.db.close()

def mock_generator(question, evidence):
    # 抽取式 Mock：直接使用证据原文
    first = evidence[0]

    return {
        "answer": first["content"],
        "citation": first["id"]
    }

def ask(
    kb, question, tenant, role,
    generator=mock_generator
):
    evidence = kb.retrieve(
        question, tenant, role
    )

    if not evidence:
        return {"status": "no_evidence"}

    result = generator(question, evidence)

    if (
        not isinstance(result, dict)
        or set(result) != {"answer", "citation"}
        or type(result["citation"]) is not int
        or not isinstance(result["answer"], str)
    ):
        return {"status": "invalid"}

    cited = next((
        e for e in evidence
        if e["id"] == result["citation"]
    ), None)

    # 严格抽取式校验：
    # 不允许修改证据中的事实
    if (
        cited is None
        or result["answer"] != cited["content"]
    ):
        return {"status": "invalid"}

    return {
        "status": "ok",
        "answer": cited["content"],
        "citation": cited["id"],
        "source": cited["source"],
        "version": cited["version"]
    }

def seed(kb):
    kb.ingest(
        "A", "employee", "差旅制度",
        3, "普通员工住宿上限400元/晚"
    )
    kb.ingest(
        "A", "executive", "差旅制度",
        3, "高管住宿上限800元/晚"
    )
    kb.ingest(
        "A", "employee", "差旅制度",
        2, "普通员工住宿上限300元/晚",
        active=False
    )
    kb.ingest(
        "B", "employee", "差旅制度",
        1, "普通员工住宿上限900元/晚"
    )
    kb.ingest(
        "A", "all", "报销制度",
        1, "报销须提供有效发票"
    )

def run_tests():
    kb = KnowledgeBase(":memory:")
    seed(kb)

    q = "住宿上限是多少"

    try:
        a = ask(kb, q, "A", "employee")
        assert a["status"] == "ok"
        assert "400" in a["answer"]

        b = ask(kb, q, "A", "executive")
        assert "800" in b["answer"]

        c = ask(kb, q, "B", "employee")
        assert "900" in c["answer"]

        hits = kb.retrieve(q, "A", "employee")
        assert all(
            "300" not in e["content"]
            and "800" not in e["content"]
            and "900" not in e["content"]
            for e in hits
        )

        assert ask(
            kb, q, "C", "employee"
        )["status"] == "no_evidence"

        assert ask(
            kb, "火星气候", "A", "employee"
        )["status"] == "no_evidence"

        assert ask(
            kb, q, "A", "employee",
            lambda q, e: {
                "answer": "住宿上限500元/晚",
                "citation": e[0]["id"]
            }
        )["status"] == "invalid"

        assert ask(
            kb, q, "A", "employee",
            lambda q, e: {
                "answer": e[0]["content"],
                "citation": 99999
            }
        )["status"] == "invalid"

        print("8 test scenarios passed")

        print(json.dumps(
            a, ensure_ascii=False, indent=2
        ))

    finally:
        kb.close()

if __name__ == "__main__":
    run_tests()
```

### 8.4 运行与预期结果

```bash
python3 day35.py
```

预期终端输出如下：

```text
8 test scenarios passed
{
  "status": "ok",
  "answer": "普通员工住宿上限400元/晚",
  "citation": 1,
  "source": "差旅制度",
  "version": 3
}
```

注意：这是根据代码推导的预期结果，本次尚未实际执行完整源码测试，不将其标记为实测通过。

### 8.5 如何使用持久化数据库？

上面的测试使用 SQLite 内存数据库，程序退出后数据会消失。

如果希望知识库能够长期保存数据，可以新建 `demo.py`：

```python
from day35 import KnowledgeBase, seed, ask

kb = KnowledgeBase("knowledge.db")

count = kb.db.execute(
    "SELECT COUNT(*) FROM chunks"
).fetchone()[0]

if count == 0:
    seed(kb)

try:
    while True:
        question = input("请输入问题：").strip()

        if question == "exit":
            break

        result = ask(
            kb, question, "A", "employee"
        )
        print(result)
finally:
    kb.close()
```

运行：

```bash
python3 demo.py
```

这时，当前目录下会生成一个 `knowledge.db` 文件。重新启动程序后，已经保存的知识仍然存在。

这里使用固定的企业 A 和普通员工身份进行演示，生产系统必须从经过验证的身份认证上下文获取这些信息，不能信任客户端任意传入的租户和角色。

## 九、深入理解这套系统的关键设计

### 9.1 为什么需要独立的知识存储层？

大模型的参数不是企业数据库。

企业制度可能每天更新，而重新训练模型的成本远高于更新一份知识文档。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">企业制度更新过程</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <div class="d-caption">旧版 V2</div>
        <div class="d-title" style="font-size:1.55em">300元</div>
        <span style="color:var(--d-t2);font-size:.86em;">停止参与现行制度检索</span>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <div class="d-caption">新版 V3</div>
        <div class="d-title" style="font-size:1.55em">400元</div>
        <span style="color:#16a34a;font-size:.86em;">现行有效</span>
      </div>
    </div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">更新知识库及索引</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">同一个 LLM</p><div class="d-caption">无需重新训练，即可获得更新后的证据</div></div></div>
```

不过，当前代码中的 `active` 字段只是一个简化的版本管理机制。生产环境需要事务化版本切换，防止新旧制度同时生效。

### 9.2 为什么不能只使用相似度阈值？

假设系统检索到了如下证据。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">失效的住宿制度</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.98</span></div><div class="d-box d-bar" style="background:var(--d-track);height:12px;border-radius:4px;"><div class="d-box d-bar" style="background:#dc2626;width:98%;height:12px;border-radius:4px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">其他租户住宿制度</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.97</span></div><div class="d-box d-bar" style="background:var(--d-track);height:12px;border-radius:4px;"><div class="d-box d-bar" style="background:#dc2626;width:97%;height:12px;border-radius:4px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">当前有效住宿制度</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.96</span></div><div class="d-box d-bar" style="background:var(--d-track);height:12px;border-radius:4px;"><div class="d-box d-bar" style="background:#16a34a;width:96%;height:12px;border-radius:4px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">高管住宿制度</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.94</span></div><div class="d-box d-bar" style="background:var(--d-track);height:12px;border-radius:4px;"><div class="d-box d-bar" style="background:#dc2626;width:94%;height:12px;border-radius:4px;"></div></div></div><div class="d-caption">构造的教学数据：相关性最高的文档不一定具有业务适用性。</div></div>
```

如果将阈值设置为0.97，反而可能过滤掉正确答案。

因此，相似度阈值必须结合实际业务评测进行调整，不能将相似度分数直接当成事实正确的概率。

### 9.3 为什么本课使用严格抽取式答案？

本课的验证器要求：

```python
result["answer"] == cited["content"]
```

这种方式非常严格，甚至不允许模型对证据进行同义改写。

这样设计的好处是，可以防止模型随意改变原文中的金额、日期或其他条件。

缺点是，它无法很好地处理跨文档总结、复杂推理和自然语言改写。

| 生成方式 | 灵活性 | 验证难度 |
|---|---|---|
| 原文抽取 | 低 | 较低 |
| 结构化事实生成 | 中 | 中 |
| 多文档自由文本总结 | 高 | 高 |

在企业实际项目中，可以根据业务风险选择不同的生成策略，而不是所有问题都采用自由文本生成。

## 十、RAG 系统性能与成本

假设企业拥有10万条知识片段，真实 Embedding 模型的输出维度为1536，向量使用 float32 存储。

仅向量本身需要的原始空间为：

$$
100000 \times 1536 \times 4
$$

约为614.4 MB，不包括原文、元数据、索引结构和数据库额外开销。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">企业知识库容量估算器</div><div class="d-row" style=""><span class="d-label">知识片段数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>100,000</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">100000</span></div><input type="range" class="d-slider-input" min="10000" max="1000000" step="10000" value="100000" style="--fill:9.09%" data-sid="c1" aria-label="滑块"/></div><span class="d-label">Embedding 维度</span><div class="d-radiogroup" data-rgid="c2" data-value="1536" style="display:flex;flex-direction:row;gap:8px;flex-wrap:wrap;"><label class="d-choice d-radio" data-rval="384"><span class="d-radio-dot"></span><span>384</span></label><label class="d-choice d-radio" data-rval="768"><span class="d-radio-dot"></span><span>768</span></label><label class="d-choice d-radio" data-rval="1536"><span class="d-radio-dot"></span><span>1536</span></label><label class="d-choice d-radio" data-rval="3072"><span class="d-radio-dot"></span><span>3072</span></label></div><span class="d-label">向量元素类型</span><div class="d-radiogroup" data-rgid="c3" data-value="4" style="display:flex;flex-direction:row;gap:8px;flex-wrap:wrap;"><label class="d-choice d-radio" data-rval="4"><span class="d-radio-dot"></span><span>float32</span></label><label class="d-choice d-radio" data-rval="2"><span class="d-radio-dot"></span><span>float16</span></label></div><hr class="d-divider"/><div class="d-caption">原始向量存储空间</div><div class="d-title" style="font-size:1.55em">614.4 MB</div><hr class="d-divider"/><div class="d-row" style=""><span class="d-label">每次检索 Top-K</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>5</strong></p></div><div class="d-slider-wrap" data-slider="c4"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c4">5</span></div><input type="range" class="d-slider-input" min="1" max="20" step="1" value="5" style="--fill:21.05%" data-sid="c4" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">平均片段 Token 数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>500</strong></p></div><div class="d-slider-wrap" data-slider="c5"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c5">500</span></div><input type="range" class="d-slider-input" min="100" max="2000" step="100" value="500" style="--fill:21.05%" data-sid="c5" aria-label="滑块"/></div><div class="d-caption">每次请求附加的证据 Token</div><div class="d-title" style="font-size:1.55em">2,500 Tokens</div><div class="d-caption">未计入系统提示词、用户问题、历史消息、输出 Token 和索引额外空间。</div></div>
```

这也是为什么企业知识库不能盲目增加 Chunk 大小和 Top-K 数量。

检索更多内容可能提高召回率，但同时也会增加模型调用成本、上下文长度和潜在干扰信息。

## 十一、距离企业生产环境还有多远？

今天的系统已经覆盖 RAG 的基本闭环，但不能直接投入生产。

| 当前教学实现 | 生产环境改进 |
|---|---|
| 字符频次向量 | 真实 Embedding 模型 |
| 按换行分块 | 按标题、段落和业务语义分块 |
| SQLite 全量相似度计算 | 向量索引与混合检索 |
| 固定身份参数 | 身份认证、RBAC |
| 简化版本字段 | 事务化版本发布与回滚 |
| 单片段抽取式回答 | 多证据生成与逐声明校验 |
| 固定相似度阈值 | 基于业务数据调优 |
| 同步入库 | 异步任务队列 |
| 少量测试样本 | 系统化评测与回归测试 |
| 无完整冲突检测 | 证据冲突处理与人工确认 |

还有一个重要问题：本课的严格原文校验只能证明答案没有修改引用内容，不能证明检索到的内容真正回答了用户的问题。

这需要通过检索评测、业务规则和必要的语义验证进一步解决。

## 十二、如何验收企业知识库？

知识库系统的验收不能只检查“是否能回答问题”。

例如，下面是一组构造的100条评测数据：

```chart
{"chartType":"bar","xKey":"category","series":[{"dataKey":"count","label":"测试样本数"}],"data":[{"category":"正常问答","count":40},{"category":"无证据问题","count":20},{"category":"权限隔离","count":15},{"category":"过期知识","count":10},{"category":"证据冲突","count":10},{"category":"恶意输入","count":5}]}
```

企业可以根据自己的业务场景建立评测集，重点关注以下指标。

| 指标 | 含义 |
|---|---|
| Recall@K | 正确证据是否出现在前K条检索结果中 |
| Answer Accuracy | 最终答案的正确率 |
| Citation Accuracy | 引用是否正确且支持答案 |
| Abstention Accuracy | 应拒答的问题是否正确拒答 |
| Unauthorized Retrieval Rate | 未授权知识进入检索结果的比例 |
| P95 Latency | 95%的请求能够在多长时间内完成 |
| Cost per Query | 单次问答平均成本 |

对于权限隔离测试，应将未授权数据进入模型上下文视为严重失败，而不是普通的答案质量问题。

## 十三、RAG 与 Agent 到底有什么关系？

这是结束第五周课程之前，必须建立的一个认知。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">用户提出业务任务</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><span class="d-icon">🧠</span><p class="d-p"><strong>Agent 控制层</strong></p><div class="d-caption">任务理解 · 规划 · 工具选择 · 状态管理</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span><div class="d-caption">根据任务选择工具</div></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;color:#16a34a;">📖</span>
        <strong>RAG</strong>
        <div class="d-caption">查询知识</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;">🗄️</span>
        <strong>SQL</strong>
        <div class="d-caption">查询数据</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;">🔌</span>
        <strong>API</strong>
        <div class="d-caption">执行业务</div>
      </div>
    </div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">验证结果 · 必要时人工审批</p></div></div>
```

RAG 主要解决的是知识获取问题，Agent 主要解决的是任务执行和决策编排问题。

一个企业 Agent 可以先通过 RAG 查询报销制度，再通过业务 API 查询员工报销记录，最后根据业务规则生成报销建议。

但是，是否批准报销仍然应该由企业授权系统和审批流程决定。

所以，本周开发的知识库系统不是最终的 Agent，而是未来 Agent 可以调用的一项基础能力。

## 十四、课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第五周项目验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/7</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行完整知识库原型**
      <div class="d-caption">验收：8个测试场景全部通过，并保留实际终端输出。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：实现持久化知识库**
      <div class="d-caption">验收：程序重启后仍可检索原有知识，重复启动不重复导入演示数据。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：新增IT权限管理制度**
      <div class="d-caption">验收：至少新增5个知识片段，并能够返回相关证据及引用。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：实现文档版本切换**
      <div class="d-caption">验收：V4生效后V3不再参与现行问答，切换操作使用数据库事务。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加证据冲突检测**
      <div class="d-caption">验收：同范围、同业务事实存在冲突时拒答，而不是简单选择第一条证据。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：接入真实Embedding模型**
      <div class="d-caption">验收：替换向量化模块，重新构建索引，并比较至少20条问题的检索效果。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c7" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：封装FastAPI服务**
      <div class="d-caption">验收：提供问答接口、输入校验及自动化接口测试。</div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-copy-text="第五周项目作业记录
- [ ] 运行完整知识库原型
验收：8个测试场景全部通过，并保留实际终端输出。
- [ ] 实现持久化知识库
验收：程序重启后仍可检索原有知识，重复启动不重复导入演示数据。
- [ ] 新增IT权限管理制度
验收：至少新增5个知识片段，并能够返回相关证据及引用。
- [ ] 实现文档版本切换
验收：V4生效后V3不再参与现行问答，切换操作使用数据库事务。
- [ ] 增加证据冲突检测
验收：同范围、同业务事实存在冲突时拒答，而不是简单选择第一条证据。
- [ ] 接入真实Embedding模型
验收：替换向量化模块，重新构建索引，并比较至少20条问题的检索效果。
- [ ] 封装FastAPI服务
验收：提供问答接口、输入校验及自动化接口测试。">复制作业记录</button></div>
```

建议将这个项目保留在自己的代码仓库中。后续学习 Agent 记忆、工具调用、企业权限和系统部署时，可以继续扩展，而不需要每周都从零创建一个互不相关的项目。

## 十五、课后自测

提交自测

## 十六、第五周知识体系总结

**企业知识库与 RAG**

```svg
<svg viewBox="0 0 340 25" width="100%" height="25px">
    <path d="M170 0 V12 H85 V25 M170 12 H255 V25" stroke="currentColor" opacity=".45" fill="none"></path>
  </svg>
```

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **知识表示**

            <span style="font-size:.86em;">Day29 · Embedding</span>

            <span style="font-size:.86em;">Day30 · 向量相似度</span>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **知识管理**

            <span style="font-size:.86em;">Day31 · Chunking</span>

            <span style="font-size:.86em;">Day32 · 向量数据库</span>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **知识应用**

            <span style="font-size:.86em;">Day33 · RAG 检索与生成</span>

            <span style="font-size:.86em;">Day34 · 引用溯源与幻觉</span>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **工程集成**

            <span style="font-size:.86em;">Day35 · 企业知识库项目</span>

            <span style="font-size:.86em;">权限、版本、测试与验证</span>

        </div>
      </div></div>
```

第五周最重要的收获，不是学会调用某个向量数据库，而是理解企业知识如何被组织、检索、授权、使用和验证。

真正有价值的企业 AI 系统，需要让大模型建立在可信知识和可控业务逻辑之上。

## 十七、参考资料

| 资料 | 学习重点 |
|---|---|
| [RAG 原始论文（2020）](https://arxiv.org/abs/2005.11401) | 检索增强生成原理 |
| [Sentence-BERT（2019）](https://arxiv.org/abs/1908.10084) | 句子语义向量表示 |
| [ALCE（2023）](https://arxiv.org/abs/2305.14627) | 引用生成与评测 |
| [Python SQLite 官方文档](https://docs.python.org/3/library/sqlite3.html) | 数据库访问与事务 |
| [SQLite 官方文档](https://www.sqlite.org/docs.html) | 数据持久化机制 |
| [FastAPI 官方文档](https://fastapi.tiangolo.com/) | 后续 API 服务扩展 |

本课采用经典技术原理与 Python 标准库，没有依赖频繁变化的模型 SDK。上述参考资料本次未进行实时在线核验。

## 参考答案

| 题号 | 答案 | 核心知识点 |
|---|---|---|
| 1 | B | 入库与问答链路分离 |
| 2 | C | 相关性不等于业务适用性 |
| 3 | A | Embedding 向量空间一致性 |
| 4 | D | 最小权限与数据隔离 |
| 5 | B | RAG 是 Agent 的知识获取能力 |

**课程已推进至第35课，第五周课程推送结束。下一课从 W6 Day1《Agent 短期记忆》继续，不重复此前课程。**
