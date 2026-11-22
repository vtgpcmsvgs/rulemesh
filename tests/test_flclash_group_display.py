"""地区层级与隐藏状态属于 UI 约束，不能仅验证机场覆盖和路由正确。"""
import copy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import flclash_group_display as display
from check_private_subscriptions import load_yaml
from check_service_groups import REGIONS


class FlClashDisplayTests(unittest.TestCase):
    def fixture(self):
        return (ROOT / 'docs/examples/mihomo-public.yaml').read_text('utf-8')

    def test_regional_candidates_preserve_dns_rules_providers_and_names(self):
        original = load_yaml(self.fixture())
        updated = load_yaml(display.transform(self.fixture()))
        self.assertEqual(display.validate(updated), [])
        self.assertEqual({k: v for k, v in original.items() if k != 'proxy-groups'},
                         {k: v for k, v in updated.items() if k != 'proxy-groups'})
        before = {g['name']: g for g in original['proxy-groups']}
        after = {g['name']: g for g in updated['proxy-groups']}
        self.assertEqual(before.keys(), after.keys())
        self.assertEqual(after[display.AUTO]['proxies'], list(REGIONS))
        for name in before.keys() - {display.AUTO}:
            self.assertEqual({k: v for k, v in before[name].items() if k not in ('icon', 'hidden')},
                             {k: v for k, v in after[name].items() if k not in ('icon', 'hidden')})

    def test_repeated_update_is_identical(self):
        once = display.transform(self.fixture())
        self.assertEqual(display.transform(once), once)
        self.assertEqual(once.splitlines().count(display.MARKER), 1)

    def test_display_marker_cannot_displace_performance_baseline_header(self):
        import check_performance_baseline as baseline
        text = '# 既有说明一\n# 既有说明二\n' + self.fixture()
        self.assertTrue(baseline.applies(text.splitlines()))
        updated = display.transform(text)
        self.assertTrue(baseline.applies(updated.splitlines()))
        self.assertEqual(updated.splitlines()[:3], text.splitlines()[:3])
        self.assertIn('proxy-groups:\n' + display.MARKER + '\n', updated)
        self.assertEqual(display.transform(display.MARKER + '\n' + text), updated)

    def test_airport_children_cannot_become_top_level_cards(self):
        document = load_yaml(display.transform(self.fixture()))
        children = [g for g in document['proxy-groups'] if g['name'].startswith(('美国-', '台湾-', '香港-'))]
        self.assertTrue(children)
        for child in children:
            self.assertIs(child['hidden'], True)
            child['hidden'] = False
            self.assertTrue(any('必须隐藏' in e for e in display.validate(document)))
            child['hidden'] = True

    def test_external_nodes_missing_regions_and_cycles_cannot_enter_auto(self):
        original = load_yaml(display.transform(self.fixture()))
        for mutation in ('use', 'include-all', 'include-all-providers', 'include-all-proxies', 'filter', 'exclude-filter', 'missing', 'cycle'):
            document = copy.deepcopy(original)
            auto = next(g for g in document['proxy-groups'] if g['name'] == display.AUTO)
            if mutation == 'missing':
                auto['proxies'].pop()
            elif mutation == 'cycle':
                auto['proxies'][0] = display.AUTO
            else:
                auto[mutation] = True
            self.assertTrue(any('仅引用六地区' in e for e in display.validate(document)), mutation)

    def test_inline_icon_is_required_and_check_applies_to_derived_ios(self):
        text = display.transform(self.fixture())
        for name in (*display.PROFILES, display.DERIVED):
            self.assertEqual(display.check(Path(name), text.splitlines()), [])
            broken = text.replace('    icon:', '    missing-icon:', 1)
            self.assertTrue(any('内嵌图标' in e for e in display.check(Path(name), broken.splitlines())))
        self.assertEqual(display.check(Path('surge-public.conf'), text.splitlines()), [])

    def test_desktop_upstream_accepts_regions_and_rejects_impure_children(self):
        import check_desktop_upstream as upstream
        document = load_yaml(display.transform(self.fixture()))
        document.update({'socks-port': 7898, 'allow-lan': False})
        document['rules'].insert(0, 'IN-PORT,7898,' + display.AUTO)
        upstream.validate_upstream(document)
        for change in ({'proxies': ['DIRECT']}, {'type': 'select'}, {'use': ['missing']},
                       {'include-all': True}, {'filter': ''}):
            broken = copy.deepcopy(document)
            next(g for g in broken['proxy-groups'] if g['name'] == next(iter(REGIONS))).update(change)
            with self.assertRaises(ValueError):
                upstream.validate_upstream(broken)
