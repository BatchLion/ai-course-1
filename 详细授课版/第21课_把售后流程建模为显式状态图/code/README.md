# 第21课配套代码：可恢复状态图

本目录实现真正可保存和加载的 checkpoint，并覆盖安全默认路由、工具超时有限重试、等待批准中断、恢复后执行、拒绝转人工及副作用幂等。不是只给最终状态计算一个哈希。

## 运行与测试

```bash
cd "详细授课版/第21课_把售后流程建模为显式状态图/code"
python3 solution.py
python3 -m unittest -q test_solution.py
```

稳定输出见 `expected_output.json`：第一次工具超时后重试成功，流程停在 approval checkpoint；从该 snapshot 恢复并批准后只产生一笔退款。未知意图安全进入 `human_review`。

## 代码—讲义对应

- `CheckpointStore`：内容寻址、深拷贝保存与恢复。
- `classify/retrieve/draft`：条件路由、证据与审批中断。
- `run_graph`：步数预算、每步 checkpoint 和安全未知状态。
- `MockTools.execute_refund`：业务 operation ID 幂等；同一 pending checkpoint 重放仍只有一次副作用。
- `apply_approval`：批准继续、拒绝转人工。

## 故障注入

设置 `failures_before_success=1` 验证有限重试；设为 99 验证预算耗尽转人工；在 waiting approval 时模拟进程退出并从 store.load 恢复；对同一 checkpoint 批准两次，refund count 仍为 1。

内存 store 用于离线教学；生产需持久化数据库、乐观锁和事务性 outbox，但状态与测试不变量保持相同。
