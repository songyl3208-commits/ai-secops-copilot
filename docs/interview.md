# AI-SecOps Copilot 面试讲解文档

## 一、项目一句话介绍

AI-SecOps Copilot 是一个基于 FastAPI + DeepSeek + NVD + RAG + Tool Calling Agent 的 AI 漏洞分析与安全知识检索系统。

系统支持 CVE 漏洞分析、NVD 官方数据查询、本地安全知识库 RAG 检索、Agent 自动工具调用，以及结构化风险分析结果输出。

---

## 二、项目背景

在安全漏洞分析场景中，传统方式通常依赖人工查询 CVE、阅读漏洞公告、整理修复建议，效率较低。

如果直接使用大模型生成漏洞分析结果，容易出现幻觉问题，比如 CVE 编号对应的产品、影响版本、漏洞类型可能被模型说错。

所以本项目采用：

- NVD 官方数据作为权威事实来源
- 本地安全知识库作为 RAG 检索来源
- DeepSeek 大模型负责解释、总结和结构化输出
- Tool Calling Agent 负责自动选择工具
- Rule Router 负责关键路径兜底

目标是构建一个更稳定、可解释、可服务化的 AI 安全分析助手。

---

## 三、核心功能

### 1. CVE 漏洞分析

用户输入 CVE 编号，例如：

```json
{
  "query": "CVE-2024-23321 是什么漏洞？"
}

系统会：

识别 CVE 编号
调用 NVD 官方 API
获取官方漏洞描述、CVSS 分数、风险等级
让大模型基于官方信息生成中文解释和修复建议
返回结构化结果
2. 本地安全知识库 RAG

用户输入组件风险问题，例如：

{
  "query": "Apache Tomcat 9.0.x 常见风险点有哪些？"
}

系统会：

检索本地知识库
对 Tomcat、Log4j、RocketMQ 等安全文档做 embedding
按相似度检索 top-k 相关片段
将片段注入 Prompt
让模型基于检索结果生成回答
3. Tool Calling Agent

Agent 支持自动调用工具：

nvd_lookup：查询 NVD 官方 CVE 数据
rag_search：查询本地安全知识库

Agent 流程：

用户问题
  ↓
模型判断是否调用工具
  ↓
后端执行工具
  ↓
工具结果返回模型
  ↓
模型生成最终答案
4. Rule Router + Agent 混合编排

系统没有完全依赖模型自主选择工具，而是设计了规则路由：

包含 CVE 编号
  → 强制调用 nvd_lookup

明确组件风险问题
  → 优先调用 rag_search

泛化安全方案类问题
  → 交给 Agent 自主判断

这样做可以提高稳定性，减少 Agent 工具选择不确定性。

四、技术架构
User
 │
 ▼
FastAPI API Layer
 │
 ├── /analyze
 ├── /rag/search
 └── /agent/run
 │
 ▼
Service Layer
 │
 ├── Analysis Service
 ├── Agent Service
 ├── Router Service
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

 五、项目模块说明
app/api

接口层，负责接收请求和返回响应。

主要接口：

/health
/analyze
/rag/search
/rag/reload
/agent/run
app/schemas

数据模型层，使用 Pydantic 定义请求和响应结构。

包括：

AnalysisResult
RetrievedChunk
AgentRunResult
AgentToolResult
NvdRecord
app/services

业务服务层，拆分为：

llm_service.py：大模型调用
nvd_service.py：NVD 查询
rag_service.py：知识库检索
analysis_service.py：漏洞分析编排
agent_tools.py：Agent 工具定义
agent_service.py：Agent 执行逻辑
router_service.py：规则路由
app/core

配置管理层，读取 .env 中的大模型 Key、模型名、知识库路径、RAG 参数等。

六、关键技术点
1. OpenAI-compatible API

项目使用 OpenAI SDK 接入 DeepSeek，通过配置：

LLM_BASE_URL=https://api.deepseek.com
LLM_MODEL=deepseek-v4-pro

实现国产大模型接入，便于后续切换其他 OpenAI-compatible 模型。

2. JSON Output + Pydantic

大模型输出不是普通自然语言，而是结构化 JSON。

优势：

方便后端解析
方便前端展示
方便工作流集成
降低输出格式不可控问题

Pydantic 用于做字段校验和响应模型约束。

3. NVD 权威数据增强

针对 CVE 类问题，优先查询 NVD，而不是让大模型凭记忆回答。

这样可以降低：

CVE 编号错配
影响产品错误
风险等级错误
修复建议不准确
4. RAG 检索增强

本地知识库包含：

Tomcat 安全风险
Log4Shell 修复要点
RocketMQ 安全风险

检索流程：

文本读取
  ↓
切块
  ↓
embedding 向量化
  ↓
相似度检索
  ↓
top-k 片段进入 Prompt
5. min_score + score_gap 检索过滤

为了避免低相关文档混入 Prompt，系统使用两个过滤参数：

min_score：最低相似度阈值
score_gap：与最高分结果的最大差距

这样可以减少检索串题。

6. Tool Calling Agent

Agent 通过工具定义自动选择：

查 NVD
查本地知识库

工具调用结果会作为 tool_results 返回，便于调试和展示。

7. Rule Router

为了提升 Agent 稳定性，系统设计规则路由：

CVE 精确查询不交给模型判断，直接查 NVD
组件风险问题优先走 RAG
泛化问题再交给 Agent 自主判断

这体现了 AI 应用工程中“确定性规则 + 模型能力”的结合。

七、项目难点与解决方案
难点 1：大模型容易幻觉

问题：

纯 LLM 可能把 CVE 信息说错。

解决：

接入 NVD 官方数据源，将 CVE 事实查询从模型中剥离出来，让模型只负责解释和总结。

难点 2：模型输出格式不稳定

问题：

自然语言输出不方便系统集成。

解决：

使用 JSON Output + Pydantic 定义固定响应模型，让输出可解析、可校验。

难点 3：RAG 检索结果可能串题

问题：

知识库较小时，相似主题容易互相干扰。

解决：

增加 min_score 和 score_gap 过滤机制，只保留高相关片段。

难点 4：Agent 工具选择不稳定

问题：

完全依赖模型选择工具可能出现不调用工具或调用错误工具。

解决：

设计 Rule Router，对 CVE 和组件风险类问题做确定性分流，剩余问题交给 Agent 自主判断。