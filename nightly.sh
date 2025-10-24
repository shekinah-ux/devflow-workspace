#!/bin/bash
# Nightly consolidation entry point - experimental features
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NIGHTLY_DIR="$SCRIPT_DIR/nightly"

# Auto-detect latest nightly version
get_latest_version() {
    local latest=$(ls "$NIGHTLY_DIR"/nightly_v*.py 2>/dev/null | \
                   sed 's/.*nightly_v\([0-9]\+\)\.py/\1/' | \
                   sort -n | tail -1)
    echo "${latest:-1}"
}

# Main execution
main() {
    local version="${1:-$(get_latest_version)}"
    local module="nightly_v${version}.py"
    local module_path="$NIGHTLY_DIR/$module"
    
    if [[ ! -f "$module_path" ]]; then
        echo "❌ Nightly version $version not found: $module_path"
        echo "Available versions:"
        ls "$NIGHTLY_DIR"/nightly_v*.py 2>/dev/null | sed 's/.*nightly_v\([0-9]\+\)\.py/  v\1/' || echo "  None"
        exit 1
    fi
    
    echo "🌙 Running nightly v$version: $module"
    export PYTHONPATH="$NIGHTLY_DIR:${PYTHONPATH:-}"
    python3 "$module_path" "${@:2}"
}

# Help
if [[ "${1:-}" == "--help" ]] || [[ "${1:-}" == "-h" ]]; then
    echo "Usage: $0 [version] [args...]"
    echo "  version: nightly version (default: latest)"
    echo "  args:    arguments passed to nightly module"
    echo ""
    echo "Examples:"
    echo "  $0           # Run latest nightly"
    echo "  $0 2         # Run nightly v2"
    echo "  $0 3 --help  # Run nightly v3 with --help"
    exit 0
fi

main "$@"
