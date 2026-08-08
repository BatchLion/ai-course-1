# 第31课配套代码：白名单盲包与私有映射

公开盲包不再复制候选原记录，而是严格投影八个评分字段。候选名、原始 `trace_id`、provider/model 元数据只保存在隔离的私有 mapping；公开包使用与候选身份无关的 `trace_ref`，解盲后再回连证据。

## 文件

- `starter.py`：共同合同、公开字段白名单和私有映射 TODO。
- `solution.py`：确定性顺序、position、标准错误记录、白名单投影和泄漏检查。
- `test_solution.py`：覆盖复现、答案自报身份、任意模型元数据/Trace 隔离及错误候选保留。
- `expected_output.json`：稳定盲化证据。

## 运行与验证

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
python3 -c 'import json,subprocess; assert json.loads(subprocess.check_output(["python3","solution.py"])) == json.load(open("expected_output.json")); print("OUTPUT_OK")'
```

stdout 会证明公开字段集合严格固定、真实 Trace 未进入盲包、映射可复现且错误候选未被过滤。

## 故障注入

- 在候选记录加入 `model_id/provider/config`：这些字段必须被白名单丢弃。
- 在答案中直接写候选名：合同应拒绝。
- 让候选超时：公开包保留 `status=error` 和稳定 `error_code`，但不暴露真实候选或 Trace。

## 讲义对应点

排序后按 seed+case_id 排列保证可复现；`position` 支持顺序效应分析；私有 mapping 隔离解盲信息；公开行仅含评分所需字段，符合“匿名化与随机顺序”。

这不是密码学匿名化。真实盲评还应审查答案文风、自报模型、引用路径和其他侧信道，并限制私有 mapping 的访问与留存。
