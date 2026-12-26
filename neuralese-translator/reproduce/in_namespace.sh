#!/bin/sh
# Run a command where the neuralese-translator scripts find what they expect: this repository, read-only, at
# /home/claude/gvr-toolkit, and a scratch folder as the rest of /home. Only the scratch folder is written. Linux only.
#
#   reproduce/in_namespace.sh SCRATCH_DIR COMMAND [ARGS...]
#   reproduce/in_namespace.sh ~/nt-scratch python3 gvr-toolkit/neuralese-translator/reproduce/setup_workspace.py --data
#
# The command starts in /home/claude. Your real /home is hidden inside, so use a python3 that is not installed under
# /home. Without root this needs unprivileged user namespaces; where they are disabled, run it with sudo.
set -eu
[ $# -ge 2 ] || { echo "usage: $0 SCRATCH_DIR COMMAND [ARGS...]" >&2; exit 2; }
REPO=$(cd "$(dirname "$0")/../.." && pwd)
mkdir -p "$1/claude/gvr-toolkit"
SCRATCH=$(cd "$1" && pwd)
shift
case "$SCRATCH" in /home|/home/*) echo "in_namespace: put SCRATCH_DIR outside /home (it replaces /home inside)" >&2; exit 2;; esac
case "$(command -v "$1" || true)" in /home/*) echo "in_namespace: $1 is under /home, which is hidden inside; use one installed elsewhere" >&2; exit 2;; esac
export REPO SCRATCH
inner='mount --bind "$REPO" "$SCRATCH/claude/gvr-toolkit" &&
       mount -o remount,bind,ro "$SCRATCH/claude/gvr-toolkit" &&
       mount --rbind "$SCRATCH" /home &&
       cd /home/claude && HOME=/home/claude exec "$@"'
if [ "$(id -u)" -eq 0 ]; then
    exec unshare --mount --propagation private sh -c "$inner" sh "$@"
fi
if ! unshare --user --map-root-user true 2>/dev/null; then
    echo "in_namespace: unprivileged user namespaces are not available here; run this with sudo" >&2; exit 1
fi
exec unshare --user --map-root-user --mount --propagation private sh -c "$inner" sh "$@"
