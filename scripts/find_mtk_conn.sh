#!/usr/bin/env bash
set -euo pipefail
for q in \
  "vendor-mediatek-kernel_modules-connectivity-common" \
  "vendor-mediatek-kernel_modules-connectivity-wlan-adaptor" \
  "vendor-mediatek-kernel_modules-connectivity-wlan-core-gen4m" \
  "vendor-mediatek-kernel_modules-connectivity-bt"; do
  echo "=== SEARCH: $q ==="
  curl -sL "https://api.github.com/search/repositories?q=$q&per_page=5" | python3 -c 'import json,sys; d=json.load(sys.stdin); [print(" ", r["full_name"], "br="+str(r["default_branch"]), "stars="+str(r["stargazers_count"])) for r in d.get("items",[])]'
done
echo "=== SEARCH: kernel_modules connectivity 4.9 mt6765 ==="
curl -sL "https://api.github.com/search/repositories?q=mtk+connectivity+4.9+mt6765&per_page=8" | python3 -c 'import json,sys; d=json.load(sys.stdin); [print(" ", r["full_name"], "br="+str(r["default_branch"]), "stars="+str(r["stargazers_count"])) for r in d.get("items",[])]'
echo "=== SEARCH: MotorolaMobilityLLC connectivity ==="
curl -sL "https://api.github.com/search/repositories?q=org:MotorolaMobilityLLC+connectivity+mediatek&per_page=15" | python3 -c 'import json,sys; d=json.load(sys.stdin); [print(" ", r["full_name"], "br="+str(r["default_branch"])) for r in d.get("items",[])]'
