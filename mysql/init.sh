#!/bin/bash
# Exécuté une seule fois, à la création du volume MySQL (docker-entrypoint-initdb.d).
# Compte Power BI en lecture seule. Les droits sur cresus_poc.* survivent à la
# suppression / recréation de la base par l'ETL.
set -e
docker_process_sql <<SQL
CREATE USER IF NOT EXISTS 'powerbi'@'%' IDENTIFIED BY '${POWERBI_PASSWORD}';
GRANT SELECT, SHOW VIEW ON cresus_poc.* TO 'powerbi'@'%';
SQL
