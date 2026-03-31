#!/bin/bash
# Headless: start login tool + capture QR; scan with the Xiaohongshu app within ~3 minutes.
# Requires: xvfb-run, scrot, bin/xiaohongshu-login-linux-amd64, /tmp/chrome-xhs-login (see SKILL.md).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BIN="$ROOT/bin"
IMG="$BIN/xiaohongshu_login_qr_screenshot.png"
WAIT_SEC="${LOGIN_WAIT_SEC:-180}"

"$BIN/start_server.sh" stop 2>/dev/null || true
sleep 2
pkill -f xiaohongshu-login-linux-amd64 2>/dev/null || true
pkill Xvfb 2>/dev/null || true
sleep 2

OLDCOOK="/tmp/xhs_cookies_old.$$"
cp -a "$BIN/cookies.json" "$OLDCOOK"
printf '[]\n' > "$BIN/cookies.json"
LOG="/tmp/xhs-live-login-$$.log"

cd "$BIN"
xvfb-run -a --server-args="-screen 0 1920x1080x24" \
  ./xiaohongshu-login-linux-amd64 -bin /tmp/chrome-xhs-login > "$LOG" 2>&1 &
LPID=$!
sleep 2

ARGS=$(ps -p "$(pgrep -n Xvfb)" -o args= 2>/dev/null || true)
DISP=$(echo "$ARGS" | grep -oE ':[0-9]+' | head -1)
AUTH=$(echo "$ARGS" | awk '{for(i=1;i<=NF;i++) if($i=="-auth") print $(i+1)}')

for _ in $(seq 1 80); do
  grep -q "开始登录流程" "$LOG" 2>/dev/null && break
  sleep 0.2
done
sleep 12
DISPLAY="$DISP" XAUTHORITY="$AUTH" scrot "$IMG"

echo ""
echo ">>> Updated QR image: $IMG"
echo ">>> Open it now and scan with the Xiaohongshu app (QR refreshes — scan soon)."
echo ">>> Waiting for scan, up to ${WAIT_SEC} s …"
echo ""

for s in $(seq 1 "$WAIT_SEC"); do
  if ! kill -0 "$LPID" 2>/dev/null; then
    echo "Login process exited (${s} s)"
    break
  fi
  sleep 1
done

if kill -0 "$LPID" 2>/dev/null; then
  echo "Timed out; stopping login process."
  pkill -f xiaohongshu-login-linux-amd64 2>/dev/null || true
  sleep 2
fi
wait "$LPID" 2>/dev/null || true

if grep -q "登录成功" "$LOG" 2>/dev/null; then
  echo "Login OK. Starting MCP …"
  rm -f "$OLDCOOK"
else
  echo "Login success not detected; restored previous cookies.json."
  cp -a "$OLDCOOK" "$BIN/cookies.json"
fi
rm -f "$LOG" "$OLDCOOK" 2>/dev/null || true

"$BIN/start_server.sh" start
echo ""
echo "Check status: python3 \"$ROOT/scripts/xhs_client.py\" status"
