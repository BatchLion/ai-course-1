# 第10课配套代码：Metadata 契约与资产画像

本实验从 chunk 列表复算数量、长度分位数、文档覆盖率与 access_level 分布，并建立“缺失或非法权限默认拒绝”的索引准入门。

## 运行与测试

    python3 solution.py
    python3 -m unittest -q test_solution.py

标准输出是可机器消费的资产报告，与 expected_output.json 完全一致。

## 观察点

- 小样本分位数明确使用 inclusive 方法。
- document_coverage 的分母是预期文档集合，而不是已有文档。
- 异常权限保留 chunk_id 便于下钻，不被自动改成 public。
- admission_list 只返回三种合法 access_level 的块。

## 故障注入

传入空 chunks 或空 expected_docs 会显式失败；删除 c4 的 access_level 可看到它进入异常清单且不进入 admitted_chunk_ids。

## 与讲义和实验的对应

对应“Metadata 是过滤契约、资产画像与索引准入”。guided lab 的允许值扫描、分级计数、异常清单和不修改原 chunks 四项要求都有测试证据。
