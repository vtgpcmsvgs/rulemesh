"""支付与国际券商须独立选地区，并保留香港覆盖和国内 DNS 边界。"""
from pathlib import Path
import re
import sys
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_rules
import check_common_routes as common
import check_performance_baseline as baseline
import check_private_dns_precedence as parser
import check_service_groups as service

PAYMENTS = ("stripe.com", "stripe.network", "stripecdn.com", "stripefeedback.com",
            "79card.com", "youcardx.com", "coinepay.net", "longfungx.com", "speedreachvcc.com", "zovocard.com", "orbitcard.cc")
BROKERS = ("schwab.com", "fidelity.com", "interactivebrokers.com", "ibkr.com", "etrade.com", "robinhood.com",
           "sbisec.co.jp", "rakuten-sec.co.jp", "monex.co.jp", "matsui.co.jp", "nomura.co.jp",
           "securities.miraeasset.com", "samsungpop.com", "truefriend.com", "kiwoom.com", "nhsec.com")


class PaymentBrokerTests(unittest.TestCase):
    def test_roots_and_subdomains_reach_the_business_group_for_both_protocols(self):
        lines = (ROOT / "docs/examples/mihomo-public.yaml").read_text("utf-8").splitlines()
        for domains, target in ((PAYMENTS + ("coinbase.com",), "支付与虚拟卡"),
                                (BROKERS + ("futuhk.com", "zvsthk.com"), "国际券商")):
            for domain in domains:
                for hostname in (domain, "api." + domain):
                    for protocol in ("tcp", "udp"):
                        with self.subTest(hostname=hostname, protocol=protocol):
                            self.assertEqual(common.route(lines, hostname, "browser", protocol)[0], target)

    def test_hong_kong_compiled_coverage_is_preserved_without_broad_finance(self):
        old = build_rules.build_source(ROOT / "rules/region/hk/hk_securities.list").outputs["surge_rules"]
        new = build_rules.build_source(ROOT / "rules/region/multi/international_brokers.list").outputs["surge_rules"]
        self.assertTrue(set(old).issubset(new))
        self.assertEqual(set(new) - set(old), {"DOMAIN-SUFFIX," + domain for domain in BROKERS})
        for domain in ("miraeasset.com", "insurance.miraeasset.com", "godaddy.com", "paypal.com",
                       "example-schwab.com", "schwab.com.example.org", "amazonaws.com"):
            self.assertFalse(any(common.matches(rule, domain, "browser") for rule in new), domain)

    def test_payment_domains_are_suffixes_without_keywords_or_lookalike_matches(self):
        rules = build_rules.build_source(ROOT / "rules/region/multi/payment_services.list").outputs["surge_rules"]
        for domain in PAYMENTS:
            self.assertIn("DOMAIN-SUFFIX," + domain, rules)
            for negative in (domain + ".example.org", "fake-" + domain):
                self.assertFalse(any(common.matches(rule, negative, "browser") for rule in rules), negative)
        self.assertFalse(any(common.matches(rule, "hcaptcha.com", "browser") for rule in rules))
        self.assertTrue(all(rule.startswith("DOMAIN-SUFFIX,") for rule in rules))

    def test_sources_and_merge_registry_match_the_new_entrypoints(self):
        sources = yaml.safe_load((ROOT / "rules/upstream/sources.yaml").read_text("utf-8"))["sources"]["region"]
        merge = yaml.safe_load((ROOT / "rules/upstream/merge.yaml").read_text("utf-8"))["merge_plan"]
        targets = [entry["target"] for entry in merge]
        for name in ("payment_services", "international_brokers"):
            self.assertIn(f"multi/{name}.list", sources)
            self.assertEqual(targets.count(f"rules/region/multi/{name}.list"), 1)
        self.assertNotIn("multi/payment_crypto.list", sources)
        self.assertFalse((ROOT / "rules/region/multi/payment_crypto.list").exists())

    def test_six_regions_are_ordered_manual_and_default_hong_kong_on_both_clients(self):
        for filename in ("surge-public.conf", "mihomo-public.yaml"):
            path = ROOT / "docs/examples" / filename
            text = path.read_text("utf-8")
            lines = text.splitlines()
            surge = path.suffix == ".conf"
            groups = parser._parse_surge_groups(lines) if surge else parser._parse_mihomo_groups(lines)
            self.assertEqual(baseline.check(path, lines), [])
            self.assertNotIn("香港券商", groups)
            for name in ("支付与虚拟卡", "国际券商"):
                self.assertEqual(groups[name].group_type, "select")
                self.assertEqual(groups[name].members, list(service.REGIONS))
                if surge:
                    old = lines[groups[name].line - 1]
                    changed = text.replace(old, old.replace('"🇭🇰 香港-自动选择", ', ''))
                else:
                    pattern = rf'^  - name: "{name}"\n.*?(?=^  - name:)'
                    block = re.search(pattern, text, re.M | re.S)[0]
                    changed = text.replace(block, block.replace('      - "🇭🇰 香港-自动选择"\n', ''))
                self.assertNotEqual(changed, text)
                self.assertTrue(any(name in message for message in baseline.check(path, changed.splitlines())))
                # 两个非首项交换仍应失败，避免仅默认香港的检查掩盖菜单顺序。
                separator = '", "' if surge else '"\n      - "'
                old_order = '🇨🇳 台湾-自动选择' + separator + '🇯🇵 日本-自动选择'
                new_order = '🇯🇵 日本-自动选择' + separator + '🇨🇳 台湾-自动选择'
                block = lines[groups[name].line - 1] if surge else re.search(pattern, text, re.M | re.S)[0]
                swapped = text.replace(block, block.replace(old_order, new_order))
                self.assertNotEqual(swapped, text)
                self.assertTrue(any(name + " 候选必须按" in message for message in baseline.check(path, swapped.splitlines())))

    def test_new_services_keep_domestic_dns_and_hong_kong_leaves_are_on_demand(self):
        path = ROOT / "docs/examples/mihomo-public.yaml"
        text = path.read_text("utf-8")
        document = yaml.safe_load(text)
        self.assertEqual(tuple(document["dns"]["nameserver"]), baseline.DOMESTIC)
        ai = build_rules.build_source(ROOT / "rules/region/us/ai_us.list").outputs["surge_rules"]
        for domain in PAYMENTS + BROKERS:
            self.assertFalse(any(common.matches(rule, domain, "browser") for rule in ai), domain)
        self.assertFalse(any("payment" in key or "broker" in key for key in document["dns"]["nameserver-policy"]))
        for group in document["proxy-groups"]:
            if group["name"].startswith("香港-provider_"):
                self.assertIs(group["lazy"], True)
        block = re.search(r'^  - name: "香港-provider_a"\n.*?(?=^  - name:)', text, re.M | re.S)[0]
        changed = text.replace(block, block.replace("    lazy: true", "    lazy: false"))
        self.assertTrue(any("备用地区组按需检测" in message for message in baseline.check(path, changed.splitlines())))


if __name__ == "__main__":
    unittest.main()
