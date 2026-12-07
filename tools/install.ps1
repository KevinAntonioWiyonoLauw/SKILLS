<#
.SYNOPSIS
    Pasang koleksi skill ini ke OpenCode. Windows PowerShell 5.1+.

.DESCRIPTION
    Tidak butuh Python, Node, atau jq. Memakai ConvertFrom-Json bawaan
    Windows. Selalu membuat cadangan sebelum menulis, dan menolak berkas
    config yang memuat komentar (menulis ulang JSON akan menghapusnya).

.EXAMPLE
    irm https://<user>.github.io/<repo>/tools/install.ps1 | iex

.EXAMPLE
    .\install.ps1 -Url https://<user>.github.io/<repo>/skills/

.EXAMPLE
    .\install.ps1 -Project -DryRun

.EXAMPLE
    .\install.ps1 -Remove
#>
[CmdletBinding()]
param(
    [string] $Url,
    [string] $Source,
    [string] $Config,
    [switch] $Project,
    [switch] $Remove,
    [switch] $Print,
    [switch] $DryRun
)

$ErrorActionPreference = 'Stop'
try { [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch { }

# Delegasi ke install.py bila Python tersedia: menu, deteksi pembaruan, dan
# perbaikan hanya ada di sana. Skrip ini tetap berdiri sendiri tanpa Python.
if ($env:SKILLS_NO_DELEGATE -ne '1' -and $PSCommandPath) {
    $py = Get-Command python -ErrorAction SilentlyContinue
    if (-not $py) { $py = Get-Command python3 -ErrorAction SilentlyContinue }
    $sibling = Join-Path (Split-Path -Parent $PSCommandPath) 'install.py'
    if ($py -and (Test-Path $sibling)) {
        $env:SKILLS_NO_DELEGATE = '1'
        $fwd = @()
        if ($Url)     { $fwd += @('--url', $Url) }
        if ($Source)  { $fwd += @('--source', $Source) }
        if ($Config)  { $fwd += @('--config', $Config) }
        if ($Project) { $fwd += '--project' }
        if ($Remove)  { $fwd += '--remove' }
        if ($Print)   { $fwd += '--print' }
        if ($DryRun)  { $fwd += '--dry-run' }
        & $py.Source $sibling @fwd
        exit $LASTEXITCODE
    }
}

# ---------------------------------------------------------------- keluaran

function Write-Step($label, $value) {
    Write-Host ("{0,-9}: " -f $label) -NoNewline
    Write-Host $value
}

function Write-Detail($text) {
    Write-Host ("{0,-9}  {1}" -f '', $text)
}

function Fail($message) {
    Write-Host ""
    Write-Host "DITOLAK: " -ForegroundColor Red -NoNewline
    Write-Host $message
    exit 2
}

# ---------------------------------------------------------------- config

function Get-GlobalConfigPath {
    $xdg = $env:XDG_CONFIG_HOME
    $bases = @()
    if ($xdg) { $bases += (Join-Path $xdg 'opencode') }
    $bases += (Join-Path $HOME '.config/opencode')
    foreach ($b in $bases) {
        foreach ($n in @('opencode.json', 'opencode.jsonc')) {
            $p = Join-Path $b $n
            if (Test-Path $p) { return $p }
        }
    }
    return (Join-Path $bases[0] 'opencode.json')
}

function Get-ProjectConfigPath {
    $cwd = (Get-Location).Path
    $candidates = @(
        (Join-Path $cwd 'opencode.json'),
        (Join-Path $cwd 'opencode.jsonc'),
        (Join-Path $cwd '.opencode/opencode.json'),
        (Join-Path $cwd '.opencode/opencode.jsonc')
    )
    foreach ($p in $candidates) { if (Test-Path $p) { return $p } }
    return $candidates[0]
}

function Read-Config($path) {
    if (-not (Test-Path $path)) { return @{} }
    $text = [IO.File]::ReadAllText($path)
    if ([string]::IsNullOrWhiteSpace($text)) { return @{} }
    try {
        $obj = $text | ConvertFrom-Json
    }
    catch {
        Fail ("{0} tidak bisa dibaca sebagai JSON bersih. " -f $path) `
             "Kemungkinan berisi komentar atau koma menggantung.`n" +
             "Tambahkan manual:`n`n" +
             (ConvertTo-Json @{ skills = @($script:Entry) } -Depth 20)
    }
    if ($null -eq $obj) { return @{} }
    if ($obj -isnot [pscustomobject]) {
        Fail "$path bukan objek JSON"
    }
    # OrderedDictionary: urutan kunci config pengguna tidak boleh berubah
    $hash = [ordered]@{}
    foreach ($p in $obj.PSObject.Properties) { $hash[$p.Name] = $p.Value }
    return $hash
}

function Write-Config($path, $data) {
    $dir = Split-Path -Parent $path
    if ($dir -and -not (Test-Path $dir)) {
        New-Item -ItemType Directory -Force -Path $dir | Out-Null
    }
    $json = ConvertTo-Json $data -Depth 20
    $json = Format-Json $json
    $utf8 = New-Object System.Text.UTF8Encoding($false)
    [IO.File]::WriteAllText($path, $json + "`n", $utf8)
}

function Format-Json($json) {
    # PowerShell 5.1 memakai spasi ganda setelah titik dua dan indentasi lebar.
    $json = $json -replace '":\s{2,}"', '": "'
    return $json
}

function Backup-Config($path) {
    $stamp = Get-Date -Format 'yyyyMMddTHHmmss'
    $dest = "$path.bak-$stamp"
    Copy-Item $path $dest -Force
    return (Split-Path -Leaf $dest)
}

# ---------------------------------------------------------------- sumber

function Normalise($entry) {
    $s = [string]$entry
    $s = $s.Trim()
    if ($s -notmatch '^(https?)://') { $s = $s.Replace('\', '/') }
    return $s.TrimEnd('/')
}

function Get-DefaultSource {
    if ($PSCommandPath) {
        $root = Split-Path -Parent (Split-Path -Parent $PSCommandPath)
        $cand = Join-Path $root 'skills'
        if (Test-Path $cand) { return $cand }
    }
    return $null
}

function Test-Source($src) {
    if ($src -match '^(https?)://') {
        $indexUrl = (Normalise $src) + '/index.json'
        try {
            $resp = Invoke-RestMethod -Uri $indexUrl -TimeoutSec 15 `
                -UseBasicParsing
        }
        catch {
            return @{ Ok = $false; Detail = "tidak bisa mengambil $indexUrl" }
        }
        if (-not $resp.skills) {
            return @{ Ok = $false; Detail = "$indexUrl tanpa daftar skills" }
        }
        $names = ($resp.skills | Select-Object -First 8 |
                  ForEach-Object { $_.name }) -join ', '
        return @{
            Ok = $true
            Detail = ("{0} skill di katalog: {1}" -f $resp.skills.Count, $names)
        }
    }

    $p = $src
    if (-not (Test-Path $p -PathType Container)) {
        return @{ Ok = $false; Detail = "folder tidak ada: $p" }
    }
    $found = Get-ChildItem -Directory $p |
             Where-Object { Test-Path (Join-Path $_.FullName 'SKILL.md') } |
             ForEach-Object { $_.Name }
    if (-not $found) {
        return @{ Ok = $false; Detail = "tidak ada <id>/SKILL.md di $p" }
    }
    return @{
        Ok = $true
        Detail = ("{0} skill: {1}" -f $found.Count,
                  (($found | Sort-Object | Select-Object -First 8) -join ', '))
    }
}

# ---------------------------------------------------------------- utama

if ($Url -and $Source) { Fail "pilih salah satu: -Url atau -Source" }

$script:Entry = $null

$raw = $Url
if (-not $raw) { $raw = $Source }
if (-not $raw) { $raw = Get-DefaultSource }
if (-not $raw) {
    Fail "tidak tahu sumbernya. Sebutkan -Url atau -Source.`n" +
         "Contoh: irm https://<user>.github.io/<repo>/tools/install.ps1 | iex`n" +
         "  lalu jalankan: .\install.ps1 -Url https://<user>.github.io/<repo>/skills/"
}

$script:Entry = Normalise $raw

$check = Test-Source $raw
Write-Step 'sumber' $raw
Write-Detail $check.Detail
if (-not $check.Ok) { exit 2 }

if ($Print) {
    Write-Host ""
    Write-Host "tambahkan ke opencode.json:"
    Write-Host ""
    Write-Host (ConvertTo-Json @{ skills = @($script:Entry) } -Depth 20)
    exit 0
}

$configPath = if ($Config) { $Config }
              elseif ($Project) { Get-ProjectConfigPath }
              else { Get-GlobalConfigPath }

$exists = Test-Path $configPath
$suffix = if ($exists) { '' } else { '  (akan dibuat)' }
Write-Step 'config' "$configPath$suffix"

$data = Read-Config $configPath

$action = ''
if ($Remove) {
    if (-not $data.Contains('skills')) {
        $action = 'tidak ada entri skills'
    }
    else {
        $current = @($data['skills'])
        $kept = @($current | Where-Object { (Normalise $_) -ne $script:Entry })
        if ($kept.Count -eq $current.Count) {
            $action = 'entri tidak ditemukan'
        }
        else {
            if ($kept.Count -gt 0) { $data['skills'] = $kept }
            else { $data.Remove('skills') }
            $action = 'dicabut'
        }
    }
}
else {
    if (-not $data.Contains('skills')) {
        $data['skills'] = @($script:Entry)
        $action = 'ditambahkan (kunci baru)'
    }
    else {
        if ($data['skills'] -isnot [array] -and
            $data['skills'] -isnot [System.Collections.IList]) {
            Fail "kunci 'skills' ada tapi bukan array. Perbaiki manual."
        }
        $current = @($data['skills'])
        $already = $current | Where-Object { (Normalise $_) -eq $script:Entry }
        if ($already) {
            $action = 'sudah terpasang'
        }
        else {
            $data['skills'] = @($current + $script:Entry)
            $action = "ditambahkan ke array yang sudah ada"
        }
    }
}

Write-Step 'tindakan' $action

if ($DryRun) {
    Write-Host ""
    Write-Host '(dry-run: tidak ada berkas ditulis)'
    exit 0
}

if ($action -in @('sudah terpasang', 'entri tidak ditemukan',
                  'tidak ada entri skills')) {
    exit 0
}

if ($exists) {
    Write-Step 'cadangan' (Backup-Config $configPath)
}

Write-Config $configPath $data
Write-Step 'ditulis' $configPath

Write-Host ""
Write-Host 'langkah berikutnya:'
Write-Host '  1. jalankan /reload di OpenCode (atau simpan ulang config)'
Write-Host '  2. panggil skill dengan @<id>, mis. @nulis-id'
exit 0