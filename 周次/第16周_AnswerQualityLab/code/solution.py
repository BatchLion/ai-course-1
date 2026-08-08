"""第 16 周离线参考实现。"""

from ai_copilot_course.answer_lab import Candidate, compare_candidates

def main():
    candidates = [Candidate("Prompt", lambda q: "请联系人工", 0.001), Candidate("RAG", lambda q: "退款在1–3个工作日到账", 0.004), Candidate("LoRA", lambda q: "退款意图", 0.008)]
    report = compare_candidates(candidates, [("退款多久", ["工作日"]), ("退款规则", ["退款"])])
    print(report)

if __name__ == "__main__":
    main()
