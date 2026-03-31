#!/bin/bash
# Xiaohongshu MCP Server startup script
# Handles: Chrome wrapper (deny permission prompts), xvfb for headless servers, -headless=false mode
#
# Usage:
#   ./start_server.sh          # Start server
#   ./start_server.sh stop     # Stop server
#   ./start_server.sh restart  # Restart server
#   ./start_server.sh status   # Check server status

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
MCP_BIN="$SCRIPT_DIR/xiaohongshu-mcp-linux-amd64"
LOG_FILE="/tmp/xhs-mcp.log"
WRAPPER_BIN="/tmp/chrome-no-popup"
PORT="${XHS_MCP_PORT:-18060}"

find_chrome_bin() {
    local rod_chrome
    rod_chrome=$(ls "$HOME/.cache/rod/browser"/chromium-*/chrome 2>/dev/null | head -1)
    if [ -n "$rod_chrome" ]; then
        echo "$rod_chrome"
        return
    fi
    for bin in google-chrome chromium-browser chromium; do
        if command -v "$bin" &>/dev/null; then
            echo "$(command -v "$bin")"
            return
        fi
    done
    echo ""
}

create_chrome_wrapper() {
    local chrome_bin
    chrome_bin=$(find_chrome_bin)
    if [ -z "$chrome_bin" ]; then
        echo "Warning: Chrome binary not found. Run MCP once to let rod download Chromium."
        return 1
    fi
    cat > "$WRAPPER_BIN" <<'WRAPPER_HEAD'
#!/bin/bash
WRAPPER_HEAD
    cat >> "$WRAPPER_BIN" <<EOF
exec "$chrome_bin" \\
    --deny-permission-prompts \\
    --disable-notifications \\
    --disable-blink-features=AutomationControlled \\
    --disable-infobars \\
    --disable-dev-shm-usage \\
    --disable-background-timer-throttling \\
    --disable-renderer-backgrounding \\
    --disable-backgrounding-occluded-windows \\
    --no-first-run \\
    --no-default-browser-check \\
    --lang=zh-CN \\
    "\$@"
EOF
    chmod +x "$WRAPPER_BIN"
}

stop_server() {
    pkill -f "xiaohongshu-mcp-linux-amd64" 2>/dev/null
    sleep 1
    echo "Server stopped."
}

start_server() {
    if curl -s "http://localhost:$PORT/api/v1/login/status" &>/dev/null; then
        echo "Server already running on port $PORT."
        return 0
    fi

    create_chrome_wrapper

    local rod_opts="show"
    if [ -f "$WRAPPER_BIN" ]; then
        rod_opts="show,bin=$WRAPPER_BIN"
    fi

    if [ -z "$DISPLAY" ] || ! xdpyinfo &>/dev/null 2>&1; then
        echo "No display detected, using xvfb-run..."
        nohup xvfb-run --server-args="-screen 0 1920x1080x24" -a \
            "$MCP_BIN" -headless=false -port ":$PORT" -rod="$rod_opts" \
            > "$LOG_FILE" 2>&1 &
    else
        nohup "$MCP_BIN" -headless=false -port ":$PORT" -rod="$rod_opts" \
            > "$LOG_FILE" 2>&1 &
    fi

    echo "Waiting for server to start..."
    for i in $(seq 1 20); do
        sleep 1
        if curl -s "http://localhost:$PORT/api/v1/login/status" &>/dev/null; then
            echo "Server started on port $PORT (log: $LOG_FILE)"
            return 0
        fi
    done
    echo "Server failed to start. Check $LOG_FILE"
    return 1
}

check_status() {
    local resp
    resp=$(curl -s "http://localhost:$PORT/api/v1/login/status" 2>/dev/null)
    if [ -z "$resp" ]; then
        echo "Server not running."
        return 1
    fi
    echo "$resp" | python3 -m json.tool 2>/dev/null || echo "$resp"
}

case "${1:-start}" in
    start)   start_server ;;
    stop)    stop_server ;;
    restart) stop_server; sleep 2; start_server ;;
    status)  check_status ;;
    *)       echo "Usage: $0 {start|stop|restart|status}" ;;
esac
