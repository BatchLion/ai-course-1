# 详细授课版可验证配套代码设计

## 目标与成功标准

详细授课版的每一课都必须形成独立的“运行—观察—修改—验证”闭环，而不是只在 PPT 或讲义中展示片段。每个第 `01`–`40` 课目录新增 `code/`，固定包含 `README.md`、`starter.py`、`solution.py`、`test_solution.py` 和 `expected_output.json`。进入任意课的 `code/` 后，学员可以执行 `python3 solution.py` 得到稳定 JSON，再执行 `python3 -m unittest -q test_solution.py` 验证正常路径与至少一个失败路径。代码默认仅使用 Python 标准库、Mock、SQLite 或本地小数据，不依赖网络、API Key 或收费服务。

验收不是“脚本没有报错”，而是输出必须与 `expected_output.json` 完全一致，测试必须覆盖本课工程判断。仓库根目录新增 `scripts/verify_detailed_lessons.py`，逐课检查文件合同、执行输出、单元测试和 JSON 可读性；最终要求 `40/40` 通过。详细版 manifest、HTML 索引和每份讲义都必须链接到该课代码。

## 架构与复用边界

采用混合架构。每课的 `solution.py` 保留本课可读、可修改的核心实现，不能只是调用一个不透明的通用函数；现有 `code/ai_copilot_course` 负责跨周稳定能力，如文档、检索、RAG、权限、状态流和评测。需要复用时，逐课代码显式导入该包，并在 README 说明依赖。这样可避免复制 40 份核心库，同时让课堂中的关键判断仍出现在当前课文件里。

`starter.py` 保留接口、示例输入和 TODO，但不会进入总验收；`solution.py` 提供参考实现；`test_solution.py` 是机器可运行的验收标准；`expected_output.json` 是演示的黄金输出。所有输出使用排序后的 UTF-8 JSON，禁止当前时间、随机数、外部网络和机器绝对路径，确保不同电脑重复运行一致。

## 错误处理与测试

每课至少测试一个成功路径和一个代表性失败路径，例如空输入、越权工具、危险 SQL、缺失证据、无效阈值、非法状态转换或发布门失败。失败必须是明确异常或结构化拒绝，不允许返回空字典、静默跳过或伪造通过。总验证器为每课设置超时，分别报告 `contract`、`run`、`expected` 和 `tests` 阶段，便于讲师定位。

发布前运行现有 11 项核心测试、20 份周级 solution 冒烟测试、40 课总验证器、链接检查和敏感信息扫描。通过后再更新质量报告并推送 GitHub。

