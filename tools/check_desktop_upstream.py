"""Protect the desktop-only local upstream without restoring retired AdsPower rules."""
from __future__ import annotations
from pathlib import Path

DESKTOP = "rulemesh-flclash-desktop.yaml"
MARKER = "# AdsPower desktop upstream: SOCKS5 7898"
SELECTOR = "🚀 节点选择"
REMOVED = "AdsPower 已删除的域名、进程规则及专用 provider / DNS 资产不得恢复；仅允许桌面本机专用入口。"


def validate_upstream(document: dict) -> None:
    """Reuse the application's SOCKS port; a second listener would collide."""
    if type(document.get("socks-port")) is not int or document["socks-port"] != 7898:
        raise ValueError("桌面专用 SOCKS5 端口必须为 7898。")
    if document.get("allow-lan") is not False or document.get("bind-address") not in (None, "127.0.0.1"):
        raise ValueError("桌面专用入口必须仅供本机访问。")
    if document.get("listeners") or any(document.get(k) == 7898 for k in ("mixed-port", "port", "redir-port", "tproxy-port")):
        raise ValueError("不得创建冲突的重复 7898 监听器。")
    rules = document.get("rules", [])
    groups = {g["name"]: g for g in document.get("proxy-groups", []) if isinstance(g, dict) and "name" in g}
    if not rules or rules[0] != "IN-PORT,7898," + SELECTOR:
        raise ValueError("桌面专用入站必须在首条按端口交给节点选择组。")
    if sum(isinstance(r, str) and r.startswith("IN-PORT,") for r in rules) != 1:
        raise ValueError("桌面专用入站端口规则必须唯一。")
    # 2026-11-22 用户改为手动节点选择；不要再从 proxy_gfw 推导自动组。
    group = groups.get(SELECTOR, {})
    if group.get("type") != "select" or not isinstance(group.get("proxies"), list) or not group["proxies"]:
        raise ValueError("桌面专用入口必须引用已有且有候选的节点选择 select 组。")


def present(path: Path, lines: list[str]) -> bool:
    return path.name == DESKTOP and MARKER in lines


def check(path: Path, lines: list[str]) -> list[str]:
    active = "\n".join(line for line in lines if line.strip() and not line.lstrip().startswith(("#", ";", "//")))
    if MARKER not in lines and "adspower" not in active.lower():
        return []
    if not present(path, lines):
        return [REMOVED]
    import yaml
    try:
        document = yaml.safe_load("\n".join(lines))
        validate_upstream(document)
        if "adspower" in yaml.safe_dump(document, allow_unicode=True).lower():
            return [REMOVED]
    except (yaml.YAMLError, ValueError, TypeError, AttributeError, KeyError):
        return [REMOVED + " 专用入口结构校验失败。"]
    return []
