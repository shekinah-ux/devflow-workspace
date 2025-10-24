#!/usr/bin/env python3
"""Context Builder for AI Code Review

This module is responsible for building a contextual understanding of a file
by analyzing its dependencies and extracting relevant code snippets from them.
"""

import ast
from pathlib import Path
from typing import Dict, List, Optional


class ContextBuilder:
    """Builds context for a given file by analyzing its dependencies."""

    def __init__(self, repo_root: Path):
        """Initialize the ContextBuilder.

        Args:
            repo_root: The root directory of the repository.
        """
        self.repo_root = repo_root

    def get_context_for_file(self, file_path: Path) -> str:
        """Get the context for a given file.

        Args:
            file_path: The path to the file to get context for.

        Returns:
            A string containing the contextual code snippets.
        """
        try:
            content = file_path.read_text()
            imported_modules = self._get_imported_modules(content)
            
            context_snippets = []
            for module_name, imported_names in imported_modules.items():
                module_path = self._resolve_module_path(module_name, file_path.parent)
                if module_path and module_path.is_file():
                    module_content = module_path.read_text()
                    if imported_names == ['*']:
                        context_snippets.append(f"--- Context from {module_path.relative_to(self.repo_root)} ---\n```\n{module_content}\n```")
                    else:
                        module_ast = ast.parse(module_content)
                        for name in imported_names:
                            for node in ast.walk(module_ast):
                                if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name == name:
                                    context_snippets.append(f"--- Context from {module_path.relative_to(self.repo_root)} ---\n```\n{ast.get_source_segment(module_content, node)}\n```")
            
            return "\n\n".join(context_snippets)

        except Exception as e:
            print(f"Warning: Failed to build context for {file_path}: {e}")
            return ""

    def _get_imported_modules(self, content: str) -> Dict[str, List[str]]:
        """Parse file content to get a set of imported modules and names."""
        tree = ast.parse(content)
        imported_modules = {}

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name not in imported_modules:
                        imported_modules[alias.name] = []
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    if node.module not in imported_modules:
                        imported_modules[node.module] = []
                    for alias in node.names:
                        if alias.name == '*':
                            imported_modules[node.module] = ['*']
                            break
                        if imported_modules[node.module] != ['*']:
                            imported_modules[node.module].append(alias.name)
        
        return imported_modules

    def _resolve_module_path(self, module_name: str, current_dir: Path) -> Optional[Path]:
        """Resolve the path of a module name.

        Args:
            module_name: The name of the module (e.g., 'os', '.utils', 'my_package.my_module').
            current_dir: The directory of the file that contains the import.

        Returns:
            The path to the module file, or None if it's not found or a built-in module.
        """
        # This is a simplified resolver. A real implementation would need to handle
        # sys.path, packages, etc. For now, we handle simple cases.
        
        # Relative import
        if module_name.startswith('.'):
            # Count the number of leading dots
            level = 0
            while module_name.startswith('.'):
                level += 1
                module_name = module_name[1:]
            
            base_dir = current_dir
            for _ in range(level - 1):
                base_dir = base_dir.parent
            
            if not module_name: # e.g. from . import foo
                module_path = base_dir / "__init__.py"
            else:
                module_path = base_dir / f"{module_name.replace('.', '/')}.py"

            if module_path.exists():
                return module_path

        # Absolute import within the project
        else:
            # Check if it's a module within our project root
            module_path = self.repo_root / f"{module_name.replace('.', '/')}.py"
            if module_path.exists():
                return module_path
            
            # Check for packages (directories with __init__.py)
            package_path = self.repo_root / module_name.replace('.', '/')
            if package_path.is_dir() and (package_path / "__init__.py").exists():
                return package_path / "__init__.py"

        return None
