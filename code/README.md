# 贯穿 20 周的 AI Copilot 教学代码

默认实现只依赖 Python 标准库，因此没有 API Key、没有 GPU、没有网络时仍可完整演示和批改。真实模型、FastAPI/Streamlit、LangGraph、PEFT 等内容在对应周作为可选扩展接入，核心业务边界不变。

## 快速验证

```bash
python3 -m unittest discover -s tests -v
python3 -m ai_copilot_course.cli "退款需要多久？" --json
```

## 教学原则

- Mock 与生产适配器共用同一接口。
- 从第 2 周起统一使用 `run_id` / `trace_id`。
- 工具和 SQL 默认最小权限、输入校验、只读执行。
- 测试集、失败案例和运行记录逐周累积，不重复起炉灶。
- Toy LoRA 用于解释低秩适配的数学结构，不替代真实 PEFT 实验。
