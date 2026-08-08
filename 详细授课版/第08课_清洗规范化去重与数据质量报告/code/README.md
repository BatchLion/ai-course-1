# 第08课配套代码：清洗、血缘、质量门与去重

本实验区分源证据与清洗产物：original_text 和 source_content_hash 保持不变，clean_text 与 clean_content_hash 表达规范化结果。异常记录不会覆盖原文，也不会默认进入后续索引。

## 运行与测试

    python3 solution.py
    python3 -m unittest -q test_solution.py

输出包含三条可对账记录，并与 expected_output.json 完全一致。

## 观察点

- source_content_hash 始终是原文UTF-8字节哈希；clean_content_hash 只表示清洗结果。
- clean(clean(text)) 与 clean(text) 相等。
- 清洗为空或长度缩减超过60%时，quality_rules记录规则且 admitted=false。
- 只有通过质量门的首个文档才能成为重复项canonical。

## 故障注入

向文本加入大量控制字符会命中 length_reduction_gt_60_percent；输出仍保留原文和双哈希，但该文档不得进入准入集，也不能成为其他文档的duplicate_of目标。

## 与讲义和实验的对应

对应“幂等清洗、原文血缘、异常报告和质量门”。异常项含doc_id、比例、规则、源位置与源哈希，重复映射保留canonical source_uri。
