#!/bin/bash
set -e

psql -v ON_ERROR_STOP=1 \
  --username "$POSTGRES_USER" \
  --dbname "$POSTGRES_DB" \
  -v identity_user="$IDENTITY_DB_USER" \
  -v identity_password="$IDENTITY_DB_PASSWORD" \
  -v identity_db="$IDENTITY_DB" \
  -v restaurant_user="$RESTAURANT_DB_USER" \
  -v restaurant_password="$RESTAURANT_DB_PASSWORD" \
  -v restaurant_db="$RESTAURANT_DB" <<'SQL'

SELECT format(
  'CREATE ROLE %I LOGIN PASSWORD %L',
  :'identity_user',
  :'identity_password'
) \gexec

SELECT format(
  'CREATE DATABASE %I OWNER %I',
  :'identity_db',
  :'identity_user'
) \gexec

SELECT format(
  'CREATE ROLE %I LOGIN PASSWORD %L',
  :'restaurant_user',
  :'restaurant_password'
) \gexec

SELECT format(
  'CREATE DATABASE %I OWNER %I',
  :'restaurant_db',
  :'restaurant_user'
) \gexec

SQL
