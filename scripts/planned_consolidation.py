#!/usr/bin/env python3
"""Planned consolidation system with resumable operations and lazy cleanup."""

import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional


class PlannedConsolidation:
    def __init__(self, workspace_root: str = "."):
        self.root = Path(workspace_root).resolve()
        self.plans_dir = self.root / "data" / "consolidation_plans"
        self.state_file = self.plans_dir / "consolidation_state.json"
        self.plans_dir.mkdir(parents=True, exist_ok=True)
        self.state = self._load_state()
    
    def _load_state(self) -> Dict:
        """Load consolidation state."""
        if self.state_file.exists():
            with open(self.state_file) as f:
                return json.load(f)
        return {"plans": {}, "completed": [], "scheduled": []}
    
    def _save_state(self):
        """Save consolidation state."""
        with open(self.state_file, 'w') as f:
            json.dump(self.state, f, indent=2)
    
    def create_consolidation_plan(self, opportunities: Dict, schedule_days: int = 7) -> str:
        """Create a planned consolidation with scheduled execution."""
        plan_id = f"CONSOLIDATION-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        scheduled_date = datetime.now() + timedelta(days=schedule_days)
        
        plan = {
            "id": plan_id,
            "created": datetime.now().isoformat(),
            "scheduled_date": scheduled_date.isoformat(),
            "status": "planned",
            "opportunities": opportunities,
            "operations": self._plan_operations(opportunities),
            "dependencies": self._analyze_dependencies(opportunities),
            "rollback_info": {},
            "progress": {"completed": [], "failed": [], "skipped": []}
        }
        
        # Save plan
        plan_file = self.plans_dir / f"{plan_id}.json"
        with open(plan_file, 'w') as f:
            json.dump(plan, f, indent=2)
        
        # Update state
        self.state["plans"][plan_id] = {
            "file": str(plan_file),
            "status": "planned",
            "scheduled_date": scheduled_date.isoformat()
        }
        self.state["scheduled"].append(plan_id)
        self._save_state()
        
        return plan_id
    
    def _plan_operations(self, opportunities: Dict) -> List[Dict]:
        """Plan atomic operations for consolidation."""
        operations = []
        
        # Proposal batching operations
        for batch in opportunities.get("proposal_batching", []):
            operations.append({
                "type": "create_batch_review",
                "id": f"batch-{batch['theme']}-{len(operations)}",
                "action": "create_new_file",
                "target": f"docs/batch_reviews/batch-{batch['theme']}-planned.md",
                "source_files": batch["files"],
                "reversible": True,
                "dependencies": []
            })
        
        # Workflow consolidation operations
        for workflow in opportunities.get("workflow_consolidation", []):
            operations.append({
                "type": "create_consolidated_workflow",
                "id": f"workflow-consolidation-{len(operations)}",
                "action": "create_new_file",
                "target": ".github/workflows/consolidated-planned.yml",
                "source_files": workflow["files"],
                "reversible": True,
                "dependencies": []
            })
        
        # Script merging operations
        for script_group in opportunities.get("script_merging", []):
            operations.append({
                "type": "create_unified_script",
                "id": f"script-unification-{len(operations)}",
                "action": "create_new_file",
                "target": "scripts/unified_tools_planned.py",
                "source_files": script_group["files"],
                "reversible": True,
                "dependencies": []
            })
        
        return operations
    
    def _analyze_dependencies(self, opportunities: Dict) -> Dict:
        """Analyze dependencies between consolidation operations."""
        dependencies = {
            "file_conflicts": [],
            "execution_order": [],
            "risk_factors": []
        }
        
        # Check for file conflicts
        all_targets = []
        all_sources = []
        
        for op_type, ops in opportunities.items():
            for op in ops:
                if "files" in op:
                    all_sources.extend(op["files"])
        
        # Identify potential conflicts
        source_counts = {}
        for source in all_sources:
            source_counts[source] = source_counts.get(source, 0) + 1
        
        dependencies["file_conflicts"] = [
            {"file": f, "usage_count": c} 
            for f, c in source_counts.items() if c > 1
        ]
        
        return dependencies
    
    def execute_planned_consolidation(self, plan_id: str, force: bool = False) -> Dict:
        """Execute a planned consolidation with resumable support."""
        if plan_id not in self.state["plans"]:
            return {"error": f"Plan {plan_id} not found"}
        
        plan_file = Path(self.state["plans"][plan_id]["file"])
        if not plan_file.exists():
            return {"error": f"Plan file not found: {plan_file}"}
        
        with open(plan_file) as f:
            plan = json.load(f)
        
        # Check if scheduled time has arrived
        scheduled_date = datetime.fromisoformat(plan["scheduled_date"])
        if not force and datetime.now() < scheduled_date:
            return {
                "error": f"Plan not yet scheduled. Scheduled for: {scheduled_date}",
                "use_force": True
            }
        
        # Execute operations
        results = {"completed": [], "failed": [], "skipped": []}
        
        for operation in plan["operations"]:
            op_id = operation["id"]
            
            # Skip if already completed
            if op_id in plan["progress"]["completed"]:
                results["skipped"].append(op_id)
                continue
            
            try:
                result = self._execute_operation(operation, plan)
                if result["success"]:
                    plan["progress"]["completed"].append(op_id)
                    results["completed"].append({
                        "id": op_id,
                        "created_file": result.get("created_file"),
                        "timestamp": datetime.now().isoformat()
                    })
                else:
                    plan["progress"]["failed"].append(op_id)
                    results["failed"].append({
                        "id": op_id,
                        "error": result.get("error"),
                        "timestamp": datetime.now().isoformat()
                    })
            except Exception as e:
                plan["progress"]["failed"].append(op_id)
                results["failed"].append({
                    "id": op_id,
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                })
        
        # Update plan status
        if not results["failed"]:
            plan["status"] = "completed"
            self.state["completed"].append(plan_id)
            if plan_id in self.state["scheduled"]:
                self.state["scheduled"].remove(plan_id)
        else:
            plan["status"] = "partial"
        
        # Save updated plan and state
        with open(plan_file, 'w') as f:
            json.dump(plan, f, indent=2)
        self._save_state()
        
        return results
    
    def _execute_operation(self, operation: Dict, plan: Dict) -> Dict:
        """Execute a single consolidation operation."""
        op_type = operation["type"]
        target = operation["target"]
        source_files = operation["source_files"]
        
        try:
            if op_type == "create_batch_review":
                content = self._generate_batch_review_content(source_files, plan)
            elif op_type == "create_consolidated_workflow":
                content = self._generate_consolidated_workflow_content(source_files, plan)
            elif op_type == "create_unified_script":
                content = self._generate_unified_script_content(source_files, plan)
            else:
                return {"success": False, "error": f"Unknown operation type: {op_type}"}
            
            # Create target file (never modify existing files)
            target_path = Path(target)
            target_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Add metadata header
            metadata = f"""# Generated by Planned Consolidation
# Plan ID: {plan['id']}
# Created: {datetime.now().isoformat()}
# Source files: {', '.join(source_files)}
# Operation: {operation['id']}

"""
            
            target_path.write_text(metadata + content)
            
            return {
                "success": True,
                "created_file": str(target_path),
                "operation_id": operation["id"]
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _generate_batch_review_content(self, source_files: List[str], plan: Dict) -> str:
        """Generate batch review content."""
        return f"""# Planned Batch Review Session

## Files to Review
{chr(10).join(f"- [{Path(f).name}]({f})" for f in source_files)}

## Review Process
1. Individual review (30 min each)
2. Cross-analysis (15 min)
3. Prioritization (10 min)
4. Decision making (15 min)

## Notes
*Add review notes here...*

## Decisions
*Record decisions here...*
"""
    
    def _generate_consolidated_workflow_content(self, source_files: List[str], plan: Dict) -> str:
        """Generate consolidated workflow content."""
        return f"""name: Consolidated Workflow (Planned)
on: [push, pull_request]

# Consolidates: {', '.join([Path(f).name for f in source_files])}

jobs:
  consolidated-ci:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run consolidated checks
        run: |
          make review-analyze
          make test
          make lint
"""
    
    def _generate_unified_script_content(self, source_files: List[str], plan: Dict) -> str:
        """Generate unified script content."""
        return f'''#!/usr/bin/env python3
"""Unified script (planned consolidation)."""

# Consolidates functionality from:
{chr(10).join(f"# - {f}" for f in source_files)}

import sys

def main():
    print("Unified script placeholder")
    print("Original scripts preserved:")
    {chr(10).join(f'    print("  - {f}")' for f in source_files)}
    return 0

if __name__ == "__main__":
    sys.exit(main())
'''
    
    def schedule_lazy_cleanup(self, days_after_completion: int = 30):
        """Schedule lazy cleanup of old files after consolidation."""
        cleanup_date = datetime.now() + timedelta(days=days_after_completion)
        
        cleanup_plan = {
            "type": "lazy_cleanup",
            "scheduled_date": cleanup_date.isoformat(),
            "actions": [
                "mark_deprecated_files",
                "create_migration_guide",
                "update_documentation"
            ],
            "preserve_originals": True
        }
        
        cleanup_file = self.plans_dir / f"cleanup-{cleanup_date.strftime('%Y%m%d')}.json"
        with open(cleanup_file, 'w') as f:
            json.dump(cleanup_plan, f, indent=2)
        
        return str(cleanup_file)
    
    def list_scheduled_consolidations(self) -> List[Dict]:
        """List all scheduled consolidations."""
        scheduled = []
        for plan_id in self.state["scheduled"]:
            plan_info = self.state["plans"][plan_id]
            scheduled.append({
                "id": plan_id,
                "status": plan_info["status"],
                "scheduled_date": plan_info["scheduled_date"],
                "days_until": (datetime.fromisoformat(plan_info["scheduled_date"]) - datetime.now()).days
            })
        return sorted(scheduled, key=lambda x: x["scheduled_date"])
    
    def resume_failed_consolidation(self, plan_id: str) -> Dict:
        """Resume a failed consolidation from where it left off."""
        return self.execute_planned_consolidation(plan_id, force=True)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Planned consolidation manager")
    parser.add_argument("action", choices=["plan", "execute", "list", "resume"])
    parser.add_argument("--plan-id", help="Plan ID for execute/resume actions")
    parser.add_argument("--schedule-days", type=int, default=7, help="Days to schedule ahead")
    parser.add_argument("--force", action="store_true", help="Force execution before scheduled time")
    
    args = parser.parse_args()
    
    consolidator = PlannedConsolidation()
    
    if args.action == "plan":
        # Load opportunities from review analyzer
        report_file = Path("data/latest_review_report.json")
        if not report_file.exists():
            print("❌ No review report found. Run 'make review-analyze' first.")
            return 1
        
        with open(report_file) as f:
            report = json.load(f)
        
        opportunities = report.get("consolidation_opportunities", {})
        if not any(opportunities.values()):
            print("📝 No consolidation opportunities found.")
            return 0
        
        plan_id = consolidator.create_consolidation_plan(opportunities, args.schedule_days)
        print(f"📅 Created consolidation plan: {plan_id}")
        print(f"🕒 Scheduled for: {args.schedule_days} days from now")
        
    elif args.action == "execute":
        if not args.plan_id:
            print("❌ --plan-id required for execute action")
            return 1
        
        results = consolidator.execute_planned_consolidation(args.plan_id, args.force)
        
        if "error" in results:
            print(f"❌ {results['error']}")
            if results.get("use_force"):
                print("💡 Use --force to execute before scheduled time")
            return 1
        
        print(f"✅ Completed: {len(results['completed'])}")
        print(f"❌ Failed: {len(results['failed'])}")
        print(f"⏭️  Skipped: {len(results['skipped'])}")
        
    elif args.action == "list":
        scheduled = consolidator.list_scheduled_consolidations()
        if not scheduled:
            print("📝 No scheduled consolidations.")
            return 0
        
        print("📅 Scheduled Consolidations:")
        for plan in scheduled:
            status_icon = "🕒" if plan["days_until"] > 0 else "⚡"
            print(f"  {status_icon} {plan['id']} - {plan['days_until']} days")
    
    elif args.action == "resume":
        if not args.plan_id:
            print("❌ --plan-id required for resume action")
            return 1
        
        results = consolidator.resume_failed_consolidation(args.plan_id)
        print(f"🔄 Resumed consolidation: {args.plan_id}")
        print(f"✅ Completed: {len(results.get('completed', []))}")
        print(f"❌ Failed: {len(results.get('failed', []))}")
    
    return 0


if __name__ == "__main__":
    exit(main())
