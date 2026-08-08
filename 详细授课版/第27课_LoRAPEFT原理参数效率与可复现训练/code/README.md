# 第27课配套代码：LoRA/PEFT 机制 Toy

这是纯 Python 矩阵示例，用 `W x + (alpha/r) B A x` 说明冻结基础权重和低秩增量，并生成 adapter manifest。它**不是**真实语言模型训练，也不能作为 LoRA 效果证据。

## 运行与测试

```bash
cd "详细授课版/第27课_LoRAPEFT原理参数效率与可复现训练/code"
python3 solution.py
python3 -m unittest -q test_solution.py
```

预期输出见 `expected_output.json`：前向结果为 `[1.3, 1.7, 3.6, 4.0]`，基础矩阵保持不变，adapter 参数为 12、基础矩阵参数为 32。

## 代码—讲义对应

- `lora_forward`：冻结 W、低秩 A/B 与 alpha/r 缩放。
- `parameter_counts`：`r(d+k)` 与 `dk` 的参数量比较。
- `validate_config`：rank、alpha、dropout 和 target_modules 校验。
- `adapter_manifest`：base revision、模板、数据哈希、seed 与配置绑定。
- `teaching_boundary`：明确 toy 不等于真实 PEFT checkpoint。

## 故障注入

把 `target_modules` 改为不存在的层；令 B 的列数不等于 rank；令 dropout=1；或改 base revision 后尝试复用 manifest。测试分别覆盖目标层、形状和冻结权重不变量。

要做真实训练，需另行安装并锁定 Transformers/PEFT、准备 GPU 或验证过的预计算 checkpoint，再按 manifest 复跑；本目录刻意保持离线和标准库边界。
