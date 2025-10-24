#!/bin/bash
# Preview consolidation entry point - testing versions
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PREVIEW_DIR="$SCRIPT_DIR/preview"

get_latest_version() {
    local latest=$(ls "$PREVIEW_DIR"/preview_v*.py 2>/dev/null | \
                   sed 's/.*preview_v\([0-9]\+\)\.py/\1/' | \
                   sort -n | tail -1)
    echo "${latest:-1}"
}

main() {
    local version="${1:-$(get_latest_version)}"
    local module="preview_v${version}.py"
    local module_path="$PREVIEW_DIR/$module"
    
    if [[ ! -f "$module_path" ]]; then
        echo "❌ Preview version $version not found: $module_path"
        echo "Available versions:"
        ls "$PREVIEW_DIR"/preview_v*.py 2>/dev/null | sed 's/.*preview_v\([0-9]\+\)\.py/  v\1/' || echo "  None"
        exit 1
    fi
    
    echo "🔍 Running preview v$version: $module"
    export PYTHONPATH="$PREVIEW_DIR:${PYTHONPATH:-}"
    python3 "$module_path" "${@:2}"
}

if [[ "${1:-}" == "--help" ]] || [[ "${1:-}" == "-h" ]]; then
    echo "Usage: $0 [version] [args...]"
    echo "  version: preview version (default: latest)"
    echo "  args:    arguments passed to preview module"
    exit 0
fi

main "$@"
