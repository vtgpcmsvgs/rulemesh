# FlClash 分组展示

2026-11-26 增加一个可见的“机场检查”管理入口，逐 provider 手动子组隐藏并从总组展开；该入口不参与业务分流、不增加定时测速。维护命令仍为下文的 `tools/flclash_group_display.py`，桌面变化后重新派生 iOS。状态汇总与脱敏结构示例见 [机场管理](flclash-provider-management.md)。

2026-11-22：私人桌面和安卓的 `♻️ 自动选择` 保持 url-test，候选改为香港、台湾、日本、韩国、新加坡、美国六个地区组。展开时显示地区卡片，继续自动比较各地区组当前线路；全部原始节点仍可从 `👋 手动切换` 查看。候选范围因此收敛到这六个地区。

AI / Microsoft 的美国机场子组、Crypto 的台湾机场子组、香港券商的香港机场子组显式 `hidden: true`，只从父组内选择，避免成为独立顶层卡片。安卓香港地区组仍为可见 select，保留已保存线路和隔离规则，不因此次显示调整恢复自动回退。AI 美国、Crypto 台湾、日本入口、香港券商、默认国内 DNS 和规则顺序保持原样。

所有组使用简洁线条图标，总自动组为绿色循环箭头，其余为蓝色业务或循环图标。使用 `icon: data:image/svg+xml;base64,...` 内嵌 SVG 路径，没有额外图标下载和本地文件依赖；名称保持原样。仅加 emoji 不会替换左侧“自”字，因为 FlClash 的 GroupMonogram 会跳过 emoji，寻找第一个字母、汉字或数字。

脱敏结构示例（图标字段省略）：

```yaml
proxy-groups:
  - name: "♻️ 自动选择"
    type: url-test
    hidden: false
    url: "https://www.google.com/generate_204"
    interval: 300 # 安卓 600
    tolerance: 50
    timeout: 5000
    lazy: false
    proxies:
      - "🇭🇰 香港-自动选择"
      - "🇨🇳 台湾-自动选择"
      - "🇯🇵 日本-自动选择"
      - "🇰🇷 韩国-自动选择"
      - "🇸🇬 新加坡-自动选择"
      - "🇺🇸 美国-自动选择"
  - name: "美国-provider_a"
    type: url-test
    hidden: true
    # 保留原有 use、美国过滤条件、测速字段。
```

维护入口：`tools/flclash_group_display.py --private-root <实际私人配置目录>`，先预检两份文件，再只替换分组字段。桌面更新后先构建，再通过 `tools/derive_clashmi_profile.py` 重新派生 iOS。Surge 与公开通用模板不套用私人 UI 约束。

回归检查同时保护地区层级、隐藏状态、图标和 DNS/规则/订阅不变；此前“隐藏状态不作为验收条件”的旧说明只适用于 Surge，不能用于 FlClash。静态成功不代表应用已导入；导入后需确认顶层无机场子组、展开总组为六地区、图标显示，并另验设备 DNS/连接。未配置 HTTP 控制器时运行态未知。

客户端依据：[FlClash v0.9.1 图标与首字回退](https://github.com/chen08209/FlClash/blob/v0.9.1/lib/widgets/icon.dart)、[策略组卡片](https://github.com/chen08209/FlClash/blob/v0.9.1/lib/views/proxies/card.dart)。
