"""Chat direct-routing contract and a guard for FlClash script extensions.

Rules are compiled from rules/direct/wechat_qq_direct.list, never from private
subscriptions or runtime connections. This module does not modify the client.
"""
from __future__ import annotations

import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MARKER = "# RuleMesh 微信与 QQ 强制直连：2026-12-21"
PROVIDER = "direct_wechat_qq"
RELATIVE = "direct/wechat_qq_direct"
BASE = "https://raw.githubusercontent.com/vtgpcmsvgs/rulemesh/main/dist/"
SCRIPT_START = "// >>> RULEMESH_WECHAT_QQ_DIRECT_START"
SCRIPT_END = "// <<< RULEMESH_WECHAT_QQ_DIRECT_END"


def source_rules(root: Path = ROOT) -> list[str]:
    import build_rules
    result = build_rules.build_source(root / ("rules/" + RELATIVE + ".list"))
    if result.warnings:
        raise ValueError("Chat direct source has build warnings")
    rules = result.outputs["surge_rules"]
    if not rules or any(rule.split(",")[0] not in {"PROCESS-NAME", "DOMAIN", "DOMAIN-SUFFIX"} for rule in rules):
        raise ValueError("Chat direct source must contain only reviewed apps and domains")
    return rules


def real_ip_filters(rules: list[str]) -> list[str]:
    return [(("+." if kind == "DOMAIN-SUFFIX" else "") + value)
            for kind, value in (rule.split(",", 1) for rule in rules)
            if kind in {"DOMAIN", "DOMAIN-SUFFIX"}]


def protect_script(script: str, rules: list[str]) -> str:
    """Append after the original main, so scripts replacing rules cannot erase protection.

    Preserve every unrelated rule, group and listener from the selected script.
    Refuse incomplete markers rather than leaving two guards or truncating code.
    """
    if SCRIPT_START in script or SCRIPT_END in script:
        pattern = re.compile(r"(?ms)^" + re.escape(SCRIPT_START) + r"\n.*?^" + re.escape(SCRIPT_END) + r"\s*\Z")
        if script.count(SCRIPT_START) != 1 or script.count(SCRIPT_END) != 1 or not pattern.search(script):
            raise ValueError("Chat script guard markers are not unique and complete")
        script = pattern.sub("", script)
    entries = json.dumps([rule + ",DIRECT" for rule in rules], ensure_ascii=True)
    filters = json.dumps(real_ip_filters(rules), ensure_ascii=True)
    return script.rstrip() + "\n\n" + SCRIPT_START + "\n" + f"""const rulemeshChatOriginalMain = main;
main = function(config) {{
  const result = rulemeshChatOriginalMain(config);
  if (!result || typeof result !== 'object' || !Array.isArray(result.rules)) {{
    throw new Error('RuleMesh chat guard requires an object with rules');
  }}
  const direct = {entries};
  result.rules = [...direct, ...result.rules.filter(rule => !direct.includes(rule))];
  result.dns = result.dns || {{}};
  if (result.dns['fake-ip-filter-mode'] && result.dns['fake-ip-filter-mode'] !== 'blacklist') {{
    throw new Error('RuleMesh chat guard requires blacklist fake-ip-filter');
  }}
  result.dns['fake-ip-filter'] = [...new Set([...(result.dns['fake-ip-filter'] || []), ...{filters}])];
  result.mode = 'rule';
  return result;
}};
""" + SCRIPT_END + "\n"


def priority_offset(lines: list[str]) -> int:
    return int(MARKER in lines)


def check(path: Path, lines: list[str]) -> list[str]:
    import check_private_dns_precedence as parser
    if MARKER not in lines and not any("wechat_qq_direct" in line or PROVIDER in line for line in lines):
        return []  # Legacy fixtures remain subject to their existing baseline.
    surge = path.suffix == ".conf"
    rules = ([[parser._scalar(part.strip()) for part in line.split(",")]
              for _, line in parser._active_surge_section(lines, "Rule")]
             if surge else [parts for _, parts in parser._parse_mihomo_rules(lines)])
    identifier = BASE + "surge/rules/" + RELATIVE + ".list" if surge else PROVIDER
    selected = [(i, parts) for i, parts in enumerate(rules) if parts[:2] == ["RULE-SET", identifier]]
    import check_desktop_upstream
    offset = int(check_desktop_upstream.present(path, lines))
    errors = []
    if lines.count(MARKER) != 1 or selected != [(offset, ["RULE-SET", identifier, "DIRECT"])]:
        errors.append("微信/QQ 强制直连必须唯一、前置于 AI，并且只能指向 DIRECT。")
    if surge:
        values = [line.split("=", 1)[1] for _, line in parser._active_surge_section(lines, "General")
                  if re.match(r"^always-real-ip\s*=", line)]
        required = {value for entry in real_ip_filters(source_rules())
                    for value in ([entry[2:], "*." + entry[2:]] if entry.startswith("+.") else [entry])}
        if len(values) != 1 or not required <= {item.strip() for item in values[0].split(",")}:
            errors.append("Surge 微信/QQ 域名与子域必须使用 always-real-ip。")
    else:
        providers = parser._parse_mihomo_providers(lines)
        if PROVIDER not in providers or providers[PROVIDER][1] != BASE + "mihomo/classical/" + RELATIVE + ".yaml":
            errors.append("微信/QQ provider 必须引用规范构建产物。")
        import yaml
        try:
            dns = yaml.safe_load("\n".join(lines)).get("dns", {})
            if not set(real_ip_filters(source_rules())) <= set(dns.get("fake-ip-filter", [])):
                errors.append("微信/QQ 媒体域名必须返回真实 IP，不能漏掉 QQ / gtimg。")
            if dns.get("fake-ip-filter-mode", "blacklist") != "blacklist":
                errors.append("微信/QQ 真实 IP 保护要求 blacklist 模式。")
        except (yaml.YAMLError, TypeError, AttributeError):
            errors.append("微信/QQ DNS 结构不可验证。")
    return errors
