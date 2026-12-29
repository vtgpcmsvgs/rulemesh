# 支付与虚拟卡、国际券商

2026-12-22：支付入口从 `region/multi/payment_crypto` 改为 `region/multi/payment_services`，含支付、加密支付、法币入金、虚拟卡卡台；客户端 provider 为 `multi_payment_services`，绑定“支付与虚拟卡”。新增用户指定的 `79card.com`、`youcardx.com`、`coinepay.net`、`longfungx.com`、`speedreachvcc.com`，均覆盖主域与子域。

同日按用户追加要求加入 `zovocard.com`、`orbitcard.cc`，以 `DOMAIN-SUFFIX` 覆盖主域和子域，复用“支付与虚拟卡”与默认国内 DNS。此类域名增补只维护共享源并重建产物；六份私人配置已引用该入口时，核对引用和 iOS 派生一致性即可，无需重复增加内联规则。

Stripe 的支付、风控、静态资源和反馈请求统一走“支付与虚拟卡”。`stripe.com` 的后缀规则只能匹配该主域及子域。[Stripe 官方域名清单](https://docs.stripe.com/ips#stripe-domains)另列出 `m.stripe.network` 和 `b.stripecdn.com` 等主机，用户的连接记录还包含 `stripefeedback.com`。因此分别登记 `stripe.network`、`stripecdn.com` 和 `stripefeedback.com` 三个独立后缀。共享验证码服务 `hcaptcha.com` 不纳入支付规则。更新规则集后，用这三个实际主机名检查新连接的首条命中。

券商客户端入口改用 `region/multi/international_brokers` / `multi_international_brokers`，绑定“国际券商”。新源 INCLUDE 既有 `region/hk/hk_securities`，完整保留香港券商、港交所参与者、尊嘉和既有安卓券商后端覆盖。旧香港子源和产物保留兼容维护，当前模板不再直接调用旧入口。

两个可见父组均为 `select`，依次提供香港、台湾、日本、韩国、新加坡、美国六个既有地区组，初始香港；不混入 DIRECT、原始节点或逐机场子组，不设置父组测速字段。安卓的“香港-自动选择”沿用既有手动 select 与保存线路。香港逐机场子组继续供 GLOBAL 与兼容资产使用，不因券商改名删除；Mihomo 中不再作为券商业务默认路径，改为 lazy: true 按需测速。

公开 Surge/Mihomo 模板、三份私人 Surge 与两份 FlClash 同步，iOS 从桌面重新派生。支付与券商入口均早于 Google 完整地址空间；AI、微信/QQ 优先级保持。工作版仅扩展用户本次指定的支付/券商业务覆盖，不新增设备或通用放行，最终仍 `FINAL,REJECT`。

普通支付与券商 DNS 使用默认国内双 DoH，不新增专用 nameserver-policy / Host。六地区切换改变业务出口；新增域名并不自动扩展 DNS 例外。配置静态检查、在线订阅下载和设备实际 DNS/出口验收分别报告。

## 新增券商范围与依据

以下为 2026-12-22 从官网及官方产品页面核对的主要券商服务域名；本次各地区五家，不代表全部券商目录。不猜测 API、交易行情域或硬编码 IP。未来资产仅加入证券服务子域，避免把同集团其他业务整域接管。三星证券官网由官方 Samsung Finance 概览列明；NH 使用当前 `nhsec.com`，不凭旧名称猜测兼容域。

| 地区 | 券商 | 规则域名 | 官方依据 |
| --- | --- | --- | --- |
| 美国 | 嘉信理财 | `schwab.com` | <https://www.schwab.com/> |
| 美国 | 富达投资 | `fidelity.com` | <https://www.fidelity.com/> |
| 美国 | 盈透证券 | `interactivebrokers.com`、`ibkr.com` | <https://www.interactivebrokers.com/>（官方页面含 ibkr.com 链接） |
| 美国 | 亿创理财 E*TRADE | `etrade.com` | <https://us.etrade.com/>；<https://www.morganstanley.com/press-releases/morgan-stanley-completes-acquisition-of-e-trade> |
| 美国 | Robinhood | `robinhood.com` | <https://robinhood.com/> |
| 日本 | SBI 证券 | `sbisec.co.jp` | <https://www.sbisec.co.jp/> |
| 日本 | 乐天证券 | `rakuten-sec.co.jp` | <https://www.rakuten-sec.co.jp/> |
| 日本 | Monex 证券 | `monex.co.jp` | <https://www.monex.co.jp/> |
| 日本 | 松井证券 | `matsui.co.jp` | <https://www.matsui.co.jp/> |
| 日本 | 野村证券 | `nomura.co.jp` | <https://www.nomura.co.jp/> |
| 韩国 | 未来资产证券 | `securities.miraeasset.com` | <https://securities.miraeasset.com/> |
| 韩国 | 三星证券 | `samsungpop.com` | <https://www.samsunglife.com/static/company/english/IR/OV_DW_OVE001__06.pdf>（Samsung Finance 官方概览） |
| 韩国 | 韩国投资证券 | `truefriend.com` | <https://www.truefriend.com/> |
| 韩国 | Kiwoom 证券 | `kiwoom.com` | <https://www.kiwoom.com/h/main> |
| 韩国 | NH 投资证券 | `nhsec.com` | <https://www.nhsec.com/> |

## 维护与回归

修改源后运行 `tools/build_rules.ps1`，完整退出后派生 iOS，再运行 `tools/check.ps1`。`tests/test_payment_brokers.py` 检查主域/子域及 TCP/UDP 首条命中、香港覆盖完整保留、非券商负例、六地区菜单和 DNS 例外范围；现有业务检查同时保护默认香港、唯一入口、规则顺序及工作兜底。

此次预检发现 `hk-securities` 是 `hk-securities-aggressive` 的字符串前缀；增补上游登记应按完整 ID 行匹配，不能按前缀计数或替换。唯一锚点失败必须停止全部写入。暂存清单与原始新增/删除清单对照时，使用 git diff --cached --name-only --no-renames，避免 Git 自动识别重命名后合并路径而产生错误告警。新源的注释不能只写英文品牌名，应加中文名称或“证券”等中文说明，构建入口会机械检查。

券商从固定香港迁移至六地区后，旧香港逐机场子组不再是实际业务默认链；继续 lazy: false 会触发性能基线失败。应保留子组并改为按需检测，不能删除 GLOBAL 候选或放松健康检查；该情形由专项回归覆盖。

私人 Surge 旧行含 CRLF，直接替换组名会把改写行的 CR 继续带入字节仓库并被 diff --check 拦截。复用 tools/flclash_group_display.py 的 preserve_lines，以修改前字节为基准保留未修改行，新增和改写行使用 LF；不要统一全文件行尾或修改 core.autocrlf。新增策略组会移动后续节的行号，结构审计应比较节内容，不能把解析器返回的定位行号一起当成配置变化。
