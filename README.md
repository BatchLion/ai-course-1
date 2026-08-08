# AI 应用工程 20 周直播课程

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Lessons](https://img.shields.io/badge/直播课-40节-3D8DFF)](00_课程总览/40节课排期.md)
[![Duration](https://img.shields.io/badge/总课时-100小时-111111)](00_课程总览/40节课排期.md)

一套可直接用于直播授课的 AI 应用工程课程：20 周、40 节课、每节 2.5 小时，共 100 小时。课程从最小 LLM 调用开始，逐步覆盖 Web 工程、RAG、Tool Calling、MCP、Agent、ChatBI、LoRA、评测、安全、作品集与版本发布。

## 快速入口

- [40 节详细授课版](详细授课版/README.md)：40 份可编辑 PPTX、逐知识点讲义与逐课可验证代码。
- [40 节配套代码索引](详细授课版/配套代码索引.md)：每课的 starter、参考实现、测试与黄金输出。
- [40 节课排期](00_课程总览/40节课排期.md)：20 周教学顺序、主题与交付物。
- [讲师使用说明](00_课程总览/讲师使用说明.md)：直播节奏、材料发放与课堂组织方法。
- [学员环境准备](00_课程总览/学员环境准备.md)：本地环境和可选依赖。
- [评分与验收](00_课程总览/评分与验收.md)：作业评分和最终项目要求。
- [质量验收报告](详细授课版/质量验收报告.md)：课件、讲义、代码与链接检查结果。
- [课程包网页索引](课程包索引.html)：克隆仓库后可直接在浏览器打开。

## 课程包含什么

- 40 份独立详细课件，共 1,120 页，每页含建议用时、讲解重点、互动建议与来源备注。
- 40 份详细配套讲义，逐一解释 160 个核心知识点，并附官方或一手引用与扩展阅读。
- 40 套逐课配套代码，共 200 个文件；每套均可离线运行、执行测试并与黄金 JSON 输出比对。
- 20 份周级导航课件，以及分钟级讲师教案、课前资料和课堂练习单。
- 20 份学员作业、参考答案、评分标准和 `starter.py` / `solution.py`。
- 一套贯穿 20 周、默认可离线运行的 Python 参考项目。
- 原始课程计划 Excel/HTML、课程调整说明、完整索引和验收报告。

## 连续项目主线

```text
CLI → Web/Trace → 文档 → Chunk → Vector → RAG → Eval
    → Tools → MCP → Agent → ChatBI → Baseline/LoRA
    → Harness → Answer Lab → Red Team → Portfolio → Release
```

后续课程会复用并升级前序产物。例如：应用日志升级为 Trace/Episode，RAG 组件评测升级为跨方案选型，baseline 与 LoRA 使用相同数据和测试集，最终整合为可演示的 AI Copilot。

## 本地运行

克隆仓库并运行核心测试：

```bash
git clone https://github.com/BatchLion/ai-course-1.git
cd ai-course-1/code
python3 -m unittest discover -s tests -v
```

核心代码默认使用 Mock、SQLite 和本地文件，不需要 API Key。可选的真实模型、LangGraph、Web 框架和 PEFT 训练依赖见 [code/README.md](code/README.md) 与 [requirements-optional.txt](code/requirements-optional.txt)。

一次验收全部 40 节详细配套代码：

```bash
cd ai-course-1
python3 scripts/verify_detailed_lessons.py
```

浏览全部材料：

```bash
cd ai-course-1
python3 -m http.server 8000
```

然后访问 `http://localhost:8000/`。

## 目录结构

```text
.
├── 00_课程总览/       # 排期、讲师说明、环境、评分与原始计划
├── 周次/              # 20 周教案、练习、作业、答案和周级课件
├── 详细授课版/        # 40 份详细 PPTX、讲义与逐课可验证代码
├── code/              # 贯穿课程的离线参考项目与测试
├── 课程包索引.html    # 全课程离线索引
└── 验收报告.md        # 总体质量检查结果
```

## 教学边界

- `MCP-lite` 是解释协议角色和信任边界的教学实现，不宣称与正式 MCP 线级兼容。
- `toy LoRA` 用于解释低秩更新与公平评测，不替代 Transformers、PEFT 与 Torch 的真实训练。
- 课程只要求记录可审计的计划、动作、状态转换和原因码，不要求暴露隐藏思维链。
- 工具和在线服务会持续更新；使用真实 API 前请锁定版本，并准备离线降级路径。

## 参与贡献

欢迎通过 Issue 或 Pull Request 修正文案、补充案例、更新已失效的官方链接或改进代码。提交前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)，并确保不包含真实密钥、个人数据或受版权保护的未授权材料。

## 关于作业答案

本仓库按完整课程包方式公开，因此包含 `solution.py` 与《作业参考与评分》。用于正式班课时，讲师可将仓库同步到私有教学空间，或在作业截止后再向学员开放参考答案；学习者应先独立完成任务再核对实现。

## 许可证

本仓库原创课程材料与代码采用 [MIT License](LICENSE)。引用的第三方标准、论文、官方文档和项目名称仍遵循各自的版权与许可条款；引用不代表这些第三方内容被重新授权。详情见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
