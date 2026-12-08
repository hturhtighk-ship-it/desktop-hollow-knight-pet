# Download the correct PySide6 wheels for Python 3.13 from a fast mirror.
# Selects the NEWEST compatible tag (cp39-abi3 / cp313) rather than the
# oldest link on the index page.
param(
  [string]$Mirror = 'https://mirror.nju.edu.cn/pypi/web/simple',
  [string]$Dest   = "$env:TEMP\petwheels"
)

$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path $Dest | Out-Null

# package -> regex that matches a wheel filename compatible with cp313/abi3
$wanted = @(
  @{ pkg = 'pyside6-essentials'; pat = 'pyside6_essentials-6\.12\.1-cp310-abi3-win_amd64\.whl' },
  @{ pkg = 'shiboken6';          pat = 'shiboken6-6\.12\.1-cp310-abi3-win_amd64\.whl' },
  @{ pkg = 'pillow';             pat = 'pillow-13\.0\.0-cp313-cp313-win_amd64\.whl' }
)

function Get-WheelUrl {
  param($IndexBase, $Package, $Pattern)
  $index = "$IndexBase/$Package/"
  $page = Invoke-WebRequest -Uri $index -UseBasicParsing -TimeoutSec 30
  $links = [regex]::Matches($page.Content, 'href="([^"]+\.whl)[^"]*"') |
           ForEach-Object { $_.Groups[1].Value }
  # NOTE: wrap in @() so a single result stays an array; indexing a bare
  # string in PowerShell 5.1 yields its first CHARACTER, not the whole value.
  $hits = @($links | Where-Object { $_ -match $Pattern })
  if ($hits.Count -eq 0) { return $null }
  $raw = ($hits[0] -replace '#.*$', '')
  return [System.Uri]::new([System.Uri]$index, $raw).AbsoluteUri
}

function Invoke-Download {
  param($Url, $OutFile)
  $attempt = 0
  while ($attempt -lt 4) {
    $attempt++
    try {
      $req = [System.Net.HttpWebRequest]::Create($Url)
      $req.Timeout = 30000
      $req.ReadWriteTimeout = 60000
      $resp = $req.GetResponse()
      $total = $resp.ContentLength
      $stream = $resp.GetResponseStream()
      $out = [System.IO.File]::Open($OutFile, 'Create', 'Write')
      $buf = New-Object byte[] 524288
      $got = 0
      $sw = [Diagnostics.Stopwatch]::StartNew()
      $lastReport = 0
      while ($true) {
        $n = $stream.Read($buf, 0, $buf.Length)
        if ($n -le 0) { break }
        $out.Write($buf, 0, $n)
        $got += $n
        if ($sw.ElapsedMilliseconds - $lastReport -gt 5000) {
          $lastReport = $sw.ElapsedMilliseconds
          $pct = if ($total) { [math]::Round(100.0 * $got / $total, 1) } else { 0 }
          $rate = [math]::Round($got / 1KB / [math]::Max(0.1, $sw.Elapsed.TotalSeconds), 0)
          Write-Host ("  {0,6:N1} MB / {1,6:N1} MB  ({2}%)  {3} KB/s" -f ($got/1MB), ($total/1MB), $pct, $rate)
        }
      }
      $out.Close(); $stream.Close(); $resp.Close()
      if ($total -gt 0 -and $got -lt $total) { throw "short read: $got of $total bytes" }
      Write-Host ("  DONE {0:N1} MB in {1:N0}s" -f ($got/1MB), $sw.Elapsed.TotalSeconds)
      return $true
    } catch {
      Write-Host ("  attempt {0} failed: {1}" -f $attempt, $_.Exception.Message)
      if (Test-Path $OutFile) { Remove-Item $OutFile -Force -ErrorAction SilentlyContinue }
      Start-Sleep -Seconds 3
    }
  }
  return $false
}

foreach ($w in $wanted) {
  Write-Host "=== $($w.pkg) ==="
  $url = Get-WheelUrl -IndexBase $Mirror -Package $w.pkg -Pattern $w.pat
  if (-not $url) { Write-Host "  no compatible wheel found"; exit 1 }
  $name = [System.IO.Path]::GetFileName(($url -split '#')[0])
  $out = Join-Path $Dest $name
  Write-Host "  $name"
  if (-not (Invoke-Download -Url $url -OutFile $out)) { Write-Host "  FAILED"; exit 1 }
}

Write-Host "`nAll wheels in $Dest"
Get-ChildItem $Dest | Select-Object Name, @{n='MB';e={[math]::Round($_.Length/1MB,1)}} | Format-Table -AutoSize
