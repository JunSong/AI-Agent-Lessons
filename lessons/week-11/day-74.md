---
lesson: 74
week: 11
day: 4
title: "使用 Docker 部署企业 Agent 系统"
duration: "70分钟"
license: CC-BY-NC-SA-4.0
---
# 第 74 课：使用 Docker 部署企业 Agent 系统
上一课，我们学习了企业 Agent 的数据库与消息系统设计，以及如何通过 Transactional Outbox 和 Inbox 解决消息可靠投递与重复消费问题。

今天，我们要解决的是从开发走向交付的问题：

**一个在开发人员电脑上正常运行的 Agent 系统，如何可靠地部署到企业服务器上，并且能够重复部署、升级、迁移和回滚？**

Docker 不会让 Agent 变得更聪明，但它能够让 Agent 的运行环境更加标准化、可控和易于交付。

## 一、学习目标

| 学习目标 | 时间 |
|---|---|
| 理解容器、镜像、镜像分层及容器隔离的底层原理 | 25分钟 |
| 掌握 Dockerfile、Compose、网络、数据卷和密钥管理 | 20分钟 |
| 完成一个包含 API、Worker 和持久化存储的 Agent 部署实验 | 25分钟 |

## 二、为什么需要 Docker？

### 2.1 从一个真实的软件工程问题说起

假设我们已经开发完成了一个企业知识库 Agent。

开发环境使用 Python 3.11、FastAPI、SQLite 和若干 Python 依赖包。现在需要将它部署到测试环境和生产环境。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 245" width="100%">

      <rect x="4" y="5" width="104" height="155" rx="7" stroke="#94a3b8" fill="#64748b" fill-opacity=".05"></rect>
      <text x="56" y="25" font-size="12" text-anchor="middle" font-weight="bold" fill="currentColor">开发环境</text>
      <rect x="13" y="37" width="86" height="27" rx="4" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="56" y="54" text-anchor="middle" font-size="11" fill="currentColor">Agent 源码</text>

        <rect x="13" y="70" width="86" height="23" rx="3" fill="#64748b" fill-opacity=".09"></rect>
        <text x="56" y="85" text-anchor="middle" font-size="10" fill="currentColor">Python 3.11</text>

        <rect x="13" y="97" width="86" height="23" rx="3" fill="#64748b" fill-opacity=".09"></rect>
        <text x="56" y="112" text-anchor="middle" font-size="10" fill="currentColor">依赖版本 A</text>

        <rect x="13" y="124" width="86" height="23" rx="3" fill="#64748b" fill-opacity=".09"></rect>
        <text x="56" y="139" text-anchor="middle" font-size="10" fill="currentColor">macOS</text>

      <text x="56" y="180" font-size="12" text-anchor="middle" fill="#059669">运行正常</text>

      <rect x="118" y="5" width="104" height="155" rx="7" stroke="#94a3b8" fill="#64748b" fill-opacity=".05"></rect>
      <text x="170" y="25" font-size="12" text-anchor="middle" font-weight="bold" fill="currentColor">测试环境</text>
      <rect x="127" y="37" width="86" height="27" rx="4" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="170" y="54" text-anchor="middle" font-size="11" fill="currentColor">Agent 源码</text>

        <rect x="127" y="70" width="86" height="23" rx="3" fill="#64748b" fill-opacity=".09"></rect>
        <text x="170" y="85" text-anchor="middle" font-size="10" fill="currentColor">Python 3.10</text>

        <rect x="127" y="97" width="86" height="23" rx="3" fill="#64748b" fill-opacity=".09"></rect>
        <text x="170" y="112" text-anchor="middle" font-size="10" fill="currentColor">依赖版本 B</text>

        <rect x="127" y="124" width="86" height="23" rx="3" fill="#64748b" fill-opacity=".09"></rect>
        <text x="170" y="139" text-anchor="middle" font-size="10" fill="currentColor">Ubuntu</text>

      <text x="170" y="180" font-size="12" text-anchor="middle" fill="#dc2626">接口报错</text>

      <rect x="232" y="5" width="104" height="155" rx="7" stroke="#94a3b8" fill="#64748b" fill-opacity=".05"></rect>
      <text x="284" y="25" font-size="12" text-anchor="middle" font-weight="bold" fill="currentColor">生产环境</text>
      <rect x="241" y="37" width="86" height="27" rx="4" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="284" y="54" text-anchor="middle" font-size="11" fill="currentColor">Agent 源码</text>

        <rect x="241" y="70" width="86" height="23" rx="3" fill="#64748b" fill-opacity=".09"></rect>
        <text x="284" y="85" text-anchor="middle" font-size="10" fill="currentColor">Python 3.12</text>

        <rect x="241" y="97" width="86" height="23" rx="3" fill="#64748b" fill-opacity=".09"></rect>
        <text x="284" y="112" text-anchor="middle" font-size="10" fill="currentColor">缺少系统库</text>

        <rect x="241" y="124" width="86" height="23" rx="3" fill="#64748b" fill-opacity=".09"></rect>
        <text x="284" y="139" text-anchor="middle" font-size="10" fill="currentColor">Linux</text>

      <text x="284" y="180" font-size="12" text-anchor="middle" fill="#dc2626">启动失败</text>

    <path d="M56 190 V205 H284 V190 M170 190 V205 V215" stroke="#94a3b8" fill="none"></path>
    <text x="170" y="235" font-size="12" text-anchor="middle" fill="currentColor">相同源码，不同运行环境，不同结果</text>
  </svg><div class="d-caption">图1：传统部署方式中的环境差异问题。</div></div>
```

传统部署往往只交付源码或者编译产物，然后由运维人员安装运行环境。

这会产生很多问题：Python 版本不一致、系统依赖缺失、软件包版本冲突、环境配置遗漏，以及不同项目之间的依赖污染。

Docker 的解决思路是：**不仅交付应用程序，还将应用程序所需要的用户态运行环境一起打包。**

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 235" width="100%">
    <rect x="95" y="5" width="150" height="110" rx="7" stroke="#2563eb" fill="#2563eb" fill-opacity=".06"></rect>
    <text x="170" y="23" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Agent Docker Image</text>

      <rect x="105" y="32" width="130" height="16" rx="3" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="170" y="44" font-size="10" text-anchor="middle" fill="currentColor">Agent 应用程序</text>

      <rect x="105" y="51" width="130" height="16" rx="3" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="170" y="63" font-size="10" text-anchor="middle" fill="currentColor">Python 运行时</text>

      <rect x="105" y="70" width="130" height="16" rx="3" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="170" y="82" font-size="10" text-anchor="middle" fill="currentColor">Python 依赖包</text>

      <rect x="105" y="89" width="130" height="16" rx="3" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="170" y="101" font-size="10" text-anchor="middle" fill="currentColor">用户态系统库</text>

    <path d="M170 115 V135 H55 V150 M170 135 V150 M170 135 H285 V150" stroke="#64748b" fill="none"></path>

      <rect x="5" y="150" width="100" height="55" rx="6" stroke="#059669" fill="#059669" fill-opacity=".06"></rect>
      <text x="55" y="170" font-size="12" text-anchor="middle" fill="currentColor">开发环境</text>
      <text x="55" y="190" font-size="11" text-anchor="middle" fill="#059669">相同应用镜像</text>

      <rect x="120" y="150" width="100" height="55" rx="6" stroke="#059669" fill="#059669" fill-opacity=".06"></rect>
      <text x="170" y="170" font-size="12" text-anchor="middle" fill="currentColor">测试环境</text>
      <text x="170" y="190" font-size="11" text-anchor="middle" fill="#059669">相同应用镜像</text>

      <rect x="235" y="150" width="100" height="55" rx="6" stroke="#059669" fill="#059669" fill-opacity=".06"></rect>
      <text x="285" y="170" font-size="12" text-anchor="middle" fill="currentColor">生产环境</text>
      <text x="285" y="190" font-size="11" text-anchor="middle" fill="#059669">相同应用镜像</text>

    <text x="170" y="225" text-anchor="middle" font-size="10" fill="currentColor">Build once, deploy consistently</text>
  </svg><div class="d-caption">图2：使用统一镜像减少环境差异。仍需保证 CPU 架构、内核能力及外部配置兼容。</div></div>
```

## 三、Docker 的底层原理

### 3.1 虚拟机与容器有什么区别？

很多初学者认为 Docker 容器就是一种轻量级虚拟机。这种理解并不完全准确。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 275" width="100%">
    <text x="82" y="15" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">虚拟机架构</text>
    <text x="258" y="15" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">容器架构</text>

      <rect x="4" y="28" width="76" height="35" rx="3" fill="#2563eb" fill-opacity=".14" stroke="#2563eb"></rect>
      <text x="42" y="49" font-size="10" text-anchor="middle" fill="currentColor">应用 A</text>
      <rect x="4" y="67" width="76" height="30" rx="3" fill="#7c3aed" fill-opacity=".1" stroke="#7c3aed"></rect>
      <text x="42" y="86" font-size="10" text-anchor="middle" fill="currentColor">依赖库</text>
      <rect x="4" y="101" width="76" height="55" rx="3" fill="#d97706" fill-opacity=".12" stroke="#d97706"></rect>
      <text x="42" y="123" font-size="10" text-anchor="middle" fill="currentColor">Guest OS</text>
      <text x="42" y="140" font-size="10" text-anchor="middle" fill="currentColor">独立内核</text>
      <rect x="180" y="28" width="76" height="65" rx="3" fill="#2563eb" fill-opacity=".14" stroke="#2563eb"></rect>
      <text x="218" y="63" font-size="10" text-anchor="middle" fill="currentColor">应用 A</text>
      <rect x="180" y="97" width="76" height="59" rx="3" fill="#7c3aed" fill-opacity=".1" stroke="#7c3aed"></rect>
      <text x="218" y="130" font-size="10" text-anchor="middle" fill="currentColor">用户态依赖</text>

      <rect x="84" y="28" width="76" height="35" rx="3" fill="#2563eb" fill-opacity=".14" stroke="#2563eb"></rect>
      <text x="122" y="49" font-size="10" text-anchor="middle" fill="currentColor">应用 B</text>
      <rect x="84" y="67" width="76" height="30" rx="3" fill="#7c3aed" fill-opacity=".1" stroke="#7c3aed"></rect>
      <text x="122" y="86" font-size="10" text-anchor="middle" fill="currentColor">依赖库</text>
      <rect x="84" y="101" width="76" height="55" rx="3" fill="#d97706" fill-opacity=".12" stroke="#d97706"></rect>
      <text x="122" y="123" font-size="10" text-anchor="middle" fill="currentColor">Guest OS</text>
      <text x="122" y="140" font-size="10" text-anchor="middle" fill="currentColor">独立内核</text>
      <rect x="260" y="28" width="76" height="65" rx="3" fill="#2563eb" fill-opacity=".14" stroke="#2563eb"></rect>
      <text x="298" y="63" font-size="10" text-anchor="middle" fill="currentColor">应用 B</text>
      <rect x="260" y="97" width="76" height="59" rx="3" fill="#7c3aed" fill-opacity=".1" stroke="#7c3aed"></rect>
      <text x="298" y="130" font-size="10" text-anchor="middle" fill="currentColor">用户态依赖</text>

      <rect x="4" y="160" width="156" height="33" rx="4" stroke="#64748b" fill="#64748b" fill-opacity=".09"></rect>
      <text x="82" y="181" text-anchor="middle" font-size="11" fill="currentColor">Hypervisor</text>

      <rect x="180" y="160" width="156" height="33" rx="4" stroke="#059669" fill="#059669" fill-opacity=".09"></rect>
      <text x="258" y="181" text-anchor="middle" font-size="11" fill="currentColor">Container Runtime</text>

      <rect x="4" y="198" width="156" height="33" rx="4" stroke="#d97706" fill="#d97706" fill-opacity=".09"></rect>
      <text x="82" y="219" text-anchor="middle" font-size="11" fill="currentColor">宿主操作系统（如有）</text>

      <rect x="180" y="198" width="156" height="33" rx="4" stroke="#d97706" fill="#d97706" fill-opacity=".09"></rect>
      <text x="258" y="219" text-anchor="middle" font-size="11" fill="currentColor">共享 Linux 内核</text>

      <rect x="4" y="236" width="156" height="33" rx="4" stroke="#64748b" fill="#64748b" fill-opacity=".09"></rect>
      <text x="82" y="257" text-anchor="middle" font-size="11" fill="currentColor">物理硬件</text>

      <rect x="180" y="236" width="156" height="33" rx="4" stroke="#64748b" fill="#64748b" fill-opacity=".09"></rect>
      <text x="258" y="257" text-anchor="middle" font-size="11" fill="currentColor">物理硬件</text>

  </svg><div class="d-caption">图3：典型虚拟机与 Linux 容器的架构对比。</div></div>
```

| 对比维度 | 虚拟机 | Linux 容器 |
|---|---|---|
| 操作系统内核 | 通常拥有独立 Guest 内核 | 共享宿主 Linux 内核 |
| 隔离机制 | 硬件虚拟化等 | Namespace、Cgroups 等 |
| 启动速度 | 通常较慢 | 通常较快 |
| 资源开销 | 相对较大 | 相对较小 |
| 安全隔离 | 通常具有更强的隔离边界 | 需要额外安全加固 |
| 典型用途 | 独立系统环境 | 应用部署、微服务 |

在 Linux 上，一个容器本质上是一组受到隔离和资源约束的进程，而不是一台完整的虚拟计算机。

不过，在 Mac 上运行 Linux 容器时，Docker Desktop 通常仍然需要借助 Linux 虚拟机提供 Linux 内核。

### 3.2 Namespace：让进程看到不同的世界

Linux Namespace 用于隔离进程能够看到的系统资源。

```svg
<svg viewBox="0 0 340 190" width="100%">

      <rect x="5" y="5" width="155" height="130" rx="7" stroke="#2563eb" fill="#2563eb" fill-opacity=".04"></rect>
      <text x="82" y="25" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">容器 A</text>

        <rect x="15" y="35" width="135" height="19" rx="3" fill="#64748b" fill-opacity=".09"></rect>
        <text x="82" y="48" text-anchor="middle" font-size="10" fill="currentColor">PID 1：Python</text>

        <rect x="15" y="58" width="135" height="19" rx="3" fill="#64748b" fill-opacity=".09"></rect>
        <text x="82" y="71" text-anchor="middle" font-size="10" fill="currentColor">172.18.0.2</text>

        <rect x="15" y="81" width="135" height="19" rx="3" fill="#64748b" fill-opacity=".09"></rect>
        <text x="82" y="94" text-anchor="middle" font-size="10" fill="currentColor">独立文件系统视图</text>

        <rect x="15" y="104" width="135" height="19" rx="3" fill="#64748b" fill-opacity=".09"></rect>
        <text x="82" y="117" text-anchor="middle" font-size="10" fill="currentColor">独立进程视图</text>

      <rect x="180" y="5" width="155" height="130" rx="7" stroke="#2563eb" fill="#2563eb" fill-opacity=".04"></rect>
      <text x="257" y="25" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">容器 B</text>

        <rect x="190" y="35" width="135" height="19" rx="3" fill="#64748b" fill-opacity=".09"></rect>
        <text x="257" y="48" text-anchor="middle" font-size="10" fill="currentColor">PID 1：Python</text>

        <rect x="190" y="58" width="135" height="19" rx="3" fill="#64748b" fill-opacity=".09"></rect>
        <text x="257" y="71" text-anchor="middle" font-size="10" fill="currentColor">172.18.0.3</text>

        <rect x="190" y="81" width="135" height="19" rx="3" fill="#64748b" fill-opacity=".09"></rect>
        <text x="257" y="94" text-anchor="middle" font-size="10" fill="currentColor">独立文件系统视图</text>

        <rect x="190" y="104" width="135" height="19" rx="3" fill="#64748b" fill-opacity=".09"></rect>
        <text x="257" y="117" text-anchor="middle" font-size="10" fill="currentColor">独立进程视图</text>

    <path d="M82 135 V150 M257 135 V150" stroke="#94a3b8"></path>
    <rect x="5" y="150" width="330" height="35" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="170" y="172" font-size="12" text-anchor="middle" fill="currentColor">同一个 Linux Kernel</text>
  </svg>
```

| Namespace 类型 | 隔离对象 |
|---|---|
| PID | 进程编号和进程视图 |
| NET | 网络接口、路由、端口 |
| MNT | 文件系统挂载视图 |
| UTS | 主机名 |
| IPC | 进程间通信资源 |
| USER | 用户及用户 ID 映射 |

例如，两个容器内部都可能存在 PID 为 1 的进程，但在宿主机中，它们实际上是不同的进程。

Namespace 解决的是资源的可见性与隔离问题，但它本身并不能限制一个容器使用多少 CPU 或内存。

### 3.3 Cgroups：限制资源使用

Cgroups（Control Groups）用于对进程组进行资源管理、统计与限制。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">Agent 容器资源配置实验</div><div class="d-caption">假设服务器有 8 GB 内存、4 个逻辑 CPU</div><span class="d-label">容器内存上限</span><div class="d-seg" data-sid="c1"><button class="d-seg-btn" type="button" data-sid="c1" data-val="256">256 MB</button><button class="d-seg-btn sel" type="button" data-sid="c1" data-val="512">512 MB</button><button class="d-seg-btn" type="button" data-sid="c1" data-val="1024">1 GB</button><button class="d-seg-btn" type="button" data-sid="c1" data-val="2048">2 GB</button></div><span class="d-label">CPU 配额</span><div class="d-seg" data-sid="c2"><button class="d-seg-btn" type="button" data-sid="c2" data-val="0.5">0.5</button><button class="d-seg-btn sel" type="button" data-sid="c2" data-val="1">1</button><button class="d-seg-btn" type="button" data-sid="c2" data-val="2">2</button><button class="d-seg-btn" type="button" data-sid="c2" data-val="4">4</button></div><hr class="d-divider"/><div class="d-row" style=""><div class="d-caption">内存上限占服务器内存比例</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>6.25%</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:15px;border-radius:4px;"><div class="d-box d-bar" style="background:#2563eb;width:6.25%;height:15px;border-radius:4px;"></div></div><div class="d-row" style=""><div class="d-caption">CPU 配额占服务器 CPU 容量比例</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>25%</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:15px;border-radius:4px;"><div class="d-box d-bar" style="background:#0d9488;width:25%;height:15px;border-radius:4px;"></div></div><div class="d-box" style="background:var(--d-panel);border-radius:6px;padding:calc(var(--d-unit) * 3);"><span style="font-size:.86em;white-space:pre-wrap;word-break:break-word;display:block;font-family:"SF Mono",Menlo,Consolas,monospace;line-height:1.55;">docker run --memory=512m --cpus=1 agent:1.0.0</span><button class="d-btn d-btn-outline" type="button"  data-copy-text="docker run --memory=512m --cpus=1 agent:1.0.0"><span class="d-icon">⧉</span> 复制命令</button></div><div class="d-caption">资源上限并不等于预留资源。CPU 配额也不意味着独占指定数量的 CPU 核心。</div></div>
```

如果 Agent 因为处理大量文档而不断申请内存，超过容器内存限制时，可能触发 OOM，导致进程被终止。

因此，企业 Agent 的资源治理应该同时包含容器资源限制和应用层限制，例如最大并发数、文档大小限制、任务超时、Token 预算以及模型调用次数限制。

## 四、镜像与容器的关系

### 4.1 什么是 Image？什么是 Container？

可以用软件开发中类与实例的关系进行类比。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 220" width="100%">
    <rect x="100" y="5" width="140" height="40" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
    <text x="170" y="22" font-size="12" text-anchor="middle" font-weight="bold" fill="currentColor">Dockerfile</text>
    <text x="170" y="36" font-size="10" text-anchor="middle" fill="currentColor">构建说明</text>
    <path d="M170 45 V75" stroke="#64748b"></path>
    <text x="180" y="63" font-size="10" fill="currentColor">docker build</text>
    <rect x="100" y="75" width="140" height="45" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
    <text x="170" y="94" font-size="12" text-anchor="middle" font-weight="bold" fill="currentColor">Image</text>
    <text x="170" y="109" font-size="10" text-anchor="middle" fill="currentColor">agent:1.0.0</text>
    <path d="M170 120 V150 H55 V170 M170 150 V170 M170 150 H285 V170" stroke="#64748b" fill="none"></path>
    <text x="180" y="141" font-size="10" fill="currentColor">docker run</text>

      <rect x="5" y="170" width="100" height="43" rx="5" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
      <text x="55" y="188" font-size="11" text-anchor="middle" fill="currentColor">Container A</text>
      <text x="55" y="203" font-size="10" text-anchor="middle" fill="currentColor">独立运行实例</text>

      <rect x="120" y="170" width="100" height="43" rx="5" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
      <text x="170" y="188" font-size="11" text-anchor="middle" fill="currentColor">Container B</text>
      <text x="170" y="203" font-size="10" text-anchor="middle" fill="currentColor">独立运行实例</text>

      <rect x="235" y="170" width="100" height="43" rx="5" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
      <text x="285" y="188" font-size="11" text-anchor="middle" fill="currentColor">Container C</text>
      <text x="285" y="203" font-size="10" text-anchor="middle" fill="currentColor">独立运行实例</text>

  </svg><div class="d-caption">图4：Dockerfile、Image 与 Container 的关系。</div></div>
```

Dockerfile 是构建说明，Image 是构建后的应用镜像，Container 是基于镜像创建的运行实例。

一个镜像可以创建多个容器。例如，使用同一个 Agent 镜像启动 API Server、Worker 和定时任务进程，只需要指定不同的启动命令。

### 4.2 镜像为什么采用分层设计？

假设一个 Agent 镜像包含以下内容。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 250" width="100%">

      <rect x="15" y="5" width="310" height="39" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".09"></rect>
      <text x="170" y="20" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Container Writable Layer</text>
      <text x="170" y="35" text-anchor="middle" font-size="10" fill="currentColor">容器运行期间产生的修改</text>

      <rect x="19" y="52" width="302" height="39" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".09"></rect>
      <text x="170" y="67" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Agent 应用源码</text>
      <text x="170" y="82" text-anchor="middle" font-size="10" fill="currentColor">COPY app.py worker.py</text>

      <rect x="23" y="99" width="294" height="39" rx="5" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".09"></rect>
      <text x="170" y="114" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Python 依赖</text>
      <text x="170" y="129" text-anchor="middle" font-size="10" fill="currentColor">RUN pip install ...</text>

      <rect x="27" y="146" width="286" height="39" rx="5" stroke="#0891b2" fill="#0891b2" fill-opacity=".09"></rect>
      <text x="170" y="161" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Python Runtime</text>
      <text x="170" y="176" text-anchor="middle" font-size="10" fill="currentColor">Python 3.11</text>

      <rect x="31" y="193" width="278" height="39" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".09"></rect>
      <text x="170" y="208" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">基础用户态文件系统</text>
      <text x="170" y="223" text-anchor="middle" font-size="10" fill="currentColor">Debian slim</text>

  </svg><div class="d-caption">图5：镜像只读层与容器可写层的概念示意。</div></div>
```

分层设计有几个重要优势：不同镜像可以共享相同的基础层；构建时可以复用未变化的层；更新应用时不一定需要重新构建所有依赖。

Linux Docker 常见的存储实现会使用 OverlayFS 等机制，将不同层组合成容器看到的文件系统。

当容器修改来自只读层的文件时，存储驱动可能采用 Copy-on-Write 机制，将文件复制到可写层后再修改。

### 4.3 为什么 Dockerfile 的指令顺序很重要？

Docker 构建缓存模拟器
本次修改了什么？

- 只修改 Agent 源码

- 修改 requirements.txt

- 修改基础镜像

---

---

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">模拟构建耗时</div>
      <div class="d-title" style="font-size:1.55em"> 秒</div>
    </div><div class="d-grid-item">
      <div class="d-caption">复用缓存步骤</div>
      <div class="d-title" style="font-size:1.55em"> / 5</div>
    </div></div>
```

时间为教学模拟数据，并非真实 Docker 性能测试。

因此，通常应该先复制依赖清单并安装依赖，再复制经常变化的业务源码。这也是 Docker 官方构建优化指南推荐的做法。

## 五、Dockerfile 核心指令

| 指令 | 作用 |
|---|---|
| FROM | 指定基础镜像 |
| WORKDIR | 设置工作目录 |
| COPY | 将文件复制进镜像 |
| RUN | 构建镜像时执行命令 |
| ENV | 设置环境变量 |
| EXPOSE | 声明应用预期监听的端口 |
| USER | 指定运行用户 |
| CMD | 指定默认启动命令 |
| ENTRYPOINT | 指定容器入口程序 |
| HEALTHCHECK | 定义容器健康检查 |

这里最容易混淆的是 RUN 和 CMD。

```dockerfile
RUN pip install -r requirements.txt

CMD ["python", "worker.py"]
```

RUN 在构建镜像时执行，而 CMD 是容器启动时的默认命令。

另一个容易误解的地方是 EXPOSE。它并不会自动将容器端口开放给宿主机。端口发布通常需要使用 `docker run -p` 或 Compose 中的 `ports`。

## 六、企业 Agent 的容器化部署架构

今天继续使用之前课程中的异步 Agent 任务场景。

我们开发一个企业报告生成助手：用户提交报告生成任务，API 将任务保存到数据库，Worker 异步执行任务，用户可以查询任务状态与生成结果。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 320" width="100%">
    <rect x="105" y="5" width="130" height="35" rx="6" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
    <text x="170" y="27" font-size="12" text-anchor="middle" fill="currentColor">企业用户 / 客户端</text>
    <path d="M170 40 V68" stroke="#64748b"></path>
    <text x="180" y="56" font-size="10" fill="currentColor">localhost:8000</text>
    <rect x="5" y="68" width="330" height="245" rx="8" stroke="#94a3b8" stroke-dasharray="5 3" fill="#64748b" fill-opacity=".025"></rect>
    <text x="15" y="85" font-size="11" fill="currentColor">Docker Compose</text>

      <rect x="17" y="100" width="143" height="65" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="88" y="122" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">API Container</text>
      <text x="88" y="141" font-size="11" text-anchor="middle" fill="currentColor">FastAPI / HTTP</text>
      <text x="88" y="155" font-size="10" text-anchor="middle" fill="#2563eb">agent:1.0.0</text>

      <rect x="180" y="100" width="143" height="65" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="251" y="122" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Worker Container</text>
      <text x="251" y="141" font-size="11" text-anchor="middle" fill="currentColor">异步任务执行</text>
      <text x="251" y="155" font-size="10" text-anchor="middle" fill="#2563eb">agent:1.0.0</text>

    <path d="M88 165 V190 H170 M251 165 V190 H170 V210" stroke="#64748b" fill="none"></path>
    <rect x="80" y="210" width="180" height="44" rx="6" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
    <text x="170" y="228" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Named Volume</text>
    <text x="170" y="244" text-anchor="middle" font-size="11" fill="currentColor">SQLite /data/agent.db</text>
    <path d="M251 165 V270" stroke="#7c3aed" stroke-dasharray="4 3"></path>
    <rect x="180" y="270" width="143" height="30" rx="5" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".07"></rect>
    <text x="251" y="289" font-size="11" text-anchor="middle" fill="currentColor">Mock Model Adapter</text>
  </svg><div class="d-caption">图6：今日实践的单机部署架构。API 与 Worker 使用同一个镜像，但运行不同进程。</div></div>
```

Agent 负责生成报告内容，不负责管理宿主机、修改 Docker 配置、获取其他容器的密钥或者绕过审批。

今天为了降低学习成本，采用 SQLite 共享数据卷，而不是额外部署 PostgreSQL 和 RabbitMQ。它适合单机教学实验，不代表生产级分布式部署方案。

## 七、Docker Compose、网络与持久化

### 7.1 为什么需要 Docker Compose？

一个真实的企业 Agent 系统可能包含 API、Worker、数据库、缓存、消息系统和向量检索服务。

如果每个服务都通过手工输入 `docker run` 命令启动，配置会越来越难以维护。

Docker Compose 可以使用一个 YAML 文件描述多个服务、网络、数据卷和依赖关系。

常用命令如下：

| 命令 | 作用 |
|---|---|
| `docker compose config` | 解析并检查配置 |
| `docker compose build` | 构建镜像 |
| `docker compose up -d` | 后台启动服务 |
| `docker compose ps` | 查看服务状态 |
| `docker compose logs -f` | 查看实时日志 |
| `docker compose stop` | 停止服务 |
| `docker compose down` | 停止并移除相关容器和网络 |

### 7.2 容器之间如何通信？

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 205" width="100%">
    <rect x="100" y="5" width="140" height="35" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
    <text x="170" y="27" font-size="12" text-anchor="middle" fill="currentColor">宿主机 localhost</text>
    <path d="M170 40 V68" stroke="#64748b"></path>
    <text x="180" y="56" font-size="10" fill="currentColor">8000:8000</text>
    <rect x="5" y="68" width="330" height="130" rx="7" stroke="#059669" stroke-dasharray="4 3" fill="#059669" fill-opacity=".03"></rect>
    <text x="15" y="85" font-size="11" fill="#059669">Compose Network</text>

      <rect x="15" y="100" width="90" height="50" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
      <text x="60" y="120" font-size="11" text-anchor="middle" fill="currentColor">API</text>
      <text x="60" y="137" font-size="10" text-anchor="middle" fill="currentColor">api:8000</text>

      <rect x="125" y="100" width="90" height="50" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
      <text x="170" y="120" font-size="11" text-anchor="middle" fill="currentColor">Worker</text>
      <text x="170" y="137" font-size="10" text-anchor="middle" fill="currentColor">worker</text>

      <rect x="235" y="100" width="90" height="50" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
      <text x="280" y="120" font-size="11" text-anchor="middle" fill="currentColor">PostgreSQL</text>
      <text x="280" y="137" font-size="10" text-anchor="middle" fill="currentColor">db:5432</text>

    <path d="M60 150 V170 H280 V150 M170 150 V170" stroke="#64748b" fill="none"></path>
    <text x="170" y="188" font-size="10" text-anchor="middle" fill="currentColor">通过服务名称进行内部通信</text>
  </svg><div class="d-caption">图7：未来接入 PostgreSQL 时的 Compose 网络示意。</div></div>
```

在 API 容器中，`localhost` 通常指向 API 容器自身，而不是宿主机或者数据库容器。

因此，当 PostgreSQL 服务名称为 `db` 时，API 应使用类似 `db:5432` 的地址连接数据库。

数据库如果仅供内部服务使用，通常不需要将其端口发布到宿主机。

### 7.3 数据为什么不能只保存在容器中？

容器停止后，可写层通常仍然存在；但容器被删除并重新创建后，原容器可写层中的数据通常不会自动迁移。

容器数据持久化实验

- 使用独立 Named Volume

****
Agent API

条

删除容器并重新创建

重置实验

| 存储方式 | 典型用途 |
|---|---|
| 容器可写层 | 临时运行数据 |
| Named Volume | 数据库、持久化任务记录 |
| Bind Mount | 本地开发、配置文件挂载 |
| tmpfs | 不需要持久化的内存临时数据 |

Docker 官方 Compose 教程也明确区分了容器生命周期和 Named Volume 的生命周期。执行 `docker compose down -v` 会删除相关数据卷，因此不能将其当成普通重启命令使用。

## 八、最小可运行实践

### 8.1 实验环境

| 项目 | 版本或要求 |
|---|---|
| Python | 3.11+ |
| FastAPI | 0.128.2 |
| Uvicorn | 0.48.0 |
| Docker | 支持 Linux 容器的 Docker Engine 或 Desktop |
| Compose | V2 |
| 数据库 | SQLite |
| API Key | 不需要 |
| 模型 | Mock |

本次选用的 FastAPI 与 Uvicorn 版本来自当前实验环境的实际版本检查，并不声称它们是最新版本。

### 8.2 项目目录

```text
day74/
├── app.py
├── worker.py
├── storage.py
├── requirements.txt
├── Dockerfile
├── compose.yaml
└── .dockerignore
```

### 8.3 数据存储层

创建 `storage.py`：

```python
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(os.getenv(
    "DB_PATH", "./data/agent.db"
))

@contextmanager
def connect():
    DB_PATH.parent.mkdir(
        parents=True, exist_ok=True
    )

    db = sqlite3.connect(DB_PATH, timeout=10)
    db.row_factory = sqlite3.Row

    try:
        with db:
            yield db
    finally:
        db.close()

def init():
    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                prompt TEXT NOT NULL,
                status TEXT NOT NULL,
                result TEXT
            )
        """)
```

数据库路径通过环境变量配置。

在本地开发时可以使用 `./data/agent.db`，在容器中则使用 `/data/agent.db`。

### 8.4 API 服务

创建 `app.py`：

```python
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from storage import connect, init

@asynccontextmanager
async def lifespan(app):
    init()
    yield

app = FastAPI(lifespan=lifespan)

class TaskRequest(BaseModel):
    prompt: str = Field(
        min_length=1,
        max_length=2000
    )

@app.get("/health")
def health():
    with connect() as db:
        db.execute("SELECT 1 FROM tasks LIMIT 1")
    return {"status": "ok"}

@app.post("/tasks", status_code=202)
def create_task(body: TaskRequest):
    task_id = str(uuid.uuid4())

    with connect() as db:
        db.execute("""
            INSERT INTO tasks
            (id, prompt, status)
            VALUES (?, ?, 'PENDING')
        """, (task_id, body.prompt))

    return {
        "task_id": task_id,
        "status": "PENDING"
    }

@app.get("/tasks/{task_id}")
def get_task(task_id: str):
    with connect() as db:
        row = db.execute("""
            SELECT * FROM tasks WHERE id = ?
        """, (task_id,)).fetchone()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return dict(row)
```

API 不直接执行模型推理，而是创建任务并返回 HTTP 202，表示请求已被接受，任务将在后台处理。

### 8.5 Worker 服务

创建 `worker.py`：

```python
import time

from storage import connect, init

def mock_model(prompt):
    return f"Mock 报告生成完成：{prompt}"

def process_one():
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")

        task = db.execute("""
            SELECT id, prompt
            FROM tasks
            WHERE status = 'PENDING'
            ORDER BY rowid
            LIMIT 1
        """).fetchone()

        if task is None:
            return False

        result = mock_model(task["prompt"])

        db.execute("""
            UPDATE tasks
            SET status = 'SUCCEEDED',
                result = ?
            WHERE id = ?
        """, (result, task["id"]))

    print(
        f"Task completed: {task['id']}",
        flush=True
    )

    return True

if __name__ == "__main__":
    init()

    print("Worker started", flush=True)

    while True:
        if not process_one():
            time.sleep(1)
```

这里使用 `BEGIN IMMEDIATE` 获取 SQLite 写事务，避免多个 Worker 同时选中并更新同一条待处理记录。

**重要限制：**本实验中的 Mock 模型会立即返回结果。真实模型调用可能持续数秒甚至数分钟，不能简单地替换这个函数并继续长时间持有数据库写事务。生产实现需要独立的任务领取事务、租约、超时恢复和幂等机制。

### 8.6 Python 依赖

创建 `requirements.txt`：

```text
fastapi==0.128.2
uvicorn==0.48.0
```

这里仅固定直接依赖版本。生产环境还应通过 Lockfile 等方式固定间接依赖，以进一步提高构建的可重复性。

### 8.7 编写 Dockerfile

```dockerfile
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DB_PATH=/data/agent.db

WORKDIR /app

RUN groupadd --gid 10001 agent \
    && useradd --uid 10001 \
       --gid 10001 --no-create-home agent \
    && mkdir -p /data \
    && chown 10001:10001 /data

COPY requirements.txt .

RUN pip install --no-cache-dir \
    -r requirements.txt

COPY storage.py app.py worker.py ./

USER 10001:10001

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "app:app", \
     "--host", "0.0.0.0", "--port", "8000"]
```

这个 Dockerfile 有几个关键设计：

- 使用 slim 基础镜像减少不必要的系统组件。
- 先安装依赖，再复制业务代码，以提高构建缓存利用率。
- 使用非 root 用户运行 Agent。
- 使用 exec 形式的 CMD，便于应用接收容器停止信号。
- 将持久化数据目录与应用代码目录分开。

非 root 运行、减少不必要的软件包以及合理拆分服务，也是 Docker 官方构建实践中的重要建议。

注意，`python:3.11-slim` 是可变标签。生产发布时建议进一步固定镜像 Digest。

### 8.8 编写 Compose 配置

创建 `compose.yaml`：

```yaml
services:
  api:
    build: .
    image: agent-demo:1.0.0

    ports:
      - "127.0.0.1:8000:8000"

    environment:
      DB_PATH: /data/agent.db

    volumes:
      - agent-data:/data

    restart: unless-stopped
    mem_limit: 512m
    cpus: 1.0

    cap_drop:
      - ALL

    security_opt:
      - no-new-privileges:true

    healthcheck:
      test:
        - CMD
        - python
        - -c
        - >
          import urllib.request;
          urllib.request.urlopen(
          'http://127.0.0.1:8000/health',
          timeout=3)
      interval: 10s
      timeout: 5s
      retries: 5
      start_period: 10s

  worker:
    image: agent-demo:1.0.0

    command: ["python", "worker.py"]

    depends_on:
      api:
        condition: service_healthy

    environment:
      DB_PATH: /data/agent.db

    volumes:
      - agent-data:/data

    restart: unless-stopped
    mem_limit: 512m
    cpus: 1.0

    cap_drop:
      - ALL

    security_opt:
      - no-new-privileges:true

volumes:
  agent-data:
```

这里有三个值得理解的设计。

第一，API 和 Worker 使用相同镜像，但 Worker 通过 `command` 覆盖默认启动命令。

第二，两个容器共享同一个 Named Volume，因此能够访问同一个 SQLite 数据库。

第三，Worker 等待 API 的健康检查通过后再启动。

仅使用普通的 `depends_on` 并不意味着依赖服务已经具备处理请求的能力。Docker Compose 官方文档明确区分了服务启动和服务健康就绪。

### 8.9 排除不必要的构建文件

创建 `.dockerignore`：

```text
.git
.env
.env.*
.venv
__pycache__
*.pyc
*.db
*.db-*
data/
secrets/
```

这样可以减少构建上下文大小，也能降低本地数据库、环境配置和密钥被意外发送到镜像构建环境的风险。

## 九、启动与验收实验

### 9.1 检查 Docker 环境

```bash
docker version
docker compose version
docker compose config
```

如果使用 Mac，需要确保 Docker Desktop 或其他兼容的 Docker 运行环境已经启动。

### 9.2 构建并启动

```bash
docker compose up -d --build

docker compose ps

docker compose logs -f
```

预期能够看到两个服务：

```text
api       running (healthy)
worker    running
```

### 9.3 检查 API

```bash
curl http://localhost:8000/health
```

预期返回：

```json
{
  "status": "ok"
}
```

也可以在浏览器访问：

[http://localhost:8000/docs](http://localhost:8000/docs)

通过 FastAPI 自动生成的 Swagger UI 测试接口。

### 9.4 创建 Agent 任务

```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"prompt":"生成本月经营分析报告"}'
```

预期返回：

```json
{
  "task_id": "实际生成的UUID",
  "status": "PENDING"
}
```

将返回的任务 ID 替换到以下命令中：

```bash
curl http://localhost:8000/tasks/实际任务ID
```

Worker 处理完成后，预期得到：

```json
{
  "id": "实际生成的UUID",
  "prompt": "生成本月经营分析报告",
  "status": "SUCCEEDED",
  "result": "Mock 报告生成完成：生成本月经营分析报告"
}
```

### 9.5 理解整个运行过程

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 290" width="100%">

      <rect x="3" y="5" width="78" height="28" rx="4" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="42" y="23" font-size="11" text-anchor="middle" fill="currentColor">Client</text>
      <path d="M42 33 V280" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="88" y="5" width="78" height="28" rx="4" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="127" y="23" font-size="11" text-anchor="middle" fill="currentColor">API</text>
      <path d="M127 33 V280" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="173" y="5" width="78" height="28" rx="4" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="212" y="23" font-size="11" text-anchor="middle" fill="currentColor">SQLite</text>
      <path d="M212 33 V280" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="258" y="5" width="78" height="28" rx="4" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="297" y="23" font-size="11" text-anchor="middle" fill="currentColor">Worker</text>
      <path d="M297 33 V280" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <path d="M42 60 H127 l-5 -3 m5 3 l-5 3" stroke="#2563eb" fill="none"></path>
      <text x="84.5" y="54" text-anchor="middle" font-size="9" fill="currentColor">POST /tasks</text>

      <path d="M127 90 H212 l-5 -3 m5 3 l-5 3" stroke="#2563eb" fill="none"></path>
      <text x="169.5" y="84" text-anchor="middle" font-size="9" fill="currentColor">INSERT PENDING</text>

      <path d="M127 120 H42 l5 -3 m-5 3 l5 3" stroke="#059669" fill="none"></path>
      <text x="84.5" y="114" text-anchor="middle" font-size="9" fill="currentColor">202 + task_id</text>

      <path d="M297 150 H212 l5 -3 m-5 3 l5 3" stroke="#2563eb" fill="none"></path>
      <text x="254.5" y="144" text-anchor="middle" font-size="9" fill="currentColor">领取任务</text>

      <path d="M297 205 H212 l5 -3 m-5 3 l5 3" stroke="#059669" fill="none"></path>
      <text x="254.5" y="199" text-anchor="middle" font-size="9" fill="currentColor">保存结果</text>

      <path d="M42 235 H127 l-5 -3 m5 3 l-5 3" stroke="#2563eb" fill="none"></path>
      <text x="84.5" y="229" text-anchor="middle" font-size="9" fill="currentColor">GET /tasks/id</text>

      <path d="M127 265 H42 l5 -3 m-5 3 l5 3" stroke="#059669" fill="none"></path>
      <text x="84.5" y="259" text-anchor="middle" font-size="9" fill="currentColor">SUCCEEDED</text>

    <rect x="255" y="165" width="83" height="24" rx="4" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
    <text x="296" y="181" font-size="10" text-anchor="middle" fill="currentColor">Mock Model</text>
  </svg><div class="d-caption">图8：Agent 任务从提交到完成的时序图。</div></div>
```

### 9.6 验证数据持久化

先记录刚才创建的任务 ID，然后执行：

```bash
docker compose down

docker compose up -d
```

再次查询之前的任务。

如果仍然能够查询到任务结果，就说明数据的生命周期已经与容器的生命周期分离。

### 9.7 验证 Worker 故障恢复

```bash
docker compose stop worker
```

此时再次创建一个任务，预期任务会保持 PENDING。

然后执行：

```bash
docker compose start worker
```

等待几秒，再查询任务状态，预期任务会变为 SUCCEEDED。

### 9.8 验证运行权限

```bash
docker compose exec api id

docker compose exec worker id
```

预期 UID 为 10001，而不是 root 用户的 UID 0。

还可以查看容器的资源使用情况：

```bash
docker stats --no-stream
```

以上实验输出为根据配置与代码推导的预期结果，尚未完成实际容器运行验证。

## 十、企业 Agent 的密钥管理

真实 Agent 通常需要访问模型 API、企业数据库和内部业务系统，因此会使用大量敏感凭据。

不能将密钥直接写入 Dockerfile，例如：

```dockerfile

# 错误示范
ENV MODEL_API_KEY=your-secret-key
```

因为镜像可能被上传到 Registry、共享给其他团队或长期保留在构建系统中。

删除 Dockerfile 中的密钥，也不代表已经构建并发布的旧镜像不再包含它。

更合理的做法是使用运行时密钥注入。

```svg
<svg viewBox="0 0 340 180" width="100%">
    <rect x="100" y="5" width="140" height="35" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="170" y="26" font-size="12" text-anchor="middle" fill="currentColor">Secret Manager</text>
    <path d="M170 40 V65 H85 V85 M170 65 H255 V85" stroke="#64748b" fill="none"></path>

      <rect x="5" y="85" width="155" height="62" rx="6" stroke="#94a3b8" fill="#64748b" fill-opacity=".05"></rect>
      <text x="82" y="107" font-size="12" text-anchor="middle" fill="currentColor">API Container</text>
      <text x="82" y="129" font-size="11" text-anchor="middle" fill="currentColor">无模型密钥权限</text>

      <rect x="180" y="85" width="155" height="62" rx="6" stroke="#059669" fill="#64748b" fill-opacity=".05"></rect>
      <text x="257" y="107" font-size="12" text-anchor="middle" fill="currentColor">Worker Container</text>
      <text x="257" y="129" font-size="11" text-anchor="middle" fill="#059669">获得所需模型密钥</text>

    <text x="170" y="170" text-anchor="middle" font-size="11" fill="currentColor">按照服务职责分配最小必要权限</text>
  </svg>
```

Compose 支持通过 Secret 文件向指定服务提供敏感信息，应用可以从 `/run/secrets/` 下读取。

例如，未来接入真实模型时，可以为 Worker 增加如下配置：

```yaml
services:
  worker:
    secrets:
      - model_api_key

secrets:
  model_api_key:
    file: ./secrets/model_api_key.txt
```

Python 应用读取方式：

```python
from pathlib import Path

api_key = Path(
    "/run/secrets/model_api_key"
).read_text().strip()
```

本地 Compose Secret 文件并不等同于完整的企业密钥管理平台。仍需要保护宿主机上的原始密钥文件，并确保非 root 容器用户具有适当的读取权限。

## 十一、容器不等于安全沙箱

这是 Agent 开发中特别重要的认知。

传统应用通常执行开发者预先编写好的业务代码，而 Agent 可能根据模型输出调用工具、执行命令、处理外部文档，甚至运行动态生成的代码。

因此，Agent 容器面临的安全风险可能高于普通 API 服务。

| 风险 | 防护措施 |
|---|---|
| Agent 获取 root 权限 | 非 root 用户运行 |
| 容器资源耗尽 | CPU、内存和任务配额 |
| 修改应用文件 | 按需使用只读根文件系统 |
| 访问宿主机文件 | 限制 Bind Mount |
| 控制其他容器 | 禁止随意挂载 Docker Socket |
| 访问未授权网络 | 网络隔离与出站访问控制 |
| 读取其他租户数据 | 应用层租户隔离 |
| 执行不可信代码 | 独立执行沙箱及更强隔离 |

特别注意：

```text
/var/run/docker.sock
```

如果将 Docker Socket 随意挂载给 Agent，它可能获得非常高的宿主环境控制能力。

对于能够执行不可信代码的 Agent，应根据威胁模型进一步考虑 gVisor、Kata Containers、独立虚拟机或其他强化隔离方案，而不是仅依赖普通 Docker 容器。

## 十二、生产环境的部署演进

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">💻</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>阶段一：本地开发</strong></p><div class="d-caption">Python + SQLite + Mock Model</div><p class="d-p">验证业务逻辑与任务执行流程。</p></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">📦</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>阶段二：容器化部署</strong></p><div class="d-caption">Docker + Compose + Named Volume</div><p class="d-p">实现可重复构建、启动和环境配置。</p></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🖥️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>阶段三：企业单机或多服务部署</strong></p><div class="d-caption">PostgreSQL + Redis + Broker + Registry</div><p class="d-p">引入可靠任务系统、数据库备份和服务治理。</p></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🔗</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>阶段四：规模化部署</strong></p><div class="d-caption">Kubernetes 等容器编排平台</div><p class="d-p">根据实际规模引入自动调度、弹性伸缩、滚动发布和高可用。</p></div></div></div>
```

并不是所有企业 Agent 都需要 Kubernetes。对于规模较小、并发有限的内部系统，经过安全加固、备份和监控的单机 Compose 部署，也可能满足实际业务需求。

## 十三、今日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">课后实践清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0 / 7</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#059669;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：完成 Docker 镜像构建**

      <div class="d-caption">构建 agent-demo:1.0.0 镜像，记录镜像大小。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：完成 API 与 Worker 部署**

      <div class="d-caption">使用 Compose 启动两个服务，完成一次任务生成。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证数据持久化**

      <div class="d-caption">删除并重建容器，确认原有任务仍然存在。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证 Worker 恢复**

      <div class="d-caption">停止 Worker 后创建任务，再启动 Worker 并检查结果。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证最小权限**

      <div class="d-caption">检查容器 UID、资源限制以及端口发布范围。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：实现多阶段构建**

      <div class="d-caption">将依赖构建环境与最终运行环境分离，并比较镜像大小。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c7" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：设计企业部署架构**

      <div class="d-caption">将 SQLite 替换为 PostgreSQL，加入消息系统、模型网关与审计服务，绘制架构图。</div>
    </span></label></div>
```

### 作业验收标准

| 验收项目 | 通过条件 |
|---|---|
| 镜像构建 | Docker build 成功 |
| 配置检查 | Compose config 无错误 |
| API 服务 | `/health` 返回 HTTP 200 |
| 异步任务 | PENDING 最终变为 SUCCEEDED |
| 数据持久化 | 容器重建后任务记录仍存在 |
| 故障恢复 | Worker 恢复后处理积压任务 |
| 最小权限 | 容器以非 root 用户运行 |
| 密钥管理 | 镜像源码中不存在真实 API Key |
| 资源管理 | API 与 Worker 均设置资源上限 |

作业状态：待提交，尚未批改。

## 十四、课后自测

提交自测

## 十五、参考资料

本次于 **2026年12月16日** 检索 Docker 官方文档，重点核对了镜像构建、缓存优化、Compose 启动顺序、数据持久化和密钥管理。

| 官方资料 | 阅读重点 |
|---|---|
| [Docker Building Best Practices](https://docs.docker.com/build/building/best-practices/) | 镜像构建与非 root 用户 |
| [Optimize Cache Usage](https://docs.docker.com/build/cache/optimize/) | 镜像构建缓存 |
| [Docker Compose Quickstart](https://docs.docker.com/compose/gettingstarted/) | 多容器部署与数据卷 |
| [Compose Startup Order](https://docs.docker.com/compose/how-tos/startup-order/) | 服务依赖与健康检查 |
| [Compose Secrets](https://docs.docker.com/compose/how-tos/use-secrets/) | 密钥注入 |
| [Docker Compose CLI](https://docs.docker.com/reference/cli/docker/compose/) | Compose 命令 |

以上 Docker 文档均在本次检索中获得相关结果。FastAPI 与 Uvicorn 的具体接口未另外进行最新官方文档核验。
