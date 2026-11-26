"""按需检查机场订阅与近期健康历史；不刷新、不测速、不修改客户端。"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import time
from urllib.parse import urlsplit

import check_private_subscriptions as subscriptions
from flclash_group_display import inspection_groups

ROOT = Path(__file__).resolve().parents[1]


def runtime_request(document):
    """仅使用生成配置明确登记的控制入口；绝不探测端口或私有 IPC。"""
    pipe = document.get('external-controller-pipe') or ''
    endpoint = document.get('external-controller') or ''
    secret = document.get('secret') or ''
    if not all(isinstance(value, str) and '\r' not in value and '\n' not in value
               for value in (pipe, endpoint, secret)):
        raise ValueError('控制器字段无效')
    if pipe:
        prefix = '\\\\.\\pipe\\'
        if not pipe.startswith(prefix) or not re.fullmatch(r'[\w.-]+', pipe[len(prefix):]):
            raise ValueError('控制管道格式无效')
        return {'pipe': pipe[len(prefix):], 'endpoint': 'http://localhost/providers/proxies', 'secret': secret}
    if not endpoint:
        return None
    parsed = urlsplit(endpoint if '://' in endpoint else 'http://' + endpoint)
    if (parsed.scheme not in ('http', 'https') or not parsed.hostname or not parsed.port
            or parsed.username or parsed.password or parsed.path not in ('', '/') or parsed.query or parsed.fragment):
        raise ValueError('控制器地址无效')
    hostname = parsed.hostname
    if hostname in ('0.0.0.0', '::'):
        hostname = '127.0.0.1'
    hostname = '[' + hostname + ']' if ':' in hostname else hostname
    return {'pipe': '', 'endpoint': f'{parsed.scheme}://{hostname}:{parsed.port}/providers/proxies', 'secret': secret}


def read_runtime(document, deadline):
    request = runtime_request(document)
    if request is None:
        return None, '未配置控制器'
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        return None, '检查预算耗尽'
    executable = shutil.which('pwsh')
    if not executable:
        return None, '缺少 PowerShell 7'
    request['budgetMs'] = max(1, int(min(10, remaining) * 1000))
    try:
        result = subprocess.run([executable, '-NoProfile', '-File', str(ROOT / 'tools/read_flclash_providers.ps1')],
                                input=json.dumps(request), capture_output=True, encoding='utf-8',
                                timeout=min(12, remaining), check=False)
        if result.returncode or len(result.stdout.encode('utf-8')) > subscriptions.MAX_BYTES:
            return None, '控制器不可读'
        data = json.loads(result.stdout)
        if not isinstance(data, dict) or not isinstance(data.get('providers'), dict):
            return None, '控制器内容无效'
        return data['providers'], '已读取近期历史'
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return None, '控制器不可读'


def node_health(node, interval, now):
    if type(interval) not in (int, float) or not math.isfinite(interval) or interval <= 0:
        return 'unknown'
    parsed = []
    history = node.get('history', [])
    if not isinstance(history, list):
        return 'unknown'
    for entry in history:
        try:
            timestamp = datetime.fromisoformat(entry['time'].replace('Z', '+00:00'))
            if timestamp.tzinfo is not None:
                parsed.append((timestamp, entry))
        except (KeyError, ValueError, TypeError):
            continue
    if not parsed:
        return 'unknown'
    timestamp, latest = max(parsed, key=lambda item: item[0])
    age = (now - timestamp).total_seconds()
    delay = latest.get('delay')
    if not 0 <= age <= max(2 * interval, 600) or type(delay) not in (int, float) or not math.isfinite(delay) or delay < 0:
        return 'unknown'
    if node.get('alive') is True and delay > 0:
        return 'alive'
    if node.get('alive') is False or delay == 0:
        return 'failed'
    return 'unknown'


def health_summary(nodes, interval, exclude, now):
    if not isinstance(nodes, list) or not all(isinstance(n, dict) and isinstance(n.get('name'), str) for n in nodes):
        raise ValueError('节点内容无效')
    candidates = [n for n in nodes if not re.search(exclude, n['name'])]
    states = [node_health(n, interval, now) for n in candidates]
    return {'loaded': len(candidates), 'recent_alive': states.count('alive'),
            'recent_failed': states.count('failed'), 'unknown': states.count('unknown')}


def run(directory, runtime_config, *, fetch=subscriptions.transport, reader=read_runtime):
    deadline = time.monotonic() + 60
    rows, passed = subscriptions.run(directory, fetch=fetch, deadline=deadline)
    runtime = None
    runtime_state = '运行配置不可读'
    current = subscriptions.load_yaml((directory / subscriptions.PROFILE_NAMES[0]).read_text('utf-8'))
    try:
        text = runtime_config.read_text('utf-8')
        actual = subscriptions.load_yaml(text)
        expected = {p.name: p for p in subscriptions.aligned_manifest(directory)}
        if subscriptions.manifest(text) != expected:
            runtime_state = '运行配置订阅清单漂移'
        else:
            runtime, runtime_state = reader(actual, deadline)
    except (OSError, ValueError, TypeError):
        actual = {}
    exclusions = {g['use'][0]: g['exclude-filter'] for g in inspection_groups(current) if 'use' in g}
    now = datetime.now(timezone.utc)
    for row in rows:
        row['runtime'] = '未知'
        row.update(loaded=None, recent_alive=None, recent_failed=None, unknown=None)
        row['regions'] = {region: None for region in ('美国', '台湾', '香港')}
        if runtime is not None:
            body = runtime.get(row['provider'])
            try:
                if not isinstance(body, dict):
                    raise ValueError('provider 未载入')
                interval = actual['proxy-providers'][row['provider']]['health-check']['interval']
                row.update(health_summary(body['proxies'], interval, exclusions[row['provider']], now))
                row['runtime'] = '已读取'
                for region in row['regions']:
                    children = [g for g in actual.get('proxy-groups', [])
                                if g.get('name', '').startswith(region + '-') and g.get('use') == [row['provider']]]
                    if len(children) == 1:
                        group = children[0]
                        nodes = [n for n in body['proxies'] if re.search(group.get('filter', ''), n['name'])]
                        # (?i) 这类全局标志不能包入括号；先分别过滤更接近原组语义。
                        nodes = [n for n in nodes if not re.search(exclusions[row['provider']], n['name'])
                                 and not (group.get('exclude-filter') and re.search(group['exclude-filter'], n['name']))]
                        row['regions'][region] = health_summary(nodes, interval, r'(?!)', now)['recent_alive']
            except (KeyError, ValueError, TypeError):
                row['runtime'] = '未知'
        row['status'] = ('订阅检查失败' if not row['passed'] else
                         '当前可用' if row['recent_alive'] else
                         '本轮测速全失败' if row['loaded'] and row['recent_failed'] == row['loaded'] else '存活未确认')
        # 原检查器的错误均为固定诊断，不包含上游原文。
    return {'providers': rows, 'subscription_downloads_passed': passed, 'runtime': runtime_state,
            'dns': '设备 DNS 出口未验收'}, passed


def render(report):
    def count(value):
        return '未知' if value is None else str(value)
    lines = ['机场 | HTTP | 订阅条目 | 载入候选 | 近期成功 | 近期失败 | 未知 | 美/台/港成功 | 剩余 | 到期 | 结论']
    for row in report['providers']:
        expiry = datetime.fromisoformat(row['expire']).astimezone().strftime('%Y-%m-%d %H:%M') if row['expire'] else '未提供'
        remaining = str(row['remaining_percent']) + '%' if row['remaining_percent'] is not None else '未提供'
        lines.append(' | '.join([row['provider'], count(row['http']), count(row['nodes']), count(row['loaded']),
                                 count(row['recent_alive']), count(row['recent_failed']), count(row['unknown']),
                                 '/'.join(count(row['regions'][region]) for region in ('美国', '台湾', '香港')),
                                 remaining, expiry, row['status']]))
        if row['errors']:
            lines.append('  ' + row['provider'] + '：' + '；'.join(row['errors']))
    lines += ['运行态：' + report['runtime'], report['dns'], '测速成功只证明测试目标可达；业务可用性需另验。']
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--private-root', type=Path)
    parser.add_argument('--runtime-config', type=Path, help='客户端实际生成的 config.yaml')
    parser.add_argument('--json', action='store_true', help='输出脱敏结构化结果')
    args = parser.parse_args()
    try:
        runtime_config = args.runtime_config or Path(os.environ.get('APPDATA', '')) / 'com.follow/clash/config.yaml'
        report, passed = run(args.private_root or subscriptions.default_directory(), runtime_config)
        print(json.dumps(report, ensure_ascii=False) if args.json else render(report))
        return 0 if passed else 1
    except Exception:
        print('[provider-status] 检查失败；私人异常原文已隐藏。')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
