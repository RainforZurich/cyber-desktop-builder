$ErrorActionPreference = 'SilentlyContinue'
$t = Get-ScheduledTask -TaskName 'RunningAppsCollector'
if ($t -and $t.State -ne 'Running') {
    Start-ScheduledTask -TaskName 'RunningAppsCollector'
}
