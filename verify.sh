#!/bin/zsh
# One-time boot verification for the inkling-code serving stack.
set -uo pipefail
PORT="${PORT:-8090}"
BASE="http://127.0.0.1:$PORT"
fail=0

echo "== 1. health"
curl -fsS --max-time 5 "$BASE/health" >/dev/null 2>&1 && echo "health: ok" || { echo "health: FAILED (server up?)"; fail=1; }

echo "== 2. model list"
curl -fsS --max-time 5 "$BASE/v1/models" | python3 -c "import json,sys; print([m['id'] for m in json.load(sys.stdin)['data']])" || fail=1

echo "== 3. one completion (thinking blocks visible?)"
curl -fsS --max-time 120 "$BASE/v1/chat/completions" -H 'Content-Type: application/json' -d '{
  "model": "inkling-pi",
  "messages": [{"role":"user","content":"Reply with exactly: ok"}],
  "max_tokens": 512 }' | python3 -c "
import json,sys
r=json.load(sys.stdin)
m=r['choices'][0]['message']
print('content:', (m.get('content') or '')[:80])
print('reasoning present:', bool(m.get('reasoning_content') or m.get('reasoning')))
print('usage:', r.get('usage'))" || fail=1

echo "== 4. KV-cache line (closes the ±2x memory estimate)"
grep -i "kv[-_ ]cache\|kv size" splash.log 2>/dev/null | tail -3 || echo "no KV line found in splash.log"

echo "== 5. drafter acceptance / tok/s (run twice: with and without --draft-model)"
echo "   manual: time a ~512-token generation via /v1/chat/completions, compare usage + wall time"

[ $fail -eq 0 ] && echo "VERIFY: all critical checks passed" || echo "VERIFY: failures above"
