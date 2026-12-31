# Surge 工作路由白名单约定

工作版通过已有的 `region/multi/ai_relay` 规则放行 `needtoken.shop` 及其子域名，走“海外AI/中转站”，沿用默认国内 DNS。

工作版沿用已有支付入口，允许 `stripe.network`、`stripecdn.com`、`stripefeedback.com` 及子域随 `stripe.com` 走“支付与虚拟卡”。其他未命中白名单的请求仍由 `FINAL,REJECT` 拒绝。

2026-12-22 支付与券商修订：`region/multi/payment_crypto` 改名为 `region/multi/payment_services`（支付、加密支付、虚拟卡卡台），provider 为 `multi_payment_services`，绑定“支付与虚拟卡”；新增用户指定五个卡台域名。“香港券商”改为“国际券商”，客户端入口改用 `region/multi/international_brokers` / `multi_international_brokers`，INCLUDE 旧香港入口并增加美、日、韩各五家主要券商。两个父组均为可见 select，按香港、台湾、日本、韩国、新加坡、美国顺序展示六地区候选，默认香港且无 DIRECT，不带测速字段。同步公开模板与六份私人配置，iOS 从桌面重派生；安卓既有香港 select、AI/Crypto 地区、国内默认 DNS 与工作最终 REJECT 保持。工作仅授权本次支付/券商扩展。本条取代下文支付走节点选择、券商固定香港/逐机场候选的旧约定；维护及官方域名依据见 docs/payment-brokers.md。

2026-12-21 业务组与规则命名以 [当前业务路由修订](service-groups-refactor.md) 为准；仅重绑既有范围，不新增工作白名单入口。

2026-11-07 当前修订：全部六份私人配置取消美国链式代理，直接使用机场美国节点。AI 的候选为逐机场美国自动组（美国-724、美国-kuibenvpn 等，低调显示美国-didiao、provider id 仍为 diidao）；Mihomo/iOS 的 AI 为 select，Surge 的 AI 保留 url-test 并显式引用这些子组。Microsoft 复用同一套美国子组并保留 DIRECT，Store 跟随 Microsoft，六地区菜单的美国使用普通机场地区自动组。移除 SOCKS5 落地、美国线路入口、六个地区接入组、拨号字段、专用 UDP 拒绝及 x-rulemesh-us-chain 登记。Crypto 台湾、香港业务、日本入口、默认国内 DNS 和工作最终 REJECT 不变；设备验收保持 Wi-Fi，验证真实美国机场业务与 DNS，不固定旧购买 IP。 现行设计见 [美国机场节点方案](us-airport-direct-20261107.md)。

2026-09-16：撤销阿里设备条件代理；新增的 `cn_services_direct` 仅精确放行国内 DNS 端点及新华三。WPS 按 2026-09-18 修订统一直连，Store 专项跟随 Microsoft并位于既有更新拒绝之后；不改变最终 REJECT，不新增通用国内放行。详见[出口修订](scoped-egress-repair.md)。

仅适用于私有 `rulemesh-surge-work.conf`。它长期独立于两份 Surge Personal、两份 Mihomo 与公开模板；不得为了统一模板取消白名单。

## 当前放行边界

用户最新性能要求适用于已允许的连接，详见 [性能基线](performance-baseline.md)。固定工作电脑仍执行 `FINAL,REJECT`，保留既有设备条件，公开文档不得记录真实源地址、设备标识、订阅或 MITM。

1. AI（含 Google AI）第一条规则固定美国。
2. 抖音和新增微信、小红书精选入口前置 DIRECT，不增加整个腾讯或中国通用白名单。
3. 日本明确访问例外、Crypto 台湾、国际券商六地区入口先于 Google 通用入口。
4. WPS 按 2026-09-18 修订统一直连，Store 专项跟随 Microsoft；Google、国际流媒体｜YouTube·Netflix等、Twitter、Telegram、Apple 使用 select，手动选择香港、台湾、日本、韩国、新加坡、美国六个地区 url-test 组；Apple 在六地区选项后追加 DIRECT。AI 与 Microsoft 按 provider 保留美国自动子组，Crypto 按 provider 选择台湾节点，国际券商与支付与虚拟卡手动选择六地区，AI、Crypto、国际券商、支付与虚拟卡不提供 DIRECT；Microsoft 父组使用 select，手动选择美国子组或 DIRECT。
5. 保留既有拒绝、设备条件、GitHub SSH/Raw/Core、1Password、订阅端点、Polygon/BSC RPC、DNS、LAN、系统时间和指定直连。
6. 其余连接最终 `FINAL,REJECT`。

AWS 地区 IP、链式 SOCKS5 和阿里系强制代理资产已删除，其他设备条件不扩大成全流量放行。阿里云 SSH 精确直连保留。

## 精确维护约定

- 不接入 `proxy/gfw`、`direct/cn_direct`、网易或哔哩哔哩广谱直连。Personal 的 Apple、Outlook、Notion、personal_priority、香港证券增强不复制进工作文件；既有 Store 入口跟随 Microsoft 且晚于更新拒绝。GoDaddy 通过 user_priority 使用节点选择，尊嘉仅由香港券商规则接管。
- WPS 保留显式 DIRECT 入口，早于 Google 广谱和最终拒绝。`zsxq.com`、`yikaiying.com` 的既有精确 DIRECT 继续保留。
- GitHub SSH carve-out、Raw 下载与 GitHub 观察项保留，Core HTTPS 和 1Password 合并到 general_proxy 精确入口；Webshare 网站通过住宅代理入口保留。AdsPower、ips5、AWS 地区 IP、链式代理和阿里系强制代理已删除。最终 REJECT 保持，GitHub 观察项不得去重掉。
- 订阅源只在私人目录维护，起止标记必须保留。`-Target surge` 同步浏览器自动代理例外和普通订阅更新 DIRECT；其他客户端不因共享源顺带改动。
- Polygon/BSC RPC 与 Crypto 同属台湾出站；1Password 等 general_proxy 既有白名单代理用节点选择。
- 阿里云 SSH 保留 TCP/22 内联兜底、远程 `DIRECT,no-resolve` 与指定控制面、出口探测直连；不扩展端口或恢复阿里云广谱放行。
- 系统时间继续 DIRECT；Windows/macOS 更新仍先受既有拒绝规则控制，放行后使用自动代理。禁止通过 skip-proxy 绕过 Apple 17/8 的规则判断。

## DNS 与运行时

普通业务采用国内双 DoH；AI 在 Host 中单独使用 Cloudflare DoH，并由独立 `region/us/ai_dns_us` 规则集走美国。保留 GitHub Raw 海外 Host 解析、节点 DOMAIN-SET bootstrap、hijack-dns、代理侧解析及加密 DNS 遵守出站。

小型 cn_dns_domains 引用可保留，不替换为性能型清单。DNS 解析本身不授予白名单放行。国内 DoH 端点显式 DIRECT，其他加密 DNS 入口保持白名单规则；Cloudflare 是 AI 解析美国例外，其余默认自动代理。

Surge Enhanced Mode 由客户端启用，profile 不写 dns-mode；保留 localhost.weixin.qq.com 精确回环例外、IPv4 与关闭额外 Wi-Fi 代理入口。GeoIP 改用 MetaCubeX 直接上游。

## 联动

每次修改白名单逻辑同步本文件、README、使用说明与私有配置；验证最终拒绝、精确放行、同步标记和地区例外。通用性能调整不授权扩大设备或业务范围。安装在 Mac 的只读监控遵守原有两阶段审批，不自动执行配置变更。

工作配置保留七个机场手动选择组；它们只提供策略界面入口，不授予新的流量放行。AI DNS 归并保持原有精确主机和规则位置；Personal 爱思规则不扩入工作白名单。


机场端点只按确认的用途精确放行：官网访问走既有自动组，订阅专用域名 DIRECT，共用域名仅浏览器进程代理、其他订阅连接直连。新增官网不会扩大为平台根后缀或广谱代理；最终仍为 FINAL,REJECT。

## 2026-09-25 可见业务入口

工作配置展示六个 select 与三个 url-test，只替换已放行业务的策略目标。YouTube 从原 Google 覆盖中提取专用域名并前置；Apple 仅承接原 macOS 更新入口，不接入 Personal 的 Apple 全域规则。更新拒绝、设备条件、GitHub 观察及 FINAL,REJECT 保持，DNS 变更不授予额外放行。详见 [业务组说明](service-groups-refactor.md)。

## 2026-09-27 策略组选择方式

2026-09-27 业务选择约定：Google、国际流媒体｜YouTube·Netflix等、Twitter、Telegram、Apple 使用 select，手动选择香港、台湾、日本、韩国、新加坡、美国六个地区自动组，Apple 另追加 DIRECT。六地区组均为 url-test，覆盖所有 provider 的对应地区节点。AI 与 Microsoft 共享“美国-provider”自动子组；Microsoft 在所有配置中使用 select，手动选择美国子组或 DIRECT；AI、Crypto 仅私人 Mihomo 父组使用 select，Surge 保留 url-test；Crypto 引用“台湾-provider”；国际券商与支付与虚拟卡在全部配置中使用六地区 select。这些子组均为 url-test，逐一对应机场来源；私人配置每个固定地区业务有七个子组。Surge 父组必须用显式成员名称，不能用 include-other-group 代替，否则会展开为节点列表。Surge 隐藏状态不作为功能验收条件；私人 FlClash 必须隐藏逐机场地区子组，见分组展示约定。DNS、规则顺序、Store 跟随 Microsoft，工作白名单边界保持。 本次只调整已有组的选择方式和候选名称，不新增工作规则、设备或流量放行。

2026-11-01：Twitter 从原 `global_media` 的五个专用域名提取到 `proxy/twitter`，前置绑定可见 `Twitter` 六地区选择组，默认香港。原媒体入口保留兼容；不新增域名范围、设备放行或 DNS 例外，最终仍为 FINAL,REJECT。
