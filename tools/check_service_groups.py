"""校验业务选择层、默认引擎和前置专项；只输出公共业务名与字段。"""
from pathlib import Path
import re

MARKER = "# RuleMesh 业务策略组：2026-09-25"
CLOUD = "海外云服务器"
CLOUD_RULE = "region/multi/overseas_cloud"
PROXY_SERVICES = "机场｜动态IP·住宅代理"
PROXY_SERVICES_RULE = "region/multi/proxy_services"
WORK_RESIDENTIAL_RULE = "region/multi/residential_proxy"
SERVICES = ("Google", "国际流媒体｜YouTube·Netflix等", "Twitter", "海外AI/中转站", "Telegram", "Crypto", "Microsoft", "Apple", "国际券商", "支付与虚拟卡", CLOUD, PROXY_SERVICES)
FIXED = {"海外AI/中转站": "us", "Crypto": "tw", "Microsoft": "us"}
MANUAL = ("Google", "国际流媒体｜YouTube·Netflix等", "Twitter", "Telegram", "Microsoft", "Apple", "国际券商", "支付与虚拟卡", CLOUD, PROXY_SERVICES)
MANUAL_FIXED_SERVICES = frozenset({"海外AI/中转站", "Crypto"})
MANUAL_FIXED_PROFILES = frozenset({
    "rulemesh-clashmi-ios.yaml",
    "rulemesh-flclash-desktop.yaml",
    "rulemesh-flclash-android.yaml",
})
REGION_LABELS = {"us": "美国", "tw": "台湾", "hk": "香港"}
REGIONS = {"🇭🇰 香港-自动选择": "hk", "🇨🇳 台湾-自动选择": "tw",
           "🇯🇵 日本-自动选择": "jp", "🇰🇷 韩国-自动选择": "kr",
           "🇸🇬 新加坡-自动选择": "sg", "🇺🇸 美国-自动选择": "us"}
ROUTES = {
    "region/multi/international_brokers": "国际券商",
    "region/us/ai_us": "海外AI/中转站", "region/us/ai_dns_us": "海外AI/中转站",
    "region/hk/google_hk": "Google", "proxy/youtube": "国际流媒体｜YouTube·Netflix等",
    "proxy/twitter": "Twitter",
    "region/hk/telegram": "Telegram", "region/tw/crypto_tw": "Crypto",
    "region/us/microsoft_us": "Microsoft", "direct/apple_direct": "Apple",
    "region/us/macos_update_us": "Apple",
    "region/multi/ai_relay": "海外AI/中转站",
    "region/us/microsoft_store_us": "Microsoft",
    "region/hk/global_media": "国际流媒体｜YouTube·Netflix等",
    "region/multi/payment_services": "支付与虚拟卡",
    CLOUD_RULE: CLOUD,
    PROXY_SERVICES_RULE: PROXY_SERVICES,
    WORK_RESIDENTIAL_RULE: PROXY_SERVICES,
    "proxy/notion": "🚀 节点选择",
    "proxy/user_priority": "🚀 节点选择",
    "proxy/general_proxy": "🚀 节点选择",
    "proxy/gfw_precise": "🚀 节点选择",
}
IDS = {
    "multi_international_brokers": "region/multi/international_brokers",
    "us_ai": "region/us/ai_us", "hk_google": "region/hk/google_hk", "proxy_youtube": "proxy/youtube",
    "proxy_twitter": "proxy/twitter", "hk_global_media": "region/hk/global_media", "proxy_gfw": "proxy/gfw_precise",
    "hk_telegram": "region/hk/telegram", "tw_crypto": "region/tw/crypto_tw",
    "us_microsoft": "region/us/microsoft_us", "direct_apple": "direct/apple_direct",
    "us_macos_update": "region/us/macos_update_us",
    "multi_ai_relay": "region/multi/ai_relay",
    "us_microsoft_store": "region/us/microsoft_store_us",
    "multi_payment_services": "region/multi/payment_services",
    "multi_overseas_cloud": CLOUD_RULE,
    "multi_proxy_services": PROXY_SERVICES_RULE,
    "multi_residential_proxy": WORK_RESIDENTIAL_RULE,
    "proxy_notion": "proxy/notion", "proxy_user_priority": "proxy/user_priority",
    "proxy_general": "proxy/general_proxy",
}


def default_chain(name, groups):
    """只遍历 select 的首项默认值；自动组是终点，环和空组不能当作有效默认值。"""
    chain = []
    while name in groups and groups[name].group_type in {"select", "smart", "url-test"}:
        if groups[name].has_external_source:
            return tuple(chain + [name])
        if name in chain or not groups[name].members:
            return ()
        chain.append(name)
        name = groups[name].members[0]
    return tuple(chain + [name])


def default_target(name, groups):
    chain = default_chain(name, groups)
    target = chain[-1] if chain else ""
    # 私人安卓链式地区组的香港终点是固定 SOCKS5 节点；业务默认值仍按地区组语义报告。
    try:
        import check_android_us_chain as android_chain
        if target in android_chain.US_EXITS and getattr(groups.get(target), 'approved_us_chain_exit', False):
            return android_chain.REGION
        if target in android_chain.HK_EXITS and getattr(groups.get(target), 'approved_hk_chain_exit', False):
            return android_chain.HK_REGION
    except (ImportError, AttributeError):
        pass
    return target


def identifier(parts, surge):
    from check_performance_baseline import BASE
    if len(parts) < 3 or parts[0] != "RULE-SET":
        return ""
    return parts[1].removeprefix(BASE + "surge/rules/").removesuffix(".list") if surge else IDS.get(parts[1], "")


def expected_service(parts, surge):
    # 私人配置保留 Raw 自举入口；它的优先命中不能绕过通用代理的节点选择。
    if parts[:2] == ["DOMAIN", "raw.githubusercontent.com"]:
        return "🚀 节点选择"
    return ROUTES.get(identifier(parts, surge))


def check(path: Path, lines, groups, rules, auto):
    import check_private_dns_precedence as parser
    import check_performance_baseline as baseline
    import check_android_us_chain as chain
    import check_android_stability as android
    surge = path.suffix == ".conf"
    us_chain = path.name in chain.PROFILES and chain.present(lines) and not chain.check(path, lines)
    work = path.name == parser.SURGE_WORK
    errors = []
    import flclash_group_display
    errors.extend(flclash_group_display.check(path, lines))

    def require(ok, message):
        if not ok:
            errors.append(message)

    def source(group):
        match = re.search(r'(?:^|,)\s*policy-path=([^,]+)', lines[group.line-1])
        return parser._scalar(match.group(1)) if match else ""

    def group_block(group):
        end = next((i for i in range(group.line, len(lines)) if lines[i].startswith("  - name:") or re.match(r'^[\w-]+:', lines[i])), len(lines))
        return lines[group.line:end]

    expected_sources = ({source(g) for n, g in groups.items() if g.group_type == "select" and g.has_external_source and (n.startswith("✈️ ") or n.startswith("机场 "))}
                        if surge else set(parser._parse_mihomo_proxy_provider_names(lines)))
    require(bool(expected_sources), "缺少已登记的机场订阅来源。")
    definitions = ([parser._scalar(line.split("=", 1)[0]) for _, line in parser._active_surge_section(lines, "Proxy Group") if "=" in line]
                   if surge else [parser._scalar(line.split(":", 1)[1]) for line in lines if line.startswith("  - name:")])
    require(len(definitions) == len(set(definitions)), "策略组定义必须唯一，不能覆盖同名 provider 子组。")
    require(not ({"AI", "YouTube", "香港券商"} & groups.keys()), "不得残留改名前的 AI、YouTube 或香港券商策略组。")
    require(lines.count(MARKER) == 1, "业务策略组标记必须唯一。")
    # Surge smart 忽略嵌套组；include-other-group 展开节点，不保留子组候选。
    # 私人 Mihomo 的 AI、Crypto 手动选机场；国际券商与支付手动选六地区；Microsoft 在全部配置中手动选择。
    services = tuple(name for name in SERVICES if not (work and name == CLOUD))
    if work:
        require(CLOUD not in groups, "工作白名单不得扩展海外云服务器业务组。")
    for name in services:
        group = groups.get(name)
        manual = name in MANUAL or (name in MANUAL_FIXED_SERVICES and path.name in MANUAL_FIXED_PROFILES)
        expected_type = "select" if manual else "url-test"
        require(group is not None and group.group_type == expected_type, f"{name} 必须是可见的 {expected_type} 组。")
        if group is None:
            continue
        pattern = r'^' + re.escape(name) + r'\s*=' if surge else r'^  - name:\s*[\"\']?' + name + r'[\"\']?\s*$'
        require(sum(bool(re.match(pattern, line)) for line in lines) == 1, f"{name} 组定义必须唯一。")
        if surge:
            require(bool(re.search(r'(?:^|,)\s*hidden=(?:false|0)(?:,|$)', lines[group.line-1], re.I)), f"{name} 必须显式可见。")
        else:
            end = next((i for i in range(group.line, len(lines)) if lines[i].startswith("  - name:") or re.match(r'^[\w-]+:', lines[i])), len(lines))
            block = lines[group.line:end]
            require("    hidden: false" in block, f"{name} 必须显式可见。")
            if not manual:
                require(any(re.match(r'^    url:', s) for s in block), f"{name} 自动测速组必须配置探测地址。")
                expected_interval = "600" if "android" in path.name or "clashmi-ios" in path.name else "300"
                require(any(re.fullmatch(rf'    interval:\s*{expected_interval}', s) for s in block), f"{name} 自动测速组必须配置正确检测周期。")
                require(any('    url: "https://www.google.com/generate_204"' in s for s in block), f"{name} 自动测速组必须使用标准 HTTPS 探测地址。")
            else:
                require(not any(re.match(r'^    (url|interval|tolerance|timeout|lazy|expected-status):', s) for s in block), f"{name} 手动组不得增加周期测速字段。")
        require((bool(group.members) or group.has_external_source) and all(m in groups or m == "DIRECT" for m in group.members), f"{name} 存在空候选或未知组引用。")
        require(bool(default_chain(name, groups)), f"{name} 默认选择链存在环或空组。")
        require(not group.has_external_source and not group.filter_text, f"{name} 自动测速组应复用子组，不得直接混入订阅源。")
        if surge:
            require(not group.included_members, f"{name} 必须显式引用子组，不能用 include-other-group 展平节点。")
            if not manual:
                require('interval=300' in lines[group.line-1], f"{name} 必须配置正确检测周期。")
            else:
                require(not re.search(r',\s*(?:url|interval|tolerance|timeout|lazy|expected-status)=', lines[group.line-1]), f"{name} 手动组不得增加周期测速字段。")
        if name in FIXED:
            approved = baseline.region_filters(FIXED[name], surge)
            # Microsoft 仅父组允许 DIRECT；共享美国子组及其他固定地区业务仍严格锁定地区。
            children = [child for child in group.members if child != "DIRECT"]
            require(group.members.count("DIRECT") == (1 if name == "Microsoft" else 0), f"{name} 的 DIRECT 候选数量不符合约定。")
            require(bool(children) and all(parser._group_has_us_semantics(child, groups, approved) for child in children), f"{name} 代理候选必须满足地区约束。")
            if us_chain and FIXED[name] == 'us':
                target = chain.REGION
                require(children == [target], f"{name} 必须仅引用登记的地区链式落地组，禁止回退到机场落地。")
                continue
            sources = []
            for child in children:
                leaf = groups.get(child)
                require(leaf is not None and leaf.group_type == "url-test", f"{name} 必须按 provider 自动测速选择。")
                require(child.startswith(REGION_LABELS[FIXED[name]] + '-'), f"{name} 子组必须采用地区-provider 命名。")
                if leaf is None:
                    continue
                require(not leaf.members and leaf.has_external_source and not leaf.has_invalid_external_source, f"{name} 子组必须只使用一个有效订阅来源。")
                require(leaf.filter_text in approved, f"{name} 子组必须保留限定地区过滤器。")
                if surge:
                    sources.append(source(leaf))
                    require('include-all-proxies=0' in lines[leaf.line-1], f"{name} 子组不得混入其他订阅节点。")
                    require('include-other-group=' not in lines[leaf.line-1], f"{name} 子组不得混入其他订阅节点。")
                else:
                    require(len(leaf.source_references) == 1, f"{name} 子组只能绑定一个 provider。")
                    require(not any(re.fullmatch(r'      -\s+\d+\s*', line) for line in group_block(leaf)), f"{name} 数字 provider 引用必须加引号，避免 YAML 解码为数字。")
                    require(not any(re.match(r'^    include-all(?:-providers|-proxies)?:', line) for line in group_block(leaf)), f"{name} 子组不得聚合全部机场。")
                    require(any(line.startswith('    exclude-filter:') for line in group_block(leaf)), f"{name} 子组必须排除套餐占位项。")
                    sources.extend(leaf.source_references)
            require(len(sources) == len(expected_sources) and set(sources) == expected_sources, f"{name} 必须逐一覆盖全部 provider，不能重复或遗漏。")
        else:
            candidates = list(REGIONS) + (["DIRECT"] if name == "Apple" else [])
            require(len(group.members) == len(candidates) and set(group.members) == set(candidates), f"{name} 必须完整展示六个地区自动组。")
            if name in {"国际券商", "支付与虚拟卡", CLOUD, PROXY_SERVICES}:
                require(group.members == candidates, f"{name} 候选必须按香港、台湾、日本、韩国、新加坡、美国排序。")

    for name, region in REGIONS.items():
        group = groups.get(name)
        manual_hk = path.name == android.PROFILE and region == 'hk' and any(s.startswith(android.GOOGLE_HK_QUARANTINE + ':') for s in lines)
        expected_region_type = (('select' if surge else 'load-balance') if us_chain and region == 'us'
                                else 'select' if manual_hk
                                else 'url-test')
        require(group is not None and group.group_type == expected_region_type, "地区组类型不符合客户端的手动香港/美国链式约束。")
        if group:
            if us_chain and region == 'us':
                require(group.group_type == ('select' if surge else 'load-balance') and group.members == list(chain.US_EXITS) and not group.has_external_source,
                        "美国地区组必须仅使用登记的单个链式落地出口。")
                continue
            require(group.has_external_source and not group.has_invalid_external_source and group.filter_text in baseline.region_filters(region, surge), "地区自动组必须保留正确地区过滤器和订阅来源。")
            require(all(member in groups or member == "DIRECT" for member in group.members), "地区自动组存在未知嵌套策略组。")
            if not surge:
                require(set(group.source_references) == expected_sources, "地区自动组必须覆盖全部 provider。")
            else:
                imported = [source(groups[n]) for n in group.included_members if n in groups]
                require(set(imported) == expected_sources, "地区自动组必须显式导入全部机场来源并按地区过滤。")
    if "海外AI/中转站" in groups and "Microsoft" in groups:
        require(groups['海外AI/中转站'].members == [m for m in groups['Microsoft'].members if m != "DIRECT"], "AI 与 Microsoft 必须复用同一套美国-provider 子组。")
    require(not any(n.startswith(tuple(s + '-' for s in FIXED)) for n in groups), "不得残留业务-provider 旧命名或重复美国组。")
    # 防止多行替换后重复保留原字段，被 YAML 的最后一个值悄悄覆盖。
    if not surge:
        for group in groups.values():
            keys = [m[1] for s in group_block(group) if (m := re.match(r'^    ([\w-]+):', s))]
            require(len(keys) == len(set(keys)), "Mihomo 策略组不得包含重复字段。")
    require(not any("Google" in name and "稳定" in name for name in groups), "不得恢复独立 Google 下载稳定组。")

    # 检查全部候选边，不能只检查首项，避免手动切换后出现环。
    def acyclic(name, seen):
        if name in seen:
            return False
        group = groups.get(name)
        return group is None or all(acyclic(m, seen | {name}) for m in group.members if m in groups)

    require(all(acyclic(s, set()) for s in services), "业务策略组的候选引用存在循环。")
    for name in ("Google", "国际流媒体｜YouTube·Netflix等", "Twitter", "Telegram", "国际券商", "支付与虚拟卡", CLOUD, PROXY_SERVICES):
        if name not in services:
            continue
        # 普通 Google 默认香港；线路故障不能以改变用户要求的地区作为修复。
        expected_region = "hk"
        expected_target = next(n for n, region in REGIONS.items() if region == expected_region)
        require(default_target(name, groups) == expected_target, f"{name} 默认地区必须为 {expected_region} 自动组。")
    require(default_target("Apple", groups) in set(REGIONS), "Apple 默认必须使用地区自动组。")
    positions = {}
    twitter_fallbacks = []
    for pos, (_, parts) in enumerate(rules):
        if parts[:2] == ["DOMAIN", "raw.githubusercontent.com"]:
            require(len(parts) >= 3 and parts[2] == "🚀 节点选择", "GitHub Raw 自举入口必须跟随节点选择。")
        ident = identifier(parts, surge)
        if ident in {"region/hk/global_media", "proxy/gfw_precise", "proxy/gfw"}:
            twitter_fallbacks.append(pos)
        expected = ROUTES.get(ident)
        if expected:
            positions.setdefault(ident, []).append(pos)
            require(parts[2] == expected, f"{expected} 规则必须接入对应可见业务组。")
    for ident in ROUTES:
        if ((not surge and ident == "region/us/ai_dns_us")
                or (work and ident in {"direct/apple_direct", "proxy/notion", "proxy/gfw_precise", CLOUD_RULE, PROXY_SERVICES_RULE})
                or (not work and ident == WORK_RESIDENTIAL_RULE)):
            continue
        require(len(positions.get(ident, [])) == 1, f"业务入口 {ident} 必须唯一存在。")
    for ident in ("region/multi/international_brokers", "region/multi/payment_services", CLOUD_RULE):
        if positions.get(ident) and positions.get("region/hk/google_hk"):
            require(positions[ident][0] < positions["region/hk/google_hk"][0], f"{ident} 必须早于 Google 广谱入口。")
    if positions.get("proxy/youtube") and positions.get("region/hk/google_hk"):
        require(positions["proxy/youtube"][0] < positions["region/hk/google_hk"][0], "国际流媒体｜YouTube·Netflix等必须早于 Google 广谱入口。")
    if positions.get("proxy/twitter"):
        later = twitter_fallbacks + positions.get("region/hk/google_hk", [])
        require(all(positions["proxy/twitter"][0] < pos for pos in later), "Twitter 必须早于 Google、国际媒体和 GFW 入口。")
    if work:
        require("direct/apple_direct" not in positions, "工作白名单不得引入 Personal 的 Apple 全域放行。")
        require(CLOUD_RULE not in positions, "工作白名单不得扩展海外云服务器入口。")
        require(PROXY_SERVICES_RULE not in positions, "工作白名单只能调用原住宅代理清单。")
    else:
        require(WORK_RESIDENTIAL_RULE not in positions, "日用配置必须统一调用代理服务总入口。")
        domestic = [i for i, (_, p) in enumerate(rules) if p[0] == "RULE-SET" and (p[1] == "direct_cn_services" or p[1].endswith("/direct/cn_services_direct.list"))]
        require(bool(positions.get(CLOUD_RULE)) and bool(domestic) and domestic[0] < positions[CLOUD_RULE][0], "海外云服务器必须保留国内 DNS 精选直连的前置顺序。")
        if positions.get(PROXY_SERVICES_RULE):
            later = positions.get("region/hk/google_hk", []) + positions.get("proxy/general_proxy", []) + positions.get("proxy/gfw_precise", [])
            require(all(positions[PROXY_SERVICES_RULE][0] < pos for pos in later), f"{PROXY_SERVICES} 必须早于 Google、通用代理与 GFW 入口。")
    if not work and not surge:
        # 两份 FlClash 的既有更新拒绝不能被新增 Apple 入口绕过；公开模板沿用已有前置 Apple。
        if path.name in parser.MIHOMO_PROFILES:
            reject = [i for i, (_, p) in enumerate(rules) if p[:2] == ["RULE-SET", "reject_os_update"]]
            require(bool(reject) and bool(positions.get("direct/apple_direct")) and reject[0] < positions["direct/apple_direct"][0], "FlClash 的更新拒绝必须早于 Apple 业务入口。")
    if not surge:
        require(not any(re.match(r"^\s+-\s+(['\"])(['\"]).+\2\1\s*$", line) for line in lines), "Mihomo provider 引用不得嵌套两层 YAML 引号。")
        providers = parser._parse_mihomo_providers(lines)
        require(not ({"hk_securities", "multi_payment_crypto", "hk_brokers", "hk_securities_aggressive", "android_brokers_aggressive"} & providers.keys()), "券商统一入口不得残留旧 provider 注册。")
        require("multi_residential_proxy" not in providers, "日用配置不得单独注册旧住宅代理 provider。")
        require("multi_proxy_services" in providers and providers["multi_proxy_services"][1] == baseline.BASE + "mihomo/classical/" + PROXY_SERVICES_RULE + ".yaml", f"{PROXY_SERVICES} 必须引用配套公开产物。")
        for name, ident in (("proxy_youtube", "proxy/youtube"), ("proxy_twitter", "proxy/twitter"), ("direct_apple", "direct/apple_direct"), ("multi_international_brokers", "region/multi/international_brokers"), ("multi_payment_services", "region/multi/payment_services"), ("multi_overseas_cloud", CLOUD_RULE)):
            require(name in providers and providers[name][1] == baseline.BASE + "mihomo/classical/" + ident + ".yaml", f"{name} 必须引用配套公开产物。")
    retired = ("region/hk/hk_securities", "region/multi/payment_crypto", "region/hk/hk_brokers", "region/hk/hk_securities_aggressive", "region/hk/android_brokers_aggressive")
    require(not any(p[0] == "RULE-SET" and (p[1].removeprefix(baseline.BASE + "surge/rules/").removesuffix(".list") in retired if surge else p[1] in {"hk_securities", "multi_payment_crypto", "hk_brokers", "hk_securities_aggressive", "android_brokers_aggressive"}) for _, p in rules if len(p) >= 3), "券商统一入口不得重复调用旧规则集。")
    return errors
