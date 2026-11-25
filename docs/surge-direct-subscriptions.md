# Surge 原生机场订阅

2026-11-25 用户要求三份私人 Surge 配置直接引用机场订阅，取消 Sub-Store。此方案只适用于 `rulemesh-surge-home.conf`、`rulemesh-surge-company.conf`、`rulemesh-surge-work.conf`，不改动 FlClash、Clash Mi iOS 或公开模板的订阅资产。

## 配置结构

- 七个可见 `✈️ 名称` 手动组分别使用机场的原生 Surge `policy-path`；格式参数必须来自已确认并实际验证的链接，不能直接把 Clash URL 当作 Surge URL。
- 美国、台湾、香港的逐机场子组继续引用对应机场的相同直属 URL，保留地区过滤器、测速参数和名称。Surge 的 AI、Crypto、香港券商父组继续使用 url-test 和显式子组成员；Microsoft 继续使用 select 并保留 DIRECT。
- 手动节点列表、全地区 smart 及六地区组通过 `include-other-group` 展开七个机场的实际节点，不再引用聚合订阅。业务父组仍保留嵌套子组候选，不做展开。
- 原生订阅可以返回节点片段或包含唯一 `[Proxy]` 节的完整 Surge 配置；这里只使用节点来源，不复制机场的 General、Host、Rule 或 MITM 内容。Clash YAML、URI/Base64 列表、HTML 错误页、空节点和外部可执行代理均拒绝。
- 原有更新周期和测速参数保持。更新入口为机场直属 URL，格式协商由 Surge 的 User-Agent 完成；节点类型必须由实际安装的 Surge 版本支持，Windows 检查不等于 Mac 原生加载成功。

## DNS 与业务边界

默认 `dns-server = 223.5.5.5, 119.29.29.29`、国内双 DoH、`use-local-host-item-for-proxy = false` 和 DNS 劫持保持。节点 server 使用默认国内解析，不再下载 Sub-Store 的 `proxy-node-domains`，也不维护容易过期的静态节点域名快照。

AI 的第一项 Host 专用海外解析、美国 DoH 出口，以及 GitHub Raw 的解析例外保留。在线检查提取本轮实际原生节点 server，拒绝命中 AI 域名规则或 GitHub Raw 海外 Host 例外的节点；出现冲突时先设计精确解析隔离，不能静默让节点 bootstrap 进入海外解析。

Crypto 台湾、日本入口、香港券商、Store 美国、Personal 家庭/公司同构及工作白名单边界保持。工作最终仍为 FINAL,REJECT，不因改订阅恢复 cn_direct 或 gfw 广谱入口。

## 迁移与验证

`tools/surge_direct_subscriptions.py` 以三份 Surge 的机场组为订阅清单，先断言三份直属清单完全一致，再进行 DIRECT、Surge User-Agent 的并发下载。每请求 10 秒、连接 5 秒、总预算 60 秒；只对网络失败在剩余预算充足时短重试一次。正文与凭据只在内存解析，输出只有机场名、HTTP 状态、节点数、配额、到期及固定诊断。

完整检查同时保留原有 Mihomo 订阅闸门，并新增原生 Surge 闸门。不同格式可能返回不同节点数或缺失配额头，分别报告，不能从缺失值推断永久有效。

需要迁移或轮换地址时，在公开仓库外准备完整的 provider → 已确认 Surge URL 映射 JSON，再执行：

```powershell
.\.venv\Scripts\python.exe -B -X utf8 tools/surge_direct_subscriptions.py --migrate '<公开仓库外的原生订阅映射.json>'
powershell -ExecutionPolicy Bypass -File tools/check.ps1
```

映射的七个键对应现有 provider ID，低调仍为 `diidao`。三份文件全部预检后才请求订阅；所有格式、过滤及 DNS 检查通过才写入。迁移前保存私人逐字节备份，之后按私人仓库流程提交、推送并核对远端。

节点下载、静态分组与 DNS 检查、Mac 上 Surge 原生加载、节点存活及真实业务 DNS 出口分别报告。没有生产设备时不宣称已导入或已生效，也不自动重载客户端。

只读监控的 `audit_profile` 仍记录历史海外全局 DNS 和节点 DOMAIN-SET 特征；直属模式缺少 DOMAIN-SET 是预期结果，这些旧特征尚未适配本模式，不能据此恢复 Sub-Store 或认定节点解析失败。监控运行副本与生产设备验证不在本次 Windows 配置迁移内。

## 原生提示项与防回归

机场的 `[Proxy]` 可能包含内置 DIRECT/REJECT 别名，以及指向回环或未指定地址的 SS 提示项。它们不是可用机场节点，既不能计入节点数量，也不能成为机场手动组或全地区组的出口。迁移器在原套餐占位过滤器之前追加这些实际提示名称的精确负向过滤，不排除真实节点。区域过滤仍须拒绝这些提示项。

直接把原生订阅当作纯代理列表曾导致内置 DIRECT 被误判为损坏节点、不同机场的相同回环提示被误判为真实节点重名。现在先识别提示项，再验证真实代理和名称冲突；脱敏回归覆盖 DIRECT 别名、回环提示、完整配置、错误格式、重名、DNS 冲突和末文件预检失败不部分写入。

网络检查只运行一次有界流程，不把临时连接失败固化成机场规则。订阅响应不得为调试落盘；诊断只保留固定错误类型和白名单汇总。多文件补丁须先核对全部实际锚点；工具报错后核对工作区状态，不能推断补丁已部分生效。
