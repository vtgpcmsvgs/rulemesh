# 微信与 QQ 强制直连

2026-12-21 用户要求微信与 QQ 全部流量直连，并授权优先保护。源规则统一维护在 `rules/direct/wechat_qq_direct.list`，构建为 Surge RULE-SET 与 Mihomo classical；`cn_social_direct` 通过 INCLUDE 保持旧入口兼容。

新入口固定在 AI 前，私人桌面仍保留最前方的 SOCKS5 7898 专用入口。普通入站中微信、QQ 主进程及专用子进程无论访问哪个目标都走 DIRECT，包含 TCP、UDP、纯 IP 和第三方图片/CDN。目的地域名保护覆盖 qq.com、qpic、qlogo、gtimg、微信支付、小程序等；不增加通用 QQBrowser/WebView 进程、腾讯云共享后缀、腾讯 ASN 或宽泛关键词。应用内打开海外网页也会直连，这是本次“全部流量”的取舍。

七份原有模板/主配置与派生 iOS 同步新入口。iOS 无进程识别，域名保护可用；未知第三方目的地仍按普通规则处理，不能宣称 iOS 已实现应用级全流量识别。工作版只扩展本次明确授权的微信/QQ 范围，最终仍 REJECT。

Mihomo 保留默认国内双 DoH，将上述业务域名加入 blacklist `fake-ip-filter`，返回真实 IP，其他域名继续 fake-ip。Surge 使用自身的 `always-real-ip`，同时列出域名本身和子域，不移植 Mihomo 字段。AI 与安卓 Google DNS policy、节点 bootstrap 保持原基线。

本次 Windows 现场发现：导入原文有完整规则，但选中的脚本扩展重写 `config.rules`，只留下少量专用规则与 `MATCH,GLOBAL`。文件修复后仍须检查生成配置和控制器 `/rules`；源文件规则数量不能代替运行态。`tools/wechat_qq_direct.py` 的 `protect_script` 在原脚本返回之后前置源规则展开的 DIRECT 条目并补齐真实 IP 过滤，保留其他规则、组和监听器。带不完整或重复标记的脚本拒绝更新；回归通过 Node 执行真实 JavaScript 验证，覆盖脚本覆盖、未知目的地、图片 CDN 与无关流量。

常规维护先构建，再派生 iOS，执行 `tools/check.ps1`。`check_performance_baseline.py` 同时检查新入口顺序、唯一 DIRECT 目标、provider 路径与真实 IP 域名完整性；不能为此前置例外放宽其他 AI、地区或工作白名单保护。

顺序回归按 `RULE-SET` 身份定位 AI；新增优先入口后，固定交换第 0、1 项只会交换专用入站与聊天入口，不能再用它证明 AI 顺序闸门。回归分别覆盖两种错序，避免仅因规则下标变化失效。

现场操作前在仓库外备份私人配置、导入原文、当前脚本和生成配置。只修改当前 profile 使用的脚本，更新导入原文并重新加载后核对实际 `/rules`、DNS 查询返回是否为真实 IP、图片请求的 DIRECT 连接及新增返回字节。只关闭本次捕获到的微信/QQ 旧代理连接，保留其他连接；图片业务需在应用中重新加载确认，公共图片下载不能代替聊天里的实际图片验收。

FlClash 内核的 HTTP 全量配置重载与客户端界面重载不等价。本次重载后发现本地代理端口归零，已按实际生成配置用 PATCH 恢复并复核；后续必须在任何 API 重载后核对 mixed/socks 端口、TUN、进程匹配与其他常规字段。只有 `/rules` 正确不能算重载成功。连接表空闲时 `connections` 可能为 null，诊断按空列表处理并在测试请求保持连接时采样。

Windows 本次复测两份 gtimg 图片均 HTTP 200、有完整图片返回，活动连接从原 GLOBAL 改为 DIRECT；QQ 媒体、qpic、gtimg、微信资源 DNS 查询均有真实 IPv4 返回。用户另行确认原先失败的图片已恢复。国内 DNS 的配置与实际解析均已核对，未独立抓包证明 DoH 的物理网络出口，不能扩大为所有设备 DNS 验收。

没有设备的 Android/iOS/Surge 只报告配置与静态检查，不能写成设备生效。完整跨设备验收仍由 `tools/check_task_acceptance.py --settings <仓库外设置>` 执行；设备不可用应明确失败，不复用历史报告。
