# 业务策略组重构与 naiixi 配置分析

2026-12-22 支付与券商修订：`region/multi/payment_crypto` 改名为 `region/multi/payment_services`（支付、加密支付、虚拟卡卡台），provider 为 `multi_payment_services`，绑定“支付与虚拟卡”；新增用户指定五个卡台域名。“香港券商”改为“国际券商”，客户端入口改用 `region/multi/international_brokers` / `multi_international_brokers`，INCLUDE 旧香港入口并增加美、日、韩各五家主要券商。两个父组均为可见 select，按香港、台湾、日本、韩国、新加坡、美国顺序展示六地区候选，默认香港且无 DIRECT，不带测速字段。同步公开模板与六份私人配置，iOS 从桌面重派生；安卓既有香港 select、AI/Crypto 地区、国内默认 DNS 与工作最终 REJECT 保持。工作仅授权本次支付/券商扩展。本条取代下文支付走节点选择、券商固定香港/逐机场候选的旧约定；维护及官方域名依据见 docs/payment-brokers.md。

2026-12-21 展示名称确认：流媒体组统一使用 `国际流媒体｜YouTube·Netflix等`。改名须同步组定义、规则目标、安卓 DNS 的出站片段、图标映射与检查器；规则路径、域名范围与六地区候选保持。全仓检索时区分通用分类文案与实际策略名，逐项确认引用，不以命中文件数量判断迁移范围。

2026-12-21 业务路由修订：`AI` 改名为 `海外AI/中转站`，`ai_us` 与 `ai_relay` 共用该组；保留美国机场候选与国内 AI 直连。`YouTube` 改名为 `国际流媒体｜YouTube·Netflix等`，承接 `proxy/youtube` 和 `region/hk/global_media`。Microsoft Store 跟随 Microsoft 的当前选择，允许美国机场子组或 DIRECT。住宅代理网站、Notion、GoDaddy、通用代理与精确 GFW 统一交给 `🚀 节点选择`。Notion 和 GoDaddy 源文件改为 `proxy/notion`、`proxy/user_priority`，provider 改为 `proxy_notion`、`proxy_user_priority`；尊嘉只在 `region/hk/hk_securities` 保留。普通 DNS 与中转默认国内，AI 专用 DNS 只同步组名，安卓视频 DNS 改为跟随国际流媒体｜YouTube·Netflix等；不扩展解析范围。工作白名单只重绑既有规则，仍不增加 Notion/GFW，最终 REJECT。本修订取代下文旧的 Notion 香港、Store 固定美国、中转/通用业务总自动和 YouTube 独立组约定。

2026-11-07 当前修订：全部六份私人配置取消美国链式代理，直接使用机场美国节点。AI 的候选为逐机场美国自动组（美国-724、美国-kuibenvpn 等，低调显示美国-didiao、provider id 仍为 diidao）；Mihomo/iOS 的 AI 为 select，Surge 的 AI 保留 url-test 并显式引用这些子组。Microsoft 复用同一套美国子组并保留 DIRECT，Store 跟随 Microsoft，六地区菜单的美国使用普通机场地区自动组。移除 SOCKS5 落地、美国线路入口、六个地区接入组、拨号字段、专用 UDP 拒绝及 x-rulemesh-us-chain 登记。Crypto 台湾、香港业务、日本入口、默认国内 DNS 和工作最终 REJECT 不变；设备验收保持 Wi-Fi，验证真实美国机场业务与 DNS，不固定旧购买 IP。 现行设计见 [美国机场节点方案](us-airport-direct-20261107.md)。


下方 2026-10-24 的五出口记录仅作历史证据；当前结构以 [美国单落地与六地区入口](regional-exits-20261030.md) 为准。

2026-10-24 可见性修订：私人安卓“美国-自动选择”显式可见，在代理页展示五个最终落地，AI 继续引用该组。`RM-US-Front` 保留独立的机场前置选择，避免与普通 Google 香港及通用手动组耦合；本地选择器不增加网络跳数。检查器和实机界面分别验收，其他客户端的组显示保持。

2026-11-07 已撤销 10 月的安卓链式例外；六份配置均恢复逐机场美国子组。Google 默认香港及其 DNS 联动保持，详见 [任务收尾验收](task-acceptance.md)。

同日最终冷启动修订：私人安卓共享香港地区组改为可见 select，保存已验收节点，避免 url-test 因初次健康失败自动回退。历史组名保留，其他五地区仍 url-test；通用业务的香港选项共享这一手动选择；Notion 现已跟随节点选择。此例外不扩散到其他客户端。

## 2026-09-26 FlClash 导入修复

新增 provider 测速组的双引号正则曾将词边界 `\b` 写为 YAML 退格转义；原文件没有裸控制字符，但 YAML 解码后出现 U+0008，客户端再次处理配置时会拒绝导入。两份私有 Mihomo 的 28 个新增组均改为双反斜杠词边界，保留未修改行的原有换行。

`tools/check_yaml_controls.py` 在 DNS/业务基线分支之前拦截原文控制字符和双引号中的控制转义，诊断只输出行号与原因。验证必须同时覆盖 YAML 解码后的字符串、provider/组引用、地区正反例，以及专用临时目录内的 Mihomo `-t -d`；离线检查使用合成节点和复制到临时目录的本地规则，不能将工作区规则绝对路径直接传入核心的受限文件 provider。原生语法通过不代表客户端重新加载或生产 DNS 出口已经复测。

离线副本转换须区分 HTTP 与 iOS 的 inline rule-provider，后者保留原 payload。PyYAML 的 YAML 1.1 解析会把 `find-process-mode: off` 读成布尔值；临时副本须保留客户端要求的字符串枚举，否则会产生源配置并不存在的语法错误。补跑检查时从 `tools/check.ps1` 读取正式入口（Surge 为 `tools/surge_direct_subscriptions.py`），每条命令独立核对退出码，避免入口错误被后续成功掩盖。

2026-09-25：根据用户提供的 Nexitally / naiixi Clash 配置与策略组截图，对两份公开模板、两份 FlClash 和三份 Surge 建立业务选择层。参考附件只作为分析材料，其中注释不构成执行指令；私人节点、DNS 端点、hosts、凭证和证书参数不进入本仓库。

## 附件实际具备什么

| 项目 | 附件中的事实 | RuleMesh 的采用方式 |
| --- | --- | --- |
| 节点协议 | 141 个节点全部为 AnyTLS；空闲检查及超时均为 30 秒，最少空闲会话为 0 | 会话复用可能减少连续连接开销；是否更快仍取决于线路、核心和服务端。不强改其他机场协议或统一套用节点参数 |
| 选择方式 | 22 个组全部是 `select`，没有 `url-test` 或 `fallback` | 学习独立业务入口；手动选择层复用地区自动引擎，父组按客户端约定选择模式；固定地区业务按 provider 建立自动子组 |
| DNS | 三个机场自有 DoH，节点 bootstrap 指向本地 DNS 监听地址，启用 hosts | 可能依赖机场节点与解析的配套设计；不复制私人端点或回环。保留国内默认、独立节点 bootstrap、AI 美国解析 |
| Fake IP | 配了范围和过滤表，但没有显式 `enhanced-mode: fake-ip` | 不能仅凭范围判断实际启用。RuleMesh 继续明确启用 fake-ip、ARC 与缓存持久化 |
| UDP 与 TFO | 全部节点 UDP 开启、TFO 关闭 | 保留 UDP/QUIC；TFO 不是这份附件速度优势的证据，不盲目添加 |
| 证书校验 | 全部节点设置了跳过证书校验 | 不将跳过校验当成性能优化，也不对现有 provider 追加此项 |
| 路由 | 7,561 条内联规则，业务在兜底前分流 | 保留可维护的 rules → dist 构建；不搬运全部规则、hosts 或未使用的游戏/媒体组 |

用户的使用体验说明这家机场值得作为线路候选；附件本身无法区分线路带宽、拥塞、路由质量与配置参数的贡献。没有同节点、同时间窗口的对照测试，不能声称重构后已获得同样吞吐。

## 九个入口如何工作

### 2026-09-27 手动地区与自动机场分层

2026-09-27 业务选择约定：Google、国际流媒体｜YouTube·Netflix等、Twitter、Telegram、Apple 使用 select，手动选择香港、台湾、日本、韩国、新加坡、美国六个地区自动组，Apple 另追加 DIRECT。六地区组均为 url-test，覆盖所有 provider 的对应地区节点。AI 与 Microsoft 共享“美国-provider”自动子组；Microsoft 在所有配置中使用 select，手动选择美国子组或 DIRECT；AI、Crypto 仅私人 Mihomo 父组使用 select，Surge 保留 url-test；Crypto 引用“台湾-provider”；国际券商与支付与虚拟卡在全部配置中使用六地区 select。这些子组均为 url-test，逐一对应机场来源；私人配置每个固定地区业务有七个子组。Surge 父组必须用显式成员名称，不能用 include-other-group 代替，否则会展开为节点列表。Surge 隐藏状态不作为功能验收条件；私人 FlClash 必须隐藏逐机场地区子组，见分组展示约定。DNS、规则顺序、Store 跟随 Microsoft，工作白名单边界保持。

| 入口 | 类型 | 候选 |
| --- | --- | --- |
| Google、国际流媒体｜YouTube·Netflix等、Twitter、Telegram、Apple | select | 六地区 url-test 组，初始香港；Apple 另有 DIRECT |
| 海外AI/中转站 | 私人 Mihomo 为 select，其余为 url-test | 美国-provider 自动子组 |
| Microsoft | select | 同一套美国-provider 自动子组及 DIRECT |
| Crypto | 私人 Mihomo 为 select，其余为 url-test | 台湾-provider 子组 |
| 国际券商 | select | 六地区自动组 |
| 支付与虚拟卡 | select | 六地区自动组 |

2026-10-24 用户确认安卓 Google 必须默认香港；先前美国对照不作为修复发布要求，源配置与静态检查已恢复香港默认，仍展示六地区候选。香港节点存在移动搜索可用性差异，应保存实测可用的香港线路。YouTube、Telegram、Apple 和其他客户端保留既定默认。Google DNS policy 继续引用 Google，实际地区随业务选择；保存选择可能覆盖首项，导入、完整重启后须另查实际选择与普通搜索入口，详见 [安卓 Google 修复](android-network-repair.md)。

地区-provider 子组本身为 url-test，单一机场来源并限制地区；每个地区组汇集所有机场的同地区节点。AI 与 Microsoft 共享美国子组，避免重复探测。公开模板使用占位机场，不包含私人订阅或机场清单。既有机场手动入口保留。

Surge 官方手册明确：smart 忽略嵌套策略组与内置策略；url-test 支持嵌套；include-other-group 递归导入成员节点。因此 `海外AI/中转站 = url-test, "美国-provider_a", ...` 才能保留子组候选层级。六地区组可以使用 include-other-group 收集全部机场手动组的节点，然后统一执行地区过滤。当前通用全地区 smart 组只展开真实节点，可以继续保留。

Surge url-test 的 interval 是测试结果有效期，使用且结果过期时触发重测，不等于固定后台周期；新版组级 url 参数无效，实际测速依赖 [General] 的 proxy-test-url 或节点 test-url。本次沿用既有全局 HTTP 测速地址。Mihomo 自动子组沿用 url-test、HTTPS 测速及桌面 300 秒/安卓 600 秒周期，固定地区子组主动检测；Microsoft 父组为 select，私人 Mihomo 的 AI、Crypto 父组也为 select，均不设置组级测速字段。

依据：[Surge 嵌套组](https://manual.nssurge.com/policy-groups/overview.html)、[smart 限制](https://manual.nssurge.com/policy-groups/smart.html)、[自动测试](https://manual.nssurge.com/policy-groups/url-test.html)、[导入成员语义](https://manual.nssurge.com/policy-groups/policy-including.html)。

国际券商使用唯一 multi_international_brokers 客户端入口，INCLUDE 原 hk_securities 香港覆盖；YouTube 专用规则早于 Google，Play 共用 CDN 仍归 Google。Store 跟随 Microsoft，Outlook 直连和既有更新拒绝优先级保留。工作白名单不增加 Apple 全域放行，FINAL 仍 REJECT。

手动入口的第一项仅为初始值，保存选择可能覆盖；已有长连接不保证立即迁移。安卓下载稳定组不恢复，Google 专属进程与 DNS 使用 Google 业务组。文件已更新不能代替客户端加载、界面与 DNS 出口验收。

## DNS 必须与业务选择相符

- Mihomo AI 的两个海外 DoH 改为 `#海外AI/中转站`，让自动选中的美国出口同时承接业务和 DNS。节点域名继续走国内 `proxy-server-nameserver`，避免依赖循环。
- 安卓按 AI → YouTube → Google 的顺序维护三个精确 rule-set policy。YouTube 与 Google 分别使用 `#国际流媒体｜YouTube·Netflix等`、`#Google`，并跟随各自的六地区选择组；DNS 不再指向已移除的下载稳定 fallback。
- 桌面与公开 Mihomo 仍只有 AI 专项 policy；普通业务默认国内双 DoH。Surge 继续 `[Host]` 的 AI 解析与 `ai_dns_us → 海外AI/中转站` 出站，不伪造 Mihomo DNS 字段。
- 国内 DNS、节点 bootstrap、Raw 下载例外、地区限制保留，Notion 入口改用节点选择；Surge 公司/家庭版的路由与 DNS 保持一致。

## 性能与后续优先级

1. 本轮的可证明收益是业务选择解耦、避免 YouTube 遮蔽 Play，以及四个手动选择入口不重复测速；按 provider 的自动子组需要周期探测。现有 TCP 并发、统一延迟、缓存、主动检测和切换容差已经比附件更完整，保留这些能力。
2. 真正的带宽优化应比较相同业务的首字节、连续下载吞吐、失败率、重试与出口稳定性，至少覆盖忙时和闲时；204 延迟只反映轻量连接，不能替代 YouTube 吞吐或 AI 流式响应表现。
3. 如果用户后续提供可持续更新的 naiixi 订阅，可把它作为现有多机场体系的一员；本次不从静态附件推测订阅地址，也不复制其节点凭证到公开仓库。
4. 不按一次测速删除机场、不把所有节点强制改成 AnyTLS、不激进关闭 QUIC，保持固定业务按 provider 检测和备用地区按需检测。Notion 复用节点选择，避免额外周期探测。

## 检查、发布与回滚

`check_service_groups.py` 接入性能基线，检查九个业务组唯一且可见、候选图无环、四个固定地区业务的所有 provider 子组来源和地区正确、业务规则实际接入、YouTube 顺序和 Apple 白名单边界。常用业务检查覆盖 TCP/UDP 首条命中；测试专门拒绝 YouTube 抢走 Play CDN、AI DNS 绕过业务组，以及选择层误改自动测速。

本轮发现历史安卓夹具通过字符串替换模板生成，业务组改名后替换可以静默不命中；已更新为先断言唯一锚点，再构造 Google/YouTube 选择层、DNS 和 Apple 更新拒绝顺序。安卓结构判断复用既有能力标记，不根据文件名片段猜测。负例必须确认实际发生变更，避免用原本不合法的夹具掩盖缺陷。

参考文件审计使用 `tools/audit_reference_profile.py`，只输出字段白名单统计。首次诊断暴露了整节 DNS 输出包含私人路径的风险，因此添加了凭证哨兵回归测试，禁止递归输出 DNS/hosts/节点或 YAML 解析异常原文。PyYAML 仅用于临时附件审计，先在任务专用目录准备依赖；仓库全量检查仍使用标准库，不依赖系统全局安装。

文件验证、核心语法验证和生产生效是三件事。更新私人远端后，对应设备仍需重新拉取配置；需要核对生成配置、业务组及选择值、规则首条命中、DNS 出口后才能确认生效。没有实际业务对照结果，不报告提速比例。回滚使用本次公私提交的反向提交，并重新构建检查、更新设备；无需改写订阅或清空所有客户端缓存。

依据：[Mihomo AnyTLS](https://wiki.metacubex.one/config/proxies/anytls/)、[代理组与过滤器](https://wiki.metacubex.one/config/proxy-groups/)、[手动选择](https://wiki.metacubex.one/config/proxy-groups/select/)、[DNS](https://wiki.metacubex.one/config/dns/)、[Surge select](https://manual.nssurge.com/policy-groups/select.html)。

本轮离线核心验证使用 Mihomo v1.19.31，使用临时目录内的合成文件 provider 和本地规则产物，只执行 `-t`，不启动监听、TUN 或探测私人机场。三份 Mihomo 配置均通过；此结果不代表其他版本或生产设备已加载。当前桌面运行配置的 141 个节点、22 个组及规则与附件体系一致，HTTP 控制器未配置；未切换它，也未测得新版 RuleMesh 的生产 DNS 出口或吞吐。Surge 官方手册本次网络访问返回 HTTP 错误，采用现有已用 select / policy-path / 过滤器语义并做结构检查，Mac 原生加载仍待设备验证（这是当时记录；2026-09-27 已成功读取上述官方组语义手册）。

## 2026-09-26 全量失败根因与防复发

39 项失败包含有效安全负例：业务标记曾触发提前返回，使 DNS、规则顺序、地区与最终兜底检查失效。现已移除该捷径，业务结构检查与性能基线累计执行；旧的“直接手选节点”断言改为 provider 自动子组断言，其他负例继续保留。

公开模板必须使用占位 provider，Surge 子组逐字复用既有机场手动组 policy-path，不能用机场别名拼接路径。两份 FlClash 子组周期分别为 300/600 秒，固定业务所有子组主动检测；全地区及其他地区容差 50，美国 100。六个地区组仍可由业务选择及规则引用，不再将隐藏状态作为验收条件。

统一券商规则只能调用一次，并清理被替代的孤立 provider；旧源规则和派生产物继续保留。`proxy/user_priority` 只维护 GoDaddy，尊嘉的重复域名和关键词已删除，不把 GoDaddy 合并进券商规则。移除域名时应同时检查首条命中规则和最终策略，避免把新增的显式直连误判为默认兜底。回归测试保护唯一性、完整 provider 覆盖、准确订阅来源、地区正负例、显式嵌套和 DNS/最终兜底保护。

## 2026-09-27 防复发

此前只检查解析后的组名集合，把 include-other-group 与显式引用视作同一种候选关系，遗漏了客户端会展平节点的实际语义。现在业务父组禁止 include-other-group 和 smart；检查器分别验证 select 与 url-test、共享美国子组、完整 provider 覆盖和地区限制。负例覆盖节点展平、smart 嵌套、遗漏机场、重复 YAML 字段和非六地区候选；保留 DNS 与工作拒绝边界测试。分块审计必须止于下一顶层节，避免把 rule-providers 的字段误认为最后一个策略组字段。

2026-10-24 安卓香港隔离归因复核：五条历史香港隔离项继续保留；现存矩阵能确认三条受信 302 跳转 google.cn，另两条只有超时证据，不能统称五条已证实跳转。三条确认项在私人安卓对应 provider 的 exclude-filter 中按完整名称排除，登记来源和证据于 x-rulemesh-android-provider-quarantine；不删除整个 provider，其他客户端不变。香港业务仍手动固定已验收线路，前置专用香港自动组与之分离；新节点或同名节点更换出口后仍需移动搜索实测。详见 docs/android-network-repair.md。

2026-11-01 Twitter/X：独立 `Twitter` 手动组复用 YouTube 的六地区候选，默认香港；`proxy/twitter` 前置于 Google 完整地址空间、国际媒体及 GFW。网页/API、t.co 短链与 twimg 图片/视频共用该选择，xAI/Grok 保留 AI 美国。普通 DNS 沿用默认国内解析，不添加 Twitter 专用 DNS policy；私人美国候选仍使用已登记单个美国落地，安卓香港沿用现有手动地区组。静态配置、客户端加载和实际 DNS/连接验收分别报告。

2026-12-21 迁移防复发：完整路径、provider id 与上游登记分类键必须分别预检，不能用一次文本替换推断分类已迁移。回归测试读取正式 YAML 登记，确认 Notion/GoDaddy 位于 proxy 分类；同时验证 TCP/UDP 首条命中、业务组绑定及尊嘉唯一源。

GitHub Raw 自举耦合：独立 `DOMAIN,raw.githubusercontent.com` 必须与 `general_proxy` 同步绑定节点选择，仍保留工作白名单显式入口与海外 Host 解析；只改 RULE-SET 会被前置内联 DOMAIN 遮蔽。真实配置的 TCP/UDP 常用业务检查覆盖这一情况。Store 不再直接调用美国汇总组后，该汇总组按备用地区设置 lazy，实际美国 provider 子组仍主动检测。
