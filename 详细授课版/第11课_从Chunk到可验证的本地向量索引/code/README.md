# 第11课配套代码：可验证的本地向量索引

本实验用二维向量演示完整检索边界：source/config 双指纹校验、权限和 category 预过滤、有限数与维度检查、稳定 Top-K 排序。

## 运行与测试

    python3 solution.py
    python3 -m unittest -q test_solution.py

输出含结果和过滤前后候选计数，并与 expected_output.json 完全一致。

## 观察点

- stale source/config 在搜索开始前失败。
- access_level 与 metadata_filter 在读取向量、计算分数前生效。
- 未知 access 默认返回空，不扩大权限。
- 分数降序、chunk_id 升序保证相同输入顺序稳定。

## 故障注入

fixture 的 internal-bad 向量含 NaN 且维度错误。public 查询不会读取它；internal 查询会明确报 invalid vector。这一对照直接证明过滤时机。

## 与讲义和实验的对应

对应“索引指纹、权限边界、精确 Top-K 与确定性排序”。guided lab 的合法过滤字段、候选计数、未知权限和受限坏向量测试均已落地。
