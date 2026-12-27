#!/usr/bin/env bash
# Fresh database -> Business stub -> every Studio migration twice (idempotency) -> every pgTAP file.
# PSQL defaults to a local `psql -U postgres`; on the dev VPS: PSQL="docker exec -i studio-mce-pg psql -U postgres".
set -euo pipefail
cd "$(dirname "$0")/.."
PSQL="${PSQL:-psql -U postgres}"
DB="${STUDIO_TEST_DB:-studio_test}"
[[ "$DB" =~ ^[a-z_][a-z0-9_]*$ ]] || { echo "invalid database name"; exit 2; }

$PSQL -X -q -v ON_ERROR_STOP=1 -c "drop database if exists $DB" -c "create database $DB" >/dev/null
run() { $PSQL -X -q -v ON_ERROR_STOP=1 -d "$DB" "$@"; }

run < harness/db/business-stub.sql
for pass in 1 2; do
  for f in business-module/supabase/migrations/*.sql; do
    # Errors are shown (NOTICEs from "if not exists" on the second pass are expected and filtered).
    run < "$f" 2> >(grep -v "^NOTICE:" >&2) || { echo "migration failed on pass $pass: $f"; exit 1; }
  done
done
echo "migrations applied twice"

fail=0
for t in business-module/supabase/tests/*.sql; do
  out=$(run -t < "$t" 2>&1 | sed 's/^ *//' | grep -v '^$' || true)
  total=$(grep -c '^ok' <<<"$out" || true)
  bad=$(grep -E '^not ok|ERROR' <<<"$out" || true)
  if [[ -n "$bad" || "$total" == "0" ]]; then
    echo "FAIL $t"; echo "$bad"; fail=1
  else
    echo "ok   $t ($total assertions)"
  fi
done
$PSQL -X -q -c "drop database if exists $DB" >/dev/null
exit $fail
