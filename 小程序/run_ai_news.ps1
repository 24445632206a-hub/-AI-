param(
    [int]$Days = 1,
    [int]$MaxPerSource = 10,
    [string]$OutputDir = ".\outputs",
    [string]$Sources = ".\ai_news\sources.yaml"
)

$ErrorActionPreference = "Stop"

try {
    [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
    Write-Host "[AI_News] Switching to script directory..."
    Set-Location -Path $PSScriptRoot

    Write-Host "[AI_News] Installing/updating dependencies..."
    python -m pip install -r .\requirements.txt | Out-Host

    Write-Host "[AI_News] Running news fetch..."
    python -m ai_news --days $Days --max-per-source $MaxPerSource --output-dir $OutputDir --sources $Sources | Out-Host

    $last = Get-ChildItem $OutputDir -Filter 'ai-news-*.md' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if ($last) { Write-Host "[AI_News] Latest file: $($last.FullName)" }

    Write-Host "[AI_News] Completed."
    exit 0
}
catch {
    Write-Error $_
    exit 1
}