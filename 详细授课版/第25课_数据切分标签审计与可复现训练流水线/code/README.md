# 第25课配套代码：可复现训练 manifest 与分类器 Adapter

本例用标准库实现一个小型 Multinomial Naive Bayes 基线，重点不是追求模型效果，而是让一次实验可验证：数据内容、全部 train/validation/test ID、每个 split 的内容哈希、标签映射、种子、模型配置、特征配置、代码版本、依赖锁和模型产物哈希全部进入 manifest；任何一项变化都会改变 `run_id`。

## 运行与测试

在本课 `code` 目录执行：

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
```

输出应与 `expected_output.json` 完全一致。测试覆盖成功训练与推理、测试集评估、概率和为 1、配置变更、全 ID 覆盖、split 泄漏/遗漏与 manifest 篡改。

## 代码—讲义对应

- `validate_dataset_and_splits`：训练前审计唯一 ID、三份非空切分、零重叠、全覆盖和标签集合。
- `train_model`：只读取 manifest 指定的 train ID；validation/test 绝不进入参数估计。
- `build_manifest`：生成内容寻址实验身份证，`run_id` 绑定模型、特征、数据、切分、代码和依赖。
- `validate_manifest`：根据当前数据和冻结配置完整重建，而不是只检查字段是否存在。
- `ClassifierAdapter`：无论后续换成 sklearn、Transformer 或远端服务，都维持 `label/probabilities/confidence/model_version/threshold_version` 合同。
- `evaluate`：只按冻结 test ID 逐样本输出，便于错误分析和后续公平比较。

## 故障注入

- 把 `T1` 同时加入 test，观察 `SPLIT_LEAKAGE`。
- 删除 `E3`，观察 `SPLIT_COVERAGE_MISMATCH`。
- 把 `alpha` 从 1.0 改成 2.0，确认模型产物哈希和 `run_id` 同时变化。
- 手工改 `code_version` 但保留旧 `run_id`，`validate_manifest` 会拒绝 provenance 不一致。

扩展到真实框架时，应将 Python 与包版本替换为锁文件哈希，并记录数据读取查询、容器镜像 digest、硬件/数值精度和最终 checkpoint digest；本课的标准库版本保持完全离线。
