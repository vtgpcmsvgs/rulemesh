from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_rules
from sync_performance_rules import protective_rules


def matcher(rules):
    exact = {r.split(',')[1] for r in rules if r.startswith('DOMAIN,')}
    suffix = {r.split(',')[1] for r in rules if r.startswith('DOMAIN-SUFFIX,')}
    return lambda d: d in exact or any('.'.join(d.split('.')[i:]) in suffix for i in range(len(d.split('.'))))


class LightRulesTests(unittest.TestCase):
    def test_overlap_in_both_directions_and_boundary(self):
        direct = ['DOMAIN-SUFFIX,cn', 'DOMAIN-SUFFIX,cdn.example.org', 'DOMAIN,exact.example.net', 'DOMAIN-SUFFIX,notexample.org', 'GEOIP,CN,no-resolve']
        proxy = ['DOMAIN-SUFFIX,example.cn', 'DOMAIN-SUFFIX,example.org', 'DOMAIN,exact.example.net']
        self.assertEqual(protective_rules(direct, proxy), [direct[i] for i in (0, 1, 2, 4)])

    def test_unknown_proxy_semantics_fail_closed(self):
        for rule in ['DOMAIN-KEYWORD,example', 'IP-CIDR,1.1.1.1/32', 'DOMAIN-WILDCARD,*.example.com']:
            with self.assertRaises(ValueError):
                protective_rules(['DOMAIN-SUFFIX,cn'], [rule])

    def test_real_domain_tail_equivalence_and_ip_preservation(self):
        direct = build_rules.build_source(ROOT / 'rules/direct/cn_direct.list').outputs['surge_rules']
        proxy = build_rules.build_source(ROOT / 'rules/proxy/gfw_precise.list').outputs['surge_rules']
        light = protective_rules(direct, proxy)
        self.assertEqual([r for r in direct if not r.startswith('DOMAIN')], [r for r in light if not r.startswith('DOMAIN')])
        self.assertLess(len(light), len(direct) / 5)
        full_match, light_match, proxy_match = matcher(direct), matcher(light), matcher(proxy)
        for row in direct + proxy:
            if not row.startswith(('DOMAIN,', 'DOMAIN-SUFFIX,')):
                continue
            domain = row.split(',')[1]
            for sample in (domain, 'test.' + domain):
                old = 'DIRECT' if full_match(sample) or not proxy_match(sample) else 'PROXY'
                new = 'DIRECT' if light_match(sample) or not proxy_match(sample) else 'PROXY'
                self.assertEqual(old, new)

    def test_precise_proxy_does_not_restore_tld_catchalls(self):
        outputs = build_rules.build_source(ROOT / 'rules/proxy/gfw_precise.list').outputs
        for target, proxy in outputs.items():
            with self.subTest(target=target):
                self.assertEqual([r for r in proxy if '.' not in r.split(',')[1]], [])
                self.assertIn('DOMAIN-SUFFIX,decodo.com', proxy)

    def test_only_precise_gfw_filters_single_labels_from_shared_snapshot(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            snapshot = root / 'upstream/loyalsoldier/gfw.txt'
            snapshot.parent.mkdir(parents=True)
            raw = '.gle\n+.goog\nDOMAIN-SUFFIX,google\nnewtld\n.example.google\nwelib.gl\n'
            snapshot.write_bytes(raw.encode())
            (root / 'proxy').mkdir()
            with patch.object(build_rules, 'RULES_ROOT', root):
                for name in ('gfw_precise', 'gfw'):
                    source = root / f'proxy/{name}.list'
                    source.write_text('INCLUDE,upstream/loyalsoldier/gfw.txt\n', encoding='utf-8')
                    expected = ['DOMAIN-SUFFIX,example.google', 'DOMAIN,welib.gl']
                    if name == 'gfw':
                        expected[:0] = ['DOMAIN-SUFFIX,gle', 'DOMAIN-SUFFIX,goog',
                                        'DOMAIN-SUFFIX,google', 'DOMAIN,newtld']
                    outputs = build_rules.build_source(source).outputs
                    self.assertEqual(outputs['surge_rules'], expected)
                    self.assertEqual(outputs['mihomo_classical'], expected)
            self.assertEqual(snapshot.read_bytes(), raw.encode())

    def test_published_precise_rules_match_current_snapshot_on_both_clients(self):
        import yaml
        outputs = build_rules.build_source(ROOT / 'rules/proxy/gfw_precise.list').outputs
        surge = (ROOT / 'dist/surge/rules/proxy/gfw_precise.list').read_text('utf-8')
        mihomo = (ROOT / 'dist/mihomo/classical/proxy/gfw_precise.yaml').read_text('utf-8')
        self.assertEqual([s for s in surge.splitlines() if s and not s.startswith('#')], outputs['surge_rules'])
        self.assertEqual(yaml.safe_load(mihomo)['payload'], outputs['mihomo_classical'])
