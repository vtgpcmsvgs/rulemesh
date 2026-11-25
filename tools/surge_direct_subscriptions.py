"""Surge 直属机场订阅：迁移、静态保护及仅在内存中的在线格式检查。"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field
import ipaddress
import json
from pathlib import Path
import re
import sys
import time
from urllib.parse import urlsplit

import check_private_subscriptions as subscriptions
from check_private_dns_precedence import _active_surge_section, _split_surge_definition

MARKER = '# RuleMesh Surge 原生机场订阅：2026-11-25'
PROFILES = ('rulemesh-surge-home.conf', 'rulemesh-surge-company.conf', 'rulemesh-surge-work.conf')
ALIASES = {'didiao': 'diidao'}
DOMESTIC = 'https://dns.alidns.com/dns-query, https://doh.pub/dns-query'
AGGREGATES = ('👋 手动切换', '♻️ 自动选择', '🇭🇰 香港-自动选择', '🇨🇳 台湾-自动选择',
              '🇯🇵 日本-自动选择', '🇰🇷 韩国-自动选择', '🇸🇬 新加坡-自动选择', '🇺🇸 美国-自动选择')
PROTOCOLS = {'ss', 'vmess', 'vless', 'trojan', 'hysteria2', 'anytls', 'tuic', 'tuic-v5',
             'snell', 'http', 'https', 'socks5', 'socks5-tls'}


class DirectError(ValueError):
    """异常仅携带固定诊断，不包含输入或上游错误原文。"""


@dataclass(frozen=True)
class Node:
    name: str = field(repr=False)
    server: str = field(repr=False)
    definition: tuple[str, ...] = field(repr=False)


def definitions(lines):
    result = {}
    for _, line in _active_surge_section(lines, 'Proxy Group'):
        if '=' not in line:
            raise DirectError('策略组定义不完整。')
        name, body = line.split('=', 1)
        name = name.strip()
        if name in result:
            raise DirectError('策略组定义重复。')
        result[name] = _split_surge_definition(body)
    return result


def options(parts):
    pairs = [part.split('=', 1) for part in parts[1:] if '=' in part]
    result = {key.strip(): value.strip().strip('"') for key, value in pairs}
    if len(result) != len(pairs):
        raise DirectError('策略组参数重复。')
    return result


def metadata_filter(excluded=()):
    from check_performance_baseline import METADATA_FILTER
    # 机场返回的内置直连别名和回环地址提示项不能成为可选出口。
    if any(not name or any(char in name for char in ('\r', '\n', ',', '"')) for name in excluded):
        raise DirectError('机场提示项名称不支持安全过滤。')
    return '^' + ''.join('(?!' + re.escape(name) + '$)' for name in sorted(set(excluded))) + METADATA_FILTER[1:]


def is_metadata_filter(value):
    from check_performance_baseline import METADATA_FILTER
    suffix = METADATA_FILTER[1:]
    return value.endswith(suffix) and re.fullmatch(
        r'\^(?:\(\?!(?:\\.|[^\\()$^+*?{}\[\]|])+\$\))*', value[:-len(suffix)]) is not None


def airport_sources(lines):
    result = {}
    for name, parts in definitions(lines).items():
        if not name.startswith('✈️ '):
            continue
        label = name.removeprefix('✈️ ')
        provider = ALIASES.get(label, label)
        value = options(parts).get('policy-path', '')
        parsed = urlsplit(value)
        if (not re.fullmatch(r'[A-Za-z0-9_-]+', provider) or parsed.scheme != 'https'
                or not parsed.hostname or parsed.username or parsed.password or parsed.fragment
                or any(char in value for char in ('\r', '\n', '"', ','))):
            raise DirectError('机场组必须引用有效的直属 HTTPS 订阅。')
        if provider in result:
            raise DirectError('机场来源重复。')
        result[provider] = value
    if len(result) != 7 or len(set(result.values())) != 7:
        raise DirectError('必须保留七个不同的机场订阅来源。')
    return result


def check(path, lines):
    if MARKER not in lines:
        return []
    try:
        assert path.name in PROFILES and lines.count(MARKER) == 1
        groups = definitions(lines)
        sources = airport_sources(lines)
        airports = {name for name in groups if name.startswith('✈️ ')}
        metadata = options(groups['♻️ 自动选择'])['policy-regex-filter']
        assert is_metadata_filter(metadata)
        assert options(groups['👋 手动切换'])['policy-regex-filter'] == metadata
        assert all(options(groups[name])['policy-regex-filter'] == metadata for name in airports)
        for name in AGGREGATES:
            opts = options(groups[name])
            assert 'policy-path' not in opts and 'update-interval' not in opts
            includes = opts.get('include-other-group', '').split(',')
            assert len(includes) == 7 and set(includes) == airports
            assert opts.get('include-all-proxies') == '0'
        leaf_count = 0
        for name, parts in groups.items():
            opts = options(parts)
            if 'policy-path' in opts:
                assert opts['policy-path'] in sources.values()
                assert name not in AGGREGATES
                label = name.removeprefix('✈️ ') if name.startswith('✈️ ') else name.split('-', 1)[1]
                assert opts['policy-path'] == sources[ALIASES.get(label, label)]
                leaf_count += 1
        assert leaf_count == 28
        # 默认国内 DNS 已承担节点 bootstrap，不维护会过期的节点域名快照。
        settings = dict(line.split('=', 1) for _, line in _active_surge_section(lines, 'General') if '=' in line)
        settings = {key.strip(): value.strip() for key, value in settings.items()}
        assert settings['dns-server'] == '223.5.5.5, 119.29.29.29'
        assert settings['encrypted-dns-server'] == DOMESTIC
        assert settings['use-local-host-item-for-proxy'] == 'false'
        active = '\n'.join(line for line in lines if not line.lstrip().startswith(('#', ';', '//')))
        assert not re.search(r'(?i)sub[-.]?store|proxy-node-domains|/download/collection/', active)
    except (AssertionError, KeyError, ValueError, TypeError):
        return ['Surge 直属订阅结构不完整，或仍依赖 Sub-Store；私人字段已隐藏。']
    return []


def inspect_nodes(text):
    from check_performance_baseline import METADATA_FILTER
    if not isinstance(text, str) or len(text.encode('utf-8')) > subscriptions.MAX_BYTES:
        raise DirectError('订阅响应格式或大小无效。')
    lines = text.lstrip('\ufeff').splitlines()
    headers = [line.strip() for line in lines if re.fullmatch(r'\[[^]]+\]', line.strip())]
    if headers:
        if headers.count('[Proxy]') != 1:
            raise DirectError('响应缺少唯一的 Surge Proxy 节。')
        records = [line for _, line in _active_surge_section(lines, 'Proxy')]
    else:
        records = [line.strip() for line in lines if line.strip() and not line.lstrip().startswith(('#', ';', '//'))]
    result = []
    labels = set()
    excluded = set()
    for record in records:
        if '=' not in record:
            raise DirectError('响应不是 Surge 节点清单。')
        label, body = record.split('=', 1)
        label = label.strip()
        if not re.fullmatch(METADATA_FILTER, label):
            continue
        parts = tuple(value.strip().strip('"') for value in _split_surge_definition(body))
        if body.strip().upper() in {'DIRECT', 'REJECT'} or (
                len(parts) >= 3 and parts[1] in {'0.0.0.0', '127.0.0.1', 'localhost', '::', '::1'}):
            excluded.add(label)
            continue
        if (not label or label in labels or len(parts) < 3 or parts[0] not in PROTOCOLS
                or not parts[2].isdigit() or not 0 < int(parts[2]) <= 65535):
            raise DirectError('Surge 节点格式、协议、端口或名称无效。')
        server = parts[1].strip('[]').rstrip('.').lower()
        try:
            ipaddress.ip_address(server)
        except ValueError:
            if not re.fullmatch(r'(?=.{1,253}$)[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?', server):
                raise DirectError('节点 server 格式无效。') from None
        labels.add(label)
        result.append(Node(label, server, parts))
    if not result:
        raise DirectError('Surge 订阅没有非占位节点。')
    return result, excluded


def parse_nodes(text):
    return inspect_nodes(text)[0]


def bootstrap_safe(nodes):
    # 只对当前实际节点检查 AI / GitHub Raw 的海外 Host 例外，不输出域名。
    rules = (Path(__file__).resolve().parents[1] / 'dist/surge/rules/region/us/ai_us.list').read_text('utf-8').splitlines()
    for node in nodes:
        if node.server == 'raw.githubusercontent.com':
            return False
        for rule in rules:
            fields = rule.split(',')
            if fields[0] == 'DOMAIN' and len(fields) >= 2 and node.server == fields[1]:
                return False
            if fields[0] == 'DOMAIN-SUFFIX' and len(fields) >= 2 and (node.server == fields[1] or node.server.endswith('.' + fields[1])):
                return False
    return True


def probe(sources, fetch=subscriptions.transport, evidence=None):
    deadline = time.monotonic() + 60
    providers = [subscriptions.Provider(name, value, ('Surge/5.0',)) for name, value in sorted(sources.items())]
    rows = fetch(providers, deadline)
    failed = {row['name'] for row in rows if row.get('error') or row.get('status') != 200}
    if failed and deadline - time.monotonic() >= 12:
        # 仅在同一个总预算内短重试一次；不能把瞬时网络故障写成永久机场规则。
        retries = fetch([provider for provider in providers if provider.name in failed], deadline)
        replacement = {row['name']: row for row in retries}
        rows = [replacement.get(row['name'], row) for row in rows]
    summaries = []
    seen = {}
    for row in rows:
        # 原响应、认证和节点正文始终只在内存中；只返回白名单汇总。
        summary = subscriptions.evaluate({**row, 'body': 'proxies: [{name: redacted, type: ss}]'}, int(time.time()))
        summary['nodes'] = None
        try:
            if row.get('status') != 200 or row.get('error'):
                raise DirectError('订阅下载失败。')
            nodes, excluded = inspect_nodes(row.get('body', ''))
            if not bootstrap_safe(nodes):
                raise DirectError('节点 server 命中海外 DNS 例外，需先配置精确解析隔离。')
            for node in nodes:
                if node.name in seen and seen[node.name] != node.definition:
                    raise DirectError('不同机场出现冲突节点名，不能静默合并。')
                seen[node.name] = node.definition
            summary['nodes'] = len(nodes)
            if evidence is not None:
                evidence[row['name']] = (nodes, excluded)
        except DirectError as error:
            summary['errors'].append(str(error))
        summary['passed'] = not summary['errors']
        summaries.append(summary)
    if time.monotonic() > deadline:
        raise DirectError('Surge 订阅检查超过 60 秒总预算。')
    return summaries


def render(source, sources, excluded=()):
    lines = source.splitlines(keepends=True)
    plain = source.splitlines()
    groups = definitions(plain)
    original = airport_sources(plain)
    if set(sources) != set(original):
        raise DirectError('新旧机场清单不一致；未写入。')
    owners = {value: provider for provider, value in original.items()}
    airport_names = [name for name in groups if name.startswith('✈️ ')]
    included = 'include-other-group="' + ','.join(airport_names) + '"'
    metadata = metadata_filter(excluded)
    section = ''
    output = []
    removed_bootstrap = 0
    for line in lines:
        stripped = line.strip()
        if re.fullmatch(r'\[[^]]+\]', stripped):
            section = stripped
        if stripped == MARKER:
            continue
        if section == '[Host]' and stripped.startswith('DOMAIN-SET:') and 'proxy-node-domains' in stripped:
            removed_bootstrap += 1
            continue
        if section == '[Proxy Group]' and '=' in line and not stripped.startswith(('#', ';')):
            name, body = line.split('=', 1)
            parts = _split_surge_definition(body.strip())
            opts = options(parts)
            if name.strip() in AGGREGATES:
                parts = [part for part in parts if not part.startswith(('policy-path=', 'update-interval=', 'include-other-group='))]
                parts.append(included)
            elif 'policy-path' in opts:
                provider = owners[opts['policy-path']]
                parts = ['policy-path=' + sources[provider] if part.startswith('policy-path=') else part for part in parts]
            else:
                output.append(line)
                continue
            if name.strip() in {'👋 手动切换', '♻️ 自动选择', *airport_names}:
                parts = ['policy-regex-filter=' + metadata if part.startswith('policy-regex-filter=') else part for part in parts]
            # 只重写发生迁移的组；新写入行使用 LF，其他字节保持原样。
            line = name.rstrip() + ' = ' + ', '.join(parts) + '\n'
        output.append(line)
    if MARKER not in plain and removed_bootstrap != 1:
        raise DirectError('旧节点域名清单锚点必须唯一；未写入。')
    result = ''.join(output)
    index = result.find('\n')
    if index < 0:
        raise DirectError('配置文件不完整。')
    return result[:index + 1] + MARKER + '\n' + result[index + 1:]


def aligned_sources(directory):
    manifests = []
    for name in PROFILES:
        lines = (directory / name).read_text('utf-8').splitlines()
        if MARKER not in lines or check(Path(name), lines):
            raise DirectError('三份 Surge 直属配置必须全部存在且结构有效。')
        manifests.append(airport_sources(lines))
    if not all(item == manifests[0] for item in manifests):
        raise DirectError('三份 Surge 的直属订阅清单不一致；未发送请求。')
    return manifests[0]


def verify_filters(lines, evidence):
    groups = definitions(lines)
    sources = airport_sources(lines)
    for name, parts in groups.items():
        opts = options(parts)
        if 'policy-regex-filter' not in opts:
            continue
        # INI 历史文本中的双反斜杠与实际正则分别处理，原分组过滤器保持原样。
        pattern = opts['policy-regex-filter'].replace('\\\\', '\\')
        relevant = ([provider for provider, url in sources.items() if url == opts['policy-path']]
                    if 'policy-path' in opts else list(evidence))
        for provider in relevant:
            nodes, excluded = evidence[provider]
            if any(re.fullmatch(pattern, label) for label in excluded):
                raise DirectError('机场的直连别名或占位提示项未被过滤，不能作为代理出口。')
            if name.startswith('✈️ ') or name in {'👋 手动切换', '♻️ 自动选择'}:
                if not all(re.fullmatch(pattern, node.name) for node in nodes):
                    raise DirectError('全地区或机场手动组过滤了实际节点。')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--private-root', type=Path)
    parser.add_argument('--migrate', type=Path, help='公开仓库外的 provider 到已确认原生 URL 映射 JSON')
    args = parser.parse_args()
    try:
        directory = args.private_root or subscriptions.default_directory()
        pending = {}
        if args.migrate:
            if args.migrate.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
                raise DirectError('私人订阅映射不得放在公开仓库。')
            sources = json.loads(args.migrate.read_text('utf-8-sig'))
            for name in PROFILES:
                path = directory / name
                source = path.read_bytes().decode('utf-8')
                result = render(source, sources)
                if check(path, result.splitlines()):
                    raise DirectError('迁移预检失败；三份配置均未写入。')
                pending[path] = source
        else:
            sources = aligned_sources(directory)
        evidence = {}
        summaries = probe(sources, evidence=evidence)
        passed = all(row['passed'] for row in summaries)
        print(json.dumps({'surge_subscription_downloads_passed': passed, 'providers': summaries,
                          'runtime': 'Surge 原生加载、节点存活与设备 DNS 出口未验收'}, ensure_ascii=False))
        if not passed:
            return 1
        candidates = {}
        excluded = set().union(*(item[1] for item in evidence.values()))
        for path, source in pending.items():
            result = render(source, sources, excluded)
            if check(path, result.splitlines()):
                raise DirectError('最终迁移预检失败；三份配置均未写入。')
            verify_filters(result.splitlines(), evidence)
            candidates[path] = result.encode('utf-8')
        if not candidates:
            for name in PROFILES:
                verify_filters((directory / name).read_text('utf-8').splitlines(), evidence)
        for path, content in candidates.items():
            if path.read_bytes().decode('utf-8') != pending[path]:
                raise DirectError('配置在预检后被并发修改；停止写入。')
        for path, content in candidates.items():
            path.write_bytes(content)
        return 0
    except DirectError as error:
        print('[surge-direct] ' + str(error))
    except (OSError, ValueError, KeyError, TypeError, subscriptions.CheckError):
        print('[surge-direct] 操作失败；私人异常原文已隐藏。')
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
