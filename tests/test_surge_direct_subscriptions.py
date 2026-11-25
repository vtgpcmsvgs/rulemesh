"""直属订阅保护：原生格式、全机场复用、DNS、凭据脱敏及写入前完整预检。"""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import surge_direct_subscriptions as direct
import check_private_dns_precedence as dns


def fixture():
    lines = ['# RuleMesh 性能基线：2026-09-09', '[General]',
             'dns-server = 223.5.5.5, 119.29.29.29',
             'encrypted-dns-server = ' + direct.DOMESTIC,
             'use-local-host-item-for-proxy = false', '[Host]',
             'DOMAIN-SET:https://private.invalid/share/file/proxy-node-domains = server:https://dns.alidns.com/dns-query',
             '[Proxy Group]']
    for name in direct.AGGREGATES:
        lines.append(name + ' = url-test, policy-path=https://private.invalid/download/collection/all, update-interval=0, include-all-proxies=0, policy-regex-filter=HK')
    for i in range(7):
        lines.append(f'✈️ airport{i} = select, policy-path=https://private.invalid/download/airport{i}, include-all-proxies=0, policy-regex-filter=filter, hidden=0')
        for region in ('美国', '台湾', '香港'):
            lines.append(f'{region}-airport{i} = url-test, policy-path=https://private.invalid/download/airport{i}, include-all-proxies=0, policy-regex-filter=filter')
    lines += ['[Rule]', '# 此注释引用 [Host]，不能成为节锚点', 'FINAL,REJECT']
    return '\n'.join(lines) + '\n'


def sources():
    return {f'airport{i}': f'https://airport{i}.invalid/native?token=fixture-secret-{i}' for i in range(7)}


class SurgeDirectTests(unittest.TestCase):
    def test_migration_preserves_groups_rules_and_only_reuses_airports_for_aggregates(self):
        before = fixture()
        after = direct.render(before, sources())
        self.assertEqual(direct.check(Path(direct.PROFILES[0]), after.splitlines()), [])
        self.assertEqual(set(direct.definitions(before.splitlines())), set(direct.definitions(after.splitlines())))
        self.assertEqual(after.split('[Rule]\n')[1], before.split('[Rule]\n')[1])
        self.assertNotIn('proxy-node-domains', after)
        self.assertNotIn('/download/', after)
        self.assertEqual(direct.render(after, sources()), after)

    def test_baseline_header_and_untouched_crlf_lines_are_preserved(self):
        text = fixture().replace('\n', '\r\n')
        after = direct.render(text, sources())
        self.assertTrue(after.startswith('# RuleMesh 性能基线：2026-09-09\r\n' + direct.MARKER + '\n'))
        self.assertIn('dns-server = 223.5.5.5, 119.29.29.29\r\n', after)
        self.assertIn('FINAL,REJECT\r\n', after)

    def test_aggregate_missing_airport_legacy_dependency_or_dns_change_is_rejected(self):
        after = direct.render(fixture(), sources())
        mutations = [after.replace('✈️ airport6"', '✈️ airport0"', 1),
                     after.replace('encrypted-dns-server = ' + direct.DOMESTIC, 'encrypted-dns-server = https://dns.google/dns-query'),
                     after + '\n[Script]\nx = http-response, script-path=https://sub.store/script.js\n',
                     after.replace('https://airport0.invalid/native', 'https://unexpected.invalid/native', 1)]
        for text in mutations:
            self.assertTrue(direct.check(Path(direct.PROFILES[0]), text.splitlines()))

    def test_region_child_cannot_be_silently_reassigned_to_another_airport(self):
        after = direct.render(fixture(), sources())
        needle = '台湾-airport0 = url-test, policy-path=' + sources()['airport0']
        self.assertEqual(after.count(needle), 1)
        bad = after.replace(needle, needle.replace(sources()['airport0'], sources()['airport1']))
        self.assertTrue(direct.check(Path(direct.PROFILES[0]), bad.splitlines()))

    def test_native_fragment_and_full_profile_ignore_foreign_rules_and_metadata(self):
        body = '剩余流量 = ss, fake.invalid, 443\nUS = trojan, node.invalid, 443, password=fixture-secret\n'
        for text in (body, '[General]\nloglevel = debug\n[Proxy]\n' + body + '[Rule]\nFINAL,DIRECT\n'):
            nodes = direct.parse_nodes(text)
            self.assertEqual(len(nodes), 1)
            self.assertEqual(nodes[0].server, 'node.invalid')
            self.assertNotIn('fixture-secret', repr(nodes))

    def test_native_builtin_alias_and_loopback_notice_are_filtered_without_losing_real_nodes(self):
        body = ('直接访问 = DIRECT\n客户端提示 = ss, 0.0.0.0, 80\n'
                'US = trojan, node.invalid, 443, password=fixture-secret\n')
        nodes, excluded = direct.inspect_nodes(body)
        self.assertEqual(len(nodes), 1)
        self.assertEqual(excluded, {'直接访问', '客户端提示'})
        metadata = direct.metadata_filter(excluded)
        self.assertTrue(direct.is_metadata_filter(metadata))
        import re
        self.assertTrue(re.fullmatch(metadata, 'US'))
        self.assertFalse(re.fullmatch(metadata, '直接访问'))
        self.assertFalse(direct.is_metadata_filter('^(?=.*US)' + metadata[1:]))

    def test_yaml_html_uri_lists_unsupported_protocols_duplicate_names_and_sections_fail(self):
        cases = ['proxies:\n  - name: fixture\n    type: ss\n', '<html>not a subscription</html>',
                 'c3M6Ly9maXh0dXJl', 'node = external, exec=/unsafe, local-port=1080',
                 '[Proxy]\na = ss, node.invalid, 443\n[Proxy]\nb = ss, node.invalid, 443',
                 'a = ss, node.invalid, 443\na = ss, other.invalid, 443',
                 'a = trojan, node.invalid, 0', '剩余流量 = ss, fake.invalid, 443']
        for body in cases:
            with self.assertRaises(direct.DirectError):
                direct.parse_nodes(body)

    def test_direct_dns_is_rejected_when_node_server_matches_overseas_host_exception(self):
        safe = direct.parse_nodes('US = trojan, node.invalid, 443, password=fixture-secret')
        unsafe = direct.parse_nodes('US = trojan, api.openai.com, 443, password=fixture-secret')
        self.assertTrue(direct.bootstrap_safe(safe))
        self.assertFalse(direct.bootstrap_safe(unsafe))

    def test_cross_airport_name_conflicts_and_exhausted_quota_are_not_silently_accepted(self):
        def fetch(providers, deadline):
            return [{'name': p.name, 'status': 200, 'body': f'US = trojan, {p.name}.invalid, 443, password=fixture-secret',
                     'userinfo': 'upload=1;download=9;total=10;expire=0'} for p in providers]
        result = direct.probe({'a': 'https://a.invalid/sub', 'b': 'https://b.invalid/sub'}, fetch)
        self.assertFalse(any(row['passed'] for row in result))
        self.assertTrue(any('冲突节点名' in error for row in result for error in row['errors']))
        self.assertNotIn('fixture-secret', json.dumps(result))
        self.assertNotIn('a.invalid', json.dumps(result))

    def test_transport_failure_is_retried_only_once_with_the_original_deadline(self):
        calls = []
        def fetch(providers, deadline):
            calls.append(deadline)
            return [{'name': p.name, 'status': 200 if len(calls) == 2 else None,
                     'error': len(calls) == 1,
                     'body': 'US = trojan, node.invalid, 443, password=fixture-secret'} for p in providers]
        result = direct.probe({'a': 'https://a.invalid/sub'}, fetch)
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0], calls[1])
        self.assertTrue(result[0]['passed'])

    def test_included_airport_sources_are_resolved_but_cycles_and_unknown_sources_fail(self):
        lines = ['[Proxy Group]', 'airport = select, policy-path=https://airport.invalid/sub',
                 'region = url-test, include-other-group="airport", policy-regex-filter=US']
        groups = dns._parse_surge_groups(lines)
        self.assertTrue(groups['region'].has_external_source)
        self.assertFalse(groups['region'].has_invalid_external_source)
        for included in ('missing', 'region'):
            changed = [*lines[:2], lines[2].replace('"airport"', '"' + included + '"')]
            self.assertTrue(dns._parse_surge_groups(changed)['region'].has_invalid_external_source)

    def test_invalid_last_profile_stops_before_network_or_any_file_write(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            before = {}
            for i, name in enumerate(direct.PROFILES):
                text = fixture() if i < 2 else fixture().replace('✈️ airport6 =', '✈️ airport0 =')
                (directory / name).write_text(text, encoding='utf-8')
                before[name] = (directory / name).read_bytes()
            mapping = directory / 'sources.json'
            mapping.write_text(json.dumps(sources()), encoding='utf-8')
            with patch.object(sys, 'argv', ['surge-direct', '--private-root', str(directory), '--migrate', str(mapping)]), \
                    patch.object(direct, 'probe') as probe, contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(direct.main(), 1)
                probe.assert_not_called()
            self.assertNotIn('fixture-secret', output.getvalue())
            self.assertEqual(before, {name: (directory / name).read_bytes() for name in direct.PROFILES})


if __name__ == '__main__':
    unittest.main()
