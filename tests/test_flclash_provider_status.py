"""机场状态不能把下载成功、缓存或过期健康记录冒充节点存活。"""
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import uuid
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import flclash_provider_status as status
import check_private_subscriptions as subscriptions


class ProviderStatusTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime.now(timezone.utc)

    def node(self, age=1, delay=20, alive=True):
        return {'name': '私密节点', 'alive': alive,
                'history': [{'time': (self.now - timedelta(seconds=age)).isoformat(), 'delay': delay}]}

    def test_recent_success_requires_alive_delay_and_latest_fresh_timestamp(self):
        self.assertEqual(status.node_health(self.node(), 300, self.now), 'alive')
        for node in (self.node(age=601), self.node(age=-1), {'history': []},
                     {'history': [{'time': '错误', 'delay': 20}], 'alive': True}):
            self.assertEqual(status.node_health(node, 300, self.now), 'unknown')
        self.assertEqual(status.node_health(self.node(age=900), 600, self.now), 'alive')
        self.assertEqual(status.node_health(self.node(delay=0), 300, self.now), 'failed')
        self.assertEqual(status.node_health(self.node(alive=False), 300, self.now), 'failed')
        node = self.node()
        node['history'].insert(0, {'time': self.now.isoformat(), 'delay': 0})
        self.assertEqual(status.node_health(node, 300, self.now), 'failed')
        self.assertEqual(status.node_health(self.node(), 0, self.now), 'unknown')

    def test_placeholders_excluded_and_unknown_not_counted_as_failed(self):
        nodes = [self.node(), self.node(age=1000), self.node(delay=0), {'name': '剩余流量 1GB'}]
        self.assertEqual(status.health_summary(nodes, 300, '^剩余流量', self.now),
                         {'loaded': 3, 'recent_alive': 1, 'recent_failed': 1, 'unknown': 1})

    def test_only_explicit_controller_is_used(self):
        self.assertIsNone(status.runtime_request({'mixed-port': 7890}))
        with patch.object(status.subprocess, 'run', side_effect=AssertionError('不能发送请求')):
            self.assertEqual(status.read_runtime({}, 0), (None, '未配置控制器'))
        self.assertEqual(status.runtime_request({'external-controller': '0.0.0.0:9090'})['endpoint'],
                         'http://127.0.0.1:9090/providers/proxies')
        self.assertEqual(status.runtime_request({'external-controller-pipe': r'\\.\pipe\mihomo'})['pipe'], 'mihomo')
        for controller in ('http://user:secret@localhost:9090', 'localhost:9090/healthcheck', 'localhost:9090\n'):
            with self.assertRaises(ValueError):
                status.runtime_request({'external-controller': controller})

    @unittest.skipUnless(os.name == 'nt' and shutil.which('pwsh'), '命名管道集成检查需要 Windows PowerShell 7')
    def test_named_pipe_transport_reads_single_http_snapshot(self):
        pipe = 'rulemesh-test-' + uuid.uuid4().hex
        # 用真实异步命名管道确认 ConnectCallback 可编译并能传输 HTTP，避免只测拼接参数。
        server_script = r'''
$deadline = [Threading.CancellationTokenSource]::new(15000)
$pipe = [IO.Pipes.NamedPipeServerStream]::new('PIPE_NAME', [IO.Pipes.PipeDirection]::InOut, 1, [IO.Pipes.PipeTransmissionMode]::Byte, [IO.Pipes.PipeOptions]::Asynchronous)
try {
    [Console]::WriteLine('READY')
    $pipe.WaitForConnectionAsync($deadline.Token).GetAwaiter().GetResult()
    $buffer = [byte[]]::new(4096)
    $text = ''
    while (-not $text.Contains("`r`n`r`n")) {
        $size = $pipe.ReadAsync($buffer, 0, $buffer.Length, $deadline.Token).GetAwaiter().GetResult()
        if ($size -eq 0) { throw 'Incomplete request' }
        $text += [Text.Encoding]::ASCII.GetString($buffer, 0, $size)
    }
    if (-not $text.StartsWith('GET /providers/proxies HTTP/1.1')) { throw 'Unexpected method or path' }
    $body = '{"providers":{}}'
    $response = [Text.Encoding]::ASCII.GetBytes("HTTP/1.1 200 OK`r`nContent-Type: application/json`r`nContent-Length: " + $body.Length + "`r`nConnection: close`r`n`r`n" + $body)
    $pipe.WriteAsync($response, 0, $response.Length, $deadline.Token).GetAwaiter().GetResult()
} finally { $pipe.Dispose(); $deadline.Dispose() }
'''.replace('PIPE_NAME', pipe)
        server = subprocess.Popen([shutil.which('pwsh'), '-NoProfile', '-Command', server_script],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            self.assertEqual(server.stdout.readline().strip(), 'READY')
            data, state = status.read_runtime({'external-controller-pipe': '\\\\.\\pipe\\' + pipe},
                                              status.time.monotonic() + 12)
            self.assertEqual((data, state), ({}, '已读取近期历史'))
            server.communicate(timeout=5)
            self.assertEqual(server.returncode, 0)
        finally:
            if server.poll() is None:
                server.kill()
            server.communicate()

    def test_runtime_drift_stops_controller_and_output_never_contains_private_values(self):
        fixture = '''proxy-providers:
  airport:
    type: http
    proxy: DIRECT
    url: https://example.com/private-token
    health-check:
      interval: 300
proxy-groups:
  - name: 👋 手动切换
    type: select
    use: [airport]
    exclude-filter: ^剩余流量
'''
        def fetch(providers, deadline):
            return [{'name': 'airport', 'status': 200, 'body': 'proxies: [{name: 私密节点, type: ss}]',
                     'userinfo': 'total=100; upload=1; download=2; expire=0'}]
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            for name in subscriptions.PROFILE_NAMES:
                (directory / name).write_text(fixture, 'utf-8')
            runtime = directory / 'runtime.yaml'
            runtime.write_text(fixture.replace('private-token', 'changed-token'), 'utf-8')
            def reader(*args):
                raise AssertionError('清单漂移不得读取控制器')
            report, passed = status.run(directory, runtime, fetch=fetch, reader=reader)
            self.assertTrue(passed)
            self.assertEqual(report['runtime'], '运行配置订阅清单漂移')
            self.assertIsNone(report['providers'][0]['recent_alive'])
            self.assertEqual(report['providers'][0]['status'], '存活未确认')
            for output in (status.render(report), json.dumps(report, ensure_ascii=False)):
                for secret in ('private-token', 'changed-token', '私密节点', 'example.com'):
                    self.assertNotIn(secret, output)
            runtime.write_text(fixture, 'utf-8')
            report, _ = status.run(directory, runtime, fetch=fetch,
                                   reader=lambda *args: ({'airport': {'proxies': [self.node()]}}, '已读取近期历史'))
            self.assertEqual(report['providers'][0]['recent_alive'], 1)
            self.assertEqual(report['providers'][0]['status'], '当前可用')
