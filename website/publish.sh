#!/usr/bin/env bash
# Build locally by default. --production publishes this pushed revision to dictare.io.
set -euo pipefail
cd "$(dirname "$0")"
case "${1:-}" in
  --production)
    : "${INFISICAL_PROJECT_ID:?Set the deployment project ID}"
    test -z "$(git status --porcelain -- .)" || { echo "Commit website changes first"; exit 1; }
    test "$(git rev-parse HEAD)" = "$(git rev-parse '@{upstream}')" || { echo "Push first"; exit 1; }
    ;;
  "") ;;
  *) echo "Usage: $0 [--production]" >&2; exit 2 ;;
esac
out=$(mktemp -d "${TMPDIR:-/tmp}/dictare-public.XXXXXXXX")
echo "Output: $out"
python3 build.py --output-dir "$out"
sha=$(git rev-parse HEAD)
printf '{"commit":"%.8s","time":"%s","pipeline":"manual"}\n' "$sha" "$(git log -1 --format=%cI)" > "$out/version.json"
python3 build.py --output-dir "$out" --verify-only
if [[ ${1:-} == --production ]]; then
  export PUBLIC_DIR="$out" REVISION="$sha"
  infisical run --silent --domain=https://eu.infisical.com/api --env=prod \
    --projectId="$INFISICAL_PROJECT_ID" --path=/platform/cloudflare -- python3 - <<'PYTHON'
import os

env = {key: os.environ[key] for key in ("PATH", "HOME", "CLOUDFLARE_ACCOUNT_ID")}
env["CLOUDFLARE_API_TOKEN"] = os.environ["PAGES_DEPLOY_TOKEN"]
os.execvpe("npx", ["npx", "--yes", "wrangler@4.58.0", "pages", "deploy",
                   os.environ["PUBLIC_DIR"], "--project-name", "dictare",
                   "--branch", "main", "--commit-hash", os.environ["REVISION"]], env)
PYTHON
fi
