# 第03课配套代码：Web 分层、异常边界与幂等

本目录用纯函数模拟 route/service/provider 三层，可离线验证200、400、502、安全500以及 request_id 幂等，再把相同服务接到任意 Web 框架。

## 运行与测试

    python3 solution.py
    python3 -m unittest -q test_solution.py

输出展示同一 request_id 的首次请求与重复请求；第二次不再调用依赖，完整结果与 expected_output.json 一致。

## 观察点

- DomainError 携带稳定 code；502使用后端白名单文案，不回显供应商异常。
- handle_request 是最终协议边界，未知异常也映射到安全 internal_error/500。
- 幂等规则位于 AssistantService，不在 route。
- 缓存返回副本，调用方不能污染保存状态。

## 故障注入

测试分别注入含假密钥的 dependency_unavailable 和含假密码的 RuntimeError。响应只能包含白名单字段与安全文案；异常详情应留给内部日志，而不是浏览器。

## 与讲义和实验的对应

对应“分层脚手架、错误分类、HTTP 边界和 request_id 幂等”。成功、输入失败、依赖失败和未知程序错误四条路径均可机器断言。
