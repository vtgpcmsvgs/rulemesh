# RuleMesh

2026-12-22 新增“海外云服务器”六地区 select，默认香港，对应 `region/multi/overseas_cloud`。收录亿速云、Vultr、搬瓦工、腾讯云国际站、阿里云国际站、AWS、Google Cloud、Azure 等云厂商官网及控制台；优先于通用直连与代理规则。公开模板与私人 Personal 配置使用该入口，普通 DNS 使用默认国内双 DoH。

2026-12-22 支付与券商修订：`region/multi/payment_crypto` 改名为 `region/multi/payment_services`（支付、加密支付、虚拟卡卡台），provider 为 `multi_payment_services`，绑定“支付与虚拟卡”；新增用户指定五个卡台域名。“香港券商”改为“国际券商”，客户端入口改用 `region/multi/international_brokers` / `multi_international_brokers`，INCLUDE 旧香港入口并增加美、日、韩各五家主要券商。两个父组均为可见 select，按香港、台湾、日本、韩国、新加坡、美国顺序展示六地区候选，默认香港且无 DIRECT，不带测速字段。同步公开模板与六份私人配置，iOS 从桌面重派生；安卓既有香港 select、AI/Crypto 地区、国内默认 DNS 与工作最终 REJECT 保持。工作仅授权本次支付/券商扩展。本条取代下文支付走节点选择、券商固定香港/逐机场候选的旧约定；维护及官方域名依据见 docs/payment-brokers.md。

2026-12-21 私人 FlClash 精简：删除“👋 手动切换”和“♻️ 自动选择”，六地区菜单与手动节点合并到“🚀 节点选择”；原总自动引用同步迁移。桌面、安卓与派生 iOS 同步，Surge 和公开模板保持各自结构，详见 [分组展示](docs/flclash-group-display.md)。

2026-12-21 业务路由修订：`AI` 改名为 `海外AI/中转站`，`ai_us` 与 `ai_relay` 共用该组；保留美国机场候选与国内 AI 直连。`YouTube` 改名为 `国际流媒体｜YouTube·Netflix等`，承接 `proxy/youtube` 和 `region/hk/global_media`。Microsoft Store 跟随 Microsoft 的当前选择，允许美国机场子组或 DIRECT。住宅代理网站、Notion、GoDaddy、通用代理与精确 GFW 统一交给 `🚀 节点选择`。Notion 和 GoDaddy 源文件改为 `proxy/notion`、`proxy/user_priority`，provider 改为 `proxy_notion`、`proxy_user_priority`；尊嘉只在 `region/hk/hk_securities` 保留。普通 DNS 与中转默认国内，AI 专用 DNS 只同步组名，安卓视频 DNS 改为跟随国际流媒体｜YouTube·Netflix等；不扩展解析范围。工作白名单只重绑既有规则，仍不增加 Notion/GFW，最终 REJECT。本修订取代下文旧的 Notion 香港、Store 固定美国、中转/通用业务总自动和 YouTube 独立组约定。

2026-12-21 [微信与 QQ 强制直连](docs/wechat-qq-direct.md)：专用应用进程与媒体域名优先于 AI、代理和拒绝；默认国内 DNS，相关域名返回真实 IP。FlClash 脚本扩展也须保留这层保护，验收以生成配置和实际连接为准。

三份私人 Surge 按 2026-11-25 用户要求改为 [机场原生直属订阅](docs/surge-direct-subscriptions.md)，取消 Sub-Store；机场组、地区及业务候选保留，默认国内双 DoH 同时承担节点引导，工作最终 REJECT 不变。FlClash 与 Clash Mi 的订阅和派生关系保持。

私人 FlClash 的节点选择合并六地区菜单与手动节点，隐藏机场子组并使用内嵌图标，维护与导入验收见 [分组展示](docs/flclash-group-display.md)。

2026-12-12 私人 GLOBAL 改为显式 select，只包含当前美国、台湾、香港的逐机场地区子组，不包含业务组、汇总组、原始节点、DIRECT 或 REJECT。规则模式隐藏 GLOBAL；FlClash 0.9.4 全局模式仍显示全部分组，配置无法改变这一客户端行为。本轮只改配置，详见 [分组展示](docs/flclash-group-display.md)。

2026-12-13 GLOBAL 固定为私人配置的第一个分组，其他分组保持相对顺序；桌面、安卓及派生 iOS 同步，更新后需刷新或重新导入。

私人 FlClash 增加一个“机场检查”入口与逐 provider 的隐藏手动子组，独立查看各家候选；运行 `powershell -ExecutionPolicy Bypass -File tools/check_flclash_providers.ps1` 按需汇总订阅、配额、到期及近期健康数量。控制器未配置时明确显示存活未知，详见 [机场管理](docs/flclash-provider-management.md)。

2026-11-07 当前修订：全部六份私人配置取消美国链式代理，直接使用机场美国节点。AI 的候选为逐机场美国自动组（美国-724、美国-kuibenvpn 等，低调显示美国-didiao、provider id 仍为 diidao）；Mihomo/iOS 的 AI 为 select，Surge 的 AI 保留 url-test 并显式引用这些子组。Microsoft 复用同一套美国子组并保留 DIRECT，Store 跟随 Microsoft，六地区菜单的美国使用普通机场地区自动组。移除 SOCKS5 落地、美国线路入口、六个地区接入组、拨号字段、专用 UDP 拒绝及 x-rulemesh-us-chain 登记。Crypto 台湾、香港业务、日本入口、默认国内 DNS 和工作最终 REJECT 不变；设备验收保持 Wi-Fi，验证真实美国机场业务与 DNS，不固定旧购买 IP。 现行设计见 [美国机场节点方案](docs/us-airport-direct-20261107.md)。

Clash Mi iOS 使用独立私有配置 `rulemesh-clashmi-ios.yaml`，由桌面业务配置派生；iOS TUN、DNS 覆写、600 秒测速与 ASN 兼容说明见 [Clash Mi iOS 接入](docs/clashmi-ios.md)。桌面或订阅更新后重新运行派生器，完整检查包含 iOS 一致性校验。

2026-11-20 私人 FlClash 桌面版增加 [AdsPower 统一 SOCKS5 上游](docs/adspower-desktop-upstream.md)：仅本机 `127.0.0.1:7898` 使用既有 `🚀 节点选择` 组（2026-11-22 修订），出口跟随该组当前选择，在 AdsPower 全局设置一次。旧 AdsPower 域名、进程与专用规则资产保持删除；其他客户端不增加此入口。

2026-09-27 当前业务选择层以 [八个业务组与 DNS 联动](docs/service-groups-refactor.md) 为准；下文保留历史基线及实测记录。

2026-09-16 出口修订：海外 AI 仅匹配已审核域名，国内 DNS 与新华三紧随 AI 直连；Surge 清理阿里设备代理和爱思/Apple 海外解析。WPS/金山文档按 2026-09-18 用户要求统一直连，Microsoft Store 按 2026-12-21 修订跟随 Microsoft；Microsoft 通用代理与其他既有地区例外保留。见[出口修订与防误伤](docs/scoped-egress-repair.md)。

2026-09-16 [FlClash 桌面实测](docs/flclash-desktop-validation-20260916.md)补齐 Gemini Notebook 新域名，并区分规则正确、节点可达与业务可用；保留实测中仍出现的节点/站点异常，不以通用 204 测速宣称全部业务通过。

这个仓库现在按“一份源规则，多端产物输出”的思路维护：

- `rules/` 是源规则层，只放你自己审阅后的规则素材与维护元数据
- `dist/` 是构建产物层，客户端只引用这里
- `Surge` 使用 `dist/surge/rules/`
- `Surge` 与 Mihomo 的国内业务域名 DNS 清单共用 `dist/surge/dns/`；其中小型精选清单服务严格白名单，性能型清单服务已明确启用的个人性能配置
- `FlClash 桌面端` 与 `FlClash 安卓端` 使用 `dist/mihomo/classical/`

这样做的目标是把“怎么维护规则”与“客户端怎么接入规则”分开，避免客户端继续直接引用第三方规则上游仓库，也避免源规则和客户端格式绑死。GeoIP 数据库属于客户端运行时依赖，是当前保留的显式外部上游例外。

## 目录说明

```text
rules/
  dns/         # DNS 专用域名清单源文件
  reject/      # 拒绝类源规则
  direct/      # 直连类源规则
  proxy/       # 代理类源规则
  region/      # 区域策略类源规则
  upstream/    # 上游来源登记与未来合并模板

dist/
  surge/
    dns/       # Surge [Host] 与 Mihomo 相关 DNS 维护输入清单
    rules/     # Surge RULE-SET 使用的显式规则产物
  mihomo/
    classical/ # Mihomo 的 behavior: classical 使用的显式规则产物

tools/
  build_rules.ps1
  build_rules.py
  check.ps1
  check_change_guardrails.py
  check_private_repository_registration.py
  check_dns_safety.py

private-repository.json # 私人配置仓库的机器可读发现登记
```

说明：

- `rules/` 下参与构建的源规则文件统一使用 `.list` 命名
- `rules/dns/` 用于维护 DNS 专用域名清单；`cn_dns_domains.list` 生成小型精选 `dist/surge/dns/cn_dns_domains.list`，`cn_performance_dns_domains.list` 自动合并中国直连域名主体与前者，生成性能型 `dist/surge/dns/cn_performance_dns_domains.list`
- 例如 `rules/region/hk/google_hk.list` 会生成 `dist/surge/rules/region/hk/google_hk.list` 与 `dist/mihomo/classical/region/hk/google_hk.yaml`
- `dist/build-report.json` 会记录每个源文件被识别为 `domain-only`、`ipcidr-only` 或 `classical/mixed`，以及构建警告
- 这些分类结果只用于维护诊断，不再对应额外的 `domainset` / `domain` / `ipcidr` 产物目录

## 如何构建

Windows 本地与 Codex 会话统一优先使用包装脚本：

```bash
powershell -ExecutionPolicy Bypass -File tools/build_rules.ps1
```

首次运行完整检查时，先建立长期使用的检查环境（需要 Python 与 PowerShell 7）：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-check.txt
```

日常开发自检可直接运行：

```bash
powershell -ExecutionPolicy Bypass -File tools/check.ps1
```

这个脚本会串行执行构建、变更联动闸门、单元测试、私人机场订阅在线必检、`dist/` 目录结构校验、`dist/build-report.json` warning 校验，并在最后输出 `git status --short`。订阅检查先核对两份 Mihomo 的当前清单，再按相同 User-Agent 直连下载；HTTP 失败、解析失败、空节点列表、已过期或流量耗尽都会阻断完整检查。缺少私人配置、正式 YAML 依赖或 PowerShell 7 也会失败，不将未检查视为通过。到期或配额未提供会明确标记，下载通过不代表节点存活或设备 DNS 出口已验收。详见[订阅检查约定](docs/private-subscription-direct-sync.md)。

每次任务收尾使用 `tools/check_task_acceptance.py --settings <公开仓库外本机JSON>`：包含上述完整检查，再在 Wi-Fi 上验安卓实际 Google 香港、移动搜索跳转、DNS 与 AI 美国机场业务出口。不再比较旧固定 IP，不检测纯净度；设备缺失和恢复失败均不能当通过。完整配置变更另做 Chrome/重启/备份一致性验收。六份私人配置均直接使用机场节点，普通 Google 默认香港机场。用法及判定标准见 [任务收尾验收](docs/task-acceptance.md)。

同日冷启动复测确认香港自动测速组会在初次健康失败后回退；私人安卓共享香港组最终使用可见 select 固定已验收线路，保留历史组名和全部香港来源，防止测速替换移动搜索验收结果。共享此香港组的其他安卓业务同时固定，其他客户端保持既定行为。
其中 `tools/check_change_guardrails.py` 会先按“源规则 / 上游登记 / 公开说明模板 / 构建与检查脚本”等类别总结当前工作区变更；对于当前已明确的强关联项，会直接失败，例如：

- `rules/{reject,direct,proxy,region}/` 下 `.list` 源规则文件新增、删除或重命名，但没有同步修改 `rules/upstream/sources.yaml` 与 `rules/upstream/merge.yaml`
- `docs/rule-authoring-style.md` 已修改，但没有同步更新 `AGENTS.md` 与 `README.md`

其余暂时还不适合机械化硬判定的联动项，会以显式提醒输出，逼着维护者在提交前再看一眼，而不是只靠记忆。
这个脚本现在还会执行 `tools/check_private_repository_registration.py`，确保私人配置仓库的远程标识、本地路径、恢复文档和 Codex 约定没有失联；并校验 Surge 配置里的测速 URL 约定，防止把必须保持 `http://` 的字段误改成 `https://`，同时执行 `tools/check_dns_safety.py`，检查 Surge / Mihomo 配置是否把普通目标网站域名泄漏到国内 DNS。

CI 或其他非 Windows 环境如果已经确认本机 `python` 可用，也可以直接执行：

```bash
python tools/build_rules.py
```

构建脚本会：

- 从 `rules/` 读取源规则
- 自动生成 `dist/surge/rules/`、`dist/surge/dns/` 与 `dist/mihomo/classical/`
- 将纯域名规则规范化成显式规则行，例如 `.example.com` 会输出成 `DOMAIN-SUFFIX,example.com`
- 对 `IP-CIDR`、`IP-CIDR6`、`GEOIP`、`IP-ASN`、`ASN` 这类 IP 判断规则自动补 `no-resolve`，避免客户端为了判断 IP 类规则提前触发本地 DNS
- 尝试识别 `domain-only`、`ipcidr-only`、`classical/mixed`
- 强制校验 `rules/{reject,direct,proxy,region}/` 中的自写注释为中文；若出现纯英文注释会直接失败
- 对不能安全转换到目标客户端格式的行输出 warning，而不是静默吞掉
- 对当前 Mihomo classical 明确不支持、但 Surge 仍需要保留的规则类型，源规则层继续保留，Surge 产物照常输出，Mihomo 产物按当前兼容矩阵选择性跳过；当前已落地的例子是 `URL-REGEX`
- 这种“对 Mihomo 选择性跳过”只代表当前版本能力边界，不代表永久删语义；如果后续 Mihomo 官方版本已支持并经仓库验证通过，应同步恢复 Mihomo 产物输出，而不是继续保留特判
- 保证重复执行结果一致

## 如何发布

最小发布流程：

1. 修改 `rules/` 源规则
2. 运行 `powershell -ExecutionPolicy Bypass -File tools/build_rules.ps1`
3. 检查 `dist/` 与 `dist/build-report.json`
4. 提交 `rules/`、`dist/`、文档与 CI 改动

仓库已新增最小 GitHub Actions 工作流：

- push 到 `main` 时会运行单元测试、重建 `dist/`，并校验已提交的 `rules/upstream` 与 `dist/` 是否和仓库源码一致
- `pull request` 到 `main` 时会校验单元测试、构建流程，以及 `rules/upstream` 与 `dist/` 是否已经提交最新结果
- 每天 `09:30 Asia/Shanghai` 的上游同步、重建与自动回写由 [`.github/workflows/sync-upstream-rules.yml`](.github/workflows/sync-upstream-rules.yml) 单独负责
- 这条每日上游工作流使用 `upstream-sync` 环境中的 Feishu webhook secrets；开头只检查配置是否存在，缺失先警告，不发送健康检查消息。上游抓取失败时必须发送告警，缺失或发送失败会阻断任务
- 上游抓取或内容校验失败时聚合发送详细告警并阻止发布。发送成功后跳过通用飞书告警。未收到发送回执或其他步骤失败时，工作流按失败阶段发送兜底通知。
- 公开文本快照（含 RIPEstat、港交所）遇到超时、连接中断或可重试 HTTP 错误时最多请求三次，重试前分别等待 1、2 秒。鉴权、证书、内容错误与重试耗尽仍会失败。按当前上游快照验证完整覆盖，不固定上游可能正常删除的域名样本。
- 同步后先校验快照并构建，再执行全套单元测试，通过后才提交。仅 `proxy/gfw_precise` 排除单标签域名，保留上游原始快照和完整 `proxy/gfw`。更新公开构建后，在本机核对私人 iOS 内联 SSH 网段，详见 [iOS 派生说明](docs/clashmi-ios.md)。
- 支持手动触发
- [`.github/workflows/build-dist.yml`](.github/workflows/build-dist.yml) 不再自动拉上游或自动修复提交；如果网页端直接编辑 `main` 却漏提 `dist/`，工作流会明确报错提醒补齐

## 客户端如何使用

请只引用 `dist/`，不要直接引用：

- `rules/`
- 第三方原始规则库 URL
- `rules/upstream/` 下的登记文件

接入示例见：

- [docs/usage-surge.md](docs/usage-surge.md)
- [docs/surge-local-monitoring.md](docs/surge-local-monitoring.md)
- [docs/usage-mihomo.md](docs/usage-mihomo.md)
- [docs/examples/surge-public.conf](docs/examples/surge-public.conf)
- [docs/examples/mihomo-public.yaml](docs/examples/mihomo-public.yaml)
- [docs/network-security/dns-leak-prevention.md](docs/network-security/dns-leak-prevention.md)
- [docs/mihomo-tun-dns-methodology.md](docs/mihomo-tun-dns-methodology.md)
- [docs/geoip-upstream.md](docs/geoip-upstream.md)
- [docs/surge-work-cluster-whitelist.md](docs/surge-work-cluster-whitelist.md)
- [docs/private-subscription-direct-sync.md](docs/private-subscription-direct-sync.md)
- [docs/alicloud-direct-rules.md](docs/alicloud-direct-rules.md)
- [docs/github-ssh-direct-rules.md](docs/github-ssh-direct-rules.md)
- [docs/github-core-proxy-rules.md](docs/github-core-proxy-rules.md)
- [docs/onepassword-proxy-rules.md](docs/onepassword-proxy-rules.md)
- [docs/rule-authoring-style.md](docs/rule-authoring-style.md)

## 当前默认配置

用户已批准 [2026-09-09 性能基线](docs/performance-baseline.md)，适用于七份公开/私有配置：

- 海外 AI（含 Gemini、AI Studio、NotebookLM）固定美国，第一条规则优先匹配；国内 AI、抖音、小红书、微信直连。
- Crypto、Polymarket、Polygon/BSC RPC 固定台湾；`opinion.trade` 保留日本访问例外，国际券商与支付与虚拟卡默认香港并提供六地区选择。明确地区要求优先于测速结果。
- 国际券商统一使用 `region/multi/international_brokers` 和“国际券商”六地区 select；支付使用 `region/multi/payment_services` 和“支付与虚拟卡”六地区 select；AI、Crypto、Microsoft 的 provider 子组自动测速；Microsoft 父组手动选择。Google、国际流媒体｜YouTube·Netflix等、Twitter、Telegram、Apple 展示香港、台湾、日本、韩国、新加坡、美国六个地区自动组；安卓不再单独维护“Google 下载稳定”策略组。
- 命中前置规则的其余海外代理业务使用全地区自动组；未命中规则的 FINAL/MATCH 按 2026-09-12 用户要求使用 DIRECT，仅工作白名单保持 REJECT，不再按国家标签限制候选节点；套餐占位项继续过滤。前置 DIRECT/REJECT 行为继续保留。
- Google、国际流媒体｜YouTube·Netflix等、Twitter、Telegram、Apple 展示香港、台湾、日本、韩国、新加坡、美国六个地区自动组；Apple 在六地区选项后追加 DIRECT。AI 与 Microsoft 按 provider 保留美国自动子组，Crypto 按 provider 选择台湾节点，国际券商与支付与虚拟卡手动选择六地区，AI、Crypto、国际券商、支付与虚拟卡不提供 DIRECT；Microsoft 父组使用 select，手动选择美国子组或 DIRECT。google_hk 兼容路径和完整官方 IP 地址空间保留，AI、国内精选及地区必需规则都在它前面。
- 国内默认双 DoH，AI 单独通过美国解析；Mihomo 开启 TCP 并发，保留 ARC、fake-ip，桌面 300 秒、安卓 600 秒主动测速。默认国内 DNS 后不再重复加载十万条 DNS 专用清单。
- 2026-10-23：Webshare 网站与其他 24 个住宅代理网站域名保留；删除 ips5 专项直连、五份 AWS 地区 IP、链式 SOCKS5 与阿里系强制代理的源规则、登记、专用同步代码及产物。私有链式节点、负载均衡池和拨号引用一起清理。1Password 官方快照合并到 proxy/general_proxy，Polygon/BSC RPC 快照合并到 region/tw/crypto_tw，继续上游更新；通用代理与 Crypto 台湾出口、默认国内 DNS 保持。AdsPower 资产继续保持删除。
- GeoIP 直接使用 [MetaCubeX country.mmdb](https://github.com/MetaCubeX/meta-rules-dat/releases/download/latest/country.mmdb)，停止本仓库二次 Release 发布。未定制的公共资源优先活跃上游，自定义规则继续引用 dist。

当前维护边界：

- 工作白名单保持最终 `FINAL,REJECT` 和既有设备条件，只补充微信、小红书精选直连，不增加 cn_direct / gfw 广谱放行；Personal 专项入口不得复制进去。
- 家庭和公司两份 Surge Personal 只允许用途说明与 MITM 不同，路由与 DNS 同步；两份 Mihomo 的 provider 和地区策略同步。
- GitHub SSH 精确直连先于 Core / gfw；Raw 自举入口与海外 Host 解析独立保留。工作文件已有 GitHub 观察规则保留；AdsPower 观察规则已删除。
- Outlook 邮件、精确共享认证与资源直连，不放宽 Microsoft 根域。WPS 统一直连、Microsoft Store 跟随 Microsoft，Notion 与 GoDaddy 复用节点选择，尊嘉仅由香港券商统一规则接管。详见 [Notion 网页优化](docs/notion-network-optimization.md)。
- 日用配置中，账号购买网站 `talangya.com`、`id886.com` 及其子域通过 `proxy/gfw_precise` 走「节点选择」。工作白名单不加载这份规则集。
- 阿里云 SSH 仅 TCP/22 的内联兜底必须先于远程规则；阿里控制面与出口探测精确直连保留。阿里系强制代理条件与专用资产已删除。
- 1Password 通过通用代理入口接入，Polygon/BSC 通过 Crypto 台湾入口接入；Webshare 网站保留。清理范围见[业务规则清理记录](docs/business-rule-cleanup-20261023.md)。
- Surge 测速保留 HTTP，Mihomo 保留 HTTPS；Surge 不写 dns-mode 或 proxy-server-nameserver。传统 DNS 接管、节点 bootstrap、IPv4 基线与微信本机回环例外继续保留。
- 机场官网访问与订阅下载必须按用途区分：官网访问代理、后台订阅 DIRECT；共用端点保持浏览器代理兼容行为，订阅专用端点直接 DIRECT；同步脚本按明确 Target 执行，且必须保留同步块起止标记。
- 2026-05-07 下线的激进拒绝入口不恢复；本地只读监控仍使用 RM-INV / RM-EXEC 两阶段授权，不自动修改配置。

构建、静态检查和原生语法检查分别执行。静态检查已通过不等于生产运行态生效；历史 v1.19.25 查询未命中模拟 resolver，当前 DNS 路由运行时仍未确认时必须明确说明，不宣称未经测量的性能提升。

详细接入与规则顺序以两份 [客户端使用说明](docs/usage-surge.md)、[Mihomo 使用说明](docs/usage-mihomo.md) 和当前模板为准。GitHub 主体定制规则坚持源文件审阅、构建输出与联动检查；公开日志禁止包含私有订阅、设备、证书或策略细节。

## 源规则编排约定

- 中大型源规则文件默认按“同平台 / 同服务聚合展示 + 上游优先 + 本地兜底”维护，不再把显式域名和关键词兜底简单堆成两大坨
- 文件头必须先写清楚：这份规则负责什么、不负责什么、与相邻规则文件的边界是什么、客户端顺序上应放在哪里
- 同一小节内部默认顺序是：小节注释、`INCLUDE,upstream/...`、显式域名 / 网段、`DOMAIN-KEYWORD` 兜底
- IP 类源规则可以只写 `IP-CIDR`、`IP-CIDR6`、`GEOIP`、`IP-ASN`、`ASN` 主体；构建产物会自动补 `no-resolve`，客户端调用纯 IP 规则集时仍建议在 `RULE-SET` 层保留 `no-resolve`
- 像 `ai_us`、`ai_cn_direct`、`bytedance_direct`、`google_hk`、`crypto_tw` 这类多平台或多服务混合文件，优先按平台或服务分组
- 像 `cn_direct`、`telegram` 这类入口型或通用基础兜底文件，可以保持“上游主体 + 本地最高优先级兜底”的简单结构，但仍要把边界写清楚
- 任务中一旦出现错误、用户纠正、错误假设、验证失败或回滚，必须在同一任务内自动完成“现象—根因—修复—防复发”复盘；可机械验证的经验优先落到测试或检查脚本，其余写入最窄的维护文档，并同步 `AGENTS.md` 与规则编排文档
- 私有配置排障时，脱敏必须发生在命令输出之前；不得先打印完整私有行再依赖最终回复隐藏，优先只输出字段名、计数、哈希或已替换敏感值的片段
- 如果本次修改只影响注释、分组与顺序，且构建后确认 `dist/` 内容不变，允许最终只提交源文件；但仍然必须完整执行构建和检查
- 详细规则见 [docs/rule-authoring-style.md](docs/rule-authoring-style.md)

## Google 与 AI 路由边界

Google 通用业务仍维护在 google_hk 兼容入口，完整同步 Google / FCM / YouTube 和官方 goog.json 地址空间；不扣除 GCP 客户地址。Google AI 经审核的产品域名在 ai_us，必须前置美国出口，避免被通用 IP 规则抢先覆盖。

ai_us 同时承接 OpenAI、Claude、Copilot、Cursor、Grok、Windsurf、Augment、GPTZero 等海外平台，仅使用审核后的域名/后缀；上游快照用作候选，不直接引入关键词、共享云根域或 IP/ASN。GPTZero 的 `gptzero.me` 及子域（官网、应用、API、帮助）统一美国出口及 AI 专用 DNS，核对依据见[出口修订](docs/scoped-egress-repair.md)。国内 AI、Trae 中国大陆入口继续由 ai_cn_direct / bytedance_direct 直连。工作白名单不因通用模板变更自动加入国内 AI 入口。详细顺序以性能基线和模板为准。

`region/multi/ai_relay` 承接用户指定的 modelflare.dev、sudocode.chat、sssaicode.com、xiu.ai、xi-xu.me、easyapis.cc、ccapi.us、needtoken.shop，以及公开评测和截图核实的第三方中转/模型聚合服务，统一绑定“海外AI/中转站”。OpenRouter 已从 `ai_us` 迁入，DNS 使用默认国内解析。共用母域仅登记服务主机，模型厂商原生 API 和纯推理/算力平台不并入。截图逐项分类与访问限制见 [AI 中转站分类](docs/ai-relay-classification.md)。`region/multi/payment_services` 承接 infini.money、Stripe、含 zovocard.com、orbitcard.cc 的用户指定卡台与主流支付/加密支付服务主域，绑定“支付与虚拟卡”六地区 select。两者均只使用显式域名，不用关键词泛匹配。

Stripe 的支付、风控、静态资源和反馈请求统一走“支付与虚拟卡”。[支付规则](docs/payment-brokers.md)覆盖 `stripe.com`、`stripe.network`、`stripecdn.com`、`stripefeedback.com` 及其子域。

2026-10-21 按 [CC Switch 赞助页](https://ccswitch.io/zh/sponsors)与公开预设补齐 AIGoCode、ClaudeCN、GrooRoute、SudoCode.us、XycAi、EveryAPI、AllTokens 的官网/API/备用入口，共新增 11 条中转规则；已覆盖服务不重复，原生平台及 new-api 开源项目不因赞助类别纳入。出口和 DNS 沿用既有中转配置，设备更新远程规则后使用新增内容。

`region/multi/proxy_services` 对应「机场｜动态IP·住宅代理」六地区选择组，默认香港。覆盖公开机场官网、动态 IP、住宅、ISP、移动代理及代理 API 的服务域名。旧住宅代理清单供总入口复用，工作配置只重绑原白名单中的住宅代理和已登记机场入口。详见 [代理服务规则](docs/proxy-services.md)。

## 上游维护方式

当前仓库只先落两类维护元数据：

- `rules/upstream/sources.yaml`
  - 记录每个主要源文件建议参考哪些上游
- `rules/upstream/merge.yaml`
  - 记录未来如何把上游素材并回本仓库源规则
- `rules/upstream/geodata/metacubex_country_mmdb.yaml`
  - 记录 Surge 与 Mihomo 共用的 GeoIP mmdb 上游选择与下载入口

这几类文件当前都不参与规则构建，只负责把维护策略写清楚，避免后续继续依赖口头约定。

## 私人配置仓库发现与恢复

真实客户端配置的最终数据源是 GitHub 私人仓库 [`vtgpcmsvgs/rulemesh-local`](https://github.com/vtgpcmsvgs/rulemesh-local)，Windows 默认工作副本位于 `%USERPROFILE%\Desktop\rulemesh-local`。根目录 [`private-repository.json`](private-repository.json) 是这项对应关系的机器可读登记。

主配置统一采用 `rulemesh-客户端-用途或平台` 固定文件名，版本信息由 Git 历史记录：

| 文件 | 用途 |
| --- | --- |
| `rulemesh-surge-home.conf` | Surge Personal 家庭版 |
| `rulemesh-surge-company.conf` | Surge Personal 公司版 |
| `rulemesh-surge-work.conf` | Surge 工作白名单，最终拒绝 |
| `rulemesh-flclash-desktop.yaml` | FlClash 桌面版 |
| `rulemesh-flclash-android.yaml` | FlClash 安卓版 |
| `rulemesh-clashmi-ios.yaml` | Clash Mi iOS 派生版 |

重命名只改变文件路径，规则与 DNS 保持原样。已有按旧路径导入的文件或订阅链接须改用新文件名；Git 重命名不会自动迁移客户端引用。

同一 GitHub 账号已经登录，并不意味着另一台机器已经克隆该仓库，也不意味着新的 Codex 会话自动知道本地目录对应关系。若本机不存在 `rulemesh-local`，应先读取登记文件，通过 GitHub 确认私人仓库可访问，再克隆到登记路径；不得直接断言配置不存在或创建新的空仓库。完整恢复、校验与脱敏边界，以及设备码过期、凭据保存失败和 Git DNS 线程解析故障的恢复步骤，见 [docs/private-repository-bootstrap.md](docs/private-repository-bootstrap.md)。

## 本地私有配置

仓库提供 [`.rulemesh.local.example.json`](.rulemesh.local.example.json) 作为本地私有配置模板。复制为 `.rulemesh.local.json` 后，可给 `tools/sync_upstream_rules.py` 提供本地告警与阿里云上游鉴权配置；当前支持：

- `upstream_alert.feishu_webhook_url`
- `upstream_alert.feishu_secret`
- `alicloud.access_key_id`
- `alicloud.access_key_secret`
- `alicloud.security_token`
- `surge_monitor`：Surge 7×24 本地监控的脱敏运行参数、公共轻量探测目标与固定隐私边界；匿名化随机盐由运行时在本机自动生成，不写入配置样例
- `surge_monitor.notifications.feishu`：可选的本机飞书日报提醒；真实 Webhook / 签名密钥只写入状态目录私有配置，公开样例保持空值

约定如下：

- `.rulemesh.local.json` 只用于本地私有环境，已经被 `.gitignore` 忽略，不应提交到公开仓库
- 缺少本地配置时，不影响本地构建与手工同步主流程，只会跳过本地 Feishu 告警发送；但 GitHub Actions 的每日 upstream 工作流会要求 webhook secrets 可用
- 真实 Webhook、密钥、私有订阅地址、MITM 参数与本地长期使用配置应继续保留在公开仓库外部的私人 `rulemesh-local` 仓库中
- 私有订阅端点同步块统一保留在解析后的私人当前配置目录中：使用 `private_subscription_direct.list` 显式登记 WEBSITE / SUBSCRIPTION / SHARED 用途；公开通用渲染器 `tools/sync_private_subscription_direct.ps1` 与私人副本保持一致，运行 `sync_private_subscription_direct.ps1` 时显式选择 `-Target surge`、`-Target mihomo` 或 `-Target all`；不要在用户明确排除某一客户端时顺带更新它。目录解析见 [docs/private-repository-bootstrap.md](docs/private-repository-bootstrap.md)
- 两份 Mihomo 私有配置里的机场 `proxy-providers` 默认必须保留 `proxy: DIRECT`，用于让后台订阅 URL 更新直连；官网与共用端点的普通访问由 Mihomo 精确规则交给节点选择，订阅专用端点则使用 DIRECT。这和 `rule-providers` 拉 GitHub 规则集时可使用 `proxy: "🚀 节点选择"` 是三条彼此独立的链路
- 检查机场 provider 是否过期、流量耗尽或仍有存活节点时，统一按 [私有订阅端点同步约定](docs/private-subscription-direct-sync.md#mihomo-provider-有效性极速审计) 的 30 秒目标 / 60 秒硬上限只读路径执行：并发无代理探测直属订阅 URL，再通过实际已配置的 Mihomo 控制器单次读取运行态汇总。FlClash 默认私有 IPC 不是 HTTP 控制器；控制器未启用时报告运行态未知。分别报告端点、配额、有效期与近期健康历史；默认不强制 health-check、不启动隔离核心，也不依据旧缓存下结论
- 四份本地私有配置里，所有基于 `policy-path` / provider 的代理组默认共用同一套排除条件：`剩余流量`、`套餐到期`、`距离下次重置`、`过滤掉`、`Expire Date`、`Traffic Reset` 这类状态/提示项按前缀匹配，`直接连接` 这类独立占位项按整行精确匹配，`联系我们` 与 `1.2 GB | 50 GB` 这类提示继续专项匹配
- 如果某个 provider 会给真实节点名追加统一前缀，不要把供应商名或独立占位项写成宽匹配，否则可能误伤真实节点
- 详细背景、禁止事项与改动前检查清单见 [docs/proxy-group-filter-methodology.md](docs/proxy-group-filter-methodology.md)
- 如果本地同时维护 FlClash 桌面端 与 FlClash 安卓端，建议分别维护 `rulemesh-flclash-desktop.yaml` 与 `rulemesh-flclash-android.yaml`
- 五份私有配置共享业务策略基线，但保留 Surge / Mihomo 自身的 DNS 与运行时语义，工作白名单也保持独立。
- 两份 Mihomo 私有配置使用默认国内双 DoH、AI 专用美国 DoH 与独立节点 bootstrap；IPv4、关闭 hosts 混入和 respect-rules 的约束继续保留。
- 旧版 2026-08-21 分层镜像 DNS 已由 2026-09-09 性能基线取代；不得按历史说明删除新版 AI 专用 policy 或必需的节点 bootstrap。
- Mihomo 私有文件里的 provider `health-check.url` 与 `url-test` 组测速 URL 统一使用 HTTPS `https://www.google.com/generate_204`，不要改回 HTTP
- 如果某个 provider 在 FlClash 桌面端 私有链路里整批测速失败，但把同一订阅直接导入客户端又正常，默认先按 [docs/mihomo-tun-dns-methodology.md](docs/mihomo-tun-dns-methodology.md) 对比运行时 `dns:`，优先排查 DNS 链差异，不要先把问题归因到节点本身
- Mihomo DNS 按现行性能基线检查：默认国内双 DoH、AI 专用美国 policy 和国内 `proxy-server-nameserver`；安卓可追加后置 Google policy。旧 `cn-performance-dns-domains` 镜像 policy、DNS `fallback` 和 `respect-rules: true` 不得恢复；代理组的 `type: fallback` 与 DNS `fallback` 是不同字段。
- FlClash 安卓端在 2026-09-14 下载修复中采用独立 Google 稳定组、同组海外 DoH、进程兜底并保留 QUIC；这是用户授权的安卓例外，实机效果单独验收，不能自动扩散到其他配置。详见 [安卓网络修复](docs/android-network-repair.md)。
- 2026-10-23 安卓 ChatGPT 增加精确包名美国兜底，避免未登记连接回落 DIRECT；FlClash 0.9.1 新装的进程识别默认关闭，必须在界面开启并核对内核 `always`。系统代理和应用绕过关闭、DNS 劫持开启，设置后完整重启 VPN；移动数据实机连接、DNS 与用户消息测试记录见 [安卓网络修复](docs/android-network-repair.md)。
- 2026-09-16 用户进一步改为国内日常业务直连：两份 FlClash 停用阿里系强制代理，撤下临时支付宝补丁；安卓共享下载管理器按目的地分流，保留 Google 专属保护与地区要求。新增常用业务首条命中回归检查；架构原因、实机验收和限制见 [常用业务连通性](docs/common-network-reliability.md)，前一轮记录见 [安卓网络修复](docs/android-network-repair.md)。
- 这组私有订阅域名同步规则只记录在本地目录与私有文档约定中，不回写公开 `rules/`、`dist/` 或公开模板
- 详细维护方式见 [docs/private-subscription-direct-sync.md](docs/private-subscription-direct-sync.md)
- 若私有配置结构发生变化，必须同步更新 `.rulemesh.local.example.json` 与相关文档，但只能提交脱敏占位值

## Surge 7×24 本地监控

长期承担 DHCP 与旁路由流量接管的 Surge Mac，可使用 [docs/surge-local-monitoring.md](docs/surge-local-monitoring.md) 中的本地监控闭环。该机制由 macOS `launchd` 启动，与 Surge 的交互只通过自带 `surge-cli` 读取请求、DNS、规则、策略与有效配置摘要；它不要求打开 HTTP API，也不启用 MITM。

默认每 20 秒读取请求增量、每 5 分钟检查 DNS 与配置摘要、每 15 分钟执行轻量主动探测；全量 HMAC 去重键约保留 1 小时，关注请求明细保留 36 小时，探测、DNS 摘要、配置 / 健康审计与建议索引保留 14 天，数据库预算默认 256 MiB。独立的 Codex automation 每日 `09:00 Asia/Shanghai` 从已安装的运行副本读取脱敏报告并把完整建议留在 Scheduled；可选飞书提醒由本地守护进程在 `09:05` 独立发送，只包含采集质量和待查看项数量，它不是 Scheduled 成功完成的回执。落盘主机名只限国内分类目标、Google / ChatGPT 受控依赖、配置中的主动探测主机及其子域、明确命中 `google_hk` / `ai_us` 的受控平台目标与失败 `FINAL` 候选；其余只保存匿名客户端与策略 ID、规则类型、错误类别、计时，以及去重和关联所需的不可逆摘要。不得保存 URL 路径或查询、设备名或 IP、headers、body、原始 profile 或完整 CLI 输出。

请求类慢路径建议只依据 DNS / TCP 建连计时和明确失败触发；完整请求持续时间可能包含长轮询、流式传输或下载，仅作为调查上下文。固定轻量 HTTPS 主动探测仍保留端到端总耗时判断。

监控和日报只负责提出 `RM-INV-*` 调查建议；用户只能在对应 Scheduled 任务中回复 `批准调查 RM-INV-*` 来授权只读深挖，飞书回复不计入审批。调查形成精确 diff、风险、回滚与复测步骤后，必须另行生成 `RM-EXEC-*` 并获得第二次明确批准，才允许执行 `set`、`reload`、`flush dns`、`switch-profile`、配置编辑或策略切换。采集缺失、失败或过期时，日报暂停网络优化判断；获批后的变更仍要同时复测规则命中、IP 出口与 DNS 出口。

## 维护建议

- 动手前先把本次改动归类到“源规则 / 上游登记 / 公开说明模板 / 构建与检查脚本 / 私有同步项”；高风险联动没想清前，不要直接编辑
- 优先改 `rules/`，不要直接手改 `dist/`
- 新增规则前，先想清楚它是 `reject`、`direct`、`proxy` 还是 `region`
- 单一应用涉及多种动作时，分别维护现有分类源规则；当前构建不再提供 AdsPower 应用主清单派生步骤
- 新增、删除或重命名 `rules/{reject,direct,proxy,region}/` 下的 `.list` 源规则文件时，同步更新 `rules/upstream/sources.yaml` 与 `rules/upstream/merge.yaml`
- 新增或调整默认对外使用的规则入口、顺序、策略含义时，同步更新 `README.md`、`docs/usage-surge.md`、`docs/usage-mihomo.md` 与两份公开模板
- 新增或调整 Mihomo 默认的 Tun、嗅探、DNS 分流、安全边界或性能取舍时，同步更新 `docs/mihomo-tun-dns-methodology.md`
- 新增或调整 Surge / Mihomo / Sub-Store / DoH / fake-ip / Tun / 透明代理相关配置时，同步检查 DNS 泄漏风险，并按需更新 [docs/network-security/dns-leak-prevention.md](docs/network-security/dns-leak-prevention.md)
- 新增、删除或调整“某类规则在 Mihomo 侧是否保留 / 跳过”的兼容映射时，同步更新 `README.md`、`docs/usage-mihomo.md` 与 `docs/mihomo-tun-dns-methodology.md`
- 如果本次修改改变了源规则的编排方式、分组风格、文件边界或维护习惯，同步更新 `AGENTS.md`、`README.md` 与 `docs/rule-authoring-style.md`
- 如果一个源文件开始变得很大，优先补 `sources.yaml` 与 `merge.yaml`，再考虑引入更多上游素材
- 提交前优先运行 `powershell -ExecutionPolicy Bypass -File tools/check.ps1`
- `tools/check.ps1` 现在会先执行 `tools/check_change_guardrails.py` 与 `tools/check_dns_safety.py`：少数确定性的强关联项和 DNS 高风险配置会直接失败，其余高风险联动会以提醒形式输出，默认不能忽略
- 提交前看一眼 `dist/build-report.json` 的 warnings，特别是 Mihomo 不支持的规则类型
- 只有实际执行过构建、检查、`git status` 等动作，最终结论里才算“已验证”；不要把推断写成已完成
- 自写注释、生成说明、文档说明默认统一写中文，不要再放英文占位注释

## 规则方法论：上游优先 + 本地兜底

本仓库统一采用“上游优先精准匹配 + 本地规则兜底覆盖”的编排方式：

- 先写 `INCLUDE,upstream/...`，优先命中第三方持续维护的精细规则。
- 再写本地兜底规则，优先使用 `DOMAIN-KEYWORD` 与 `DOMAIN-SUFFIX` 提升覆盖韧性。
- 兜底规则只补“高频且长期稳定”的关键词/后缀，避免把本地规则膨胀成上游镜像。
- 当某类规则暂无可靠上游时，可先保留手写规则；一旦有稳定上游，再迁移到“上游优先”结构。
- 目标是同时兼顾：上游的精准全面 + 本地兜底的抗失效能力。

机场策略与配置精简：三份私人 Surge 的七个机场手动组分别保留并接回选择入口，不按规则引用数量删除。Personal 爱思入口集中为 `direct/aisi_direct`；Apple 更新和 Google Play 复用既有规则集；Surge AI DNS 的美国出口集中为 `region/us/ai_dns_us`。Mihomo 保持已有组与 DNS 代理参数，不扩大业务范围。设备地址及订阅端点继续只在私人仓库维护，详见 [性能基线](docs/performance-baseline.md)。


2026-09-12 FlClash 迁移与优化以 [客户端性能基线](docs/flclash-performance.md) 为准：桌面和安卓使用新文件名；通用末尾改为 cn_direct_light → gfw_precise → DIRECT，完整规则资产保留。工作白名单不接入新兜底，机场手动组保留。桌面 300 秒、安卓 600 秒，备用地区按需检测；以最终生成配置核对界面覆写。

2026-09-14 安卓下载保护继续复用 `google_hk`，AI 美国入口保持第一。Google/Play 使用稳定优先的 fallback 组，DNS 与下载使用同组；按 2026-09-16 修订，仅三个 Google 专属进程提供兜底，共享下载管理器按目的地分流，保留 QUIC。实机 Cronet 在 UDP/443 被拒绝时出现协议错误和反复重试，已撤销这项拒绝并加入防回归检查。国内解析不变，Mac/桌面不机械继承安卓 Google 专项。客户端接管设置、大智慧/滴滴结果和下载验收见 [安卓网络修复](docs/android-network-repair.md)。

大智慧补充复测发现：关闭系统代理的保存值没有让旧 VPN 的 HTTP 代理立即消失，完整停止并启动 VPN 后多个空白行情组件才恢复。迁移、恢复或修改 VPN 设置后，用 `tools/check_android_vpn_runtime.py --adb <实际路径>` 只读核对系统运行态，并复测实际失败页面；不能只凭 YAML、备份或开关状态验收。

2026-10-23 ChatGPT 冷启动复测：立即打开 3/3 出现 SSL 错误；等待唯一 VPN 与连续三次主接口受信 TLS 成功后，3/3 页面与实际代理返回正常。固定 5 秒、自动运行与电池豁免不能保证成功，保留后两项作为保活设置；不启用用户拒绝的 VPN 断网保护。工具可加 `--chatgpt-tls` 检查传输，HTTP 403 不等于消息验收。恢复步骤、DNS 与证据限制见 [安卓网络修复](docs/android-network-repair.md)。

## 可见业务策略组

2026-09-27 业务选择约定：Google、国际流媒体｜YouTube·Netflix等、Twitter、Telegram、Apple 使用 select，手动选择香港、台湾、日本、韩国、新加坡、美国六个地区自动组，Apple 另追加 DIRECT。六地区组均为 url-test，覆盖所有 provider 的对应地区节点。AI 与 Microsoft 共享“美国-provider”自动子组；Microsoft 在所有配置中使用 select，手动选择美国子组或 DIRECT；AI、Crypto 仅私人 Mihomo 父组使用 select，Surge 保留 url-test；Crypto 引用“台湾-provider”；国际券商与支付与虚拟卡在全部配置中使用六地区 select。这些子组均为 url-test，逐一对应机场来源；私人配置每个固定地区业务有七个子组。Surge 父组必须用显式成员名称，不能用 include-other-group 代替，否则会展开为节点列表。Surge 隐藏状态不作为功能验收条件；私人 FlClash 必须隐藏逐机场地区子组，见分组展示约定。DNS、规则顺序、Store 跟随 Microsoft，工作白名单边界保持。

参考 naiixi 的配置分析、默认选择、DNS 出口及验证边界见 [业务策略组重构](docs/service-groups-refactor.md)。安卓 DNS policy 为 AI → YouTube → Google；2026-10-24 用户确认安卓 Google 默认香港，三项 DNS 默认分别跟随美国、香港、香港业务选择。香港候选须验证移动搜索并保存可用线路，不得以改变地区代替修复。保留六地区候选、选择持久化及其他客户端默认值；普通入口、移动 UA、搜索框和重启后的运行态验收见 [安卓修复说明](docs/android-network-repair.md)。

2026-09-26 检查修复：业务组结构检查与原性能/DNS 基线同时执行，按 provider 核对来源、地区与主动测速，拒绝券商重复入口。香港券商统一规则补齐尊嘉精确域名与品牌兜底，不扩大到非券商香港优先站点。负向回归继续覆盖 DNS、顺序、兜底与工作白名单。

Microsoft 在全部配置中手动选择美国自动子组或 DIRECT，父组不设置测速字段。运行态验证边界见 [客户端性能说明](docs/flclash-performance.md)。

2026-10-24 安卓香港隔离归因复核：五条历史香港隔离项继续保留；现存矩阵能确认三条受信 302 跳转 google.cn，另两条只有超时证据，不能统称五条已证实跳转。三条确认项在私人安卓对应 provider 的 exclude-filter 中按完整名称排除，登记来源和证据于 x-rulemesh-android-provider-quarantine；不删除整个 provider，其他客户端不变。香港业务仍手动固定已验收线路，前置专用香港自动组与之分离；新节点或同名节点更换出口后仍需移动搜索实测。详见 docs/android-network-repair.md。

2026-11-01：新增 **Twitter** 策略组，和 YouTube 一样可手动切换香港、台湾、日本、韩国、新加坡、美国六地区候选，初始香港。`proxy/twitter` 覆盖 X/Twitter 网页、API、短链及图片/视频资源，早于 Google 广谱与国际媒体；DNS 沿用默认国内解析，xAI/Grok 继续走 AI。六份私人配置同步，工作白名单仅重绑既有 Twitter 范围。
