# AI-SecOps Copilot

基于 DeepSeek + NVD + RAG + Tool Calling Agent 的 AI 漏洞分析与安全知识检索服务。

## 项目定位

本项目面向 AI 应用开发 / Agent 开发场景，围绕网络安全漏洞分析构建一个可服务化的 AI 安全助手。

系统支持：

- CVE 漏洞分析
- NVD 官方漏洞数据查询
- 本地安全知识库 RAG 检索
- DeepSeek 大模型结构化生成
- Tool Calling Agent 自动选择工具
- Rule Router + Agent 混合式编排
- FastAPI 接口服务化

## 技术栈

- Python
- FastAPI
- Pydantic
- DeepSeek API
- OpenAI-compatible SDK
- NVD CVE API
- Sentence Transformers
- RAG
- Tool Calling Agent

## 项目结构

```text
app/
├── main.py
├── api/
│   ├── analyze.py
│   ├── rag.py
│   └── agent.py
├── core/
│   └── config.py
├── schemas/
│   ├── security.py
│   ├── rag.py
│   └── agent.py
├── services/
│   ├── llm_service.py
│   ├── nvd_service.py
│   ├── rag_service.py
│   ├── analysis_service.py
│   ├── agent_tools.py
│   ├── agent_service.py
│   └── router_service.py
└── knowledge_base/
    ├── tomcat_security.txt
    ├── log4j_notes.txt
    └── rocketmq_security.txt

## Docker 启动

构建镜像：

```bash
docker build -t ai-secops-copilot .

运行容器：

docker run --rm -p 8000:8000 --env-file .env ai-secops-copilot

访问接口文档：

http://127.0.0.1:8000/docs


---

## 6. README 增加架构说明

追加这段：

```md
## 系统架构

```text
User
 │
 ▼
FastAPI API Layer
 │
 ├── /analyze      → 结构化漏洞分析
 ├── /rag/search   → 本地知识库语义检索
 └── /agent/run    → Rule Router + Tool Calling Agent
 │
 ▼
Service Layer
 │
 ├── Analysis Service
 ├── Agent Service
 ├── RAG Service
 ├── NVD Service
 └── LLM Service
 │
 ▼
Data / Tool Layer
 │
 ├── DeepSeek LLM
 ├── NVD CVE API
 └── Local Security Knowledge Base

Agent 流程
用户问题
  ↓
Rule Router
  ├── 包含 CVE 编号 → nvd_lookup
  ├── 明确组件安全问题 → rag_search
  └── 泛化安全方案类问题 → Tool Calling Agent
  ↓
工具执行结果
  ↓
LLM 生成最终回答

---

## 7. 你现在项目可以打一个版本标签

你可以在 README 里加：

```md
## 当前版本能力

v0.3.0

- FastAPI 服务化
- DeepSeek 大模型接入
- NVD 官方 CVE 查询
- 本地安全知识库 RAG 检索
- Tool Calling Agent
- Rule Router + Agent 混合编排
- Dockerfile 容器化支持

## 项目亮点

### 1. 大模型结构化输出

系统接入 DeepSeek OpenAI-compatible API，通过 JSON Output + Pydantic 模型约束输出结构，避免大模型返回不可解析的自然语言结果，方便后续接口调用、前端展示和工作流集成。

### 2. NVD 官方漏洞数据增强

针对明确 CVE 编号的输入，系统优先查询 NVD 官方 CVE API，获取漏洞描述、发布时间、CVSS 分数、风险等级等权威信息，再交给大模型进行中文解释和修复建议生成，降低纯 LLM 幻觉风险。

### 3. 本地安全知识库 RAG

系统内置 Tomcat、Log4j、RocketMQ 等安全知识文档，通过文本切块、embedding 向量化和 top-k 语义检索，检索相关知识片段后注入 Prompt，实现基于知识库的增强生成。

### 4. 可解释检索结果

接口返回 retrieved_chunks 字段，包含命中的知识片段、来源文件、chunk_id 和相似度分数，方便调试 RAG 检索效果，也便于前端展示回答依据。

### 5. Tool Calling Agent

系统实现原生 Tool Calling Agent，支持模型自动选择 nvd_lookup 和 rag_search 工具，并返回工具调用参数、工具执行结果和最终回答。

### 6. Rule Router + Agent 混合编排

系统设计了规则路由机制：CVE 类问题强制查 NVD，明确组件风险问题优先走 RAG，泛化安全方案类问题交给 Agent 自主判断，提高工具调用稳定性和可控性。

### 7. 工程化服务结构

项目采用 FastAPI 分层结构，拆分为 api、schemas、services、core 等模块，支持环境变量配置、Pydantic 校验、日志、异常处理、Docker 容器化部署。

## 系统流程

### 漏洞分析流程

```text
用户输入
  ↓
FastAPI /analyze 接口
  ↓
判断是否为 CVE
  ├── 是：查询 NVD 官方 CVE 数据
  └── 否：进入普通安全问题分析
  ↓
RAG 检索本地安全知识库
  ↓
构造 Prompt
  ↓
DeepSeek 生成结构化 JSON
  ↓
Pydantic 校验
  ↓
返回漏洞分析结果