import sys
from pathlib import Path

# Add the src directory to the Python path to allow importing the toolkit modules
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))

from code_review_toolkit.issue_proposer import IssueProposer  # noqa: E402

def main():
    project_root = Path(__file__).parent.parent
    kb_dir = project_root / "knowledgebase"
    env_path = Path("/media/sunil-kr/storage/workspace/.env") # User specified .env path

    try:
        proposer = IssueProposer(kb_dir=kb_dir, env_path=env_path)
        proposed_issues = proposer.propose_issues()

        if proposed_issues:
            print("\n--- Proposed Issues ---")
            for issue in proposed_issues:
                print(f"Title: {issue.get('title')}")
                print(f"Severity: {issue.get('severity')}")
                print(f"Labels: {', '.join(issue.get('labels', []))}")
                print(f"Description: {issue.get('description')[:200]}...")
                print("-" * 20)
        else:
            print("No issues proposed by the AI.")
    except ValueError as e:
        print(f"Configuration Error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    main()
