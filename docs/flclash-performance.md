# FlClash 客户端与性能基线

2026-11-20 私人桌面配置按用户授权新增 [AdsPower 统一 SOCKS5 上游](adspower-desktop-upstream.md)，监听本机 `127.0.0.1:7898`；2026-11-22 改为引用既有 `🚀 节点选择` select 组，出口跟随该组当前选择。它不恢复旧 AdsPower 规则资产；其他客户端和普通分流基线保留。本轮由用户自行导入配置及实测。

2026-11-01 当前业务选择层以 [九个业务组与 DNS 联动](service-groups-refactor.md) 为准，新增 Twitter 独立六地区选择；下文保留历史基线及实测记录。

2026-09-16 用户已另外授权本机 FlClash 深度验收，记录见[桌面实测](flclash-desktop-validation-20260916.md)。下文早前“本次不操作桌面”和历史数量只描述各自迁移批次，不能覆盖本次桌面实测结论。

2026-09-12 用户批准一次完成迁移和优化。桌面与安卓统一使用 FlClash，Mihomo 是协议内核名称；不得把节点订阅协商所需的 `clash.meta` User-Agent 改成产品名。

## 文件与接入

2026-09-14 安卓的 Google/Play 下载采用 [专项保护](android-network-repair.md)：稳定优先组、Google 专项 DNS、下载进程兜底和全应用 VPN 接管，保留 QUIC；实机暴露 Cronet 回退兼容问题后已撤销 UDP/443 拒绝。本文件中的普通 Google 自动择优与唯一 AI policy 仍适用于桌面，安卓以专项说明为准。文件检查、隔离内核和实机下载必须分开报告。

安卓开关修改或备份恢复后，还须完整停止并启动 VPN，用 `tools/check_android_vpn_runtime.py --adb <实际路径>` 核对系统层不再发布旧 HTTP 代理。大智慧补充复测曾出现界面已经关闭、运行态仍保留代理的情况，导致多个行情组件空白；保存的 `vpnProps` 不能代替这一步。

2026-10-23 ChatGPT 冷启动对照：完整启动 FlClash 后立即打开 3/3 出现 SSL 错误，等待唯一 VPN 和连续三次主接口受信 TLS 成功后 3/3 页面及连接恢复；固定 5 秒仍有失败。自动运行、电池优化豁免只用于保活，未根治竞态；用户要求关闭 FlClash 后可正常联网，不启用 VPN 断网保护。只读工具新增 `--chatgpt-tls`，HTTP 403 仅作为受信 TLS 证据，消息须另验。完整记录与恢复流程见 [安卓网络修复](android-network-repair.md)。

2026-09-16 用户进一步选择国内日常业务直连，两份 FlClash 停用阿里系代理调用和 provider；早先三个支付宝条件规则已撤下。安卓系统下载管理器不再整体走 Google 组，改按目的地规则判断；Google 三个专属进程、稳定组、DNS 与 QUIC 保持。详见 [常用业务连通性](common-network-reliability.md)。桌面仅同步源文件，本次仍不操作本机 FlClash；Surge 保持独立配置。

- 桌面：`rulemesh-flclash-desktop.yaml`。
- 安卓：`rulemesh-flclash-android.yaml`。
- 两份文件位于独立私人仓库根目录；同步脚本与公开检查使用新文件名。文件级分享链接也必须切换到新文件名。
- Windows 已核实 FlClash 0.8.97，数据目录为 `%APPDATA%/com.follow/clash`。配置元数据在 `database.sqlite`，选中项与界面覆写在 `shared_preferences.json`，导入原文在 `profiles/<id>.yaml`；根目录 `config.yaml` 是生成结果，不是编辑入口。
- 默认保持标准覆写模式、DNS 覆写关闭、最终策略不单独覆写；导入本仓库规则与组。IPv6 关闭、TCP 并发开启。FlClash 0.9.1 的界面枚举只支持进程识别 `always/off`，未知值（含 `strict`）按 `off` 处理；新安装默认关闭，需手动开启并核对内核 `always`，不能沿用旧版的反序列化结论。
- 桌面配置文件已生成不代表安卓已加载。安卓导入或更新后必须单独核对实际运行配置及 VPN/DNS 接管；本机未连接安卓时，不宣称已完成手机运行验证。

## 规则加载

完整 `cn_direct` 和 `gfw` 资产继续维护。日常通用配置末尾固定为以下三项，顺序不可变，中间不得插入其他规则：

1. `direct/cn_direct_light` → DIRECT。
2. `proxy/gfw_precise` → 🚀 节点选择。
3. FINAL / MATCH → DIRECT。

`gfw_precise` 收录具体 GFW 域名，并按域名后缀补充 `decodo.com` 和账号购买网站 `talangya.com`、`id886.com`。主域和子域均匹配，普通 DNS 沿用国内双 DoH。工作白名单也引用 `proxy/user_priority`，仅供日用配置使用的域名不要加到该共享入口。

`cn_direct_light` 由完整直连表与精确代理表自动推导，只移除最终仍会 DIRECT 的域名。保留双向域名重叠和全部既有 IP/GEOIP 规则。当前从 120,809 条减至 9,755 条，后续数量随上游变化。

构建在 `tools/build_rules.ps1` 内自动执行推导，输出仍只有既有三条产物线。若代理表出现关键词、通配或 IP 等新语法，推导必须失败，不能猜测等价。测试覆盖所有当前源域名的根域与子域，以及 IP 规则完整保留。

上游同步工作流必须把派生源 `rules/direct/cn_direct_light.list` 与上游快照、`dist` 一起提交。2026-09-18 构建发现远端已更新产物、派生源却未暂存，导致本地重建出现额外差异；现补齐提交路径并由仓库测试保护。

2026-12-26 上游 `loyalsoldier/gfw.txt` 新增 `.gle`、`.goog`、`.google`。当时完整测试只检查同步前的快照，次日才检出。构建现在仅在 `gfw_precise` 解析后过滤单标签域名，保留多标签域名、原始快照和完整 `gfw`。同步工作流在构建后运行全套测试。排查时对比前后快照，并用 `tests/test_light_rules.py` 同时复核两端输出和精简直连表。

工作白名单不接入这组新兜底，继续 FINAL,REJECT。AI 美国、Crypto 台湾、其他地区约束、国内精选直连保持；ips5 专项已删除；AdsPower 已于 2026-10-23 删除资产。Surge 机场手动组继续保留。

## 测速与连接

- Microsoft 父组现为 select，手动选择美国自动子组或 DIRECT，移除旧的 Apple 成功页及全部父组测速字段。纯代理子组与机场 provider 保持 Google HTTPS 204。手动组的界面测速由客户端发起，不代表父组会自动切换。
- 本次读取的客户端生成配置保留国内默认 DNS、国内节点 bootstrap 和 AI 专用解析；HTTP 控制器与命名管道为空，无法读取内核 DIRECT 测速历史。绕过系统代理的命令仍可能经过 TUN，因此外部 HTTPS 请求成功不算生产 DIRECT 或 DNS 出口已验证。
- 桌面 provider 与自动组间隔 300 秒；安卓为 600 秒。订阅下载周期仍为 21,600 秒，规则下载周期保持原配置。
- 实际承担流量的自动组保持 `lazy: false`；仅供手动备用的地区组使用 `lazy: true`。provider 保持主动检测。使用 provider 节点时，不能把 provider 数和组数相加推断实际重复请求次数。
- 美国切换容差 100、全地区 50 保留。所有机场和有效节点仍可手动选择；单次短测不能证明晚高峰质量，不能据此永久删除节点或只留下少数节点。
- 桌面及公开模板源文件保留 Mihomo 的 `find-process-mode: strict`；私人安卓 ChatGPT 修复配置改为 `always`。FlClash 0.9.1 界面也必须开启查找进程，最终核对内核 `always` 以支持 Google、券商和 ChatGPT 包名规则。客户端升级后重新核对枚举、最终生成配置及运行态。
- TUN 的 mixed 已对 TCP 使用系统栈。system 与 mixed 的取舍主要需评估 UDP；没有可比吞吐证据时保留 mixed，不把改字段当成实测性能提升。
- 国内普通 DNS 与 AI 专用美国 DoH 分开验证。UDP DNS 测试可能被 TUN 劫持并命中缓存；只有确认实际出口、冷缓存和正确回应后，才能据此更换传输。AI DoH 的美国代理参数不变。

## 复测与恢复

迁移前保存私人配置、FlClash 选中 profile、数据库备份与 preferences 到私人任务目录。先发布新规则集，再更新客户端，验证 AI/地区/国内/最终兜底与实际 DNS 路径。桌面重载允许短暂重连，不调整操作系统电源。

恢复时按功能恢复对应配置和 AppData 备份；工作文件不得被通用备份覆盖。动态测速候选、真实节点名、订阅地址、数据库和控制器秘密不得进入公开仓库。

经验：FlClash 的内核可通过它自己的 IPC `validateConfig` 检查 YAML；真正的代理语义需继续执行隔离 `setupConfig` 或客户端加载。隔离内核的文件 provider 缓存必须复制到其专用 home 下，否则路径限制会让加载失败。REST 接口未暴露 provider 节点导致的 404 不能记为节点不通，独立测试应使用匿名显式节点或客户端原生测速接口。

Windows 自带 `FlClashCore.exe` 是 IPC 服务程序，不能直接传 `-t`、`-v` 或 `--help`；独立语法检查需使用已核对来源和 CLI 参数的官方 Mihomo，并把 `-d` 指向任务临时目录。

运行审计应逐项对比源文件明确指定的 DNS 字段；客户端增加默认字段不等于覆写漂移。源文件规则尾部对比应解析唯一 `[Rule]` 节并排除注释，产品名称变化不能误报为业务路由变化。私有文件逐行保留未改动行的换行，新增及修改行用 LF，再对暂存区执行 `git diff --cached --check`。

## 本轮验证记录

- 完整构建 50 份源规则，0 条 warning；全量 258 项测试通过（15 项按环境跳过）；公开 Mihomo 与两份私人 Mihomo 均通过 FlClashCore 的隔离完整加载。
- 301 个候选节点的短测有 202 个首轮成功；32 个进入跨目标复测，23 个三次成功。短下载未取得有效样本，因此保留全部合格候选和机场，不按本次短测永久删节点，不宣称吞吐改善。
- 确认桌面 FlClashCore 退出后，国内两个 UDP 与两个 DoH 各完成 12 次 DNS 查询且均成功。UDP 中位数约 1.6–1.7 ms，复用连接的 DoH 约 7.8–10.2 ms；首次响应约 36–64 ms，包含上游缓存和连接成本，不能称为严格冷缓存实验。保留国内双 DoH，避免把几毫秒的短样本差异当作整体业务收益。
- mixed 的 TCP 已用系统栈，本轮没有可比的 UDP 吞吐证据，继续保留 mixed。安卓与 macOS 没有连接到本次验证环境，文件检查通过不等于设备已更新。
- Windows 已实际更新当前选中 profile，保留选择 ID；生成配置的规则、规则资源 URL 和源文件明确指定的 DNS 字段均一致，七个机场与九个组保留。FlClash 0.8.97 运行配置为 `always`，与其受支持的界面值一致。
- 隔离 FlClashCore 使用桌面 DNS 与规则快照复测：美国组完成一次健康初始化后，国内、OpenAI、Google AI 三类 DNS 查询均成功，并观察到 AI DoH 连接链包含美国组，未观察到其他组。无健康历史的文件快照不能直接代表客户端正常初始化后的选择；此前 AI 查询超时不能据此认定 DNS policy 无效。
- 上述 DNS 出口证据来自隔离内核。桌面 App 的控制器默认未启用，本轮核对了其生成配置，但未通过生产控制器独立确认 DNS 连接；国内 DoH 的内部直连未出现在连接清单，不能仅凭该清单为空宣称没有 DNS 请求。

参考：[FlClash 源码](https://github.com/chen08209/FlClash)、[Mihomo 策略组](https://wiki.metacubex.one/config/proxy-groups/)、[TUN](https://wiki.metacubex.one/config/inbound/tun/)、[DNS](https://wiki.metacubex.one/config/dns/)。

## 2026-09-25 八个业务入口

2026-09-27 业务选择约定：Google、YouTube、Telegram、Apple 使用 select，手动选择香港、台湾、日本、韩国、新加坡、美国六个地区自动组，Apple 另追加 DIRECT。六地区组均为 url-test，覆盖所有 provider 的对应地区节点。AI 与 Microsoft 共享“美国-provider”自动子组；Microsoft 在所有配置中使用 select，手动选择美国子组或 DIRECT；AI、Crypto、香港券商仅两份私人 Mihomo 的父组使用 select，其余配置保留 url-test；Crypto 引用“台湾-provider”，香港券商引用“香港-provider”。这些子组均为 url-test，逐一对应机场来源；私人配置每个固定地区业务有七个子组。Surge 父组必须用显式成员名称，不能用 include-other-group 代替，否则会展开为节点列表。Surge 隐藏状态不作为功能验收条件；私人 FlClash 必须隐藏逐机场地区子组，见分组展示约定。DNS、规则顺序、Store 美国及工作白名单边界保持。

2026-09-28：两份私人 Mihomo（FlClash 桌面、安卓）的 AI、Crypto、香港券商父组使用 select，分别手动选择既有七个美国、台湾、香港 provider 子组；子组仍为 url-test，三个父组不提供 DIRECT，也不设置组级测速字段。AI DNS 继续跟随 AI，Crypto 与香港券商沿用默认国内 DNS。该例外不得扩散到公开模板、Surge、香港地区自动组或其他业务组。
