#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IMAGE_NAME="${CONTENT_CONTEXT_IMAGE:-content-sys-context-fixture:local}"
SOURCE_MODE="${CONTENT_CONTEXT_SOURCE_MODE:-mounted}"
CONTENT_SYS_REPO="${CONTENT_SYS_REPO:-https://github.com/amingclawdev/content_sys.git}"
AMING_CLAW_REPO="${AMING_CLAW_REPO:-https://github.com/amingclawdev/aming-claw.git}"
CONTENT_SYS_REF="${CONTENT_SYS_REF:-worktree}"
AMING_CLAW_REF="${AMING_CLAW_REF:-main}"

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
  )

  if [[ "$SOURCE_MODE" == "mounted" ]]; then
    docker_args+=(
      -v "$content_root:/source/content-sys:ro"
      -e "CONTENT_SYS_SOURCE=/source/content-sys"
    )
  fi

  if [[ -n "${AMING_CLAW_SOURCE:-}" ]]; then
    docker_args+=(
      -v "$AMING_CLAW_SOURCE:/source/aming-claw:ro"
      -e "AMING_CLAW_SOURCE=/source/aming-claw"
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

json_summary() {
  local content_root="$1"
  local aming_root="$2"
  local unit_status="$3"
  local route_plan_status="$4"
  local output_path="$5"

  python3 - "$content_root" "$aming_root" "$unit_status" "$route_plan_status" "$output_path" <<'PY'
import json
import os
import pathlib
import subprocess
import sys


content_root = pathlib.Path(sys.argv[1])
aming_root = pathlib.Path(sys.argv[2])
unit_status = int(sys.argv[3])
route_plan_status = int(sys.argv[4])
output_path = pathlib.Path(sys.argv[5])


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


summary = {
    "schema_version": 1,
    "fixture_id": "content_sys.docker_context_fixture",
    "source_mode": os.environ.get("CONTENT_CONTEXT_SOURCE_MODE", "mounted"),
    "content_sys": {
        "requested_ref": os.environ.get("CONTENT_SYS_REF", "worktree"),
        "branch": git_value(content_root, "branch", "--show-current"),
        "commit": git_value(content_root, "rev-parse", "--short=12", "HEAD"),
        "dirty_count": dirty_count(content_root),
    },
    "aming_claw": {
        "requested_ref": os.environ.get("AMING_CLAW_REF", "main"),
        "branch": git_value(aming_root, "branch", "--show-current"),
        "commit": git_value(aming_root, "rev-parse", "--short=12", "HEAD"),
        "dirty_count": dirty_count(aming_root),
    },
    "checks": [
        {
            "id": "fresh_home",
            "status": "passed",
            "path": os.environ.get("HOME", ""),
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
            "status": "not_run",
            "detail": "write bootstrap remains gated by public route context in this fixture",
        },
    ],
    "privacy_boundary": {
        "local_memory_dependency": False,
        "model_calls": "forbidden",
        "provider_runtime": "disabled",
    },
}

output_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps(summary, indent=2, sort_keys=True))
PY
}

container_run() {
  export HOME="${CONTENT_CONTEXT_HOME:-/tmp/content-context-home}"
  mkdir -p "$HOME" /workspace /artifacts

  local content_root="/workspace/content-sys"
  local aming_root="/workspace/aming-claw"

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
    > /artifacts/content-sys-route-plan.json \
    || route_plan_status=$?

  json_summary "$content_root" "$aming_root" "$unit_status" "$route_plan_status" /artifacts/content-context-fixture-summary.json

  if [[ "$unit_status" -ne 0 || "$route_plan_status" -ne 0 ]]; then
    exit 1
  fi
}

if [[ "${CONTENT_CONTEXT_FIXTURE_INSIDE:-0}" == "1" ]]; then
  container_run "$@"
else
  host_run "$@"
fi
