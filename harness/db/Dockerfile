# Local/dev Postgres for the Studio migrations and pgTAP tests. Not delivered.
# docker build -t studio-mce-pg:17 harness/db
# docker run -d --name studio-mce-pg -p 127.0.0.1:55432:5432 -e POSTGRES_PASSWORD=... studio-mce-pg:17
FROM postgres:17.12-bookworm
RUN apt-get update \
 && apt-get install -y --no-install-recommends postgresql-17-pgtap \
 && rm -rf /var/lib/apt/lists/*
