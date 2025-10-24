
import sys
from pathlib import Path
# Add the src directory to the Python path to allow importing the toolkit modules
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))

import json
from code_review_toolkit.pattern_learner import PatternLearner, Pattern  # noqa: E402

def main():
    # Define paths
    old_kb_path = Path("/media/sunil-kr/storage/workspace/archive/Projects/dev-refactor (2)/dev-refactor-tools (2)/knowledge_base/review_patterns.json")
    new_kb_dir = Path(__file__).parent.parent / "knowledgebase"

    # Load old knowledgebase
    if not old_kb_path.exists():
        print(f"Old knowledgebase file not found at: {old_kb_path}")
        return

    try:
        with open(old_kb_path) as f:
            old_patterns = json.load(f)
    except json.JSONDecodeError:
        print(f"Error decoding JSON from {old_kb_path}")
        return

    print(f"Loaded {len(old_patterns)} file types from old knowledgebase.")

    # Load new knowledgebase
    pattern_learner = PatternLearner(kb_dir=new_kb_dir)
    new_patterns = pattern_learner.patterns

    # Migrate patterns
    migrated_count = 0
    for file_type, issues in old_patterns.items():
        for issue_type, data in issues.items():
            # Create a key for the new knowledgebase
            # I'll use a simple key for now, this can be improved
            pattern_key = f"{issue_type}_{data.get('severity', 'low')}"

            if pattern_key in new_patterns:
                # Update existing pattern
                pattern = new_patterns[pattern_key]
                pattern.frequency += data.get("count", 0)
                for example in data.get("examples", []):
                    if example.get("message") not in pattern.examples:
                        pattern.examples.append(example.get("message", ""))
            else:
                # Create new pattern
                new_patterns[pattern_key] = Pattern(
                    pattern_type=issue_type,
                    description=data.get("examples", [{}])[0].get("message", ""),
                    frequency=data.get("count", 0),
                    severity=data.get("severity", "low"),
                    examples=[example.get("message", "") for example in data.get("examples", [])],
                    last_seen=data.get("last_seen", "") # This field might not exist in the old format
                )
            migrated_count += 1

    # Save the updated knowledgebase
    pattern_learner._save_patterns()

    print(f"Migration complete. Migrated {migrated_count} patterns.")
    print(f"New knowledgebase size: {len(new_patterns)}")

if __name__ == "__main__":
    main()
