#!/usr/bin/env bash
# Local fallback for the forward-test workflow (use when GitHub Actions is not running).
#   forward/run-local.sh predict   run ~20 min before the bell: forecast, anchor on Base Sepolia, commit, push
#   forward/run-local.sh score     run ~90 min after the bell: pull the new feed rounds, score, commit, push
# Needs: pnpm, uv, foundry (cast), the test wallet keystore, and an awake, online machine. Write-once: a second
# predict for the same bell does nothing.
set -euo pipefail
cd "$(dirname "$0")/.."

KEYSTORE="${BELL_KEYSTORE:-$HOME/.foundry/keystores/bell-deployer}"
PASSFILE="${BELL_PASSFILE:-$HOME/.foundry/bell-deployer.pass}"
SEPOLIA_RPC="${BELL_SEPOLIA_RPC:-https://sepolia.base.org}"

case "${1:-}" in
predict)
  before=$(ls forward/predictions 2>/dev/null | sort || true)
  (cd cli && pnpm exec tsx src/forward.ts predict)
  new=$(comm -13 <(echo "$before") <(ls forward/predictions | sort) | head -1 || true)
  if [ -z "$new" ]; then echo "No new prediction written (already exists or refused). Nothing to anchor."; exit 0; fi
  sha=$(python3 -c "import json,sys; print(json.load(open('forward/predictions/$new'))['contentSha256'])")
  me=$(cast wallet address --keystore "$KEYSTORE" --password-file "$PASSFILE")
  tx=$(cast send "$me" "0x$sha" --keystore "$KEYSTORE" --password-file "$PASSFILE" --rpc-url "$SEPOLIA_RPC" --json | python3 -c "import json,sys; print(json.load(sys.stdin)['transactionHash'])")
  made=$(date -u +"%Y-%m-%d %H:%M")
  echo "| ${new%.json} | $made | \`$sha\` | [\`${tx:0:10}…\`](https://sepolia.basescan.org/tx/$tx) |" >> forward/anchors.md
  git add forward
  git commit -q -m "data(forward): lock the forecast for ${new%.json} (anchored on Base Sepolia)"
  git push origin main
  ;;
score)
  (cd research && uv sync -q && uv run python -m bell_research.feeds --update && uv run python -m bell_research.forward)
  git add forward research/data/feeds
  if git diff --cached --quiet; then echo "nothing to commit"; exit 0; fi
  git commit -q -m "data(forward): score the latest bell"
  git push origin main
  ;;
*) echo "usage: $0 predict|score"; exit 2 ;;
esac
