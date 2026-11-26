param()
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$requestData = [Console]::In.ReadToEnd() | ConvertFrom-Json
$deadline = [Threading.CancellationTokenSource]::new()
$deadline.CancelAfter([Math]::Min(10000, [int]$requestData.budgetMs))
$client = $null
$request = $null
$response = $null
try {
    $handler = [Net.Http.SocketsHttpHandler]::new()
    $handler.UseProxy = $false
    $handler.AllowAutoRedirect = $false
    $handler.ConnectTimeout = [TimeSpan]::FromSeconds(3)
    if ($requestData.pipe) {
        Add-Type -TypeDefinition @'
using System;
using System.IO;
using System.IO.Pipes;
using System.Net.Http;
using System.Threading;
using System.Threading.Tasks;
public static class RuleMeshProviderPipe {
    public static void Configure(SocketsHttpHandler handler, string name) {
        handler.ConnectCallback = async (context, token) => {
            var pipe = new NamedPipeClientStream(".", name, PipeDirection.InOut, PipeOptions.Asynchronous);
            try { await pipe.ConnectAsync(token); return pipe; }
            catch { pipe.Dispose(); throw; }
        };
    }
}
'@
        [RuleMeshProviderPipe]::Configure($handler, [string]$requestData.pipe)
    }
    $client = [Net.Http.HttpClient]::new($handler)
    $client.Timeout = [Threading.Timeout]::InfiniteTimeSpan
    $client.MaxResponseContentBufferSize = 20971520
    $request = [Net.Http.HttpRequestMessage]::new([Net.Http.HttpMethod]::Get, [uri]$requestData.endpoint)
    if ($requestData.secret) {
        $request.Headers.Authorization = [Net.Http.Headers.AuthenticationHeaderValue]::new('Bearer', [string]$requestData.secret)
    }
    $response = $client.SendAsync($request, [Net.Http.HttpCompletionOption]::ResponseContentRead, $deadline.Token).GetAwaiter().GetResult()
    $response.EnsureSuccessStatusCode() | Out-Null
    $response.Content.ReadAsStringAsync($deadline.Token).GetAwaiter().GetResult()
}
catch { exit 1 }
finally {
    if ($null -ne $response) { $response.Dispose() }
    if ($null -ne $request) { $request.Dispose() }
    if ($null -ne $client) { $client.Dispose() }
    $deadline.Dispose()
}
