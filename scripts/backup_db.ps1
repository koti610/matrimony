# Dumps the Postgres database from the running postgres container to a
# timestamped .sql file. Run manually or via Windows Task Scheduler.
param(
    [string]$BackupDir = "./backups",
    [string]$Container = "telugu_matrimony-postgres-1",
    [string]$Database = "telugu_matrimony",
    [string]$DbUser = "matrimony_user"
)

New-Item -ItemType Directory -Force -Path $BackupDir | Out-Null
$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$outFile = Join-Path $BackupDir "telugu_matrimony_$stamp.sql"

docker exec $Container pg_dump -U $DbUser $Database | Out-File -FilePath $outFile -Encoding utf8
Write-Host "Backup written to $outFile"

# Keep the last 14 backups.
Get-ChildItem $BackupDir -Filter "telugu_matrimony_*.sql" | Sort-Object LastWriteTime -Descending | Select-Object -Skip 14 | Remove-Item -Force
