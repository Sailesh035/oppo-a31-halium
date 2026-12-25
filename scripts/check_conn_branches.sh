#!/usr/bin/env bash
set -euo pipefail
echo "=== mediatek-opensource repos ==="
curl -sL "https://api.github.com/orgs/mediatek-opensource/repos?per_page=30" | python3 -c 'import json,sys; [print(" ", r["full_name"], "br="+str(r.get("default_branch"))) for r in json.load(sys.stdin)]'
for repo in \
  "MotorolaMobilityLLC/vendor-mediatek-kernel_modules-connectivity-common" \
  "MotorolaMobilityLLC/vendor-mediatek-kernel_modules-connectivity-wlan-adaptor" \
  "MotorolaMobilityLLC/vendor-mediatek-kernel_modules-connectivity-wlan-core-gen4m" \
  "MotorolaMobilityLLC/vendor-mediatek-kernel_modules-connectivity-bt-mt66xx"; do
  echo "=== BRANCHES: $repo ==="
  git ls-remote --heads "https://github.com/$repo.git" | awk '{print $2}' | sed 's#refs/heads/##' | head -n 25
done
