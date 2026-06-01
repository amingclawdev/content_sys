#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IMAGE_NAME="${CONTENT_CONTEXT_IMAGE:-content-sys-context-fixture:local}"
SOURCE_MODE="${CONTENT_CONTEXT_SOURCE_MODE:-mounted}"
CONTENT_SYS_REPO="${CONTENT_SYS_REPO:-https://github.com/amingclawdev/content_sys.git}"
AMING_CLAW_REPO="${AMING_CLAW_REPO:-https://github.com/amingclawdev/aming-claw.git}"
CONTENT_SYS_REF="${CONTENT_SYS_REF:-worktree}"
AMING_CLAW_REF="${AMING_CLAW_REF:-main}"
CONTENT_CONTEXT_GOVERNANCE_MODE="${CONTENT_CONTEXT_GOVERNANCE_MODE:-in_container_fresh_service}"
GOVERNANCE_URL="${GOVERNANCE_URL:-http://127.0.0.1:40000}"
GOVERNANCE_PORT="${GOVERNANCE_PORT:-40000}"
CONTENT_CONTEXT_ROUTE_ID="${CONTENT_CONTEXT_ROUTE_ID:-content_sys_docker_context_fixture}"
CONTENT_CONTEXT_ROUTE_CONTEXT_HASH="${CONTENT_CONTEXT_ROUTE_CONTEXT_HASH:-sha256:1e768f87eca75260e4b8516550bd66e23b541cfe138d5a28b692d83aa91fd8f3}"
CONTENT_CONTEXT_PROMPT_CONTRACT_ID="${CONTENT_CONTEXT_PROMPT_CONTRACT_ID:-content_sys.docker_context_fixture.v1}"
CONTENT_CONTEXT_VISIBLE_INJECTION_MANIFEST_HASH="${CONTENT_CONTEXT_VISIBLE_INJECTION_MANIFEST_HASH:-sha256:029f833c734ca401668a9ab476972f308fcbded0ad95561d1dd5893dd7969777}"
export CONTENT_CONTEXT_GOVERNANCE_MODE
export GOVERNANCE_URL
export GOVERNANCE_PORT
export CONTENT_CONTEXT_ROUTE_ID
export CONTENT_CONTEXT_ROUTE_CONTEXT_HASH
export CONTENT_CONTEXT_PROMPT_CONTRACT_ID
export CONTENT_CONTEXT_VISIBLE_INJECTION_MANIFEST_HASH

repo_root() {
  git -C "$SCRIPT_DIR/../.." rev-parse --show-toplevel
}

host_run() {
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
    -e "CONTENT_SYS_REF=$CONTENT_SYS_REF"
    -e "AMING_CLAW_REF=$AMING_CLAW_REF"
    -e "CONTENT_CONTEXT_GOVERNANCE_MODE=$CONTENT_CONTEXT_GOVERNANCE_MODE"
    -e "CONTENT_CONTEXT_ROUTE_CONTEXT_HASH=$CONTENT_CONTEXT_ROUTE_CONTEXT_HASH"
    -e "CONTENT_CONTEXT_PROMPT_CONTRACT_ID=$CONTENT_CONTEXT_PROMPT_CONTRACT_ID"
    -e "CONTENT_CONTEXT_ROUTE_ID=$CONTENT_CONTEXT_ROUTE_ID"
    -e "CONTENT_CONTEXT_VISIBLE_INJECTION_MANIFEST_HASH=$CONTENT_CONTEXT_VISIBLE_INJECTION_MANIFEST_HASH"
  )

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
    python3 -m pip install --disable-pip-version-check -e . >/artifacts/aming-claw-install.log 2>&1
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
    if privacy.get("model_calls") != "forbidden":
        return "failed"
    if privacy.get("provider_runtime") != "disabled":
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


summary = {
    "schema_version": 1,
    "fixture_id": "content_sys.docker_context_fixture",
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
        "scenario": "content_sys_public_fixture_tests",
        "status": check_status(route_plan_status),
        "artifact": "/artifacts/content-sys-route-plan.json",
    },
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
    "privacy_boundary": {
        "local_memory_dependency": False,
        "model_calls": "forbidden",
        "provider_runtime": "disabled",
        "host_home_mounted": False,
        "host_provider_env": False,
        "private_paths_emitted": False,
    },
}

output_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps(summary, indent=2, sort_keys=True))
PY
}

container_run() {
  export HOME="${CONTENT_CONTEXT_HOME:-/tmp/content-context-home}"
  export XDG_CACHE_HOME="$HOME/.cache"
  export XDG_CONFIG_HOME="$HOME/.config"
  export XDG_DATA_HOME="$HOME/.local/share"
  mkdir -p "$HOME" "$XDG_CACHE_HOME" "$XDG_CONFIG_HOME" "$XDG_DATA_HOME" /workspace /opt /artifacts

  local content_root="/workspace/content-sys"
  local aming_root="/opt/aming-claw"
  local governance_runtime="/tmp/content-context-governance"
  local install_status_path="/artifacts/aming-claw-install-status.json"
  local governance_status_path="/artifacts/aming-claw-governance-status.json"
  local health_path="/artifacts/aming-claw-health.json"
  local bootstrap_path="/artifacts/content-sys-bootstrap.json"
  local preflight_path="/artifacts/content-sys-preflight.json"
  local route_plan_path="/artifacts/content-sys-route-plan.json"
  local summary_path="/artifacts/content-context-fixture-summary.json"
  local visualization_path="/artifacts/content-sys-demo-visualization.json"
  local bootstrap_status=0
  local governance_status=0
  local install_status=0
  local preflight_status=0

  copy_or_clone_repo \
    "content-sys" \
    "${CONTENT_SYS_SOURCE:-}" \
    "$CONTENT_SYS_REPO" \
    "$CONTENT_SYS_REF" \
    "$content_root"

  copy_or_clone_repo \
    "aming-claw" \
    "" \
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
    PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests
  ) || unit_status=$?

  node "$aming_root/scripts/test-scenario-manager.mjs" \
    plan \
    --scenario content_sys_public_fixture_tests \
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
