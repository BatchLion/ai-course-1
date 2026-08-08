"""第22课练习起点：完成安全事件、检查点与重放。"""

REASON_CODES = {"PLAN_READY", "TOOL_STARTED", "TOOL_SUCCEEDED", "TOOL_TIMEOUT", "ANSWER_READY", "RUN_COMPLETED"}
ALLOWED_DETAIL_KEYS = {"action_id", "intent", "policy_days", "policy_id", "result_code", "tool"}


def emit_event(events, *, run_id, node, status, reason_code, details=None):
    # TODO: 拒绝自由文本 reason_code，执行字段白名单与脱敏，再添加稳定序号/时间。
    raise NotImplementedError("实现安全事件写入")


def replay_events(store, checkpoint_id):
    # TODO: 从不可变检查点加载事件，保留时间戳并打 replay 标记。
    raise NotImplementedError("实现检查点重放")


def validate_trace(events):
    # TODO: 验证连续序号、单一 run_id、允许字段和 action/result 配对。
    raise NotImplementedError("实现事件不变量")


if __name__ == "__main__":
    print("TODO: 完成后运行 python3 solution.py 对照 expected_output.json")
