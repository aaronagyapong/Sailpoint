#!/usr/bin/env bash
# Starts the mock ISC API, runs all three JML workflows against it in order,
# prints what each one did, and tears the mock server down when finished.
set -euo pipefail

cd "$(dirname "$0")"

PORT=8790
export SAILPOINT_BASE_URL="http://127.0.0.1:${PORT}"

echo "Starting mock ISC API on ${SAILPOINT_BASE_URL} (log: /tmp/jml_lab_mock.log) ..."
python3 mock/mock_sailpoint.py --port "${PORT}" > /tmp/jml_lab_mock.log 2>&1 &
MOCK_PID=$!

cleanup() {
  kill "${MOCK_PID}" 2>/dev/null || true
}
trap cleanup EXIT

# Wait for the mock server to come up.
for _ in $(seq 1 20); do
  if curl -s -o /dev/null "${SAILPOINT_BASE_URL}/identities"; then
    break
  fi
  sleep 0.25
done

echo
echo "################## 1/3  Joiner  -- Jason Stewart (E-10492) ##################"
python3 scripts/joiner_automation.py

echo
echo "################## 2/3  Mover   -- John Peterson (E-20156) ##################"
python3 scripts/mover_automation.py

echo
echo "################## 3/3  Leaver  -- Michael Fowler (E-30788) #################"
python3 scripts/leaver_automation.py

echo
echo "All three workflows ran against the mock ISC API at ${SAILPOINT_BASE_URL}."
echo "Final state: curl ${SAILPOINT_BASE_URL}/_lab/dump"
