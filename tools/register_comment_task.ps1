param(
  [Parameter(Mandatory=$true)]
  [string]$MetaPath
)

$ErrorActionPreference = "Stop"
$metaFile = (Resolve-Path $MetaPath).Path
$meta = Get-Content $metaFile -Raw -Encoding UTF8 | ConvertFrom-Json

if (-not $meta.publish_at) {
  throw "publish_meta.json does not define 'publish_at'."
}

$publishTime = [DateTimeOffset]::Parse($meta.publish_at).LocalDateTime
$commentTime = $publishTime.AddMinutes(2)
$taskName = "NeuLaBan_AutoComment_$($meta.episode_id)"
$py = "C:\Users\AN\AppData\Local\Programs\Python\Python312\python.exe"
$script = Join-Path (Split-Path $PSScriptRoot -Parent) "tools\youtube_publish.py"

$action = New-ScheduledTaskAction -Execute $py -Argument "`"$script`" --meta `"$metaFile`" --comment-only"
$trigger = New-ScheduledTaskTrigger -Once -At $commentTime
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries

Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Force | Out-Null
Write-Output "Registered Windows Scheduled Task '$taskName' at $($commentTime.ToString('yyyy-MM-dd HH:mm:ss'))"
