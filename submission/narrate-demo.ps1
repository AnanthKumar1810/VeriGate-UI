param(
  [string]$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path,
  [string]$WorkDir = (Join-Path $env:TEMP 'verigate-demo-narration')
)
$ErrorActionPreference = 'Stop'
$manifestPath = Join-Path $PSScriptRoot 'demo-narration.json'
$manifest = Get-Content -LiteralPath $manifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
New-Item -ItemType Directory -Path $WorkDir -Force | Out-Null
Add-Type -AssemblyName System.Speech
$synth = [System.Speech.Synthesis.SpeechSynthesizer]::new()
$voice = $synth.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Name -eq $manifest.voice } | Select-Object -First 1
if (-not $voice) { throw "Required Windows voice '$($manifest.voice)' is not installed." }
$synth.SelectVoice($manifest.voice)
$synth.Rate = -1
$results = @()
foreach ($segment in $manifest.segments) {
  $wav = Join-Path $WorkDir ($segment.id + '.wav')
  $synth.SetOutputToWaveFile($wav)
  $synth.Speak($segment.speech)
  $synth.SetOutputToNull()
  $header = [System.IO.File]::ReadAllBytes($wav)[0..43]
  $channels = [BitConverter]::ToUInt16($header, 22)
  $sampleRate = [BitConverter]::ToUInt32($header, 24)
  $bitsPerSample = [BitConverter]::ToUInt16($header, 34)
  $duration = [Math]::Ceiling(((Get-Item -LiteralPath $wav).Length - 44) / ($sampleRate * $channels * $bitsPerSample / 8.0) * 10) / 10
  $results += [pscustomobject]@{ id=$segment.id; chapter=$segment.chapter; caption=$segment.caption; speech=$segment.speech; wav=$wav; duration_seconds=$duration }
}
$synth.Dispose()
$total = ($results | Measure-Object -Property duration_seconds -Sum).Sum
$output = [pscustomobject]@{voice=$manifest.voice; language=$manifest.language; total_speech_seconds=$total; segments=$results}
$output | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $WorkDir 'narration-timing.json') -Encoding UTF8
Write-Output "Narration generated: $([Math]::Round($total,1)) seconds across $($results.Count) segments."
if ($total -gt 165) { throw "Narration alone is $total seconds; reduce it before producing the under-three-minute demo." }
