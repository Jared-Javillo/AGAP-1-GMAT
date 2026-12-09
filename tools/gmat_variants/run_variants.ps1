# Run the GMAT variant scripts, three at a time, and report which finished.
# usage: powershell -File run_variants.ps1 [-Max 3] [-Pattern 'AGAP1_VAR_E*_HUB.script'] [-Folder 06_Baseline_v2]
param([int]$Max = 3, [string]$Pattern = "AGAP1_VAR_*.script", [string]$Folder = "04_Robustness_checks", [string]$GmatRoot = $env:GMAT_ROOT)
if (-not $GmatRoot) { throw "Set -GmatRoot or the GMAT_ROOT environment variable to the GMAT R2026a folder (the one with bin\GmatConsole.exe)." }
$g = $GmatRoot
$t = Join-Path $PSScriptRoot "..\..\gmat_scripts\$Folder"
$logs = "$env:TEMP\gmat_var_logs"; New-Item -ItemType Directory -Force $logs | Out-Null
$scripts = Get-ChildItem "$t\$Pattern" | Sort-Object Name
$queue = [System.Collections.Queue]::new(); $scripts | ForEach-Object { $queue.Enqueue($_) }
$running = @{}; $done = @()
while ($queue.Count -gt 0 -or $running.Count -gt 0) {
  while ($queue.Count -gt 0 -and $running.Count -lt $Max) {
    $s = $queue.Dequeue(); $log = "$logs\$($s.BaseName).log"
    $p = Start-Process -FilePath "$g\bin\GmatConsole.exe" -ArgumentList @("--run", "`"$($s.FullName)`"") -WorkingDirectory "$g\bin" `
         -RedirectStandardOutput $log -NoNewWindow -PassThru
    $running[$s.BaseName] = @{ proc = $p; log = $log; start = Get-Date }
  }
  Start-Sleep -Seconds 5
  foreach ($k in @($running.Keys)) {
    if ($running[$k].proc.HasExited) {
      $ok = (Select-String -Path $running[$k].log -Pattern "Mission run completed" -Quiet)
      $secs = [int]((Get-Date) - $running[$k].start).TotalSeconds
      $done += "{0,-28} {1,-8} {2,4}s" -f $k, $(if ($ok) { "OK" } else { "FAILED" }), $secs
      $running.Remove($k)
    }
  }
}
$done
