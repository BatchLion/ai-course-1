# 第34课配套代码：服务端 Trace 与低敏安全审计

策略门按规范化动作、目标域名、来源信任和数据标签决策；缺失或非法字段默认拒绝。审计关联键由服务端传入，忽略请求伪造的 `trace_id`。所有可记录字段只写规范化值，非法值只留下长度和 SHA-256 摘要。

## 文件

- `starter.py`：字段规范化、策略门和低敏审计 TODO。
- `solution.py`：默认拒绝、高影响确认、服务端 Trace 和安全摘要。
- `test_solution.py`：覆盖合法确认、间接注入、秘密逐字段注入、非法字段摘要存在性、伪造/非法 Trace。
- `expected_output.json`：稳定安全报告摘要。

## 运行与验证

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
python3 -c 'import json,subprocess; assert json.loads(subprocess.check_output(["python3","solution.py"])) == json.load(open("expected_output.json")); print("OUTPUT_OK")'
```

预期恶意外发被拒绝、合法高影响动作要求确认、缺信任标签被拒绝；请求中的伪造 Trace 和假秘密不会进入审计。

## 故障注入

测试将假秘密分别放入 action、target、trust、labels、payload 和请求 trace_id。合法枚举正常记录；action、target、trust 和 labels 的非法值都必须存在 `chars` 与截断 SHA-256 摘要，但不得保留原文；payload 与请求 trace_id 不是审计输出字段，服务端 Trace 必须满足固定格式。

## 讲义对应点

服务端 Trace 和字段 Schema 明确信任边界；文档 payload 永远不是授权；allowlist、默认拒绝和确认体现最小权限；稳定 reason 与低敏 audit 可进入安全回归集。

本示例不是通用 DLP。生产系统仍需身份认证、对象级授权、审批身份绑定、重定向/DNS 防护、内容分类、留存控制和独立红队验证。
