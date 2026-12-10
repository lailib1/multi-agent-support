# 🎫 多智能体客服平台（Multi-Agent Support Platform）

基于 **LangGraph** 的客服工单多智能体系统：Supervisor 路由 + 分诊 / 知识库 / 答复 Worker，
业务工具同时以 **MCP Server** 形式对外提供，FastAPI 以 **SSE** 流式推送处理过程，结论写回 SQLite 工单库。

![页面截图](docs/screenshot.png)

## 架构

```mermaid
flowchart LR
    U[客服主管] --> W[Web 页面]
    W -->|POST /api/tickets/stream| F[FastAPI]
    F --> G[LangGraph 状态图]
    G --> S[Supervisor 路由]
    S --> T[分诊 Worker]
    S --> K[知识库 Worker]
    S --> A[答复 Worker]
    S --> E[转人工]
    T & K & A --> S
    S --> Z[写回工单库]
    K <--> KB[(知识库 JSON<br/>jieba + BM25)]
    Z <--> DB[(SQLite 工单库)]
    M[MCP 客户端<br/>Claude Code / Cursor] <-->|stdio| MS[MCP Server<br/>mcp_server.py]
    MS <--> KB
    MS <--> DB
```

## 快速开始

```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
python tools/seed.py        # 初始化示例知识库与工单
python run.py               # http://127.0.0.1:8000
```

未配置 LLM Key 时自动使用规则引擎（mock），配置 `.env` 后启用大模型：
`cp .env.example .env`，填入任意 OpenAI 兼容端点（DeepSeek / 硅基流动 / 通义 等）。

## Docker 部署

```bash
docker compose up -d --build   # 打开 http://127.0.0.1:8000
```

国内网络无法直连 Docker Hub 时，先从镜像站拉取基础镜像并打 tag：

```bash
docker pull docker.m.daocloud.io/library/python:3.12-slim
docker tag docker.m.daocloud.io/library/python:3.12-slim python:3.12-slim
```

## 评测

```bash
# 需先启动服务；provider 走本地 API
PATH=".venv/Scripts:$PATH" PYTHONIOENCODING=utf-8 \
  npx --yes promptfoo@0.126.0 eval -c evals/promptfooconfig.yaml -o evals/report.json
```

当前评测集 7 用例全部通过（100%）。

## MCP 工具

```bash
python mcp_server.py        # stdio MCP 服务
claude mcp add support-tools -- python D:/projects/multi-agent-support/mcp_server.py
```

## 技术栈

Python · FastAPI · LangGraph · MCP(fastmcp) · SQLite · jieba/BM25 · SSE

## API

| 方法 | 路径 | 说明 |
|---|---|---|
| POST | `/api/tickets` | 新建工单（同步处理） |
| POST | `/api/tickets/stream` | 新建工单（SSE 推送处理轨迹） |
| GET | `/api/tickets` | 工单列表 |
| GET | `/api/tickets/{id}` | 工单详情 |
| GET | `/api/health` | 健康检查 |

> 项目文档（项目简介 / 难点与解决 / 面试问答）见 [`docs/项目文档.md`](docs/项目文档.md)。
