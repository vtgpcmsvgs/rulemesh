# 2026-09-09 性能基线

2026-12-22 支付与券商修订：`region/multi/payment_crypto` 改名为 `region/multi/payment_services`（支付、加密支付、虚拟卡卡台），provider 为 `multi_payment_services`，绑定“支付与虚拟卡”；新增用户指定五个卡台域名。“香港券商”改为“国际券商”，客户端入口改用 `region/multi/international_brokers` / `multi_international_brokers`，INCLUDE 旧香港入口并增加美、日、韩各五家主要券商。两个父组均为可见 select，按香港、台湾、日本、韩国、新加坡、美国顺序展示六地区候选，默认香港且无 DIRECT，不带测速字段。同步公开模板与六份私人配置，iOS 从桌面重派生；安卓既有香港 select、AI/Crypto 地区、国内默认 DNS 与工作最终 REJECT 保持。工作仅授权本次支付/券商扩展。本条取代下文支付走节点选择、券商固定香港/逐机场候选的旧约定；维护及官方域名依据见 docs/payment-brokers.md。

2026-12-21 私人 FlClash 精简例外：桌面、安卓及派生 iOS 的通用出口改用 `🚀 节点选择`，删除总自动与全量手动两组，六地区与原始节点在节点选择内选择。规则下载同步跟随节点选择；机场 provider 下载仍 DIRECT。该例外不改变 Surge 或公开模板的总自动组，详见 [分组展示](flclash-group-display.md)。

2026-12-21 业务路由修订：`AI` 改名为 `海外AI/中转站`，`ai_us` 与 `ai_relay` 共用该组；保留美国机场候选与国内 AI 直连。`YouTube` 改名为 `国际流媒体｜YouTube·Netflix等`，承接 `proxy/youtube` 和 `region/hk/global_media`。Microsoft Store 跟随 Microsoft 的当前选择，允许美国机场子组或 DIRECT。住宅代理网站、Notion、GoDaddy、通用代理与精确 GFW 统一交给 `🚀 节点选择`。Notion 和 GoDaddy 源文件改为 `proxy/notion`、`proxy/user_priority`，provider 改为 `proxy_notion`、`proxy_user_priority`；尊嘉只在 `region/hk/hk_securities` 保留。普通 DNS 与中转默认国内，AI 专用 DNS 只同步组名，安卓视频 DNS 改为跟随国际流媒体｜YouTube·Netflix等；不扩展解析范围。工作白名单只重绑既有规则，仍不增加 Notion/GFW，最终 REJECT。本修订取代下文旧的 Notion 香港、Store 固定美国、中转/通用业务总自动和 YouTube 独立组约定。

2026-12-21 当前修订：[微信/QQ 强制直连](wechat-qq-direct.md) 是 AI 前的明确业务例外。专用进程和聊天媒体域名使用 DIRECT，国内 DNS 与真实 IP；私人桌面专用 SOCKS5 入站仍在最前。原“微信精选、不覆盖 qq.com”的限制由本次授权取代；不扩大腾讯云 ASN 或共享云后缀，其他业务与工作最终 REJECT 保持。

2026-11-07 当前修订：全部六份私人配置取消美国链式代理，直接使用机场美国节点。AI 的候选为逐机场美国自动组（美国-724、美国-kuibenvpn 等，低调显示美国-didiao、provider id 仍为 diidao）；Mihomo/iOS 的 AI 为 select，Surge 的 AI 保留 url-test 并显式引用这些子组。Microsoft 复用同一套美国子组并保留 DIRECT，Store 跟随 Microsoft，六地区菜单的美国使用普通机场地区自动组。移除 SOCKS5 落地、美国线路入口、六个地区接入组、拨号字段、专用 UDP 拒绝及 x-rulemesh-us-chain 登记。Crypto 台湾、香港业务、日本入口、默认国内 DNS 和工作最终 REJECT 不变；设备验收保持 Wi-Fi，验证真实美国机场业务与 DNS，不固定旧购买 IP。 现行设计见 [美国机场节点方案](us-airport-direct-20261107.md)。


同日冷启动暴露香港 url-test 回退问题；私人安卓共享香港地区组最终采用可见 select 固定实测线路，保留历史组名引用、过滤器与全部机场来源，移除组级测速字段。其他客户端和五地区自动组保持原型。

2026-09-26 当前业务选择层以 [八个业务组与 DNS 联动](service-groups-refactor.md) 为准；下文保留历史基线及实测记录。

2026-09-16 [出口修订](scoped-egress-repair.md) 优先：WPS 按 2026-09-18 修订统一直连、Store 专项跟随 Microsoft；AI 使用审核域名，国内 DNS 与新华三固定第二条直连；Surge 移除阿里设备/整设备代理与爱思/Apple 海外解析残留。通用 Microsoft 保留美国代理候选并追加 DIRECT，工作白名单仍 REJECT。

2026-09-16 两份 FlClash 的日常业务修订见 [常用业务连通性](common-network-reliability.md)：阿里系强制代理停用，安卓共享下载按目的地分流；Google 专属保护、AI 美国和其他地区要求继续保留。下文历史默认值不能覆盖此修订。

本基线适用于两份公开模板与五份私有主配置，取代 2026-08-21 的默认海外 DNS、Google 全业务香港和全业务按地区名固定出口的方案。用户已接受普通业务使用国内 DNS；地区访问条件仍优先于测速结果。

| 业务 | 出口 | DNS |
| --- | --- | --- |
| 海外 AI，包括 OpenAI、Claude、Gemini、AI Studio、NotebookLM | 美国自动组 | 两个海外 DoH，通过美国出口 |
| Crypto，包括交易所、Polymarket、Polygon/BSC RPC | 台湾自动组 | 默认国内双 DoH |
| 已登记的 `opinion.trade` 日本访问例外 | 日本自动组，优先于 Crypto 通用入口 | 默认国内双 DoH |
| 国际券商（含原香港证券入口） | 六地区 select，初始香港 | 默认国内双 DoH |
| 支付、加密支付、虚拟卡卡台 | 支付与虚拟卡六地区 select，初始香港 | 默认国内双 DoH |
| WPS / 金山文档全部既有业务 | DIRECT，取消香港地区展示出口要求 | 默认国内双 DoH |
| Microsoft Store 专项 | Microsoft 当前选择（美国机场子组或 DIRECT） | 默认国内双 DoH |
| 国内 DNS 精确入口、新华三 | DIRECT，紧随 AI | 国内双 DoH |
| 微信、QQ | DIRECT，专用进程与媒体域名前置于 AI、代理和拒绝 | 国内双 DoH、真实 IP |
| 抖音、小红书 | DIRECT，前置于 Google 广谱与广告拒绝 | 国内双 DoH |
| 其他既有直连业务 | 保持 DIRECT | 国内双 DoH |
| 代理服务网站、面板、API 及私人订阅同步块中的官网访问 | 机场｜动态IP·住宅代理，默认香港 | 默认国内双 DoH |
| Notion、GoDaddy、通用代理与精确 GFW | 节点选择 | 默认国内双 DoH |
| 第三方 AI 中转/模型网关 | 海外AI/中转站 | 默认国内双 DoH |
| YouTube 与 global_media | 国际流媒体｜YouTube·Netflix等当前选择 | 默认国内双 DoH；安卓 YouTube 专项跟随该组 |
| 命中其他前置规则的海外代理业务 | 既有目标组 | 默认国内 DNS；Surge 代理连接继续允许代理侧解析 |
| 未命中前置规则的普通业务 | DIRECT；工作白名单为 REJECT | 默认国内双 DoH |

地区绑定记录当前用户要求和已登记访问条件。新增地区限制应记录具体业务和依据，不应仅凭 `region/` 路径名推断。

## 规则与性能

- AI 入口紧随微信/QQ 强制直连，避免 Google 完整 IP 地址空间和其他广谱规则抢先匹配；国内 AI 继续使用 `ai_cn_direct` 直连。
- 抖音复用 `bytedance_direct`；`cn_social_direct` 维护小红书并 INCLUDE `wechat_qq_direct` 兼容旧入口。微信/QQ 专用优先入口包含 qq.com 和媒体 CDN，不放宽整个腾讯或通用云服务。
- 日本精确例外、Crypto 和香港券商都早于 Google 广谱规则。`google_hk`、`global_media` 等旧路径保留以兼容已有订阅；Google、国际流媒体｜YouTube·Netflix等、Twitter、Telegram、Apple 使用 select，手动选择香港、台湾、日本、韩国、新加坡、美国六个地区 url-test 组；Apple 在六地区选项后追加 DIRECT。AI 与 Microsoft 按 provider 保留美国自动子组，Crypto 按 provider 选择台湾节点，国际券商与支付与虚拟卡手动选择六地区，AI、Crypto、国际券商、支付与虚拟卡不提供 DIRECT；Microsoft 父组使用 select，手动选择美国子组或 DIRECT。
- 全地区组去掉国家标签筛选，只排除套餐占位项，允许没有地区标签的有效节点参与。FlClash 桌面使用 300 秒主动测速、安卓使用 600 秒；实际业务组主动、备用地区按需检测、全地区容差 50、美国容差 100；测速只衡量连接延迟，不等同于下载吞吐。
- Mihomo 开启 `tcp-concurrent`，并发尝试目标的多个 IP，采用先成功的连接；保持 IPv4、ARC 缓存和 fake-ip。Surge 通用全地区保留 smart，六地区与固定业务父子组使用支持嵌套的 url-test；不机械移植其他客户端同名字段。
- 2026-10-23：Webshare 网站与其他 24 个住宅代理网站域名保留；删除 ips5 专项直连、五份 AWS 地区 IP、链式 SOCKS5 与阿里系强制代理的源规则、登记、专用同步代码及产物。私有链式节点、负载均衡池和拨号引用一起清理。1Password 官方快照合并到 proxy/general_proxy，Polygon/BSC RPC 快照合并到 region/tw/crypto_tw，继续上游更新；通用代理与 Crypto 台湾出口、默认国内 DNS 保持。AdsPower 资产继续保持删除。
- Surge 删除已撤销 AWS/链式功能的专用组和节点。机场手动组是独立选择功能，即使没有规则引用也必须保留；三份私人 Surge 各保留七组，保持原订阅与过滤器，设为可见并接入手动选择入口。两份 Mihomo 保留全地区和六地区自动引擎，固定业务新增 provider 子组。

## DNS

2026-09-14 安卓下载修复是本基线的窄例外：Google/Play 使用香港业务选择组，同组海外 DoH 的 `rule-set:hk_google` 位于 AI policy 后，并使用进程兜底。保留 QUIC，禁止恢复已导致实机 Cronet 重试的 Google/Play UDP/443 拒绝。国内默认、节点 bootstrap、AI 美国与其他地区约束仍保留。

2026-10-23：Webshare 网站与其他 24 个住宅代理网站域名保留；删除 ips5 专项直连、五份 AWS 地区 IP、链式 SOCKS5 与阿里系强制代理的源规则、登记、专用同步代码及产物。私有链式节点、负载均衡池和拨号引用一起清理。1Password 官方快照合并到 proxy/general_proxy，Polygon/BSC RPC 快照合并到 region/tw/crypto_tw，继续上游更新；通用代理与 Crypto 台湾出口、默认国内 DNS 保持。AdsPower 资产继续保持删除。 流程见[规则停用与删除](rule-deactivation.md)。

普通业务默认使用 AliDNS 与 DNSPod 两个国内 DoH，减少国内 CDN 调度偏差及海外解析绕行。不再为普通代理、拒绝或地区规则镜像大量海外 DNS policy，也不重复加载十万条性能型 DNS 专用域名清单。原清单仍保留为可选规则资产。

Surge 保留 `use-local-host-item-for-proxy = false`、`hijack-dns = *:53` 与 `encrypted-dns-follow-outbound-mode = true`。`[Host]` 第一项将 `ai_us` 指定到 Cloudflare DoH，独立 `region/us/ai_dns_us` 规则集使用相同美国组；GitHub Raw 规则下载保留同一解析例外。2026-11-25 起三份私人 Surge 使用机场原生直属订阅，节点 bootstrap 复用默认国内双 DoH；在线检查实际 server 不命中 AI/Raw 海外 Host 例外，不再依赖 Sub-Store 域名清单。旧聚合公开模板可保留仅含节点域名的 DOMAIN-SET，不向私人原生模式反向同步。详见 [原生订阅方案](surge-direct-subscriptions.md)。

Mihomo 的 `nameserver` 使用国内双 DoH；桌面与公开模板的 `nameserver-policy` 为 `rule-set:us_ai`，将 Cloudflare 和 Google DoH 都显式附加 `#海外AI/中转站`；安卓按本轮修订追加 YouTube、Google 业务 policy。按 Mihomo 原生语义，同时配置国内 `proxy-server-nameserver` 解析节点域名，避免指定代理的 AI DNS 形成自举循环。`respect-rules`、`use-hosts`、`use-system-hosts`、`ipv6` 保持 false；不引入 `fallback`、`direct-nameserver` 或第二层节点 DNS policy。

依据：[Mihomo DNS 文档](https://wiki.metacubex.one/config/dns/)与 [TCP 并发说明](https://wiki.metacubex.one/config/general/)。此处的 `proxy-server-nameserver` 是本次明确采用的自举依赖，旧版禁止该字段的说明不再适用于这版基线。

## 工作白名单与分发

工作配置保留既有设备条件和 `FINAL,REJECT`，仅在原有抖音直连基础上补充微信、小红书精选入口；不增加 `cn_direct` 或 `gfw` 广谱放行。国内默认 DNS 本身不授予流量放行。已有小型 `cn_dns_domains` 引用可保留，但不替换为性能型清单。Personal 专项规则仍不复制到工作配置。

GeoIP 直接使用 `https://github.com/MetaCubeX/meta-rules-dat/releases/download/latest/country.mmdb`，Mihomo 保持每 24 小时更新；停止本仓库的自动二次 Release 分发。自定义规则必须继续引用本仓库构建产物，以保留本地补充、顺序与客户端格式；其他未定制的公共资源优先选择维护活跃的上游入口。

## 校验与经验

`tools/check_performance_baseline.py` 校验带日期标记的当前配置；旧版检查仍用于没有该标记的历史配置与回归夹具。新的校验不是豁免：必须验证真实地区过滤条件、规则先后顺序、AI DNS 的代理参数、国内自举、工作拒绝边界、已删除资产防回归与上游地址。

- 精简注释时曾丢失私有订阅同步块标记；已按原始规则身份恢复，新增私有标记完整性检查，确保后续同步脚本仍可定位。
- 实际运行订阅同步时发现 Surge 分支传入空缩进，但必填字符串参数拒绝空值；已在最窄的 Prefix 参数添加 AllowEmptyString，并以真实 PowerShell 参数绑定回归验证。必填参数不等于非空内容要求。
- 首轮迁移预检发现多个组可以复用相同美国过滤器；已改为从实际 `ai_us` 路由解析目标，再验证过滤条件。不得按“美国组必须唯一”猜测；所有配置先预检再写入。
- 用户补充地区要求后，已将地区例外加入机械检查，防止全局性能替换再次覆盖 Crypto 或券商要求。
- 本机系统 Python 不保证安装 PyYAML；静态检查复用仓库标准库解析器，真实 YAML 语法交给 Mihomo `-t -d`。不要把依赖缺失误判成配置错误。
- Windows 全仓搜索用目录加 `--glob`，不向 `rg` 传递 PowerShell 未展开的通配路径；非零退出立即处理。
- 构建与静态校验通过不代表生产运行时已加载。Surge 必须在实际 Mac 上更新配置并检查出口；Mihomo 需要确认最终生效配置与外层覆写。不得把未发生的吞吐提升写成测试结果。

## 机场组恢复与规则归并

- 上轮把没有规则引用的机场组误判为无用设备组；现已分开维护，检查器要求三份私人 Surge 的机场保护块各有七个有效且可见的独立 select 组，并验证手动入口引用。机场增减时同步调整该基线及检查，不能静默删组。
- 爱思的四条域名及关键词集中到 `direct/aisi_direct`，只在 Surge Personal 与对应公开模板调用；两个 Apple 下载域名由既有 `apple_direct` 覆盖。Google Play / Android 的五条重复域名由更早的 `google_hk` 覆盖。
- `region/us/ai_dns_us` 只集中 Cloudflare DoH 精确主机，不合并进普通海外 DNS 或 AI 业务域名集。Mihomo 保留 DoH URL 的美国代理参数，不增加无用 provider。
- 设备源地址、订阅端点与同步标记留在私人配置；GitHub Raw、自举 DNS 及工作观察项继续独立。归并不能越过设备条件或扩大白名单。
- 多文件补丁预检失败时不继续落盘；迁移先核对全部节标题、数量和历史来源，通过后统一写入。正则替换含过滤器的文本时使用函数返回字面内容，避免反斜杠被解释为替换转义。
- 发布后核对 GitHub Raw 内容时，应与已提交的 `git show HEAD:<路径>` 内容比较；Windows 工作区可能经过 CRLF 转换，直接比较工作区字节会把正确发布误报为内容不一致。

## 2026-09-12 兜底直连补充

用户要求两份 Surge Personal、两份 Mihomo 与两份公开模板的最终兜底统一 DIRECT，减少未被国内规则覆盖的业务绕行。Surge 保留 `FINAL,DIRECT,dns-failed`，Mihomo 使用 `MATCH,DIRECT`；工作白名单保持 `FINAL,REJECT`。这一变更同样适用于未命中前置规则的海外域名，不会自动保证其可达。

AI、Crypto、其他明确地区、Google、gfw 等前置规则和机场组不变；默认国内 DNS、AI 专用美国 DoH 与节点 bootstrap 不变。检查器按当前基线拒绝把普通兜底改回自动组，历史无标记夹具继续保留历史校验语义。

2026-09-12 FlClash 迁移与优化以 [客户端性能基线](flclash-performance.md) 为准：桌面和安卓使用新文件名；通用末尾改为 cn_direct_light → gfw_precise → DIRECT，完整规则资产保留。工作白名单不接入新兜底，机场手动组保留。桌面 300 秒、安卓 600 秒，备用地区按需检测；以最终生成配置核对界面覆写。

2026-09-18 Notion 保留独立规则集但复用香港自动选择，不再新增专用策略组；详见 [Notion 网页优化](notion-network-optimization.md)。

## 2026-09-25 业务选择层修订

2026-09-28 修订：四个通用业务及 Microsoft 为可见 select；AI、Crypto 仅私人 Mihomo 父组使用 select，Surge 保留 url-test；国际券商与支付与虚拟卡在全部配置中使用六地区 select；固定地区业务显式引用“地区-provider”自动子组，AI 与 Microsoft 共享美国子组。基线继续检查所有 AI/Crypto 候选的地区约束、默认引擎的主动检测及切换容差；Google、国际流媒体｜YouTube·Netflix等、Twitter、Telegram、Apple 使用 select，手动选择香港、台湾、日本、韩国、新加坡、美国六个地区 url-test 组；Apple 在六地区选项后追加 DIRECT。AI 与 Microsoft 按 provider 保留美国自动子组，Crypto 按 provider 选择台湾节点，国际券商与支付与虚拟卡手动选择六地区，AI、Crypto、国际券商、支付与虚拟卡不提供 DIRECT；Microsoft 父组使用 select，手动选择美国子组或 DIRECT。AI DNS 跟随 AI；安卓前置 YouTube policy 与 Google policy 分别跟随对应业务组。Apple 普通配置初始选择香港自动组、工作仍只承接原更新白名单，FlClash 更新拒绝仍优先。以 [业务策略组重构](service-groups-refactor.md) 为本轮差异依据。

2026-11-01 Twitter/X：独立 `Twitter` 手动组复用 YouTube 的六地区候选，默认香港；`proxy/twitter` 前置于 Google 完整地址空间、国际媒体及 GFW。网页/API、t.co 短链与 twimg 图片/视频共用该选择，xAI/Grok 保留 AI 美国。普通 DNS 沿用默认国内解析，不添加 Twitter 专用 DNS policy；私人美国候选仍使用已登记单个美国落地，安卓香港沿用现有手动地区组。静态配置、客户端加载和实际 DNS/连接验收分别报告。
