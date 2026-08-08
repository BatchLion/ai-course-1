# 第09课配套代码：稳定分块与引用位置

本实验把文档逐个分成段落块，记录 start/end 半开区间，并将短标题与合法相邻正文合并。chunk_id 由文档、策略版本、参数和位置共同决定。

## 运行与测试

    python3 solution.py
    python3 -m unittest -q test_solution.py

输出应与 expected_output.json 完全一致；重复运行的 chunk_id、顺序和位置保持稳定。

## 观察点

- chunk_documents 从不先拼接多份文档，因此合并不可能跨 doc_id。
- 短块优先与同文档后继段落合并，末尾短块才并入前块。
- position 可直接从原始文本切片复原 chunk 文本。
- min_size 和 chunker_version 都进入身份与 metadata。

## 故障注入

传入 min_size=0 或缺少 doc_id 的文档会显式失败。构造两份都以短标题开头的文档，可用测试证明合并不会穿越文档边界。

## 与讲义和实验的对应

对应“分块目标、边界/重叠、稳定身份与引用定位”。guided lab 的短标题碎片修复、不跨文档和同配置 ID 稳定已转为五项可执行测试。
