# 第09课配套代码：可逆位置与 Heading-aware 分块

本实验解析 Markdown heading_path，并只在同一非空标题路径内合并短块。chunk text 永远直接取自原文 position 半开区间，因此多空行和原始空白不会被悄悄改写。

## 运行与测试

    python3 solution.py
    python3 -m unittest -q test_solution.py

输出与 expected_output.json 完全一致；重复运行的ID、顺序、路径和位置保持稳定。

## 观察点

- 连续两个或更多换行只用于识别边界，合并后保留原始分隔符。
- 每个 chunk 都满足 text == source[start:end]。
- 短块只有在 heading_path 相同且非空时才允许合并。
- heading_path、min_size和chunker_version都进入metadata与稳定身份。

## 故障注入

测试使用三个连续换行，防止把规范化文本误称为原文切片；相邻的 # A 与 # B 证明短块合并不能跨标题；两份文档共同运行证明不能跨doc_id。

## 与讲义和实验的对应

对应“结构边界、短块合并、引用定位和稳定身份”。工作坊要求的同doc、同heading、位置正确及策略参数证据均为可执行断言。
