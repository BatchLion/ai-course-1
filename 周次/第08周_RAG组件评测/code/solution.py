"""第 08 周离线参考实现。"""

from ai_copilot_course.evaluation import EvalCase, run_evaluation

def answer(question):
    if "火星" in question: return ("资料不足", [], True)
    return ("退款在1–3个工作日到账", ["policy.md"], False)

def main():
    cases = [EvalCase("ok", "退款多久", ["工作日"], "policy.md"), EvalCase("refuse", "火星运费", [], None, True)]
    print(run_evaluation(cases, answer))

if __name__ == "__main__":
    main()
