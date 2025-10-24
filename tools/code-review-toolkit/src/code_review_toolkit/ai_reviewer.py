#!/usr/bin/env python3
"""AI-Assisted Code Review Module
Leverages LLM providers to perform intelligent code quality analysis

Usage:
  uv run python -m review_modules.ai_code_reviewer /path/to/project
  OR
  uv run python review_modules/ai_code_reviewer.py /path/to/project
"""

import json
import time
import google.generativeai as genai
from google.api_core import exceptions as google_exceptions
import random
import os
from dotenv import load_dotenv

# Import existing provider infrastructure
import sys
from pathlib import Path
from typing import List, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed
# Assuming these imports are available in your structure
from .metrics_collector import MetricsCollector
from .improvement_manager import ImprovementManager
from .pattern_learner import PatternLearner 
from .context_builder import ContextBuilder
from code_review_toolkit.common_types import AIReviewFinding, Category, Severity


class AICodeReviewer:
    """AI-powered code review using LLM providers"""

    # Defining the model priority: Pro (default) -> Flash -> Flash-Lite
    MODEL_PRIORITY = ['gemini-2.5-flash-lite', 'gemini-2.5-flash', 'gemini-2.5-pro']

    REVIEW_ASPECTS = {
        "security": "Identify security vulnerabilities, injection risks, authentication issues, hardcoded secrets, sensitive data exposure",
        "hardcoded_secrets": "Identify any hardcoded API keys, passwords, or other sensitive information.",
        "performance": "Detect performance bottlenecks, inefficient algorithms, excessive I/O operations",
        "maintainability": "Assess code complexity, readability, modularity, adherence to SOLID principles",
        "style": "Check formatting, naming conventions, and adherence to language-specific style guides (e.g., PEP 8)",
        "documentation": "Review presence and quality of docstrings, type hints, and inline comments",
    }
    
    def __init__(
        self,
        provider: str,
        repo_root: Path,
        improvement_manager: Optional[ImprovementManager] = None,
        pattern_learner: Optional[PatternLearner] = None,
        # Added primary_model for explicit selection, which overrides the default priority
        primary_model: Optional[str] = None
    ):
        self.provider = provider
        self.repo_root = repo_root
        self.metrics = MetricsCollector()
        self.findings: List[AIReviewFinding] = []
        self.improvement_manager = improvement_manager
        self.pattern_learner = pattern_learner
        self.context_builder = ContextBuilder(self.repo_root)
        
        # --- Model Initialization ---
        if self.provider == "gemini_api":
            env_path = self.repo_root.parent.parent / ".env" # Assuming .env is at workspace root
            load_dotenv(dotenv_path=env_path)
            gemini_api_key = os.getenv("GEMINI_API_KEY")
            print(f"DEBUG: GEMINI_API_KEY loaded: {gemini_api_key is not None}") # Debug print
            if not gemini_api_key:
                raise ValueError("GEMINI_API_KEY not found in .env file or environment variables.")
            genai.configure(api_key=gemini_api_key)

            if primary_model and primary_model in self.MODEL_PRIORITY:
                # If a specific primary model is provided, prioritize it
                self.model_priority = [primary_model] + [m for m in self.MODEL_PRIORITY if m != primary_model]
            else:
                self.model_priority = self.MODEL_PRIORITY
        else:
            self.model_priority = []

        # ... other initializations ...

    def _generate_content_with_fallback(self, prompt: str) -> Optional[str]:
        """Handles LLM content generation with fallback across models with API-suggested delays."""
        if self.provider != "gemini_api":
            return None

        for model_name in self.model_priority:
            general_error_retries = 0
            max_general_error_retries = 3 # Limit retries for non-quota errors for a single model
            base_delay = 5  # seconds for general error backoff

            while general_error_retries < max_general_error_retries:
                print(f"DEBUG: Attempting review with model: {model_name} (General Error Retry {general_error_retries+1}/{max_general_error_retries})...")
                try:
                    model = genai.GenerativeModel(model_name)
                    response = model.generate_content(contents=prompt)
                    response_text = response.text.strip()
                    print(f"DEBUG: Successfully used model: {model_name}")
                    return response_text

                except google_exceptions.ResourceExhausted as api_e:
                    retry_delay = 0
                    if api_e.retry_delay is not None: 
                        retry_delay = api_e.retry_delay.seconds + random.uniform(0, 1) # Add jitter
                    else:
                        retry_delay = 60 + random.uniform(0, 1) # Default delay if not provided

                    print(f"WARNING: API call failed for model {model_name}: {api_e}. Waiting {retry_delay:.2f} seconds and moving to next model in priority...")
                    time.sleep(retry_delay)
                    break # Break from inner retry loop, move to next model in outer loop

                except Exception as e:
                    # For other errors, apply exponential backoff and retry the same model
                    delay = (base_delay * (2 ** general_error_retries)) + random.uniform(0, 1)  # Exponential backoff with jitter
                    print(f"WARNING: Unexpected error with model {model_name}: {e}. Retrying in {delay:.2f} seconds...")
                    time.sleep(delay)
                    general_error_retries += 1
                    continue # Continue inner retry loop for the same model
            
            # If max_general_error_retries reached for current model, or ResourceExhausted occurred, 
            # the outer loop will continue to the next model.

        print("ERROR: All fallback models failed to generate a response.")
        return None

    def _parse_llm_response(self, raw_response: str, file_path: Path) -> List[AIReviewFinding]:
        """Parses the raw response from the LLM into a list of AIReviewFinding objects."""
        try:
            # First, try to remove markdown fences
            if raw_response.startswith("```json"):
                raw_response = raw_response[7:-3].strip()

            parsed_data = json.loads(raw_response)
            findings = []
            
            if isinstance(parsed_data, dict) and 'findings' in parsed_data:
                for f in parsed_data.get('findings', []):
                    try:
                        f['severity'] = Severity(f['severity'].lower())
                        f['category'] = Category(f['category'].lower())
                        findings.append(AIReviewFinding(**f))
                    except (ValueError, KeyError) as e:
                        print(f"Warning: Skipping finding with invalid severity/category: {f}. Error: {e}")
            elif isinstance(parsed_data, list):
                for item in parsed_data:
                    if 'assessment' in item and 'risk' in item:
                        # Adapt the format to AIReviewFinding
                        try:
                            severity_map = {"none": "info", "low": "low", "medium": "medium", "high": "high", "critical": "critical"}
                            severity = severity_map.get(item['risk'].lower(), "info")
                            finding = AIReviewFinding(
                                file=str(file_path.relative_to(self.repo_root)),
                                line=1, # Placeholder
                                severity=Severity(severity),
                                category=Category.MAINTAINABILITY, # Placeholder
                                issue=item['assessment'],
                                suggestion="", # Placeholder
                                confidence=0.8 # Placeholder
                            )
                            findings.append(finding)
                        except (ValueError, KeyError) as e:
                            print(f"Warning: Skipping finding with invalid severity/category: {item}. Error: {e}")
                    else:
                        try:
                            item['severity'] = Severity(item['severity'].lower())
                            item['category'] = Category(item['category'].lower())
                            findings.append(AIReviewFinding(**item))
                        except (ValueError, KeyError) as e:
                            print(f"Warning: Skipping finding with invalid severity/category: {item}. Error: {e}")
            return findings
        except json.JSONDecodeError:
            print(f"ERROR: Failed to parse JSON response from LLM for file {file_path}")
            return []

    # Placeholder for the method that calls the LLM for a file
    def _run_review_for_file(
        self, 
        file_path: Path, 
        content: str, 
        aspects: List[str]
    ) -> List[AIReviewFinding]:
        """
        Simulated review for a single file. 
        In a real implementation, this would build the prompt and call the LLM.
        """
        prompt = self._build_review_prompt(file_path, content, aspects)
        raw_response = self._generate_content_with_fallback(prompt)
        
        if not raw_response:
            return []
        
        print(f"DEBUG: Raw response from LLM: {raw_response}")
        
        return self._parse_llm_response(raw_response, file_path)
    
    def _build_review_prompt(self, file_path: Path, content: str, aspects: List[str]) -> str:
        # Simplified prompt for demonstration
        aspects_str = ", ".join(aspects)
        context_str = self.context_builder.get_context_for_file(file_path)
        
        example_finding = {
            "file": "example.py",
            "line": 10,
            "severity": "medium",
            "category": "maintainability",
            "issue": "Example issue",
            "suggestion": "Example suggestion",
            "confidence": 0.9,
        }
        example_json = json.dumps({"findings": [example_finding]}, indent=2)

        return f"""
        Review the following file: {file_path.name}.
        Focus on these aspects: {aspects_str}.

        The following is some additional context from other files in the repository:
        {context_str}

        Your response must be a JSON object with a single key \"findings\", which is a list of objects.
        Each object in the \"findings\" list must have the following keys: \"file\", \"line\", \"severity\", \"category\", \"issue\", \"suggestion\", \"confidence\".

        Here is an example of the expected JSON format:
        ```json
        {example_json}
        ```

        File Content:
        ```
        {content}
        ```
        """

    def review_directory(
        self,
        target_dir: Path,
        aspects: List[str] = None,
        patterns: List[str] = None,
        max_files: int = 10,
        force_review: bool = False,
        base: Optional[str] = None
    ) -> List[AIReviewFinding]:
        # ... Implementation that uses ThreadPoolExecutor to call _run_review_for_file ...
        # Simplified version:
        self.findings = []
        files_to_review = list(target_dir.glob("**/*.py"))[:max_files]
        
        with ThreadPoolExecutor(max_workers=1) as executor:
            future_to_file = {}
            for file_path in files_to_review:
                try:
                    content = file_path.read_text()
                    future = executor.submit(self._run_review_for_file, file_path, content, aspects or list(self.REVIEW_ASPECTS.keys()))
                    future_to_file[future] = file_path
                except Exception as e:
                    print(f"Error reading file {file_path}: {e}")
                    
            for future in as_completed(future_to_file):
                findings = future.result()
                self.findings.extend(findings)

        # Log and return findings
        self._log_review_summary(self.findings)

        if self.pattern_learner:
            self.pattern_learner.learn_from_findings(self.findings, target_dir)

        return self.findings
        
    def _log_review_summary(self, findings: List[AIReviewFinding]) -> None:
        """Calculates and logs a summary of the review."""
        summary = {
            "total_files": len(self.findings),
            "total_findings": len(findings),
            "severity_breakdown": {},
            "findings_by_category": {},
            "time_taken": 0 # Placeholder
        }

        for finding in findings:
            summary["severity_breakdown"][finding.severity.value] = (
                summary["severity_breakdown"].get(finding.severity.value, 0) + 1
            )
            summary["findings_by_category"][finding.category.value] = (
                summary["findings_by_category"].get(finding.category.value, 0) + 1
            )
        
        # Record to metrics collector
        self.metrics.record_review(summary)
        print("\n--- Review Summary ---")
        print(f"Total Files Reviewed: {summary['total_files']}")
        print(f"Total Findings: {summary['total_findings']}")
        print(f"Severity Breakdown: {summary['severity_breakdown']}")


# --- Original entry point functions for consistency ---
def run_ai_review(
    root_dir: Path,
    provider: str = "gemini_api",
    aspects: List[str] = None,
    max_files: int = 10,
    improvement_manager: Optional[ImprovementManager] = None,
) -> Tuple[bool, str, str]:
    # NOTE: The stdout/stderr return is for CLI usage, simplified here.
    reviewer = AICodeReviewer(provider=provider, repo_root=root_dir, improvement_manager=improvement_manager)
    findings = reviewer.review_directory(root_dir, aspects=aspects, max_files=max_files)
    
    # Simplified return based on findings existence
    return bool(findings), f"Review completed with {len(findings)} findings.", ""

if __name__ == "__main__":
    # Test the AI reviewer
    import sys

    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    # Instantiate ImprovementManager for the main block example
    im = ImprovementManager()
    reviewer = AICodeReviewer(provider="gemini_api", repo_root=root, improvement_manager=im)
    reviewer.review_directory(root, max_files=3)

    print(f"\nTotal Exported Findings: {len(reviewer.findings)}")
    # ... Export findings logic ...
