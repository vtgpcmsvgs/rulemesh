"""Protect chat media and app traffic from earlier proxy/reject fallbacks."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_rules
import check_common_routes as routes
import wechat_qq_direct as chat


class ChatDirectTests(unittest.TestCase):
    def test_script_replacing_rules_keeps_chat_direct_and_unrelated_settings(self):
        if not shutil.which("node"):
            self.skipTest("Node.js is needed to execute the FlClash extension")
        original = "function main(c) { c.rules = ['DOMAIN,relay.example,Upstream', 'MATCH,GLOBAL']; c.listeners = [{port:12345}]; return c; }\n"
        script = chat.protect_script(original, chat.source_rules())
        self.assertEqual(chat.protect_script(script, chat.source_rules()), script)
        runner = "const vm=require('node:vm');const fs=require('node:fs');const input=JSON.parse(fs.readFileSync(0,'utf8'));const context=vm.createContext({});vm.runInContext(input.script,context);process.stdout.write(JSON.stringify(context.main(input.config)));"
        completed = subprocess.run(["node", "-e", runner], input=json.dumps({"script": script, "config": {"dns": {"nameserver": ["https://doh.pub/dns-query"], "fake-ip-filter": ["+.lan"]}}}), text=True, capture_output=True, timeout=15, check=True)
        doc = json.loads(completed.stdout)
        lines = ["rules:"] + ["  - " + rule for rule in doc["rules"]]
        self.assertEqual(routes.route(lines, "arbitrary.example", "WeChatAppEx.exe")[0], "DIRECT")
        self.assertEqual(routes.route(lines, "imgcache.gtimg.cn", "browser")[0], "DIRECT")
        self.assertEqual(routes.route(lines, "relay.example", "browser")[0], "Upstream")
        self.assertEqual(routes.route(lines, "other.example", "browser")[0], "GLOBAL")
        self.assertEqual(doc["listeners"], [{"port": 12345}])
        self.assertEqual(doc["dns"]["nameserver"], ["https://doh.pub/dns-query"])
        self.assertIn("+.qq.com", doc["dns"]["fake-ip-filter"])
        self.assertIn("+.gtimg.com", doc["dns"]["fake-ip-filter"])
        self.assertEqual(len(doc["rules"]), len(set(doc["rules"])))
        for invalid in (script.replace(chat.SCRIPT_END, ""), script + "// unexpected code\n"):
            with self.assertRaises(ValueError):
                chat.protect_script(invalid, chat.source_rules())

    def test_guard_rejects_late_proxy_target_missing_provider_or_fake_ip_gap(self):
        path = ROOT / "docs/examples/mihomo-public.yaml"
        text = path.read_text("utf-8")
        self.assertEqual(chat.check(path, text.splitlines()), [])
        direct = "  - RULE-SET,direct_wechat_qq,DIRECT\n"
        for changed in (text.replace(direct, direct.replace("DIRECT", "GLOBAL")),
                        text.replace(direct, "").replace("  - RULE-SET,us_ai,海外AI/中转站", "  - RULE-SET,us_ai,海外AI/中转站\n" + direct.rstrip()),
                        text.replace("direct/wechat_qq_direct.yaml", "direct/unknown.yaml"),
                        text.replace('    - "+.qq.com"\n', "")):
            with self.subTest(change=len(changed)):
                self.assertTrue(chat.check(path, changed.splitlines()))

    def test_surge_real_ip_guard_covers_both_apex_and_subdomains(self):
        path = ROOT / "docs/examples/surge-public.conf"
        text = path.read_text("utf-8")
        self.assertEqual(chat.check(path, text.splitlines()), [])
        for entry in ("qq.com, ", "*.qq.com, ", "*.gtimg.com, "):
            self.assertTrue(chat.check(path, text.replace(entry, "", 1).splitlines()))

    def test_social_rules_cover_qq_images_before_a_proxy_fallback(self):
        rules = build_rules.build_source(ROOT / "rules/direct/cn_social_direct.list").outputs["surge_rules"]
        for host in ("gchat.qpic.cn", "gxh.vip.qq.com", "weixin110.qq.com",
                     "p.qlogo.cn", "imgcache.gtimg.cn", "wx.gtimg.com", "web.imqq.com",
                     "wxapp.tc.qq.com", "res.wx.qq.com", "support.wechat.com"):
            with self.subTest(host=host):
                self.assertTrue(any(routes.matches(rule, host, "") for rule in rules))

    def test_chat_app_traffic_precedes_ai_but_other_apps_keep_ai_routing(self):
        lines = (ROOT / "docs/examples/mihomo-public.yaml").read_text("utf-8").splitlines()
        for app in ("Weixin.exe", "WeChat.exe", "WeChatAppEx.exe", "QQ.exe", "QQNT.exe",
                    "com.tencent.mm", "com.tencent.mobileqq"):
            for network in ("tcp", "udp"):
                with self.subTest(app=app, network=network):
                    self.assertEqual(routes.route(lines, "chatgpt.com", app, network)[0], "DIRECT")
        self.assertEqual(routes.route(lines, "chatgpt.com", "browser")[1], "us_ai")

    def test_unknown_and_ip_only_media_remain_direct_without_cloud_wide_bypass(self):
        lines = (ROOT / "docs/examples/mihomo-public.yaml").read_text("utf-8").splitlines()
        for host in ("", "203.0.113.8", "shared-cdn.example"):
            for app in ("Weixin.exe", "WeChatAppEx.exe", "QQ.exe"):
                with self.subTest(host=host, app=app):
                    self.assertEqual(routes.route(lines, host, app)[0], "DIRECT")
        rules = chat.source_rules()
        for host in ("unrelated.tencentcloud.com", "qpic.cn.example.org", "notqq.com", "gemini.google.com"):
            self.assertFalse(any(routes.matches(rule, host, "browser") for rule in rules))


if __name__ == "__main__":
    unittest.main()
