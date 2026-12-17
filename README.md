# AI Agent 从零到企业实战

[![Code: MIT](https://img.shields.io/badge/Code-MIT-green.svg)](LICENSE)
[![Content: CC BY-NC-SA 4.0](https://img.shields.io/badge/Content-CC%20BY--NC--SA%204.0-blue.svg)](CONTENT_LICENSE.md)
[![Commercial: by request](https://img.shields.io/badge/Commercial%20license-on%20request-orange.svg)](COMMERCIAL-LICENSE.md)

> 一套 84 课、12 周的中文 AI Agent 系统课程：从大模型基础原理，
> 一路走到企业级 Agent 的架构、安全、评测、部署与 Capstone 实战。

> 全部课文约 118.8 万字，纯 Markdown，可直接用 GitHub / Obsidian / VS Code 阅读。

## 这套课程讲什么

课程按「每周 7 课、共 12 周」组织，每一课都是一份独立文档，
典型结构为：学习目标 → 原理讲解 → 图解与示例 → 编程实践 → 课后自测 → 延伸阅读。

十二周主线：

- **第 1 周 · 大模型基础**
- **第 2 周 · Prompt 与工具调用**
- **第 3 周 · Agent 基础与控制循环**
- **第 4 周 · 工程化 Agent 服务**
- **第 5 周 · RAG 与知识库**
- **第 6 周 · 记忆、规划与人在环路**
- **第 7 周 · 编排、多 Agent 与 MCP**
- **第 8 周 · 企业系统集成**
- **第 9 周 · Agent 安全**
- **第 10 周 · 评测、可观测与成本**
- **第 11 周 · 架构、部署与运维**
- **第 12 周 · Capstone 企业实战**

内容取向是「工程化」而非「调包演示」：强调控制权边界、状态与持久化、
结构化输出、上下文预算、失败重试、幂等、评测与成本、灰度与回滚等
真正决定企业项目能否上线的部分。

## 学习门槛

| 项目 | 要求 |
|---|---|
| 编程语言 | Python 3.11+（会写函数、类、异步基础即可） |
| 前置知识 | 了解 HTTP / JSON / 命令行；不需要机器学习或数学推导背景 |
| 大模型经验 | 不要求。第 1–2 周从 Token、上下文窗口、Prompt 讲起 |
| 环境与费用 | 每课 frontmatter 标注了 `environment` 与 `api_cost`；多数课程为 0 元，Mock 模式可无密钥运行 |
| 硬件 | 普通笔记本即可，无需 GPU |

课程中的概念图解与交互演示（进度条、概率分布、自测题等）在本仓库
降级为纯文本与表格；需要交互体验时可配合配套的离线阅读器使用。

## 课程大纲

### 第 1 周 · 大模型基础

| 课号 | 标题 |
|---|---|
| Day 01 | [认识 AI、机器学习、深度学习与生成式 AI](lessons/week-01/day-01.md) |
| Day 02 | [大语言模型究竟是如何生成文字的？](lessons/week-01/day-02.md) |
| Day 03 | [Token、Tokenizer 与上下文窗口](lessons/week-01/day-03.md) |
| Day 04 | [提示词与角色消息——大模型如何理解指令？](lessons/week-01/day-04.md) |
| Day 05 | [结构化输出 JSON——让大模型真正接入业务程序](lessons/week-01/day-05.md) |
| Day 06 | [模型 API 与成本管理](lessons/week-01/day-06.md) |
| Day 07 | [从零实现 LLM 问答 CLI](lessons/week-01/day-07.md) |

### 第 2 周 · Prompt 与工具调用

| 课号 | 标题 |
|---|---|
| Day 08 | [Prompt Engineering——提示词设计的基本原则](lessons/week-02/day-08.md) |
| Day 09 | [Few-shot Prompting——大模型如何通过示例学习任务](lessons/week-02/day-09.md) |
| Day 10 | [复杂任务的分步执行与边界控制](lessons/week-02/day-10.md) |
| Day 11 | [Tool Calling——大模型如何调用外部工具？](lessons/week-02/day-11.md) |
| Day 12 | [流式响应与错误处理](lessons/week-02/day-12.md) |
| Day 13 | [模型评测：如何判断 AI 应用到底好不好用？](lessons/week-02/day-13.md) |
| Day 14 | [实战：从零开发一个能够调用天气和计算器的 AI 助理](lessons/week-02/day-14.md) |

### 第 3 周 · Agent 基础与控制循环

| 课号 | 标题 |
|---|---|
| Day 15 | [什么才是真正的 AI Agent？](lessons/week-03/day-15.md) |
| Day 16 | [工作流与 Agent 的本质区别](lessons/week-03/day-16.md) |
| Day 17 | [深入理解 Agent Loop：智能体控制循环](lessons/week-03/day-17.md) |
| Day 18 | [状态机：让 Agent 的执行过程可控](lessons/week-03/day-18.md) |
| Day 19 | [工具注册与 Schema：构建 Agent 的能力体系](lessons/week-03/day-19.md) |
| Day 20 | [失败重试与终止条件：防止 Agent 失控](lessons/week-03/day-20.md) |
| Day 21 | [周综合项目：从零实现任务分解 Agent](lessons/week-03/day-21.md) |

### 第 4 周 · 工程化 Agent 服务

| 课号 | 标题 |
|---|---|
| Day 22 | [Python 工程环境与 FastAPI：让 Agent 成为一个服务](lessons/week-04/day-22.md) |
| Day 23 | [LLM SDK 封装与模型适配器](lessons/week-04/day-23.md) |
| Day 24 | [Agent 工具执行层（Tool Execution Layer）](lessons/week-04/day-24.md) |
| Day 25 | [文件与网页检索工具](lessons/week-04/day-25.md) |
| Day 26 | [Agent 日志与 Trace](lessons/week-04/day-26.md) |
| Day 27 | [Agent 单元测试与 Mock](lessons/week-04/day-27.md) |
| Day 28 | [构建个人 Agent API 服务](lessons/week-04/day-28.md) |

### 第 5 周 · RAG 与知识库

| 课号 | 标题 |
|---|---|
| Day 29 | [Embedding：计算机如何理解文本的语义？](lessons/week-05/day-29.md) |
| Day 30 | [向量相似度：计算机如何衡量语义距离？](lessons/week-05/day-30.md) |
| Day 31 | [文档分块 Chunking：为什么不能直接把整篇文档向量化？](lessons/week-05/day-31.md) |
| Day 32 | [向量数据库：百万级向量如何实现快速检索？](lessons/week-05/day-32.md) |
| Day 33 | [RAG 检索增强生成：让大模型真正使用企业私有知识](lessons/week-05/day-33.md) |
| Day 34 | [引用溯源与幻觉：如何让企业 AI 的答案可信？](lessons/week-05/day-34.md) |
| Day 35 | [周实践：构建企业知识库问答系统](lessons/week-05/day-35.md) |

### 第 6 周 · 记忆、规划与人在环路

| 课号 | 标题 |
|---|---|
| Day 36 | [Agent 短期记忆：为什么 AI 会忘记刚才发生的事情？](lessons/week-06/day-36.md) |
| Day 37 | [Agent 持久化记忆：如何让 AI 在重启后依然记得过去？](lessons/week-06/day-37.md) |
| Day 38 | [上下文压缩：如何让 Agent 用更少的 Token 完成复杂任务？](lessons/week-06/day-38.md) |
| Day 39 | [会话状态：Agent 如何知道自己执行到了哪一步？](lessons/week-06/day-39.md) |
| Day 40 | [任务规划：Agent 如何将复杂目标拆解成可执行步骤？](lessons/week-06/day-40.md) |
| Day 41 | [Human-in-the-loop：如何让人类参与 Agent 的决策与执行？](lessons/week-06/day-41.md) |
| Day 42 | [周实战：构建一个支持多轮交互的企业任务助手](lessons/week-06/day-42.md) |

### 第 7 周 · 编排、多 Agent 与 MCP

| 课号 | 标题 |
|---|---|
| Day 43 | [工作流编排：Workflow Orchestration 的原理与实现](lessons/week-07/day-43.md) |
| Day 44 | [并发与异步：让 Agent 工作流高效执行](lessons/week-07/day-44.md) |
| Day 45 | [LangGraph 与无框架开发对比](lessons/week-07/day-45.md) |
| Day 46 | [Agent 状态持久化与断点恢复](lessons/week-07/day-46.md) |
| Day 47 | [多 Agent 协作的原理与适用场景](lessons/week-07/day-47.md) |
| Day 48 | [MCP 工具协议：让 Agent 标准化接入外部世界](lessons/week-07/day-48.md) |
| Day 49 | [周实战：构建研究与总结 Agent 工作流](lessons/week-07/day-49.md) |

### 第 8 周 · 企业系统集成

| 课号 | 标题 |
|---|---|
| Day 50 | [SQL 与数据访问：让 Agent 安全地查询企业数据库](lessons/week-08/day-50.md) |
| Day 51 | [企业业务 API：如何让 Agent 调用真实业务系统](lessons/week-08/day-51.md) |
| Day 52 | [身份认证与 RBAC：如何控制企业 Agent 的访问权限](lessons/week-08/day-52.md) |
| Day 53 | [租户隔离：如何防止企业 Agent 跨租户数据泄露](lessons/week-08/day-53.md) |
| Day 54 | [审批链：让 Agent 安全执行高风险操作](lessons/week-08/day-54.md) |
| Day 55 | [审计日志：让企业 Agent 的每一次操作都有迹可循](lessons/week-08/day-55.md) |
| Day 56 | [周项目：实现只读企业运营 Agent](lessons/week-08/day-56.md) |

### 第 9 周 · Agent 安全

| 课号 | 标题 |
|---|---|
| Day 57 | [Prompt Injection：为什么 Agent 会被恶意指令欺骗？](lessons/week-09/day-57.md) |
| Day 58 | [工具与权限隔离：如何给 Agent 建立真正的权限边界？](lessons/week-09/day-58.md) |
| Day 59 | [敏感数据与 PII：如何防止企业 Agent 泄露敏感信息？](lessons/week-09/day-59.md) |
| Day 60 | [沙箱与最小权限：如何限制 Agent 的实际执行能力？](lessons/week-09/day-60.md) |
| Day 61 | [输出校验：为什么不能直接信任大模型生成的结果？](lessons/week-09/day-61.md) |
| Day 62 | [红队测试：如何主动发现企业 Agent 的安全漏洞？](lessons/week-09/day-62.md) |
| Day 63 | [实战项目：企业 Agent 安全加固](lessons/week-09/day-63.md) |

### 第 10 周 · 评测、可观测与成本

| 课号 | 标题 |
|---|---|
| Day 64 | [评测数据集：如何科学衡量 Agent 的能力？](lessons/week-10/day-64.md) |
| Day 65 | [任务成功率：Agent 到底有没有完成任务？](lessons/week-10/day-65.md) |
| Day 66 | [回归评测：如何防止 Agent 越改越差？](lessons/week-10/day-66.md) |
| Day 67 | [可观测性：如何看清 Agent 的内部运行过程？](lessons/week-10/day-67.md) |
| Day 68 | [成本与延迟指标：如何衡量 Agent 的运行效率？](lessons/week-10/day-68.md) |
| Day 69 | [缓存降本：Prompt Cache、语义缓存与工具结果缓存](lessons/week-10/day-69.md) |
| Day 70 | [实战：建立企业 Agent 自动化评测流水线](lessons/week-10/day-70.md) |

### 第 11 周 · 架构、部署与运维

| 课号 | 标题 |
|---|---|
| Day 71 | [企业 Agent 系统的架构分层设计](lessons/week-11/day-71.md) |
| Day 72 | [任务队列与 Agent 异步执行机制](lessons/week-11/day-72.md) |
| Day 73 | [企业 Agent 的数据库与消息系统设计](lessons/week-11/day-73.md) |
| Day 74 | [使用 Docker 部署企业 Agent 系统](lessons/week-11/day-74.md) |
| Day 75 | [企业 Agent 的 CI/CD 持续集成与持续交付](lessons/week-11/day-75.md) |
| Day 76 | [企业 Agent 的监控与告警体系](lessons/week-11/day-76.md) |
| Day 77 | [实战：部署企业级 Agent 服务](lessons/week-11/day-77.md) |

### 第 12 周 · Capstone 企业实战

| 课号 | 标题 |
|---|---|
| Day 78 | [企业 AI Agent 的业务场景选择与 ROI](lessons/week-12/day-78.md) |
| Day 79 | [企业 Agent 的需求分析与验收标准](lessons/week-12/day-79.md) |
| Day 80 | [企业知识库与业务系统集成](lessons/week-12/day-80.md) |
| Day 81 | [端到端 Capstone 企业 Agent 开发](lessons/week-12/day-81.md) |
| Day 82 | [企业 Agent 安全与评测验收](lessons/week-12/day-82.md) |
| Day 83 | [企业 Agent 灰度上线与回滚](lessons/week-12/day-83.md) |
| Day 84 | [最终答辩与后续学习路线图](lessons/week-12/day-84.md) |

## 目录结构

```text
AI-Agent-Lessons/
├── README.md              本文件
├── LICENSE                代码协议（MIT）
├── CONTENT_LICENSE.md     内容协议（CC BY-NC-SA 4.0）
├── COMMERCIAL-LICENSE.md  商业授权说明（双许可中的商业线）
├── curriculum.yaml        84 课元数据配置（可改造成自己的学习路径）
├── catalog.json           机器可读的课程清单
├── lessons/               84 篇课文，按周分目录
│   ├── week-01/day-01.md … day-07.md
│   └── …
├── docs/LICENSE-CHOICES.md 开源协议选型对比与决策记录
├── docs/REVIEW.md           内容审核报告（准确性与逻辑一致性）
├── assets/sponsor/         赞赏码图片
│
├── tools/                  构建工具链
│   ├── build_reader.py     构建单文件交互式阅读器
│   ├── dil_render.js       DIL 渲染引擎（ChatGPT 组件 → HTML）
│   ├── dil_to_md.js        DIL → Markdown 转换
│   ├── build_opensource.py 课文清洗与仓库生成
│   ├── prepare_data.py     课程源数据预处理（隐私脱敏）
│   ├── build_vendor.py     生成 vendor/ 离线资源
│   └── site_index.html     站点首页模板
├── data/lessons_raw.json   课程源数据（84 课 DIL 原文，已脱敏）
├── vendor/                 离线第三方资源（KaTeX / highlight.js）
├── package.json            构建依赖声明
└── .github/workflows/      Pages 自动部署流水线
```

每篇课文的 frontmatter 含 `lesson` / `week` / `day` / `title`，
以及可用时标注的 `duration` / `environment` / `api_cost` / `level`，
并统一标注 `license: CC-BY-NC-SA-4.0`。

## 在线阅读

**https://junsong.github.io/AI-Agent-Lessons/**

交互式阅读器由本仓库的构建链自动生成并部署（GitHub Actions → Pages）。
它是**单文件、零外部请求**的 HTML，可直接下载到本地离线使用：
滑块可拖动、自测题可作答、图表与公式完整渲染、代码块带行号与语法高亮。

## 怎么开始

1. 打开 [在线阅读器](https://junsong.github.io/AI-Agent-Lessons/reader.html)，
   或从 [Day 01](lessons/week-01/day-01.md) 开始顺序阅读。
2. 用 Obsidian 打开 `lessons/` 作为库，或用任意 Markdown 阅读器打开单篇。
3. 想自定义学习路径，改 `curriculum.yaml`（删减课次、调整周次、改写标题）。

## 本地构建

```bash
npm install                 # 安装构建依赖（KaTeX / highlight.js / esbuild）
python3 tools/build_reader.py dist/reader.html   # 生成交互式阅读器
node tools/dil_to_md.js && python3 tools/build_opensource.py   # 重新生成 Markdown 课文
```

`vendor/` 下的离线资源已随仓库提交，因此构建无需联网。
需要升级第三方资源时，执行 `python3 tools/build_vendor.py` 重新生成。

## 赞赏

如果这套课程帮你省下了时间，欢迎请我喝杯咖啡，支持后续更新与维护。

<p align="center">
  <img src="assets/sponsor/wechat-sponsor.jpg" alt="微信赞赏码" width="300" />
</p>

## 开源协议

本项目采用**双许可**：

- **代码与配置**（构建脚本、`curriculum.yaml` / `catalog.json` 的数据结构、示例代码）：[MIT](LICENSE)，可自由使用（含商用）。
- **课程内容**（84 篇课文、大纲、讲解、图表文字、自测题）：[CC BY-NC-SA 4.0](CONTENT_LICENSE.md)，可署名转载、翻译、演绎与非商业教学，**禁止商业使用**，衍生作品须以相同协议开放。
- **商业授权**：企业内训、付费课程、付费专栏、商业产品集成等商业场景需另行取得授权，见 [COMMERCIAL-LICENSE.md](COMMERCIAL-LICENSE.md)。

完整选型对比与决策记录见 [docs/LICENSE-CHOICES.md](docs/LICENSE-CHOICES.md)。

课程内容经过一轮系统审核（知识准确性、逻辑一致性、结构完整性），
审核方法、已修复问题与待确认事项见 [docs/REVIEW.md](docs/REVIEW.md)。

## 贡献

欢迎提 Issue 反馈错字、失效链接、代码问题与内容勘误；
也欢迎提交 PR 补充示例代码或改进讲解。
提交 PR 即表示同意贡献内容按上述内容协议（CC BY-NC-SA 4.0）发布。

## 说明

课程内容为教学用途，其中的模型行为、Token 统计与成本数字多为教学假设或估算，
不构成生产环境的性能或费用承诺。
