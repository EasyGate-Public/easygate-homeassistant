#!/usr/bin/env bash
set -euo pipefail

DEFAULT_HOST="https://gates2.crea-cell.com"
HOST="$DEFAULT_HOST"
NAME=""
PHONE=""
USER=""
TOKEN=""
TEST_OPEN=false

usage() {
  cat <<USAGE
EasyGate -> Home Assistant Setup Helper

Usage:
  $(basename "$0") [options]

Options:
  -n, --name <name>       Your name registered in EasyGate
  -p, --phone <phone>     Your phone number (e.g., 0501234567)
  -u, --user <username>   Existing EasyGate username (skips SMS login)
  -k, --token <token>     Existing EasyGate API token (skips SMS login)
  -H, --host <hostname>   EasyGate server host (default: $DEFAULT_HOST)
  -t, --test              Prompt to test opening a gate
  -h, --help              Show this help message and exit

Examples:
  $(basename "$0") --test
  $(basename "$0") -u "user_22172" -k "YOUR_API_TOKEN" --test
USAGE
}

require_arg() {
  if [[ $# -lt 2 || -z "${2:-}" ]]; then
    echo "Error: Option $1 requires a value." >&2
    usage
    exit 1
  fi
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -n|--name)  require_arg "$1" "${2:-}"; NAME="$2"; shift 2 ;;
    -p|--phone) require_arg "$1" "${2:-}"; PHONE="$2"; shift 2 ;;
    -u|--user)  require_arg "$1" "${2:-}"; USER="$2"; shift 2 ;;
    -k|--token) require_arg "$1" "${2:-}"; TOKEN="$2"; shift 2 ;;
    -H|--host)  require_arg "$1" "${2:-}"; HOST="$2"; shift 2 ;;
    -t|--test)  TEST_OPEN=true; shift ;;
    -h|--help)  usage; exit 0 ;;
    *)          echo "Unknown option: $1" >&2; usage; exit 1 ;;
  esac
done

HOST="${HOST#https://}"; HOST="${HOST#http://}"; HOST="${HOST%/}"
COOKIES=$(mktemp); trap 'rm -f "$COOKIES"' EXIT

json_obj() {
  if command -v python3 >/dev/null 2>&1; then
    python3 -c 'import json,sys; a=sys.argv[1:]; print(json.dumps(dict(zip(a[0::2], a[1::2]))))' "$@"
  elif command -v jq >/dev/null 2>&1; then
    local out="{}"
    while [[ $# -ge 2 ]]; do
      out=$(jq -nc --argjson o "$out" --arg k "$1" --arg v "$2" '$o + {($k): $v}')
      shift 2
    done
    printf '%s' "$out"
  else
    local out="{" sep=""
    while [[ $# -ge 2 ]]; do
      local v="${2//\\/\\\\}"; v="${v//\"/\\\"}"
      out+="${sep}\"${1}\":\"${v}\""
      sep=","; shift 2
    done
    printf '%s}' "$out"
  fi
}

json_get() {
  local json="$1" key="$2"
  if command -v python3 >/dev/null 2>&1; then
    printf '%s' "$json" | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d.get(sys.argv[1],""))' "$key" 2>/dev/null || true
  elif command -v jq >/dev/null 2>&1; then
    printf '%s' "$json" | jq -r --arg k "$key" '.[$k] // empty' 2>/dev/null || true
  else
    printf '%s' "$json" | sed -n "s/.*\"${key}\"[[:space:]]*:[[:space:]]*\"\([^\"]*\)\".*/\1/p"
  fi
}

api_post() {
  curl -sS -b "$COOKIES" -c "$COOKIES" \
    -H "Accept: application/json" -H "Content-Type: application/json; charset=utf-8" \
    -H "User-Agent: okhttp/4.12.0" -H "x-egplatform: android" -H "x-egver: 1.2.20" \
    -X POST "https://${HOST}$1" --data-raw "${2:-\{\}}"
}

echo "=== EasyGate -> Home Assistant Setup ($HOST) ==="

if [[ -z "$USER" || -z "$TOKEN" ]]; then
  [[ -z "$NAME" ]]  && read -rp "Name: " NAME
  [[ -z "$PHONE" ]] && read -rp "Phone (e.g., 0501234567): " PHONE
  PHONE_CLEAN=$(printf '%s' "$PHONE" | tr -d ' \r\n')

  echo "[1/3] Sending SMS verification code..."
  RES=$(api_post "/api/verifyphone/send" "$(json_obj name "$NAME" phone "$PHONE_CLEAN")")
  [[ "$RES" == *'"success":true'* ]] || { echo "Failed to send SMS: $RES"; exit 1; }

  read -rp "Enter 6-digit SMS code: " CODE
  CODE_CLEAN=$(printf '%s' "$CODE" | tr -d ' \r\n')

  echo "[2/3] Verifying code & generating API token..."
  RES=$(api_post "/api/verifyphone/verify" "$(json_obj phone "$PHONE_CLEAN" name "$NAME" code "$CODE_CLEAN")")
  [[ "$RES" == *'"success":true'* ]] || { echo "Verification failed: $RES"; exit 1; }

  TOKEN_RES=$(api_post "/api/user/api-token" "{}")
  USER=$(json_get "$TOKEN_RES" "username")
  TOKEN=$(json_get "$TOKEN_RES" "api_token")
  [[ -n "$USER" && -n "$TOKEN" ]] || { echo "Token generation failed: $TOKEN_RES"; exit 1; }
else
  echo "[1/1] Using existing credentials for $USER..."
fi

echo "[3/3] Fetching authorized gates..."
GATES_RES=$(curl -sS \
  -H "Accept: application/json" \
  -H "x-easygate-user: $USER" \
  -H "x-easygate-api-token: $TOKEN" \
  "https://${HOST}/api/gates")

[[ "$GATES_RES" == *'"gates"'* ]] || { echo "Failed to fetch gates (check username/token): $GATES_RES"; exit 1; }

echo -e "\n=== Available Gates ==="
if command -v python3 >/dev/null 2>&1; then
  printf '%s' "$GATES_RES" | python3 -c 'import sys,json; gates=json.load(sys.stdin).get("gates",[]); print("\n".join("  - {}  (device_id: {})  [{}]".format(g.get("name"), g.get("device_id"), "ONLINE" if g.get("is_listening") else "OFFLINE") for g in gates) or "  (No gates assigned to this account)")'
elif command -v jq >/dev/null 2>&1; then
  printf '%s' "$GATES_RES" | jq -r 'if (.gates | length) == 0 then "  (No gates assigned to this account)" else (.gates[] | "  - \(.name)  (device_id: \(.device_id))  [\(if .is_listening then "ONLINE" else "OFFLINE" end)]") end'
else
  echo "$GATES_RES"
fi

echo -e "\n=== Paste into Home Assistant secrets.yaml ==="
printf 'easygate_user: "%s"\neasygate_token: "%s"\n' "$USER" "$TOKEN"

echo -e "\n=== Paste into Home Assistant configuration.yaml ==="
cat <<YAML
rest_command:
  open_easygate:
    url: "https://${HOST}/api/device/{{ device_id }}/open"
    method: GET
    headers:
      x-easygate-user: !secret easygate_user
      x-easygate-api-token: !secret easygate_token
      accept: "application/json"
YAML

if [[ "$TEST_OPEN" == true ]]; then
  echo ""
  read -rp "Enter an [ONLINE] device_id to test opening now (or Enter to skip): " TEST_ID
  TEST_ID=$(printf '%s' "$TEST_ID" | tr -d ' \r\n')
  if [[ -n "$TEST_ID" ]]; then
    OPEN_RES=$(curl -sS \
      -H "Accept: application/json" \
      -H "x-easygate-user: $USER" \
      -H "x-easygate-api-token: $TOKEN" \
      "https://${HOST}/api/device/${TEST_ID}/open")
    echo "Open result: $OPEN_RES"
  fi
fi
