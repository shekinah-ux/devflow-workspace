#!/bin/bash
# Latest consolidation entry point - stable versions
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LATEST_DIR="$SCRIPT_DIR/latest"

get_latest_version() {
    local latest=$(ls "$LATEST_DIR"/latest_v*.py 2>/dev/null | \
                   sed 's/.*latest_v\([0-9]\+\)\.py/\1/' | \
                   sort -n | tail -1)
    echo "${latest:-1}"
}

main() {
    local version="${1:-$(get_latest_version)}"
    local module="latest_v${version}.py"
    local module_path="$LATEST_DIR/$module"
    
    if [[ ! -f "$module_path" ]]; then
        echo "❌ Latest version $version not found: $module_path"
        echo "Available versions:"
        ls "$LATEST_DIR"/latest_v*.py 2>/dev/null | sed 's/.*latest_v\([0-9]\+\)\.py/  v\1/' || echo "  None"
        exit 1
    fi
    
    echo "✅ Running latest v$version: $module"
    export PYTHONPATH="$LATEST_DIR:${PYTHONPATH:-}"
    python3 "$module_path" "${@:2}"
}

if [[ "${1:-}" == "--help" ]] || [[ "${1:-}" == "-h" ]]; then
    echo "Usage: $0 [version] [args...]"
    echo "  version: latest version (default: latest)"
    echo "  args:    arguments passed to latest module"
    exit 0
fi

main "$@"
