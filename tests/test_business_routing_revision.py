"""保护业务入口重绑、分组改名和尊嘉唯一归属，避免只改界面名称。"""
from pathlib import Path
import sys
import unittest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_common_routes as common
import check_private_dns_precedence as parser

AI = "海外AI/中转站"
MEDIA = "国际流媒体｜YouTube·Netflix等"
SELECTOR = "🚀 节点选择"
EXPECTED = {
    "region/us/ai_us": AI,
    "region/multi/ai_relay": AI,
    "region/us/microsoft_store_us": "Microsoft",
    "region/multi/payment_services": "支付与虚拟卡",
    "region/multi/proxy_services": "机场｜动态IP·住宅代理",
    "proxy/notion": SELECTOR,
    "proxy/user_priority": SELECTOR,
    "proxy/general_proxy": SELECTOR,
    "proxy/gfw_precise": SELECTOR,
    "proxy/youtube": MEDIA,
    "region/hk/global_media": MEDIA,
}


class BusinessRoutingRevisionTests(unittest.TestCase):
    def test_renamed_sources_are_registered_in_the_proxy_category(self):
        registry = yaml.safe_load((ROOT / "rules/upstream/sources.yaml").read_text("utf-8"))
        # 分类键与完整路径、provider 名称是三种身份，迁移时必须逐一核对。
        rules = registry["sources"]
        self.assertIn("notion.list", rules["proxy"])
        self.assertIn("user_priority.list", rules["proxy"])
        self.assertFalse(any("notion_hk" in name or "hk_user_priority" in name
                             for name in rules["region"]))

    def test_public_templates_bind_each_existing_rule_to_the_requested_group(self):
        for filename in ("surge-public.conf", "mihomo-public.yaml"):
            path = ROOT / "docs/examples" / filename
            lines = path.read_text("utf-8").splitlines()
            if path.suffix == ".conf":
                groups = parser._parse_surge_groups(lines)
                rules = [tuple(parser._scalar(p) for p in line.split(","))
                         for _, line in parser._active_surge_section(lines, "Rule")]
                mapping = {p[1].split("/dist/surge/rules/")[-1].removesuffix(".list"): p[2]
                           for p in rules if p[0] == "RULE-SET"}
            else:
                groups = parser._parse_mihomo_groups(lines)
                providers = parser._parse_mihomo_providers(lines)
                mapping = {providers[p[1]][1].split("/dist/mihomo/classical/")[-1].removesuffix(".yaml"): p[2]
                           for _, p in parser._parse_mihomo_rules(lines) if p[0] == "RULE-SET"}
            with self.subTest(profile=filename):
                self.assertIn(AI, groups)
                self.assertIn(MEDIA, groups)
                self.assertNotIn("AI", groups)
                self.assertNotIn("YouTube", groups)
                for source, target in EXPECTED.items():
                    self.assertEqual(mapping.get(source), target, source)

    def test_representative_domains_use_the_new_routes_for_tcp_and_udp(self):
        lines = (ROOT / "docs/examples/mihomo-public.yaml").read_text("utf-8").splitlines()
        cases = {"chatgpt.com": AI, "openrouter.ai": AI,
                 "stripe.com": "支付与虚拟卡", "webshare.io": "机场｜动态IP·住宅代理",
                 "justmysocks.net": "机场｜动态IP·住宅代理", "api.kuaidaili.com": "机场｜动态IP·住宅代理",
                 "www.thordata.com": "机场｜动态IP·住宅代理",
                 "notion.so": SELECTOR, "godaddy.com": SELECTOR,
                 "github.com": SELECTOR, "raw.githubusercontent.com": SELECTOR, "1password.com": SELECTOR,
                 "apps.microsoft.com": "Microsoft", "zvsthk.com": "国际券商",
                 "youtube.com": MEDIA, "netflix.com": MEDIA,
                 "spotify.com": MEDIA, "x.com": "Twitter",
                 "gemini.google.com": AI, "api.deepseek.com": "DIRECT",
                 "play.googleapis.com": "Google"}
        for domain, expected in cases.items():
            for network in ("tcp", "udp"):
                with self.subTest(domain=domain, network=network):
                    self.assertEqual(common.route(lines, domain, "browser", network)[0], expected)
        self.assertNotEqual(common.route(lines, "unlisted.cordcloud.biz", "browser")[0], "机场｜动态IP·住宅代理")

    def test_zun_jia_is_maintained_only_in_the_unified_broker_source(self):
        files = [p for category in ("direct", "proxy", "region", "reject")
                 for p in (ROOT / "rules" / category).rglob("*.list")]
        hits = {p.relative_to(ROOT).as_posix() for p in files
                if any("zvsthk" in line for line in p.read_text("utf-8").splitlines()
                       if line and not line.startswith("#"))}
        self.assertEqual(hits, {"rules/region/hk/hk_securities.list"})


if __name__ == "__main__":
    unittest.main()
