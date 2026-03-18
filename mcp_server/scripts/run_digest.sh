#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "usage: $0 <prompt-file> <report-filename> [log-prefix]" >&2
  exit 1
fi

CODEX_BIN="${CODEX_BIN:-/usr/bin/codex}"
WORKDIR="${WORKDIR:-/home/will}"
PROMPT_FILE="$1"
REPORT_FILENAME="$2"
LOG_PREFIX="${3:-digest}"
OUTPUT_DIR="${OUTPUT_DIR:-/home/will/report}"
LOG_DIR="${LOG_DIR:-/home/will/data/digest_logs}"
TIMESTAMP="$(date -u +%Y-%m-%dT%H-%M-%SZ)"
LOG_FILE="${LOG_DIR}/${LOG_PREFIX}-${TIMESTAMP}.log"
TMP_PROMPT="$(mktemp)"

cleanup() {
  rm -f "${TMP_PROMPT}"
}
trap cleanup EXIT

mkdir -p "${OUTPUT_DIR}" "${LOG_DIR}"

if [[ ! -f "${PROMPT_FILE}" ]]; then
  echo "Prompt file not found: ${PROMPT_FILE}" >&2
  exit 1
fi

cat "${PROMPT_FILE}" > "${TMP_PROMPT}"
{
  echo
  echo "Save the final markdown to:"
  echo "- /home/will/report/${REPORT_FILENAME}"
  echo
  echo "Use write_markdown_report with:"
  echo "- filename: ${REPORT_FILENAME}"
  echo "- directory: /home/will/report"
} >> "${TMP_PROMPT}"

{
  echo "[${LOG_PREFIX}] started ${TIMESTAMP}"
  echo "[${LOG_PREFIX}] workdir=${WORKDIR}"
  echo "[${LOG_PREFIX}] prompt_file=${PROMPT_FILE}"
  echo "[${LOG_PREFIX}] report_filename=${REPORT_FILENAME}"

  "${CODEX_BIN}" exec \
    --search \
    --skip-git-repo-check \
    -C "${WORKDIR}" \
    "$(cat "${TMP_PROMPT}")"

  echo "[${LOG_PREFIX}] completed $(date -u +%Y-%m-%dT%H-%M-%SZ)"
} | tee "${LOG_FILE}"
