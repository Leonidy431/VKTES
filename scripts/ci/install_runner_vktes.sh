#!/usr/bin/env bash
# Self-hosted GitHub Actions runner for Leonidy431/VKTES on the dev server.
# Run BY THE OPERATOR on the dev server. The registration token (valid 1 h,
# GitHub → Settings → Actions → Runners → New self-hosted runner) is read
# from RUNNER_TOKEN or a hidden prompt — never from argv, chat or the repo.
#   ./install_runner_vktes.sh          # asks for the token
#   ./install_runner_vktes.sh remove   # deregister — ONLY the operator, by his word (CLAUDE.md taboo)
set -euo pipefail
VERSION=2.321.0
URL=https://github.com/Leonidy431/VKTES
DIR=$HOME/actions-runner-vktes
NAME=devserver-vktes
LABELS=vktes,devserver
mkdir -p "$DIR" && cd "$DIR"
if [ ! -f config.sh ]; then
  curl -fsSL -o r.tgz "https://github.com/actions/runner/releases/download/v${VERSION}/actions-runner-linux-x64-${VERSION}.tar.gz"
  tar xzf r.tgz && rm r.tgz
fi
if [ -z "${RUNNER_TOKEN:-}" ]; then read -rsp "Runner token: " RUNNER_TOKEN; echo; fi
if [ "${1:-}" = remove ]; then
  sudo ./svc.sh stop || true; sudo ./svc.sh uninstall || true
  ./config.sh remove --token "$RUNNER_TOKEN"; exit 0
fi
sudo ./svc.sh stop 2>/dev/null || true; sudo ./svc.sh uninstall 2>/dev/null || true
./config.sh --url "$URL" --token "$RUNNER_TOKEN" --name "$NAME" --labels "$LABELS" --unattended --replace
unset RUNNER_TOKEN
sudo ./svc.sh install && sudo ./svc.sh start && sudo ./svc.sh status | head -5
# Python 3.11 + deps for the CI job (once):
python3 -m pip install --user -q ruff mypy pytest pytest-cov || true
