#!/usr/bin/env sh
# Dumps the Postgres database from the running postgres container to a
# timestamped .sql.gz file. Run manually or from cron/Task Scheduler:
#   0 3 * * * /path/to/scripts/backup_db.sh
set -eu

BACKUP_DIR="${BACKUP_DIR:-./backups}"
CONTAINER="${POSTGRES_CONTAINER:-telugu_matrimony-postgres-1}"
DB="${POSTGRES_DB:-telugu_matrimony}"
USER="${POSTGRES_USER:-matrimony_user}"

mkdir -p "$BACKUP_DIR"
STAMP=$(date +%Y%m%d_%H%M%S)
OUT="$BACKUP_DIR/telugu_matrimony_${STAMP}.sql.gz"

docker exec "$CONTAINER" pg_dump -U "$USER" "$DB" | gzip > "$OUT"
echo "Backup written to $OUT"

# Keep the last 14 backups, prune anything older.
ls -1t "$BACKUP_DIR"/telugu_matrimony_*.sql.gz 2>/dev/null | tail -n +15 | xargs -r rm --
