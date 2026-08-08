# 第31课配套代码：共同任务合同与盲评包

本目录演示如何先统一候选输出合同，再生成可复现但不暴露候选身份的盲评材料。超时候选会以标准 `error` 记录保留，避免“过滤失败样本后只比较成功答案”的幸存者偏差。

## 文件

- `starter.py`：合同校验和匿名化 TODO。
- `solution.py`：确定性乱序、公开别名、内部映射指纹与身份泄漏检查。
- `test_solution.py`：覆盖正常盲化、答案自报身份失败、错误候选必须保留。
- `expected_output.json`：可逐字节复核的 stdout。

## 运行与验证

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
python3 -c 'import json,subprocess; assert json.loads(subprocess.check_output(["python3","solution.py"])) == json.load(open("expected_output.json")); print("OUTPUT_OK")'
```

预期 3 项测试通过。公开输出只出现 `candidate-A/B/C`；真实候选名只存在函数返回的内部 mapping 中，示例 stdout 只展示该映射的摘要指纹。

## 故障注入

1. 在某候选答案中写入候选名，构建器应返回 `identity_leak`。
2. 删除 `citations`，共同合同应在盲化前失败。
3. 把超时候选从输入删除，观察“所有候选保留”不变量失效。

## 对应讲义知识点

- `validate_candidate_record`：Common Task Contract。
- `_candidate_order` 与内部 mapping：匿名化、可复现随机顺序与可解盲性。
- `public_pack_is_blind`：最小泄漏检查；真实项目还应检查元数据、文本风格和模型自报身份。
- 错误记录保留：分层测试集与 Judge 边界，Judge 只评价合同内材料，不能替代合同测试。

## 教学建议

让两组分别持有公开包和内部 mapping：评分者在解盲前看不到身份，课程负责人可用相同 seed、case_id 和候选集合复现映射。强调这不是密码学匿名化；它解决评测流程偏差，不解决有能力攻击者的身份推断。
