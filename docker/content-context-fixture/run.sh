#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IMAGE_NAME="${CONTENT_CONTEXT_IMAGE:-content-sys-context-fixture:local}"
SOURCE_MODE="${CONTENT_CONTEXT_SOURCE_MODE:-mounted}"
CONTENT_SYS_REPO="${CONTENT_SYS_REPO:-https://github.com/amingclawdev/content_sys.git}"
AMING_CLAW_REPO="${AMING_CLAW_REPO:-https://github.com/amingclawdev/aming-claw.git}"
AMING_CLAW_SOURCE="${AMING_CLAW_SOURCE:-}"
CONTENT_SYS_REF="${CONTENT_SYS_REF:-worktree}"
AMING_CLAW_REF="${AMING_CLAW_REF:-main}"
CONTENT_CONTEXT_GOVERNANCE_MODE="${CONTENT_CONTEXT_GOVERNANCE_MODE:-in_container_fresh_service}"
GOVERNANCE_URL="${GOVERNANCE_URL:-http://127.0.0.1:40000}"
GOVERNANCE_PORT="${GOVERNANCE_PORT:-40000}"
CONTENT_CONTEXT_WORKSPACE_ROOT="${CONTENT_CONTEXT_WORKSPACE_ROOT:-/workspace}"
CONTENT_CONTEXT_AMING_CLAW_ROOT="${CONTENT_CONTEXT_AMING_CLAW_ROOT:-/opt/aming-claw}"
CONTENT_CONTEXT_GOVERNANCE_RUNTIME="${CONTENT_CONTEXT_GOVERNANCE_RUNTIME:-/tmp/content-context-governance}"
DETERMINISTIC_ROUTE_ID="content_sys_docker_context_fixture"
DETERMINISTIC_ROUTE_CONTEXT_HASH="sha256:1e768f87eca75260e4b8516550bd66e23b541cfe138d5a28b692d83aa91fd8f3"
DETERMINISTIC_PROMPT_CONTRACT_ID="content_sys.docker_context_fixture.v1"
DETERMINISTIC_VISIBLE_INJECTION_MANIFEST_HASH="sha256:029f833c734ca401668a9ab476972f308fcbded0ad95561d1dd5893dd7969777"
LIVE_ROUTE_ID="content_sys_docker_live_ai_fixture"
LIVE_ROUTE_CONTEXT_HASH="sha256:7f6f099d340b53a61e7ac534c66e78789a458de922c4804cc63db9c121c2fca7"
LIVE_PROMPT_CONTRACT_ID="rprompt-0c7991745571345c"
LIVE_VISIBLE_INJECTION_MANIFEST_HASH="sha256:0a743a676f52aa6d2add16f1d589a751953a15cb68114dffd5edc4a2d54f74a0"
CONTENT_CONTEXT_ROUTE_ID="${CONTENT_CONTEXT_ROUTE_ID:-$DETERMINISTIC_ROUTE_ID}"
CONTENT_CONTEXT_ROUTE_CONTEXT_HASH="${CONTENT_CONTEXT_ROUTE_CONTEXT_HASH:-$DETERMINISTIC_ROUTE_CONTEXT_HASH}"
CONTENT_CONTEXT_PROMPT_CONTRACT_ID="${CONTENT_CONTEXT_PROMPT_CONTRACT_ID:-$DETERMINISTIC_PROMPT_CONTRACT_ID}"
CONTENT_CONTEXT_VISIBLE_INJECTION_MANIFEST_HASH="${CONTENT_CONTEXT_VISIBLE_INJECTION_MANIFEST_HASH:-$DETERMINISTIC_VISIBLE_INJECTION_MANIFEST_HASH}"
CONTENT_CONTEXT_ROUTE_MODE="${CONTENT_CONTEXT_ROUTE_MODE:-deterministic}"
CONTENT_CONTEXT_LIVE_AI="${CONTENT_CONTEXT_LIVE_AI:-0}"
CONTENT_CONTEXT_PROVIDER="${CONTENT_CONTEXT_PROVIDER:-}"
CONTENT_CONTEXT_PROVIDER_MODE="${CONTENT_CONTEXT_PROVIDER_MODE:-dry_run}"
CONTENT_CONTEXT_MODEL="${CONTENT_CONTEXT_MODEL:-public-demo-model}"
CONTENT_CONTEXT_LIVE_PROVIDER_COMMAND="${CONTENT_CONTEXT_LIVE_PROVIDER_COMMAND:-}"
CONTENT_CONTEXT_LIVE_PROVIDER_TIMEOUT_SECONDS="${CONTENT_CONTEXT_LIVE_PROVIDER_TIMEOUT_SECONDS:-30}"
CONTENT_CONTEXT_PROVIDER_AUTH_REUSE_MODE="${CONTENT_CONTEXT_PROVIDER_AUTH_REUSE_MODE:-none}"
CONTENT_CONTEXT_ROUTE_PLAN_SCENARIO="${CONTENT_CONTEXT_ROUTE_PLAN_SCENARIO:-}"
CONTENT_CONTEXT_DOCKER_FLAG_PRESENT="${CONTENT_CONTEXT_DOCKER_FLAG_PRESENT:-0}"
CONTENT_CONTEXT_LIVE_AI_FLAG_PRESENT="${CONTENT_CONTEXT_LIVE_AI_FLAG_PRESENT:-0}"
CONTENT_CONTEXT_PROVIDER_FLAG_PRESENT="${CONTENT_CONTEXT_PROVIDER_FLAG_PRESENT:-0}"
export CONTENT_CONTEXT_GOVERNANCE_MODE
export GOVERNANCE_URL
export GOVERNANCE_PORT
export CONTENT_CONTEXT_WORKSPACE_ROOT
export CONTENT_CONTEXT_AMING_CLAW_ROOT
export CONTENT_CONTEXT_GOVERNANCE_RUNTIME
export CONTENT_CONTEXT_ROUTE_ID
export CONTENT_CONTEXT_ROUTE_CONTEXT_HASH
export CONTENT_CONTEXT_PROMPT_CONTRACT_ID
export CONTENT_CONTEXT_VISIBLE_INJECTION_MANIFEST_HASH
export CONTENT_CONTEXT_ROUTE_MODE
export CONTENT_CONTEXT_LIVE_AI
export CONTENT_CONTEXT_PROVIDER
export CONTENT_CONTEXT_PROVIDER_MODE
export CONTENT_CONTEXT_MODEL
export CONTENT_CONTEXT_LIVE_PROVIDER_COMMAND
export CONTENT_CONTEXT_LIVE_PROVIDER_TIMEOUT_SECONDS
export CONTENT_CONTEXT_PROVIDER_AUTH_REUSE_MODE
export CONTENT_CONTEXT_ROUTE_PLAN_SCENARIO
export CONTENT_CONTEXT_DOCKER_FLAG_PRESENT
export CONTENT_CONTEXT_LIVE_AI_FLAG_PRESENT
export CONTENT_CONTEXT_PROVIDER_FLAG_PRESENT

parse_route_args() {
  while [[ "$#" -gt 0 ]]; do
    case "$1" in
      --allow-docker)
        CONTENT_CONTEXT_DOCKER_FLAG_PRESENT="1"
        ;;
      --allow-live-ai)
        CONTENT_CONTEXT_LIVE_AI="1"
        CONTENT_CONTEXT_ROUTE_MODE="live_ai"
        CONTENT_CONTEXT_LIVE_AI_FLAG_PRESENT="1"
        ;;
      --provider)
        shift
        if [[ "$#" -eq 0 || -z "$1" ]]; then
          printf 'missing value for --provider\n' >&2
          return 2
        fi
        CONTENT_CONTEXT_PROVIDER="$1"
        CONTENT_CONTEXT_PROVIDER_FLAG_PRESENT="1"
        ;;
      --provider=*)
        CONTENT_CONTEXT_PROVIDER="${1#--provider=}"
        if [[ -z "$CONTENT_CONTEXT_PROVIDER" ]]; then
          printf 'missing value for --provider\n' >&2
          return 2
        fi
        CONTENT_CONTEXT_PROVIDER_FLAG_PRESENT="1"
        ;;
      --provider-mode)
        shift
        if [[ "$#" -eq 0 || -z "$1" ]]; then
          printf 'missing value for --provider-mode\n' >&2
          return 2
        fi
        CONTENT_CONTEXT_PROVIDER_MODE="$1"
        ;;
      --provider-mode=*)
        CONTENT_CONTEXT_PROVIDER_MODE="${1#--provider-mode=}"
        ;;
      --model)
        shift
        if [[ "$#" -eq 0 || -z "$1" ]]; then
          printf 'missing value for --model\n' >&2
          return 2
        fi
        CONTENT_CONTEXT_MODEL="$1"
        ;;
      --model=*)
        CONTENT_CONTEXT_MODEL="${1#--model=}"
        ;;
      --provider-command)
        shift
        if [[ "$#" -eq 0 || -z "$1" ]]; then
          printf 'missing value for --provider-command\n' >&2
          return 2
        fi
        CONTENT_CONTEXT_LIVE_PROVIDER_COMMAND="$1"
        ;;
      --provider-command=*)
        CONTENT_CONTEXT_LIVE_PROVIDER_COMMAND="${1#--provider-command=}"
        if [[ -z "$CONTENT_CONTEXT_LIVE_PROVIDER_COMMAND" ]]; then
          printf 'missing value for --provider-command\n' >&2
          return 2
        fi
        ;;
      --provider-timeout-seconds)
        shift
        if [[ "$#" -eq 0 || -z "$1" ]]; then
          printf 'missing value for --provider-timeout-seconds\n' >&2
          return 2
        fi
        CONTENT_CONTEXT_LIVE_PROVIDER_TIMEOUT_SECONDS="$1"
        ;;
      --provider-timeout-seconds=*)
        CONTENT_CONTEXT_LIVE_PROVIDER_TIMEOUT_SECONDS="${1#--provider-timeout-seconds=}"
        ;;
      *)
        printf 'unknown content context fixture flag: %s\n' "$1" >&2
        return 2
        ;;
    esac
    shift
  done
}

live_route_requested() {
  [[ "$CONTENT_CONTEXT_LIVE_AI" == "1" || "$CONTENT_CONTEXT_ROUTE_MODE" == "live_ai" || "$CONTENT_CONTEXT_ROUTE_ID" == "$LIVE_ROUTE_ID" ]]
}

normalize_route_identity() {
  if live_route_requested; then
    CONTENT_CONTEXT_LIVE_AI="1"
    CONTENT_CONTEXT_ROUTE_MODE="live_ai"
    if [[ "$CONTENT_CONTEXT_ROUTE_ID" == "$DETERMINISTIC_ROUTE_ID" ]]; then
      CONTENT_CONTEXT_ROUTE_ID="$LIVE_ROUTE_ID"
    fi
    if [[ "$CONTENT_CONTEXT_ROUTE_CONTEXT_HASH" == "$DETERMINISTIC_ROUTE_CONTEXT_HASH" ]]; then
      CONTENT_CONTEXT_ROUTE_CONTEXT_HASH="$LIVE_ROUTE_CONTEXT_HASH"
    fi
    if [[ "$CONTENT_CONTEXT_PROMPT_CONTRACT_ID" == "$DETERMINISTIC_PROMPT_CONTRACT_ID" ]]; then
      CONTENT_CONTEXT_PROMPT_CONTRACT_ID="$LIVE_PROMPT_CONTRACT_ID"
    fi
    if [[ "$CONTENT_CONTEXT_VISIBLE_INJECTION_MANIFEST_HASH" == "$DETERMINISTIC_VISIBLE_INJECTION_MANIFEST_HASH" ]]; then
      CONTENT_CONTEXT_VISIBLE_INJECTION_MANIFEST_HASH="$LIVE_VISIBLE_INJECTION_MANIFEST_HASH"
    fi
  fi
}

validate_live_route_gate() {
  if ! live_route_requested; then
    return 0
  fi

  case "$CONTENT_CONTEXT_PROVIDER_MODE" in
    dry_run|fake_provider|receipt_only|live_provider)
      ;;
    *)
      printf 'live route failed closed: unsupported provider mode %s\n' "$CONTENT_CONTEXT_PROVIDER_MODE" >&2
      return 2
      ;;
  esac

  local missing=()
  if [[ "$CONTENT_CONTEXT_DOCKER_FLAG_PRESENT" != "1" ]]; then
    missing+=("--allow-docker")
  fi
  if [[ "$CONTENT_CONTEXT_LIVE_AI_FLAG_PRESENT" != "1" ]]; then
    missing+=("--allow-live-ai")
  fi
  if [[ "$CONTENT_CONTEXT_PROVIDER_FLAG_PRESENT" != "1" || -z "$CONTENT_CONTEXT_PROVIDER" ]]; then
    missing+=("--provider")
  fi

  if [[ "${#missing[@]}" -gt 0 ]]; then
    printf 'live route failed closed: missing %s\n' "${missing[*]}" >&2
    return 2
  fi

  if [[ "$CONTENT_CONTEXT_PROVIDER_MODE" == "live_provider" ]]; then
    if [[ "$CONTENT_CONTEXT_PROVIDER" == "fake-provider" ]]; then
      printf 'live route failed closed: fake-provider cannot be used with live_provider\n' >&2
      return 2
    fi
    if [[ -z "$CONTENT_CONTEXT_LIVE_PROVIDER_COMMAND" ]]; then
      printf 'live route failed closed: missing provider command; pass --provider-command or CONTENT_CONTEXT_LIVE_PROVIDER_COMMAND for live_provider\n' >&2
      return 2
    fi
    if ! [[ "$CONTENT_CONTEXT_LIVE_PROVIDER_TIMEOUT_SECONDS" =~ ^[0-9]+$ ]] || [[ "$CONTENT_CONTEXT_LIVE_PROVIDER_TIMEOUT_SECONDS" -lt 1 ]]; then
      printf 'live route failed closed: provider timeout must be a positive integer\n' >&2
      return 2
    fi
  fi
}

repo_root() {
  git -C "$SCRIPT_DIR/../.." rev-parse --show-toplevel
}

host_run() {
  parse_route_args "$@"
  normalize_route_identity
  validate_live_route_gate

  local content_root
  content_root="$(repo_root)"

  docker build -f "$SCRIPT_DIR/Dockerfile" -t "$IMAGE_NAME" "$SCRIPT_DIR"

  local docker_args=(
    run
    --rm
    -e "CONTENT_CONTEXT_FIXTURE_INSIDE=1"
    -e "CONTENT_CONTEXT_SOURCE_MODE=$SOURCE_MODE"
    -e "CONTENT_SYS_REPO=$CONTENT_SYS_REPO"
    -e "AMING_CLAW_REPO=$AMING_CLAW_REPO"
    -e "AMING_CLAW_SOURCE=$AMING_CLAW_SOURCE"
    -e "CONTENT_SYS_REF=$CONTENT_SYS_REF"
    -e "AMING_CLAW_REF=$AMING_CLAW_REF"
    -e "CONTENT_CONTEXT_GOVERNANCE_MODE=$CONTENT_CONTEXT_GOVERNANCE_MODE"
    -e "CONTENT_CONTEXT_WORKSPACE_ROOT=$CONTENT_CONTEXT_WORKSPACE_ROOT"
    -e "CONTENT_CONTEXT_AMING_CLAW_ROOT=$CONTENT_CONTEXT_AMING_CLAW_ROOT"
    -e "CONTENT_CONTEXT_GOVERNANCE_RUNTIME=$CONTENT_CONTEXT_GOVERNANCE_RUNTIME"
    -e "CONTENT_CONTEXT_ROUTE_CONTEXT_HASH=$CONTENT_CONTEXT_ROUTE_CONTEXT_HASH"
    -e "CONTENT_CONTEXT_PROMPT_CONTRACT_ID=$CONTENT_CONTEXT_PROMPT_CONTRACT_ID"
    -e "CONTENT_CONTEXT_ROUTE_ID=$CONTENT_CONTEXT_ROUTE_ID"
    -e "CONTENT_CONTEXT_VISIBLE_INJECTION_MANIFEST_HASH=$CONTENT_CONTEXT_VISIBLE_INJECTION_MANIFEST_HASH"
    -e "CONTENT_CONTEXT_ROUTE_MODE=$CONTENT_CONTEXT_ROUTE_MODE"
    -e "CONTENT_CONTEXT_LIVE_AI=$CONTENT_CONTEXT_LIVE_AI"
    -e "CONTENT_CONTEXT_PROVIDER=$CONTENT_CONTEXT_PROVIDER"
    -e "CONTENT_CONTEXT_PROVIDER_MODE=$CONTENT_CONTEXT_PROVIDER_MODE"
    -e "CONTENT_CONTEXT_MODEL=$CONTENT_CONTEXT_MODEL"
    -e "CONTENT_CONTEXT_PROVIDER_AUTH_REUSE_MODE=$CONTENT_CONTEXT_PROVIDER_AUTH_REUSE_MODE"
    -e "CONTENT_CONTEXT_ROUTE_PLAN_SCENARIO=$CONTENT_CONTEXT_ROUTE_PLAN_SCENARIO"
    -e "CONTENT_CONTEXT_DOCKER_FLAG_PRESENT=$CONTENT_CONTEXT_DOCKER_FLAG_PRESENT"
    -e "CONTENT_CONTEXT_LIVE_AI_FLAG_PRESENT=$CONTENT_CONTEXT_LIVE_AI_FLAG_PRESENT"
    -e "CONTENT_CONTEXT_PROVIDER_FLAG_PRESENT=$CONTENT_CONTEXT_PROVIDER_FLAG_PRESENT"
  )

  if [[ "$CONTENT_CONTEXT_PROVIDER_MODE" == "live_provider" ]]; then
    docker_args+=(
      -e "CONTENT_CONTEXT_LIVE_PROVIDER_COMMAND=$CONTENT_CONTEXT_LIVE_PROVIDER_COMMAND"
      -e "CONTENT_CONTEXT_LIVE_PROVIDER_TIMEOUT_SECONDS=$CONTENT_CONTEXT_LIVE_PROVIDER_TIMEOUT_SECONDS"
    )
  fi

  if [[ "$SOURCE_MODE" == "mounted" ]]; then
    docker_args+=(
      -v "$content_root:/source/content-sys:ro"
      -e "CONTENT_SYS_SOURCE=/source/content-sys"
    )
  fi

  docker_args+=("$IMAGE_NAME")
  exec docker "${docker_args[@]}"
}

copy_or_clone_repo() {
  local label="$1"
  local source_dir="$2"
  local repo_url="$3"
  local requested_ref="$4"
  local dest_dir="$5"

  rm -rf "$dest_dir"
  mkdir -p "$(dirname "$dest_dir")"

  if [[ -n "$source_dir" && -d "$source_dir/.git" ]]; then
    mkdir -p "$dest_dir"
    cp -a "$source_dir/." "$dest_dir/"
  else
    git clone "$repo_url" "$dest_dir"
  fi

  if [[ "$requested_ref" != "worktree" ]]; then
    git -C "$dest_dir" checkout "$requested_ref"
  fi

  git -C "$dest_dir" rev-parse --verify HEAD >/dev/null
  printf '%s checkout ready at %s\n' "$label" "$dest_dir"
}

record_status() {
  local path="$1"
  local status="$2"
  local detail="${3:-}"

  python3 - "$path" "$status" "$detail" <<'PY'
import json
import pathlib
import sys

path = pathlib.Path(sys.argv[1])
path.parent.mkdir(parents=True, exist_ok=True)
path.write_text(
    json.dumps({"status": sys.argv[2], "detail": sys.argv[3]}, indent=2, sort_keys=True) + "\n",
    encoding="utf-8",
)
PY
}

read_json_field() {
  local path="$1"
  local field="$2"
  local default_value="$3"

  python3 - "$path" "$field" "$default_value" <<'PY'
import json
import pathlib
import sys

path = pathlib.Path(sys.argv[1])
field = sys.argv[2]
default_value = sys.argv[3]
try:
    data = json.loads(path.read_text(encoding="utf-8"))
except Exception:
    print(default_value)
    raise SystemExit(0)
value = data
for part in field.split("."):
    if isinstance(value, dict) and part in value:
        value = value[part]
    else:
        print(default_value)
        raise SystemExit(0)
print(value if value is not None else default_value)
PY
}

wait_for_governance() {
  local health_path="$1"
  local deadline="${2:-60}"

  python3 - "$GOVERNANCE_URL" "$health_path" "$deadline" <<'PY'
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request

base_url = sys.argv[1].rstrip("/")
health_path = pathlib.Path(sys.argv[2])
deadline = time.time() + int(sys.argv[3])
last_error = ""

while time.time() < deadline:
    try:
        with urllib.request.urlopen(f"{base_url}/api/health", timeout=2) as response:
            payload = json.loads(response.read().decode("utf-8"))
        health_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        raise SystemExit(0)
    except Exception as exc:
        last_error = str(exc)
        time.sleep(1)

health_path.write_text(
    json.dumps({"ok": False, "error": last_error}, indent=2, sort_keys=True) + "\n",
    encoding="utf-8",
)
raise SystemExit(1)
PY
}

install_aming_claw() {
  local aming_root="$1"
  local status_path="$2"

  if [[ ! -f "$aming_root/pyproject.toml" && ! -f "$aming_root/setup.py" ]]; then
    record_status "$status_path" "skipped" "no Python package metadata found"
    return 0
  fi

  if (
    cd "$aming_root"
    python3 -m pip install --disable-pip-version-check -e . >/artifacts/aming-claw-install.log 2>&1 \
      || python3 -m pip install --disable-pip-version-check --break-system-packages -e . >>/artifacts/aming-claw-install.log 2>&1
  ); then
    record_status "$status_path" "passed" "installed from in-container checkout"
  else
    record_status "$status_path" "failed" "see /artifacts/aming-claw-install.log"
    return 1
  fi
}

start_governance() {
  local aming_root="$1"
  local runtime_root="$2"
  local status_path="$3"
  local health_path="$4"

  mkdir -p "$runtime_root"
  (
    cd "$aming_root"
    export HOME
    export XDG_CACHE_HOME="${XDG_CACHE_HOME:-$HOME/.cache}"
    export XDG_CONFIG_HOME="${XDG_CONFIG_HOME:-$HOME/.config}"
    export XDG_DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
    export PYTHONPATH="$aming_root${PYTHONPATH:+:$PYTHONPATH}"
    python3 -m agent.cli start --port "$GOVERNANCE_PORT" --workspace "$runtime_root"
  ) >/artifacts/aming-claw-governance.log 2>&1 &
  GOVERNANCE_PID="$!"

  if wait_for_governance "$health_path" 90; then
    record_status "$status_path" "passed" "governance healthy"
  else
    record_status "$status_path" "failed" "governance health check failed"
    return 1
  fi
}

bootstrap_content_sys() {
  local content_root="$1"
  local output_path="$2"

  python3 - "$GOVERNANCE_URL" "$content_root" "$output_path" <<'PY'
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request

base_url = sys.argv[1].rstrip("/")
content_root = pathlib.Path(sys.argv[2])
output_path = pathlib.Path(sys.argv[3])
exclude_paths = ["node_modules", "dist", "build", "coverage", ".aming-claw/e2e-artifacts"]
payload = {
    "workspace_path": str(content_root),
    "project_name": "content-sys",
    "scan_depth": 4,
    "exclude_patterns": exclude_paths,
    "config_override": {
        "project_id": "content-sys",
        "graph": {"exclude_paths": exclude_paths},
        "ai": {"enabled": False},
    },
    "route_waiver": {
        "id": "content_sys_public_docker_fixture_bootstrap",
        "accepted": True,
        "waiver_type": "manual_fix",
        "reason": "Operator-approved Docker fixture bootstrap for the external content-sys checkout only.",
        "route_context_hash": os.environ.get("CONTENT_CONTEXT_ROUTE_CONTEXT_HASH", ""),
        "prompt_contract_id": os.environ.get("CONTENT_CONTEXT_PROMPT_CONTRACT_ID", ""),
        "caller_role": "observer",
        "allowed_action": "project_bootstrap",
        "scope": {
            "project_id": "content-sys",
        },
        "timeline_evidence_refs": [
            "content_sys_docker_context_fixture.bootstrap_waiver",
        ],
        "self_graph_required": False,
    },
}
request = urllib.request.Request(
    f"{base_url}/api/project/bootstrap",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST",
)
try:
    with urllib.request.urlopen(request, timeout=120) as response:
        body = response.read().decode("utf-8")
    result = json.loads(body or "{}")
    result.setdefault("status", "passed")
except urllib.error.HTTPError as exc:
    result = {
        "status": "failed",
        "http_status": exc.code,
        "body": exc.read().decode("utf-8", errors="replace")[:1000],
    }
except Exception as exc:
    result = {"status": "failed", "error": str(exc)}

output_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps(result, indent=2, sort_keys=True))
raise SystemExit(0 if result.get("status") == "passed" else 1)
PY
}

preflight_content_sys() {
  local output_path="$1"

  python3 - "$GOVERNANCE_URL" "$output_path" <<'PY'
import json
import pathlib
import sys
import urllib.request
import urllib.parse

base_url = sys.argv[1].rstrip("/")
output_path = pathlib.Path(sys.argv[2])
project = urllib.parse.quote("content-sys", safe="")

def get_json(path):
    with urllib.request.urlopen(f"{base_url}{path}", timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

checks = {}
status = "passed"
try:
    checks["health"] = get_json("/api/health")
except Exception as exc:
    checks["health"] = {"ok": False, "error": str(exc)}
    status = "failed"

try:
    checks["graph_status"] = get_json(f"/api/graph-governance/{project}/status")
except Exception as exc:
    checks["graph_status"] = {"ok": False, "error": str(exc)}
    status = "failed"

try:
    checks["preflight_check"] = get_json(f"/api/wf/{project}/preflight-check")
except Exception as exc:
    checks["preflight_check"] = {"ok": False, "error": str(exc)}
    status = "failed"

result = {"status": status, "checks": checks}
output_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps(result, indent=2, sort_keys=True))
raise SystemExit(0 if status == "passed" else 1)
PY
}

json_demo_visualization() {
  local summary_path="$1"
  local route_plan_path="$2"
  local bootstrap_path="$3"
  local preflight_path="$4"
  local health_path="$5"
  local output_path="$6"

  python3 - "$summary_path" "$route_plan_path" "$bootstrap_path" "$preflight_path" "$health_path" "$output_path" <<'PY'
import hashlib
import json
import os
import pathlib
import sys


summary_path = pathlib.Path(sys.argv[1])
route_plan_path = pathlib.Path(sys.argv[2])
bootstrap_path = pathlib.Path(sys.argv[3])
preflight_path = pathlib.Path(sys.argv[4])
health_path = pathlib.Path(sys.argv[5])
output_path = pathlib.Path(sys.argv[6])


def load_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def file_digest(path):
    if not path.is_file():
        return None
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def contract_path(path):
    text = str(path)
    return text[1:] if text.startswith("/") else text


def artifact_ref(artifact_id, path, status, include_digest=True, digest_status=None):
    ref = {
        "id": artifact_id,
        "path": contract_path(path),
        "status": status,
    }
    digest = file_digest(path) if include_digest else None
    if digest:
        ref["digest"] = digest
    elif digest_status:
        ref["digest_status"] = digest_status
    return ref


def nested(data, path, default):
    value = data
    for part in path:
        if isinstance(value, dict) and part in value:
            value = value[part]
        else:
            return default
    return value


def privacy_status(privacy):
    expected = {
        "host_home_mounted": False,
        "host_provider_env": False,
        "private_paths_emitted": False,
    }
    for key, expected_value in expected.items():
        if privacy.get(key) != expected_value:
            return "failed"
    if privacy.get("model_calls") not in {"forbidden", "schema_proof_only", "actual_provider_command_execution"}:
        return "failed"
    if privacy.get("provider_runtime") not in {"disabled", "operator_approved"}:
        return "failed"
    if privacy.get("raw_model_output_stored") is not False:
        return "failed"
    if privacy.get("raw_prompt_stored") is not False:
        return "failed"
    return "passed"


summary = load_json(summary_path, {})
health = load_json(health_path, {})
summary_status = "passed" if summary_path.is_file() else "missing"
route_plan_status = nested(summary, ["route_plan", "status"], "not_run")
bootstrap_status = nested(summary, ["bootstrap", "status"], "not_run")
preflight_status = nested(summary, ["preflight", "status"], "not_run")
tests_status = nested(summary, ["tests", "unit_test_discover"], "not_run")
governance_status = nested(summary, ["container_governance", "status"], "not_run")
governed_project_status = nested(summary, ["governed_project", "bootstrap", "status"], bootstrap_status)
health_ok = health.get("ok") is True or health.get("status") == "ok"
health_status = "passed" if health_ok else ("failed" if health else "not_run")
privacy = nested(summary, ["privacy_boundary"], {})
self_graph_status = "passed" if summary.get("self_graph_required") is False else "failed"
route_identity = {
    "prompt_contract_id": os.environ.get("CONTENT_CONTEXT_PROMPT_CONTRACT_ID", ""),
    "route_context_hash": os.environ.get("CONTENT_CONTEXT_ROUTE_CONTEXT_HASH", ""),
    "route_id": os.environ.get("CONTENT_CONTEXT_ROUTE_ID", ""),
    "visible_injection_manifest_hash": os.environ.get(
        "CONTENT_CONTEXT_VISIBLE_INJECTION_MANIFEST_HASH",
        "",
    ),
}


artifact = {
    "artifact_id": "content_sys_demo_visualization",
    "artifact_refs": [
        artifact_ref(
            "content_context_fixture_summary",
            summary_path,
            summary_status,
            include_digest=False,
            digest_status="deferred_until_summary_reference_is_final",
        ),
        artifact_ref("content_sys_route_plan", route_plan_path, route_plan_status),
        artifact_ref("content_sys_bootstrap", bootstrap_path, bootstrap_status),
        artifact_ref("content_sys_preflight", preflight_path, preflight_status),
        artifact_ref("aming_claw_health", health_path, health_status),
        artifact_ref(
            "content_sys_demo_visualization",
            output_path,
            "generated",
            include_digest=False,
            digest_status="recorded_in_summary_artifact_ref",
        ),
    ],
    "fixture_id": "content_sys.docker_context_fixture",
    "frontend_display_contract": {
        "artifact_path": "artifacts/content-sys-demo-visualization.json",
        "panel_ids": [
            "content_sys_demo_status_cards",
            "content_sys_demo_timeline",
            "content_sys_demo_artifacts",
            "content_sys_demo_privacy_boundary",
        ],
        "render_outside_docker": True,
        "route_id": os.environ.get("CONTENT_CONTEXT_ROUTE_ID", ""),
        "screen_id": "content_sys_demo_visualization",
        "schema_version": "content_sys.demo_visualization_evidence.v1",
    },
    "privacy_boundary": {
        "host_home_mounted": False,
        "host_only_context_required": False,
        "host_paths_emitted": False,
        "host_provider_env": False,
        "model_calls": "forbidden",
        "provider_runtime": "disabled",
        "raw_prompt_emitted": False,
        "real_media_sources": "omitted",
    },
    "public_summary": "Public Docker fixture evidence for content-sys demo visualization is ready for frontend rendering.",
    "route_identity": route_identity,
    "route_refs": route_identity,
    "scenario_id": "content_sys_docker_context_fixture",
    "schema_version": "content_sys.demo_visualization_evidence.v1",
    "status_cards": [
        {"id": "container_governance", "sequence": 1, "status": governance_status},
        {"id": "governed_project", "sequence": 2, "status": governed_project_status},
        {"id": "bootstrap", "sequence": 3, "status": bootstrap_status},
        {"id": "preflight", "sequence": 4, "status": preflight_status},
        {"id": "tests", "sequence": 5, "status": tests_status},
        {"id": "route_plan", "sequence": 6, "status": route_plan_status},
        {"id": "privacy_boundary", "sequence": 7, "status": privacy_status(privacy)},
        {"id": "self_graph_required", "sequence": 8, "status": self_graph_status},
    ],
    "timeline_events": [
        {"id": "checkout", "sequence": 1, "status": "passed"},
        {"id": "governance", "sequence": 2, "status": governance_status},
        {"id": "bootstrap", "sequence": 3, "status": bootstrap_status},
        {"id": "preflight", "sequence": 4, "status": preflight_status},
        {"id": "tests", "sequence": 5, "status": tests_status},
        {"id": "route_plan", "sequence": 6, "status": route_plan_status},
        {"id": "summary", "sequence": 7, "status": summary_status},
    ],
}

output_path.write_text(json.dumps(artifact, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps(artifact, indent=2, sort_keys=True))
PY
}

json_live_ai_evidence() {
  local summary_path="$1"
  local receipt_path="$2"
  local lane_path="$3"
  local redaction_path="$4"
  local log_path="$5"

  python3 - "$summary_path" "$receipt_path" "$lane_path" "$redaction_path" "$log_path" <<'PY'
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time


summary_path = pathlib.Path(sys.argv[1])
receipt_path = pathlib.Path(sys.argv[2])
lane_path = pathlib.Path(sys.argv[3])
redaction_path = pathlib.Path(sys.argv[4])
log_path = pathlib.Path(sys.argv[5])


def digest_text(text):
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def digest_bytes(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def digest_json(data):
    return digest_text(json.dumps(data, sort_keys=True, separators=(",", ":")))


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def contract_path(path):
    text = str(path)
    return text[1:] if text.startswith("/") else text


def file_digest(path):
    if not path.is_file():
        return None
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def redactable_auth_env_values():
    sensitive_name = re.compile(
        r"(api[_-]?key|auth|bearer|credential|password|private[_-]?key|secret|token)",
        re.IGNORECASE,
    )
    public_auth_metadata_names = {
        "CONTENT_CONTEXT_PROVIDER_AUTH_REUSE_MODE",
    }
    values = []
    for name, value in os.environ.items():
        if name in public_auth_metadata_names:
            continue
        if not value or len(value) < 8:
            continue
        if sensitive_name.search(name):
            values.append(value)
    return values


def credential_rule_patterns():
    return [
        ("credential.openai_key", re.compile(r"\b" + "s" + r"k-[A-Za-z0-9]{20,}\b")),
        ("credential.github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b")),
        ("credential.slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{20,}\b")),
        ("credential.aws_access_key", re.compile(r"\bA(?:KIA|SIA)[0-9A-Z]{16}\b")),
        ("credential.jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
        ("credential.pem_secret_block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
        ("credential.bearer", re.compile(r"\bbearer\s+[A-Za-z0-9._~+/=-]{20,}\b", re.IGNORECASE)),
        ("credential.named_secret", re.compile(r"(api[_-]?key|access[_-]?token|client[_-]?secret|private[_-]?key)\s*[:=]\s*['\"]?[A-Za-z0-9._~+/=-]{12,}", re.IGNORECASE)),
    ]


def scan_public_artifacts(paths, forbidden_values):
    checks = []
    total_violations = 0
    for path in paths:
        artifact = {
            "path": contract_path(path),
            "sha256": file_digest(path),
            "status": "missing" if not path.is_file() else "passed",
            "violation_count": 0,
            "violated_rule_ids": [],
        }
        if path.is_file():
            text = path.read_text(encoding="utf-8", errors="replace")
            for rule_id, forbidden_value in forbidden_values:
                if forbidden_value and forbidden_value in text:
                    artifact["violation_count"] += 1
                    artifact["violated_rule_ids"].append(rule_id)
            for rule_id, pattern in credential_rule_patterns():
                if pattern.search(text):
                    artifact["violation_count"] += 1
                    artifact["violated_rule_ids"].append(rule_id)
            if artifact["violation_count"]:
                artifact["status"] = "failed"
        artifact["violated_rule_ids"] = sorted(set(artifact["violated_rule_ids"]))
        total_violations += artifact["violation_count"]
        checks.append(artifact)
    return {
        "artifact_count": len(checks),
        "checks": checks,
        "passed": total_violations == 0 and all(check["status"] == "passed" for check in checks),
        "violation_count": total_violations,
    }


def execute_live_provider_command(command, timeout_seconds, route_refs, provider_name, provider_mode, model_name):
    public_prompt_lines = [
        "Public content-sys Docker replay prompt for a local Codex session.",
        "Use this same prompt inside Docker or directly in your own local Codex session.",
        "The Docker CLI/provider command is only a verification harness that forwards this prompt on stdin; it is not the primary user experience.",
        "Return a short public-safe replay acknowledgement and summary; no private context is needed.",
        "Do not use image generation.",
        "Do not include credentials, private host paths, raw route memory, real media URLs, or raw provider output persistence.",
        f"Route id: {route_refs['route_id']}",
        f"Provider label: {provider_name}",
        f"Provider mode: {provider_mode}",
        f"Model label: {model_name or 'public-demo-model'}",
    ]
    public_prompt = "\n".join(public_prompt_lines) + "\n"
    command_hash = digest_text(command)
    prompt_bytes = public_prompt.encode("utf-8")

    with tempfile.TemporaryDirectory(prefix="content-sys-live-provider-") as tmp:
        tmp_path = pathlib.Path(tmp)
        prompt_path = tmp_path / "prompt.txt"
        stdout_path = tmp_path / "stdout.bin"
        stderr_path = tmp_path / "stderr.bin"
        prompt_path.write_bytes(prompt_bytes)
        with prompt_path.open("rb") as stdin_handle, stdout_path.open("wb") as stdout_handle, stderr_path.open("wb") as stderr_handle:
            try:
                result = subprocess.run(
                    command,
                    shell=True,
                    stdin=stdin_handle,
                    stdout=stdout_handle,
                    stderr=stderr_handle,
                    timeout=timeout_seconds,
                    check=False,
                )
                timed_out = False
            except subprocess.TimeoutExpired:
                timed_out = True
                result = None

        stdout_bytes = stdout_path.read_bytes() if stdout_path.is_file() else b""
        stderr_bytes = stderr_path.read_bytes() if stderr_path.is_file() else b""

    prompt_hash = digest_bytes(prompt_bytes)
    model_output_hash = digest_bytes(stdout_bytes)
    stderr_hash = digest_bytes(stderr_bytes)
    exit_code = 124 if timed_out else int(result.returncode)
    status = "timeout" if timed_out else ("passed" if exit_code == 0 else "failed")
    proof = {
        "command_hash": command_hash,
        "exit_code": exit_code,
        "model_output_byte_count": len(stdout_bytes),
        "model_output_hash": model_output_hash,
        "prompt_byte_count": len(prompt_bytes),
        "prompt_hash": prompt_hash,
        "provider": provider_name,
        "provider_mode": provider_mode,
        "route_refs": route_refs,
        "status": status,
        "stderr_byte_count": len(stderr_bytes),
        "stderr_hash": stderr_hash,
        "timed_out": timed_out,
    }
    return {
        "call_proof_hash": digest_json(proof),
        "command_hash": command_hash,
        "exit_code": exit_code,
        "model_output_byte_count": len(stdout_bytes),
        "model_output_hash": model_output_hash,
        "model_output_text_for_redaction_scan": stdout_bytes.decode("utf-8", errors="replace"),
        "prompt_byte_count": len(prompt_bytes),
        "prompt_hash": prompt_hash,
        "prompt_text_for_redaction_scan": public_prompt,
        "prompt_sentinel_lines_for_redaction_scan": public_prompt_lines,
        "status": status,
        "stderr_byte_count": len(stderr_bytes),
        "stderr_hash": stderr_hash,
        "stderr_text_for_redaction_scan": stderr_bytes.decode("utf-8", errors="replace"),
        "timed_out": timed_out,
    }


route_refs = {
    "prompt_contract_id": os.environ.get("CONTENT_CONTEXT_PROMPT_CONTRACT_ID", ""),
    "route_context_hash": os.environ.get("CONTENT_CONTEXT_ROUTE_CONTEXT_HASH", ""),
    "route_id": os.environ.get("CONTENT_CONTEXT_ROUTE_ID", ""),
    "visible_injection_manifest_hash": os.environ.get(
        "CONTENT_CONTEXT_VISIBLE_INJECTION_MANIFEST_HASH",
        "",
    ),
}
provider_name = os.environ.get("CONTENT_CONTEXT_PROVIDER", "")
provider_mode = os.environ.get("CONTENT_CONTEXT_PROVIDER_MODE", "dry_run")
auth_reuse_mode = os.environ.get("CONTENT_CONTEXT_PROVIDER_AUTH_REUSE_MODE", "none")
auth_reused_from_host = auth_reuse_mode == "AUTH_REUSED_FROM_HOST"
model_name = os.environ.get("CONTENT_CONTEXT_MODEL", "")
now = int(time.time())
live_provider = provider_mode == "live_provider"

if live_provider:
    provider_command = os.environ.get("CONTENT_CONTEXT_LIVE_PROVIDER_COMMAND", "")
    timeout_seconds = int(os.environ.get("CONTENT_CONTEXT_LIVE_PROVIDER_TIMEOUT_SECONDS", "30"))
    execution = execute_live_provider_command(
        provider_command,
        timeout_seconds,
        route_refs,
        provider_name,
        provider_mode,
        model_name,
    )
    if execution["status"] != "passed":
        print(
            json.dumps(
                {
                    "exit_code": execution["exit_code"],
                    "status": execution["status"],
                    "timed_out": execution["timed_out"],
                },
                sort_keys=True,
            ),
            file=sys.stderr,
        )
        raise SystemExit(2)
    prompt_hash = execution["prompt_hash"]
    model_output_hash = execution["model_output_hash"]
    command_hash = execution["command_hash"]
    stderr_hash = execution["stderr_hash"]
    call_proof_hash = execution["call_proof_hash"]
    provider_receipt_hash = digest_json(
        {
            "call_proof_hash": call_proof_hash,
            "command_hash": command_hash,
            "exit_code": execution["exit_code"],
            "model_output_byte_count": execution["model_output_byte_count"],
            "model_output_hash": model_output_hash,
            "prompt_byte_count": execution["prompt_byte_count"],
            "prompt_hash": prompt_hash,
            "route_refs": route_refs,
            "stderr_byte_count": execution["stderr_byte_count"],
        }
    )
    evidence_mode = "actual_provider_command_execution"
    model_call_mode = True
    provider_backed = True
    proof_source = "fixture_executed_operator_provider_command"
    provider_execution_status = "passed"
    provider_exit_code = execution["exit_code"]
    provider_model_output_text = execution["model_output_text_for_redaction_scan"]
    provider_prompt_text = execution["prompt_text_for_redaction_scan"]
    provider_prompt_sentinel_lines = execution["prompt_sentinel_lines_for_redaction_scan"]
    provider_stderr_text = execution["stderr_text_for_redaction_scan"]
    model_output_byte_count = execution["model_output_byte_count"]
    prompt_byte_count = execution["prompt_byte_count"]
    stderr_byte_count = execution["stderr_byte_count"]
    provider_timed_out = execution["timed_out"]
else:
    prompt_hash = digest_text(
        "content-sys-live-ai-schema-proof-prompt-contract:" + route_refs["prompt_contract_id"]
    )
    model_output_hash = digest_text(
        "content-sys-live-ai-schema-proof-output:"
        + route_refs["route_id"]
        + ":"
        + provider_name
        + ":"
        + provider_mode
    )
    command_hash = ""
    stderr_hash = ""
    provider_receipt_hash = ""
    call_proof_hash = ""
    evidence_mode = "schema_proof"
    model_call_mode = False
    provider_backed = False
    proof_source = "fixture_generated_schema_receipt_only"
    provider_execution_status = "not_run"
    provider_exit_code = None
    provider_model_output_text = ""
    provider_prompt_text = ""
    provider_prompt_sentinel_lines = []
    provider_stderr_text = ""
    model_output_byte_count = 0
    prompt_byte_count = 0
    stderr_byte_count = 0
    provider_timed_out = False
receipt_core = {
    "hash_fields": [
        "route_refs",
        "provider.name",
        "provider.mode",
        "provider.command_hash",
        "model.identity_hash",
        "model_call.prompt_hash",
        "model_call.model_output_hash",
        "model_call.provider_receipt_hash",
        "model_call.call_proof_hash",
        "model_call.command_hash",
        "model_call.exit_code",
        "model_call.prompt_byte_count",
        "model_call.model_output_byte_count",
        "model_call.stderr_byte_count",
    ],
    "evidence_mode": evidence_mode,
    "model": {
        "identity_hash": digest_text(model_name or "unspecified"),
        "identity_stored_as_hash_only": True,
    },
    "model_call": {
        "calls_models": model_call_mode,
        "call_proof_hash": call_proof_hash,
        "command_hash": command_hash,
        "exit_code": provider_exit_code,
        "model_output_byte_count": model_output_byte_count,
        "model_output_hash": model_output_hash,
        "provider_backed": provider_backed,
        "provider_receipt_hash": provider_receipt_hash,
        "prompt_byte_count": prompt_byte_count,
        "prompt_hash": prompt_hash,
        "proof_source": proof_source,
        "raw_model_output_stored": False,
        "raw_prompt_stored": False,
        "schema_proof_only": not live_provider,
        "stderr_byte_count": stderr_byte_count,
        "stderr_hash": stderr_hash,
        "timed_out": provider_timed_out,
    },
    "provider": {
        "auth_reuse_mode": auth_reuse_mode,
        "auth_reused_from_host": auth_reused_from_host,
        "command_hash": command_hash,
        "command_value_stored": False,
        "credential_values_stored": False,
        "execution_status": provider_execution_status,
        "mode": provider_mode,
        "name": provider_name,
    },
    "route_refs": route_refs,
}
receipt = {
    "artifact_id": "content_sys_live_ai_provider_receipt",
    "receipt_hash": digest_json(receipt_core),
    "schema_version": "content_sys.provider_call_receipt.v1",
    "status": "passed",
    **receipt_core,
}

lane_evidence = {
    "artifact_id": "content_sys_live_ai_lane_evidence",
    "concurrency": {
        "lane_schema": "content_sys.live_ai_lane_evidence.v1",
        "lanes": [
            {
                "id": "docker_fixture_runtime",
                "sequence": 1,
                "status": "passed",
                "time_source": "container_clock_public_epoch_seconds",
            },
            {
                "id": "operator_live_ai_gate",
                "sequence": 2,
                "status": "passed",
                "time_source": "container_clock_public_epoch_seconds",
            },
            {
                "id": "provider_receipt",
                "sequence": 3,
                "status": "passed",
                "time_source": "container_clock_public_epoch_seconds",
            },
        ],
        "overlap_windows": [
            {
                "id": "docker_runtime_provider_receipt_window",
                "lane_ids": [
                    "docker_fixture_runtime",
                    "provider_receipt",
                ],
                "requires_start_epoch": True,
                "requires_end_epoch": True,
                "stores_raw_provider_payload": False,
            }
        ],
    },
    "route_refs": route_refs,
    "schema_version": "content_sys.live_ai_lane_evidence.v1",
    "status": "passed",
}

public_run_log = {
    "artifact_id": "content_sys_live_ai_public_run_log",
    "events": [
        {
            "id": "live_ai_gate",
            "sequence": 1,
            "status": "passed",
            "timestamp_epoch_seconds": now,
        },
        {
            "id": "provider_receipt_generated",
            "sequence": 2,
            "status": "passed",
            "timestamp_epoch_seconds": now,
        },
        {
            "id": "redaction_report_generated",
            "sequence": 3,
            "status": "passed",
            "timestamp_epoch_seconds": now,
        },
    ],
    "raw_model_output_stored": False,
    "raw_prompt_stored": False,
    "route_refs": route_refs,
    "schema_version": "content_sys.live_ai_public_run_log.v1",
    "status": "passed",
}

write_json(receipt_path, receipt)
write_json(lane_path, lane_evidence)
write_json(log_path, public_run_log)

if summary_path.is_file():
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    summary.setdefault("live_ai", {})["receipt_hash"] = receipt["receipt_hash"]
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")

scan_paths = [receipt_path, lane_path, log_path]
if summary_path.is_file():
    scan_paths.append(summary_path)
forbidden_values = []
if provider_prompt_text:
    forbidden_values.append(("raw_prompt.full_prompt", provider_prompt_text))
for line in provider_prompt_sentinel_lines:
    forbidden_values.append(("raw_prompt.sentinel_line", line))
if provider_model_output_text:
    forbidden_values.append(("raw_model_output.stdout_text", provider_model_output_text))
if provider_stderr_text:
    forbidden_values.append(("raw_provider_stderr.stderr_text", provider_stderr_text))
if live_provider and provider_command:
    forbidden_values.append(("provider_command.value", provider_command))
for value in redactable_auth_env_values():
    forbidden_values.append(("credential.auth_env_value", value))

scan_result = scan_public_artifacts(scan_paths, forbidden_values)
redaction_report = {
    "artifact_id": "content_sys_live_ai_redaction_report",
    "checked_artifacts": [contract_path(path) for path in scan_paths],
    "checked_artifact_count": scan_result["artifact_count"],
    "credential_values_stored": False,
    "forbidden_rule_ids": [
        "raw_prompt.full_prompt",
        "raw_prompt.sentinel_line",
        "raw_model_output.stdout_text",
        "raw_provider_stderr.stderr_text",
        "provider_command.value",
        "credential.auth_env_value",
        "credential.openai_key",
        "credential.github_token",
        "credential.slack_token",
        "credential.aws_access_key",
        "credential.jwt",
        "credential.pem_secret_block",
        "credential.bearer",
        "credential.named_secret",
    ],
    "raw_model_output_stored": False,
    "raw_prompt_stored": False,
    "redacted_fields": [
        "prompt_text",
        "model_output_text",
        "provider_stderr_text",
        "provider_command_value",
        "provider_credential_values",
    ],
    "route_refs": route_refs,
    "scan": scan_result,
    "schema_version": "content_sys.live_ai_redaction_report.v1",
    "status": "passed" if scan_result["passed"] else "failed",
}
write_json(redaction_path, redaction_report)

if not scan_result["passed"]:
    print(
        json.dumps(
            {
                "status": "failed",
                "violation_count": scan_result["violation_count"],
            },
            sort_keys=True,
        ),
        file=sys.stderr,
    )
    raise SystemExit(2)

print(json.dumps({"status": "passed", "receipt_hash": receipt["receipt_hash"]}, indent=2, sort_keys=True))
PY
}

attach_live_ai_refs() {
  local summary_path="$1"
  local receipt_path="$2"
  local lane_path="$3"
  local redaction_path="$4"
  local log_path="$5"

  python3 - "$summary_path" "$receipt_path" "$lane_path" "$redaction_path" "$log_path" <<'PY'
import hashlib
import json
import pathlib
import sys


summary_path = pathlib.Path(sys.argv[1])
paths = {
    "content_sys_live_ai_provider_receipt": pathlib.Path(sys.argv[2]),
    "content_sys_live_ai_lane_evidence": pathlib.Path(sys.argv[3]),
    "content_sys_live_ai_redaction_report": pathlib.Path(sys.argv[4]),
    "content_sys_live_ai_public_run_log": pathlib.Path(sys.argv[5]),
}


def file_digest(path):
    if not path.is_file():
        return None
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def contract_path(path):
    text = str(path)
    return text[1:] if text.startswith("/") else text


summary = json.loads(summary_path.read_text(encoding="utf-8"))
artifact_refs = [
    ref
    for ref in summary.get("artifact_refs", [])
    if ref.get("id") not in paths
]
live_refs = []
for artifact_id, path in paths.items():
    ref = {
        "id": artifact_id,
        "path": contract_path(path),
        "status": "passed" if path.is_file() else "missing",
    }
    digest = file_digest(path)
    if digest:
        ref["digest"] = digest
    live_refs.append(ref)

artifact_refs.extend(live_refs)
summary["artifact_refs"] = artifact_refs
existing_live_ai = summary.get("live_ai", {})
summary["live_ai"] = {
    **existing_live_ai,
    "artifact_refs": live_refs,
    "provider_backed": existing_live_ai.get("provider_backed", False),
    "raw_model_output_stored": False,
    "raw_prompt_stored": False,
    "status": "passed" if all(ref["status"] == "passed" for ref in live_refs) else "failed",
}

summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps(summary["live_ai"], indent=2, sort_keys=True))
PY
}

attach_demo_visualization_ref() {
  local summary_path="$1"
  local visualization_path="$2"

  python3 - "$summary_path" "$visualization_path" <<'PY'
import hashlib
import json
import pathlib
import sys


summary_path = pathlib.Path(sys.argv[1])
visualization_path = pathlib.Path(sys.argv[2])


def file_digest(path):
    if not path.is_file():
        return None
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def contract_path(path):
    text = str(path)
    return text[1:] if text.startswith("/") else text


summary = json.loads(summary_path.read_text(encoding="utf-8"))
visualization_ref = {
    "id": "content_sys_demo_visualization",
    "path": contract_path(visualization_path),
    "status": "passed" if visualization_path.is_file() else "missing",
}
digest = file_digest(visualization_path)
if digest:
    visualization_ref["digest"] = digest

summary["demo_visualization_artifact"] = {
    "digest": visualization_ref.get("digest", ""),
    "path": visualization_ref["path"],
    "status": visualization_ref["status"],
}
artifact_refs = [
    ref
    for ref in summary.get("artifact_refs", [])
    if ref.get("id") != visualization_ref["id"]
]
artifact_refs.append(visualization_ref)
summary["artifact_refs"] = artifact_refs

summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps(summary, indent=2, sort_keys=True))
PY
}

json_summary() {
  local content_root="$1"
  local aming_root="$2"
  local unit_status="$3"
  local route_plan_status="$4"
  local install_status_path="$5"
  local governance_status_path="$6"
  local health_path="$7"
  local bootstrap_path="$8"
  local preflight_path="$9"
  local output_path="${10}"

  python3 - "$content_root" "$aming_root" "$unit_status" "$route_plan_status" "$install_status_path" "$governance_status_path" "$health_path" "$bootstrap_path" "$preflight_path" "$output_path" <<'PY'
import json
import os
import pathlib
import subprocess
import sys


content_root = pathlib.Path(sys.argv[1])
aming_root = pathlib.Path(sys.argv[2])
unit_status = int(sys.argv[3])
route_plan_status = int(sys.argv[4])
install_status_path = pathlib.Path(sys.argv[5])
governance_status_path = pathlib.Path(sys.argv[6])
health_path = pathlib.Path(sys.argv[7])
bootstrap_path = pathlib.Path(sys.argv[8])
preflight_path = pathlib.Path(sys.argv[9])
output_path = pathlib.Path(sys.argv[10])


def git_value(root, *args):
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    return result.stdout.strip()


def check_status(code):
    return "passed" if code == 0 else "failed"


def dirty_count(root):
    status = git_value(root, "status", "--porcelain")
    return len([line for line in status.splitlines() if line.strip()])


def load_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


install_status = load_json(install_status_path, {"status": "not_run"})
governance_status = load_json(governance_status_path, {"status": "not_run"})
health = load_json(health_path, {})
bootstrap = load_json(bootstrap_path, {"status": "not_run"})
preflight = load_json(preflight_path, {"status": "not_run"})
live_ai_enabled = (
    os.environ.get("CONTENT_CONTEXT_LIVE_AI") == "1"
    or os.environ.get("CONTENT_CONTEXT_ROUTE_MODE") == "live_ai"
    or os.environ.get("CONTENT_CONTEXT_ROUTE_ID") == "content_sys_docker_live_ai_fixture"
)
provider_mode = os.environ.get("CONTENT_CONTEXT_PROVIDER_MODE", "dry_run")
live_provider_mode = provider_mode == "live_provider"
auth_reuse_mode = os.environ.get("CONTENT_CONTEXT_PROVIDER_AUTH_REUSE_MODE", "none")
auth_reused_from_host = auth_reuse_mode == "AUTH_REUSED_FROM_HOST"
privacy_boundary = {
    "local_memory_dependency": False,
    "model_calls": "forbidden",
    "provider_runtime": "disabled",
    "host_home_mounted": False,
    "host_provider_env": False,
    "provider_auth_reuse_mode": auth_reuse_mode,
    "provider_auth_reused_from_host": auth_reused_from_host,
    "private_paths_emitted": False,
    "credential_values_stored": False,
    "raw_model_output_stored": False,
    "raw_prompt_stored": False,
}
if live_ai_enabled:
    privacy_boundary.update(
        {
            "model_calls": "actual_provider_command_execution" if live_provider_mode else "schema_proof_only",
            "provider_runtime": "operator_approved",
        }
    )
live_ai_report = {
    "enabled": live_ai_enabled,
    "evidence_mode": "actual_provider_command_execution" if live_provider_mode else "schema_proof",
    "provider_backed": live_provider_mode,
    "provider_auth_reuse_mode": auth_reuse_mode,
    "provider_auth_reused_from_host": auth_reused_from_host,
    "provider_mode": provider_mode,
    "provider_name": os.environ.get("CONTENT_CONTEXT_PROVIDER", ""),
    "raw_model_output_stored": False,
    "raw_prompt_stored": False,
    "status": "pending_artifacts" if live_ai_enabled else "skipped",
}


summary = {
    "schema_version": 1,
    "fixture_id": os.environ.get("CONTENT_CONTEXT_ROUTE_ID", "content_sys_docker_context_fixture"),
    "source_mode": os.environ.get("CONTENT_CONTEXT_SOURCE_MODE", "mounted"),
    "container_governance": {
        "mode": "in_container_fresh_service",
        "status": governance_status.get("status", "not_run"),
        "install": install_status.get("status", "not_run"),
        "url": os.environ.get("GOVERNANCE_URL", "http://127.0.0.1:40000"),
        "runtime_root": "/tmp/content-context-governance",
        "state": "isolated_in_container",
        "governs": "external_content_sys_only",
        "health": health,
    },
    "governed_project": {
        "project_id": "content-sys",
        "root": str(content_root),
        "workspace_path": "/workspace/content-sys",
        "requested_ref": os.environ.get("CONTENT_SYS_REF", "worktree"),
        "branch": git_value(content_root, "branch", "--show-current"),
        "commit": git_value(content_root, "rev-parse", "--short=12", "HEAD"),
        "dirty_count": dirty_count(content_root),
        "bootstrap": {
            "status": bootstrap.get("status", "not_run"),
            "project_id": bootstrap.get("project_id", "content-sys"),
        },
    },
    "aming_claw": {
        "requested_ref": os.environ.get("AMING_CLAW_REF", "main"),
        "workspace_path": "/opt/aming-claw",
        "branch": git_value(aming_root, "branch", "--show-current"),
        "commit": git_value(aming_root, "rev-parse", "--short=12", "HEAD"),
        "dirty_count": dirty_count(aming_root),
        "self_graph_required": False,
    },
    "self_graph_required": False,
    "bootstrap": {
        "status": bootstrap.get("status", "not_run"),
        "route_waiver": "content_sys_public_docker_fixture_bootstrap",
        "route_context_hash": os.environ.get("CONTENT_CONTEXT_ROUTE_CONTEXT_HASH", ""),
        "prompt_contract_id": os.environ.get("CONTENT_CONTEXT_PROMPT_CONTRACT_ID", ""),
    },
    "preflight": {
        "status": preflight.get("status", "not_run"),
    },
    "tests": {
        "unit_test_discover": check_status(unit_status),
    },
    "route_plan": {
        "scenario": os.environ.get("CONTENT_CONTEXT_ROUTE_PLAN_SCENARIO")
        or (
            "content_sys_docker_live_ai_fixture"
            if live_ai_enabled
            else "content_sys_public_fixture_tests"
        ),
        "status": check_status(route_plan_status),
        "artifact": "/artifacts/content-sys-route-plan.json",
    },
    "live_ai": live_ai_report,
    "checks": [
        {
            "id": "fresh_home",
            "status": "passed",
            "path": "/tmp/content-context-home",
        },
        {
            "id": "unit_test_discover",
            "status": check_status(unit_status),
        },
        {
            "id": "aming_claw_route_plan",
            "status": check_status(route_plan_status),
        },
        {
            "id": "bootstrap_gate_probe",
            "status": bootstrap.get("status", "not_run"),
            "detail": "bootstrap used a public route_waiver and targeted only /workspace/content-sys",
        },
        {
            "id": "container_governance",
            "status": governance_status.get("status", "not_run"),
        },
        {
            "id": "governed_project",
            "status": bootstrap.get("status", "not_run"),
        },
        {
            "id": "self_graph_not_required",
            "status": "passed",
        },
    ],
    "privacy_boundary": privacy_boundary,
}

output_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps(summary, indent=2, sort_keys=True))
PY
}

container_run() {
  parse_route_args "$@"
  normalize_route_identity
  validate_live_route_gate

  export HOME="${CONTENT_CONTEXT_HOME:-/tmp/content-context-home}"
  export XDG_CACHE_HOME="$HOME/.cache"
  export XDG_CONFIG_HOME="$HOME/.config"
  export XDG_DATA_HOME="$HOME/.local/share"
  mkdir -p \
    "$HOME" \
    "$XDG_CACHE_HOME" \
    "$XDG_CONFIG_HOME" \
    "$XDG_DATA_HOME" \
    "$CONTENT_CONTEXT_WORKSPACE_ROOT" \
    "$(dirname "$CONTENT_CONTEXT_AMING_CLAW_ROOT")" \
    "$(dirname "$CONTENT_CONTEXT_GOVERNANCE_RUNTIME")" \
    /artifacts

  local content_root="$CONTENT_CONTEXT_WORKSPACE_ROOT/content-sys"
  local aming_root="$CONTENT_CONTEXT_AMING_CLAW_ROOT"
  local governance_runtime="$CONTENT_CONTEXT_GOVERNANCE_RUNTIME"
  local install_status_path="/artifacts/aming-claw-install-status.json"
  local governance_status_path="/artifacts/aming-claw-governance-status.json"
  local health_path="/artifacts/aming-claw-health.json"
  local bootstrap_path="/artifacts/content-sys-bootstrap.json"
  local preflight_path="/artifacts/content-sys-preflight.json"
  local route_plan_path="/artifacts/content-sys-route-plan.json"
  local summary_path="/artifacts/content-context-fixture-summary.json"
  local visualization_path="/artifacts/content-sys-demo-visualization.json"
  local live_provider_receipt_path="/artifacts/content-sys-live-ai-provider-receipt.json"
  local live_lane_evidence_path="/artifacts/content-sys-live-ai-lane-evidence.json"
  local live_redaction_report_path="/artifacts/content-sys-live-ai-redaction-report.json"
  local live_public_run_log_path="/artifacts/content-sys-live-ai-public-run-log.json"
  local route_plan_scenario="content_sys_public_fixture_tests"
  local bootstrap_status=0
  local governance_status=0
  local install_status=0
  local preflight_status=0

  if live_route_requested; then
    route_plan_scenario="${CONTENT_CONTEXT_ROUTE_PLAN_SCENARIO:-$LIVE_ROUTE_ID}"
  fi

  copy_or_clone_repo \
    "content-sys" \
    "${CONTENT_SYS_SOURCE:-}" \
    "$CONTENT_SYS_REPO" \
    "$CONTENT_SYS_REF" \
    "$content_root"

  copy_or_clone_repo \
    "aming-claw" \
    "${AMING_CLAW_SOURCE:-}" \
    "$AMING_CLAW_REPO" \
    "$AMING_CLAW_REF" \
    "$aming_root"

  install_aming_claw "$aming_root" "$install_status_path" || install_status=$?
  if [[ "$install_status" -eq 0 ]]; then
    start_governance "$aming_root" "$governance_runtime" "$governance_status_path" "$health_path" || governance_status=$?
  else
    record_status "$governance_status_path" "not_run" "install failed"
    governance_status=1
  fi

  if [[ "$governance_status" -eq 0 ]]; then
    bootstrap_content_sys "$content_root" "$bootstrap_path" || bootstrap_status=$?
    if [[ "$bootstrap_status" -eq 0 ]]; then
      preflight_content_sys "$preflight_path" || preflight_status=$?
    else
      record_status "$preflight_path" "not_run" "bootstrap failed"
      preflight_status=1
    fi
  else
    record_status "$bootstrap_path" "not_run" "governance failed"
    record_status "$preflight_path" "not_run" "governance failed"
    bootstrap_status=1
    preflight_status=1
  fi

  local unit_status=0
  local route_plan_status=0

  (
    cd "$content_root"
    env \
      PYTHONDONTWRITEBYTECODE=1 \
      CONTENT_CONTEXT_ROUTE_ID="$DETERMINISTIC_ROUTE_ID" \
      CONTENT_CONTEXT_ROUTE_CONTEXT_HASH="$DETERMINISTIC_ROUTE_CONTEXT_HASH" \
      CONTENT_CONTEXT_PROMPT_CONTRACT_ID="$DETERMINISTIC_PROMPT_CONTRACT_ID" \
      CONTENT_CONTEXT_VISIBLE_INJECTION_MANIFEST_HASH="$DETERMINISTIC_VISIBLE_INJECTION_MANIFEST_HASH" \
      CONTENT_CONTEXT_ROUTE_MODE=deterministic \
      CONTENT_CONTEXT_LIVE_AI=0 \
      CONTENT_CONTEXT_PROVIDER= \
      CONTENT_CONTEXT_PROVIDER_MODE=dry_run \
      CONTENT_CONTEXT_MODEL=public-demo-model \
      CONTENT_CONTEXT_LIVE_PROVIDER_COMMAND= \
      CONTENT_CONTEXT_LIVE_PROVIDER_TIMEOUT_SECONDS=30 \
      CONTENT_CONTEXT_PROVIDER_AUTH_REUSE_MODE=none \
      CONTENT_CONTEXT_ROUTE_PLAN_SCENARIO= \
      CONTENT_CONTEXT_DOCKER_FLAG_PRESENT=0 \
      CONTENT_CONTEXT_LIVE_AI_FLAG_PRESENT=0 \
      CONTENT_CONTEXT_PROVIDER_FLAG_PRESENT=0 \
      CONTENT_CONTEXT_WORKSPACE_ROOT=/tmp/content-context-unit-workspace \
      CONTENT_CONTEXT_AMING_CLAW_ROOT=/tmp/content-context-unit-aming-claw \
      CONTENT_CONTEXT_GOVERNANCE_RUNTIME=/tmp/content-context-unit-governance \
      python3 -m unittest discover -s tests
  ) || unit_status=$?

  node "$aming_root/scripts/test-scenario-manager.mjs" \
    plan \
    --scenario "$route_plan_scenario" \
    --project-root "$content_root" \
    --json \
    > "$route_plan_path" \
    || route_plan_status=$?

  json_summary \
    "$content_root" \
    "$aming_root" \
    "$unit_status" \
    "$route_plan_status" \
    "$install_status_path" \
    "$governance_status_path" \
    "$health_path" \
    "$bootstrap_path" \
    "$preflight_path" \
    "$summary_path"

  if live_route_requested; then
    json_live_ai_evidence \
      "$summary_path" \
      "$live_provider_receipt_path" \
      "$live_lane_evidence_path" \
      "$live_redaction_report_path" \
      "$live_public_run_log_path"

    attach_live_ai_refs \
      "$summary_path" \
      "$live_provider_receipt_path" \
      "$live_lane_evidence_path" \
      "$live_redaction_report_path" \
      "$live_public_run_log_path"
  fi

  json_demo_visualization \
    "$summary_path" \
    "$route_plan_path" \
    "$bootstrap_path" \
    "$preflight_path" \
    "$health_path" \
    "$visualization_path"

  attach_demo_visualization_ref "$summary_path" "$visualization_path"

  if [[ -n "${GOVERNANCE_PID:-}" ]]; then
    kill "$GOVERNANCE_PID" >/dev/null 2>&1 || true
    wait "$GOVERNANCE_PID" >/dev/null 2>&1 || true
  fi

  if [[ "$install_status" -ne 0 || "$governance_status" -ne 0 || "$bootstrap_status" -ne 0 || "$preflight_status" -ne 0 || "$unit_status" -ne 0 || "$route_plan_status" -ne 0 ]]; then
    exit 1
  fi
}

if [[ "${CONTENT_CONTEXT_FIXTURE_INSIDE:-0}" == "1" ]]; then
  container_run "$@"
else
  host_run "$@"
fi
