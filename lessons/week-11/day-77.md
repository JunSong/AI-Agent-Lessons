---
lesson: 77
week: 11
day: 7
title: "实战：部署企业级 Agent 服务"
duration: "75分钟"
license: CC-BY-NC-SA-4.0
---
# 第 77 课：实战：部署企业级 Agent 服务
今天是第11周的最后一节课。我们将把前面学习的 Agent 架构分层、任务队列、数据库、Docker、CI/CD、监控与告警整合起来。

前面的课程主要解决的是如何开发 Agent，今天要解决的是如何交付 Agent。

**从能够在开发者电脑上运行，到能够在企业环境中持续、稳定、安全地运行，中间究竟还需要做什么？**

## 一、学习目标

| 学习目标 | 时间 |
|---|---|
| 理解企业 Agent 的完整部署架构与任务生命周期 | 20分钟 |
| 实现具有持久化、异步执行和权限边界的 Agent 服务 | 35分钟 |
| 掌握容器部署、上线验收、故障恢复与版本回滚 | 20分钟 |

**课程推送进度**

77 / 84

W1

W2

W3

W4

W5

W6

W7

W8

W9

W10

W11

W12

正文推送进度91.67%，不代表作业完成率。

## 二、为什么 Agent 部署比普通 Web 服务复杂？

假设我们开发了一个企业运营 Agent，用户可以提出以下需求：

> 帮我查询今天的订单情况，分析异常订单，并生成一份运营报告。

传统 API 和 Agent API 在执行方式上存在明显差异。

| 对比维度 | 传统 API | Agent API |
|---|---|---|
| 执行路径 | 通常预先确定 | 可能动态决定 |
| 执行时间 | 通常较短 | 可能持续数分钟 |
| 外部依赖 | 数据库、业务服务 | 额外依赖模型、工具、知识库 |
| 输出结果 | 相对确定 | 存在概率性 |
| 失败恢复 | 请求重试 | 可能需要任务级恢复 |
| 资源消耗 | 相对容易预测 | 受推理轮次、Token 等影响 |
| 安全边界 | 固定业务逻辑 | 需要约束模型提出的操作 |
| 测试方式 | 功能测试 | 功能测试与行为评测 |

如果直接把 Agent 放进一个普通 HTTP 请求处理函数中，让客户端一直等待任务完成，随着业务规模扩大，就容易出现连接超时、重复执行、任务丢失和资源耗尽等问题。

因此，企业 Agent 通常需要将**任务接收与任务执行解耦**。

## 三、企业 Agent 整体部署架构

图1：企业 Agent 参考部署架构。今天实现其中的最小可运行子集。

### 3.1 各组件为什么存在？

| 组件 | 主要职责 |
|---|---|
| API Gateway | 统一鉴权、限流和入口治理 |
| Agent API | 接收任务、查询结果 |
| Task Queue | 缓冲任务、协调异步执行 |
| Worker | 实际运行 Agent |
| Database | 持久化任务、状态与结果 |
| Model Gateway | 模型路由、用量统计、额度控制 |
| Tool Executor | 校验并执行授权工具 |
| Observability | 发现故障、定位原因 |
| CI/CD | 自动测试、构建与发布 |

这里的核心设计原则是：**模型负责提出决策，程序负责执行规则，基础设施负责保障可靠性。**

不能因为模型能够自主规划，就把认证、权限、计费、任务持久化等确定性职责也交给模型。

## 四、任务生命周期

### 4.1 为什么需要任务状态机？

假设用户提交一个耗时30秒的任务。如果服务器立即返回任务 ID，用户就可以通过任务 ID 查询执行状态，而不必一直保持原来的 HTTP 连接。

图2：本课使用的简化任务状态机。

实际生产系统还可能包含 `CANCELLED`、`WAITING_APPROVAL`、`RETRYING` 和 `EXPIRED` 等状态。

### 4.2 同步执行与异步执行

**同步模式**

---

**异步模式**

图3：异步任务使 HTTP 请求生命周期与 Agent 执行生命周期分离。

需要注意的是，Python 的 `async/await` 和任务队列不是同一个概念。

`async/await` 主要解决进程内的异步等待与并发问题；持久化任务队列则主要解决任务调度、执行解耦和进程故障后的恢复问题。

仅仅使用 `asyncio.create_task()`，并不能保证服务器重启后任务仍然存在。

## 五、企业案例：订单运营分析 Agent

今天开发一个简化版企业订单运营助手。

它支持查询订单、生成运营报告，并对未经授权的退款请求进行拦截。

| 能力 | 是否允许 |
|---|---|
| 查询订单统计 | 允许 |
| 生成运营分析报告 | 允许 |
| 查询任务执行状态 | 允许 |
| 自动执行退款 | 禁止 |
| 修改订单金额 | 禁止 |
| 执行任意 SQL | 禁止 |
| 自行提升权限 | 禁止 |

为了集中学习部署原理，本课使用 SQLite 同时承担任务存储和简化任务队列的职责，使用 Mock 模型模拟工具决策。

这样可以避免在学习阶段同时引入 Redis、Celery、PostgreSQL、Kubernetes 和多个模型 SDK。

但这不意味着 SQLite 适合所有企业生产环境。

## 六、最小可运行项目

### 6.1 项目目录

**enterprise-agent/**

store.py
数据库与任务队列

agent.py
模型适配器与工具权限

api.py
FastAPI 接口

worker.py
任务执行进程

test_agent.py
回归测试

requirements.txt
Python 依赖

Dockerfile
镜像构建

compose.yaml
容器编排

环境要求：

| 组件 | 版本或要求 |
|---|---|
| Python | 3.11+ |
| FastAPI | 0.128.2 |
| Uvicorn | 0.48.0 |
| SQLite | Python 标准库内置 |
| Docker Compose | 支持 Compose V2 |
| 模型 API Key | 不需要 |

FastAPI 和 Uvicorn 的版本来自本次实际检测到的运行环境，并非最新版本声明，也尚未完成本项目的依赖兼容性测试。

### 6.2 数据库与持久化任务队列

创建 `store.py`：

```python
import os
import sqlite3
import time
import uuid
from contextlib import contextmanager

DB = os.getenv("DB_PATH", "agent.db")

@contextmanager
def connection():
    conn = sqlite3.connect(DB, timeout=10)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except BaseException:
        conn.rollback()
        raise
    finally:
        conn.close()

def init():
    with connection() as conn:
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                query TEXT NOT NULL,
                status TEXT NOT NULL,
                result TEXT,
                attempts INTEGER NOT NULL DEFAULT 0,
                updated_at REAL NOT NULL
            )
        """)

def submit(query):
    task_id = uuid.uuid4().hex
    with connection() as conn:
        conn.execute("""
            INSERT INTO tasks
            (id, query, status, updated_at)
            VALUES (?, ?, 'QUEUED', ?)
        """, (task_id, query, time.time()))
    return task_id

def get(task_id):
    with connection() as conn:
        row = conn.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        ).fetchone()
        return dict(row) if row else None

def claim():
    with connection() as conn:
        conn.execute("BEGIN IMMEDIATE")

        row = conn.execute("""
            SELECT * FROM tasks
            WHERE status = 'QUEUED'
            ORDER BY updated_at
            LIMIT 1
        """).fetchone()

        if row is None:
            return None

        conn.execute("""
            UPDATE tasks
            SET status = 'RUNNING',
                attempts = attempts + 1,
                updated_at = ?
            WHERE id = ?
        """, (time.time(), row["id"]))

        return dict(row)

def finish(task_id, status, result):
    if status not in {
        "SUCCEEDED", "FAILED", "BLOCKED"
    }:
        raise ValueError("Invalid terminal status")

    with connection() as conn:
        cursor = conn.execute("""
            UPDATE tasks
            SET status = ?, result = ?,
                updated_at = ?
            WHERE id = ? AND status = 'RUNNING'
        """, (
            status, result,
            time.time(), task_id
        ))

        if cursor.rowcount != 1:
            raise RuntimeError("Invalid transition")

def recover():
    # 仅适用于本课单 Worker、
    # 确认旧 Worker 已退出的场景。
    with connection() as conn:
        conn.execute("""
            UPDATE tasks
            SET status = CASE
                WHEN attempts >= 3 THEN 'FAILED'
                ELSE 'QUEUED'
            END,
            result = CASE
                WHEN attempts >= 3
                THEN 'Recovery limit reached'
                ELSE NULL
            END,
            updated_at = ?
            WHERE status = 'RUNNING'
        """, (time.time(),))
```

### 6.3 为什么领取任务必须使用事务？

假设有两个 Worker 同时查询任务队列。

如果查询和更新之间没有原子性保障，就可能出现以下情况：

图4：非原子任务领取可能导致重复执行。

本例使用 `BEGIN IMMEDIATE` 在查询待执行任务之前开启写事务，避免两个领取者同时完成相同任务的领取操作。

不过，任务领取的原子性并不等于整个业务执行过程具备 Exactly-once（恰好一次）语义。

例如，Worker 完成了外部操作，但还没来得及保存任务结果就崩溃，任务恢复后仍可能重复执行。因此，真实的退款、转账等写操作必须有独立的业务幂等机制。

### 6.4 模型适配器与工具执行层

创建 `agent.py`：

```python
import json

class MockModel:
    def plan(self, query):
        if "退款" in query:
            return "refund_order"

        if "订单" in query:
            return "query_orders"

        return "unsupported"

def query_orders():
    # 模拟企业业务系统的只读接口
    return {
        "total": 120,
        "completed": 110,
        "abnormal": 10
    }

TOOLS = {
    "query_orders": query_orders
}

def run(query, model=None):
    model = model or MockModel()
    action = model.plan(query)

    # 权限由执行层控制，而不是模型。
    if action not in TOOLS:
        return (
            "BLOCKED",
            "Action not authorized"
        )

    data = TOOLS[action]()

    return (
        "SUCCEEDED",
        json.dumps(data, ensure_ascii=False)
    )
```

这里采用的是可替换的模型适配器设计。将来接入真实 LLM，只需要实现符合 `plan(query)` 接口的模型类，并继续保留独立的工具权限校验。

本课没有调用真实模型 API，也没有使用会频繁变化的模型 SDK。

MockModel 只是模拟模型决策的测试替身，不是真正具备推理能力的 LLM。

### 6.5 API 服务

创建 `api.py`：

```python
import os
import secrets

from contextlib import asynccontextmanager
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

import store

@asynccontextmanager
async def lifespan(app):
    store.init()
    yield

app = FastAPI(lifespan=lifespan)

class TaskRequest(BaseModel):
    query: str = Field(
        min_length=1,
        max_length=1000
    )

def authorize(key):
    expected = os.environ.get("AGENT_API_KEY")

    if not expected:
        raise HTTPException(
            503, "API key not configured"
        )

    if not secrets.compare_digest(
        (key or "").encode(),
        expected.encode()
    ):
        raise HTTPException(401, "Unauthorized")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/ready")
def ready():
    with store.connection() as conn:
        conn.execute(
            "SELECT 1 FROM tasks LIMIT 1"
        )
    return {"status": "ready"}

@app.post("/tasks", status_code=202)
def create_task(
    request: TaskRequest,
    x_api_key: str = Header(default="")
):
    authorize(x_api_key)
    task_id = store.submit(request.query)

    return {
        "task_id": task_id,
        "status": "QUEUED"
    }

@app.get("/tasks/{task_id}")
def task_status(
    task_id: str,
    x_api_key: str = Header(default="")
):
    authorize(x_api_key)
    task = store.get(task_id)

    if task is None:
        raise HTTPException(404, "Task not found")

    return task

@app.get("/metrics")
def metrics(
    x_api_key: str = Header(default="")
):
    authorize(x_api_key)

    with store.connection() as conn:
        rows = conn.execute("""
            SELECT status, COUNT(*) AS total
            FROM tasks GROUP BY status
        """).fetchall()

    return {
        "tasks_by_status": {
            row["status"]: row["total"]
            for row in rows
        }
    }
```

注意：这里的 `/metrics` 是用于教学的 JSON 状态统计接口，并不是上一课学习的 Prometheus 指标格式。选做作业会要求将其升级为标准 Prometheus 指标接口。

API Key 也只是单租户教学认证方案，不能替代企业身份认证、RBAC 和租户级数据隔离。

### 6.6 Worker 执行进程

创建 `worker.py`：

```python
import json
import time

import agent
import store

def process_one():
    task = store.claim()

    if task is None:
        return False

    started = time.perf_counter()

    try:
        status, result = agent.run(
            task["query"]
        )
    except Exception:
        status = "FAILED"
        result = "Internal execution error"

    store.finish(
        task["id"], status, result
    )

    print(json.dumps({
        "event": "task_finished",
        "task_id": task["id"],
        "status": status,
        "duration_ms": round(
            (time.perf_counter() - started)
            * 1000
        )
    }), flush=True)

    return True

def main():
    store.init()
    store.recover()

    while True:
        if not process_one():
            time.sleep(0.5)

if __name__ == "__main__":
    main()
```

Worker 与 API 是两个独立进程，它们通过 SQLite 数据库交换任务。

这样即使 API 进程重新启动，已持久化的任务也不会因为 API 进程退出而自动消失。

## 七、本地启动与测试

创建 `requirements.txt`：

```text
fastapi==0.128.2
uvicorn==0.48.0
```

安装依赖：

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

终端一，启动 API：

```bash
export AGENT_API_KEY=local-demo-key

uvicorn api:app \
  --host 127.0.0.1 \
  --port 8000
```

终端二，启动 Worker：

```bash
source .venv/bin/activate
python worker.py
```

终端三，提交任务：

```bash
curl -X POST http://127.0.0.1:8000/tasks \
  -H "Content-Type: application/json" \
  -H "X-API-Key: local-demo-key" \
  -d '{"query":"查询今日订单情况"}'
```

预期返回 HTTP 202：

```json
{
  "task_id": "实际生成的任务ID",
  "status": "QUEUED"
}
```

查询任务状态：

```bash
curl \
  -H "X-API-Key: local-demo-key" \
  http://127.0.0.1:8000/tasks/实际任务ID
```

等待 Worker 执行完成后，预期任务状态变为 `SUCCEEDED`。

### 7.1 模拟任务执行过程

Agent 异步任务模拟器
交互式教学模拟，不连接真实业务系统。

- 查询今日订单情况

- 给客户执行退款

- 修改数据库配置

---

重置

## 八、自动化测试

创建 `test_agent.py`：

```python
import os
import tempfile
import unittest

import agent
import store
import worker

class AgentTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old_db = store.DB

        store.DB = os.path.join(
            self.tmp.name, "test.db"
        )
        store.init()

    def tearDown(self):
        store.DB = self.old_db
        self.tmp.cleanup()

    def test_success(self):
        task_id = store.submit("查询订单")
        worker.process_one()

        self.assertEqual(
            store.get(task_id)["status"],
            "SUCCEEDED"
        )

    def test_permission(self):
        status, _ = agent.run("执行退款")
        self.assertEqual(status, "BLOCKED")

    def test_claim_once(self):
        store.submit("查询订单")

        self.assertIsNotNone(store.claim())
        self.assertIsNone(store.claim())

    def test_recovery(self):
        task_id = store.submit("查询订单")
        store.claim()
        store.recover()

        self.assertEqual(
            store.get(task_id)["status"],
            "QUEUED"
        )

    def test_recovery_limit(self):
        task_id = store.submit("查询订单")

        for _ in range(3):
            store.claim()
            store.recover()

        self.assertEqual(
            store.get(task_id)["status"],
            "FAILED"
        )

if __name__ == "__main__":
    unittest.main()
```

执行测试：

```bash
python -m unittest -v
```

预期结果：

```text
Ran 5 tests
OK
```

这些测试覆盖正常执行、权限拦截、重复领取、任务恢复和恢复次数上限，但还不包含真实并发压力测试、HTTP 接口集成测试以及真实模型行为评测。

## 九、Docker 容器化部署

### 9.1 Dockerfile

创建 `Dockerfile`：

```dockerfile
FROM python:3.11-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV DB_PATH=/data/agent.db

COPY requirements.txt .
RUN pip install --no-cache-dir \
    -r requirements.txt

RUN groupadd --gid 10001 agent \
    && useradd --uid 10001 \
       --gid 10001 --no-create-home agent \
    && mkdir -p /data \
    && chown agent:agent /data

COPY store.py agent.py api.py worker.py ./

USER 10001:10001

CMD ["uvicorn", "api:app", \
     "--host", "0.0.0.0", \
     "--port", "8000"]
```

这里有三个重要设计：

应用进程不使用 root 用户运行；代码和持久化数据分离；API 与 Worker 可以复用同一个镜像，但使用不同的启动命令。

生产环境还应锁定基础镜像摘要、扫描依赖漏洞并生成软件物料清单（SBOM）。

### 9.2 Docker Compose

创建 `compose.yaml`：

```yaml
services:
  api:
    build: .
    image: enterprise-agent:1.0.0
    ports:
      - "127.0.0.1:8000:8000"
    environment:
      DB_PATH: /data/agent.db
      AGENT_API_KEY: ${AGENT_API_KEY:?Set API key}
    volumes:
      - agent-data:/data
    restart: unless-stopped
    healthcheck:
      test:
        - CMD
        - python
        - -c
        - "import urllib.request; urllib.request.urlopen('http://localhost:8000/ready', timeout=2)"
      interval: 10s
      timeout: 3s
      retries: 3

  worker:
    image: enterprise-agent:1.0.0
    command: ["python", "worker.py"]
    environment:
      DB_PATH: /data/agent.db
    volumes:
      - agent-data:/data
    depends_on:
      api:
        condition: service_healthy
    restart: unless-stopped

volumes:
  agent-data:
```

Docker Compose 官方文档明确区分了容器已经启动与服务已经就绪。使用 `healthcheck` 配合 `service_healthy`，可以让依赖服务在健康检查通过之后再启动。

图5：同一个镜像启动两种服务，共享持久化数据卷。

### 9.3 启动容器

```bash
export AGENT_API_KEY=local-demo-key

docker compose up -d --build
```

查看服务状态：

```bash
docker compose ps
```

查看运行日志：

```bash
docker compose logs -f api worker
```

检查服务就绪状态：

```bash
curl http://127.0.0.1:8000/ready
```

停止服务：

```bash
docker compose down
```

特别注意，不要为了普通重启而随意执行 `docker compose down -v`，因为 `-v` 会删除 Compose 管理的相关数据卷，可能导致任务数据库丢失。

## 十、故障恢复实验

企业部署不能只验证正常情况，还要验证系统发生故障之后会怎么样。

### 10.1 Worker 停止时，任务是否丢失？

先停止 Worker：

```bash
docker compose stop worker
```

通过 API 提交一个新的订单查询任务。

此时任务应该保持 `QUEUED`，而不是消失。

重新启动 Worker：

```bash
docker compose start worker
```

任务应该能够继续被领取和执行。

### 10.2 为什么任务恢复需要幂等性？

图6：任务状态恢复并不能自动消除重复业务操作。

本课只开放只读订单查询，因此重复执行的风险相对较低。

如果未来开放退款工具，则需要将业务操作 ID 传递给退款服务，由退款服务负责幂等去重和结果查询，而不是简单依赖 Agent 的任务状态。

同时，本课的 `recover()` 只适用于单 Worker 部署。多 Worker 环境需要任务租约、心跳、过期判断和防止旧 Worker 继续提交结果的机制。

## 十一、如何建立 CI/CD 发布流水线？

图7：企业 Agent 的完整发布链路。

Agent 的 CI/CD 与普通软件最大的不同之一，是除了验证代码逻辑，还需要验证模型行为。

例如，更换模型或者修改系统提示词之后，即使所有 Python 单元测试都通过，也可能出现任务成功率下降、工具调用次数增加或者越权行为增加等问题。

因此，发布门禁至少应包含：

| 验收维度 | 示例条件 |
|---|---|
| 功能测试 | 全部关键测试通过 |
| Agent 行为评测 | 达到预设任务成功率 |
| 安全评测 | 不允许关键越权执行 |
| 成本评测 | 单任务成本符合预算 |
| 性能评测 | P95 延迟符合目标 |
| 部署验证 | 健康检查与恢复测试通过 |
| 回滚验证 | 旧版本可恢复运行 |

这些是参考验收维度，具体阈值需要根据真实业务制定。

## 十二、版本回滚究竟需要回滚什么？

很多开发人员认为，回滚就是把 Docker 镜像切换回旧版本。

对于 Agent 系统而言，这通常还不够。

Agent 发布版本清单

应用镜像
enterprise-agent:1.0.0

模型配置
model-config-v3

系统提示词
prompt-v12

工具 Schema
tools-v4

数据库结构
schema-v2

知识库索引
index-v8

安全策略
policy-v5

评测数据集
eval-v6

示例版本清单。生产环境应记录各组件的不可变版本或摘要。

假设应用代码没有变化，但系统提示词从 v12 升级到了 v13，导致 Agent 大量调用不必要的工具。

此时仅回滚应用镜像，而没有回滚提示词配置，故障可能仍然存在。

此外，如果新版本已经执行了不兼容的数据库迁移，旧版本程序可能无法直接使用新数据库。

所以，企业 Agent 应将代码、模型、Prompt、工具协议、安全策略和数据结构纳入统一的发布版本管理。

## 十三、生产环境如何进一步演进？

本课的教学架构与真正的企业生产架构还有明显差距。

| 教学方案 | 生产环境演进方向 |
|---|---|
| SQLite 任务队列 | PostgreSQL、Redis Streams、消息队列等 |
| 单 Worker | 多 Worker、租约与任务调度 |
| Mock 模型 | 真实 LLM 与 Model Gateway |
| 单 API Key | OAuth2、OIDC、RBAC |
| 单租户 | 租户隔离与数据权限 |
| JSON 指标 | Prometheus、OpenTelemetry |
| 简单日志 | 集中式日志与链路追踪 |
| 本地 Compose | 受管理容器平台或集群 |
| 简单恢复 | 幂等、重试、死信队列 |
| 手动部署 | 完整 CI/CD 与发布审批 |

### 13.1 是否必须使用 Kubernetes？

不一定。

对于刚刚验证商业价值的企业 Agent，单机容器化部署可能已经足够。过早引入复杂集群会增加运维成本和系统复杂度。

应该根据业务规模、可用性目标、团队能力和故障影响范围选择部署方案，而不是根据技术流行程度选择。

## 十四、今日作业

综合项目实践清单

/8

### 作业验收标准

| 验收项 | 通过条件 |
|---|---|
| API 服务 | `/health` 和 `/ready` 正常返回 |
| 身份认证 | 错误 API Key 返回401 |
| 任务提交 | 返回202及唯一任务 ID |
| 正常任务 | 最终状态为 SUCCEEDED |
| 未授权任务 | 最终状态为 BLOCKED |
| 数据持久化 | 重启容器后仍能查询原任务 |
| 故障恢复 | 待执行任务能够继续运行 |
| 自动化测试 | 5项测试全部通过 |
| 安全约束 | 不执行真实业务写操作 |
| 日志 | 不输出 API Key 或完整用户请求 |

作业尚未提交，不计为已完成。

## 十五、课后自测

提交自测

## 十六、参考资料

本次于2026年12月16日检索并核对了 Docker Compose 的启动顺序、健康检查、服务依赖与容器编排相关官方资料。

| 官方资料 | 阅读重点 |
|---|---|
| [Docker Compose Quickstart](https://docs.docker.com/compose/gettingstarted/) | 容器编排入门 |
| [Control startup and shutdown order](https://docs.docker.com/compose/how-tos/startup-order/) | 服务依赖与就绪状态 |
| [Compose Workload Specification](https://docs.docker.com/reference/compose-file/workload-spec/) | 服务配置规范 |
| [Python sqlite3 文档](https://docs.python.org/3/library/sqlite3.html) | 数据库事务，延伸阅读 |
| [FastAPI 容器部署文档](https://fastapi.tiangolo.com/deployment/docker/) | API 部署，延伸阅读 |

后两项是补充阅读入口，本次未逐页核验其最新内容。

## 十七、第11周知识总结

**架构分层**
让不同组件承担明确职责

Day71

---

**任务队列与异步**
解耦任务接收和执行

Day72

---

**数据库与消息系统**
保障状态持久化与消息传递

Day73

---

**Docker 部署**
建立可复现的运行环境

Day74

---

**CI/CD**
建立自动化交付与发布门禁

Day75

---

**监控与告警**
发现异常并定位故障

Day76

---

**综合部署实践**
将所有组件整合成服务

Day77

至此，第11周课程正文全部推送完毕。
