# 第27课配套代码：LoRA 数学 Toy 与可验证 PEFT Manifest

本目录刻意保持纯标准库、完全离线。矩阵部分只解释 `W x + (alpha/r) B A x`、冻结基础权重和参数量；checkpoint 是固定教学字节，**不是训练过的语言模型，也不能作为效果证据**。工程部分则按真实 PEFT 扩展需要，提供完整预计算 manifest 和加载前兼容检查。

## 运行与测试

在本课 `code` 目录执行：

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
```

输出应与 `expected_output.json` 完全一致。测试覆盖低秩前向、基础权重冻结、目标层/形状失败、完整 manifest 字段、九类运行时不兼容和 checkpoint 内容篡改。

## 代码—讲义对应

- `lora_forward`：低秩增量和 `alpha/r` 缩放；输入基础矩阵不被修改。
- `parameter_counts`：比较 `r(d+k)` adapter 参数与 `dk` 基础参数。
- `adapter_manifest`：绑定基础模型与 tokenizer 的 ID/revision、PEFT/Transformers 版本、LoRA 参数、target modules、标签映射、prompt 模板、完整训练参数、seed、数据/切分哈希和 checkpoint SHA-256。
- `validate_manifest_compatibility`：加载前逐项比较真实运行时，任一不兼容都 fail closed。
- `load_adapter`：从传入内容重新计算 checkpoint 哈希，不能相信文件名或调用方声明。
- `teaching_boundary`：manifest 内也明确标注 toy，避免把数学演示误当训练产物。

## 故障注入

- 修改 base revision 或 tokenizer revision，观察明确的不兼容原因码。
- 调换 `label_mapping`、prompt 模板或 target modules，加载会拒绝语义不兼容 adapter。
- 修改一字节 checkpoint，观察 `CHECKPOINT_SHA256_MISMATCH`。
- 将 `dropout` 设为 1、rank 设为 0 或增加不存在的目标层，配置校验会在“训练”前失败。

扩展到真实训练时，用锁定的 Transformers/PEFT 环境替换 toy bytes，把保存后的 adapter 文件逐个哈希写入 artifact 清单，并在独立加载进程中执行同一套 compatibility tests；真实效果仍须在冻结测试集上评估。
