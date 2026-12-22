# Startet die fällige Ausgabe bei GitHub: lädt einen leeren Commit in den Zweig "start" hoch (siehe .github/workflows/start.yml).
# Ändert keine Projektdateien und keinen Zweig auf diesem PC. Braucht die gespeicherte GitHub-Anmeldung von Git.
#
#   ausgabe-starten.ps1                  startet sofort
#   ausgabe-starten.ps1 -NurWennNoetig   startet nur, wenn die fällige Ausgabe fehlt und gerade nichts läuft (Windows-Aufgabe)
#   ausgabe-starten.ps1 -NurPruefen      sagt nur, was es tun würde
param([switch]$NurWennNoetig, [switch]$NurPruefen, [datetime]$Jetzt)

$ErrorActionPreference = 'Stop'
$env:GIT_TERMINAL_PROMPT = '0'
$env:GCM_INTERACTIVE = 'never'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
Set-Location (Split-Path $PSScriptRoot -Parent)
$protokoll = Join-Path $PSScriptRoot 'ausgabe-starten.log'
$api = 'https://api.github.com/repos/Yestonju/newsapp/actions/workflows/news.yml/runs?per_page=30'
$versucheMax = 3

function Write-Stand($text) {
    $zeile = "$(Get-Date -Format 'yyyy-MM-dd HH:mm') $text"
    $zeile
    $alt = @(if (Test-Path $protokoll) { Get-Content $protokoll -Encoding UTF8 | Select-Object -Last 199 })
    $alt + $zeile | Set-Content $protokoll -Encoding UTF8
}

function Invoke-Git {
    $ausgabe = & git @args
    if ($LASTEXITCODE -ne 0) { throw "git $($args[0]) ist gescheitert (Code $LASTEXITCODE)" }
    $ausgabe
}

# Fällige Ausgabe und ihr frühester Start in Wiener Zeit. Grenzen wie slot() in fetcher/ausgabe.py.
# 14 und 20 Uhr beginnen hier erst um 12:45 und 18:45, damit die Nachrichten frisch sind. Davor ist nichts fällig.
function Get-Faellig([datetime]$wien) {
    $tag = $wien.Date
    $minute = $wien.Hour * 60 + $wien.Minute
    if ($minute -lt 300) { return @{ Kennung = $tag.AddDays(-1).ToString('yyyy-MM-dd') + '-20'; Ab = $tag.AddDays(-1).AddHours(18) } }
    if ($minute -lt 720) { return @{ Kennung = $tag.ToString('yyyy-MM-dd') + '-08'; Ab = $tag.AddHours(5) } }
    if ($minute -ge 765 -and $minute -lt 1080) { return @{ Kennung = $tag.ToString('yyyy-MM-dd') + '-14'; Ab = $tag.AddHours(12) } }
    if ($minute -ge 1125) { return @{ Kennung = $tag.ToString('yyyy-MM-dd') + '-20'; Ab = $tag.AddHours(18) } }
    return $null
}

try {
    if ($NurWennNoetig -or $NurPruefen) {
        $zone = [TimeZoneInfo]::FindSystemTimeZoneById('W. Europe Standard Time')
        $wien = if ($PSBoundParameters.ContainsKey('Jetzt')) { $Jetzt } else { [TimeZoneInfo]::ConvertTimeFromUtc([datetime]::UtcNow, $zone) }
        $faellig = Get-Faellig $wien
        if (-not $faellig) { Write-Stand 'Gerade ist keine Ausgabe fällig'; exit 0 }
        Invoke-Git fetch --quiet origin main
        if (Invoke-Git ls-tree --name-only origin/main "app/data/$($faellig.Kennung).json") { Write-Stand "$($faellig.Kennung) ist da"; exit 0 }
        $laeufe = @((Invoke-RestMethod $api -TimeoutSec 20).workflow_runs | Where-Object { $_.event -ne 'push' })
        if ($laeufe | Where-Object { $_.status -ne 'completed' }) { Write-Stand "$($faellig.Kennung) fehlt, ein Lauf ist schon unterwegs"; exit 0 }
        $abUtc = [TimeZoneInfo]::ConvertTimeToUtc([datetime]::SpecifyKind($faellig.Ab, 'Unspecified'), $zone)
        $gescheitert = @($laeufe | Where-Object { $_.conclusion -eq 'failure' -and ([datetimeoffset]$_.created_at).UtcDateTime -ge $abUtc })
        if ($gescheitert.Count -ge $versucheMax) { Write-Stand "$($faellig.Kennung) ist $($gescheitert.Count)-mal gescheitert, kein weiterer Versuch"; exit 1 }
        if ($NurPruefen) { Write-Stand "$($faellig.Kennung) fehlt und würde gestartet"; exit 0 }
    }
    Invoke-Git fetch --quiet origin main
    $baum = Invoke-Git rev-parse 'origin/main^{tree}'
    $commit = Invoke-Git commit-tree $baum -p origin/main -m "start: $(Get-Date -Format 'yyyy-MM-dd HH:mm')"
    Invoke-Git push --quiet --force origin "${commit}:refs/heads/start"
    Write-Stand 'Ausgabe angestoßen'
} catch {
    Write-Stand "Fehler: $($_.Exception.Message)"
    exit 1
}
