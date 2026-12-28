# Launcher.ps1 - Interactive menu for Planet Crafter save tools
# Place this in the same folder as your .py scripts.
# Default save folder: %USERPROFILE%\AppData\LocalLow\MijuGames\Planet Crafter

$ErrorActionPreference = "Stop"
$DefaultSaveDir = Join-Path $env:USERPROFILE "AppData\LocalLow\MijuGames\Planet Crafter"

function Get-PythonCmd {
    if (Get-Command python -ErrorAction SilentlyContinue) { return "python" }
    if (Get-Command py -ErrorAction SilentlyContinue) { return "py" }
    throw "Python 3.8+ was not found on PATH."
}

function Prompt-Path([string]$Label, [string]$DefaultDir = $DefaultSaveDir, [switch]$AllowEmpty) {
    while ($true) {
        $val = Read-Host "$Label (default folder: $DefaultDir)"
        if ([string]::IsNullOrWhiteSpace($val)) {
            if ($AllowEmpty) { return "" }
            Write-Host "Please enter a file or folder path." -ForegroundColor Yellow
            continue
        }
        $trimmed = $val.Trim('"')
        if (-not [System.IO.Path]::IsPathRooted($trimmed) -and (Test-Path (Join-Path $DefaultDir $trimmed))) {
            return (Join-Path $DefaultDir $trimmed)
        }
        return $trimmed
    }
}

# New files without a full path go next to the scripts, not into the save folder.
function Prompt-NewFile([string]$Label) {
    while ($true) {
        $val = (Read-Host "$Label (scripts folder unless you give a full path)").Trim().Trim('"')
        if ([string]::IsNullOrWhiteSpace($val)) {
            Write-Host "Please enter a file name." -ForegroundColor Yellow
            continue
        }
        if (-not $val.EndsWith(".json")) { $val += ".json" }
        if ([System.IO.Path]::IsPathRooted($val)) { return $val }
        return (Join-Path $PSScriptRoot $val)
    }
}

function Invoke-PyScript([string]$ScriptName, [string[]]$ScriptArgs) {
    $py = Get-PythonCmd
    $scriptPath = Join-Path $PSScriptRoot $ScriptName
    if (-not (Test-Path $scriptPath)) {
        Write-Host "Missing script: $scriptPath" -ForegroundColor Red
        return
    }
    Write-Host "`nRunning: $py `"$scriptPath`" $($ScriptArgs -join ' ')`n" -ForegroundColor Cyan
    & $py $scriptPath @ScriptArgs
}

:menu while ($true) {
    Write-Host "`n=== Planet Crafter Save Tools Launcher ===" -ForegroundColor Green
    Write-Host "Tip: Always work on a backup copy of your save files."
    Write-Host "1) Check / Compare saves (PlanetCrafter_Checks.py)"
    Write-Host "2) Merge two saves (merge.py)"
    Write-Host "3) List / Combine unlocks (PlanetCrafter_Unlocks.py)"
    Write-Host "4) Copy base between saves (PlanetCrafter_Copy_Base.py)"
    Write-Host "5) Tools: find / split / extract (PlanetCrafter_Tools.py)"
    Write-Host "6) Open default save folder in Explorer"
    Write-Host "7) Check / Compare saves (PlanetCrafter_Checks_v2.py)"
    Write-Host "8) Remove a base (PlanetCrafter_Remove_Base.py)"
    Write-Host "9) Restore a removed base (PlanetCrafter_Remove_Base.py)"
    Write-Host "0) Exit"

    $choice = (Read-Host "Choose an option").Trim()

    switch ($choice) {
        "1" {
            $saveA = Prompt-Path "Path to Save A (or MySave.json)"
            $saveB = Prompt-Path "Path to second save for compare/merge (or press Enter to skip)" -AllowEmpty
            $outDir = Prompt-Path "Output folder (or press Enter for current folder)" -AllowEmpty
            $extra = Read-Host "Extra flags (e.g. --for-merge --strict-distance 1.0 --reference OldSave.json, or Enter for none)"

            $argsList = @($saveA)
            if (-not [string]::IsNullOrWhiteSpace($saveB)) { $argsList += $saveB }
            if (-not [string]::IsNullOrWhiteSpace($outDir)) { $argsList += @("--out", $outDir) }
            if (-not [string]::IsNullOrWhiteSpace($extra)) { $argsList += ($extra -split '\s+') }

            Invoke-PyScript "PlanetCrafter_Checks.py" $argsList
        }
        "7" {
            $saveA = Prompt-Path "Path to Save A (or MySave.json)"
            $saveB = Prompt-Path "Path to second save for compare/merge (or press Enter to skip)" -AllowEmpty
            $outDir = Prompt-Path "Output folder (or press Enter for current folder)" -AllowEmpty
            $extra = Read-Host "Extra flags (e.g. --for-merge --strict-distance 1.0 --reference OldSave.json, or Enter for none)"

            $argsList = @($saveA)
            if (-not [string]::IsNullOrWhiteSpace($saveB)) { $argsList += $saveB }
            if (-not [string]::IsNullOrWhiteSpace($outDir)) { $argsList += @("--out", $outDir) }
            if (-not [string]::IsNullOrWhiteSpace($extra)) { $argsList += ($extra -split '\s+') }

            Invoke-PyScript "PlanetCrafter_Checks_v2.py" $argsList
        }
        "2" {
            Write-Host "Note: merge.py uses primaryFileName and secondaryFileName inside the script or command line if supported." -ForegroundColor Yellow
            $p1 = Prompt-Path "Primary save file"
            $p2 = Prompt-Path "Secondary save file"
            Invoke-PyScript "merge.py" @($p1, $p2)
        }
        "3" {
            $s1 = Prompt-Path "Save 1 path"
            $s2 = Prompt-Path "Save 2 path"
            $into = Prompt-Path "Target merged save for --into (or press Enter to skip)" -AllowEmpty
            $argsList = @($s1, $s2)
            if (-not [string]::IsNullOrWhiteSpace($into)) { $argsList += @("--into", $into) }
            Invoke-PyScript "PlanetCrafter_Unlocks.py" $argsList
        }
        "4" {
            $src = Prompt-Path "Source save"
            $dst = Prompt-Path "Destination save"
            $out = Prompt-Path "Output save filename"
            $fromP = Read-Host "Source planet (e.g. Prime, or Enter to skip)"
            $toP = Read-Host "Target planet (e.g. Humble, or Enter to skip)"
            $contents = Read-Host "Include chest contents? (y/N)"

            $argsList = @($src, $dst, $out)
            if (-not [string]::IsNullOrWhiteSpace($fromP)) { $argsList += @("--from", $fromP.Trim()) }
            if (-not [string]::IsNullOrWhiteSpace($toP)) { $argsList += @("--to", $toP.Trim()) }
            if ($contents.Trim().ToLower() -eq "y") { $argsList += "--contents" }

            Invoke-PyScript "PlanetCrafter_Copy_Base.py" $argsList
        }
        "5" {
            Write-Host "Subcommands: find <x,y,z> <saves...> | split <save> --out <dir> | extract <src> --dest <dst> --out <dir> [options]"
            $sub = Read-Host "Enter subcommand and arguments for PlanetCrafter_Tools.py"
            if (-not [string]::IsNullOrWhiteSpace($sub)) {
                Invoke-PyScript "PlanetCrafter_Tools.py" ($sub -split '\s+')
            }
        }
        "6" {
            if (Test-Path $DefaultSaveDir) {
                Start-Process explorer.exe $DefaultSaveDir
            } else {
                Write-Host "Save folder not found: $DefaultSaveDir" -ForegroundColor Yellow
            }
        }
        "8" {
            $src = Prompt-Path "Save to remove from"
            $out = Prompt-NewFile "Name for the new save"
            $planet = (Read-Host "Planet (Prime, Humble, Skeo, Selenea, Toxicity, Magnetaris, Aqualis)").Trim()
            $part = (Read-Host "Only a part? (e.g. 1/2, or Enter for all)").Trim()
            $box = (Read-Host "Box x1,x2,y1,y2,z1,z2 (or Enter for none)") -replace '\s', ''

            $argsList = @("remove", $src, $out, "--planet", $planet)
            if ($part) { $argsList += @("--part", $part) }
            if ($box) { $argsList += "--box=$box" }

            Invoke-PyScript "PlanetCrafter_Remove_Base.py" $argsList
        }
        "9" {
            $src = Prompt-Path "Save to add the pieces back to"
            $out = Prompt-NewFile "Name for the new save"
            $parts = Prompt-NewFile "The .parts.json file from the remove step"

            Invoke-PyScript "PlanetCrafter_Remove_Base.py" @("restore", $src, $out, "--parts", $parts)
        }
        "0" {
            break menu
        }
        default {
            Write-Host "Invalid choice." -ForegroundColor Yellow
        }
    }
}
