# 第03课配套代码：Web 分层、异常边界与幂等

本目录不启动真实 Web 服务器，而是用纯函数模拟 route/service/provider 三层。这样可以离线验证 HTTP 状态映射、安全错误体以及 request_id 幂等，再把相同服务接到任意框架。

## 运行与测试

    python3 solution.py
    python3 -m unittest -q test_solution.py

输出展示同一 request_id 的首次请求与重复请求。两次业务结果一致，第二次 cache_hit=true，client_calls 保持为1。

## 观察点

- DomainError 只携带稳定 code 与可公开文案。
- 未知 code 固定映射为安全的 internal_error/500。
- 幂等规则位于 AssistantService，而不是 route。
- 缓存返回副本，调用方修改结果不会污染保存状态。

## 故障注入

把输入改为空白可得到400；直接调用 to_http_error 传入未知 code 可验证500响应不泄露内部细节；同一 request_id 使用不同文本可验证不会发生第二次模型调用。

## 与讲义和实验的对应

对应“分层脚手架、异常分类、HTTP 边界、request_id 幂等”。guided lab 的原子持久化在本地字典中以最小形式演示；并发一致性仍是 README 明示的生产扩展点，课堂可进一步替换为带唯一键的数据库。
