#!/bin/bash

# Gemini CLI Self-Improvement Automation
# Systematically triggers discussions and captures responses

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
DATA_DIR="$PROJECT_ROOT/data"
RESPONSES_FILE="$DATA_DIR/gemini_responses.json"
GEMINI_CMD="$HOME/.npm-global/bin/gemini"

# Ensure data directory exists
mkdir -p "$DATA_DIR"

# Initialize responses file if it doesn't exist
if [[ ! -f "$RESPONSES_FILE" ]]; then
    echo '{"sessions": []}' > "$RESPONSES_FILE"
fi

# Systematic discussion prompts
PROMPTS=(
    "Analyze code quality and suggest specific improvements with priority levels"
    "Review architecture patterns and identify potential refactoring opportunities"
    "Examine testing coverage and propose additional test scenarios"
    "Evaluate security practices and recommend enhancements"
    "Assess documentation completeness and suggest improvements"
    "Review workflow automation and identify optimization opportunities"
)

# Capture gemini response with metadata
capture_response() {
    local prompt="$1"
    local timestamp=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
    local session_id=$(date +%s)
    
    echo "🤖 Triggering discussion: $prompt"
    
    # Run gemini and capture response
    local response_json
    if response_json=$("$GEMINI_CMD" -m gemini-2.5-flash -p "$prompt" \
        --include-directories "$PROJECT_ROOT" \
        --output-format json 2>/dev/null); then
        
        # Create session entry
        local session_entry=$(jq -n \
            --arg id "$session_id" \
            --arg timestamp "$timestamp" \
            --arg prompt "$prompt" \
            --argjson response "$response_json" \
            '{
                id: $id,
                timestamp: $timestamp,
                prompt: $prompt,
                response: $response.response,
                stats: $response.stats,
                processed: false
            }')
        
        # Append to responses file
        jq --argjson session "$session_entry" \
            '.sessions += [$session]' \
            "$RESPONSES_FILE" > "${RESPONSES_FILE}.tmp" && \
            mv "${RESPONSES_FILE}.tmp" "$RESPONSES_FILE"
        
        # Store in database
        echo "$session_entry" | python3 -c "
import json, sys
sys.path.append('$SCRIPT_DIR')
from knowledge_db import KnowledgeDB
db = KnowledgeDB()
session = json.load(sys.stdin)
db.store_session(session)
"
        
        echo "✅ Response captured (Session: $session_id)"
        return 0
    else
        echo "❌ Failed to get response for: $prompt"
        return 1
    fi
}

# Process responses and generate proposals
process_responses() {
    echo "📋 Processing unprocessed responses..."
    
    local unprocessed_count=$(jq '[.sessions[] | select(.processed == false)] | length' "$RESPONSES_FILE")
    
    if [[ "$unprocessed_count" -eq 0 ]]; then
        echo "No unprocessed responses found."
        return 0
    fi
    
    echo "Found $unprocessed_count unprocessed responses"
    
    # Extract actionable suggestions
    jq -r '.sessions[] | select(.processed == false) | 
        "Session: " + .id + "\n" +
        "Prompt: " + .prompt + "\n" +
        "Response: " + .response + "\n" +
        "---"' "$RESPONSES_FILE" > "$DATA_DIR/latest_suggestions.txt"
    
    echo "📝 Suggestions extracted to: $DATA_DIR/latest_suggestions.txt"
    
    # Generate improvement proposals
    generate_proposals
    
    # Mark as processed
    jq '(.sessions[] | select(.processed == false)).processed = true' \
        "$RESPONSES_FILE" > "${RESPONSES_FILE}.tmp" && \
        mv "${RESPONSES_FILE}.tmp" "$RESPONSES_FILE"
}

# Generate improvement proposals from responses
generate_proposals() {
    echo "🔄 Generating improvement proposals..."
    
    local proposal_count=0
    
    # Process each unprocessed session
    jq -c '.sessions[] | select(.processed == false)' "$RESPONSES_FILE" | while read -r session; do
        local session_id=$(echo "$session" | jq -r '.id')
        local response=$(echo "$session" | jq -r '.response')
        
        # Check if response contains actionable improvements
        if echo "$response" | grep -qi "improve\|enhance\|fix\|optimize\|refactor"; then
            local proposal_id="GEMINI-$(date +%Y%m%d)-$session_id"
            local proposal_file="$PROJECT_ROOT/docs/improvements/$proposal_id.md"
            
            # Create proposal from template
            cat > "$proposal_file" << EOF
# $proposal_id: Gemini-Suggested Improvements

**ID:** $proposal_id  
**Category:** Code Quality  
**Status:** Draft  
**Priority:** Medium  
**Author:** Gemini Automation  
**Reviewers:** @team  
**Created:** $(date -u +"%Y-%m-%d")

## Summary
Automated improvement suggestions from Gemini analysis.

## Details
$response

## Implementation Plan
- [ ] Review suggestions
- [ ] Prioritize improvements
- [ ] Implement changes
- [ ] Test and validate

## Notes
Generated from Gemini session: $session_id
EOF
            
            echo "📄 Created proposal: $proposal_id"
            ((proposal_count++))
        fi
    done
    
    if [[ $proposal_count -gt 0 ]]; then
        echo "✅ Generated $proposal_count improvement proposals"
        # Trigger workflow sync
        if [[ -f "$PROJECT_ROOT/scripts/workflow_automation.py" ]]; then
            python3 "$PROJECT_ROOT/scripts/workflow_automation.py" sync_dashboard
        fi
    fi
}

# Main execution
main() {
    echo "🚀 Starting Gemini Self-Improvement Automation"
    echo "Project: $PROJECT_ROOT"
    echo "Responses: $RESPONSES_FILE"
    echo ""
    
    # Run systematic discussions
    for prompt in "${PROMPTS[@]}"; do
        capture_response "$prompt"
        sleep 2  # Rate limiting
    done
    
    echo ""
    process_responses
    
    echo ""
    echo "🎯 Automation complete. Check $DATA_DIR for results."
}

# Execute if run directly
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi
