# Daily visa-sponsor job scan - runs from Windows Task Scheduler, no Claude needed.
# Runs scan\daily_all.py, appends output to daily\run.log, then shows a Windows notification;
# clicking it opens today's report (daily\YYYY-MM-DD.html).
$ErrorActionPreference = "Continue"
$root   = $PSScriptRoot
$python = if ($env:JOBSCAN_PYTHON) { $env:JOBSCAN_PYTHON } else { "python" }  # full path if python is not on PATH
$today  = Get-Date -Format "yyyy-MM-dd"
$log    = Join-Path $root "daily\run.log"
$report = Join-Path $root "daily\$today.html"

$env:PYTHONIOENCODING = "utf-8"
Set-Location (Join-Path $root "scan")
"===== $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') =====" | Out-File $log -Append -Encoding utf8
$out = & $python daily_all.py 2>&1 | Out-String
$code = $LASTEXITCODE
$out | Out-File $log -Append -Encoding utf8

function Show-Toast($title, $body, $target) {
    try {
        [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
        [Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null
        $esc = { param($s) [Security.SecurityElement]::Escape($s) }
        $uri = ([Uri]$target).AbsoluteUri
        $lines = ($body -split "`n" | Where-Object { $_.Trim() } | Select-Object -First 4 | ForEach-Object { "<text>$(& $esc $_)</text>" }) -join ""
        $xml = New-Object Windows.Data.Xml.Dom.XmlDocument
        $xml.LoadXml("<toast activationType='protocol' launch='$uri' duration='long'><visual><binding template='ToastGeneric'><text>$(& $esc $title)</text>$lines</binding></visual><actions><action content='Open report' activationType='protocol' arguments='$uri'/></actions></toast>")
        $app = '{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\WindowsPowerShell\v1.0\powershell.exe'
        [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($app).Show([Windows.UI.Notifications.ToastNotification]::new($xml))
    } catch {
        "toast failed: $_" | Out-File $log -Append -Encoding utf8
    }
}

if ($code -ne 0 -or -not (Test-Path $report)) {
    Show-Toast "Job scan failed" "The daily scan hit an error. Open the log for details." $log
    exit 1
}
$summary = Get-Content (Join-Path $root "daily\summary.txt") -Raw -Encoding utf8
Show-Toast "Job scan $today" $summary $report
