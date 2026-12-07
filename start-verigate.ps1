param(
    [string]$PythonPath = '',
    [ValidateRange(1, 65535)][int]$Port = 8765
)

$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot

$candidates = @()
if ($PythonPath) {
    if (-not (Test-Path -LiteralPath $PythonPath -PathType Leaf)) {
        throw "Python executable not found: $PythonPath"
    }
    $candidates += @{ File = (Resolve-Path -LiteralPath $PythonPath).Path; Args = @() }
}
$venvPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (Test-Path -LiteralPath $venvPython -PathType Leaf) {
    $candidates += @{ File = $venvPython; Args = @() }
}
$pythonCommand = Get-Command python -ErrorAction SilentlyContinue
if ($pythonCommand) {
    $candidates += @{ File = $pythonCommand.Source; Args = @() }
}
$pyCommand = Get-Command py -ErrorAction SilentlyContinue
if ($pyCommand) {
    $candidates += @{ File = $pyCommand.Source; Args = @('-3') }
}

$selected = $null
foreach ($candidate in $candidates) {
    $candidateArgs = [string[]]$candidate.Args
    $versionText = (& $candidate.File @candidateArgs --version 2>&1 | Out-String).Trim()
    if ($LASTEXITCODE -eq 0 -and $versionText -match 'Python\s+(\d+)\.(\d+)') {
        $major = [int]$Matches[1]
        $minor = [int]$Matches[2]
        if ($major -gt 3 -or ($major -eq 3 -and $minor -ge 11)) {
            $selected = $candidate
            break
        }
    }
}

if (-not $selected) {
    throw 'Python 3.11+ was not found. Install it from python.org, then reopen PowerShell, or run .\start-verigate.ps1 -PythonPath C:\path\to\python.exe.'
}

Write-Host "Using $($selected.File)."
Write-Host "Wait for 'Judge console ready', then open http://127.0.0.1:$Port/ in your browser."
Write-Host 'Keep this PowerShell window open while testing. Press Ctrl+C to stop the server.'
if (-not (Test-Path -LiteralPath (Join-Path $PSScriptRoot 'node_modules\playwright'))) {
    Write-Warning 'Run npm ci in this directory before using the full offline verification button.'
}
$selectedArgs = [string[]]$selected.Args
& $selected.File @selectedArgs judge_console.py --port $Port
if ($LASTEXITCODE -ne 0) {
    throw "Judge console exited with code $LASTEXITCODE. If port $Port is already in use, stop the other server or pass -Port 8766."
}
