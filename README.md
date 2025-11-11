# 舆情系统（MVP）技术框架与目录规范

> 本文档汇总你的要求：先明确“框架与文件层级”，暂不落代码；确保后续可以零第三方库跑起基础版，并按需接入 LLM 与站点适配器。

## 目标与范围
- 构建“对话式”多智能体舆情分析系统：面向主流社媒与新闻源，生成结构化研究报告与趋势研判。
- 支持多模态（文本/图片/短视频转写/OCR）、RAG 检索、模板化报告；可扩展到私有数据与垂直业务场景。
- 基线版本尽量“无第三方库、无信用卡绑定”即可运行；LLM 接口可选启用（例如 OpenAI 或国内厂商/本地 Ollama）。

## 架构分层（逻辑）
- 入口层：`CLI / REST API` 提交分析任务、查看进度、导出报告。
- 编排层：`Orchestrator（工作流/图）` 并行驱动多 Agent，组织“论坛式”协作与反思。
- 能力层：`Query/Media/Insight/Report Agent` + `ForumEngine`；检索与嵌入、多模态解析。
- 数据层：数据湖（原始/清洗）、索引与向量库、结构化仓库（可选）。
- 支撑层：配置与密钥、日志与监控、限速与重试、合规与隐私治理。

## 核心模块说明
- Query Agent：跨域检索（搜索聚合 + 站点适配器），汇总证据与引用。
- Media Agent：图片/视频解析（OCR/ASR/字幕/关键帧），与文本融合（可选安装本地工具如 `ffmpeg`、`whisper`、`ocr`）。
- Insight Agent：私有数据接入（CSV → DB），做内部洞察与交叉验证（可选）。
- Report Agent：章节化模板生成，图表与建议、风险列表；支持 Markdown/HTML/PDF 导出。
- ForumEngine：主持人机制，链式思维与辩论，促进多轮深研一致性。
- RAG 检索：混合检索（BM25 + 向量），分片索引与缓存策略。
- Orchestrator：任务编排、并行与循环控制、超时/重试、状态落盘。
- 服务适配：LLM Provider（OpenAI/国内厂商/Ollama 可插拔）、站点适配器（微博/贴吧/B站/Nitter/RSS 等）。

## 文件层级（在当前文件夹创建）
- 顶层
  - `README.md`（你正在阅读的文档）
  - `.env.example`（环境变量示例：`LLM_PROVIDER`、`OPENAI_API_KEY` 等）
  - `reports/`（输出的 Markdown/PDF 报告）
  - `data/`（数据湖：`raw/`、`clean/`、`index/`）
  - `configs/`（平台与模型的配置 YAML/JSON）
  - `tests/`（单元与集成测试）
  - `docs/`（架构/部署/合规文档）

- 入口与编排
  - `src/run.py`（CLI 入口，创建任务与导出报告）
  - `src/app/server.py`（REST API 入口，后续可添加）
  - `src/core/orchestrator.py`（任务工作流编排：并行、循环与协作）
  - `src/core/config.py`（配置与环境变量读取）
  - `src/core/forum_engine.py`（论坛式协作与反思机制）
  - `src/core/utils.py`（通用工具：去重、限速、重试、时间戳）

- 智能体与查询
  - `src/agents/query.py`（搜索聚合、跨域检索总入口）
  - `src/agents/media.py`（多模态解析：OCR/ASR/字幕/关键帧）
  - `src/agents/insight.py`（私有数据洞察：CSV/DB 接口）
  - `src/agents/report.py`（报告生成：模板与章节化结构）

- 站点适配（尽量少依赖）
  - `src/ingestion/duckduckgo_adapter.py`（零依赖 HTML 搜索聚合，MVP 默认）
  - `src/ingestion/sites/weibo.py`（微博适配器：可选 Cookie/移动端页）
  - `src/ingestion/sites/tieba.py`（贴吧 HTML 解析）
  - `src/ingestion/sites/bilibili.py`（B 站搜索/视频元数据）
  - `src/ingestion/sites/nitter.py`（Twitter 代理 Nitter（公开实例））
  - `src/ingestion/sites/rss.py`（RSS/RSSHub 接入）
  - `src/ingestion/rate_limit.py`（限速与节流）
  - `src/ingestion/fetch.py`（HTTP 抓取封装：UA/重试/超时）

- 数据处理与检索
  - `src/pipeline/cleaning.py`（文本清洗与结构化抽取）
  - `src/pipeline/nlp.py`（关键词/实体识别/简单聚类）
  - `src/pipeline/embedding.py`（向量生成（可走 LLM/开源））
  - `src/rag/retriever.py`（混合检索器：BM25 + 向量）
  - `src/rag/index.py`（索引构建与缓存）

- 存储与模型
  - `src/storage/models.py`（数据模型：posts/comments/media/topics/jobs/reports）
  - `src/storage/dao.py`（数据访问层，CSV/文件/可选 DB）
  - `src/storage/connectors/postgres.py`（可选：PostgreSQL 连接）
  - `src/storage/connectors/elasticsearch.py`（可选：全文检索）
  - `src/storage/connectors/vector.py`（`FAISS/PGVector/Milvus` 可选）

- 服务适配与导出
  - `src/services/exporter.py`（报告导出：Markdown/HTML/PDF）
  - `src/services/visualization.py`（图表生成：趋势/情感/话题演化）
  - `src/services/media_tools.py`（`ffmpeg`/`whisper`/`ocr` 封装，可选）

- LLM 接入（可插拔）
  - `src/llm/base.py`（统一接口：`LLMProvider.generate(system, user)`）
  - `src/llm/openai.py`（OpenAI 直调（标准库实现），需 `OPENAI_API_KEY`）
  - `src/llm/qwen.py`（可选：通义千问）
  - `src/llm/ernie.py`（可选：百度文心）
  - `src/llm/ollama.py`（可选：本地 Ollama）

## 运行流程（逻辑）
1. 用户在入口提交问题（CLI 或后端 API）→ `orchestrator` 创建 `job`。
2. 并行触发 `Query/Media/Insight` 初步搜索与解析（MVP 先启用 `duckduckgo_adapter`）。
3. `ForumEngine` 驱动多轮策略与反思，细分子议题与证据聚合。
4. RAG 检索汇总，与多模态结果融合，形成分章节内容。
5. `Report Agent` 按模板生成结构化报告，`exporter` 导出到 `reports/`。
6. 状态与元数据落盘到 `data/` 与（可选）DB。

## 环境与配置（建议）
- 基础环境变量：
  - `LLM_PROVIDER`：例如 `openai` / `qwen` / `ernie` / `ollama`。
  - `OPENAI_API_KEY`：如使用 OpenAI。
  - `OPENAI_MODEL`：例如 `gpt-4o-mini`。
  - `HTTP_PROXY`：如需代理访问外部站点。
- 数据源配置：`configs/sites/*.yaml`（限速、UA、Cookie、分页策略）。
- 说明：无 LLM 时，系统仍可输出基于公开搜索标题/摘要的基础报告；有 LLM 时可生成更高质量的结构化总结。

## 数据与合规
- 采集范围：尽量基于公开页与搜索聚合；对强 JS 或需登录的站点，采用 Cookie 与移动端简化页（需确保合规）。
- 隐私治理：私有数据接入需授权与脱敏，对数据存储设置生命周期与访问控制。
- 速率与重试：合理限速、失败重试、异常记录与告警。

## MVP 里程碑（建议顺序）
- 里程碑 1：`duckduckgo_adapter` + `Report Agent`（零第三方库可运行）。
- 里程碑 2：加 LLM（`openai` 或国内厂商/本地 `ollama`）。
- 里程碑 3：站点适配（优先 `tieba`、`bilibili`、`rss`），增强检索与聚合。
- 里程碑 4：多模态（`ffmpeg`/`whisper`/`ocr`），可视化与图表。
- 里程碑 5：私有数据融合（CSV → PostgreSQL/Elasticsearch/Vector DB）。

## 扩展方向
- 站点适配优先级：`tieba`、`bilibili`、`rss` → `weibo`（需 Cookie）→ `nitter`（Twitter 代理）。
- LLM 选型：
  - 托管 API（如 OpenAI/Claude/Gemini）：简单但可能需要支付绑定。
  - 国内厂商（Qwen/ERNIE/星火/DeepSeek 等）：通常不强制信用卡，但需账号与申请。
  - 本地离线（Ollama + 开源模型）：无需信用卡，但需安装与下载模型。

## 开始协作（下一步）
- 你确认目录层级与模块方案后，我将开始在当前文件夹脚手架最小骨架（仅创建文件与注释，不写业务代码），随后按你的优先级逐步补充适配器与功能。
- 如需我优先支持某些站点或 LLM 厂商，请列出清单，我会按顺序实现。

