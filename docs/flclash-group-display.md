# FlClash 分组展示

2026-12-22 支付与券商修订：`region/multi/payment_crypto` 改名为 `region/multi/payment_services`（支付、加密支付、虚拟卡卡台），provider 为 `multi_payment_services`，绑定“支付与虚拟卡”；新增用户指定五个卡台域名。“香港券商”改为“国际券商”，客户端入口改用 `region/multi/international_brokers` / `multi_international_brokers`，INCLUDE 旧香港入口并增加美、日、韩各五家主要券商。两个父组均为可见 select，按香港、台湾、日本、韩国、新加坡、美国顺序展示六地区候选，默认香港且无 DIRECT，不带测速字段。同步公开模板与六份私人配置，iOS 从桌面重派生；安卓既有香港 select、AI/Crypto 地区、国内默认 DNS 与工作最终 REJECT 保持。工作仅授权本次支付/券商扩展。本条取代下文支付走节点选择、券商固定香港/逐机场候选的旧约定；维护及官方域名依据见 docs/payment-brokers.md。

2026-12-21：私人桌面、安卓及派生 iOS 删除 `👋 手动切换` 与 `♻️ 自动选择`。`🚀 节点选择` 保留既有六地区顺序（初始香港），直接使用原手动组的全部 provider 与套餐排除条件，可在同一个入口选择地区组或原始节点。原总自动的普通规则和 rule-provider 下载出站统一改到节点选择；机场 provider 仍 DIRECT。机场检查改从节点选择取得过滤条件，不依赖已删组。原业务组、GLOBAL、地区过滤与 DNS policy 保持；Surge 与公开模板不套用本次私人精简。

2026-12-13：GLOBAL 固定放在 `proxy-groups` 第一位，其他分组保留相对顺序。维护脚本与检查器保护此顺序，桌面、安卓同步，iOS 从桌面重新派生。刷新/导入配置后，客户端使用默认分组排序时应首先显示 GLOBAL；规则模式仍按原有 hidden 设置隐藏它。

2026-12-12：私人桌面、安卓增加显式 `GLOBAL` select，覆盖 Mihomo 自动生成的全量候选。只引用当前美国、台湾、香港的逐机场 url-test 子组；现有七家共 21 个候选，沿用实际组名与别名。Google、YouTube 等业务组、六地区汇总、总自动、节点选择、手动切换、机场检查、DIRECT、REJECT 和原始节点均不进入 GLOBAL。GLOBAL 不新增订阅或测速，不接入业务规则；iOS 从桌面重新派生。

本机确认 FlClash `0.9.4+2026111907`。[该版本显示逻辑](https://github.com/chen08209/FlClash/blob/v0.9.4/lib/providers/state/proxies.dart)在 `Mode.global` 下直接显示全部 groups，仅在 `Mode.rule` 下按 hidden 过滤。因此 `hidden: true` 只能控制规则模式卡片，不能让全局模式仅显示 GLOBAL。用户本轮选择只改配置，不改客户端；全局模式顶层仍有其他卡片，展开 GLOBAL 后只显示上述地区-provider 候选。不能为精简界面而删除规则模式需要的业务组。

[Mihomo v1.19.25 配置解析](https://github.com/MetaCubeX/mihomo/blob/v1.19.25/config/config.go)检测到自定义 GLOBAL 后不再创建默认全量组。配置将 GLOBAL 设为 `hidden: true`，避免规则模式增加入口；回归保护候选完整性、唯一性、别名解析、重复执行和旧候选清理，禁止额外来源与 GLOBAL 自引用或被其他组引用。规则模式的既有 DNS、业务组、地区限制、订阅和规则保持；更改后仍需用户刷新/导入，已保存 GLOBAL 选择若被移除，应重新选择一个保留的子组。配置检查不能证明当前应用已加载或真实 DNS/业务出口已验收。

2026-11-26 增加一个可见的“机场检查”管理入口，逐 provider 手动子组隐藏并从总组展开；该入口不参与业务分流、不增加定时测速。维护命令仍为下文的 `tools/flclash_group_display.py`，桌面变化后重新派生 iOS。状态汇总与脱敏结构示例见 [机场管理](flclash-provider-management.md)。

2026-11-22 的总自动六地区层级与独立全量手动组已由上述精简取代。六地区自动引擎仍独立存在，可从业务卡片或节点选择展开；不再维护跨六地区的总自动测速组。

AI / Microsoft 的美国机场子组、Crypto 的台湾机场子组、供 GLOBAL 和兼容入口使用的香港机场子组显式 `hidden: true`，在规则模式中只从父组内选择，避免成为独立顶层卡片。安卓香港地区组仍为可见 select，保留已保存线路和隔离规则，不因此次显示调整恢复自动回退。AI 美国、Crypto 台湾、日本入口、香港券商、默认国内 DNS 和规则顺序保持原样。

所有保留组使用蓝色简洁线条图标。使用 `icon: data:image/svg+xml;base64,...` 内嵌 SVG 路径，没有额外图标下载和本地文件依赖；名称保持原样。仅加 emoji 不会替换左侧“自”字，因为 FlClash 的 GroupMonogram 会跳过 emoji，寻找第一个字母、汉字或数字。

脱敏结构示例（图标字段省略）：

```yaml
proxy-groups:
  - name: "🚀 节点选择"
    type: select
    proxies:
      - "🇭🇰 香港-自动选择"
      - "🇨🇳 台湾-自动选择"
      - "🇸🇬 新加坡-自动选择"
      - "🇯🇵 日本-自动选择"
      - "🇺🇸 美国-自动选择"
      - "🇰🇷 韩国-自动选择"
    use: [provider_a, provider_b]
    exclude-filter: '(?i)^(剩余流量|套餐到期|expire date|traffic reset)'
  - name: "美国-provider_a"
    type: url-test
    hidden: true
    # 保留原有 use、美国过滤条件、测速字段。
```

维护入口：`tools/flclash_group_display.py --private-root <实际私人配置目录>`，先预检两份文件，再更新分组并精确迁移旧组的规则目标与规则下载出站。桌面更新后先构建，再通过 `tools/derive_clashmi_profile.py` 重新派生 iOS。Surge 与公开通用模板不套用私人 UI 约束。

回归检查保护两个旧组及引用均不存在，节点选择保留六地区顺序、全部 provider 和套餐过滤，规则下载使用节点选择；业务规则仅迁移旧总自动目标，DNS 与订阅内容不变。迁移先按正式 YAML 预检两份配置再写入；旧手动组仅作为首次迁移的过滤来源，重复运行从节点选择读取，避免删组后机场检查生成失败。保留 no-resolve 等规则后缀，并按解析后的精确策略名迁移带引号目标，不对 URL 或地区组名做全文替换。

原生 `mihomo -t -d <任务临时目录>` 仍会为 IP-ASN 规则初始化 `ASN.mmdb`。隔离语法检查应预置已校验的本地数据库，并将订阅和规则 provider 替换为本地测试资产；冷启动下载超时须与语法失败分开报告，不能据此修改生产路由。PyYAML 重序列化临时副本时须将 YAML 1.1 解析成布尔值的 `find-process-mode: off` 恢复为字符串 `off`。

此前“隐藏状态不作为验收条件”的旧说明只适用于 Surge，不能用于 FlClash 的规则模式。静态成功不代表应用已导入；导入后需确认两张旧卡片消失，节点选择可展开六地区与原始节点，GLOBAL 候选精简，并另验设备 DNS/连接。原先保存在节点选择中的已删除候选应重新选择；未配置 HTTP 控制器时运行态未知。

客户端依据：[FlClash v0.9.1 图标与首字回退](https://github.com/chen08209/FlClash/blob/v0.9.1/lib/widgets/icon.dart)、[策略组卡片](https://github.com/chen08209/FlClash/blob/v0.9.1/lib/views/proxies/card.dart)。
