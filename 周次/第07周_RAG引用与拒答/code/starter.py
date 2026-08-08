"""第 07 周 Starter：RAG 链路：证据引用、拒答策略与可运行 Web Demo
+
+完成 TODO 后，运行方式见同目录 README.md。
+"""
+
+def main() -> None:
+    # TODO 1: 建立本周最小输入与可复现样例。
+    # TODO 2: 实现核心路径：grounded generation：回答范围受检索上下文约束，检索外知识默认不补写 / citation integrity：引用 ID 必须来自当前 trace 的 retrieved chunks / answerability：无证据、证据不足、证据冲突分别记录明确状态 / untrusted context：文档内容是数据而不是系统指令，不能覆盖回答规则。
+    # TODO 3: 加入失败处理、断言或评分证据。
+    raise NotImplementedError("请完成第 07 周课堂任务")
+
+
+if __name__ == "__main__":
+    main()
+