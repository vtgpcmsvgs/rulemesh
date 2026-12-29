# Surge 使用说明

“海外云服务器”使用 `region/multi/overseas_cloud.list`，在海外 AI 后匹配，手动选择香港、台湾、日本、韩国、新加坡、美国，默认香港。普通 DNS 沿用国内双 DoH。适用于公开模板和 Personal；域名清单见 `rules/region/multi/overseas_cloud.list`。

「机场｜动态IP·住宅代理」供机场网站、动态 IP 和住宅代理等服务独立选择香港、台湾、日本、韩国、新加坡、美国，默认香港。工作配置使用原住宅代理清单及已登记的私人端点。详见 [代理服务规则](proxy-services.md)。

Stripe 的风控、静态资源与反馈请求随主站走“支付与虚拟卡”。更新 `payment_services.list` 后，可在请求列表中核对 [Stripe 相关域名](payment-brokers.md)的新连接。

2026-12-22 支付与券商修订：`region/multi/payment_crypto` 改名为 `region/multi/payment_services`（支付、加密支付、虚拟卡卡台），provider 为 `multi_payment_services`，绑定“支付与虚拟卡”；新增用户指定五个卡台域名。“香港券商”改为“国际券商”，客户端入口改用 `region/multi/international_brokers` / `multi_international_brokers`，INCLUDE 旧香港入口并增加美、日、韩各五家主要券商。两个父组均为可见 select，按香港、台湾、日本、韩国、新加坡、美国顺序展示六地区候选，默认香港且无 DIRECT，不带测速字段。同步公开模板与六份私人配置，iOS 从桌面重派生；安卓既有香港 select、AI/Crypto 地区、国内默认 DNS 与工作最终 REJECT 保持。工作仅授权本次支付/券商扩展。本条取代下文支付走节点选择、券商固定香港/逐机场候选的旧约定；维护及官方域名依据见 docs/payment-brokers.md。

2026-12-21 业务路由修订：`AI` 改名为 `海外AI/中转站`，`ai_us` 与 `ai_relay` 共用该组；保留美国机场候选与国内 AI 直连。`YouTube` 改名为 `国际流媒体｜YouTube·Netflix等`，承接 `proxy/youtube` 和 `region/hk/global_media`。Microsoft Store 跟随 Microsoft 的当前选择，允许美国机场子组或 DIRECT。住宅代理网站、Notion、GoDaddy、通用代理与精确 GFW 统一交给 `🚀 节点选择`。Notion 和 GoDaddy 源文件改为 `proxy/notion`、`proxy/user_priority`，provider 改为 `proxy_notion`、`proxy_user_priority`；尊嘉只在 `region/hk/hk_securities` 保留。普通 DNS 与中转默认国内，AI 专用 DNS 只同步组名，安卓视频 DNS 改为跟随国际流媒体｜YouTube·Netflix等；不扩展解析范围。工作白名单只重绑既有规则，仍不增加 Notion/GFW，最终 REJECT。本修订取代下文旧的 Notion 香港、Store 固定美国、中转/通用业务总自动和 YouTube 独立组约定。

2026-12-21 [微信/QQ 强制直连](wechat-qq-direct.md) 使用 `direct/wechat_qq_direct`，前置于 AI、代理和拒绝。主进程及专用媒体域名直连，国内默认 DNS 保持；`always-real-ip` 扩展到该业务的域名和子域。本条替代下文仅 localhost.weixin.qq.com 的旧限制，工作最终 REJECT 保持。

2026-11-07 当前修订：全部六份私人配置取消美国链式代理，直接使用机场美国节点。AI 的候选为逐机场美国自动组（美国-724、美国-kuibenvpn 等，低调显示美国-didiao、provider id 仍为 diidao）；Mihomo/iOS 的 AI 为 select，Surge 的 AI 保留 url-test 并显式引用这些子组。Microsoft 复用同一套美国子组并保留 DIRECT，Store 跟随 Microsoft，六地区菜单的美国使用普通机场地区自动组。移除 SOCKS5 落地、美国线路入口、六个地区接入组、拨号字段、专用 UDP 拒绝及 x-rulemesh-us-chain 登记。Crypto 台湾、香港业务、日本入口、默认国内 DNS 和工作最终 REJECT 不变；设备验收保持 Wi-Fi，验证真实美国机场业务与 DNS，不固定旧购买 IP。 现行设计见 [美国机场节点方案](us-airport-direct-20261107.md)。

当前公开参考配置是 [surge-public.conf](examples/surge-public.conf)，适合个人终端。五份私有配置与公开模板共同遵循 [2026-09-09 性能基线](performance-baseline.md)；工作白名单仍有独立放行边界。

2026-09-14 [安卓网络修复](android-network-repair.md) 的 Google 稳定组、进程规则与 DNS 例外仅适用于安卓 FlClash。安卓已撤销会导致 Cronet 重试的 UDP/443 拒绝。Surge 继续复用 Google/Play 既有域名覆盖，不搬入 Mihomo 的字段，也不因安卓调整扩大工作白名单。

## 接入

私人配置按用途使用 `rulemesh-surge-home.conf`（Personal 家庭）、`rulemesh-surge-company.conf`（Personal 公司）与 `rulemesh-surge-work.conf`（工作白名单）。重命名后已有文件路径或订阅链接需改用新名称；工作白名单的最终拒绝边界保持。

2026-11-25 起这三份私人文件直接引用七家机场的原生 Surge 订阅，聚合组通过 include-other-group 复用机场节点；默认国内双 DoH 同时引导节点，不再使用 Sub-Store 分享和节点域名清单。迁移、格式闸门与设备验收边界见 [原生订阅方案](surge-direct-subscriptions.md)。下面的外部域名清单步骤只适用于旧聚合公开模板。

1. 将模板中的示例 `policy-path` 换成能返回原生 Surge 格式的机场或聚合订阅地址；Clash YAML 链接不能直接替代。
2. 将 `proxy-node-domains` 换成生产设备可访问的 Sub-Store 分享文件 URL。文件只能包含节点 server 域名，一行一个，过滤 IP、订阅地址与面板域名。
3. 在 Surge Mac 启用 Enhanced Mode / VIF；profile 不使用 `dns-mode = fake-ip`。
4. 更新外部规则后检查实际策略与 DNS 出口。当前 Windows 环境无法替代 Mac 上的运行验证。

## 默认规则顺序

1. 微信/QQ 专用进程与媒体域名强制 DIRECT。
2. 海外 AI 美国入口，包括 Google AI 与 GPTZero（`gptzero.me` 及子域），紧随其后的国内 DNS 与新华三精选直连，再调用国内 AI、抖音和小红书。GPTZero 复用 `[Host]` 的 AI 专用解析与美国 DoH 出口，更新 `ai_us` 外部资源后覆盖。
3. 日本明确访问例外、Crypto 台湾、香港券商与 Personal 香港证券。

券商统一使用“国际券商”六地区 select 策略组；Google、国际流媒体｜YouTube·Netflix等、Twitter、Telegram、Apple 可从六个地区自动选择中切换。地区自动组供业务组引用，界面是否隐藏不影响候选层级。AI、Crypto、Microsoft 按 provider 拆分自动子组；国际券商与支付与虚拟卡手动选六地区，Microsoft 父组手动选择。
4. Google、国际流媒体｜YouTube·Netflix等、Twitter、Telegram、Apple 展示香港、台湾、日本、韩国、新加坡、美国六个地区自动组；Apple 在六地区选项后追加 DIRECT。AI 与 Microsoft 按 provider 保留美国自动子组，Crypto 按 provider 选择台湾节点，国际券商与支付与虚拟卡手动选择六地区，AI、Crypto、国际券商、支付与虚拟卡不提供 DIRECT；Microsoft 父组使用 select，手动选择美国子组或 DIRECT。Google 保留官方完整地址空间。
5. Personal 精选规则与既有拒绝规则；Apple / Outlook 直连及 Microsoft Store 优先入口保持各自边界。
6. 其他精确业务、GitHub SSH/Raw/Core、Polygon/BSC RPC、订阅端点与 DNS 出口。
7. LAN、系统时间、阿里云 TCP/22 和其他国内直连。
8. `gfw_precise` 通过「节点选择」代理账号购买网站 `talangya.com`、`id886.com` 及其子域。未命中时使用 `FINAL,DIRECT,dns-failed`。工作白名单不调用该规则集，保持 `FINAL,REJECT`。

命中普通海外规则时使用全地区 smart 组，未命中规则的 `FINAL` 使用 DIRECT；AI 美国、Crypto/RPC 台湾、`opinion.trade` 日本、券商香港是明确例外。地区组仍可用于手动选择。AWS 地区 IP 与链式 SOCKS5 的专用资产及配置已删除。

WPS/金山文档保持 DIRECT。Notion 使用 `proxy/notion` / `proxy_notion`，GoDaddy 使用 `proxy/user_priority` / `proxy_user_priority`，与住宅代理网站、GitHub/1Password 及精确 GFW 共用节点选择。尊嘉仅由香港券商入口维护。Microsoft Store 跟随 Microsoft。国际流媒体｜YouTube·Netflix等承接 YouTube 与 global_media，Twitter 仍在前面独立选择；Crypto 台湾及日本专项保持。普通 DNS 与中转沿用国内默认，既有更新拒绝与最终兜底保持。

中转规则已补充 `easyapis.cc`、`ccapi.us` 与截图核实的第三方中转/聚合网关，见[逐项分类](ai-relay-classification.md)。OpenRouter 从 `ai_us` 迁入 `ai_relay`，使用全地区自动选择和默认国内 DNS；原生模型 API 与纯推理/算力平台不并入中转规则，共用母域只登记确认的服务主机。

2026-10-21 核对 CC Switch 赞助页后，再补齐 AIGoCode、ClaudeCN、GrooRoute、SudoCode.us、XycAi、EveryAPI、AllTokens 的 11 条官网/API/备用规则。既有 `ai_relay` 调用继续绑定全地区自动选择和默认国内 DNS；更新远程规则资源后覆盖新域名，具体访问限制见分类文档。

Surge 不再调用阿里设备代理或整设备代理，也不按 DOH/DOH3/DOQ 协议把所有解析器送海外。国内 DNS 精确入口前置直连，海外解析端点按既有域名/IP 规则处理。Personal 的爱思和 Apple 下载入口使用国内默认 DNS；AI、GitHub Raw 和节点自举各自保留已登记例外。

## DNS 与连接

普通业务使用 AliDNS / DNSPod 国内双 DoH，AI 在 `[Host]` 中单独使用 Cloudflare DoH，其连接固定美国。保留 `encrypted-dns-follow-outbound-mode = true`、`use-local-host-item-for-proxy = false` 与 `hijack-dns = *:53`。传统 53 DNS 接管不等于任意应用内置 DoH 都自动遵守业务策略，最终生效路径仍应检查。

GitHub Raw 继续保留独立海外解析入口 `raw.githubusercontent.com = server:https://cloudflare-dns.com/dns-query`；该入口用于规则下载，不替代节点 bootstrap。默认国内 DNS 后，Personal 不再重复加载 `cn_performance_dns_domains`；工作保留的小型清单不授予任何流量放行。

`always-real-ip` 保留 `localhost.weixin.qq.com` 回环项，并覆盖微信/QQ 专用域名与子域，清单以 `wechat_qq_direct` 为准。`skip-proxy` 不放行 Apple `17.0.0.0/8`。IPv6 保持关闭，测速 URL 保留 Surge 当前要求的 HTTP；不能机械改成 Mihomo 的 HTTPS 或移植其 DNS 字段。

## 精确边界

- GitHub SSH 直连必须先于 GitHub Core / gfw，Raw 自举入口独立存在，GitHub 网页和 API 使用自动代理。
- Outlook 邮件、精确共享登录和认证资源直连，不扩展到整个 Microsoft 根域；共享认证被其他应用复用时也直连。
- 阿里云远程 SSH 规则之前保留只限 TCP/22 的内联兜底；`aliyuncs.com` 和 `check.myclientip.com` 保持既有精确直连。普通配置不恢复阿里云广谱观察放行。
- 2026-10-23：Webshare 网站与其他 24 个住宅代理网站域名保留；删除 ips5 专项直连、五份 AWS 地区 IP、链式 SOCKS5 与阿里系强制代理的源规则、登记、专用同步代码及产物。私有链式节点、负载均衡池和拨号引用一起清理。1Password 官方快照合并到 proxy/general_proxy，Polygon/BSC RPC 快照合并到 region/tw/crypto_tw，继续上游更新；通用代理与 Crypto 台湾出口、默认国内 DNS 保持。AdsPower 资产继续保持删除。 详见[业务规则清理记录](business-rule-cleanup-20261023.md)。
- 工作文件保留既有观察规则、设备条件与最终拒绝，不复制 Personal 专用入口。

## 分发与维护

自定义规则只引用 `dist/surge/rules/`，DNS 可选资产位于 `dist/surge/dns/`。GeoIP 直接使用 [MetaCubeX country.mmdb](https://github.com/MetaCubeX/meta-rules-dat/releases/download/latest/country.mmdb)，不经过本仓库 Release。

源规则修改后执行 `tools/build_rules.ps1` 与 `tools/check.ps1`，不要手改 dist。私有配置维护必须提交并推送独立私人仓库。

相关说明：[工作白名单](surge-work-cluster-whitelist.md)、[订阅端点同步](private-subscription-direct-sync.md)、[GeoIP](geoip-upstream.md)、[DNS 边界](network-security/dns-leak-prevention.md)、[只读本地监控](surge-local-monitoring.md)。监控只生成调查建议，仍须分开取得调查和执行授权，不因本次性能维护改变该流程。

机场手动组必须独立保留并在选择入口可访问，不能因普通规则直接使用自动组而删除。公开模板提供单机场占位示例；私人三份 Surge 各保留七组。爱思规则集中在 `direct/aisi_direct`（仅 Personal）；Google Play 重复项复用 `google_hk`；AI DNS 用 `region/us/ai_dns_us` 绑定美国，早于设备、加密 DNS 协议和最终兜底。


2026-09-12 FlClash 迁移与优化以 [客户端性能基线](flclash-performance.md) 为准：桌面和安卓使用新文件名；通用末尾改为 cn_direct_light → gfw_precise → DIRECT，完整规则资产保留。工作白名单不接入新兜底，机场手动组保留。桌面 300 秒、安卓 600 秒，备用地区按需检测；以最终生成配置核对界面覆写。

机场官网和订阅共用域名时，仅浏览器进程使用自动代理，客户端订阅连接 DIRECT；域名分开时，官网精确域名代理、订阅专用域名 DIRECT。同步源通过 WEBSITE / SUBSCRIPTION / SHARED 区分用途，不从订阅链接猜官网。中文域名转为 IDNA；机场组沿用 `✈️ 名称` 格式，重命名同步更新手动入口和 `include-other-group`。详见[端点同步约定](private-subscription-direct-sync.md)。

## 业务组选择（2026-09-25）

2026-09-27 业务选择约定：Google、国际流媒体｜YouTube·Netflix等、Twitter、Telegram、Apple 使用 select，手动选择香港、台湾、日本、韩国、新加坡、美国六个地区自动组，Apple 另追加 DIRECT。六地区组均为 url-test，覆盖所有 provider 的对应地区节点。AI 与 Microsoft 共享“美国-provider”自动子组；Microsoft 在所有配置中使用 select，手动选择美国子组或 DIRECT；AI、Crypto 仅私人 Mihomo 父组使用 select，Surge 保留 url-test；Crypto 引用“台湾-provider”；国际券商与支付与虚拟卡在全部配置中使用六地区 select。这些子组均为 url-test，逐一对应机场来源；私人配置每个固定地区业务有七个子组。Surge 父组必须用显式成员名称，不能用 include-other-group 代替，否则会展开为节点列表。Surge 隐藏状态不作为功能验收条件；私人 FlClash 必须隐藏逐机场地区子组，见分组展示约定。DNS、规则顺序、Store 跟随 Microsoft，工作白名单边界保持。

原机场手动组、节点 bootstrap、香港 Notion 规则和 Raw DNS 例外保留。导入后核对实际选择与 DNS 出口；参见 [完整说明](service-groups-refactor.md)。

Microsoft 在全部配置中手动选择美国自动子组或 DIRECT，父组不设置测速字段。运行态验证边界见 [客户端性能说明](flclash-performance.md)。

2026-11-01 Twitter/X：独立 `Twitter` 手动组复用 YouTube 的六地区候选，默认香港；`proxy/twitter` 前置于 Google 完整地址空间、国际媒体及 GFW。网页/API、t.co 短链与 twimg 图片/视频共用该选择，xAI/Grok 保留 AI 美国。普通 DNS 沿用默认国内解析，不添加 Twitter 专用 DNS policy；私人美国候选仍使用已登记单个美国落地，安卓香港沿用现有手动地区组。静态配置、客户端加载和实际 DNS/连接验收分别报告。
