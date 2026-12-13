"""The one-file Windows updater that build.py writes next to each patch.

A friend double-clicks it. It finds every profile of this pack in CurseForge, writes the
patch's files into each one, removes files the pack no longer has, and reads everything back.
The patch zip rides inside the .bat as base64 after a marker line.

For tests: LIE_INSTANCES points it at a folder of profiles instead of searching the drives,
and LIE_TEST skips the "is Minecraft running" check.
"""

from __future__ import annotations

import base64

MARKER = "::LIE-PATCH-DATA::"

BAT = r"""@echo off
title __NAME__ updater __VERSION__
echo.
echo   __NAME__ updater - installs version __VERSION__
echo   ------------------------------------------------------------
echo.
set "LIE_SELF=%~f0"
powershell -NoProfile -ExecutionPolicy Bypass -Command "iex ((Get-Content -LiteralPath $env:LIE_SELF -Raw) -split '#PS-START#')[2]"
echo.
if not defined LIE_TEST pause
exit /b
#PS-START#
$ErrorActionPreference = 'Stop'
$version = '__VERSION__'
$minimum = '__MINIMUM__'
$gone = @(__GONE__)
Add-Type -AssemblyName System.IO.Compression

function Say($text, $colour = 'Gray') { Write-Host ('  ' + $text) -ForegroundColor $colour }

# Minecraft must be closed: a running game holds files open and would not load the changes.
if (-not $env:LIE_TEST -and (Get-Process javaw, java -ErrorAction SilentlyContinue)) {
  Say 'Minecraft (or another Java program) is still running.' Yellow
  Say 'Close Minecraft completely, then double-click this updater again.' Yellow
  return
}

# Where CurseForge keeps profiles: its default folder, plus any "...\minecraft\Instances" up to
# three folders deep on each drive (a custom location set in CurseForge's settings).
$roots = New-Object System.Collections.Generic.List[string]
if ($env:LIE_INSTANCES) { $roots.Add($env:LIE_INSTANCES) }
else {
  $roots.Add((Join-Path $env:USERPROFILE 'curseforge\minecraft\Instances'))
  foreach ($drive in Get-PSDrive -PSProvider FileSystem) {
    if (-not (Test-Path -LiteralPath $drive.Root)) { continue }
    foreach ($a in Get-ChildItem -LiteralPath $drive.Root -Directory -ErrorAction SilentlyContinue) {
      foreach ($b in @($a) + @(Get-ChildItem -LiteralPath $a.FullName -Directory -ErrorAction SilentlyContinue)) {
        $candidate = Join-Path $b.FullName 'minecraft\Instances'
        if (Test-Path -LiteralPath $candidate) { $roots.Add($candidate) }
      }
    }
  }
}

$profiles = @()
foreach ($root in ($roots | Select-Object -Unique)) {
  if (-not (Test-Path -LiteralPath $root)) { continue }
  foreach ($dir in Get-ChildItem -LiteralPath $root -Directory -ErrorAction SilentlyContinue) {
    $file = Join-Path $dir.FullName '__VERSION_FILE__'
    if (-not (Test-Path -LiteralPath $file)) { continue }
    try { $info = Get-Content -LiteralPath $file -Raw | ConvertFrom-Json } catch { continue }
    if ($info.name -eq '__NAME__') { $profiles += @{ Path = $dir.FullName; Name = $dir.Name; Have = $info.version } }
  }
}
if (-not $profiles) {
  Say 'No __NAME__ profile was found in CurseForge.' Red
  Say 'Import __SLUG__-__VERSION__.zip in CurseForge instead (Create Custom Profile > Import).' Red
  return
}

# The patch, carried at the end of this file after the marker line.
$text = Get-Content -LiteralPath $env:LIE_SELF -Raw
$data = [Convert]::FromBase64String((($text -split '__MARKER__')[2]).Trim())
$zip = New-Object System.IO.Compression.ZipArchive((New-Object System.IO.MemoryStream(,$data)))
# The version file goes last, so an update that stops halfway can simply be run again.
$entries = @($zip.Entries | Where-Object { $_.Name -and $_.FullName -notlike '*-patch.txt' } |
  Sort-Object { $_.FullName -eq '__VERSION_FILE_SLASH__' })

$ok = 0
foreach ($p in $profiles) {
  $name = $p.Name
  if ([version]$p.Have -gt [version]$version) {
    Say ('"' + $name + '" is already on ' + $p.Have + ', newer than this updater. Left alone.') Yellow
    continue
  }
  if ([version]$p.Have -lt [version]$minimum) {
    Say ('"' + $name + '" is on ' + $p.Have + ', too old for this update.') Yellow
    Say ('Import __SLUG__-' + $version + '.zip in CurseForge instead.') Yellow
    continue
  }
  Say ('Updating "' + $name + '" from ' + $p.Have + ' to ' + $version + ' ...')
  try {
    foreach ($entry in $entries) {
      $target = Join-Path $p.Path ($entry.FullName -replace '/', '\')
      New-Item -ItemType Directory -Force -Path (Split-Path $target -Parent) | Out-Null
      $in = $entry.Open(); $buffer = New-Object System.IO.MemoryStream; $in.CopyTo($buffer); $in.Close()
      $bytes = $buffer.ToArray()
      [System.IO.File]::WriteAllBytes($target, $bytes)
      if ([Convert]::ToBase64String([System.IO.File]::ReadAllBytes($target)) -ne [Convert]::ToBase64String($bytes)) {
        throw ($entry.FullName + ' did not write correctly')
      }
    }
    foreach ($g in $gone) {
      $target = Join-Path $p.Path $g
      if (Test-Path -LiteralPath $target -PathType Leaf) { Remove-Item -LiteralPath $target -Force }
    }
    Say ('Done: "' + $name + '" is now on ' + $version + ' (' + $entries.Count + ' files checked).') Green
    $ok++
  } catch {
    Say ('"' + $name + '" was not updated: ' + $_.Exception.Message) Red
    Say 'Close Minecraft and CurseForge, then run this again.' Red
  }
}
if ($ok) { Say ('Start Minecraft. The window title should say ' + $version + '.') Green }
return
#PS-START#
"""


def make(name: str, slug: str, version: str, minimum: str, version_file: str, patch: bytes, gone: list[str]) -> bytes:
    quoted = ", ".join("'" + g.replace("/", "\\").replace("'", "''") + "'" for g in gone)
    body = BAT
    for key, value in {
        "__NAME__": name, "__SLUG__": slug, "__VERSION__": version, "__MINIMUM__": minimum,
        "__VERSION_FILE__": version_file.replace("/", "\\"), "__VERSION_FILE_SLASH__": version_file,
        "__GONE__": quoted, "__MARKER__": MARKER,
    }.items():
        body = body.replace(key, value)
    data = base64.b64encode(patch).decode("ascii")
    lines = [data[i:i + 76] for i in range(0, len(data), 76)]
    text = body + "\n" + MARKER + "\n" + "\n".join(lines) + "\n"
    return text.replace("\n", "\r\n").encode("ascii")  # cmd.exe needs CRLF
