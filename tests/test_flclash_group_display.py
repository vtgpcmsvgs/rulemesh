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

    def test_removed_summary_groups_are_merged_without_dangling_references(self):
        before = load_yaml(self.fixture())
        after = load_yaml(display.transform(self.fixture()))
        removed = {'♻️ 自动选择', '👋 手动切换'}
        groups = {g['name']: g for g in after['proxy-groups']}
        self.assertFalse(removed.intersection(groups))
        selector = groups['🚀 节点选择']
        manual = next(g for g in before['proxy-groups'] if g['name'] == '👋 手动切换')
        self.assertEqual(selector['use'], manual['use'])
        self.assertEqual(selector['exclude-filter'], manual['exclude-filter'])
        self.assertEqual(set(selector['proxies']), set(REGIONS))
        self.assertEqual(selector['proxies'][0], '🇭🇰 香港-自动选择')
        for group in groups.values():
            self.assertFalse(removed.intersection(group.get('proxies', [])))
        for provider in after['rule-providers'].values():
            if provider.get('type') == 'http':
                self.assertEqual(provider['proxy'], '🚀 节点选择')
        for rule in after['rules']:
            self.assertFalse(removed.intersection(rule.split(',')))

    def test_regional_candidates_preserve_dns_subscription_content_and_business_groups(self):
        original = load_yaml(self.fixture())
        updated = load_yaml(display.transform(self.fixture()))
        self.assertEqual(display.validate(updated), [])
        expected = load_yaml(display.retarget_references(self.fixture()))
        self.assertEqual({k: v for k, v in expected.items() if k != 'proxy-groups'},
                         {k: v for k, v in updated.items() if k != 'proxy-groups'})
        self.assertEqual(original['dns'], updated['dns'])
        self.assertEqual(original['proxy-providers'], updated['proxy-providers'])
        before = {g['name']: g for g in original['proxy-groups']}
        after = {g['name']: g for g in updated['proxy-groups']}
        self.assertEqual(after.keys() - before.keys(),
                         {display.GLOBAL, *(g['name'] for g in display.inspection_groups(original))})
        self.assertEqual(before.keys() - after.keys(), display.REMOVED)
        for name in before.keys() - display.REMOVED - {display.SELECTOR}:
            self.assertEqual({k: v for k, v in before[name].items() if k not in ('icon', 'hidden')},
                             {k: v for k, v in after[name].items() if k not in ('icon', 'hidden')})

    def test_repeated_update_is_identical(self):
        once = display.transform(self.fixture())
        self.assertEqual(display.transform(once), once)
        self.assertEqual(once.splitlines().count(display.MARKER), 1)
        self.assertEqual(load_yaml(once)['proxy-groups'][0]['name'], display.GLOBAL)
        from check_service_groups import MARKER as business_marker
        self.assertEqual(once.splitlines().count(business_marker), 1)

    def test_global_contains_only_existing_regional_provider_groups(self):
        document = load_yaml(display.transform(self.fixture()))
        by_name = {g['name']: g for g in document['proxy-groups']}
        group = by_name[display.GLOBAL]
        self.assertEqual(group['type'], 'select')
        self.assertIs(group['hidden'], True)
        self.assertEqual(len(group['proxies']), 3 * len(document['proxy-providers']))
        for name in group['proxies']:
            child = by_name[name]
            self.assertEqual(child['type'], 'url-test')
            self.assertIs(child['hidden'], True)
            self.assertEqual(len(child['use']), 1)
            self.assertIn(child['use'][0], document['proxy-providers'])
        for unwanted in ('Google', '国际流媒体｜YouTube·Netflix等', display.AUTO, *REGIONS,
                         '🚀 节点选择', '👋 手动切换', display.INSPECT,
                         'DIRECT', 'REJECT', display.GLOBAL, 'raw-node'):
            broken = copy.deepcopy(document)
            next(g for g in broken['proxy-groups'] if g['name'] == display.GLOBAL)['proxies'].append(unwanted)
            self.assertTrue(any('GLOBAL' in e for e in display.validate(broken)), unwanted)
        for key, value in (('type', 'url-test'), ('hidden', False), ('use', ['provider_a']),
                           ('include-all', True), ('include-all-providers', True),
                           ('include-all-proxies', True), ('interval', 300), ('proxies', [])):
            broken = copy.deepcopy(document)
            next(g for g in broken['proxy-groups'] if g['name'] == display.GLOBAL)[key] = value
            self.assertTrue(any('GLOBAL' in e for e in display.validate(broken)), key)

    def test_global_rebuilds_stale_candidates_and_cannot_enter_rule_routing(self):
        text = display.transform(self.fixture())
        stale = text.replace('  - name: "GLOBAL"\n', '  - name: "GLOBAL"\n    use: [stale_provider]\n', 1)
        self.assertEqual(display.transform(stale), text)
        document = load_yaml(text)
        document['rules'].append('DOMAIN,example.com,GLOBAL')
        self.assertTrue(any('不能接入规则' in e for e in display.validate(document)))
        document['rules'].pop()
        next(g for g in document['proxy-groups'] if g['name'] == '海外AI/中转站')['proxies'].append(display.GLOBAL)
        self.assertTrue(any('不能接入规则' in e for e in display.validate(document)))

    def test_global_uses_actual_names_and_rejects_ambiguous_or_missing_sources(self):
        document = load_yaml(display.transform(self.fixture()))
        child = next(g for g in document['proxy-groups'] if g['name'].startswith('美国-'))
        old_name = child['name']
        child['name'] = '美国-alias'
        self.assertIn('美国-alias', display.global_group(document)['proxies'])
        self.assertNotIn(old_name, display.global_group(document)['proxies'])
        duplicate = copy.deepcopy(child)
        duplicate['name'] = '美国-duplicate'
        document['proxy-groups'].append(duplicate)
        with self.assertRaises(AssertionError):
            display.global_group(document)
        document['proxy-groups'].pop()
        document['proxy-groups'].remove(child)
        with self.assertRaises(AssertionError):
            display.global_group(document)

    def test_inspection_groups_are_isolated_and_provider_changes_rebuild_children(self):
        document = load_yaml(display.transform(self.fixture()))
        expected = display.inspection_groups(document)
        self.assertEqual(len(expected), len(document['proxy-providers']) + 1)
        parent = next(g for g in document['proxy-groups'] if g['name'] == display.INSPECT)
        self.assertIs(parent['hidden'], False)
        child = next(g for g in document['proxy-groups'] if g['name'].startswith(display.INSPECT_PREFIX))
        for key, value in (('type', 'url-test'), ('hidden', False), ('use', ['unknown']), ('interval', 300), ('exclude-filter', '')):
            broken = copy.deepcopy(document)
            next(g for g in broken['proxy-groups'] if g['name'] == child['name'])[key] = value
            self.assertTrue(display.validate(broken), key)
        broken = copy.deepcopy(document)
        broken['rules'].append('DOMAIN,example.com,' + display.INSPECT)
        self.assertTrue(any('业务规则' in e for e in display.validate(broken)))
        broken = copy.deepcopy(document)
        next(g for g in broken['proxy-groups'] if g['name'] == '海外AI/中转站')['proxies'].append(display.INSPECT)
        self.assertTrue(any('业务候选' in e for e in display.validate(broken)))
        removed = next(iter(document['proxy-providers']))
        # 源文本的 provider 名变化应补齐新组并移除旧管理组，业务不参与重建。
        text = display.transform(self.fixture())
        changed = text.replace(removed, removed + '_new')
        updated = load_yaml(display.transform(changed))
        names = {g['name'] for g in updated['proxy-groups']}
        self.assertNotIn(display.INSPECT_PREFIX + removed, names)
        self.assertIn(display.INSPECT_PREFIX + removed + '_new', names)

    def test_private_line_endings_preserve_unchanged_lines(self):
        original = self.fixture().replace('\n', '\r\n')
        updated = display.preserve_lines(original, display.transform(original))
        before, after = original.split('proxy-groups:', 1)[0], updated.split('proxy-groups:', 1)[0]
        self.assertEqual(before, after)
        self.assertEqual(display.preserve_lines(updated, display.transform(updated)), updated)

    def test_display_marker_cannot_displace_performance_baseline_header(self):
        import check_performance_baseline as baseline
        text = '# 既有说明一\n# 既有说明二\n' + self.fixture()
        self.assertTrue(baseline.applies(text.splitlines()))
        updated = display.transform(text)
        self.assertTrue(baseline.applies(updated.splitlines()))
        self.assertEqual(updated.splitlines()[:3], text.splitlines()[:3])
        self.assertIn('proxy-groups:\n' + display.MARKER + '\n' + display.COMPACT_MARKER + '\n', updated)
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

    def test_selector_rejects_missing_regions_sources_and_cycles(self):
        original = load_yaml(display.transform(self.fixture()))
        for mutation in ('use', 'include-all', 'include-all-providers', 'include-all-proxies', 'filter', 'exclude-filter', 'missing', 'cycle', 'interval'):
            document = copy.deepcopy(original)
            selector = next(g for g in document['proxy-groups'] if g['name'] == display.SELECTOR)
            if mutation == 'missing':
                selector['proxies'].pop()
            elif mutation == 'cycle':
                selector['proxies'][0] = display.SELECTOR
            elif mutation == 'use':
                selector['use'].pop()
            elif mutation == 'exclude-filter':
                selector['exclude-filter'] = ''
            else:
                selector[mutation] = True
            self.assertTrue(any('节点选择' in e for e in display.validate(document)), mutation)

    def test_removed_groups_and_references_cannot_be_restored(self):
        original = load_yaml(display.transform(self.fixture()))
        for name in display.REMOVED:
            for location in ('definition', 'candidate', 'rule', 'download'):
                document = copy.deepcopy(original)
                if location == 'definition':
                    document['proxy-groups'].append({'name': name, 'type': 'select', 'proxies': list(REGIONS), 'icon': display.icon(name)})
                elif location == 'candidate':
                    document['proxy-groups'][1]['proxies'].append(name)
                elif location == 'rule':
                    document['rules'].append('DOMAIN,example.com,' + name)
                else:
                    next(iter(document['rule-providers'].values()))['proxy'] = name
                self.assertTrue(any('删除' in e for e in display.validate(document)), (name, location))

    def test_retargeting_preserves_no_resolve_and_rejects_partial_names(self):
        text = ('rules:\n  - RULE-SET,fixture,♻️ 自动选择,no-resolve\n'
                '  - RULE-SET,quoted,"♻️ 自动选择"\n'
                '  - DOMAIN,example.com,🇭🇰 香港-自动选择\n')
        updated = display.retarget_references(text)
        self.assertIn('fixture,🚀 节点选择,no-resolve', updated)
        self.assertIn('quoted,🚀 节点选择', updated)
        self.assertIn('example.com,🇭🇰 香港-自动选择', updated)

    def test_inline_icon_is_required_and_check_applies_to_derived_ios(self):
        text = display.transform(self.fixture())
        for name in (*display.PROFILES, display.DERIVED):
            self.assertEqual(display.check(Path(name), text.splitlines()), [])
            broken = text.replace('    icon:', '    missing-icon:', 1)
            self.assertTrue(any('内嵌图标' in e for e in display.check(Path(name), broken.splitlines())))
        self.assertEqual(display.check(Path('surge-public.conf'), text.splitlines()), [])

    def test_desktop_upstream_uses_selector_with_regional_display(self):
        import check_desktop_upstream as upstream
        document = load_yaml(display.transform(self.fixture()))
        document.update({'socks-port': 7898, 'allow-lan': False})
        document['rules'].insert(0, 'IN-PORT,7898,' + upstream.SELECTOR)
        upstream.validate_upstream(document)
        self.assertEqual(display.validate(document), [])
        document['rules'][0] = 'IN-PORT,7898,' + display.AUTO
        with self.assertRaises(ValueError):
            upstream.validate_upstream(document)
