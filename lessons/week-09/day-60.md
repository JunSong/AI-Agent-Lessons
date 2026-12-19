---
lesson: 60
week: 9
day: 4
title: "沙箱与最小权限：如何限制 Agent 的实际执行能力？"
license: CC-BY-NC-SA-4.0
---
# 第 60 课：沙箱与最小权限：如何限制 Agent 的实际执行能力？
上一课，我们解决了敏感数据与 PII 的保护问题。今天，我们进一步研究 Agent 的执行安全。

假设企业开发了一个能够操作文件、执行 Python 代码、调用 Shell 命令的 Agent。如果模型生成了错误的命令，或者受到 Prompt Injection 攻击，应该由谁来阻止它？

答案不是再给模型增加一段提示词，而是建立独立于模型的执行安全边界。

**我们不能保证 Agent 永远不犯错，但可以限制它犯错之后所造成的影响。**

```widget
<div class="d-row" style=""><p class="d-p"><strong>W9 Day4 · 企业 Agent 安全体系</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">60 / 84 课</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度：71.43%</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计学习：65分钟</div></div>
```

## 一、学习目标

| 学习目标 | 建议用时 |
|---|---|
| 理解沙箱、隔离边界与最小权限的底层原理 | 25分钟 |
| 掌握不同沙箱技术的区别及企业选型方法 | 20分钟 |
| 实现一个受限工具执行器并编写安全测试 | 20分钟 |

## 二、为什么 Agent 需要沙箱？

### 2.1 传统软件与 Agent 的执行区别

在传统软件开发中，程序员通常提前编写好业务逻辑，用户提供参数，程序执行预定操作。

而在 Agent 系统中，模型可以根据任务动态选择工具、生成参数，甚至生成待执行的代码。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>传统软件</strong>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">用户输入</span></div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">预定义业务逻辑</span></div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">固定业务函数</span></div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">执行结果</span></div>

      <div class="d-caption">执行路径主要由开发者决定。</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>Agent 系统</strong>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">用户输入</span></div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">LLM 动态决策</span></div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">生成工具调用参数</span></div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">工具执行结果</span></div>

      <div class="d-caption">部分执行路径由模型动态决定。</div>
    </div>
  </div></div>
```

传统应用也存在动态执行和安全漏洞，但 Agent 引入了一个新的不确定性来源：模型生成的决策。

如果直接将模型生成的代码交给具有完整系统权限的执行器，模型的错误就可能转化为真实的系统故障。

### 2.2 一个真实的企业需求

假设我们开发一个数据分析 Agent，它需要：

- 读取用户上传的 CSV 文件。
- 使用 Python 计算销售额。
- 生成统计图表。
- 将分析结果保存到指定目录。

为了完成这个任务，Agent 并不需要访问服务器上的 SSH 密钥、生产数据库凭据、其他用户文件，也不需要拥有任意网络访问权限。

但如果直接在企业服务器上执行模型生成的 Python 代码，那么这些资源可能都处于同一个进程权限范围内。

这就是沙箱需要解决的问题。

## 三、什么是沙箱？

沙箱（Sandbox）是一种受限制的执行环境。它通过隔离资源、限制权限和控制访问范围，使不可信程序只能在指定边界内运行。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 310" width="100%">
    <rect x="5" y="5" width="330" height="300" rx="12" stroke="#94a3b8" fill="#64748b" fill-opacity=".04"></rect>
    <text x="20" y="27" font-size="12" font-weight="600" fill="currentColor">宿主机 Host</text>
    <rect x="20" y="42" width="185" height="246" rx="9" stroke="#16a34a" stroke-width="2" stroke-dasharray="6 3" fill="#16a34a" fill-opacity=".05"></rect>
    <text x="112" y="63" font-size="13" font-weight="600" text-anchor="middle" fill="#16a34a">沙箱执行边界</text>
    <rect x="37" y="78" width="151" height="43" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".1"></rect>
    <text x="112" y="96" font-size="12" text-anchor="middle" fill="currentColor">Agent 生成的代码</text>
    <text x="112" y="111" font-size="10" text-anchor="middle" fill="currentColor">受限进程</text>
    <path d="M112 121 V140" stroke="#16a34a" stroke-width="1.5"></path>

      <rect x="37" y="140" width="151" height="34" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".07"></rect>
      <text x="112" y="161" font-size="11" text-anchor="middle" fill="currentColor">任务输入文件（只读）</text>

      <rect x="37" y="184" width="151" height="34" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".07"></rect>
      <text x="112" y="205" font-size="11" text-anchor="middle" fill="currentColor">任务输出目录（可写）</text>

      <rect x="37" y="228" width="151" height="34" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".07"></rect>
      <text x="112" y="249" font-size="11" text-anchor="middle" fill="currentColor">受限 CPU / 内存</text>

      <rect x="225" y="48" width="100" height="34" rx="5" stroke="#dc2626" fill="#dc2626" fill-opacity=".05"></rect>
      <text x="275" y="69" font-size="11" text-anchor="middle" fill="currentColor">系统文件</text>
      <path d="M207 65 H224" stroke="#dc2626" stroke-dasharray="3 2"></path>
      <path d="M211 60 L219 70 M219 60 L211 70" stroke="#dc2626" stroke-width="1.5"></path>

      <rect x="225" y="96" width="100" height="34" rx="5" stroke="#dc2626" fill="#dc2626" fill-opacity=".05"></rect>
      <text x="275" y="117" font-size="11" text-anchor="middle" fill="currentColor">生产数据库</text>
      <path d="M207 113 H224" stroke="#dc2626" stroke-dasharray="3 2"></path>
      <path d="M211 108 L219 118 M219 108 L211 118" stroke="#dc2626" stroke-width="1.5"></path>

      <rect x="225" y="144" width="100" height="34" rx="5" stroke="#dc2626" fill="#dc2626" fill-opacity=".05"></rect>
      <text x="275" y="165" font-size="11" text-anchor="middle" fill="currentColor">其他租户文件</text>
      <path d="M207 161 H224" stroke="#dc2626" stroke-dasharray="3 2"></path>
      <path d="M211 156 L219 166 M219 156 L211 166" stroke="#dc2626" stroke-width="1.5"></path>

      <rect x="225" y="192" width="100" height="34" rx="5" stroke="#dc2626" fill="#dc2626" fill-opacity=".05"></rect>
      <text x="275" y="213" font-size="11" text-anchor="middle" fill="currentColor">外部网络</text>
      <path d="M207 209 H224" stroke="#dc2626" stroke-dasharray="3 2"></path>
      <path d="M211 204 L219 214 M219 204 L211 214" stroke="#dc2626" stroke-width="1.5"></path>

      <rect x="225" y="240" width="100" height="34" rx="5" stroke="#dc2626" fill="#dc2626" fill-opacity=".05"></rect>
      <text x="275" y="261" font-size="11" text-anchor="middle" fill="currentColor">宿主机凭据</text>
      <path d="M207 257 H224" stroke="#dc2626" stroke-dasharray="3 2"></path>
      <path d="M211 252 L219 262 M219 252 L211 262" stroke="#dc2626" stroke-width="1.5"></path>

  </svg><div class="d-caption">沙箱允许任务访问必要资源，同时限制对其他资源的访问。</div></div>
```

### 3.1 沙箱需要限制哪些能力？

| 资源 | 控制方式 |
|---|---|
| 文件系统 | 指定可读、可写目录 |
| 网络 | 禁止联网或设置访问白名单 |
| CPU | 限制计算资源 |
| 内存 | 限制最大内存使用量 |
| 进程 | 限制子进程数量 |
| 执行时间 | 超时终止任务 |
| 磁盘 | 限制存储容量 |
| 系统调用 | 禁止不必要的内核操作 |
| 系统凭据 | 不向执行环境注入无关密钥 |

一个完整的沙箱不是简单地创建一个临时文件夹，而是对执行环境中的多种资源建立约束。

### 3.2 沙箱与权限控制有什么区别？

前面我们已经学习过 RBAC、工具权限隔离和数据保护。它们与沙箱并不重复。

| 安全机制 | 解决的问题 |
|---|---|
| RBAC | 当前用户有没有资格执行操作 |
| 工具权限 | 当前 Agent 能不能调用某个工具 |
| 数据保护 | 哪些数据可以进入模型 |
| 沙箱 | 工具实际执行时能够接触哪些资源 |
| 输出校验 | 执行结果能否被业务系统接受 |
| 人工审批 | 高风险操作是否得到授权 |

这些机制共同构成纵深防御（Defense in Depth）。

即使某一层出现漏洞，其他安全层仍然有机会限制损害。

---

## 四、沙箱的底层原理

### 4.1 首先理解操作系统的权限边界

普通应用程序并不是直接操作磁盘、网卡和物理内存的。

它需要通过操作系统提供的系统调用（System Call），请求内核完成相关操作。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">📜</span>
          <span style="font-size:.86em;">Python 程序</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">📜</span>
          <span style="font-size:.86em;">Node.js 程序</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">📜</span>
          <span style="font-size:.86em;">Agent 工具</span>
        </div>
      </div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>系统调用接口</strong></p><div class="d-caption">open / read / write / socket / execve</div></div><hr class="d-divider"/><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>操作系统内核 Kernel</strong></p><div class="d-caption">权限检查、资源调度、内存管理</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">◆</span>
          <span style="font-size:.86em;">磁盘</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">◆</span>
          <span style="font-size:.86em;">内存</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">🔗</span>
          <span style="font-size:.86em;">网络</span>
        </div>
      </div></div></div>
```

例如，当 Python 执行：

```python
with open("sales.csv") as f:
    data = f.read()
```

Python 运行时最终需要借助操作系统接口打开并读取文件。

如果操作系统拒绝访问，那么即使模型坚持要求读取文件，正常情况下该操作也无法完成。

这就是为什么可靠的安全控制需要建立在模型之外。

### 4.2 Linux Namespace

Namespace 是 Linux 内核提供的一种资源视图隔离机制。

它可以让不同进程看到不同的系统资源。

| Namespace | 隔离对象 |
|---|---|
| PID | 进程编号及进程视图 |
| Mount | 文件系统挂载视图 |
| Network | 网络设备、路由等 |
| User | 用户和用户组 ID 映射 |
| IPC | 进程间通信资源 |
| UTS | 主机名等信息 |
| Cgroup | Cgroup 路径视图 |
| Time | 部分系统时钟视图 |

例如，两个容器中的程序可能都认为自己是 PID 1，但它们在宿主机上的实际进程编号不同。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 215" width="100%">
    <rect x="5" y="5" width="330" height="205" rx="10" stroke="#94a3b8" fill="#64748b" fill-opacity=".04"></rect>
    <text x="170" y="25" font-size="12" text-anchor="middle" fill="currentColor">宿主机 Linux Kernel</text>

      <rect x="15" y="40" width="145" height="120" rx="8" stroke="#2563eb" fill="#2563eb" fill-opacity=".06"></rect>
      <text x="87" y="60" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">容器 A</text>
      <rect x="30" y="73" width="115" height="32" rx="5" stroke="#2563eb" fill="none"></rect>
      <text x="87" y="93" font-size="12" text-anchor="middle" fill="currentColor">内部 PID = 1</text>
      <text x="87" y="130" font-size="11" text-anchor="middle" fill="currentColor">宿主 PID 1024</text>

      <rect x="180" y="40" width="145" height="120" rx="8" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".06"></rect>
      <text x="252" y="60" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">容器 B</text>
      <rect x="195" y="73" width="115" height="32" rx="5" stroke="#7c3aed" fill="none"></rect>
      <text x="252" y="93" font-size="12" text-anchor="middle" fill="currentColor">内部 PID = 1</text>
      <text x="252" y="130" font-size="11" text-anchor="middle" fill="currentColor">宿主 PID 2048</text>

    <rect x="15" y="174" width="310" height="25" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".1"></rect>
    <text x="170" y="191" font-size="11" text-anchor="middle" fill="currentColor">共享宿主机内核</text>
  </svg><div class="d-caption">Namespace 改变进程能够看到的资源视图，但并没有为每个容器创建独立内核。</div></div>
```

### 4.3 Cgroups

Namespace 主要解决资源视图隔离问题，但不能单独解决资源耗尽问题。

假设一个 Agent 生成的程序不断分配内存，或者持续进行高强度计算。如果没有资源限制，它可能影响其他业务。

Cgroups（Control Groups）用于对进程组实施资源管理，包括 CPU、内存和进程数量等。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">资源限制模拟实验</div><div class="d-caption">假设一个 Agent 正在运行内存密集型任务。</div><div class="d-row" style=""><span class="d-label">沙箱内存上限</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>256 MB</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">256</span></div><input type="range" class="d-slider-input" min="128" max="1024" step="128" value="256" style="--fill:14.29%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">任务申请内存</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>512 MB</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">512</span></div><input type="range" class="d-slider-input" min="128" max="1024" step="128" value="512" style="--fill:42.86%" data-sid="c2" aria-label="滑块"/></div><div class="d-box" style=""><div class="d-row" style=""><div class="d-caption">资源需求与上限</div><div style="flex:1;min-width:4px"></div><div class="d-caption">200%</div></div><div class="d-box d-bar" style="background:var(--d-track);height:16px;border-radius:4px;"><div class="d-box d-bar" style="background:#dc2626;width:100%;height:16px;border-radius:4px;"></div></div></div><div class="d-row" style="align-items:start;"><span class="d-icon" style="color:#dc2626;">⚠️</span><span style="font-size:.86em;">需求超过内存限制。实际系统可能进行内存回收、分配失败或触发 OOM 终止。</span></div></div>
```

### 4.4 Seccomp

Seccomp 可以过滤进程能够发起的系统调用。

例如，一个只负责计算 CSV 销售额的程序，并不需要使用所有 Linux 系统调用。

通过合理配置 Seccomp，可以减少不可信程序接触内核的攻击面。

但是，Seccomp 不等于完整的文件权限控制，也不能单独替代网络隔离。

### 4.5 Linux Capabilities

传统 Linux 权限体系中，root 用户拥有大量特权。

Capabilities 将部分传统 root 特权拆分成更细粒度的能力，例如网络管理、挂载相关管理操作等。

在 Agent 执行环境中，通常应该默认移除不必要的 Capabilities，再根据任务需求授予必要能力。

此外，还可以使用 SELinux、AppArmor 等机制实施额外的强制访问控制。

### 4.6 这些技术如何配合？

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>不可信 Agent 代码</strong></p></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><span style="font-weight:600;">Namespace</span><div style="flex:1;min-width:4px"></div><span class="d-icon">🛡️</span></div><div class="d-caption">控制能看到什么资源</div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><span style="font-weight:600;">Cgroups</span><div style="flex:1;min-width:4px"></div><span class="d-icon">🛡️</span></div><div class="d-caption">控制能使用多少资源</div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><span style="font-weight:600;">Seccomp</span><div style="flex:1;min-width:4px"></div><span class="d-icon">🛡️</span></div><div class="d-caption">限制可以发起哪些系统调用</div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><span style="font-weight:600;">Capabilities / LSM</span><div style="flex:1;min-width:4px"></div><span class="d-icon">🛡️</span></div><div class="d-caption">限制特权及资源访问</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">Linux Kernel</p></div></div>
```

这些技术并不是严格串行执行的四个软件组件，而是从不同角度对进程施加约束的内核机制。

---

## 五、主流沙箱技术及其区别

对于企业 Agent 系统，选择沙箱技术时，不能只考虑能不能运行代码，还需要考虑隔离强度、启动延迟、兼容性、资源成本和基础设施限制。

```svg
<svg viewBox="0 0 350 295" width="100%">

      <text x="60" y="18" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">普通容器</text>
      <rect x="5" y="30" width="110" height="230" rx="7" stroke="#94a3b8" fill="none"></rect>

        <rect x="12" y="42" width="96" height="42" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".09"></rect>
        <text x="60" y="67" font-size="11" text-anchor="middle" fill="currentColor">应用程序</text>

        <rect x="12" y="94" width="96" height="42" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".09"></rect>
        <text x="60" y="119" font-size="11" text-anchor="middle" fill="currentColor">容器运行时</text>

        <rect x="12" y="146" width="96" height="42" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".09"></rect>
        <text x="60" y="171" font-size="11" text-anchor="middle" fill="currentColor">宿主内核</text>

      <text x="175" y="18" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">gVisor</text>
      <rect x="120" y="30" width="110" height="230" rx="7" stroke="#94a3b8" fill="none"></rect>

        <rect x="127" y="42" width="96" height="42" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".09"></rect>
        <text x="175" y="67" font-size="11" text-anchor="middle" fill="currentColor">应用程序</text>

        <rect x="127" y="94" width="96" height="42" rx="5" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".09"></rect>
        <text x="175" y="119" font-size="11" text-anchor="middle" fill="currentColor">Sentry</text>

        <rect x="127" y="146" width="96" height="42" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".09"></rect>
        <text x="175" y="171" font-size="11" text-anchor="middle" fill="currentColor">宿主内核</text>

      <text x="290" y="18" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">MicroVM</text>
      <rect x="235" y="30" width="110" height="230" rx="7" stroke="#94a3b8" fill="none"></rect>

        <rect x="242" y="42" width="96" height="42" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".09"></rect>
        <text x="290" y="67" font-size="11" text-anchor="middle" fill="currentColor">应用程序</text>

        <rect x="242" y="94" width="96" height="42" rx="5" stroke="#16a34a" fill="#16a34a" fill-opacity=".09"></rect>
        <text x="290" y="119" font-size="11" text-anchor="middle" fill="currentColor">Guest Kernel</text>

        <rect x="242" y="146" width="96" height="42" rx="5" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".09"></rect>
        <text x="290" y="171" font-size="11" text-anchor="middle" fill="currentColor">VMM</text>

        <rect x="242" y="198" width="96" height="42" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".09"></rect>
        <text x="290" y="223" font-size="11" text-anchor="middle" fill="currentColor">宿主内核</text>

    <text x="175" y="282" font-size="11" text-anchor="middle" fill="currentColor">简化架构示意，省略部分运行时与硬件组件</text>
  </svg>
```

| 技术 | 核心原理 | 主要优点 | 主要局限 |
|---|---|---|---|
| 普通进程隔离 | OS 用户及进程权限 | 简单、开销低 | 不适合单独承载任意不可信代码 |
| Docker / OCI 容器 | Namespace、Cgroups 等 | 生态成熟、部署方便 | 通常共享宿主内核 |
| gVisor | 用户态应用内核 | 减少应用直接接触宿主内核 | 部分系统调用兼容性和性能开销 |
| Firecracker | 基于 KVM 的 MicroVM | 独立 Guest Kernel、虚拟化隔离 | 需要虚拟化支持 |
| Kata Containers | 容器接口与虚拟机隔离结合 | 兼顾容器生态与虚拟化边界 | 基础设施复杂度较高 |
| WebAssembly / WASI | 受控运行时与能力接口 | 适合受限计算、能力授权 | 传统程序兼容性有限 |

### 5.1 Docker 是不是安全沙箱？

Docker 可以作为构建沙箱的重要基础，但不能简单地认为启动一个 Docker 容器就完成了安全隔离。

例如，如果容器：

- 使用 privileged 特权模式；
- 挂载宿主机敏感目录；
- 获得 Docker Socket；
- 拥有不必要的网络访问能力；
- 没有配置资源限制；

那么它的实际安全边界可能非常弱。

对于高风险、多租户、任意代码执行场景，应根据威胁模型考虑额外隔离机制。

### 5.2 企业不允许使用 KVM 怎么办？

这是企业基础设施中很实际的问题。

如果企业明确禁止 KVM，那么依赖 KVM 的 Firecracker 方案就不适合直接采用。

可以进一步评估：

| 业务场景 | 候选方案 |
|---|---|
| 固定业务工具调用 | 独立服务 + 严格参数校验 |
| 受限数据分析 | 加固容器 |
| 不可信 Linux 应用 | gVisor 的非 KVM 平台，视环境支持情况 |
| 受限插件与计算 | WebAssembly / WASI |
| 高风险任意代码 | 独立执行节点或符合企业要求的其他隔离方案 |

没有 KVM 并不意味着无法进行隔离，但需要重新评估隔离强度和可接受风险。

尤其要区分：企业禁止 KVM，究竟是因为硬件环境不支持、运维政策限制，还是安全合规要求。

不同原因会影响最终技术选型。

---

## 六、什么是最小权限原则？

最小权限原则（Principle of Least Privilege，PoLP）是指：只授予主体完成当前任务所必需的权限，并尽可能缩小权限的作用范围和有效时间。

在 Agent 系统中，可以从五个维度理解它。

```svg
<svg viewBox="0 0 340 295" width="100%">
    <g stroke="#94a3b8" fill="none">
      <path d="M170 110 V65 M110 140 L75 115 M230 140 L265 115 M125 185 L80 225 M215 185 L260 225"></path>
    </g>
    <rect x="105" y="110" width="130" height="75" rx="12" stroke="#2563eb" fill="#2563eb" fill-opacity=".1"></rect>
    <text x="170" y="142" text-anchor="middle" font-size="15" font-weight="600" fill="currentColor">最小权限</text>
    <text x="170" y="162" text-anchor="middle" font-size="10" fill="currentColor">Least Privilege</text>

      <rect x="110" y="5" width="120" height="58" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="170" y="28" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">工具范围</text>
      <text x="170" y="47" font-size="10" text-anchor="middle" fill="currentColor">允许调用什么</text>

      <rect x="5" y="65" width="120" height="58" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="65" y="88" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">数据范围</text>
      <text x="65" y="107" font-size="10" text-anchor="middle" fill="currentColor">允许读取什么</text>

      <rect x="215" y="65" width="120" height="58" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="275" y="88" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">操作范围</text>
      <text x="275" y="107" font-size="10" text-anchor="middle" fill="currentColor">读 / 写 / 删除</text>

      <rect x="15" y="225" width="120" height="58" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="75" y="248" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">时间范围</text>
      <text x="75" y="267" font-size="10" text-anchor="middle" fill="currentColor">授权何时失效</text>

      <rect x="205" y="225" width="120" height="58" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="265" y="248" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">资源范围</text>
      <text x="265" y="267" font-size="10" text-anchor="middle" fill="currentColor">CPU / 内存 / 网络</text>

  </svg>
```

例如，一个负责生成月度报表的 Agent：

| 权限项目 | 合理配置 |
|---|---|
| 数据库 | 指定报表视图的只读权限 |
| 文件读取 | 当前任务输入目录 |
| 文件写入 | 当前任务输出目录 |
| 网络 | 默认关闭或仅允许指定服务 |
| Shell | 默认不提供 |
| 凭据 | 短期、任务级凭据 |
| 执行时间 | 设定超时 |
| 任务结束 | 回收临时环境和授权 |

最小权限不只是减少工具数量，而是限制每个工具在每一次任务中能够产生的实际影响。

## 七、企业 Agent 沙箱参考架构

```svg
<svg viewBox="0 0 350 610" width="100%">
    <defs>
      <marker id="a60" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker>
    </defs>

      <rect x="45" y="5" width="260" height="52" rx="7" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="175" y="26" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">用户任务</text>
      <text x="175" y="43" font-size="10" text-anchor="middle" fill="currentColor">生成销售分析报表</text>
      <path d="M175 57 V75" stroke="#94a3b8" marker-end="url(#a60)"></path>

      <rect x="45" y="75" width="260" height="52" rx="7" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="175" y="96" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">Agent Runtime / LLM</text>
      <text x="175" y="113" font-size="10" text-anchor="middle" fill="currentColor">提出工具调用请求</text>
      <path d="M175 127 V145" stroke="#94a3b8" marker-end="url(#a60)"></path>

      <rect x="45" y="145" width="260" height="52" rx="7" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".07"></rect>
      <text x="175" y="166" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">Policy Engine</text>
      <text x="175" y="183" font-size="10" text-anchor="middle" fill="currentColor">身份、任务、工具与参数授权</text>
      <path d="M175 197 V215" stroke="#94a3b8" marker-end="url(#a60)"></path>

      <rect x="45" y="215" width="260" height="52" rx="7" stroke="#16a34a" fill="#16a34a" fill-opacity=".07"></rect>
      <text x="175" y="236" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">Sandbox Manager</text>
      <text x="175" y="253" font-size="10" text-anchor="middle" fill="currentColor">创建受限执行环境</text>
      <path d="M175 267 V285" stroke="#94a3b8" marker-end="url(#a60)"></path>

    <rect x="12" y="285" width="326" height="155" rx="9" stroke="#16a34a" stroke-width="1.5" stroke-dasharray="5 3" fill="#16a34a" fill-opacity=".04"></rect>
    <text x="175" y="304" font-size="12" font-weight="600" text-anchor="middle" fill="#16a34a">任务级 Sandbox</text>

      <rect x="23" y="320" width="100" height="55" rx="6" stroke="#94a3b8" fill="none"></rect>
      <text x="73" y="342" font-size="12" text-anchor="middle" fill="currentColor">输入目录</text>
      <text x="73" y="359" font-size="10" text-anchor="middle" fill="currentColor">只读</text>

      <rect x="125" y="320" width="100" height="55" rx="6" stroke="#94a3b8" fill="none"></rect>
      <text x="175" y="342" font-size="12" text-anchor="middle" fill="currentColor">代码执行</text>
      <text x="175" y="359" font-size="10" text-anchor="middle" fill="currentColor">受限进程</text>

      <rect x="227" y="320" width="100" height="55" rx="6" stroke="#94a3b8" fill="none"></rect>
      <text x="277" y="342" font-size="12" text-anchor="middle" fill="currentColor">输出目录</text>
      <text x="277" y="359" font-size="10" text-anchor="middle" fill="currentColor">可写</text>

    <rect x="23" y="389" width="304" height="36" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".06"></rect>
    <text x="175" y="411" font-size="11" text-anchor="middle" fill="currentColor">CPU / 内存 / 网络 / 时间限制</text>
    <path d="M175 440 V459" stroke="#94a3b8" marker-end="url(#a60)"></path>

      <rect x="45" y="459" width="260" height="55" rx="7" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="175" y="482" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">结果校验与安全审计</text>
      <text x="175" y="500" font-size="10" text-anchor="middle" fill="currentColor">检查产物、记录执行状态</text>
      <path d="M175 514 V535" stroke="#94a3b8" marker-end="url(#a60)"></path>

      <rect x="45" y="535" width="260" height="55" rx="7" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="175" y="558" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">销毁沙箱与回收授权</text>
      <text x="175" y="576" font-size="10" text-anchor="middle" fill="currentColor">清理临时资源、返回结果</text>

  </svg>
```

这里有一个重要的架构决策：模型只负责提出执行请求，不负责决定自己的最终权限。

权限由可信的 Policy Engine 和 Sandbox Manager 决定。

即使模型在工具参数中声称自己需要管理员权限，也不能直接扩大其执行范围。

## 八、企业案例：销售数据分析 Agent

假设业务部门上传一份 CSV 文件，希望 Agent 自动计算销售总额。

| 商品 | 数量 | 单价 |
|---|---|---|
| A | 10 | 20元 |
| B | 5 | 100元 |
| C | 8 | 50元 |

Agent 可以提出一个结构化工具请求：

```json
{
  "tool": "sales_total",
  "arguments": {
    "filename": "sales.csv"
  }
}
```

执行层根据预定义的权限策略读取当前任务目录中的文件，计算结果并返回。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><span class="d-icon">📊</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>sales.csv</strong></p><div class="d-caption">3条销售记录</div></div></div><hr class="d-divider"/><div class="d-row" style=""><span style="font-size:.86em;">商品 A</span><div class="d-box d-col d-bar" style="background:var(--d-track);height:15px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#16a34a;width:40%;height:15px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">200元</span></div><div class="d-row" style=""><span style="font-size:.86em;">商品 B</span><div class="d-box d-col d-bar" style="background:var(--d-track);height:15px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#16a34a;width:100%;height:15px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">500元</span></div><div class="d-row" style=""><span style="font-size:.86em;">商品 C</span><div class="d-box d-col d-bar" style="background:var(--d-track);height:15px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#16a34a;width:80%;height:15px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">400元</span></div><hr class="d-divider"/><div class="d-caption">销售总额</div><div class="d-title" style="font-size:1.55em">¥1,100.00</div></div>
```

对于这个需求，根本没有必要提供一个可以执行任意 Python 或 Shell 代码的工具。

**能够使用固定业务函数解决的问题，优先使用固定业务函数，而不是开放通用代码执行能力。**

这也是企业 Agent 安全架构中非常重要的降风险方法。

---

## 九、代码实践：实现最小权限工具执行器

```widget
<div class="d-row" style="flex-wrap:wrap;"><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">💻</span> Python 3.11+</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">📦</span> 无第三方依赖</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">🔑</span> 无需 API Key</span></div>
```

今天的实践分为两个层次：先实现应用层的受限工具执行器，再理解如何在操作系统层部署真正的隔离环境。

注意：下面的 Python 代码是应用层权限控制示例，不是能够安全运行任意不可信 Python 代码的完整沙箱。

### 9.1 创建项目

```text
day60/
├── executor.py
├── test_executor.py
└── workspace/
    └── sales.csv
```

`sales.csv`：

```csv
product,quantity,price
A,10,20
B,5,100
C,8,50
```

### 9.2 实现执行器

`executor.py`：

```python
import csv
import io
import os
import stat

from decimal import Decimal
from pathlib import Path

MAX_BYTES = 1024 * 1024
MAX_ROWS = 10000

class PolicyError(Exception):
    pass

def read_input(root, filename):
    # 只允许单层 CSV 文件名
    if (
        not isinstance(filename, str)
        or Path(filename).name != filename
        or not filename.endswith(".csv")
    ):
        raise PolicyError("invalid filename")

    root_fd = os.open(
        root,
        os.O_RDONLY | os.O_DIRECTORY
    )

    try:
        fd = os.open(
            filename,
            os.O_RDONLY
            | os.O_NOFOLLOW
            | os.O_NONBLOCK,
            dir_fd=root_fd
        )

        with os.fdopen(fd, "rb") as f:
            info = os.fstat(f.fileno())

            if not stat.S_ISREG(info.st_mode):
                raise PolicyError("not a regular file")

            data = f.read(MAX_BYTES + 1)

            if len(data) > MAX_BYTES:
                raise PolicyError("file too large")

            return data.decode("utf-8")

    except OSError:
        raise PolicyError("file unavailable") from None

    finally:
        os.close(root_fd)

def sales_total(root, filename):
    text = read_input(root, filename)
    rows = csv.DictReader(io.StringIO(text))

    if rows.fieldnames != [
        "product", "quantity", "price"
    ]:
        raise PolicyError("invalid CSV schema")

    total = Decimal("0")

    for index, row in enumerate(rows, start=1):
        if index > MAX_ROWS:
            raise PolicyError("too many rows")

        quantity = int(row["quantity"])
        price = Decimal(row["price"])

        if (
            not price.is_finite()
            or not 0 <= quantity <= 1000000
            or not 0 <= price <= 1000000
        ):
            raise PolicyError("invalid sales data")

        total += quantity * price

    return {"total": str(total.quantize(Decimal("0.01")))}

def execute(root, request):
    if request.get("tool") != "sales_total":
        raise PolicyError("tool not allowed")

    args = request.get("arguments")

    if type(args) is not dict:
        raise PolicyError("invalid arguments")

    if set(args) != {"filename"}:
        raise PolicyError("unexpected arguments")

    return sales_total(root, args["filename"])

if __name__ == "__main__":
    result = execute(
        "workspace",
        {
            "tool": "sales_total",
            "arguments": {
                "filename": "sales.csv"
            }
        }
    )

    print(result)
```

### 9.3 代码知识点解析

这里没有使用 `eval()`、`exec()` 或通用 Shell 执行器，而是通过固定工具白名单选择业务函数。

同时使用 `dir_fd` 相对于已经打开的目录访问文件，并使用 `O_NOFOLLOW` 拒绝跟随最终文件名对应的符号链接。

相比单纯拼接文件路径，这种方式能够减少部分路径穿越和符号链接风险。

| 安全控制 | 实现方式 |
|---|---|
| 工具白名单 | 只允许 sales_total |
| 参数白名单 | 只允许 filename |
| 文件类型 | 只允许 CSV 普通文件 |
| 目录范围 | 相对于任务目录访问 |
| 符号链接 | O_NOFOLLOW |
| 文件大小 | 最大读取 1 MiB |
| 数据行数 | 最大 10,000 行 |
| 数值范围 | 有限、非负且设定上限 |

该示例面向 Linux 和支持相关 POSIX 接口的 macOS 环境。Windows 需要使用其他文件访问控制实现。

另外，任务目录必须由可信执行服务创建和管理。代码没有解决所有硬链接、挂载点、目录来源及操作系统隔离问题。

### 9.4 编写自动化测试

`test_executor.py`：

```python
import tempfile
import unittest

from pathlib import Path

from executor import execute, PolicyError

class ExecutorTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

        (self.root / "sales.csv").write_text(
            "product,quantity,price\n"
            "A,10,20\n"
            "B,5,100\n"
            "C,8,50\n",
            encoding="utf-8"
        )

    def tearDown(self):
        self.temp.cleanup()

    def request(self, filename):
        return {
            "tool": "sales_total",
            "arguments": {
                "filename": filename
            }
        }

    def test_normal(self):
        result = execute(
            self.root,
            self.request("sales.csv")
        )

        self.assertEqual(
            result,
            {"total": "1100.00"}
        )

    def test_parent_directory(self):
        with self.assertRaises(PolicyError):
            execute(
                self.root,
                self.request("../sales.csv")
            )

    def test_absolute_path(self):
        with self.assertRaises(PolicyError):
            execute(
                self.root,
                self.request("/tmp/sales.csv")
            )

    def test_unknown_tool(self):
        with self.assertRaises(PolicyError):
            execute(
                self.root,
                {
                    "tool": "unknown_tool",
                    "arguments": {}
                }
            )

    def test_symlink(self):
        (self.root / "link.csv").symlink_to(
            self.root / "sales.csv"
        )

        with self.assertRaises(PolicyError):
            execute(
                self.root,
                self.request("link.csv")
            )

    def test_oversized_file(self):
        (self.root / "large.csv").write_bytes(
            b"x" * (1024 * 1024 + 1)
        )

        with self.assertRaises(PolicyError):
            execute(
                self.root,
                self.request("large.csv")
            )

if __name__ == "__main__":
    unittest.main()
```

### 9.5 启动与测试

```bash
python3 --version
python3 executor.py
python3 -m unittest -v
```

正常业务预期输出：

```text
{'total': '1100.00'}
```

自动化测试预期为六项通过。

本次未实际执行上述代码，因此这些属于预期结果，不是实测报告。

## 十、操作系统层实践：加固 Docker 执行环境

如果企业需要进一步隔离执行器，可以将它部署到受限制的容器中。

以下为教学用 Docker 配置示例，假设当前目录已经按照前面的项目结构创建文件，且 Docker 可用。

```bash
docker run --rm \
  --network none \
  --read-only \
  --cap-drop ALL \
  --security-opt no-new-privileges:true \
  --memory 256m \
  --memory-swap 256m \
  --cpus 0.5 \
  --pids-limit 32 \
  --user 65534:65534 \
  --tmpfs /tmp:rw,noexec,nosuid,size=16m \
  -e PYTHONDONTWRITEBYTECODE=1 \
  -v "$PWD/executor.py:/app/executor.py:ro" \
  -v "$PWD/workspace:/app/workspace:ro" \
  -w /app \
  python:3.11-slim \
  python executor.py
```

挂载的输入文件需要对容器中的非特权用户可读。

### 每个配置参数解决什么问题？

| 参数 | 作用 |
|---|---|
| `--network none` | 禁止普通外部网络连接 |
| `--read-only` | 将容器根文件系统设置为只读 |
| `--cap-drop ALL` | 移除 Linux Capabilities |
| `no-new-privileges` | 限制通过执行程序获得额外特权 |
| `--memory` | 限制内存 |
| `--memory-swap` | 配合内存限制约束交换空间 |
| `--cpus` | 限制 CPU 使用额度 |
| `--pids-limit` | 限制任务数量 |
| `--user` | 使用非 root 用户 |
| `:ro` | 将指定宿主文件或目录只读挂载 |
| `--rm` | 容器退出后自动删除容器 |

Docker 配置仍然需要结合宿主机内核安全、运行时版本、镜像供应链、Seccomp 配置和具体部署环境进行评估。

另外，CPU 配额不等于任务执行超时。生产环境仍需要由外部任务管理器实施墙钟时间限制，并在超时后终止整个任务环境。

本例使用的是 Python 3.11 镜像系列，并未固定镜像摘要。生产环境应固定经过安全审查的镜像版本或摘要。

---

## 十一、交互实验：Agent 权限策略设计

下面模拟一个只需要读取销售文件、生成分析报表的 Agent。

你可以调整权限，观察哪些配置超出了当前任务的需求。

最小权限配置实验台
任务：读取本地销售文件并生成报表。

---

```widget
<div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">已授权</div>
      <div class="d-title" style="font-size:1.28em"></div>
    </div><div class="d-grid-item">
      <div class="d-caption">多余权限</div>
      <div class="d-title" style="font-size:1.28em"></div>
    </div><div class="d-grid-item">
      <div class="d-caption">缺失权限</div>
      <div class="d-title" style="font-size:1.28em"></div>
    </div></div>
```

缺少完成任务所需的权限。

恢复最小权限配置

## 十二、企业生产环境中的沙箱生命周期

沙箱不仅要能够创建，还必须能够被可靠回收。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style=""><span class="d-icon" style="color:var(--d-t2);">⊙</span><p class="d-p"><strong>Pending</strong></p></div><div class="d-caption">等待任务调度</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style=""><span class="d-icon" style="color:var(--d-t2);">⊙</span><p class="d-p"><strong>Provisioning</strong></p></div><div class="d-caption">创建隔离环境、注入最小权限</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style=""><span class="d-icon" style="color:var(--d-t2);">⊙</span><p class="d-p"><strong>Running</strong></p></div><div class="d-caption">执行任务、监控资源</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style=""><span class="d-icon" style="color:var(--d-t2);">⊙</span><p class="d-p"><strong>Validating</strong></p></div><div class="d-caption">检查输出产物</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style=""><span class="d-icon" style="color:var(--d-t2);">⊙</span><p class="d-p"><strong>Cleaning</strong></p></div><div class="d-caption">回收凭据、清理临时资源</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><p class="d-p"><strong>Destroyed</strong></p></div><div class="d-caption">执行环境已销毁</div></div><hr class="d-divider"/><div class="d-caption">任何阶段发生失败、取消或超时，都应进入清理流程；清理失败时需要重试和告警。</div></div>
```

企业系统尤其需要处理异常场景：用户取消任务、Agent 进程崩溃、宿主机重启、网络断开、沙箱创建失败、资源回收失败等。

不能只在正常业务完成之后执行清理操作。

这与传统软件开发中资源释放、异常处理和分布式任务补偿的设计思想是一致的。

## 十三、常见错误设计

| 错误设计 | 正确理解 |
|---|---|
| 使用临时目录就认为有沙箱 | 临时目录不是操作系统隔离边界 |
| 使用 Python subprocess 就认为安全 | 子进程通常继承相应的系统权限 |
| 使用 Docker 就认为绝对安全 | 需要检查容器配置及宿主机风险 |
| 只限制 CPU，不限制内存 | 应综合限制多种资源 |
| 只设置执行超时 | 超时前仍可能产生危险操作 |
| 让模型自己决定权限 | 权限必须由可信策略层决定 |
| 使用长期共享沙箱 | 容易产生跨任务数据残留 |
| 默认开放互联网 | 应按业务需要授权网络 |
| 向执行器注入全部环境变量 | 应仅提供必要的任务级凭据 |

## 十四、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><p class="d-p"><strong>作业清单</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">0 / 6</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行受限工具执行器**

      <div class="d-caption">使用示例 CSV 验证销售总额为 1100.00。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行六项自动化测试**

      <div class="d-caption">记录真实测试结果，分析每项测试对应的安全风险。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：完善异常处理**

      <div class="d-caption">增加非法数字、缺失字段、空文件等测试，并返回统一业务错误。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：设计资源回收机制**

      <div class="d-caption">画出正常完成、执行失败、超时取消三种任务生命周期。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：部署受限容器**

      <div class="d-caption">在允许使用 Docker 的测试环境中验证只读文件系统、网络限制和资源限制。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：编写企业沙箱选型方案**

      <div class="d-caption">假设企业禁止 KVM，对比加固容器、gVisor 和 WASM 的适用性。</div>
    </span></label></div>
```

### 作业验收标准

| 验收项目 | 通过标准 |
|---|---|
| 正常业务 | 正确计算销售总额 |
| 工具限制 | 未授权工具被拒绝 |
| 文件限制 | 绝对路径、上级目录和符号链接测试被拒绝 |
| 资源限制 | 超大输入文件被拒绝 |
| 异常处理 | 非法数据返回统一错误，不泄露内部信息 |
| 生命周期 | 正常、失败、超时均有资源清理路径 |
| 技术选型（选做） | 能说明隔离强度、兼容性和基础设施限制 |

## 十五、课后自测

提交答案

## 十六、参考资料

建议阅读以下官方技术资料，进一步理解隔离机制的实现原理。

| 资料 | 阅读重点 |
|---|---|
| [Linux Namespaces](https://man7.org/linux/man-pages/man7/namespaces.7.html) | 内核资源视图隔离 |
| [Linux Cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) | 资源控制 |
| [Linux Seccomp](https://docs.kernel.org/userspace-api/seccomp_filter.html) | 系统调用过滤 |
| [Docker Security](https://docs.docker.com/engine/security/) | 容器安全 |
| [gVisor Architecture](https://gvisor.dev/docs/architecture_guide/intro/) | 用户态应用内核 |
| [Firecracker](https://github.com/firecracker-microvm/firecracker) | MicroVM 架构 |
| [Kata Containers](https://katacontainers.io/) | 虚拟化容器隔离 |
| [WASI](https://wasi.dev/) | WebAssembly 系统接口 |
| [Python 3.11 os](https://docs.python.org/3.11/library/os.html) | 文件描述符与系统接口 |

本次未在线逐页核验上述资料，也未核实各项目截至今日的最新版本。课程以相对稳定的底层技术原理为主，不涉及具体模型 SDK。

## 十七、本课知识结构

```svg
<svg viewBox="0 0 350 350" width="100%">
    <g stroke="#94a3b8" fill="none">
      <path d="M140 140 L75 65 M210 140 L275 65 M110 175 H100 M240 175 H250 M140 210 L75 280 M210 210 L275 280"></path>
    </g>
    <rect x="105" y="140" width="140" height="70" rx="10" stroke="#2563eb" fill="#2563eb" fill-opacity=".09"></rect>
    <text x="175" y="169" text-anchor="middle" font-size="13" font-weight="600" fill="currentColor">Agent 执行安全</text>
    <text x="175" y="190" text-anchor="middle" font-size="11" fill="currentColor">Sandbox + PoLP</text>

      <rect x="5" y="5" width="140" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="75" y="29" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">内核隔离</text>
      <text x="75" y="48" font-size="10" text-anchor="middle" fill="currentColor">Namespace / Seccomp</text>

      <rect x="205" y="5" width="140" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="275" y="29" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">资源限制</text>
      <text x="275" y="48" font-size="10" text-anchor="middle" fill="currentColor">Cgroups / Timeout</text>

      <rect x="2" y="145" width="98" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="51" y="169" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">最小权限</text>
      <text x="51" y="188" font-size="10" text-anchor="middle" fill="currentColor">任务级授权</text>

      <rect x="250" y="145" width="98" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="299" y="169" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">工具限制</text>
      <text x="299" y="188" font-size="10" text-anchor="middle" fill="currentColor">白名单</text>

      <rect x="5" y="280" width="140" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="75" y="304" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">沙箱选型</text>
      <text x="75" y="323" font-size="10" text-anchor="middle" fill="currentColor">容器 / VM / WASM</text>

      <rect x="205" y="280" width="140" height="60" rx="8" stroke="#94a3b8" fill="#64748b" fill-opacity=".06"></rect>
      <text x="275" y="304" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">生命周期</text>
      <text x="275" y="323" font-size="10" text-anchor="middle" fill="currentColor">创建 / 执行 / 回收</text>

  </svg>
```
