# 第07课配套代码：异构 Loader 与统一文档契约

本实验用内存 bytes 模拟本地文件，避免测试依赖机器路径。txt 与 md 通过显式后缀调度，Markdown 可读取有限 front matter，最后都转换为同一文档对象。

## 运行与测试

    python3 solution.py
    python3 -m unittest -q test_solution.py

输出分为 parsed 与 rejected；黄金结果保存在 expected_output.json。

## 观察点

- doc_id 基于 source_uri，content_hash 基于源字节，重复执行稳定。
- UTF-8 解码失败、未知格式、空正文和非法 front matter 都显式拒绝。
- metadata 只允许 title、tags、updated_at，tags 类型固定为字符串列表。
- front matter 不会重复出现在正文中。

## 故障注入

传入 .pdf、非法 UTF-8、没有结束分隔符的 front matter 或未知 metadata 字段，错误会进入 rejected 而不是静默 continue。

## 与讲义和实验的对应

对应“Loader registry、统一文档 Schema、稳定标识和显式 rejected”。guided lab 的 Markdown front matter、无 front matter 兼容与非法内容隔离都有独立测试。
