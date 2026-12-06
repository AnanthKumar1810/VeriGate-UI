param([string]$Ffmpeg = '')
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$work = Join-Path $root 'work\demo'
New-Item -ItemType Directory -Path $work -Force | Out-Null
if (-not $Ffmpeg) {
  $command = Get-Command ffmpeg -ErrorAction SilentlyContinue
  if ($command) { $Ffmpeg = $command.Source }
  else {
    $bundled = Join-Path (Split-Path (Split-Path $root -Parent) -Parent) 'work\ffmpeg-converter.exe'
    if (Test-Path $bundled) { $Ffmpeg = $bundled }
  }
}
if (-not $Ffmpeg -or -not (Test-Path $Ffmpeg)) { throw 'Install ffmpeg or pass -Ffmpeg to record and package the MP4 demo.' }
$env:DEMO_FFMPEG = $Ffmpeg
$pwCache = Join-Path $work 'playwright-cache'
$pwFfmpeg = Join-Path $pwCache 'ffmpeg-1011\ffmpeg-win64.exe'
New-Item -ItemType Directory -Path (Split-Path $pwFfmpeg -Parent) -Force | Out-Null
if ((Resolve-Path $Ffmpeg).Path -ne $pwFfmpeg) { Copy-Item -LiteralPath $Ffmpeg -Destination $pwFfmpeg -Force }
$env:PLAYWRIGHT_BROWSERS_PATH = $pwCache
Get-ChildItem -LiteralPath $work -Filter '*.webm' -ErrorAction SilentlyContinue | Remove-Item -Force
& (Join-Path $PSScriptRoot 'narrate-demo.ps1') -ProjectRoot $root -WorkDir $work
$env:DEMO_WORK = $work
node (Join-Path $PSScriptRoot 'record-demo.cjs')
if ($LASTEXITCODE -ne 0) { throw 'Browser demonstration recording failed.' }
$timing = Get-Content (Join-Path $work 'narration-timing.json') -Raw | ConvertFrom-Json
$inputs = @(); foreach($segment in $timing.segments){$inputs += @('-i',$segment.wav)}
$audioFilter = for($i=1;$i -le $timing.segments.Count;$i++){"[$i`:a]"}; $audioFilter = ($audioFilter -join '') + "concat=n=$($timing.segments.Count):v=0:a=1[aout]"
$filter = "[0:v]trim=start=14,setpts=PTS-STARTPTS,tpad=start_duration=2:start_mode=clone[v];$audioFilter"
$video = Get-ChildItem -LiteralPath $work -Filter '*.webm' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
$destination = Join-Path $PSScriptRoot 'VeriGate-UI-Demo.mp4'
& $Ffmpeg -hide_banner -loglevel error -y -i $video.FullName @inputs -filter_complex $filter -map '[v]' -map '[aout]' -c:v libx264 -preset medium -crf 22 -pix_fmt yuv420p -c:a aac -b:a 128k -shortest -movflags +faststart $destination
if ($LASTEXITCODE -ne 0) { throw 'MP4 encoding failed.' }
$duration = [Math]::Round($timing.total_speech_seconds,1)
Write-Output "Created $destination; the opening video delay is replaced by a two-second title hold, aligned to narration. Inspect duration and playback before delivery."
