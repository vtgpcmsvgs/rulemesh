# 源规则编排与维护风格

这份文档专门记录 `rules/{reject,direct,proxy,region}/` 下源规则文件的编排约定，用来把已经验证过的维护经验沉淀成仓库内的长期记忆，降低后续返工、回滚到“一坨兜底规则”的概率。

## 适用范围

- 适用于所有参与构建的 `.list` 源规则文件
- 尤其适用于同时包含上游 `INCLUDE`、显式域名、关键词兜底的中大型规则文件
- 例如：
  - `rules/region/us/ai_us.list`
  - `rules/direct/ai_cn_direct.list`
  - `rules/direct/bytedance_direct.list`
  - `rules/region/hk/google_hk.list`
  - `rules/region/tw/crypto_tw.list`
  - `rules/region/hk/global_media.list`

## 总体原则

- 先保证语义稳定，再追求可读性
- 同一平台、同一服务、同一类基础设施尽量放在同一小节
- 上游精细规则优先，本地只做高价值兜底
- 文件头先写清“它负责什么、不负责什么、顺序上放在哪里”
- 涉及代理节点端点或链式拨号时，文件头还要写清客户端能力边界；Surge 的端点规则分流不能被描述成 Mihomo `dialer-proxy` 的等价实现
- DNS 按已批准性能基线：普通业务默认国内双 DoH；桌面与公开 Mihomo 仅 AI 使用专项 policy，安卓在 AI 后按 YouTube、Google 顺序追加同业务组海外解析，地区必需业务优先保留出口
- 从官方目录分页生成的大型机构域名快照应保留为独立上游文件，由同步器完成并发抓取、重试、页数与条目数阈值校验；本地规则只通过 `INCLUDE` 聚合该快照并补少量高价值品牌域名。不得用 `broker`、`securities`、`capital`、`finance` 这类通用关键词冒充机构穷举
- Personal 专用激进入口必须在文件头明确“不扩散到工作白名单”，并在调用层同时处理 DNS 优先级；不能因为公开产物可用就机械替换工作白名单已有的精确入口
- 邮箱等带登录流程的服务要分别检查邮件连接、共享认证与认证资源；`outlook_direct` 按邮件、登录、认证资源分组维护。精确共享登录直连会同时影响其他应用对同一域名的访问，必须说明这个边界，按当前性能基线选择 DNS，不能用平台根域兜底代替端点检查。
- 自写注释统一用中文，不混入英文占位说明
- `ai_relay` 按服务登记第三方中转与模型聚合网关，不能把 OpenAI/Anthropic 兼容协议或供应商目录的 aggregator 标签当成中转证明。先区分原生 API、纯推理/算力平台和实际转发/聚合服务；共享母域只登记确认的服务主机。OpenRouter 归入中转后须同时移出 `ai_us`，避免业务和 DNS 被前置美国规则遮蔽；核验依据与访问限制见 [AI 中转站分类](ai-relay-classification.md)。

## 先分类，再编辑

对中大型规则或维护约定的修改，默认先把本次任务分到这些类别里，再开始改文件：

- 源规则
- 上游登记
- 公开说明或公开模板
- 构建与检查脚本
- 私有同步项

这么做的目的不是增加仪式感，而是提前暴露“这次会不会顺手漏改别处”。

配套的硬闸门已经接入 `powershell -ExecutionPolicy Bypass -File tools/check.ps1`：

- `tools/check_change_guardrails.py` 会先根据当前工作区变更给出分类
- 对已经能机械判断的强关联项直接失败
- 对还不适合硬编码的高风险联动给出显式提醒

当前明确做成硬失败的主要有两类：

- `rules/{reject,direct,proxy,region}/` 下 `.list` 源规则文件新增、删除或重命名，但没有同步修改 `rules/upstream/sources.yaml` 与 `rules/upstream/merge.yaml`
- `docs/rule-authoring-style.md` 已修改，但没有同步更新 `AGENTS.md` 与 `README.md`

这意味着“我知道这次顺手不用改别的”不能只停留在口头判断，至少要先过一遍默认闸门。

## 推荐结构

一个典型的源规则文件，默认按这四层组织：

1. 文件头说明
2. 维护约束
3. 按平台或按服务分组的小节
4. 需要时补充“边界说明”或“不要并入什么”

推荐模板：

```text
# 规则集定位：按“上游主体 + 本地兜底”维护。
# 维护约束：
# 1) ...
# 2) ...
# 3) ...

# 平台 / 服务 A：说明。
INCLUDE,upstream/...
DOMAIN-SUFFIX,...
DOMAIN,...
DOMAIN-KEYWORD,...

# 平台 / 服务 B：说明。
...
```

## 小节粒度

默认优先按“人能直观看懂”的维度分组，而不是只按规则类型分组。

优先级通常是：

1. 平台 / 产品
2. 服务类型
3. 共享基础设施

例如：

- `ai_us.list` 适合按 `ChatGPT / OpenAI`、`Claude / Anthropic`、`Copilot`、`Perplexity` 这类非 Google 平台分组
- `google_hk.list` 按 Google 通用服务、FCM、Play、YouTube 兼容覆盖与官方 IP 地址空间分组；Google AI 单独位于前置 `ai_us`，独立视频入口位于 `proxy/youtube`
- `crypto_tw.list` 适合按 `交易所 / 接入基础设施`、`链上数据 / 区块浏览器`、`预测市场` 这类类别分组
- `bytedance_direct.list` 适合按 `字节跳动 / ByteDance` 与 `抖音 / Douyin` 分组
- `global_media.list` 按上游主体与 X/Twitter 兼容覆盖分组；`proxy/twitter.list` 提取既有五个专用域名用于前置独立选点，不扩入 xAI/Grok。Polymarket 独立归入 `crypto_tw` 台湾入口。

不要默认把所有显式域名堆成一段、所有关键词再堆成另一段；这样后续找某个平台时要来回跳，不利于维护。

## 小节内部顺序

同一小节里，默认按这个顺序排列：

1. 小节说明注释
2. `INCLUDE,upstream/...`
3. 显式入口
4. 兜底入口

其中“显式入口”通常包括：

- `DOMAIN`
- `DOMAIN-SUFFIX`
- `DOMAIN-WILDCARD`
- `IP-CIDR`
- `IP-CIDR6`
- `GEOIP`
- `IP-ASN`
- `ASN`

IP 类源规则可以只写主体字段；构建产物会自动补 `no-resolve`。这样即使混合规则集里同时存在域名和 IP 规则，也不会为了判断 IP 类规则额外触发本地 DNS。纯 IP 规则集在客户端 `RULE-SET` 调用层仍建议保留 `no-resolve`，让意图更明显。

“兜底入口”通常包括：

- `DOMAIN-KEYWORD`
- 少量高价值、长期稳定的广覆盖规则

这样做的目标是让维护者先看到“精细来源”，再看到“本地补站”，最后看到“更宽泛的兜底”。

## 什么时候按平台分组，什么时候保持简单

不是每个文件都要强行拆成很多小节。

适合按平台 / 服务细分的小节：

- 一个文件承接多个平台、多个品牌、多个产品入口
- 文件里既有多个 `INCLUDE`，又有多组显式域名与关键词兜底
- 维护者需要经常按平台查找和补规则

适合保持“上游主体 + 本地最高优先级兜底”的简单结构：

- `cn_direct.list` 这种宽泛基础兜底文件
- `telegram.list` 这种上游主体很明确、手写入口很少的入口型文件
- 只有一两个本地补站的小文件

简化版仍建议写清楚边界，例如：

- 这个文件是“最宽泛的基础兜底”，顺序应放在细分规则之后
- 这个文件只保留“官方域名 / 短链 / 客户端入口”，不承接通用广覆盖

## 上游与本地规则的边界

默认采用“上游优先 + 本地兜底”的写法：

- 上游负责持续维护的精细规则
- 本地只保留你真实需要、上游暂未稳定覆盖、或者需要更激进兜底的部分

本地兜底不应膨胀成上游镜像。只有满足下面至少一条时，才值得补本地规则：

- 这是你真实命中过、且经常用到的入口
- 这是高频品牌词，漏掉后很容易回退到错误出口
- 这是上游更新慢、但你需要更激进覆盖的类别
- 这是你有意保留的“观察兜底”

## 文件头必须写清楚的内容

每个中大型源规则文件，头部至少回答这几个问题：

- 这份规则负责什么
- 它默认绑定哪个区域 / 动作
- 它不负责什么
- 它和相邻规则文件的边界是什么
- 客户端顺序上应放在谁前面或后面

例如：

- `ai_us.list` 要明确“只负责海外 AI，不负责国内 AI，并默认绑定美国策略”。2026-09-16 起只维护审核后的 DOMAIN/DOMAIN-SUFFIX，禁止关键词、通配符、共享云根域与 IP/ASN；上游快照作为候选，不能整包 INCLUDE 绕过审核。此项是一般“上游优先”编排的范围例外，按产品分组仍保留。
- `ai_cn_direct.list` 要明确“显式国内 AI 在前，字节共享基础设施仍交给 bytedance_direct”
- `google_hk.list` 保留 Google 通用域名与完整 IP 空间；Google AI 在 `ai_us`，客户端前置美国入口，Google 业务组展示六地区自动组；安卓及其他客户端默认香港；用户的地区要求不能因线路故障而改变。下载兼容性继续复用现有资产，进程和传输保护留在安卓配置，详见 [专项说明](android-network-repair.md)。
- `cn_direct.list` 要明确“它是最宽泛的大陆通用兜底，应放在更细分规则之后”

私有服务商导出的端点清单还必须遵守额外的脱敏与原子更新边界：原始响应只在内存中处理，逐行完整校验 IPv4、端口与认证字段，拒绝空响应、异常行、非公网 IPv4 和重复 IP；全部通过后按 IPv4 数值排序并全量替换。公开源规则只允许保留 `IP-CIDR,<IPv4>/32`，下载地址、端口、用户名、密码、令牌和 `plan_id` 一律不得进入仓库、日志或文档。

## 文件边界补充

- 文件路径反映当前语义；已撤销的 AWS 地区 IP 与链式 SOCKS5 资产不得恢复。

## 只改源文件、不改 dist 的情况

如果本次修改只涉及：

- 注释重写
- 小节重排
- 说明增强

且构建后确认 `dist/` 内容没有变化，那么允许最终只提交源文件本身。

但即使预期 `dist` 不变，也仍然必须执行：

- `powershell -ExecutionPolicy Bypass -File tools/build_rules.ps1`
- `powershell -ExecutionPolicy Bypass -File tools/check.ps1`

不能因为“只是注释调整”就跳过验证。

## 何时同步文档与仓库约定

当你修改的是“规则内容”时，未必需要更新维护文档。

但当你修改的是下面这些内容时，必须同步更新仓库内的经验沉淀：

- 规则编排方式
- 文件边界
- 维护方法论
- 默认排序原则
- 上游与本地兜底的分工

最低要求是同步更新：

- `AGENTS.md`
- `README.md`
- 这份文档 `docs/rule-authoring-style.md`

反过来说，只要你已经改了 `docs/rule-authoring-style.md`，就不要把它当成“只补一份说明文档”；默认还要同步把同一套约束写回 `AGENTS.md` 与 `README.md`。

## 错误驱动的经验迭代闭环

任何命令失败、错误假设、用户纠正、验证失败、回滚或安全边界误触，都自动触发一次同任务内复盘，不等待下次再补。复盘固定回答四件事：

1. 现象是什么，在哪个最小步骤暴露
2. 根因是仓库逻辑、错误假设、工具使用还是外部状态
3. 本次如何修复，并用什么证据确认
4. 怎样让同类错误下次更早失败或不再发生

沉淀位置按可执行性排序：

- 能机械判断的，优先新增或收紧测试、检查脚本、guardrail
- 属于具体脚本或配置语义的，写在离实现最近的注释或专项文档
- 属于跨仓库维护方法的，同步更新 `AGENTS.md`、`README.md` 与本文件
- 会诱发错误的旧说明必须同步删除或改正，不能只在后面追加一条相反说明

不要把一次性外部故障永久化。临时网络波动、上游偶发不可用或本机权限限制，应记录为本次验证限制；只有可复现、可归因或具有明确安全边界的经验才进入长期规则。

私有配置检查还有一条强制边界：脱敏必须发生在命令或工具输出之前。不要读取并打印完整私有行后再依赖最终回复遮盖；优先输出字段名、计数、哈希，或先在内存中替换 URL、令牌、密钥与证书参数再输出。发生误输出时，应停止继续扩散敏感值，并把检查方式改成默认安全的最小输出。

## 当前已标准化的参考文件

下面这些文件现在已经按这套风格整理过，可以作为后续修改时的直接参考：

- `rules/region/us/ai_us.list`
- `rules/direct/ai_cn_direct.list`
- `rules/direct/bytedance_direct.list`
- `rules/region/hk/google_hk.list`
- `rules/region/tw/crypto_tw.list`
- `rules/region/hk/global_media.list`
- `rules/region/hk/wps_kdocs.list`
- `rules/region/hk/telegram.list`
- `rules/direct/cn_direct.list`

后续新增或重构类似规则时，优先向这些文件的组织方式看齐，而不是重新发明一套新的注释风格。

配置归并时，先复用已有规则集并验证首条匹配；只有独立职责才新增源文件。`aisi_direct` 只承接 Surge Personal 原有爱思域名与关键词，Apple 更新复用 `apple_direct`；`ai_dns_us` 只承接 Surge AI 解析器的精确传输主机。Google Play 已有覆盖，不建立重复规则集。设备地址、订阅端点不进入公开源规则；机场界面组不是可按规则引用数删除的冗余。

规则停用保留资产；明确删除业务时清理完整依赖图，包括节点、组成员、dialer-proxy / underlying-proxy、DNS、同步与构建入口。网站访问与购买的代理端点分别确认。2026-10-23：Webshare 网站与其他 24 个住宅代理网站域名保留；删除 ips5 专项直连、五份 AWS 地区 IP、链式 SOCKS5 与阿里系强制代理的源规则、登记、专用同步代码及产物。私有链式节点、负载均衡池和拨号引用一起清理。1Password 官方快照合并到 proxy/general_proxy，Polygon/BSC RPC 快照合并到 region/tw/crypto_tw，继续上游更新；通用代理与 Crypto 台湾出口、默认国内 DNS 保持。AdsPower 资产继续保持删除。 细则见[规则停用与删除](rule-deactivation.md)。

「机场｜动态IP·住宅代理」总清单通过 INCLUDE 复用原住宅代理清单。公开机场官网按精确主机名收录，专用代理服务可用后缀。新增规则须核对私人订阅专用和共用端点是否被更早的公开规则覆盖。详见 [代理服务规则](proxy-services.md)。

精简兜底由完整 cn_direct 与仅含 DOMAIN/DOMAIN-SUFFIX 的 gfw_precise 自动推导；保留双向域名重叠与全部 IP 规则，不手写上游镜像。cn_direct_light → gfw_precise → DIRECT 三项必须相邻，工作白名单不适用；规则语法扩展必须先补等价证明与检查。

兼容路径与出口分开维护：`region/hk/wps_kdocs` 按 2026-09-18 要求统一 DIRECT，路径保留以兼容已有订阅。文件头、上游登记和客户端必须明确当前语义；不得从目录或 provider 名推断香港出口。

Notion 旧地区路径仅兼容：域名范围维持官方域名族与已授权品牌兜底，首条调用必须早于 Google 广谱；Mihomo 与 Surge 均复用香港自动选择，不把共享 CDN 或 IP 地址空间加入单一服务。详见 [Notion 网页优化](notion-network-optimization.md)。

## 独立业务与共享 CDN 边界

2026-09-25 新增 proxy/youtube：当上游清单混入其他产品的下载 CDN 或共享 IP 时，应审核提取专用域名，不能因名称相同就整包 INCLUDE。YouTube 使用专用域名加原品牌兜底；gvt1/gvt2、ggpht 和共享地址仍由 Google 承接。正例与共享资源负例一起检查，google_hk 保留旧覆盖兼容。新业务入口须同步七份配置的调用、DNS 依赖和策略组，明确工作白名单边界，见 [重构说明](service-groups-refactor.md)。

香港券商聚合示例：统一 `region/hk/hk_securities` 先 INCLUDE 既有券商主体，再补香港优先兼容规则中的券商品牌兜底；不能为减少 INCLUDE 数量而整包引入含非券商业务的混合文件。客户端统一入口必须前置于兼容项，保留旧规则资产。

## 通用代理业务命名

2026-12-21 起，Notion 与用户优先代理使用 `rules/proxy/notion.list`、`rules/proxy/user_priority.list`，不以旧香港出口命名。迁移源路径时分别同步上游分类键、merge target、客户端 provider、产物引用与回归夹具；尊嘉只在香港券商统一源维护。
