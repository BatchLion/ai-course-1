# 第02课配套代码：结构化输出与真实 CLI 合同

本实验实现“模型原始文本 → 字段级校验 → 业务对象 → json/text 渲染 → 原子写文件”的单向链路。argparse 负责参数协议，两种格式共享一次模型调用和同一个已验证对象。

## 运行与测试

    python3 solution.py
    python3 solution.py --format text
    python3 solution.py --format json --output result.json
    python3 -m unittest -q test_solution.py

默认命令的标准输出应与 expected_output.json 完全一致。

## 观察点

- --format 使用 choices；非法值由 argparse 返回退出码2。
- parse_reply 分开报告语法、顶层类型、字段、列表项和枚举错误。
- run_once 只调用模型一次，再选择 renderer。
- 只有验证和序列化全部成功后，write_atomic 才替换目标文件。

## 故障注入

测试把 Mock 输出改成畸形 JSON，并预先创建旧结果文件。CLI 返回1、错误写入 stderr，旧文件保持不变。把 format 改成 xml，可观察稳定退出码2。

## 与讲义和实验的对应

对应“结构化输出、CLI 参数/退出码与 AI Coding 闭环”。JSON 可再次读取，text 与 JSON 使用相同字段，失败不会产生半写入或伪成功文件。
