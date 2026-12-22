"""私人 FlClash 的地区候选、隐藏子组和内嵌图标；保留其他配置原文。"""
from __future__ import annotations

import argparse
import base64
import difflib
import json
from pathlib import Path
import re

MARKER = '# RuleMesh FlClash 分组展示：2026-11-22'
COMPACT_MARKER = '# RuleMesh FlClash 精简分组：2026-12-21'
AUTO = '♻️ 自动选择'
MANUAL = '👋 手动切换'
SELECTOR = '🚀 节点选择'
REMOVED = frozenset((AUTO, MANUAL))
PROFILES = ('rulemesh-flclash-desktop.yaml', 'rulemesh-flclash-android.yaml')
DERIVED = 'rulemesh-clashmi-ios.yaml'
INSPECT = '机场检查'
INSPECT_PREFIX = '机场-'
GLOBAL = 'GLOBAL'
# 只使用 SVG 路径，flutter_svg 不渲染文字；内嵌数据无需联网、
# 本地图片路径或修改已保存的组名。
SHAPES = {
    'refresh': '<path d="M20 7v5h-5M4 17v-5h5M6.1 7a7 7 0 0 1 11.6-1L20 9M4 15l2.3 3A7 7 0 0 0 18 17"/>',
    'Google': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a17 17 0 0 1 0 18 17 17 0 0 1 0-18Z"/>',
    '国际流媒体｜YouTube·Netflix等': '<rect x="3" y="5" width="18" height="14" rx="4"/><path d="m10 9 5 3-5 3Z"/>',
    'Twitter': '<path d="M21 5a8 8 0 0 1-2 1 4 4 0 0 0-7 3 11 11 0 0 1-8-4s-3 8 5 11a12 12 0 0 1-7 2c8 5 18 0 18-11Z"/>',
    '海外AI/中转站': '<path d="m12 3 2.5 6.5L21 12l-6.5 2.5L12 21l-2.5-6.5L3 12l6.5-2.5ZM20 2v4m-2-2h4"/>',
    'Telegram': '<path d="m3 10 18-7-5 18-5-7-8-4Zm8 4L21 3"/>',
    '支付与虚拟卡': '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="M3 10h18M7 15h4"/>',
    '海外云服务器': '<rect x="3" y="4" width="18" height="7" rx="2"/><rect x="3" y="13" width="18" height="7" rx="2"/><path d="M7 7.5h1M7 16.5h1M12 7.5h5M12 16.5h5"/>',
    '机场｜动态IP·住宅代理': '<rect x="3" y="4" width="6" height="6" rx="1"/><rect x="15" y="14" width="6" height="6" rx="1"/><path d="M9 7h5a4 4 0 0 1 4 4v3m-3 3h-5a4 4 0 0 1-4-4v-3"/>',
    'Crypto': '<circle cx="12" cy="12" r="9"/><path d="M9 7h5a2.5 2.5 0 0 1 0 5H9h6a2.5 2.5 0 0 1 0 5H9V7Zm2-2v2m3-2v2m-3 10v2m3-2v2"/>',
    'Microsoft': '<path d="M3 3h7v7H3Zm11 0h7v7h-7ZM3 14h7v7H3Zm11 0h7v7h-7Z"/>',
    'Apple': '<path d="M12 7c-5-4-10 1-8 7 1 4 3 7 5 6 2-1 3-1 5 0 2 1 4-2 5-5-4-2-4-5 0-7-2-2-5-2-7-1Zm0-2c0-2 2-4 4-4 0 3-2 5-4 4Z"/>',
    '国际券商': '<path d="M4 3v17h17M7 15l5-5 4 3 5-7m-5 0h5v5"/>',
    '🚀 节点选择': '<path d="m14 5 5-2 2 5-8 8-5-5Zm-6 6-4 1-2 5 6-1m5 0-1 6 5-2 1-4M5 19l-2 2"/><circle cx="16" cy="8" r="1"/>',
}


def icon(name):
    color = '#60a5fa'
    shape = SHAPES.get(name, SHAPES['refresh'])
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
           f'fill="none" stroke="{color}" stroke-width="1.8" '
           f'stroke-linecap="round" stroke-linejoin="round">{shape}</svg>')
    return 'data:image/svg+xml;base64,' + base64.b64encode(svg.encode()).decode()


def metadata_filter(document):
    """旧手动组仅供迁移；精简后从节点选择读取套餐过滤条件。"""
    groups = {g['name']: g for g in document['proxy-groups']}
    source = groups.get(MANUAL, groups.get(SELECTOR, {}))
    assert source.get('exclude-filter')
    return source['exclude-filter']


def selector_group(document):
    """六地区菜单与全量手动节点合并到既有节点选择，保留当前顺序。"""
    from check_service_groups import REGIONS
    groups = {g['name']: g for g in document['proxy-groups']}
    selector = dict(groups[SELECTOR])
    assert selector['type'] == 'select'
    candidates = [name for name in selector['proxies'] if name not in REMOVED]
    assert len(candidates) == len(REGIONS) and set(candidates) == set(REGIONS)
    manual = groups.get(MANUAL, selector)
    providers = list(document['proxy-providers'])
    assert len(manual.get('use', [])) == len(providers) and set(manual['use']) == set(providers)
    assert not any(key in selector for key in ('filter', 'include-all', 'include-all-providers', 'include-all-proxies'))
    selector.update(proxies=candidates, use=list(manual['use']),
                    **{'exclude-filter': metadata_filter(document)})
    selector['icon'] = icon(SELECTOR)
    return selector


def inspection_groups(document):
    """仅增加管理入口，候选过滤复用节点选择，不触碰 provider。"""
    providers = document.get('proxy-providers', {})
    assert providers
    exclusions = metadata_filter(document)
    children = [INSPECT_PREFIX + name for name in providers]
    groups = [{'name': INSPECT, 'type': 'select', 'hidden': False, 'proxies': children}]
    groups += [{'name': INSPECT_PREFIX + name, 'type': 'select', 'hidden': True,
                'use': [name], 'exclude-filter': exclusions} for name in providers]
    for group in groups:
        group['icon'] = icon(group['name'])
    return groups


def global_group(document):
    """用现有地区/来源关系覆盖内核默认 GLOBAL，不展开业务或原始节点。"""
    from check_service_groups import REGION_LABELS
    providers = document.get('proxy-providers', {})
    assert providers
    children = []
    for region in REGION_LABELS.values():
        for provider in providers:
            matches = [g for g in document['proxy-groups']
                       if g['name'].startswith(region + '-')
                       and g.get('type') == 'url-test' and g.get('use') == [provider]]
            assert len(matches) == 1
            child = matches[0]
            assert not any(child.get(key) for key in
                           ('proxies', 'include-all', 'include-all-providers', 'include-all-proxies'))
            children.append(child['name'])
    assert len(children) == len(set(children))
    # 规则模式继续隐藏 GLOBAL；FlClash 全局模式会忽略所有组的 hidden。
    return {'name': GLOBAL, 'type': 'select', 'hidden': True,
            'icon': icon(GLOBAL), 'proxies': children}


def preserve_lines(original, updated):
    """私人仓库按字节保存；保留未修改行的行尾，仅新行使用 LF。"""
    before = original.splitlines(keepends=True)
    after = updated.splitlines(keepends=True)
    matcher = difflib.SequenceMatcher(a=[s.rstrip('\r\n') for s in before],
                                     b=[s.rstrip('\r\n') for s in after], autojunk=False)
    output = []
    for kind, a, b, c, d in matcher.get_opcodes():
        output.extend(before[a:b] if kind == 'equal' else [s.rstrip('\r\n') + '\n' for s in after[c:d]])
    return ''.join(output)


def render_group(group, *, block_lists=False):
    """使用块式列表，兼容正式 YAML 与既有客户端字段检查器。"""
    block = ''
    for index, (key, value) in enumerate(group.items()):
        prefix = '  - ' if index == 0 else '    '
        if isinstance(value, list) and block_lists:
            block += prefix + key + ':\n'
            block += ''.join('      - ' + json.dumps(v, ensure_ascii=False) + '\n' for v in value)
        else:
            block += prefix + key + ': ' + json.dumps(value, ensure_ascii=False) + '\n'
    return block + '\n'


def retarget_references(text):
    """只替换规则目标与规则下载出站，不改域名、URL、DNS 或订阅内容。"""
    from check_private_dns_precedence import _scalar
    output = []
    section = ''
    for line in text.splitlines(keepends=True):
        top = re.match(r'^([a-zA-Z][\w-]*):', line)
        if top:
            section = top[1]
        if section == 'rule-providers':
            field = re.fullmatch(r'(    proxy:\s*)([^\n]+)\n', line)
            if field and _scalar(field[2]) in REMOVED:
                line = field[1] + json.dumps(SELECTOR, ensure_ascii=False) + '\n'
        elif section == 'rules':
            match = re.fullmatch(r'(  -\s*)([^\n]+)\n', line)
            if match:
                value = _scalar(match[2])
                parts = value.split(',')
                index = -2 if parts[-1] in {'no-resolve', 'dns-failed'} else -1
                if _scalar(parts[index]) in REMOVED:
                    parts[index] = SELECTOR
                    line = match[1] + ','.join(parts) + '\n'
        output.append(line)
    return ''.join(output)


def transform(text):
    from check_private_subscriptions import load_yaml
    from check_service_groups import REGIONS
    # 混合行尾必须先统一计算；否则 rstrip('\n') 留下 CR，重复更新会累加空行。
    # 写入时由 preserve_lines 恢复未修改行的原始行尾。
    text = text.replace('\r\n', '\n')
    # 性能基线检查依赖文件头前三行；展示标记放在分组节内，
    # 避免新增注释将基线挤出识别范围，误走旧版 DNS 检查。
    text = re.sub(r'(?m)^' + re.escape(MARKER) + r'\r?\n', '', text)
    text = re.sub(r'(?m)^' + re.escape(COMPACT_MARKER) + r'\r?\n', '', text)
    document = load_yaml(text)
    groups = document['proxy-groups']
    inspections = inspection_groups(document)
    generated = [global_group(document), *inspections]
    generated_names = {g['name'] for g in generated}
    assert len({g['name'] for g in groups}) == len(groups)
    selector = selector_group(document)
    assert set(REGIONS) <= {g['name'] for g in groups}
    # 只匹配唯一的分组节，避免误改订阅来源或业务规则。
    sections = list(re.finditer(r'(?m)^proxy-groups:[^\n]*\n(.*?)(?=^[a-zA-Z][\w-]*:|\Z)', text, re.S))
    assert len(sections) == 1
    section = sections[0]
    body = section[1]
    blocks = list(re.finditer(r'(?m)^  - name:[^\n]*\n.*?(?=^  - name:|\Z)', body, re.S))
    assert len(blocks) == len(groups)
    for match, group in reversed(list(zip(blocks, groups))):
        name = group['name']
        if name in generated_names or name.startswith(INSPECT_PREFIX) or name in REMOVED:
            # GLOBAL 和管理组从当前关系重建，清除旧候选或失效引用。
            body = body[:match.start()] + body[match.end():]
            continue
        if name == SELECTOR:
            body = body[:match.start()] + render_group(selector, block_lists=True) + body[match.end():]
            continue
        block = match[0]
        block = re.sub(r'(?m)^    icon:[^\n]*\n', '', block)
        first = block.index('\n') + 1
        block = block[:first] + f'    icon: "{icon(name)}"\n' + block[first:]
        if name.startswith(('美国-', '台湾-', '香港-')):
            block = re.sub(r'(?m)^    hidden:[^\n]*\n', '', block)
            first = block.index('\n') + 1
            block = block[:first] + '    hidden: true\n' + block[first:]
        body = body[:match.start()] + block + body[match.end():]
    body = body.rstrip('\r\n') + '\n\n'
    generated_blocks = []
    for group in generated:
        generated_blocks.append(render_group(group))
    # 节前注释必须留在首组之前，否则重复生成删除 GLOBAL 块时会吞掉业务标记。
    first_group = re.search(r'(?m)^  - name:', body)
    assert first_group
    body = (body[:first_group.start()] + generated_blocks[0]
            + body[first_group.start():] + ''.join(generated_blocks[1:]))
    result = retarget_references(text[:section.start(1)] + MARKER + '\n' + COMPACT_MARKER + '\n' + body + text[section.end(1):])
    updated = load_yaml(result)
    expected = load_yaml(retarget_references(text))
    assert {k: v for k, v in expected.items() if k != 'proxy-groups'} == {k: v for k, v in updated.items() if k != 'proxy-groups'}
    assert not validate(updated)
    return result


def validate(document):
    from check_private_dns_precedence import _scalar
    errors = []
    groups = document.get('proxy-groups', [])
    by_name = {g.get('name'): g for g in groups}
    if not groups or groups[0].get('name') != GLOBAL:
        errors.append('GLOBAL 必须位于 proxy-groups 第一位。')
    if REMOVED.intersection(by_name):
        errors.append('FlClash 已删除总自动选择与手动切换分组，不得重新引入。')
    try:
        selector = by_name.get(SELECTOR, {})
        if selector != selector_group(document) or any(k in selector for k in ('url', 'interval', 'tolerance', 'timeout', 'lazy')):
            errors.append('节点选择必须为六地区菜单与全部机场手动节点，保留套餐过滤且不新增测速。')
    except (AssertionError, KeyError, TypeError):
        errors.append('节点选择缺少六地区候选、全部机场来源或套餐过滤条件。')
    if (any(REMOVED.intersection(g.get('proxies', [])) for g in groups)
            or any(REMOVED.intersection(_scalar(part) for part in rule.split(',')) for rule in document.get('rules', []))
            or any(p.get('proxy') in REMOVED for p in document.get('rule-providers', {}).values())):
        errors.append('规则、下载或策略组不得引用已删除的总自动选择与手动切换。')
    if any(p.get('type') == 'http' and p.get('proxy') != SELECTOR for p in document.get('rule-providers', {}).values()):
        errors.append('规则下载必须跟随节点选择，避免旧分组引用或其他隐式出口。')
    for group in groups:
        name = group.get('name', '')
        if name.startswith(('美国-', '台湾-', '香港-')) and group.get('hidden') is not True:
            errors.append('FlClash 机场地区子组必须隐藏，仍可从业务组内选择。')
        if group.get('icon') != icon(name):
            errors.append('FlClash 分组必须保留内嵌图标，避免退回首字和联网下载。')
    try:
        if by_name.get(GLOBAL) != global_group(document):
            errors.append('GLOBAL 必须为隐藏的 select，仅引用当前逐机场美国、台湾、香港子组。')
        if (any(rule.rsplit(',', 1)[-1] == GLOBAL for rule in document.get('rules', []))
                or any(GLOBAL in g.get('proxies', []) for g in groups if g['name'] != GLOBAL)):
            errors.append('GLOBAL 只能用于全局模式，不能接入规则或其他策略组。')
    except (AssertionError, KeyError, TypeError):
        errors.append('GLOBAL 缺少完整且唯一的地区-provider 子组关系。')
    try:
        expected = inspection_groups(document)
        if (len(by_name) != len(groups) or any(by_name.get(g['name']) != g for g in expected)
                or any(n.startswith(INSPECT_PREFIX) and n not in {g['name'] for g in expected} for n in by_name)):
            errors.append('机场检查必须逐 provider 独立 select、隐藏子组且复用套餐过滤；禁止测速和额外候选。')
        names = {g['name'] for g in expected}
        if any(rule.rsplit(',', 1)[-1] in names for rule in document.get('rules', [])):
            errors.append('机场检查组不能用作业务规则出口。')
        if any(names.intersection(g.get('proxies', [])) for g in groups if g['name'] not in names):
            errors.append('机场检查组不能接入既有业务候选。')
    except (AssertionError, KeyError, TypeError):
        errors.append('机场检查缺少 provider 或节点选择过滤基线。')
    return list(dict.fromkeys(errors))


def check(path, lines):
    if path.name not in (*PROFILES, DERIVED) or MARKER not in lines:
        return []
    from check_private_subscriptions import load_yaml
    try:
        return validate(load_yaml('\n'.join(lines)))
    except Exception:
        return ['FlClash 分组展示解析失败；私人字段已隐藏。']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--private-root', required=True, type=Path)
    args = parser.parse_args()
    try:
        targets = [args.private_root / name for name in PROFILES]
        assert all(p.is_file() for p in targets)
        pending = []
        for path in targets:
            original = path.read_bytes().decode('utf-8')
            pending.append((path, preserve_lines(original, transform(original))))
        for path, text in pending:
            path.write_bytes(text.encode('utf-8'))
    except Exception:
        print('[flclash-display] 更新失败；私人字段已隐藏。')
        return 1
    print('[flclash-display] 两份 FlClash 分组展示已更新；需重新派生 iOS。')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
