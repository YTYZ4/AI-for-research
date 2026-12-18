#!/bin/zsh
set -eu
cd "${0:A:h:h}"
if /usr/bin/curl -fsS --max-time 2 http://127.0.0.1:8767/api/start 2>/dev/null | /usr/bin/grep -q '"model-classroom"'; then
  /usr/bin/open http://127.0.0.1:8767/
else
  exec .venv/bin/python -m classroom --port 8767 --open
fi
