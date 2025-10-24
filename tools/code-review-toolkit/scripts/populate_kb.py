import sys
from pathlib import Path

# Add the src directory to the Python path to allow importing the toolkit modules
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))

from dataclasses import asdict
from dotenv import load_dotenv
from code_review_toolkit.ai_reviewer import AICodeReviewer  # noqa: E402
from code_review_toolkit.pattern_learner import PatternLearner  # noqa: E402

# Load environment variables from .env file at the workspace root
env_path = Path("/media/sunil-kr/storage/workspace/.env")
load_dotenv(dotenv_path=env_path)

def main():
    # 1. Define the target codebase to review
    target_project_path = Path("/media/sunil-kr/storage/workspace/packages/devflow-intelligence")
    
    # Define the primary model for the initial review
    PRIMARY_REVIEW_MODEL = 'gemini-2.5-pro'

    # 2. Run the code review tool
    print(f"Running AI code review on the target project using {PRIMARY_REVIEW_MODEL}...")
    # Passing the primary_model to the AICodeReviewer constructor
    reviewer = AICodeReviewer(
        provider="gemini_api", 
        repo_root=target_project_path,
        primary_model=PRIMARY_REVIEW_MODEL 
    ) 
    
    # Increase max_files and force_review to ensure knowledgebase population
    findings = reviewer.review_directory(target_project_path, patterns=["**/*.py"], max_files=200, force_review=True)

    if not findings:
        print("No findings were generated. The knowledgebase will not be populated.\n")
        return

    print(f"Generated {len(findings)} findings.")

    # 3. Define the knowledgebase directory
    kb_dir = Path(__file__).parent.parent / "knowledgebase"
    kb_dir.mkdir(exist_ok=True)

    # 4. Instantiate PatternLearner
    print(f"Initializing PatternLearner with knowledgebase directory: {kb_dir}")
    pattern_learner = PatternLearner(kb_dir=kb_dir)

    # 5. Feed the findings to the PatternLearner
    print("Learning patterns from the findings...")
    pattern_learner.learn_from_findings([asdict(f) for f in findings]) # Convert findings to dicts

    print("Knowledgebase population complete.")
    print("Top issues found:")
    for issue in pattern_learner.get_top_issues():
        print(f"- {issue['pattern']}: {issue['example']} (Severity: {issue['severity']})")

if __name__ == "__main__":
    main()
