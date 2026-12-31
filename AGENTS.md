# AGENTS.md

2026-12-22 新增「机场｜动态IP·住宅代理」可见六地区 select，默认香港。公开及日用配置通过 `region/multi/proxy_services` / `multi_proxy_services` 统一收录机场官网、动态 IP、住宅/ISP/移动代理，INCLUDE 原住宅代理清单。工作配置仅重绑原住宅代理清单和原有机场官网/浏览器例外。私有同步器从规则锚点提取策略名，订阅专用端点和 Mihomo provider 下载保留 DIRECT。扩充公开清单时按产品核实域名，并在本机比对私人 SUBSCRIPTION/SHARED 端点的精确和后缀重叠。iOS 从桌面派生，普通 DNS 使用国内双 DoH。详见 docs/proxy-services.md。

2026-12-22 新增“海外云服务器”可见 select，`region/multi/overseas_cloud` / `multi_overseas_cloud` 绑定六地区，默认香港。官网、控制台与明确国际站域名优先于通用直连和 Google/Microsoft 广谱规则，保留 AI、国内 DNS 精选直连及安卓 ChatGPT 包名兜底的紧邻顺序（检查器强制要求）。普通 DNS 使用国内双 DoH。同步公开模板、私人 Personal Surge 与 FlClash，iOS 从桌面派生；工作白名单不扩展。共享集团母域仅登记云服务入口，云租户资源后缀、服务器 IP 和 ASN 不纳入。域名清单详见 rules/region/multi/overseas_cloud.list。

2026-12-22 支付与券商修订：`region/multi/payment_crypto` 改名为 `region/multi/payment_services`（支付、加密支付、虚拟卡卡台），provider 为 `multi_payment_services`，绑定“支付与虚拟卡”；新增用户指定五个卡台域名。“香港券商”改为“国际券商”，客户端入口改用 `region/multi/international_brokers` / `multi_international_brokers`，INCLUDE 旧香港入口并增加美、日、韩各五家主要券商。两个父组均为可见 select，按香港、台湾、日本、韩国、新加坡、美国顺序展示六地区候选，默认香港且无 DIRECT，不带测速字段。同步公开模板与六份私人配置，iOS 从桌面重派生；安卓既有香港 select、AI/Crypto 地区、国内默认 DNS 与工作最终 REJECT 保持。工作仅授权本次支付/券商扩展。本条取代下文支付走节点选择、券商固定香港/逐机场候选的旧约定；维护及官方域名依据见 docs/payment-brokers.md。

2026-12-21 业务路由修订：`AI` 改名为 `海外AI/中转站`，`ai_us` 与 `ai_relay` 共用该组；保留美国机场候选与国内 AI 直连。`YouTube` 改名为 `国际流媒体｜YouTube·Netflix等`，承接 `proxy/youtube` 和 `region/hk/global_media`。Microsoft Store 跟随 Microsoft 的当前选择，允许美国机场子组或 DIRECT。住宅代理网站、Notion、GoDaddy、通用代理与精确 GFW 统一交给 `🚀 节点选择`。Notion 和 GoDaddy 源文件改为 `proxy/notion`、`proxy/user_priority`，provider 改为 `proxy_notion`、`proxy_user_priority`；尊嘉只在 `region/hk/hk_securities` 保留。普通 DNS 与中转默认国内，AI 专用 DNS 只同步组名，安卓视频 DNS 改为跟随国际流媒体｜YouTube·Netflix等；不扩展解析范围。工作白名单只重绑既有规则，仍不增加 Notion/GFW，最终 REJECT。本修订取代下文旧的 Notion 香港、Store 固定美国、中转/通用业务总自动和 YouTube 独立组约定。

## 仓库重点

- 2026-12-21 私人 FlClash 桌面/安卓删除 `👋 手动切换`、`♻️ 自动选择`，iOS 从桌面重派生。`🚀 节点选择` 保留六地区相对顺序并直接复用原手动组的全部 provider 与套餐排除条件；原总自动的普通规则及 rule-provider 下载出站改到节点选择。机场检查从节点选择复用过滤，不再依赖已删组；六地区、固定业务、GLOBAL、国内 DNS 与机场 provider 的 DIRECT 保持。仅适用于私人 Mihomo/iOS，不扩散到 Surge 或公开模板；维护与回归见 docs/flclash-group-display.md。

- 2026-12-21 用户授权微信/QQ 全流量强制直连。`rules/direct/wechat_qq_direct.list` 为单一源，优先入口在 AI 前、私人桌面 SOCKS5 入站之后；`cn_social_direct` INCLUDE 保留旧入口。同步两份公开模板、六份私人配置，iOS 重派生且仅域名识别。微信/QQ 域名使用国内默认 DNS 与真实 IP；禁止扩成腾讯云 ASN、共享云后缀或通用浏览器进程。FlClash 脚本可能覆盖完整规则，须核对选中脚本、生成配置与实际 `/rules`；`tools/wechat_qq_direct.py` 可对覆盖脚本追加幂等保护，详见 docs/wechat-qq-direct.md。本条覆盖下文 AI 第一条与仅 localhost 微信真实 IP 的历史限制，其他 AI/地区/工作边界保持。

- 2026-12-13 私人 GLOBAL 必须是 proxy-groups 第一组，其他组相对顺序保持；由 tools/flclash_group_display.py 生成并检查，桌面、安卓同步并重新派生 iOS。客户端默认分组排序与实际导入另验，不通过改名或改变候选实现置顶。

- 2026-12-12 私人 FlClash 显式定义 GLOBAL select，按当前 proxy-providers 与既有地区子组关系重建美国、台湾、香港候选，不按 provider id 拼接显示别名。禁止业务组、汇总组、原始节点、DIRECT/REJECT、额外订阅源或测速字段进入 GLOBAL；GLOBAL 不接入规则或其他组，规则模式 hidden: true。FlClash 0.9.4 全局模式忽略 hidden 并显示全部组，不能声称配置实现仅显示 GLOBAL；用户本轮选择只改配置。桌面、安卓同步并重新派生 iOS，详见 docs/flclash-group-display.md。

- 2026-11-26 私人 FlClash 增加“机场检查”可见 select 总组，逐 provider 的“机场-名称”select 子组 hidden: true，复用节点选择套餐排除条件与内嵌图标。不增加定时测速，不接入业务路由；机场清单变化时重建管理组，桌面更新后重新派生 iOS。按需入口 tools/check_flclash_providers.ps1，仅读实际生成配置登记的控制器；未配置即存活未知。详见 docs/flclash-provider-management.md。

- 2026-11-25 私人三份 Surge 改为机场原生直属订阅，取消 Sub-Store 依赖。七个机场组及逐机场地区子组使用已验证的原生 policy-path；聚合手动、全地区与六地区组仅通过 include-other-group 展开七个机场。节点 bootstrap 复用默认国内双 DoH，删除旧 proxy-node-domains 分享清单；在线闸门须核实实际节点 server 不命中 AI/Raw 海外 Host 例外。AI、Crypto、券商父组继续显式嵌套，工作白名单不扩展。仅改 Surge，不同步改变三份 Mihomo/iOS；详见 docs/surge-direct-subscriptions.md。

- 私人 FlClash 分组展示：美国/台湾/香港逐机场子组必须 hidden: true。全部组使用内嵌 SVG icon；安卓香港 select 与固定线路不变。总自动与全量手动入口已按 2026-12-21 修订合并进节点选择，不得恢复旧展示结构。桌面更改后重新派生 iOS；Surge 与公开通用模板不扩散此 UI 约束。隐藏状态不作为验收条件的历史说明仅适用于 Surge。详见 docs/flclash-group-display.md。

- 私人主配置统一按“rulemesh + 客户端 + 用途/平台”使用固定文件名：`rulemesh-surge-home.conf`、`rulemesh-surge-company.conf`、`rulemesh-surge-work.conf`、`rulemesh-flclash-desktop.yaml`、`rulemesh-flclash-android.yaml`、`rulemesh-clashmi-ios.yaml`。版本信息由 Git 历史记录；前两份是 Personal 家庭/公司版，`rulemesh-surge-work.conf` 仍为独立工作白名单。改名时同步检查清单、同步器、派生器与文档；检查器按明确文件清单识别私有配置。

- Clash Mi iOS 私有配置 `rulemesh-clashmi-ios.yaml` 由 `tools/derive_clashmi_profile.py` 从桌面配置及当前构建资产派生。先构建再派生；业务、机场与订阅同步块变更后重新派生，不手工维护第三套业务规则。iOS 进程匹配 off、检测周期 600 秒、TUN 交给应用、关闭 DNS/业务覆写，保留桌面 DNS 基线；阿里云 SSH 仅保留精确网段内联快照，不使用 ASN。静态检查与 iPhone 的实际 DNS/内存/连接验收分开报告，详见 `docs/clashmi-ios.md`。

- 源规则只维护在 `rules/`
- 构建产物只发布三条线：
  - `dist/surge/rules/`
  - `dist/surge/dns/`
  - `dist/mihomo/classical/`
- 不要重新引入这些已废弃目录：
  - `dist/surge/domainset/`
  - `dist/mihomo/domain/`
  - `dist/mihomo/ipcidr/`

## 构建入口

- 同步后须在新快照构建完成后运行全套测试，再提交。精确 GFW 的单标签过滤仅作用于 `proxy/gfw_precise`，见 `docs/flclash-performance.md`。公开同步更新阿里云 SSH 精确网段时，桌面配置即使没有变化也要在本机按新产物复核 iOS 内联快照，详见 `docs/clashmi-ios.md`。

- Windows 本地与 Codex 会话统一优先使用 `tools/build_rules.ps1`
- 构建会先删除再生成 `dist/` 产物与 `build-report.json`；全仓 BOM、文件读取和最终 Git 差异审计必须等待构建或 `tools/check.ps1` 完整退出后串行执行，避免把构建中间态误判为文件丢失或额外变更。
- 工具运行构建/检查等长命令时保留完整执行结果（含 session_id 和 exit_code），不要只提取 output；返回会话后继续等待该会话退出，再判断是否通过。
- 不要默认直接跑 `python tools/build_rules.py`
- 这个包装脚本会优先探测：
  - `$env:RULEMESH_PYTHON`
  - 仓库内 `.venv\Scripts\python.exe`
  - `%LocalAppData%\Programs\Python\Python314\python.exe`
  - `python`
  - `py -3`

## Codex 注意事项

- 在 Codex Windows 沙箱里，`python` / `py -3` 可能不可用，即使 Python 已安装
- 使用 `rg` 搜索以连字符开头的模式（例如 `-Target`）时，必须在模式前加 `--`，避免被解析成命令行选项；所有 `--glob` 等选项必须放在 `--` 之前，不能写到路径列表后被当成文件名
- PowerShell 不会替 `rg` 展开任何路径通配符（包括 `tools/check*.py`、`docs/examples/*`）；统一传实际目录并用 `--glob` 筛选。读取未确认存在的文件前先用 `rg --files` 定位，避免从业务简称猜测文件名；`.gitattributes` 等根目录隐藏文件也须加 `--hidden` 逐仓确认，不能由私人仓库存在推定公开仓库也存在。命令失败必须立即处理，不能由后续读取成功掩盖。
- PowerShell 的语句级 `foreach (...) { ... }` 不能直接在右花括号后接管道；需要继续 `Format-Table`、`Where-Object` 等处理时，先把循环结果赋给任务专用变量，或用 `@(...)` 收集后再接管道
- PowerShell 的 `New-Item` 不支持 `-LiteralPath`；创建已验证的明确路径时使用 `-Path`，不要把其他文件 cmdlet 的参数习惯直接套用到 `New-Item`
- `rg` 未命中时会以退出码 `1` 结束；把“确认不存在”作为预期结果的审计命令应单独处理该退出码，避免让后续已完成的检查被误报为失败
- 重跑任务临时验证脚本前先检查其 `param` 块或 `Get-Help`，显式传入全部必需参数，不要假设临时脚本可以无参数运行
- 对包含多个重复 `[Rule]`、`dns:` 或同型多行字符串的测试 / 配置使用 `apply_patch` 时，补丁上下文必须带唯一函数名、节名或文件级锚点；应用后先检查实际命中区块，再运行测试，避免修改到更早的相似夹具
- 诊断或编辑 Surge 节时必须匹配独占一行的节标题并断言目标唯一，不能用 `split('[Rule]')` 或全文替换 `[Host]`；注释也可能引用节名，误命中会造成规则全部漏检。多文件替换应先核对全部锚点，脚本非零退出后必须立即停止，不能用后续 Git 命令的退出码掩盖失败。
- 当前机器已确认存在的解释器路径是：
  - `%LocalAppData%\Programs\Python\Python314\python.exe`
- 如果直接执行该解释器出现 `Access is denied`（访问被拒绝），这是沙箱限制，不是仓库问题；需要申请提升权限后再运行
- 维护解析后的私人当前配置目录中的 `sync_private_subscription_direct.ps1` 这类 Windows PowerShell 私有同步脚本时，不要直接硬编码中文或 emoji 策略组名；UTF-8 无 BOM 的 `.ps1` 在 Windows PowerShell 5.1 下可能被按本地代码页误读，导致 Mihomo / Surge 配置里写出乱码策略组名并触发 `proxy not found`。优先保持脚本源码 ASCII-only，或从目标配置提取现有策略组名后再写回
- 运行上述私有订阅同步脚本时必须显式传入 `-Target surge`、`-Target mihomo` 或 `-Target all`；用户明确要求只改某一客户端时，只运行对应目标，不得用共享源文件为理由顺带改动另一客户端
- 上述私有订阅同步脚本在生成 Surge 的 `AND,((PROCESS-NAME,...),(...)),策略名` 逻辑规则时，末尾策略名必须裸写，不要再套双引号；`RULE-SET,...,"🚀 节点选择"` 这类普通规则允许带引号，但 `AND` 规则若写成 `...,"🚀 节点选择"`，Surge 会把引号算进策略名并报 `unknown policy`
- 维护解析后的私人当前配置目录里的私有机场 provider 时，如果某个机场同时存在“入口域名”和“真实落地主机”，默认两者都要加入私有订阅端点源；优先使用精确 `DOMAIN` / `IP-CIDR`，不要用无必要的宽后缀覆盖，也不要只保留入口域名，否则 FlClash 桌面端 / Mihomo 可能在刷新 provider 时走偏、报 EOF，或把本地缓存刷成不完整内容
- 维护两份 Mihomo 私有配置里的机场 `proxy-providers` 时，默认每个机场 provider 都要显式保留 `proxy: DIRECT`，表示 Mihomo 后台下载 / 更新订阅 URL 直连；普通流量按已确认用途区分：官网与官网/订阅共用端点由精确规则交给「机场｜动态IP·住宅代理」，订阅专用端点为 DIRECT；不使用 Surge 的 `PROCESS-NAME + 域名` 逻辑规则，也不要把 `rule-providers` 拉 GitHub 规则集用的代理出站逻辑套到机场订阅 provider 上
- 对会按请求头协商响应格式的私有机场 provider，先实际探测返回内容；若通用 Mihomo 标识不能稳定返回 Clash YAML，可在该 provider 上显式使用已验证的 `header.User-Agent`，并让两份 Mihomo 配置保持一致
- 检查当前全部机场 provider 的有效期与可用性时，默认采用 30 秒目标、60 秒上限的只读快速路径：
  - 仅以两份 Mihomo 配置 `proxy-providers` 下的二级键为当前清单，并先核对名称、直属 `url`、`proxy: DIRECT` 与 `header.User-Agent` 是否一致；任一不一致时停止外部探测并先报告配置漂移。解析直属四空格 `url`，不得把六空格的 `health-check.url` 当成订阅地址，也不得用运行目录中的旧缓存反推当前清单
  - 因机场 provider 固定为 `proxy: DIRECT`，订阅探测必须使用相同 User-Agent 且显式绕过系统代理；PowerShell 路径统一使用 `HttpClient` + `SocketsHttpHandler.UseProxy = false`，任务开始即对全局 `CancellationTokenSource` 调用 60 秒 `CancelAfter`，每请求 linked token 再调用 10 秒 `CancelAfter`，并发成批检查 HTTP 状态、顶层 `proxies`、`Subscription-Userinfo` 到期与剩余流量。不得把 `Invoke-WebRequest -OperationTimeoutSeconds` 当作完整请求 deadline；单项只可在全局预算仍充足时短重试一次
  - 运行中的 FlClash 只读取实际已配置的 Mihomo HTTP 控制器；`external-controller` 与 `external-controller-pipe` 都为空时报告运行态未知，不能把 FlClash 私有 IPC 当 HTTP 管道。已配置管道使用 linked token 的 `ConnectAsync` / `WriteAsync` / `ReadAsync`，只请求一次 `/providers/proxies`；存活节点必须同时满足 `alive = true`，并按实际客户端的 `health-check.interval` 判断最新 `history` 的新鲜度且 `delay > 0`。`history` 为空、过旧或时间不可解析只能报告“存活未知”；不得猜测 TCP 端口或把 mixed-port 当控制端口
  - 结论必须拆成端点 / 内容、配额、日历有效期与运行态四项：明确 `0 < expire <= now` 或在有效正数 `total` 下 `upload + download >= total` 时总体无效；`Expire = 0`、缺失配额或缺失到期时间只能报告“服务端未提供”，不能擅自解释为永久有效；其余项通过且至少一个节点有近期成功健康历史时才可报告当前可用，个别节点失败不影响结论
  - 默认不得调用可能长时间阻塞的强制 `/healthcheck`、启动隔离 Mihomo、重载客户端或反复试错；运行态不可读时，立即把订阅有效与节点存活拆开报告证据缺口，只有用户明确要求深挖时才升级验证
  - 常规检查由主流程一次完成，不先分派多个重复审计；子审计结果必须由主流程复核后才能使用。输出只保留 provider 名、HTTP 状态、节点计数、存活计数、剩余比例与到期时间，不得输出 URL、token、节点名、server、控制器密钥、header 或响应正文
- `tools/check.ps1` 每次必须执行 `check_private_subscriptions.py` 在线订阅闸门；两份 Mihomo 清单先一致，再以 DIRECT 和原 User-Agent 并发验证。HTTP/解析失败、空 proxies、明确过期或流量耗尽均失败；私人配置、PowerShell 7 或已登记的 `requirements-check.txt` 依赖缺失不能跳过。YAML 必须使用正式解析器，不能用临时子集解析器或全文 name 计数替代；依赖在长期 `.venv` 中预先安装，检查过程中不自动安装。配额/到期缺失或零值只标记未提供；订阅下载与节点存活、设备 DNS 验收分别报告。公网 CI 只运行脱敏离线回归，不传私人订阅。
- 用 Mihomo 原生 `-t -d` 做临时语法检查时，`-d` 必须指向已确认位于任务临时目录下的专用目录；PowerShell 变量不得使用大小写不敏感的 `$home` / `$HOME`，避免把缓存或数据库误写到用户主目录
- 私有机场 provider 若发生重命名（例如机场别名变更），除同步更新 `current` 下的 Mihomo / Surge 配置外，还要检查 FlClash 桌面端 运行目录中的旧 provider 缓存、辅助 profile、remote profile 注册项与历史当前项；避免新旧 provider id 并存，导致 UI 继续读取旧缓存或把问题误判成“节点被过滤”
- 2026-09-09 用户已批准性能基线：普通业务默认国内双 DoH，海外 AI（含 Google AI）美国出口与独立海外解析；Crypto 台湾、明确日本入口与香港券商保留地区，其余海外代理自动择优。完整约束见 docs/performance-baseline.md；不得恢复旧版默认海外 DNS 和大量镜像 policy。
- Surge 直属模式的节点 server 使用默认国内双 DoH；需要额外隔离时按 Surge `[Host]` / DOMAIN-SET 语义设计，不伪造 Mihomo 的 `proxy-server-nameserver`。`use-local-host-item-for-proxy` 默认保持 `false`。
- Surge profile 不要写 `dns-mode = fake-ip`；Fake IP 由 Surge Enhanced Mode / VIF 运行时提供，Mac 端在 Surge 里启用 Enhanced Mode，不要把 Mihomo / Stash 的 `dns-mode` 搬进 Surge
- Surge 的 `skip-proxy` 不要再放行 Apple `17.0.0.0/8`；macOS 更新入口已收敛到 `region/us/macos_update_us`，必须让前置拒绝规则和后续美国分流规则有机会命中
- 给 Surge / Mihomo 新增 DNS、fake-ip、Tun 或透明代理字段前，必须先按目标客户端自己的 profile 语义确认；不要用“另一个客户端有同名或近似字段”来推断可用性
- Surge 私有配置允许继续维护自己的复杂 DNS 版本；不要因为 Surge 正常，就反推 Mihomo 私有文件也应保持同样结构
- 两份 Mihomo 与公开模板采用国内 nameserver + AI 专用 nameserver-policy + 国内 proxy-server-nameserver bootstrap；ipv6、use-hosts、use-system-hosts、respect-rules 均为 false，开启 tcp-concurrent，保留 ARC 与 fake-ip。
- 新版静态检查与生产运行态必须分别报告。历史 v1.19.25 查询未命中模拟 resolver；即使静态检查已通过，DNS 路由运行时仍未确认时也不得声称已经生效。
- 两份 Surge Personal、两份 Mihomo 与公开模板的通用 FINAL/MATCH 按 2026-09-12 用户要求使用 DIRECT；仅工作白名单保持 FINAL,REJECT，前置代理规则继续使用指定组；FlClash 桌面 provider 与 url-test 使用 interval: 300、安卓使用 600；provider 与实际业务组 lazy: false，备用地区组 lazy: true，全地区 tolerance: 50、美国 tolerance: 100。全地区组只排除套餐占位项，不限制地区标签。
- 全部配置的 ai_us 必须紧随微信/QQ 强制直连并包含 Google AI；仅已授权私人桌面 SOCKS5 7898 入站与微信/QQ 优先入口允许前置；国内精选直连、日本精确入口、Crypto 台湾和香港券商在 google_hk 完整 IP 规则前。google_hk 兼容路径和官方完整地址空间保留；Google、国际流媒体｜YouTube·Netflix等、Twitter、Telegram、Apple 展示香港、台湾、日本、韩国、新加坡、美国六个地区自动组；Apple 在六地区选项后追加 DIRECT。AI 与 Microsoft 按 provider 保留美国自动子组，Crypto 按 provider 选择台湾节点，国际券商与支付与虚拟卡手动选择六地区，AI、Crypto、国际券商、支付与虚拟卡不提供 DIRECT；Microsoft 父组使用 select，手动选择美国子组或 DIRECT。
- Mihomo 私有文件里的机场 provider `health-check.url` 与纯代理 `url-test` 组测速 URL 使用 HTTPS `https://www.google.com/generate_204`；Microsoft 父组为 select，不设置组级测速字段；Notion 规则复用节点选择组，不得恢复独立 Notion 策略组
- `proxy-node-domains` 仅保留为旧聚合模板的兼容方案：必须来自实际节点 server、过滤 IP、每行一个域名，且生产设备可直接访问；不得混入订阅、面板或目标网站。2026-11-25 起私人原生 Surge 不再引用该清单，不恢复 Sub-Store 分享依赖。
- 涉及代理、旁路由、Surge、Mihomo、Sub-Store、DNS、DoH、fake-ip、mapping、Tun、透明代理或规则分流时，默认同时检查 DNS 出口；不能只验证“网页能打开”

## 本地 Surge 监控约束

- `tools/monitor_surge.py` 与 `tools/install_surge_monitor_macos.sh` 组成只读监控层；采集器只能调用 Surge CLI 的 `dump` 类命令与公共轻量 HTTPS 探测，不得自动执行 `set`、`reload`、`flush dns`、`switch-profile`、策略切换、外部资源更新或配置编辑
- 日报只能生成 `RM-INV-*`，状态为 `pending_investigation_approval`；用户回复 `批准调查 RM-INV-*` 只授权只读调查，不能授权任何变更。调查形成精确 diff、风险、回滚与复测步骤后，必须另行生成不可变的 `RM-EXEC-*` 并获得第二次明确批准才可实施
- 原始 CLI 输出只能在内存中解析；不得落盘 URL 路径 / 查询、设备名、MAC / 客户端 IP、真实策略 / 节点名、header、body、原始 profile、订阅 URL 或密钥
- 允许落盘的主机名只限关注目标和失败 `FINAL` 候选；设备、策略、DNS 答案、远端地址与事件只保留随机盐生成的不可逆摘要。全量请求去重键固定保留 1 小时加一次清理间隔，关注请求明细固定保留 36 小时，其余采样和建议索引默认保留 14 天
- macOS LaunchAgent 使用 `com.rulemesh.surge-monitor`，运行副本位于 `~/Library/Application Support/RuleMesh/surge-monitor/runtime`，避免直接读取受 TCC 保护的仓库目录；修改监控程序或国内 DNS 分类清单后必须重新运行安装器同步运行副本
- Codex 每日任务必须调用状态目录中的已安装运行副本与运行配置，只运行只读 `report` 并发送 `RM-INV-*`；不得在无人值守任务中运行 `collect`、接受 `RM-EXEC-*`、修改 Surge、编辑仓库、提交或推送
- 飞书 Webhook 只能作为 Scheduled 日报的旁路提醒：默认由本地守护进程在每日 `09:05 Asia/Shanghai` 发送采集质量与待查看项数量，不发送证据、域名、`RM-*` ID 或配置。飞书回复永远不构成调查或执行授权；Webhook 配置 / 网络失败不得阻断采集、`report` 或 Scheduled，真实 URL / 签名密钥只允许保存在状态目录的私有 `config.json`

- 2026-10-23：Webshare 网站与其他 24 个住宅代理网站域名保留；删除 ips5 专项直连、五份 AWS 地区 IP、链式 SOCKS5 与阿里系强制代理的源规则、登记、专用同步代码及产物。私有链式节点、负载均衡池和拨号引用一起清理。1Password 官方快照合并到 proxy/general_proxy，Polygon/BSC RPC 快照合并到 region/tw/crypto_tw，继续上游更新；通用代理与 Crypto 台湾出口、默认国内 DNS 保持。AdsPower 资产继续保持删除。
- GeoIP 直接使用 MetaCubeX/meta-rules-dat 持续更新的 country.mmdb，不再经由本仓库 Release；未定制公共资源优先活跃上游，自定义规则继续使用 dist。
- 批量替换出口前列出地区例外，并从实际业务路由解析目标组；多个组可复用地区过滤器，不得假定美国组唯一。

## 仓库默认流程

- 2026-11-07 当前修订：全部六份私人配置取消美国链式代理，直接使用机场美国节点。AI 的候选为逐机场美国自动组（美国-724、美国-kuibenvpn 等，低调显示美国-didiao、provider id 仍为 diidao）；Mihomo/iOS 的 AI 为 select，Surge 的 AI 保留 url-test 并显式引用这些子组。Microsoft 复用同一套美国子组并保留 DIRECT，Store 跟随 Microsoft，六地区菜单的美国使用普通机场地区自动组。移除 SOCKS5 落地、美国线路入口、六个地区接入组、拨号字段、专用 UDP 拒绝及 x-rulemesh-us-chain 登记。Crypto 台湾、香港业务、日本入口、默认国内 DNS 和工作最终 REJECT 不变；设备验收保持 Wi-Fi，验证真实美国机场业务与 DNS，不固定旧购买 IP。 现行设计见 公开仓库 docs/us-airport-direct-20261107.md。

- 2026-10-24 要求的任务收尾验收（2026-10-30 更新单美国出口结构）：运行 `tools/check_task_acceptance.py --settings <公开仓库外本机JSON>`，先完整 `check.ps1`（含订阅下载/有效期/配额闸门），再在 Wi-Fi 上采集本次安卓 VPN、移动 Google 普通首页/搜索、DNS、美国机场 AI trace 与香港普通机场路径；不再要求匹配旧链式固定 IP，不检测纯净度。无设备或控制器时必须报告未验收并失败，禁止复用旧报告或以节点名称/204 代替。配置导入另验 Chrome、重启、备份源一致性；详见 docs/task-acceptance.md。
- 此前仅限安卓的授权已由用户明确扩展到六份私人配置；公开模板不带私人链式资产，工作白名单不得扩大。
- 2026-10-24 冷启动验收发现香港 url-test 的健康失败会触发未验收线路回退。私人安卓共享香港地区组改为可见 select，删除组级测速字段并保存实测线路；保留历史“香港-自动选择”组名兼容引用，其他客户端保持原型。Google/国际流媒体｜YouTube·Netflix等/Telegram/Apple 等业务的香港候选共享该选择；Notion 已改用节点选择。线路失效由本轮设备验收明确报告，不自动跨节点或地区掩盖。

- 动手前先按“源规则、上游登记、公开文档/模板、构建与检查脚本、私有同步项”给本次任务分类；高风险联动没分清前，不要直接编辑
- 对本仓库的任何实际修改，默认同时同步更新解析后的私人当前配置目录中对应文件；除非用户明确说明不要同步
- 修改前后都要在解析后的私人当前配置目录中判断是否存在对应文件；只有存在对应关系时才同步；若本次没有对应同步项，最终回复中必须明确写出“本次无对应同步项”
- 私有配置目录解析必须以实际仓库布局为准：优先使用 `%USERPROFILE%\Desktop\rulemesh-local\current`；若该目录不存在、但 `rulemesh-local` 根目录直接存在五份主配置与同步脚本，则使用仓库根目录作为当前配置目录，不要凭空创建 `current` 或因此跳过同步，并在最终回复说明实际路径
- `%USERPROFILE%\Desktop\rulemesh-local` 是独立的私有 Git 仓库，远程默认分支是私有配置的最终数据源，本地目录仅作为工作副本；不要把它嵌入或合并到公开 `rulemesh` 仓库
- 根目录 `private-repository.json` 是私人仓库远程地址、本地默认路径与布局候选的机器可读单一登记；当前登记仓库为 `vtgpcmsvgs/rulemesh-local`，恢复流程见 `docs/private-repository-bootstrap.md`
- 同一 GitHub 账号的登录状态不会自动建立本地目录映射；当 `rulemesh-local` 在本机不存在时，必须先读取登记文件、通过 GitHub 查询登记仓库并按文档恢复，不能直接声称私人配置不存在，也不能新建同名空仓库
- Codex 沙箱若把已登记私人仓库报为 `dubious ownership`，只对当前命令使用 `git -c "safe.directory=<已确认的私人仓库绝对路径>" ...`，不要修改全局 `safe.directory`；PowerShell 中包含 `@{upstream}` 的 Git revision 必须整体加引号，避免被解释为哈希表语法
- Codex 当前工作区若只允许写公开仓库，私有同步脚本可能在 `WriteAllText` 阶段报 `Access denied`；这是独立私人仓库的沙箱写权限限制，应在确认目标绝对路径后申请提升权限重跑，不要误改脚本或配置来绕过
- Windows PowerShell 5.1 的一次性诊断命令禁止使用 `$HOME` / `$home`、`$Host` / `$host` 等自动变量名作为临时变量；变量名大小写不敏感，会与只读系统变量冲突。统一使用带任务语义的变量名（例如 `$endpointHost`）。哈希计算不要依赖较新 .NET 的 `SHA256.HashData` 或 `Convert.ToHexString`，统一使用 `SHA256.Create()` 与 `BitConverter`
- 跨 Windows PowerShell 5.1 与 PowerShell 7 检查文件 BOM 时，不要使用版本语义不一致的 `Get-Content -Encoding Byte`；统一用 `[System.IO.File]::ReadAllBytes()` 读取前三个字节后判断，避免验证命令本身因版本差异失败
- Codex 沙箱若不允许写 `.git/FETCH_HEAD`、索引或对象库，`git fetch` / `add` / `commit` 应在确认仓库路径后申请提升权限；不要把后续只读命令的成功退出码误当成前一个 Git 写操作也已成功
- 修改 `rulemesh-local` 前先确认工作区、当前分支和远程同步状态；修改完成后必须提交并推送，且只有远程推送成功并确认本地未领先远程时才算私有配置同步完成
- 私有仓库可以完整纳管配置内容，但检查、提交和验证过程中仍不得在回复或日志中回显真实订阅地址、密钥、签名、证书参数或其他敏感值
- 检查私有配置时，脱敏必须在命令或工具产生输出之前完成；不要先输出整行再事后遮盖。默认只查看字段名、命中计数、哈希或已经替换 URL、令牌、密钥与证书参数的片段
- `.rulemesh.local.json` 诊断只允许输出键路径或字段存在性，不输出任何值；只替换 URL 的正则不能保护 `secret`、`access_key_id`、`access_key_secret` 等独立凭据字段，禁止用它包装整份 JSON 输出。
- 私人仓库使用 `.gitattributes` 的 `* -text` 时，保留未修改行的既有换行风格；新增或重写行统一使用 LF，并在提交前运行 `git diff --check`，避免 CR 字符被识别为行尾空白
- Git 差异审计保留仓库既有 `core.autocrlf` 和属性规则；不要为隐藏 LF/CRLF 提示临时设置 `core.autocrlf=false`，否则会将现有 CRLF 工作副本整文件误报为新增及行尾空白。输出过大时应捕获命令结果并汇总，不改变换行语义。
- 修改私人仓库名称、所有者、默认分支、本地默认路径或布局候选时，必须同步更新 `private-repository.json`、`docs/private-repository-bootstrap.md`、`README.md`、本文件与对应检查脚本
- 修改完成后，必须检查整个仓库中同类问题是否仍然存在，并检查是否有耦合项、重复项、残留项；发现后应一并处理或明确报告
- 公私仓库提交前都必须先 `git fetch` 并检查本地分支相对远端的 ahead / behind；只要 behind 非零，必须先完成 rebase 或其他明确的集成处理并重新验证，不能把 `rev-list` 检查与 `commit` / `push` 放进不会按结果中止的无条件命令链
- 同一工作区有并发提交时，发布前逐笔比对 `git log --oneline origin/main..HEAD` 和已确认的提交范围。仅检查落后数无法发现多出的本地提交。PowerShell 比较两个变量保存的提交时使用 `git diff --name-only $base $tip --`，避免未加引号的 `$base..$tip` 被错误解析。
- 任务执行中一旦出现命令失败、错误假设、用户纠正、验证失败、回滚或安全边界误触，自动触发“现象—根因—修复—防复发”经验沉淀，不等到用户再次提醒
- 错误经验必须在当前任务内落到最窄且可执行的位置：能机械验证的优先新增测试、检查或 guardrail；不能机械验证的写入对应脚本注释、专项文档或 `AGENTS.md`，并删除会诱发同类错误的旧说明
- 沉淀前先区分可复现的仓库问题与一次性外部故障；临时网络波动、外部服务偶发失败不写成永久规则，但要记录本次验证限制。每次沉淀后重新执行受影响的最小验证与全量检查，形成持续迭代闭环
- 提交前默认运行 `powershell -ExecutionPolicy Bypass -File tools/check.ps1`；若因为环境或权限限制无法执行，必须在最终回复中明确说明
- `tools/check.ps1` 默认包含 `tools/check_change_guardrails.py` 变更联动闸门：当前对“源规则 `.list` 新增 / 删除 / 重命名未同步 `rules/upstream/sources.yaml` 与 `rules/upstream/merge.yaml`”以及“`docs/rule-authoring-style.md` 变更未同步 `AGENTS.md` 与 `README.md`”直接失败；其余高风险联动至少会显式提醒
- 新增、删除或重命名 `rules/{reject,direct,proxy,region}/` 下的 `.list` 源规则文件时，必须同步更新 `rules/upstream/sources.yaml` 与 `rules/upstream/merge.yaml`
- 新增或调整默认对外使用的规则入口、规则顺序、策略含义或公开模板行为时，必须同步更新 `README.md`、`docs/usage-surge.md`、`docs/usage-mihomo.md`、`docs/examples/surge-public.conf`、`docs/examples/mihomo-public.yaml`
- 若本次修改影响使用方式、规则组织、构建方式、产物结构或维护约定，必须同步更新相关文档
- 2026-05-07 下线的两类激进 `reject` 入口不再恢复到源规则、公开模板或私有配置，除非用户明确要求重新启用
- 私有 `rulemesh-surge-work.conf` 属于长期特化的工作路由白名单配置；它与两份 Surge Personal、`rulemesh-flclash-desktop.yaml`、`rulemesh-flclash-android.yaml` 从现在起允许永久不一致，不得因为“统一模板”或“对齐 personal 配置”而回滚
- Surge Personal 固定维护家庭版 `rulemesh-surge-home.conf` 与公司版 `rulemesh-surge-company.conf`；两者只允许用途标识和 MITM 不同，路由与 DNS 结构必须同步。Personal 专用的 `personal_priority_hk`、`proxy/notion`、`hk_securities_aggressive`、`apple_direct`、`outlook_direct` 不得同步进工作白名单；2026-09-16 Store 专项（出口跟随 Microsoft）是已批准例外，在工作配置中必须晚于更新拒绝。
- 工作配置也使用默认国内 DNS；可保留小型 cn_dns_domains，不引用性能型清单，DNS 调整不授予流量放行。
- 维护 `rulemesh-surge-work.conf` 时，默认应维持“仅放行明确白名单入口，其余流量对工作电脑统一 REJECT”的原则；若要恢复广谱放行（如 `proxy/gfw`、广谱 `direct`、`FINAL` 兜底放行），必须得到用户明确确认
- 工作白名单保留既有精确放行、设备条件与观察规则，新增 cn_social_direct 精确直连；AI 美国、Crypto/RPC 台湾、明确日本入口与香港券商保留地区，其他代理自动择优。AWS 地区 IP、链式 SOCKS5 与阿里系强制代理资产和调用已删除；最终保持 FINAL,REJECT，不恢复 cn_direct 或 gfw 广谱放行。
- region/hk/wps_kdocs 按 2026-09-18 用户要求统一 DIRECT，取消香港地区展示出口要求；历史路径与 hk_wps_kdocs provider 名仅作兼容，不代表出口。七份配置均早于 Google 广谱，DNS 保持默认国内；工作白名单仅保留该专项放行，最终 REJECT 不变。
- GitHub 在该工作路由文件中除 `github_ssh_direct` 外，还允许紧随其后保留 `DOMAIN,raw.githubusercontent.com` 下载入口与一条广覆盖 `DOMAIN-KEYWORD,github` 观察兜底；它们用于显式放行 GitHub Raw 规则产物下载，并发现 SSH / Raw 之外的漏网之鱼，不得被“去重”或“收敛”掉
- GitHub Raw 下载链路默认还应保留独立 `[Host]` 解析例外；当前私有配置使用 `raw.githubusercontent.com = server:https://cloudflare-dns.com/dns-query`，避免规则产物下载回落到本地/国内系统 DNS；但这不是代理节点 bootstrap，不能影响 `proxy-node-domains` 继续使用 AliDNS DoH
- AdsPower 已按 2026-10-23 用户业务撤销要求删除域名、进程与专用规则资产，检查器继续拒绝恢复这些调用。2026-11-20 用户另行授权私人桌面版复用 SOCKS5 `127.0.0.1:7898`（`socks-port: 7898`、`allow-lan: false`），首条 `IN-PORT,7898` 按 2026-11-22 用户修订必须引用既有 `🚀 节点选择` select 组，出口跟随该组当前选择，不再从 `proxy_gfw` 推导自动组；禁止再创建同端口的 listeners；AdsPower 全局手动配置 SOCKS，不逐个维护环境代理端点，不改普通规则或 DNS。iOS 派生前校验并剥离桌面 SOCKS 端口及首条 IN-PORT 规则；安卓、Surge 和公开通用模板不增加入口。文件构建与用户自行导入、DNS/连接验收分开报告。详见 docs/adspower-desktop-upstream.md。Webshare 网站与其余 24 个住宅代理网站域名保留，网站访问和购买的 IP 必须分别确认；历史清理见 docs/business-rule-cleanup-20261023.md。
- Outlook 直连覆盖邮件、精确共享登录与认证资源，不扩大到 Microsoft 根域；共享认证也影响其他应用。2026-09-16 Microsoft Store 专项按 2026-12-21 修订跟随 Microsoft，通用 Microsoft（含中国服务）保留美国代理候选并追加 DIRECT，默认国内 DNS 不变；工作及 FlClash 的既有更新拒绝仍优先。
- 上述工作路由白名单特化只适用于工作路由文件本身，不自动扩散到两个 `personal` 配置，也不要把 `personal` 配置的通用结构反向覆盖到该工作路由文件
- 只要工作路由白名单逻辑、适用范围、维护边界发生变化，必须同步更新 `docs/surge-work-cluster-whitelist.md`、`README.md` 与相关使用说明，避免后续失忆式回滚
- 若本次任务产生了实际文件变更，且用户没有明确禁止提交，则默认在验证完成后提交 git commit
- 如果上述任一步无法执行，不得静默跳过；必须在最终回复中明确说明未完成项、原因以及阻塞点
- 只有实际执行过构建、检查、`git status`、全仓搜索等动作，最终回复里才可写“已验证”“已检查”或等价表述；不能把推断写成已完成
- 最终回复默认应包含：同步状态、全仓检查结果、文档更新情况、验证结果、提交状态

## 源规则编排约定

- `region/multi/ai_relay` 承接经核实的第三方中转与模型聚合网关。OpenAI/Anthropic 兼容协议和供应商目录的 aggregator 标签不足以证明中转性质。模型厂商原生 API、纯推理/算力平台不整包导入，共享母域只登记确认的服务主机。OpenRouter 已迁出 `ai_us`。两个规则集共用“海外AI/中转站”组，中转域名沿用默认国内 DNS。新增时核对首条命中为 `ai_relay` 并检查 AI 专用 DNS 遮蔽，详见 `docs/ai-relay-classification.md`。

- 修改 `rules/{reject,direct,proxy,region}/` 下的中大型 `.list` 源规则文件时，默认按“同平台 / 同服务聚合展示 + 上游优先 + 本地兜底”维护，不要把显式域名和关键词兜底简单堆成一坨
- 文件头必须先写清楚：这份规则负责什么、不负责什么、与相邻规则文件的边界是什么、客户端顺序上应放在哪里
- `IP-CIDR`、`IP-CIDR6`、`GEOIP`、`IP-ASN`、`ASN` 这类 IP 判断规则构建时默认补 `no-resolve`；纯 IP 规则集在客户端 `RULE-SET` 调用层仍建议保留 `no-resolve`
- 同一小节内部默认顺序是：
  - 小节注释
  - `INCLUDE,upstream/...`
  - 显式域名 / 网段 / IP 入口
  - `DOMAIN-KEYWORD` 或其他高价值兜底
- `ai_us`、`ai_cn_direct`、`bytedance_direct`、`google_hk`、`crypto_tw` 这类多平台或多服务混合文件，优先按平台或服务分组
- `wps_kdocs` 保留历史 region/hk 路径兼容，实际统一 DIRECT；客户端必须排在 Google 广谱及 `cn_direct` 前，并检查 DNS 不残留海外解析例外
- region/hk/global_media 继续承接上游主体与 X/Twitter，默认自动择优；Polymarket 的显式后缀与关键词维护在 region/tw/crypto_tw，台湾出口优先于媒体广谱。
- `cn_direct`、`telegram` 这类入口型或通用基础兜底文件，可以保持“上游主体 + 本地最高优先级兜底”的简单结构，但仍要把边界写清楚
- 本地兜底只补“真实需要、上游暂未稳定覆盖、或需要更激进覆盖”的高价值入口，不要把本地规则膨胀成上游镜像
- 如果本次修改只涉及注释、分组与顺序，且构建后确认 `dist/` 内容没有变化，允许最终只提交源文件；但仍然必须完整执行 `tools/build_rules.ps1` 与 `tools/check.ps1`
- 只要本次修改改变了源规则的编排方式、分组风格、文件边界或维护习惯，必须同步更新 `AGENTS.md`、`README.md` 与 `docs/rule-authoring-style.md`

## 私有配置与脱敏

- 2026-10-24 用户明确要求安卓普通 Google 默认香港；不得用改为美国或其他地区代替修复。安卓香港自动组显示，便于在 FlClash 内保存已验证节点；临时控制器切换后须实测重启持久化。保留六地区候选和 `profile.store-selected: true`，Google 专项海外 DoH 继续跟随 Google。香港候选存在移动搜索可用性差异，须在香港范围内验证并保存实际可用线路；204 不识别 google.cn/m 跳转。验收必须检查移动 UA / Chrome 的普通入口、最终主机和搜索表单，不能用桌面 UA、204 或 `/ncr` 替代；复测还须包含完整重启和设备配置与源配置一致性。旧 profile 的已保存选择可能覆盖新 YAML 首项，导入后必须显式确认 Google 实际选择。ADB 标准服务不可用时可使用同一已授权 USB 调试接口，须核对客户端库与运行时位数；所有 USB 操作串行且等前置命令完成，UI 前台未就绪或层级采集失败的轮次作废。

- 2026-10-23 安卓 ChatGPT 使用精确包名 `com.openai.chatgpt` 兜底，绑定实际 `us_ai` 组并紧随 AI、国内精选两条入口；源与 FlClash 界面须为 `always`。FlClash 0.9.1 新装默认 `off`，未知 `strict` 也按 `off` 解析，不得沿用旧版反序列化结论。设置后完整重启 VPN 并核对实际规则、DNS 出口和业务返回，详见 `docs/android-network-repair.md`。
- 私有配置提交前执行 `check_private_profile_integrity.py`（已接入全量检查），拒绝正文被上传表达式、编码文本或截断替代；API 上传完成不能替代远程 Git blob 哈希核对。私人旧 CRLF 按字节保留，单次 `diff --check` 可明确启用 `cr-at-eol`，不得改变 `core.autocrlf`。

- `.rulemesh.local.json`、`%USERPROFILE%\Desktop\rulemesh-local` 整个私人仓库、私有 `policy-path`、真实机场订阅地址、Webhook、AccessKey、STS、`[MITM]` 证书参数、局域网设备分流规则都视为私有内容
- 默认不要把私有文件内容或敏感值写回公开仓库，也不要在回复中完整回显真实密钥、签名、订阅 URL 或其他敏感参数
- 即使需要在公开仓库里记录工作路由白名单维护约定，也只允许写“固定工作电脑”“白名单模式”“与 personal 永久不一致”这类抽象说明；不要把真实 `SRC-IP` 范围、私有设备标识、订阅地址或本地策略分组细节写回公开仓库
- 若 `rulemesh-flclash-desktop.yaml` 出现“某个 provider 全部测速失败，但同一订阅直导 FlClash 桌面端 正常”的现象，默认先对比运行时 `dns:`，并通过 Mihomo API / 命名管道与日志确认实际生效配置；不要先把问题归因到节点失效，也不要只停留在更换测速 URL 这一层
- 新版 Mihomo 默认只允许 AI 专用 policy 与国内节点 bootstrap；安卓额外允许 YouTube、hk_google policy，并分别跟随对应业务选择组，详见 docs/android-network-repair.md。respect-rules: true、DNS fallback、direct-nameserver、proxy-server-nameserver-policy 继续禁止。不要把当前已批准 proxy-server-nameserver 误判为旧版回滚。
- 若本地私有配置结构发生变化，必须同步更新 `.rulemesh.local.example.json` 与相关文档，但只允许写入脱敏占位值
- 若任务需要参考私有配置，默认只说明字段名、用途与是否生效，不直接暴露真实值
- 私有配置诊断不得用猜测行号的 `Select-Object -Skip` 或原始 diff 输出片段；先在内存定位唯一节/组，再输出白名单字段、计数或布尔结论。组成员只输出数量，不能批量输出历史 profile 的真实节点名。

## 验证步骤

- 修改 `rules/`、`tools/build_rules.py`、文档或产物结构后，运行：
  - `powershell -ExecutionPolicy Bypass -File tools/build_rules.ps1`
- 提交前检查：
  - `dist/` 目录树是否仍然只有 `surge/rules`、`surge/dns` 与 `mihomo/classical`
  - `dist/build-report.json`
  - `git status`

## 警告约定

- 当前构建预期应为 `0` 条 warning
- 如果构建 warning 数量增加，先检查是否引入了：
  - BOM 字符
  - 不受支持的 Mihomo 规则
  - 被误判为普通文本的注释行

## 语言约束

- 仓库自写内容默认工作语言统一为中文
- `rules/{reject,direct,proxy,region}/` 中的自写注释必须使用中文；纯英文注释视为构建错误，不允许提交
- `tools/` 中生成 `rules/upstream/` 的头部说明、`dist/` 的生成头部说明统一使用中文
- 第三方原样同步的上游快照内容可保留原始语言，但不要在本仓库自写说明里继续追加英文注释

## 文件规范

- 规则与文档统一使用 UTF-8 无 BOM
- 公共仓库暂存时沿用既有 Git 文本规范化，不得为了隐藏换行提示临时设置 `core.autocrlf=false`；提交前复核暂存差异规模，避免将 CRLF 工作副本原样写入原为 LF 的索引。私人仓库仍遵守自己的 `* -text` 字节保留规则。
- 新增或修改文本文件后，提交前要顺手检查是否意外写入 BOM；尤其是 `rules/`、`docs/`、`README.md`、`AGENTS.md`、`.github/`、`tools/`、`tests/`
- 如果看到首行注释被构建脚本误报为 `unrecognized plain rule`，先检查 BOM
- 不要手改 `dist/`；一律改 `rules/` 或构建脚本后重建
- 提交前若新增或修改注释，先确认是否为中文表达，而不是英文占位说明

## 机场手动组与配置归并补充

- 机场手动组是用户明确保留的界面功能，不得以无规则引用、规则不可达或性能精简为由删除。三份私人 Surge 当前各七组，保留原订阅和过滤器、可见并接入手动选择入口；数量变更须同步保护检查。停用 AWS 设备组不能波及机场组。
- 归并规则先确认既有规则集覆盖和首条命中顺序；Google Play 复用 google_hk，Surge Personal 爱思复用 aisi_direct，Apple 官方更新复用 apple_direct。ai_dns_us 单独保证 Surge AI DoH 美国出口，不扩大工作白名单或机械增加 Mihomo provider。私有 SRC-IP、端点及同步标记不写入公开规则。
- 多文件修改先完成全部唯一锚点和数量预检再写入；补丁存在空更新区块等格式错误时立即修正并重新预检，不得假设已部分成功。

- 删除业务须核对节点、策略组与拨号字段；网站访问与购买的代理端点分别确认。合并覆盖须验证编译后完整保留上游快照。

- 多文件字节保真编辑的锚点须按实际文件换行匹配，不得根据终端显示假定 CRLF；兼容 LF / CRLF 后仍断言唯一，全部预检通过再写入。
- `tools/check.ps1` 包含重建和会暂时调整产物的测试；必须等待完整进程成功退出后再读取 `dist/`、构建报告或生成提交文件清单，避免并发审计把中间态误报为产物丢失。

## FlClash 迁移与极致优化

- 2026-09-16 出口审计修订：AI 改为审核后的精确域名/后缀，不再整包 INCLUDE 含关键词、共享平台和 IP/ASN 的上游。上游快照继续保留作审核候选；AI 规则同时影响海外解析，负例和真实产品正例须一起通过 `test_scoped_egress.py`。
- `direct/cn_services_direct` 在七份配置中固定第二条，保护国内 DNS 精确入口和新华三。Surge 停用阿里设备代理及整设备代理；移除通用 DOH/DOH3/DOQ 代理兜底，改按目的端点分流。Personal 删除爱思/Apple 的海外 Host 项，沿用国内 DNS；工作最终仍 REJECT，不增加 cn_direct/gfw 广谱放行。
- 用户补充业务目的时，必须从实际出口核对地区要求，不能把此前“自动择优”误当作满足固定香港或美国；WPS 直连、Store 跟随 Microsoft 及既有 AI/Crypto/日本/券商例外由性能检查共同保护。
- 一次补丁不能对同一文件同时 Delete/Add；整文件改写使用唯一预检后原子替换。PowerShell 搜索必须传真实目录并用 `--glob` 筛选，禁止拼接 `tools/check*` 这类未展开路径；所有选项必须放在 `--` 前，之后只能是模式和路径。失败后先纠正该命令再继续。

- 2026-09-16 用户改为国内日常业务直连；2026-10-23 进一步删除阿里系强制代理的源规则、登记和产物。已撤下三个支付宝组件补丁。安卓系统下载管理器按目的地分流，Google 三个专属进程、稳定组、QUIC、DNS 与地区例外保持，Surge 独立配置不机械同步。
- 常用业务必须通过 `tools/check_common_routes.py` 的 TCP/UDP 域名首条命中检查；数据在 `tools/common_route_cases.json`，覆盖用户指定应用、资源和共享下载场景。静态域名检查没有真实 IP，不得称为设备网络验收；未知语法或缺失 provider 必须报错，不能跳过。手机验收要区分界面、实际返回流量、DNS 出口、网络类型与需要登录/真实订单的业务。
- 浏览器验收使用 `tools/check_browser_evidence.py` 区分错误页、局部资源失败、未确认媒体和通过；文字长度或旧 DOM 不能盖过主文档错误。VPN 重建后的失败单独保留，再做恢复复测；`/proxies` 不含选中节点时从 `/providers/proxies` 关联，空健康历史即使 `alive=true` 也不能算近期存活证据。
- 安卓导出备份先确认成功，再在授权下载目录定位唯一实际文件；文件选择器标题不能当完整路径。工具返回的 `exit_code` 不会自动中止外层 JavaScript，拉取等前置命令非零时必须显式停止后续校验。包含 SQL 等嵌套引号的诊断优先写任务脚本文件执行。
- Android 自绘页面的空控件树不能证明页面空白；结合脱敏截图与网络返回验收。Chrome 页面复测必须确认手机 Chrome 在前台；ADB 点击同时断言目标包名和控件身份，前置命令非零时不执行后续点击。带性能基线标记的配置使用新版检查分派，不能直接调用历史 `validate_mihomo` 默认校验器。
- 动画页面的 UiAutomator 等待空闲失败只表示界面证据不可读，不能丢弃已取得的网络记录或当作网络故障；文件选择器的搜索控件可能是 `AutoCompleteTextView`，必须按实际控件类型、包名和焦点验证。中文端口说明不可用 `\b` 提取数字边界，应按数字前后不是数字匹配，禁止猜端口。
- 2026-09-14 安卓 Google 下载使用独立 fallback 稳定组，同组海外 DoH 在 AI policy 后；按 2026-09-16 修订，仅三个 Google 专属进程保留兜底，共享下载管理器按目的地分流，QUIC 与 AI 优先于其他代理业务保持。实机 Cronet 在 UDP/443 被拒绝时发生协议错误、1404 网络错误和重试，禁止恢复 Google/Play 定向拒绝或用 disable-udp 强制回退。默认国内 DNS、节点 bootstrap、其他地区例外不变；不得机械扩散到桌面或 Surge。配置及验收边界见 docs/android-network-repair.md，必须通过 check_android_stability.py。
- ADB 读取、模拟点击、应用私有数据访问是三个独立能力；设备拒绝时按系统授权边界处理。UI/API 输出必须在输出前白名单脱敏。诊断复用解析器前检查字段定义，构建器传绝对源路径；第三方文件路径先枚举，任何错误立即中止依赖步骤。
- 安卓 VPN 开关的保存值不等于生效值。修改或恢复后必须完整停止/启动 FlClash VPN，并用 tools/check_android_vpn_runtime.py 检查 Android 活动 VPN 不再携带旧 HTTP 代理；系统传输可能是 CELLULAR|VPN 或 WIFI|VPN，不能只匹配 Transports: VPN。业务验收覆盖用户实际失败的多个组件及应用重开，不能凭单页短暂成功宣称整个应用恢复。
- ChatGPT 冷启动验收须区分 VPN 建立、受信 TLS、DNS 出口、应用页面和消息业务；可用 tools/check_android_vpn_runtime.py --chatgpt-tls 核对传输。超时也可能给出 ssl_verify_result=0，必须同时有握手、HTTP 响应与命令成功；403 只算传输证据。固定等待、自动运行、电池豁免和缓存输入框不能替代验收，旧 SSL 错误页需在连接就绪后结束进程再重开。用户拒绝 VPN 断网保护，不得擅自开启。UI 自动化必须确认启动已到目标包、前置选择器已退出，并在目标唯一且完全可见时操作；UI 超时或 VPN 未启动的轮次不得计入网络结果。

- 桌面、安卓唯一现用客户端均为 FlClash，对应私人文件为 rulemesh-flclash-desktop.yaml / rulemesh-flclash-android.yaml。以 docs/flclash-performance.md 为当前接入、测速、覆写与复测依据；旧客户端缓存和命名管道不能代表 FlClash 运行态。
- 标准模式导入规则，DNS 覆写关闭；必须检查 preferences 中的 patchClashConfig 和生成 config.yaml。源文件进程匹配 strict；FlClash 0.8.97 界面只接受 always/off，实际保留 always 以支持进程规则，不能写入无效 strict 或直接 off。先检查客户端枚举再改字段，不能将内核支持等同于界面支持。
- cn_direct_light 由构建自动推导，只适用于紧接 gfw_precise、最终 DIRECT 的末尾；工作白名单不调用。完整 cn_direct/gfw 保留；AWS 地区 IP、链式 SOCKS5 与 AdsPower 资产已删除。
- 校验 native validateConfig 只代表 YAML 能解析，需区分真正加载；provider 缓存须位于隔离 home 内。API 404 不能误报节点不可用，DNS UDP 被 TUN 缓存命中不能误报公网解析器更快。
- 阅读第三方源码前先用 rg --files 确认路径，不能把旧文件布局当作当前事实；脚本依赖用明确运行时路径，临时 PyYAML 不假设系统环境全局可用。

- 临时 Python 脚本必须使用任务专用名称，不得命名为 inspect.py、json.py、typing.py 等标准库模块名；先确认依赖可用，命令失败立即停止依赖步骤。订阅节点数量按解析后的顶层 proxies 计数，不以全文 name 文本命中数代替；Surge 组引用比较先去除成对引号。

机场端点用途防回归：维护前区分 WEBSITE（官网代理）、SUBSCRIPTION（订阅专用直连）与 SHARED（兼容浏览器代理、客户端更新直连）。不能从订阅 URL 猜官网，也不能把用户确认的订阅专用域名加进浏览器代理例外。Surge 共用端点需覆盖实际使用的浏览器进程，Mihomo 后台更新依靠 provider 的 proxy: DIRECT；中文域名统一转 IDNA，机场组沿用飞机图标格式并校验所有引用。通用同步器源为 tools/sync_private_subscription_direct.ps1，私人副本同步维护；多目标写入前检查全部规则节与标记唯一性。回归夹具必须包含实际参与渲染的规则，不能依赖应被过滤的孤立注释。

2026-09-18 Notion 网页专项：适用配置须保留唯一 Notion 入口并早于 Google 广谱；工作白名单不接入。Notion 统一复用节点选择组，保留 `proxy_notion` provider 与规则集，不再维护独立 Notion 策略组或专用测速 URL；默认国内 DNS 不变。必须检查真实私有配置与节点选择引用，不能以公开模板推断设备已加载。详见 docs/notion-network-optimization.md。

## 2026-09-25 业务选择层

- 2026-09-27 业务选择约定：Google、国际流媒体｜YouTube·Netflix等、Twitter、Telegram、Apple 使用 select，手动选择香港、台湾、日本、韩国、新加坡、美国六个地区自动组，Apple 另追加 DIRECT。六地区组均为 url-test，覆盖所有 provider 的对应地区节点。AI 与 Microsoft 共享“美国-provider”自动子组；Microsoft 在所有配置中使用 select，手动选择美国子组或 DIRECT；AI、Crypto 仅私人 Mihomo 父组使用 select，Surge 保留 url-test；Crypto 引用“台湾-provider”；国际券商与支付与虚拟卡在全部配置中使用六地区 select。这些子组均为 url-test，逐一对应机场来源；私人配置每个固定地区业务有七个子组。Surge 父组必须用显式成员名称，不能用 include-other-group 代替，否则会展开为节点列表。Surge 隐藏状态不作为功能验收条件；私人 FlClash 必须隐藏逐机场地区子组，见分组展示约定。DNS、规则顺序、Store 跟随 Microsoft，工作白名单边界保持。
- Surge 保留 `hidden=1/0` 参数兼容写法，但不得以此保证客户端隐藏效果；本轮用户取消隐藏验收。
- proxy/youtube 使用审核后的专用域名，不能整包 INCLUDE 含 gvt1/gvt2、ggpht 和 IP 的上游；先于 Google 广谱，旧 google_hk 保留完整兼容。新增业务规则须测正例和共享 CDN 负例。
- 安卓 Google 使用六地区手动选择组，按 2026-10-24 用户要求默认香港自动，三个 Google 专属进程和 QUIC 保留；DNS policy 按 AI、YouTube、Google 顺序分别绑定对应业务组。普通桌面仅 AI policy，不机械扩散安卓策略。
- Apple 普通配置手动选择六地区及 DIRECT、初始香港；两份 FlClash 的更新拒绝必须先于 Apple。工作只重绑既有 macOS 更新入口，禁止增加 Apple 全域放行。原机场手动组保留，Notion 统一复用节点选择。
- 第三方配置的 DNS/hosts 也可能含凭证；只允许 tools/audit_reference_profile.py 白名单统计，不输出整节或解析异常原文。先准备任务专用依赖，不假设系统或捆绑 Python 自带 PyYAML。
- 详见 docs/service-groups-refactor.md；组默认值、保存选择、文件发布和设备生效必须分开报告。

## 业务重构检查防回归

- 新业务标记只增加结构检查，禁止通过提前 return 绕过性能基线、DNS、地区、最终兜底和私有保护。固定地区自动子组须逐一复用实际 provider，Surge policy-path 从既有机场组读取，禁止按别名拼接。
- 全量自动组从实际全地区入口识别，不能把首个 provider 子组当全地区组；固定业务的所有 provider 子组主动检测，备用地区按需检测。
- 香港券商统一规则补齐香港优先兼容文件中的券商精确项，不整体合并 GoDaddy 等非券商；新入口在兼容项之前，旧资产保留。
- 负向测试必须先确认基准配置通过和变异实际命中；新增组结构不能靠删除有效的安全测试适配。

- Surge smart 只接受代理节点，忽略嵌套组；需要保留子组候选的自动父组使用 url-test 和显式成员引用。include-other-group 只用于有意展开的节点来源（如地区组收齐所有机场）。检查器必须拒绝两者混用。
- 批量修改 YAML 组时按唯一顶层 proxy-groups 节和逐组边界构造完整替换，写入前验证字段不重复；不能只替换组首行后再次追加原块。

2026-09-28：两份私人 Mihomo（FlClash 桌面、安卓）的 AI、Crypto、香港券商父组使用 select，分别手动选择既有七个美国、台湾、香港 provider 子组；子组仍为 url-test，三个父组不提供 DIRECT，也不设置组级测速字段。AI DNS 继续跟随 AI，Crypto 与香港券商沿用默认国内 DNS。该例外不得扩散到公开模板、Surge、香港地区自动组或其他业务组。

2026-10-24 安卓香港隔离归因复核：五条历史香港隔离项继续保留；现存矩阵能确认三条受信 302 跳转 google.cn，另两条只有超时证据，不能统称五条已证实跳转。三条确认项在私人安卓对应 provider 的 exclude-filter 中按完整名称排除，登记来源和证据于 x-rulemesh-android-provider-quarantine；不删除整个 provider，其他客户端不变。香港业务仍手动固定已验收线路，前置专用香港自动组与之分离；新节点或同名节点更换出口后仍需移动搜索实测。详见 docs/android-network-repair.md。


2026-10-24 运行态复核补充：provider 的 exclude-filter 先于 override.additional-prefix / additional-suffix 生效，必须把界面显示名称还原为订阅原始名称后精确匹配，再从设备 provider 列表确认消失；正式 YAML 正则与文本检查器的反斜杠层级须分别校验。五出口探测在请求进行中采样活动连接并验证新返回字节，结束后连接消失不能被误判为业务链未命中；原始连接与出口 IP 只留在内存。对应负例覆盖名称前后缀和短连接，失败轮次保留。

- 美国机场出口验收只读观测当前 AI 子组与真实业务地区、连接字节；不固定旧链式 IP。原生检查使用官方 Mihomo CLI 专用临时目录，不将 FlClashCore IPC 当 CLI。

- 2026-11-07 美国与香港均使用机场节点能力，不恢复已撤销的 TCP-only SOCKS5、单成员 load-balance 或专用 UDP 拒绝。原生回归与设备验收分别报告。

- 2026-10-30 迁移防回归：Surge 工作版可能没有 [Proxy] 节，新增节点前检查全部节锚点唯一性；YAML 局部替换必须保留完整顶层节、旧未相关字段与字节备份。带重复块的替换优先用解析边界和函数替换，避免字符串转义控制字符。
- 文件疑似截断时，先重复读取并核对修改时间及哈希、保存字节备份；内容发生变化须先核对并发写入及原有未提交改动，不得直接用 git restore 覆盖工作副本。

- 2026-11-01：Twitter/X 使用独立可见 `Twitter` select 组，沿用 YouTube 六地区候选与香港默认值；`proxy/twitter` 在 Google 完整 IP、global_media 和 GFW 前调用。源规则只提取 global_media 既有五个专用域名，不接管 xAI/Grok、不扩大工作白名单；DNS 沿用默认国内，iOS 从桌面重新派生。
