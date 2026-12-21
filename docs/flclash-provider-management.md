# FlClash 机场管理

2026-11-26：私人桌面和安卓采用一个“机场检查”入口，每个当前 `proxy-providers` 二级键对应一个隐藏的 `select` 子组。管理入口用于查看节点来源、手动测试与排查，不接入现有业务候选或规则出口；美国 AI、台湾 Crypto、香港券商、日本入口、安卓香港固定线路与国内 DNS 保持原有设计。Surge 和公开通用模板不增加这些管理组；iOS 由桌面重新派生。

脱敏结构示例（实际生成时保留内嵌 SVG 图标，套餐排除条件复用节点选择；全量手动组已于 2026-12-21 删除）：

```yaml
proxy-groups:
  - name: 机场检查
    type: select
    hidden: false
    proxies: [机场-provider_a, 机场-provider_b]
  - name: 机场-provider_a
    type: select
    hidden: true
    use: [provider_a]
    exclude-filter: '(?i)^(剩余流量|套餐到期|expire date|traffic reset)'
  - name: 机场-provider_b
    type: select
    hidden: true
    use: [provider_b]
    exclude-filter: '(?i)^(剩余流量|套餐到期|expire date|traffic reset)'
```

管理组不设置 `url`、`interval`、`lazy` 或组级测速，不重复增加定时探测；provider 自己的检测周期继续按桌面 300 秒、安卓 600 秒。点击客户端手动测速仍会发起网络测试。

维护配置：

```powershell
.\.venv\Scripts\python.exe -B -X utf8 tools/flclash_group_display.py --private-root "$env:USERPROFILE\Desktop\rulemesh-local"
powershell -ExecutionPolicy Bypass -File tools/build_rules.ps1
.\.venv\Scripts\python.exe -B -X utf8 tools/derive_clashmi_profile.py --private-root "$env:USERPROFILE\Desktop\rulemesh-local"
```

两份文件先全部预检再写入；管理子组按真实 provider 清单重建，清理旧管理引用。未修改行保留原行尾，新增或重写行使用 LF；回归保护混合行尾下重复运行的字节一致性，避免 CR 残留导致空行累积。

按需状态汇总：

```powershell
powershell -ExecutionPolicy Bypass -File tools/check_flclash_providers.ps1
# 其他运行配置位置必须显式提供客户端实际生成文件，不能传订阅缓存。
powershell -ExecutionPolicy Bypass -File tools/check_flclash_providers.ps1 -RuntimeConfig '<实际生成的 config.yaml>' -Json
```

默认按登记文件解析私人目录，读取 `%APPDATA%\com.follow\clash\config.yaml` 作为桌面实际生成配置。入口先核对两份源配置的 provider 名称、URL、DIRECT 和 User-Agent；漂移即停止下载。随后复用必检订阅检查器，显式绕过系统代理并保留相同 User-Agent，在总计 60 秒硬预算内并发下载和读取一次控制器。源清单与运行配置订阅清单不符时，不请求控制器，报告运行配置漂移。

控制器只来自实际生成配置的 `external-controller` 或 `external-controller-pipe`，仅读取一次 `GET /providers/proxies`；不猜端口、不使用 FlClash 私有 IPC、不强制 healthcheck、不更新 provider、不重载配置、不启动客户端。管道使用异步连接与 HTTP 的同一取消期限；HTTP 绕过系统代理并禁止跳转。控制器为空或不可读时立即报告运行态未知。

输出的口径：

| 字段 | 含义 |
| --- | --- |
| HTTP、订阅条目 | 本次下载状态与正式 YAML 顶层 proxies 数量，可能包含套餐占位项 |
| 载入候选 | 控制器当前载入节点，复用节点选择的套餐占位过滤；不是整家真实服务器数量 |
| 近期成功 | alive=true，按时间戳取最新健康记录，delay>0，且在 max(2×实际 interval,600 秒) 内 |
| 近期失败 | 有新鲜记录且 alive=false 或 delay=0；一次失败不能判整家永久失效 |
| 未知 | 无历史、过旧、未来、时间不可解析、无有效周期或字段不足 |
| 美/台/港成功 | 按实际逐机场地区组过滤条件统计近期成功候选，缺少对应组或运行态即未知 |
| 剩余、到期 | 服务端 Subscription-Userinfo 提供的数据；零值或缺失显示未提供，不解释为永久 |

HTTP 非 200、解析失败、空列表、明确到期或流量耗尽会返回非零退出码。“当前可用”还要求至少一个近期成功节点；退出码 0 只表示订阅闸门通过，运行态仍可能未知。结构化输出分别保留端点/内容、配额、日历有效期和运行态。显示的所有数量均按节点条目计，同服务器的多条线路不去重。

输出仅包含 provider 名、状态、计数、剩余比例和到期时间，不回显 URL、令牌、节点名、server、控制器密钥、请求头或响应正文；异常也只输出固定诊断。原始响应仅在内存中处理。健康目标可达不能代替 AI/Google 等实际业务或 DNS 出口验收。

配置生成与客户端导入分开：更新源配置后需在各端刷新/导入，核对新增管理入口、七家子组和套餐占位过滤，随后另验实际连接与 DNS。没有设备或控制器时明确报告未验收，不引用旧报告或缓存补足证据。
