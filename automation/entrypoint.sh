#!/bin/sh
# Screen, remote view and browser tools for the worker. CDP stays inside this container; the browser tools (for the Claude
# routine) and noVNC are published on the host's loopback only (docker-compose.yml). No VNC password, no remote view.
set -e

# Coolify hands every service every variable of the application (database password, AI keys…). The browser opens other
# people's pages: nothing it starts gets more than this list.
for name in $(env | cut -d= -f1); do
    case "$name" in
        PATH|HOME|HOSTNAME|LANG|LC_*|PWD|PYTHON*|GPG_KEY|PLAYWRIGHT_*|WORKER_ID|EXTENSION_DIR|ARTIFACTS_DIR|RUN_DIR) ;;
        CAREEROPS_API_BASE|CAREEROPS_WORKER_TOKEN|CAPTCHA_SERVER_PORT|VNC_PASSWORD|VNC_NOPW|BROWSER_MODE|BROWSER_EXTRA_ARGS|BROWSER_IGNORE_HTTPS_ERRORS) ;;
        *) unset "$name" ;;
    esac
done

export DISPLAY=:99
rm -f /tmp/.X99-lock /tmp/.X11-unix/X99   # left by a container that was killed: Xvfb would refuse to start
Xvfb :99 -screen 0 1400x1000x24 -nolisten tcp &
sleep 1
fluxbox >/dev/null 2>&1 &

if [ "${VNC_NOPW:-false}" = "true" ] || [ "${VNC_NOPW:-}" = "1" ]; then
    x11vnc -display :99 -forever -shared -rfbport 5900 -localhost -quiet -nopw >/dev/null 2>&1 &
    websockify --web /usr/share/novnc 6080 localhost:5900 >/dev/null 2>&1 &
elif [ -n "$VNC_PASSWORD" ]; then
    x11vnc -display :99 -forever -shared -rfbport 5900 -localhost -quiet -passwd "$VNC_PASSWORD" >/dev/null 2>&1 &
    websockify --web /usr/share/novnc 6080 localhost:5900 >/dev/null 2>&1 &
else
    echo "Neither VNC_NOPW=true nor VNC_PASSWORD set: noVNC is off"
fi

unset VNC_PASSWORD VNC_NOPW   # only x11vnc needed them

mkdir -p /data/profiles /data/run
# the Claude routine works in /tmp/careerops-run/<id> on the host; here that path leads to the action's CV and cover letter
ln -sfn /data/run /tmp/careerops-run
cd /data/run

# The browser tools the Claude routine uses, one per browser. They only hold the CV and cover letter of the action (cwd).
# No --allowed-origins on the LinkedIn one: it applies to the whole browser and would cut the extension off from the backend,
# and it is no security boundary anyway. What holds the agent to its target: the tool list, and run.py auditing every navigation.
# The company-site one may refuse LinkedIn outright, on top of having no session there.
playwright-mcp --cdp-endpoint http://127.0.0.1:9222 --host 0.0.0.0 --port 8931 --allowed-hosts '*' --allow-unrestricted-file-access >/dev/null 2>&1 &
playwright-mcp --cdp-endpoint http://127.0.0.1:9223 --host 0.0.0.0 --port 8932 --allowed-hosts '*' \
    --allow-unrestricted-file-access \
    --snapshot-mode none --image-responses omit --console-level error \
    --blocked-origins 'https://www.linkedin.com;https://linkedin.com' >/dev/null 2>&1 &
# more agents on company sites in parallel (slots 2-4 on 8933-8935, 2026-11-19): same browser, each session in its own
# fresh context (--isolated); worker/browser.py restarts them with the company-site browser
for port in 8933; do   # 2 company-site agents since 2026-11-29 (memory); worker/browser.py ATS_SLOTS
    playwright-mcp --cdp-endpoint http://127.0.0.1:9223 --host 0.0.0.0 --port $port --allowed-hosts '*' \
        --allow-unrestricted-file-access --isolated \
        --snapshot-mode none --image-responses omit --console-level error \
        --blocked-origins 'https://www.linkedin.com;https://linkedin.com' >/dev/null 2>&1 &
done

cd /app
exec python -m worker.main
