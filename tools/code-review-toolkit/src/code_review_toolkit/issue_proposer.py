import os
import json
from pathlib import Path
from typing import List, Dict
import google.generativeai as genai
from google.api_core import exceptions as google_exceptions 
from dotenv import load_dotenv

# Assuming these are available in your project structure
from code_review_toolkit.pattern_learner import PatternLearner 

class IssueProposer:
    # Defining the model priority as requested: Pro (default) -> Flash -> Flash-Lite
    MODEL_PRIORITY = ['gemini-2.5-flash-lite', 'gemini-2.5-flash', 'gemini-2.5-pro']

    def __init__(self, kb_dir: Path, env_path: Path):
        load_dotenv(dotenv_path=env_path)
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY not found in .env file.")
        
        genai.configure(api_key=self.gemini_api_key)
        # Initialize the client, models will be selected in propose_issues
        self.client = genai.Client()
        self.pattern_learner = PatternLearner(kb_dir=kb_dir)

    def propose_issues(self) -> List[Dict]:
        """
        Analyzes the knowledgebase and proposes new issues based on recurring patterns,
        with a fallback mechanism across the defined models.
        """
        top_issues = self.pattern_learner.get_top_issues(limit=10) # Get top 10 recurring issues

        if not top_issues:
            print("No top issues found in knowledgebase to propose new issues.")
            return []

        kb_summary = "Summary of recurring code review patterns from knowledgebase:\n"
        for issue in top_issues:
            kb_summary += f"- Pattern: {issue['pattern']}, Severity: {issue['severity']}, Count: {issue['count']}, Example: {issue['example']}\n"

        prompt = f"""You are an expert software engineering manager.
Analyze the following summary of recurring code review patterns.
Based on these patterns, propose actionable GitHub issues to address the underlying problems.
Focus on creating issues that lead to systemic improvements, not just fixing individual instances.

Knowledgebase Summary:
{kb_summary}

For each proposed issue, provide the following details in JSON format:
{{
  "proposed_issues": [
    {{
      "title": "<Concise title for the issue>",
      "description": "<Detailed description of the problem, why it's important, and potential solutions. Reference the patterns.>",
      "severity": "<critical|high|medium|low>",
      "labels": ["bug", "enhancement", "refactoring", "documentation", "security"],
      "suggested_assignee": "<Optional: e.g., 'team-lead', 'security-team'>",
      "patterns_addressed": ["<list of pattern types addressed by this issue>"]
    }}
  ]
}}
Output ONLY valid JSON, no additional text."""

        response_text = ""
        # Iterate through the model priority list
        for model_name in self.MODEL_PRIORITY:
            print(f"DEBUG: Attempting to use model: {model_name}...")
            try:
                # Use the client to generate content with the specific model
                response = self.client.models.generate_content(
                    model=model_name,
                    contents=prompt
                )
                response_text = response.text.strip()
                
                # Remove markdown code blocks if present
                if response_text.startswith("```"):
                    lines = response_text.split("\n")
                    # Safely remove the first and last lines, and any language tag (like 'json')
                    if len(lines) > 2 and lines[-1].strip().strip("`") == "":
                        response_text = "\n".join(lines[1:-1]).strip()
                    response_text = response_text.replace("```json", "").replace("```", "").strip()

                # Attempt to parse the JSON
                proposed_issues_data = json.loads(response_text)
                
                print(f"DEBUG: Successfully used model: {model_name}")
                return proposed_issues_data.get("proposed_issues", [])
            
            except google_exceptions.ResourceExhausted as api_e:
                # API-specific error (e.g., rate limit, model issue, server error)
                print(f"WARNING: API call failed for model {model_name}: {api_e}. Falling back to the next model.")
                continue # Try the next model
            except json.JSONDecodeError as json_e:
                # If the output is not valid JSON, stop here as a successful call was made
                print(f"ERROR: Model {model_name} returned invalid JSON: {json_e}")
                print(f"Raw response text: {response_text[:1000]}...")
                return []
            except Exception as e:
                # Catch all other exceptions (e.g., network error) and try the next model
                print(f"WARNING: An unexpected error occurred with model {model_name}: {e}. Falling back to the next model.")
                continue

        # If the loop completes without returning, all models failed
        print("ERROR: All fallback models failed to generate a valid response.")
        return []

if __name__ == "__main__":
    # Example usage
    project_root = Path(__file__).parent.parent
    kb_dir = project_root / "knowledgebase"
    # User specified .env path is kept
    env_path = Path("/media/sunil-kr/storage/workspace/.env") 

    try:
        proposer = IssueProposer(kb_dir=kb_dir, env_path=env_path)
        proposed_issues = proposer.propose_issues()

        if proposed_issues:
            print("\n--- Proposed Issues ---")
            for issue in proposed_issues:
                print(f"Title: {issue.get('title')}")
                print(f"Severity: {issue.get('severity')}")
                print(f"Labels: {', '.join(issue.get('labels', []))}")
                # Print a snippet of the description
                print(f"Description: {issue.get('description', '')[:200]}...")
                print("-" * 20)
        else:
            print("No issues proposed by the AI.")
    except ValueError as e:
        print(f"Configuration Error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
