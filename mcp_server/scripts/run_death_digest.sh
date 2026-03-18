#!/usr/bin/env bash
set -euo pipefail

DATE_UTC="$(date -u +%F)"
exec /home/will/mcp_server/scripts/run_digest.sh \
  /home/will/mcp_server/prompts/death_digest_prompt.txt \
  "${DATE_UTC}_death-digest.md" \
  "death-digest"
