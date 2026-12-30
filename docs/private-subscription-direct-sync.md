# 私有机场官网与订阅端点同步约定

业务目标是浏览器访问机场官网走代理、客户端更新订阅直连。官网与订阅是否共用域名决定规则写法，不能只凭订阅 URL 猜官网，也不能对全部机场一刀切。

## 适用范围与脚本来源

`<私有当前配置目录>` 按 [private-repository-bootstrap.md](private-repository-bootstrap.md) 解析：优先 `rulemesh-local/current`，不存在时使用直接包含主配置和同步脚本的仓库根目录。

- 私有源：`private_subscription_direct.list`，只存精确端点和用途，不存 URL 路径、查询、令牌或节点数据。
- 通用脚本源：公开仓库 `tools/sync_private_subscription_direct.ps1`；同名私人运行副本必须逐字节同步。公开脚本不含真实端点和配置。
- 目标：家庭/公司两份 Surge Personal、工作白名单，以及桌面/安卓两份 FlClash，共五份配置。

## 用途决定出口

| 用途字段 | 含义 | Surge | Mihomo 普通访问 | Mihomo 订阅更新 |
| --- | --- | --- | --- | --- |
| WEBSITE | 已确认的官网专用域名 | 机场｜动态IP·住宅代理 | 机场｜动态IP·住宅代理 | 不作为订阅来源 |
| SUBSCRIPTION | 已确认的订阅专用端点 | DIRECT，无浏览器代理例外 | DIRECT | provider `proxy: DIRECT` |
| SHARED | 官网/订阅共用或保留既有浏览器兼容行为 | 浏览器进程使用「机场｜动态IP·住宅代理」，其他进程 DIRECT | 机场｜动态IP·住宅代理 | provider `proxy: DIRECT` |

旧端点未提供官网映射时保留 SHARED 兼容行为，不表示已实测确认它就是官网。新机场必须结合用户提供的实际用途登记，不根据域名长相自动分类。

官网换域不代表订阅 API 同步换域。用户确认新官网与原订阅主机分别使用时，将新官网登记为 WEBSITE、原订阅主机登记为 SUBSCRIPTION；删除原 SHARED 浏览器例外，保留订阅完整 URL 与 provider `proxy: DIRECT`。订阅凭据不能按官网域名做批量替换，下载能力与官网可访问性分别验证。

Surge 的共用端点例外覆盖原 Chrome 进程及 Safari/WebKit、Edge、Firefox 的常见桌面进程名；其他浏览器需依据实际客户端进程记录补充。例外只匹配登记的精确端点，不扩大工作白名单。Mihomo 不复制这些进程规则，后台订阅更新由 provider 独立指定 DIRECT。

## 源文件写法

每行写 `规则类型,主机或网段,用途`，用途为 WEBSITE / SUBSCRIPTION / SHARED。为兼容旧数据，省略第三字段时按 SHARED 处理。

```text
# 官网与订阅共用
DOMAIN,shared.example,SHARED
# 独立订阅入口
DOMAIN,subscription.example,SUBSCRIPTION
# 独立官网
DOMAIN,website.example,WEBSITE
```

- 允许中文注释和空行；只允许 DOMAIN、DOMAIN-SUFFIX、IP-CIDR、IP-CIDR6，默认使用精确 DOMAIN 或单 IP。
- 中文域名转为 IDNA/Punycode 后生成规则；Unicode 和等价 ASCII 写法不能重复登记。
- 单主机 IP 自动补 /32 或 /128，输出 IP 规则保留 no-resolve。
- 入口与已确认的真实落地主机都应保留；官网入口另外登记，不能混进订阅专用分类。
- 拒绝空源、错误字段数、未知用途和重复规则，错误只报告类别，不回显私人值。

## 执行与预检

修改源文件后，显式运行私人副本：

```powershell
$privateRepo = Join-Path $env:USERPROFILE "Desktop\rulemesh-local"
$privateCurrent = Join-Path $privateRepo "current"
if (-not (Test-Path -LiteralPath $privateCurrent -PathType Container)) { $privateCurrent = $privateRepo }
# 只有用户授权两类客户端时才选择 all；单客户端使用 surge 或 mihomo。
powershell -ExecutionPolicy Bypass -File (Join-Path $privateCurrent "sync_private_subscription_direct.ps1") -Target all
```

脚本从唯一规则节的实际业务路由提取代理组，不在源码硬编码中文或 emoji 策略名。先预检所选目标的规则节、同步标记和策略锚点唯一性，全部通过才写入；最后一份配置无效不能导致前几份已经改动。`PRIVATE_SUBSCRIPTION_DIRECT_START/END` 是兼容标记，不代表整个块都直连。

未授权的客户端不能改动。连续运行两次后哈希应一致。浏览器逻辑规则先于共用端点 DIRECT；纯官网输出普通代理规则，订阅专用端点不输出浏览器例外。同步块须早于广谱代理与最终兜底。

## Mihomo provider 更新边界

- proxy-providers 下载机场订阅，始终显式 `proxy: DIRECT`；rule-providers 拉规则集，两条链路不要混用。
- 请求头按实际响应格式验证，同一机场不重复导入等价订阅。
- 两份 Mihomo 的 provider 名称、URL、缓存路径、出站和请求头保持一致；健康检查分别使用桌面 300 秒、安卓 600 秒。
- 本次修复保持国内默认 DNS、AI 专用解析和国内节点 bootstrap；订阅用途与 DNS 出口要分别验证，静态通过不能当作设备已经加载。

## 每次完整检查的订阅必检

`tools/check.ps1` 在单元测试后固定调用 `tools/check_private_subscriptions.py`，不能只凭测试数量、构建成功或缓存存在宣称完整检查通过。检查器只读取登记私人目录的桌面/安卓两份 Mihomo 清单；先核对 provider 名、直属 URL、`proxy: DIRECT` 与 User-Agent，再进行网络请求。iOS 从桌面派生，不重复请求相同订阅。

首次建立长期 `.venv`，安装 `requirements-check.txt` 锁定的 PyYAML，并准备 PowerShell 7；后续检查不自动安装依赖。所有订阅响应由正式 YAML 解析器读取完整文档，统计顶层 `proxies`，支持流式/块式、跨行、引号、JSON 兼容写法，拒绝重复键和危险标签。解析器缺陷不能被解释成机场失效；先用脱敏回归覆盖实际格式。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-check.txt
powershell -ExecutionPolicy Bypass -File tools/check.ps1
```

必检使用 `HttpClient + SocketsHttpHandler.UseProxy = false`，禁止自动跳转。每项限时 10 秒，全程限时 60 秒。若尚未收到 HTTP 状态就发生传输错误，且剩余预算至少 12 秒，仅对失败项按原参数并发重试一次。重试沿用原截止时间。HTTP 非 200、重试后仍失败、非 Clash YAML、缺少或为空的顶层节点列表、明确到期或配额耗尽均返回非零。缺少私人仓库、依赖或运行时同样失败。URL 和响应只经内存传递。未提供的到期或配额不推定为永久有效。输出仅包含 provider 名、状态、节点数、剩余比例、到期与固定诊断，异常不回显源行或私人值。

FlClash 通过链接导入主配置时，主配置更新与机场节点刷新各自独立。两端仍按原始 `proxy-providers` 的 URL、请求头和 `proxy: DIRECT` 获取节点。加密分发服务仅接收已检查的完整配置密文，不下载、解析或合并节点。发布后需分别回读两份密文并在终端解密核对源文件，另验未授权访问、设备间隔离及实际 DNS 出口。

这项闸门验证订阅下载与已提供的元数据，不触发强制 healthcheck、不重载客户端，不将下载成功当作节点存活或实际 DNS 出口已验收。公共 GitHub CI 安装相同依赖后只运行脱敏单元测试；没有私人仓库的公共 CI 结果不能替代本地完整检查。

## Mihomo provider 有效性极速审计

这项审计只回答两个问题：订阅当前是否仍在有效期内，以及每个 provider 是否至少有一个经健康历史确认的存活节点。正常情况下以 30 秒完成为目标；从任务开始即设置 60 秒全局 deadline，到点必须取消未完成的网络或命名管道操作，停止扩展试验并准确报告证据缺口。

### 固定判定口径

- 当前清单只取两份 Mihomo 配置 `proxy-providers` 下的二级键；运行目录中的缓存文件只用于辅助对照，不能把已删除 provider 的旧缓存算回当前清单
- 结果固定拆成四项证据，不把它们压成一个含糊的“有效”：端点 / 内容、配额、日历有效期、运行态节点存活
- 端点 / 内容通过要求直属订阅 URL 直连返回成功且响应含非空顶层 `proxies` 清单；缓存可用但端点失败时只能报告缓存运行态，不能据此证明订阅端点当前有效
- `Subscription-Userinfo` 中存在完整数值字段且 `total > 0` 时才计算比例：`upload + download >= total` 判定配额耗尽，小于 `total` 时报告剩余流量；字段缺失、数值无效或 `total <= 0` 时报告“配额未提供 / 未确认”，不能按零消耗处理
- `expire > 0` 且大于当前 Unix 时间时判定仍在日历有效期内；`expire > 0` 且小于等于当前时间时判定已过期；`expire = 0` 或缺失只表示服务端未提供日历到期时间，不能写成“永久有效”。到期时间直接用 Unix 秒转换并输出 ISO 日期，不要把本地化后的月 / 日字符串再次解析
- 运行态存活节点必须同时满足 `alive = true`，并把所有可解析时间戳的 `history` 记录按时间排序后取最新一条，要求该条 `delay > 0` 且仍在新鲜度窗口内；不能用“窗口内任一旧成功记录”替代最新结果。新鲜度窗口取 `max(2 × 该 provider 的 health-check.interval, 10 分钟)`；配置间隔缺失 / 无效、`history` 为空、最新记录过旧或时间不可解析时只能报告“存活未知”，不能利用 Mihomo 初始 `alive = true` 误判存活
- 总体结论中，明确过期或配额耗尽会直接否决“有效”；其余项通过且至少一个节点有近期成功历史时可以报告“当前可用”，但配额或到期元数据缺失时必须同时保留对应“未提供 / 未确认”，不得升级成“有效期内”。个别节点失败不影响结论；结果应写成“确认存活数 / 已加载数”
- 订阅响应里的节点条目数与内核实际加载数可以不同；只要响应非空且运行态确认存活数大于零，先记录差异，不在常规审计里猜测过滤、去重或协议兼容原因

### 默认快速路径

1. 从两份 Mihomo 文件提取 provider 名称、直属 `url`、`proxy`、`header.User-Agent`，断言这些订阅字段一致且每个 provider 都是 `proxy: DIRECT`；任一不一致时停止外部探测，先报告配置漂移，不能任选一份继续。桌面健康检查 300 秒、安卓 600 秒属于已批准差异；按实际运行客户端的间隔计算新鲜度。解析器只能把 provider 直属的四空格 `url` 当订阅地址；六空格 `health-check.url` 是节点测速地址。
2. 启动全局 `CancellationTokenSource` 和单调计时器，并在任务开始立即调用 `CancelAfter(60 秒)`；PowerShell 路径使用 `SocketsHttpHandler` 设置 `UseProxy = false` 与 5 秒 `ConnectTimeout`，每个 `HttpClient` 请求创建与全局 token 联动的 `CancellationTokenSource` 并调用 `CancelAfter(10 秒)`，全部 provider 用 `Task.WhenAll` 并发。`SendAsync(..., linkedToken)` 与 `ReadAsByteArrayAsync(linkedToken)` 必须复用该 token，把响应头和响应体完整读取都纳入同一 deadline；不得用仅限制流读取空闲时间的 `Invoke-WebRequest -OperationTimeoutSeconds` 冒充完整请求超时。只在剩余全局预算不少于一次完整请求预算时，对单项短重试一次。按声明编码或 UTF-8 解码字节，兼容 `application/octet-stream`，不要把 `Byte[]` 直接转成字符串。只在内存中检查 HTTP 状态、顶层 `proxies` 与 `Subscription-Userinfo`，不要输出响应正文；统计节点条目时同时兼容独占一行的 `-` 与 `- ...` 两种 YAML 序列写法。
3. FlClash 正在运行时，从生成配置读取实际已启用的 Mihomo 控制器。TCP 使用配置指定的端点与认证；已配置 HTTP 命名管道的连接最长 2 秒，完整写入与读取最长 5 秒，均使用与全局 token 联动的异步操作。只请求一次 `/providers/proxies`，正确解码 HTTP chunked 后解析 JSON；仅统计 `alive = true`、最新 `history.delay > 0` 且仍在新鲜度窗口内的节点。FlClash 的私有二进制 IPC 不是该接口；两个控制器字段都为空时直接报告运行态未知，不另行启用控制器。
4. 用一张脱敏表返回 provider 名、端点 / 内容、配额、日历有效期、订阅节点条目数、确认存活数 / 已加载数和结论。旧缓存、源响应与运行态数量差异放在表后单独说明；任何未取得的证据都显式写“未提供 / 未确认”，不从其他项推断。

### 默认禁止的慢路径

- 不从 `proxy_provider` 缓存目录枚举“当前 provider”，也不把缓存存在等同于运行时已加载
- 不猜测控制器 TCP 端口，不把 mixed-port、DNS 端口或 FlClash 服务端口当作 Mihomo API；只使用明确配置的 HTTP 控制器，不能根据产品名称推断管道协议
- 不默认调用 `/providers/proxies/<name>/healthcheck`；该调用可能等待整批节点超时并长时间占用控制通道
- 已有分钟级新鲜的运行态 health history 时，不启动隔离 Mihomo、不重载配置、不刷新 provider，也不为了解析 YAML 临时安装依赖
- 不用紧凑的一次性 PowerShell 长命令堆叠解析、下载、管道通信与格式化；先保持步骤短且输出已脱敏，避免语法重试反而超过审计本身耗时
- 不直接采用子审计的“成功”结论；主流程至少复核 provider 清单、订阅响应结构与运行态计数三项

### 快速路径无法闭环时

- 订阅直连成功但运行时未启动：分别报告“端点 / 内容通过”、配额与日历有效期元数据结果，并写“节点存活待运行态确认”；不要把端点成功直接改写成订阅总体有效，也不要擅自启动用户客户端
- 运行态可读但订阅请求超时：保留“`alive = true` 且按时间戳取到的最新健康记录在新鲜度窗口内并且 `delay > 0`”的确认存活证据；若只有 `alive`，或间隔缺失 / 无效、历史为空 / 过旧 / 不可解析，则写“存活未知”，并把端点直连状态写成“本次未确认”。单项最多做一次短重试
- 命名管道暂时忙或不可读：停止强制 health-check 与隔离核心尝试，报告最后一次可验证快照的时间；只有用户明确要求继续深挖时，才设计独立且可清理的临时验证
- 任一失败都不得回显 URL、token、节点名、server、控制器密钥、请求头或响应正文

## Surge 语法防回滚

- Surge 的共用端点浏览器代理例外属于逻辑规则，最终形态是 `AND,((PROCESS-NAME,...),(...)),策略名`
- 逻辑规则末尾策略名必须裸写，不能额外套双引号。正确示例：

```conf
AND,((PROCESS-NAME,chrome.exe),(DOMAIN-SUFFIX,example.com)),🚀 节点选择
```

- 错误示例：

```conf
AND,((PROCESS-NAME,chrome.exe),(DOMAIN-SUFFIX,example.com)),"🚀 节点选择"
```

- 普通规则仍可保留带引号的策略名，例如 `RULE-SET,...,"🚀 节点选择"`
- Surge 分支应继续从目标配置提取现有策略名后拼接逻辑规则，不要硬编码中文或 emoji，也不要把 Mihomo YAML 列表语法带进 Surge

## 编码与临时验证防回滚

- `sync_private_subscription_direct.ps1` 优先保持 ASCII-only；Windows PowerShell 5.1 可能把 UTF-8 无 BOM 脚本中的中文或 emoji 按本地代码页误读，最终触发 `proxy not found`
- 修改脚本后应确认脚本无 BOM、无非 ASCII 字符，并在 Windows PowerShell 5.1 下完成语法解析
- 私人仓库使用 `.gitattributes` 的 `* -text` 时，未修改行保留既有换行；新增或重写行使用 LF，并用 `git diff --check` 防止 CR 被当成行尾空白
- 同步器重建标记块时，按原文内容与出现顺序复用未修改行的换行符；只有新增或内容改变的行使用 LF。不得因端点变更把整个同步块的 CRLF 改写为 LF；混合换行与重复执行的字节一致性由回归测试保护。
- 用 Mihomo 原生 `-t -d` 检查配置时，任务目录变量必须使用专用名称，例如 `$mihomoTestDir`；不要使用 PowerShell 大小写不敏感的 `$home` / `$HOME`
- 运行前先确认 `-d` 解析后的绝对路径位于任务临时目录，运行后删除临时 provider 缓存与数据库；不得把验证产物写进用户主目录或客户端正式运行目录

## 回归检查

- 运行 `-Target surge` 后：
  - 三份 Surge 配置都应包含完整端点集合
  - SHARED 浏览器例外应是策略名裸写的 `AND` 规则，随后 DIRECT；SUBSCRIPTION 只有 DIRECT，WEBSITE 只有普通代理规则
  - 三份文件均保留用途、分组与完整端点集合
- 运行 `-Target mihomo` 后：
  - 两份 Mihomo 都包含完整端点集合：WEBSITE / SHARED 代理，SUBSCRIPTION 直连，provider 后台更新 DIRECT
  - 同步块不出现 PROCESS-NAME；SUBSCRIPTION 必须 DIRECT
  - 每个 provider 都应被预期代理组引用，provider 名称与缓存路径不得重复
  - 两份配置分别通过当前官方 Mihomo 内核的 `-t` 检查
- 任一目标都要确认另一客户端文件的哈希未变化，除非本次明确使用了 `-Target all`
- 同时检查源文件与五份目标中是否残留已废弃端点、重复 provider、旧 provider 缓存或孤立代理组引用

## 维护边界

- 不要把真实订阅域名写进 `rules/`、`dist/`、`README.md`、公开模板或公开规则文档
- 不要把这组私有订阅端点规则合并进公开 `direct/*.list`、`proxy/gfw.*` 或其他面向所有用户的规则入口
- Surge 与 Mihomo 可以共用端点源，但不能共用渲染语义；任何语法、DNS 或 provider 字段都必须按目标客户端自己的规范验证
- 如果同步脚本、目标文件名、目标参数或插入顺序发生变化，需同步更新本文以及相关使用说明

## 新增机场接入

- 三份私人 Surge 当前保留七个机场手动组；新增组须沿用 `✈️ 名称` 格式、可见并接入选择入口，重命名同步全部 include-other-group 引用。2026-11-25 起机场和逐机场地区子组使用实际验证的原生 Surge URL，聚合手动列表、全地区及六地区组复用全部机场，不再引用 Sub-Store。
- 原生 Surge URL 的格式参数不能从机场简称或 Clash URL 猜测；先验证完整原生节点列表。节点 bootstrap 复用默认国内双 DoH，并验证实际 server 不命中 AI/Raw 海外 Host 例外；不恢复 Sub-Store 的 proxy-node-domains。完整方案见 [原生订阅](surge-direct-subscriptions.md)。下载、静态检查与另一台设备上的加载及 DNS 出口分别报告。
- 两份 Mihomo 新增同名 provider，保持后台 DIRECT、已验证的 User-Agent、独立缓存路径及机场前缀，补齐所有既有 use 列表。桌面健康检查 300 秒、安卓 600 秒；新增机场不改变地区例外、Google 下载保护或业务放行范围。
- 完整解析 YAML 顶层 `proxies` 后统计节点；全文文本计数可能把其他列表项误算为节点。独立节点存活和 DNS 出口需在实际客户端复测。

## 错误根因与防复发

旧格式只有规则类型与端点，无法区分官网和订阅专用域名，导致新订阅被自动套上浏览器代理例外。现改为显式用途；`tests/test_private_subscription_sync.py` 用脱敏夹具验证三类用途、中文域名、目标隔离、幂等、重复标记及末目标失败不部分写入，并覆盖官网换域后原 SHARED 端点转订阅专用、provider URL 保持不变的场景。机场命名与悬空组引用由性能基线检查覆盖。测试孤立注释的旧夹具已改为包含规则的真实渲染场景，避免把过滤空分组误报为空字符串参数绑定错误。
