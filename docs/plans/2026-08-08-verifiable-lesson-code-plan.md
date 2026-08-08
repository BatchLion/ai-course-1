# Verifiable Detailed Lesson Code Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 为详细授课版 40 节课分别提供可运行、可测试、可比对黄金输出的配套代码。

**Architecture:** 每课目录使用统一五文件合同，`solution.py` 保留本课关键实现并按需复用根目录 `code/ai_copilot_course`。根验证器逐课执行 JSON 输出和 `unittest`，讲义、manifest 与 HTML 索引直接链接到代码。

**Tech Stack:** Python 3.11+ 标准库、`unittest`、JSON、现有 `ai_copilot_course` 包、HTML/Markdown。

---

### Task 1: 定义逐课代码合同与失败基线

**Files:**
- Create: `scripts/verify_detailed_lessons.py`
- Create: `详细授课版/第01课_从业务问题到可验证的最小LLM调用/code/README.md`
- Create: `详细授课版/第01课_从业务问题到可验证的最小LLM调用/code/starter.py`
- Create: `详细授课版/第01课_从业务问题到可验证的最小LLM调用/code/solution.py`
- Create: `详细授课版/第01课_从业务问题到可验证的最小LLM调用/code/test_solution.py`
- Create: `详细授课版/第01课_从业务问题到可验证的最小LLM调用/code/expected_output.json`

**Step 1:** 先写验证器，要求五个文件、JSON stdout、黄金输出和单元测试；在没有逐课代码时验证应失败并列出第 01 课缺失文件。

**Step 2:** 写第 01 课测试，断言正常输入稳定、空输入拒绝、重复运行一致；运行测试确认 `solution.py` 尚不存在时失败。

**Step 3:** 实现最小 Mock 调用并生成排序后的 JSON；运行演示和测试，预期均通过。

**Step 4:** 运行总验证器，预期第 01 课通过，其余 39 课因合同缺失失败。

### Task 2: 完成第 02–08 课基础工程与文档管线代码

**Files:**
- Create: `详细授课版/第02课_结构化输出CLI参数与AICoding闭环/code/*`
- Create: `详细授课版/第03课_从CLI到Web——分层脚手架与异常边界/code/*`
- Create: `详细授课版/第04课_标准日志run_idtrace_id与一次请求的证据/code/*`
- Create: `详细授课版/第05课_Token上下文预算与参数实验/code/*`
- Create: `详细授课版/第06课_Embedding直觉相似度实验与Git可复现版本/code/*`
- Create: `详细授课版/第07课_从异构文件到统一文档契约/code/*`
- Create: `详细授课版/第08课_清洗规范化去重与数据质量报告/code/*`

**Steps:** 对每课先写失败测试，再实现最小标准库版本；依次验证结构化输出、错误映射、日志脱敏、Token 预算、相似度、统一文档契约和清洗去重。每完成一课运行该课测试与总验证器。

### Task 3: 完成第 09–16 课 RAG 管线与评测代码

**Files:**
- Create: `详细授课版/第09课_为检索而分块——边界重叠与引用定位/code/*`
- Create: `详细授课版/第10课_Metadata契约与知识资产统计报告/code/*`
- Create: `详细授课版/第11课_从Chunk到可验证的本地向量索引/code/*`
- Create: `详细授课版/第12课_Top-K召回冗余与检索失败诊断/code/*`
- Create: `详细授课版/第13课_把检索结果变成有证据的受约束回答/code/*`
- Create: `详细授课版/第14课_RAGWebDemo端到端Trace与基线验收/code/*`
- Create: `详细授课版/第15课_把RAG拆成可评测的检索生成与引用组件/code/*`
- Create: `详细授课版/第16课_重排实验阈值选择与可复现实验报告/code/*`

**Steps:** 逐课验证 chunk span、metadata 统计、确定性索引、Top-K 诊断、引用与拒答、端到端 Trace、Recall/RR/MRR 和重排回归门；每课至少包含一个故障断言。

### Task 4: 完成第 17–24 课 Tool、MCP、Agent 与 NL2SQL 代码

**Files:**
- Create: `详细授课版/第17课_从业务场景到可测试的ToolSchema/code/*`
- Create: `详细授课版/第18课_最小权限路由确认门与工具审计/code/*`
- Create: `详细授课版/第19课_MCPHostClientServer与工具生命周期/code/*`
- Create: `详细授课版/第20课_Skills编排与MCP信任边界实战/code/*`
- Create: `详细授课版/第21课_把售后流程建模为显式状态图/code/*`
- Create: `详细授课版/第22课_Plan-ExecuteReAct事件与可解释运行轨/code/*`
- Create: `详细授课版/第23课_Schema阅读分析问题拆解与只读SQL基线/code/*`
- Create: `详细授课版/第24课_NL2SQL生成AST防护执行与可视化解释/code/*`

**Steps:** 用显式 Schema、scope、确认门、状态转换和只读 SQL guard 建立失败优先测试；禁止网络、真实外发和写数据库。

### Task 5: 完成第 25–32 课训练、Harness 与方案选型代码

**Files:**
- Create: `详细授课版/第25课_数据切分标签审计与可复现训练流水线/code/*`
- Create: `详细授课版/第26课_损失优化器核心指标与产品阈值/code/*`
- Create: `详细授课版/第27课_LoRAPEFT原理参数效率与可复现训练/code/*`
- Create: `详细授课版/第28课_BaselinevsLoRA公平评测成本账与产品接入/code/*`
- Create: `详细授课版/第29课_从日志到Trace：给AI调用建立证据链/code/*`
- Create: `详细授课版/第30课_Episode：把一次端到端任务变成可重放样本/code/*`
- Create: `详细授课版/第31课_先统一任务合同再做盲测/code/*`
- Create: `详细授课版/第32课_从分数到决策：质量成本延迟与风险/code/*`

**Steps:** 验证分组切分无泄漏、分类指标与阈值、toy LoRA 边界、公平比较、Trace 脱敏、Episode 重放、统一任务合同和 Pareto 选型。

### Task 6: 完成第 33–40 课评测、安全、作品集与发布代码

**Files:**
- Create: `详细授课版/第33课_评最终答案也评Agent轨迹/code/*`
- Create: `详细授课版/第34课_红队：PromptInjection工具越权与数据外/code/*`
- Create: `详细授课版/第35课_把工程证据写成可验证的案例故事/code/*`
- Create: `详细授课版/第36课_AICoding实作：可访问可离线的静态站/code/*`
- Create: `详细授课版/第37课_用统一合同接入RAGAgentChatBI/code/*`
- Create: `详细授课版/第38课_从可运行仓库到v1.0.0-rc1/code/*`
- Create: `详细授课版/第39课_功能冻结后的缺陷清零与文档闭环/code/*`
- Create: `详细授课版/第40课_答辩简历证据链与正式交付/code/*`

**Steps:** 验证 Agent 终态与轨迹、安全策略门、证据映射、静态站可访问性、模块注册、发布门、文档 manifest 和受控 fallback。

### Task 7: 把代码入口接入讲义、manifest 与 HTML

**Files:**
- Modify: `详细授课版/manifest.json`
- Modify: `详细授课版/详细授课版索引.html`
- Modify: `详细授课版/README.md`
- Modify: `详细授课版/第01课_*/第01课_配套讲义.md` through `详细授课版/第40课_*/第40课_配套讲义.md`
- Modify: `README.md`
- Modify: `详细授课版/质量验收报告.md`

**Steps:** 为 40 个 manifest 条目增加 code/run/test 字段；每张索引卡增加“配套代码”；每份讲义在代码精讲前增加可复制命令、黄金输出和测试入口；验证所有相对链接存在。

### Task 8: 全量验证与发布

**Files:**
- Test: `scripts/verify_detailed_lessons.py`
- Test: `code/tests/test_course_core.py`
- Test: `周次/*/code/solution.py`

**Steps:** 运行 40 课总验证器并要求 `40/40`；运行 11 项核心测试和 20 份周级冒烟测试；运行敏感信息、绝对路径、缓存和链接检查；提交 feature 分支，合并至 `main` 并正常推送，禁止强制推送。
