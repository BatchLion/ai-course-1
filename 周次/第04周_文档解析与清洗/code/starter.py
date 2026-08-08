"""第 04 周 Starter：文档解析与数据清洗：构建可追溯的 parsed_docs.jsonl
+
+完成 TODO 后，运行方式见同目录 README.md。
+"""
+
+def main() -> None:
+    # TODO 1: 建立本周最小输入与可复现样例。
+    # TODO 2: 实现核心路径：canonical document contract：doc_id、source_uri、title、text、mime_type、metadata、content_hash、parse_status、errors / loader registry：新增格式只注册新 loader，不修改所有调用方 / data lineage：任何 parsed 文本都能反查源文件与处理版本 / fail per document：单个坏文件进入 rejected，不应让整个批次丢失。
+    # TODO 3: 加入失败处理、断言或评分证据。
+    raise NotImplementedError("请完成第 04 周课堂任务")
+
+
+if __name__ == "__main__":
+    main()
+