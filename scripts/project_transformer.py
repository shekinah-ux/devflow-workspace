#!/usr/bin/env python3
"""Project transformer - migrates existing project to new naming convention."""

import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, List
import re


class ProjectTransformer:
    def __init__(self, workspace_root: str = "."):
        self.root = Path(workspace_root).resolve()
        self.channels = ["nightly", "preview", "latest"]
        self.transform_log = self.root / "data" / "transformation_log.json"
        self.rules = self._load_transformation_rules()
    
    def _load_transformation_rules(self) -> Dict:
        """Load transformation rules for different file types."""
        return {
            "scripts": {
                "source_dirs": ["scripts"],
                "patterns": [r".*\.py$", r".*\.sh$"],
                "default_channel": "latest",
                "naming_strategy": "auto_strict"
            },
            "workflows": {
                "source_dirs": [".github/workflows"],
                "patterns": [r".*\.yml$", r".*\.yaml$"],
                "default_channel": "latest",
                "naming_strategy": "manual_mapping"
            },
            "proposals": {
                "source_dirs": ["docs/improvements"],
                "patterns": [r".*\.md$"],
                "default_channel": "preview",
                "naming_strategy": "preserve_with_channel"
            },
            "tools": {
                "source_dirs": ["tools"],
                "patterns": [r".*\.py$"],
                "default_channel": "latest",
                "naming_strategy": "auto_strict"
            }
        }
    
    def analyze_project(self) -> Dict:
        """Analyze current project structure for transformation."""
        analysis = {
            "timestamp": datetime.now().isoformat(),
            "total_files": 0,
            "transformable_files": {},
            "existing_channel_files": {},
            "conflicts": [],
            "recommendations": []
        }
        
        # Analyze transformable files
        for category, rule in self.rules.items():
            files = self._find_files_by_rule(rule)
            analysis["transformable_files"][category] = files
            analysis["total_files"] += len(files)
        
        # Analyze existing channel files
        for channel in self.channels:
            channel_dir = self.root / channel
            if channel_dir.exists():
                files = list(channel_dir.glob("*"))
                analysis["existing_channel_files"][channel] = [str(f) for f in files]
        
        # Generate recommendations
        analysis["recommendations"] = self._generate_transformation_recommendations(analysis)
        
        return analysis
    
    def _find_files_by_rule(self, rule: Dict) -> List[Dict]:
        """Find files matching transformation rule."""
        files = []
        
        for source_dir in rule["source_dirs"]:
            dir_path = self.root / source_dir
            if not dir_path.exists():
                continue
            
            for pattern in rule["patterns"]:
                for file_path in dir_path.rglob("*"):
                    if file_path.is_file() and re.match(pattern, file_path.name):
                        files.append({
                            "path": str(file_path.relative_to(self.root)),
                            "name": file_path.name,
                            "size": file_path.stat().st_size,
                            "category": self._categorize_file(file_path),
                            "suggested_channel": self._suggest_channel(file_path, rule),
                            "suggested_name": self._suggest_name(file_path, rule)
                        })
        
        return files
    
    def _categorize_file(self, file_path: Path) -> str:
        """Categorize file for transformation."""
        name = file_path.name.lower()
        
        if "nightly" in name or "experimental" in name:
            return "experimental"
        elif "preview" in name or "test" in name:
            return "testing"
        elif "latest" in name or "stable" in name or "prod" in name:
            return "stable"
        else:
            return "general"
    
    def _suggest_channel(self, file_path: Path, rule: Dict) -> str:
        """Suggest appropriate channel for file."""
        category = self._categorize_file(file_path)
        
        channel_map = {
            "experimental": "nightly",
            "testing": "preview", 
            "stable": "latest",
            "general": rule["default_channel"]
        }
        
        return channel_map.get(category, rule["default_channel"])
    
    def _suggest_name(self, file_path: Path, rule: Dict) -> str:
        """Suggest new name for file."""
        base_name = file_path.stem
        extension = file_path.suffix[1:]
        
        # Clean up existing naming patterns
        base_name = re.sub(r'_(nightly|preview|latest)(_v\d+)?$', '', base_name)
        base_name = re.sub(r'_(experimental|test|stable|prod)$', '', base_name)
        
        suggested_channel = self._suggest_channel(file_path, rule)
        
        if rule["naming_strategy"] == "auto_strict":
            return f"{base_name}_{suggested_channel}.{extension}"
        elif rule["naming_strategy"] == "preserve_with_channel":
            return f"{base_name}_{suggested_channel}.{extension}"
        else:
            return f"{base_name}_{suggested_channel}.{extension}"
    
    def _generate_transformation_recommendations(self, analysis: Dict) -> List[str]:
        """Generate transformation recommendations."""
        recommendations = []
        
        total_files = analysis["total_files"]
        if total_files > 0:
            recommendations.append(f"📊 {total_files} files ready for transformation")
        
        # Channel distribution
        channel_counts = {}
        for category, files in analysis["transformable_files"].items():
            for file_info in files:
                channel = file_info["suggested_channel"]
                channel_counts[channel] = channel_counts.get(channel, 0) + 1
        
        for channel, count in channel_counts.items():
            recommendations.append(f"📁 {count} files → {channel} channel")
        
        # Conflict detection
        existing_files = sum(len(files) for files in analysis["existing_channel_files"].values())
        if existing_files > 0:
            recommendations.append(f"⚠️  {existing_files} existing channel files - backup recommended")
        
        return recommendations
    
    def create_transformation_plan(self, analysis: Dict = None) -> Dict:
        """Create detailed transformation plan."""
        if not analysis:
            analysis = self.analyze_project()
        
        plan = {
            "id": f"TRANSFORM-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            "created": datetime.now().isoformat(),
            "total_operations": 0,
            "operations": [],
            "backup_strategy": "preserve_originals",
            "rollback_info": {}
        }
        
        # Create operations for each file
        for category, files in analysis["transformable_files"].items():
            for file_info in files:
                operation = {
                    "id": f"transform-{len(plan['operations'])}",
                    "type": "transform_file",
                    "category": category,
                    "source": file_info["path"],
                    "target_channel": file_info["suggested_channel"],
                    "target_name": file_info["suggested_name"],
                    "target_path": f"{file_info['suggested_channel']}/{file_info['suggested_name']}",
                    "action": "copy_and_preserve",
                    "reversible": True
                }
                plan["operations"].append(operation)
        
        plan["total_operations"] = len(plan["operations"])
        
        return plan
    
    def execute_transformation(self, plan: Dict = None, dry_run: bool = False) -> Dict:
        """Execute transformation plan."""
        if not plan:
            analysis = self.analyze_project()
            plan = self.create_transformation_plan(analysis)
        
        results = {
            "plan_id": plan["id"],
            "dry_run": dry_run,
            "completed": [],
            "failed": [],
            "skipped": []
        }
        
        if dry_run:
            print("🔍 DRY RUN - No files will be modified")
        
        # Create channel directories
        for channel in self.channels:
            channel_dir = self.root / channel
            if not dry_run:
                channel_dir.mkdir(exist_ok=True)
            print(f"📁 Channel directory: {channel_dir}")
        
        # Execute operations
        for operation in plan["operations"]:
            try:
                result = self._execute_operation(operation, dry_run)
                if result["success"]:
                    results["completed"].append(result)
                else:
                    results["failed"].append(result)
            except Exception as e:
                results["failed"].append({
                    "operation_id": operation["id"],
                    "error": str(e),
                    "source": operation["source"]
                })
        
        # Save transformation log
        if not dry_run:
            self._save_transformation_log(plan, results)
        
        return results
    
    def _execute_operation(self, operation: Dict, dry_run: bool) -> Dict:
        """Execute single transformation operation."""
        source_path = self.root / operation["source"]
        target_path = self.root / operation["target_path"]
        
        if not source_path.exists():
            return {
                "success": False,
                "operation_id": operation["id"],
                "error": f"Source file not found: {source_path}"
            }
        
        if dry_run:
            return {
                "success": True,
                "operation_id": operation["id"],
                "action": "would_copy",
                "source": str(source_path),
                "target": str(target_path)
            }
        
        # Create target directory
        target_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Handle existing target file
        if target_path.exists():
            backup_path = target_path.with_suffix(f".backup{target_path.suffix}")
            shutil.move(target_path, backup_path)
        
        # Copy file
        shutil.copy2(source_path, target_path)
        
        # Make executable if shell script
        if target_path.suffix == ".sh":
            target_path.chmod(0o755)
        
        return {
            "success": True,
            "operation_id": operation["id"],
            "action": "copied",
            "source": str(source_path),
            "target": str(target_path),
            "preserved_original": True
        }
    
    def _save_transformation_log(self, plan: Dict, results: Dict):
        """Save transformation log."""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "plan": plan,
            "results": results
        }
        
        # Load existing log
        if self.transform_log.exists():
            with open(self.transform_log) as f:
                log_data = json.load(f)
        else:
            log_data = {"transformations": []}
        
        log_data["transformations"].append(log_entry)
        
        # Save log
        self.transform_log.parent.mkdir(parents=True, exist_ok=True)
        with open(self.transform_log, 'w') as f:
            json.dump(log_data, f, indent=2)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Transform project to new naming convention")
    parser.add_argument("action", choices=["analyze", "plan", "transform", "dry-run"])
    parser.add_argument("--save-plan", help="Save plan to file")
    parser.add_argument("--load-plan", help="Load plan from file")
    
    args = parser.parse_args()
    
    transformer = ProjectTransformer()
    
    try:
        if args.action == "analyze":
            analysis = transformer.analyze_project()
            
            print("📊 Project Analysis")
            print(f"Total transformable files: {analysis['total_files']}")
            
            print(f"\n📁 Files by Category:")
            for category, files in analysis["transformable_files"].items():
                print(f"  {category}: {len(files)} files")
            
            print(f"\n💡 Recommendations:")
            for rec in analysis["recommendations"]:
                print(f"  {rec}")
        
        elif args.action == "plan":
            analysis = transformer.analyze_project()
            plan = transformer.create_transformation_plan(analysis)
            
            print(f"📋 Transformation Plan: {plan['id']}")
            print(f"Total operations: {plan['total_operations']}")
            
            # Group by channel
            channel_ops = {}
            for op in plan["operations"]:
                channel = op["target_channel"]
                if channel not in channel_ops:
                    channel_ops[channel] = []
                channel_ops[channel].append(op)
            
            for channel, ops in channel_ops.items():
                print(f"\n📁 {channel.upper()} ({len(ops)} files):")
                for op in ops[:5]:  # Show first 5
                    print(f"  {op['source']} → {op['target_path']}")
                if len(ops) > 5:
                    print(f"  ... and {len(ops) - 5} more")
            
            if args.save_plan:
                with open(args.save_plan, 'w') as f:
                    json.dump(plan, f, indent=2)
                print(f"\n💾 Plan saved to: {args.save_plan}")
        
        elif args.action in ["transform", "dry-run"]:
            dry_run = args.action == "dry-run"
            
            if args.load_plan:
                with open(args.load_plan) as f:
                    plan = json.load(f)
            else:
                analysis = transformer.analyze_project()
                plan = transformer.create_transformation_plan(analysis)
            
            results = transformer.execute_transformation(plan, dry_run)
            
            print(f"🔄 Transformation {'Simulation' if dry_run else 'Complete'}")
            print(f"✅ Completed: {len(results['completed'])}")
            print(f"❌ Failed: {len(results['failed'])}")
            print(f"⏭️  Skipped: {len(results['skipped'])}")
            
            if results["failed"]:
                print(f"\n❌ Failures:")
                for failure in results["failed"]:
                    print(f"  {failure.get('source', 'unknown')}: {failure.get('error', 'unknown error')}")
    
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
