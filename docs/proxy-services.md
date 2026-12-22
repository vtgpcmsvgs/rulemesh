# 机场、动态 IP 与住宅代理分流

「机场｜动态IP·住宅代理」是可见的手动选择组，候选依次为香港、台湾、日本、韩国、新加坡、美国，默认香港。普通 DNS 使用国内双 DoH。公开 Surge、Mihomo 模板及日用私人配置通过 `region/multi/proxy_services` 接入。工作版仅重绑原住宅代理清单、已登记机场官网和已有浏览器例外。

公开总清单保留原有 25 条住宅代理规则，并增加机场官网、动态 IP、住宅、ISP、移动代理和代理 API。全部规则见 [代理服务清单](../rules/region/multi/proxy_services.list)。

- 机场只收录经公开入口确认的精确主机名。例如 Just My Socks、iKuuu、奶昔官方论坛和 CordCloud。裸域和实际提供页面的 `www` 主机分别验证。<https://justmysocks.net/> · <https://ikuuu.one/> · <https://forum.naixi.net/> · <https://cordcloud.biz/>
- 专用代理服务收录服务商主域及其子域。例如快代理、巨量 IP、亿牛云、Proxy-Cheap、IP2World、Thordata 和 Live Proxies。<https://www.kuaidaili.com/> · <https://www.juliangip.com/> · <https://www.16yun.cn/> · <https://www.proxy-cheap.com/> · <https://ip2world.com/> · <https://www.thordata.com/> · <https://liveproxies.io/>
- 用产品、控制台或官网内容核对归属。对共享母域仅登记已核验的专用主机，遇到停放页、同名站或仅有登录错误时先查官方证据。排除节点 IP、ASN、订阅凭据、共享 CDN 和通用关键词。

私人订阅端点按 [端点同步说明](private-subscription-direct-sync.md) 管理。新增公开域名时，应与私人源中 SUBSCRIPTION 和 SHARED 主机做本地精确及后缀比对。Surge 对共用主机保留浏览器分流和其他进程直连，Mihomo 保留 provider 后台下载 DIRECT。同步桌面和安卓后重新派生 iOS。

性能基线对私有官网分流的例外只适用于带完整同步标记的端点规则。脱敏夹具把同步器的完整标记放在 rules 节内，关键字占位会触发标记检查失败。新增业务组时，同时检查公开 RULE-SET 和同步器生成的内联规则。
