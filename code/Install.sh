#!/bin/sh
set -eu
cd "$(dirname "$0")"
if ! python3 -c 'import venv,ensurepip' >/dev/null 2>&1; then
  echo 'Required: Python 3, venv and pip. This step may use the system package manager.'
  if [ "${1:-}" != '--yes' ]; then
    printf 'Install these dependencies? [y/N] '
    read -r answer
    case "$answer" in y|Y|s|S) ;; *) exit 1 ;; esac
  fi
  if [ "$(id -u)" = '0' ]; then elev=''; else elev='sudo'; fi
  if command -v dnf >/dev/null 2>&1; then
    $elev dnf install -y python3 python3-pip
  elif command -v apt-get >/dev/null 2>&1; then
    $elev apt-get update
    $elev apt-get install -y python3 python3-venv python3-pip
  else
    echo 'Install Python 3.11+ with venv and pip using your distribution, then retry.'
    exit 1
  fi
fi
if [ "${1:-}" = '--yes' ]; then shift; fi
exec python3 installer/install.py "$@"
