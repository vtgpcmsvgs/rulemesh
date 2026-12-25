# GeoIP 上游说明

Surge 与 Mihomo 直接使用 `MetaCubeX/meta-rules-dat` 持续更新的 [country.mmdb](https://github.com/MetaCubeX/meta-rules-dat/releases/download/latest/country.mmdb)。这是 Mihomo 官方文档采用的主流入口；不对项目“最热门”作未经统计的排名判断。

Surge 设置 `geoip-maxmind-url`；Mihomo 设置 `geodata-mode: false` 与 `geox-url.mmdb`，并保留每 24 小时自动更新。首次下载仍需要可用网络。

按 [MetaCubeX 的 GeoIP 与 Country 说明](https://github.com/MetaCubeX/meta-rules-dat#geoip-与-country)，完整版 `country.mmdb` 的数据来自 [Loyalsoldier/geoip](https://github.com/Loyalsoldier/geoip)。精简版 `country-lite.mmdb` 使用另一数据源，两个客户端均使用完整版。

上游曾改写来源说明，旧同步器因找不到固定中文短语而误报。同步时核对 GitHub Release 和 jsDelivr 的完整下载链接，并在 `country.mmdb` 同一行核对来源仓库链接。仅在致谢或精简版说明中出现该仓库不足以确认来源。下载入口缺失或来源不符时保留旧快照并告警。回归测试使用独立的 README 样本，避免校验器和测试共用过时文案。

仓库仅在 `rules/upstream/geodata/metacubex_country_mmdb.yaml` 登记来源与下载入口，不提交二进制。构建和每日同步工作流不再二次发布 GeoIP Release。原有历史 Release 无需删除，但当前配置不再引用它。

未定制公共资产优先活跃上游；本仓库有本地补充、合并或客户端格式转换的自定义规则继续引用 dist。未来切换默认来源时同步更新登记生成器、模板、私有配置、测试和使用文档。
