# Startet die fällige Ausgabe bei GitHub: lädt einen leeren Commit in den Zweig "start" hoch (siehe .github/workflows/start.yml).
# Ändert keine Dateien und keinen Zweig auf diesem PC. Braucht die gespeicherte GitHub-Anmeldung von Git.
$ErrorActionPreference = 'Stop'
$env:GIT_TERMINAL_PROMPT = '0'
$env:GCM_INTERACTIVE = 'never'
Set-Location (Split-Path $PSScriptRoot -Parent)

function Invoke-Git {
    $ausgabe = & git @args
    if ($LASTEXITCODE -ne 0) { throw "git $($args[0]) ist gescheitert (Code $LASTEXITCODE)" }
    $ausgabe
}

Invoke-Git fetch --quiet origin main
$baum = Invoke-Git rev-parse 'origin/main^{tree}'
$zeit = Get-Date -Format 'yyyy-MM-dd HH:mm'
$commit = Invoke-Git commit-tree $baum -p origin/main -m "start: $zeit"
Invoke-Git push --quiet --force origin "${commit}:refs/heads/start"
"Ausgabe angestoßen: $zeit"
