#!/usr/bin/env python3
"""Analyze existing naming patterns in the project."""

import re
from pathlib import Path
from collections import defaultdict


class NamingAnalyzer:
    def __init__(self, workspace_root: str = "."):
        self.root = Path(workspace_root).resolve()
        self.patterns = {
            "versioned": r'(.+)_v(\d+)\.(.+)',
            "dated": r'(.+)_(\d{8})\.(.+)',
            "suffixed": r'(.+)_(old|new|temp|backup|test|experimental|stable|prod|sample|deprecated)\.(.+)',
            "channel_versioned": r'(.+)_(nightly|preview|latest)_v(\d+)\.(.+)',
            "already_strict": r'(.+)_(nightly|preview|latest)\.(.+)',
            "numbered": r'(.+)_(\d+)\.(.+)',
            "simple": r'([^_]+)\.(.+)'
        }
    
    def analyze_project_naming(self) -> dict:
        """Analyze all naming patterns in the project."""
        analysis = {
            "total_files": 0,
            "patterns": defaultdict(list),
            "transformations": [],
            "already_compliant": [],
            "problematic": []
        }
        
        # Scan all Python, shell, and config files
        extensions = ["*.py", "*.sh", "*.yml", "*.yaml", "*.md", "*.json"]
        
        for ext in extensions:
            for file_path in self.root.rglob(ext):
                if self._should_skip(file_path):
                    continue
                
                analysis["total_files"] += 1
                pattern_info = self._analyze_filename(file_path)
                
                analysis["patterns"][pattern_info["pattern"]].append({
                    "path": str(file_path.relative_to(self.root)),
                    "name": file_path.name,
                    "analysis": pattern_info
                })
                
                # Generate transformation suggestion
                if pattern_info["pattern"] != "already_strict":
                    transformation = self._suggest_transformation(file_path, pattern_info)
                    analysis["transformations"].append(transformation)
                else:
                    analysis["already_compliant"].append(str(file_path.relative_to(self.root)))
        
        return analysis
    
    def _should_skip(self, file_path: Path) -> bool:
        """Check if file should be skipped."""
        skip_dirs = {".git", ".venv", "__pycache__", ".pytest_cache", ".mypy_cache", 
                    ".ruff_cache", "node_modules", ".amazonq"}
        
        return any(part in skip_dirs for part in file_path.parts)
    
    def _analyze_filename(self, file_path: Path) -> dict:
        """Analyze individual filename."""
        filename = file_path.name
        
        for pattern_name, pattern in self.patterns.items():
            match = re.match(pattern, filename)
            if match:
                return self._parse_pattern_match(pattern_name, match, file_path)
        
        return {
            "pattern": "unknown",
            "base_name": file_path.stem,
            "extension": file_path.suffix[1:],
            "suggested_channel": "latest",
            "confidence": "low"
        }
    
    def _parse_pattern_match(self, pattern_name: str, match, file_path: Path) -> dict:
        """Parse pattern match into structured data."""
        groups = match.groups()
        
        if pattern_name == "versioned":
            base_name, version, ext = groups
            return {
                "pattern": pattern_name,
                "base_name": base_name,
                "version": version,
                "extension": ext,
                "suggested_channel": "latest",
                "confidence": "high",
                "notes": f"Version {version} detected"
            }
        
        elif pattern_name == "suffixed":
            base_name, suffix, ext = groups
            channel_map = {
                "experimental": "nightly",
                "test": "preview",
                "stable": "latest",
                "prod": "latest",
                "sample": "preview",
                "deprecated": "latest"
            }
            return {
                "pattern": pattern_name,
                "base_name": base_name,
                "suffix": suffix,
                "extension": ext,
                "suggested_channel": channel_map.get(suffix, "latest"),
                "confidence": "high",
                "notes": f"Suffix '{suffix}' indicates purpose"
            }
        
        elif pattern_name == "channel_versioned":
            base_name, channel, version, ext = groups
            return {
                "pattern": pattern_name,
                "base_name": base_name,
                "channel": channel,
                "version": version,
                "extension": ext,
                "suggested_channel": channel,
                "confidence": "high",
                "notes": f"Already has channel but with version {version}"
            }
        
        elif pattern_name == "already_strict":
            base_name, channel, ext = groups
            return {
                "pattern": pattern_name,
                "base_name": base_name,
                "channel": channel,
                "extension": ext,
                "suggested_channel": channel,
                "confidence": "perfect",
                "notes": "Already follows strict naming"
            }
        
        elif pattern_name == "simple":
            base_name, ext = groups
            # Infer channel from directory or content
            suggested_channel = self._infer_channel_from_context(file_path)
            return {
                "pattern": pattern_name,
                "base_name": base_name,
                "extension": ext,
                "suggested_channel": suggested_channel,
                "confidence": "medium",
                "notes": "Simple naming, channel inferred from context"
            }
        
        return {"pattern": "unknown", "confidence": "low"}
    
    def _infer_channel_from_context(self, file_path: Path) -> str:
        """Infer appropriate channel from file context."""
        path_str = str(file_path).lower()
        
        # Directory-based inference
        if "test" in path_str or "preview" in path_str:
            return "preview"
        elif "experimental" in path_str or "nightly" in path_str:
            return "nightly"
        elif "stable" in path_str or "prod" in path_str or "latest" in path_str:
            return "latest"
        
        # Content-based inference (for scripts)
        if file_path.suffix == ".py":
            try:
                content = file_path.read_text(encoding='utf-8')
                if "experimental" in content.lower() or "todo" in content.lower():
                    return "nightly"
                elif "test" in content.lower() or "preview" in content.lower():
                    return "preview"
            except:
                pass
        
        # Default based on file type
        if file_path.suffix in [".md", ".yml", ".yaml"]:
            return "preview"
        else:
            return "latest"
    
    def _suggest_transformation(self, file_path: Path, pattern_info: dict) -> dict:
        """Suggest transformation for file."""
        base_name = pattern_info.get("base_name", file_path.stem)
        channel = pattern_info.get("suggested_channel", "latest")
        extension = pattern_info.get("extension", file_path.suffix[1:])
        
        # Clean base name
        base_name = re.sub(r'_(old|new|temp|backup|test|experimental|stable|prod|sample|deprecated)$', '', base_name)
        base_name = re.sub(r'_v\d+$', '', base_name)
        
        strict_name = f"{base_name}_{channel}.{extension}"
        target_path = self.root / channel / strict_name
        
        return {
            "source": str(file_path.relative_to(self.root)),
            "target": str(target_path.relative_to(self.root)),
            "pattern": pattern_info.get("pattern", "unknown"),
            "confidence": pattern_info.get("confidence", "low"),
            "strict_name": strict_name,
            "channel": channel,
            "notes": pattern_info.get("notes", "")
        }
    
    def generate_transformation_script(self, analysis: dict) -> str:
        """Generate transformation script."""
        script_lines = [
            "#!/bin/bash",
            "# Auto-generated transformation script",
            "set -euo pipefail",
            "",
            "echo '🔄 Transforming project to strict naming convention'",
            ""
        ]
        
        # Group by confidence level
        high_confidence = [t for t in analysis["transformations"] if t["confidence"] == "high"]
        medium_confidence = [t for t in analysis["transformations"] if t["confidence"] == "medium"]
        
        script_lines.extend([
            f"echo '📊 High confidence transformations: {len(high_confidence)}'",
            f"echo '📊 Medium confidence transformations: {len(medium_confidence)}'",
            ""
        ])
        
        # High confidence transformations
        if high_confidence:
            script_lines.append("# High confidence transformations")
            for t in high_confidence:
                script_lines.append(f"python3 scripts/version_registry.py transform --file '{t['source']}'")
            script_lines.append("")
        
        # Medium confidence (commented out for manual review)
        if medium_confidence:
            script_lines.append("# Medium confidence transformations (review manually)")
            for t in medium_confidence:
                script_lines.append(f"# python3 scripts/version_registry.py transform --file '{t['source']}'  # {t['notes']}")
            script_lines.append("")
        
        script_lines.extend([
            "echo '✅ Transformation complete'",
            "echo '📋 Run: python3 scripts/version_registry.py list'"
        ])
        
        return "\n".join(script_lines)


def main():
    analyzer = NamingAnalyzer()
    analysis = analyzer.analyze_project_naming()
    
    print("📊 PROJECT NAMING ANALYSIS")
    print("=" * 50)
    
    print(f"\nTotal files analyzed: {analysis['total_files']}")
    print(f"Already compliant: {len(analysis['already_compliant'])}")
    print(f"Need transformation: {len(analysis['transformations'])}")
    
    print(f"\n📋 Pattern Distribution:")
    for pattern, files in analysis["patterns"].items():
        print(f"  {pattern}: {len(files)} files")
    
    print(f"\n🎯 Transformation Confidence:")
    confidence_counts = defaultdict(int)
    for t in analysis["transformations"]:
        confidence_counts[t["confidence"]] += 1
    
    for confidence, count in confidence_counts.items():
        print(f"  {confidence}: {count} files")
    
    print(f"\n💡 Sample Transformations:")
    for t in analysis["transformations"][:5]:
        print(f"  {t['source']} → {t['target']} ({t['confidence']})")
    
    # Generate transformation script
    script_content = analyzer.generate_transformation_script(analysis)
    script_path = Path("scripts/auto_transform.sh")
    script_path.write_text(script_content)
    script_path.chmod(0o755)
    
    print(f"\n🚀 Generated transformation script: {script_path}")
    print("Review and run: ./scripts/auto_transform.sh")


if __name__ == "__main__":
    main()
