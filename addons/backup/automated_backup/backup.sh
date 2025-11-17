#!/bin/sh
# N8N Backup Script

set -e

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups"
BACKUP_FILE="${BACKUP_DIR}/n8n_backup_${TIMESTAMP}.sql.gz"
RETENTION_DAYS=${BACKUP_RETENTION_DAYS:-7}

echo "Starting backup at $(date)"

# Создаем бекап PostgreSQL
pg_dump -h ${POSTGRES_HOST} -U ${POSTGRES_USER} -d ${POSTGRES_DB} | gzip > ${BACKUP_FILE}

echo "Backup created: ${BACKUP_FILE}"

# Удаляем старые бекапы
find ${BACKUP_DIR} -name "n8n_backup_*.sql.gz" -mtime +${RETENTION_DAYS} -delete

echo "Old backups cleaned up (older than ${RETENTION_DAYS} days)"

# Опционально: загрузка в S3
if [ "${BACKUP_S3_ENABLED}" = "true" ] && [ -n "${AWS_ACCESS_KEY_ID}" ]; then
    apk add --no-cache aws-cli
    aws s3 cp ${BACKUP_FILE} s3://${S3_BUCKET}/n8n-backups/
    echo "Backup uploaded to S3"
fi

echo "Backup completed at $(date)"

