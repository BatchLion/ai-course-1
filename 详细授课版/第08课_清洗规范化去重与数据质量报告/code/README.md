# 第08课配套代码：清洗、质量报告与去重

本实验把 Unicode/空白清洗、异常缩减检测和内容去重放在一个可复算流水线中。原始 source_uri 不被覆盖，重复项仍能追溯到首个文档。

## 运行与测试

    python3 solution.py
    python3 -m unittest -q test_solution.py

输出包含三条文档记录，并与 expected_output.json 完全一致。

## 观察点

- NFKC 统一兼容字符，标点语义和段落边界仍然保留。
- clean(clean(text)) 与 clean(text) 相等。
- 清洗后缩减超过60%只标 quality_flag，不伪装为正常数据。
- duplicate_of 和 duplicate_source_uri 保留原来源映射。

## 故障注入

向文本加入大量控制字符可触发 excessive_shrink；传入非字符串会抛 TypeError；把全角/半角空格版本作为两份文档，可验证清洗后去重。

## 与讲义和实验的对应

对应“规范化边界、幂等、质量门与可追溯去重”。guided lab 的幂等断言、60%阈值和 duplicate_of 映射均成为机器测试，而非口头检查。
