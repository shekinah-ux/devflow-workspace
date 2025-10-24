"""
Module for handling ignore logic, such as .gitignore files.
"""
from pathlib import Path
from typing import List, Set

from .knowledge_base import KnowledgeBase


def extract_and_consolidate_ignore_patterns(workspace_root: Path) -> List[str]:
    """
    Extracts ignore patterns from all .gitignore files in the workspace,
    consolidates them, and returns a sorted list of unique patterns.
    """
    print("Starting ignore knowledge extraction...")

    gitignore_files = list(workspace_root.glob("**/.gitignore"))

    all_patterns: Set[str] = set()
    for gitignore_file in gitignore_files:
        try:
            with open(gitignore_file) as f:
                patterns = f.read().splitlines()
                for pattern in patterns:
                    pattern = pattern.strip()
                    if pattern and not pattern.startswith("#"):
                        all_patterns.add(pattern)
        except FileNotFoundError:
            print(f"Warning: {gitignore_file} not found. Skipping.")
        except Exception as e:
            print(f"Error reading {gitignore_file}: {e}")

    consolidated_patterns = sorted(list(all_patterns))
    return consolidated_patterns


def save_ignore_patterns_to_kb(patterns: List[str], kb: KnowledgeBase):
    """
    Saves the consolidated ignore patterns to the knowledge base.
    """
    kb.save_knowledge(
        "ignore_patterns.md",
        patterns,
        "Consolidated ignore patterns from all .gitignore files in the workspace.",
    )
    print("Ignore knowledge extraction complete.")
