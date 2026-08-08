# 第36课配套代码：可访问、可离线的静态作品集

本目录把 `projects` 数据渲染成真正的静态 HTML，而不是依赖 JavaScript 才出现的卡片。构建器先验证字段长度、安全相对 URL 和目标存在性，再进行 HTML 转义并输出语义 landmark、可聚焦链接和流式网格。

## 文件

- `starter.py`：URL 防护、卡片渲染和整站构建 TODO。
- `solution.py`：三张项目卡、离线 CSS、安全链接与断链门。
- `test_solution.py`：覆盖正常页面、危险/断链 URL、HTML 注入转义和无站外资产不变量。
- `expected_output.json`：页面结构摘要和故障注入结果。

## 运行与验证

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
python3 -c 'import json,subprocess; assert json.loads(subprocess.check_output(["python3","solution.py"])) == json.load(open("expected_output.json")); print("OUTPUT_OK")'
```

预期三张 `<article>`、四类语义 landmark、无 `<script>`、无 HTTP(S) 资产，并拒绝 `javascript:` URL。

## 故障注入

- 将 `case_url` 改成 `javascript:alert(1)`、绝对路径或站外地址。
- 加入不存在的 `cases/missing.html`。
- 把标题改成 `<img onerror=...>`，观察输出只包含转义文本。
- 将 CSS 改成固定 420px 宽度，再用浏览器在 360px 检查横向滚动。

## 对应讲义知识点

1. `demo_projects` 与模板分离：内容、数据与表现分离。
2. landmark、标题层级、普通链接和 skip link：语义 HTML 与键盘路径。
3. `auto-fit/minmax/min(100%,...)`：响应式与流式布局。
4. 核心内容直接存在 HTML、无外部依赖：Progressive Enhancement 与静态合同。

## 浏览器验收

本单元测试验证静态合同，不能替代视觉与辅助技术验收。授课时还应在 360/1280 宽度查看滚动、只用 Tab 检查焦点顺序、禁用 CSS/JavaScript复核阅读顺序，并使用浏览器可访问性树检查名称与 landmark。
