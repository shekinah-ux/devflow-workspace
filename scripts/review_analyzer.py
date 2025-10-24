#!/usr/bin/env python3
"""Review analyzer tool that analyzes new files and builds knowledge base."""

import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Set


class ReviewAnalyzer:
    def __init__(self, workspace_root: str = "."):
        self.root = Path(workspace_root).resolve()
        self.knowledge_file = self.root / "data" / "review_knowledge.json"
        self.knowledge = self._load_knowledge()
    
    def _load_knowledge(self) -> Dict:
        """Load existing knowledge base."""
        if self.knowledge_file.exists():
            with open(self.knowledge_file) as f:
                return json.load(f)
        return {"files": {}, "patterns": {}, "reviews": []}
    
    def _save_knowledge(self):
        """Save knowledge base to file."""
        self.knowledge_file.parent.mkdir(exist_ok=True)
        with open(self.knowledge_file, 'w') as f:
            json.dump(self.knowledge, f, indent=2)
    
    def get_new_files(self) -> List[str]:
        """Get list of untracked files from git."""
        try:
            result = subprocess.run(
                ["git", "status", "--porcelain"], 
                capture_output=True, text=True, check=True
            )
            files = []
            for line in result.stdout.strip().split('\n'):
                if line.startswith('??'):  # Untracked files
                    files.append(line[3:].strip())
            return files
        except subprocess.CalledProcessError:
            return []
    
    def analyze_file(self, filepath: str) -> Dict:
        """Analyze a single file and extract metadata."""
        path = Path(filepath)
        if not path.exists():
            return {}
        
        analysis = {
            "path": filepath,
            "type": self._detect_file_type(path),
            "size": path.stat().st_size,
            "created": datetime.now().isoformat(),
            "category": self._categorize_file(path),
            "content_summary": self._summarize_content(path)
        }
        
        return analysis
    
    def _detect_file_type(self, path: Path) -> str:
        """Detect file type based on extension and content."""
        suffix = path.suffix.lower()
        type_map = {
            '.py': 'python_script',
            '.md': 'markdown_doc',
            '.yml': 'yaml_config',
            '.yaml': 'yaml_config',
            '.json': 'json_data',
            '.sh': 'shell_script'
        }
        return type_map.get(suffix, 'unknown')
    
    def _categorize_file(self, path: Path) -> str:
        """Categorize file based on location and content."""
        parts = path.parts
        
        if 'improvements' in parts:
            return 'improvement_proposal'
        elif 'scripts' in parts:
            return 'automation_script'
        elif 'workflows' in parts:
            return 'ci_workflow'
        elif 'invitations' in parts:
            return 'collaboration'
        elif 'templates' in parts:
            return 'template'
        elif 'tests' in parts:
            return 'test_file'
        elif '.github' in parts:
            return 'github_config'
        elif '.githooks' in parts:
            return 'git_hook'
        else:
            return 'general'
    
    def _summarize_content(self, path: Path) -> Dict:
        """Extract key information from file content."""
        try:
            content = path.read_text(encoding='utf-8')
            summary = {
                "lines": len(content.split('\n')),
                "chars": len(content),
                "keywords": self._extract_keywords(content, path)
            }
            
            if path.suffix == '.md':
                summary.update(self._analyze_markdown(content))
            elif path.suffix == '.py':
                summary.update(self._analyze_python(content))
            elif path.suffix in ['.yml', '.yaml']:
                summary.update(self._analyze_yaml(content))
            
            return summary
        except Exception:
            return {"error": "Could not read file"}
    
    def _extract_keywords(self, content: str, path: Path) -> List[str]:
        """Extract relevant keywords from content."""
        keywords = set()
        
        # Common technical keywords
        tech_keywords = [
            'workflow', 'automation', 'git', 'ci', 'cd', 'test', 'lint',
            'proposal', 'improvement', 'fix', 'feature', 'refactor',
            'security', 'performance', 'integration', 'analysis'
        ]
        
        content_lower = content.lower()
        for keyword in tech_keywords:
            if keyword in content_lower:
                keywords.add(keyword)
        
        # Extract IDs like WORKFLOW-XXX, FIX-XXX
        import re
        ids = re.findall(r'(WORKFLOW-\d+|FIX-\d+|SEC-\d+)', content)
        keywords.update(ids)
        
        return list(keywords)
    
    def _analyze_markdown(self, content: str) -> Dict:
        """Analyze markdown-specific content."""
        lines = content.split('\n')
        headers = [line for line in lines if line.startswith('#')]
        
        # Extract proposal metadata if present
        metadata = {}
        for line in lines[:20]:  # Check first 20 lines
            if '**ID**:' in line:
                metadata['proposal_id'] = line.split('**ID**:')[1].strip()
            elif '**Priority**:' in line:
                metadata['priority'] = line.split('**Priority**:')[1].strip()
            elif '**Status**:' in line:
                metadata['status'] = line.split('**Status**:')[1].strip()
        
        return {
            "headers": len(headers),
            "first_header": headers[0] if headers else None,
            "metadata": metadata
        }
    
    def _analyze_python(self, content: str) -> Dict:
        """Analyze Python-specific content."""
        lines = content.split('\n')
        functions = [line for line in lines if line.strip().startswith('def ')]
        classes = [line for line in lines if line.strip().startswith('class ')]
        imports = [line for line in lines if line.strip().startswith(('import ', 'from '))]
        
        return {
            "functions": len(functions),
            "classes": len(classes),
            "imports": len(imports),
            "has_main": 'if __name__ == "__main__"' in content
        }
    
    def _analyze_yaml(self, content: str) -> Dict:
        """Analyze YAML-specific content."""
        try:
            import yaml
            data = yaml.safe_load(content)
            return {
                "yaml_valid": True,
                "top_keys": list(data.keys()) if isinstance(data, dict) else []
            }
        except:
            return {"yaml_valid": False}
    
    def build_review_report(self, files: List[str]) -> Dict:
        """Build comprehensive review report for files."""
        report = {
            "timestamp": datetime.now().isoformat(),
            "total_files": len(files),
            "files": [],
            "categories": {},
            "patterns": {},
            "risk_assessment": {},
            "priority_matrix": {},
            "consolidation_opportunities": {},
            "recommendations": []
        }
        
        for filepath in files:
            analysis = self.analyze_file(filepath)
            if analysis:
                analysis["risk_score"] = self._calculate_risk_score(analysis)
                analysis["priority_level"] = self._determine_priority(analysis)
                report["files"].append(analysis)
                
                # Count categories
                category = analysis.get("category", "unknown")
                report["categories"][category] = report["categories"].get(category, 0) + 1
        
        # Generate patterns and assessments
        report["patterns"] = self._identify_patterns(report["files"])
        report["risk_assessment"] = self._assess_overall_risk(report["files"], report["patterns"])
        report["priority_matrix"] = self._build_priority_matrix(report["files"])
        report["consolidation_opportunities"] = self._identify_consolidation_opportunities(report["files"])
        report["recommendations"] = self._generate_recommendations(report)
        
        return report
    
    def _identify_patterns(self, files: List[Dict]) -> Dict:
        """Identify patterns in the analyzed files."""
        patterns = {
            "workflow_focus": False,
            "git_enhancement": False,
            "automation_heavy": False,
            "proposal_batch": False,
            "security_impact": False,
            "breaking_changes": False,
            "cross_package_impact": False
        }
        
        workflow_count = sum(1 for f in files if 'workflow' in f.get('keywords', []))
        git_count = sum(1 for f in files if 'git' in f.get('keywords', []))
        automation_count = sum(1 for f in files if f.get('category') == 'automation_script')
        proposal_count = sum(1 for f in files if f.get('category') == 'improvement_proposal')
        security_count = sum(1 for f in files if any(kw in f.get('keywords', []) for kw in ['security', 'SEC-']))
        
        # Check for breaking changes indicators
        breaking_indicators = ['breaking', 'migration', 'deprecated', 'remove', 'delete']
        breaking_count = sum(1 for f in files for kw in breaking_indicators if kw in str(f.get('content_summary', {})).lower())
        
        # Check for cross-package impact
        package_keywords = ['packages/', 'devflow-', 'cross-package', 'integration']
        cross_package_count = sum(1 for f in files if any(kw in f.get('path', '') for kw in package_keywords))
        
        patterns["workflow_focus"] = workflow_count >= 3
        patterns["git_enhancement"] = git_count >= 2
        patterns["automation_heavy"] = automation_count >= 2
        patterns["proposal_batch"] = proposal_count >= 3
        patterns["security_impact"] = security_count > 0
        patterns["breaking_changes"] = breaking_count > 0
        patterns["cross_package_impact"] = cross_package_count > 0
        
        return patterns
    
    def _calculate_risk_score(self, analysis: Dict) -> int:
        """Calculate risk score (0-10) for a file."""
        score = 0
        
        # Category-based risk
        high_risk_categories = ['automation_script', 'ci_workflow', 'git_hook']
        if analysis.get('category') in high_risk_categories:
            score += 3
        
        # Size-based risk
        if analysis.get('size', 0) > 5000:  # Large files
            score += 2
        
        # Keyword-based risk
        high_risk_keywords = ['security', 'delete', 'remove', 'migration', 'breaking']
        keywords = analysis.get('keywords', [])
        score += sum(2 for kw in high_risk_keywords if kw in keywords)
        
        # Priority-based risk
        priority = analysis.get('content_summary', {}).get('metadata', {}).get('priority')
        if priority == 'High':
            score += 3
        elif priority == 'Medium':
            score += 1
        
        return min(score, 10)  # Cap at 10
    
    def _determine_priority(self, analysis: Dict) -> str:
        """Determine review priority level."""
        risk_score = analysis.get('risk_score', 0)
        category = analysis.get('category', '')
        
        if risk_score >= 7:
            return 'CRITICAL'
        elif risk_score >= 5 or category in ['ci_workflow', 'automation_script']:
            return 'HIGH'
        elif risk_score >= 3 or category == 'improvement_proposal':
            return 'MEDIUM'
        else:
            return 'LOW'
    
    def _assess_overall_risk(self, files: List[Dict], patterns: Dict) -> Dict:
        """Assess overall risk of the file batch."""
        risk_scores = [f.get('risk_score', 0) for f in files]
        
        return {
            "max_risk": max(risk_scores) if risk_scores else 0,
            "avg_risk": sum(risk_scores) / len(risk_scores) if risk_scores else 0,
            "high_risk_files": len([s for s in risk_scores if s >= 7]),
            "critical_patterns": [k for k, v in patterns.items() if v and k in ['security_impact', 'breaking_changes']],
            "overall_level": "HIGH" if max(risk_scores, default=0) >= 7 else "MEDIUM" if max(risk_scores, default=0) >= 4 else "LOW"
        }
    
    def _build_priority_matrix(self, files: List[Dict]) -> Dict:
        """Build priority matrix for review scheduling."""
        matrix = {"CRITICAL": [], "HIGH": [], "MEDIUM": [], "LOW": []}
        
        for file_analysis in files:
            priority = file_analysis.get('priority_level', 'LOW')
            matrix[priority].append({
                "path": file_analysis.get('path'),
                "category": file_analysis.get('category'),
                "risk_score": file_analysis.get('risk_score', 0),
                "keywords": file_analysis.get('keywords', [])[:3]  # Top 3 keywords
            })
        
        return matrix
    
    def _identify_consolidation_opportunities(self, files: List[Dict]) -> Dict:
        """Identify opportunities to consolidate related files."""
        opportunities = {
            "workflow_consolidation": [],
            "proposal_batching": [],
            "script_merging": [],
            "template_standardization": [],
            "documentation_grouping": []
        }
        
        # Group files by similarity
        workflow_files = [f for f in files if 'workflow' in f.get('keywords', []) or f.get('category') == 'ci_workflow']
        proposal_files = [f for f in files if f.get('category') == 'improvement_proposal']
        script_files = [f for f in files if f.get('category') == 'automation_script']
        template_files = [f for f in files if f.get('category') == 'template']
        
        # Workflow consolidation opportunities
        if len(workflow_files) >= 2:
            related_workflows = self._find_related_workflows(workflow_files)
            if related_workflows:
                opportunities["workflow_consolidation"] = [{
                    "type": "merge_workflows",
                    "files": [f['path'] for f in related_workflows],
                    "reason": "Related workflow functionality can be consolidated",
                    "benefit": "Reduced maintenance overhead, cleaner CI pipeline"
                }]
        
        # Proposal batching opportunities
        if len(proposal_files) >= 3:
            proposal_groups = self._group_proposals_by_theme(proposal_files)
            for theme, group in proposal_groups.items():
                if len(group) >= 2:
                    opportunities["proposal_batching"].append({
                        "type": "batch_review",
                        "theme": theme,
                        "files": [f['path'] for f in group],
                        "reason": f"Multiple {theme}-related proposals can be reviewed together",
                        "benefit": "Coordinated implementation, reduced context switching"
                    })
        
        # Script merging opportunities
        if len(script_files) >= 2:
            similar_scripts = self._find_similar_scripts(script_files)
            for group in similar_scripts:
                if len(group) >= 2:
                    opportunities["script_merging"].append({
                        "type": "merge_scripts",
                        "files": [f['path'] for f in group],
                        "reason": "Scripts have overlapping functionality",
                        "benefit": "Single source of truth, easier maintenance"
                    })
        
        # Template standardization
        if len(template_files) >= 2:
            opportunities["template_standardization"].append({
                "type": "standardize_templates",
                "files": [f['path'] for f in template_files],
                "reason": "Multiple templates can share common structure",
                "benefit": "Consistent formatting, easier updates"
            })
        
        return opportunities
    
    def _find_related_workflows(self, workflow_files: List[Dict]) -> List[Dict]:
        """Find workflows that could be consolidated."""
        # Simple heuristic: workflows with similar keywords
        if len(workflow_files) < 2:
            return []
        
        # Check for CI-related workflows
        ci_workflows = [f for f in workflow_files if any(kw in f.get('keywords', []) for kw in ['ci', 'test', 'lint'])]
        if len(ci_workflows) >= 2:
            return ci_workflows
        
        return []
    
    def _group_proposals_by_theme(self, proposal_files: List[Dict]) -> Dict[str, List[Dict]]:
        """Group proposals by common themes."""
        themes = {}
        
        for proposal in proposal_files:
            keywords = proposal.get('keywords', [])
            
            # Determine theme based on keywords and ID patterns
            theme = 'general'
            if any('WORKFLOW-' in kw for kw in keywords):
                theme = 'workflow'
            elif any('FIX-' in kw for kw in keywords):
                theme = 'bugfix'
            elif any('SEC-' in kw for kw in keywords):
                theme = 'security'
            elif any(kw in keywords for kw in ['automation', 'ci', 'integration']):
                theme = 'automation'
            
            if theme not in themes:
                themes[theme] = []
            themes[theme].append(proposal)
        
        return themes
    
    def _find_similar_scripts(self, script_files: List[Dict]) -> List[List[Dict]]:
        """Find scripts with similar functionality."""
        groups = []
        
        # Group by common keywords
        keyword_groups = {}
        for script in script_files:
            keywords = script.get('keywords', [])
            key_signature = tuple(sorted([kw for kw in keywords if kw in ['git', 'workflow', 'test', 'analysis']]))
            
            if key_signature and len(key_signature) >= 1:
                if key_signature not in keyword_groups:
                    keyword_groups[key_signature] = []
                keyword_groups[key_signature].append(script)
        
        # Return groups with 2+ scripts
        return [group for group in keyword_groups.values() if len(group) >= 2]
    
    def _generate_recommendations(self, report: Dict) -> List[str]:
        """Generate actionable recommendations based on analysis."""
        recommendations = []
        patterns = report["patterns"]
        categories = report["categories"]
        files = report["files"]
        consolidations = report["consolidation_opportunities"]
        
        # Priority-based recommendations
        high_priority_proposals = [f for f in files if f.get("content_summary", {}).get("metadata", {}).get("priority") == "High"]
        if high_priority_proposals:
            recommendations.append(f"🔥 {len(high_priority_proposals)} HIGH PRIORITY proposals need immediate review")
        
        # Consolidation recommendations
        if consolidations.get("proposal_batching"):
            batch_count = len(consolidations["proposal_batching"])
            recommendations.append(f"📦 {batch_count} proposal batching opportunities - consider themed review sessions")
        
        if consolidations.get("workflow_consolidation"):
            recommendations.append("🔄 Workflow consolidation possible - merge related CI/CD workflows")
        
        if consolidations.get("script_merging"):
            script_groups = len(consolidations["script_merging"])
            recommendations.append(f"🔧 {script_groups} script merging opportunities - consolidate similar functionality")
        
        # Security-related files
        security_files = [f for f in files if any(kw in f.get("keywords", []) for kw in ["security", "SEC-", "vulnerability"])]
        if security_files:
            recommendations.append(f"🔒 {len(security_files)} security-related files require security review")
        
        # Workflow impact analysis
        if patterns.get("git_enhancement"):
            recommendations.append("⚠️  Git workflow changes - run integration tests before merge")
        
        if patterns.get("automation_heavy"):
            recommendations.append("🤖 New automation detected - verify script permissions and test in sandbox")
        
        # CI/CD impact
        if categories.get("ci_workflow", 0) > 0:
            recommendations.append("🚀 CI/CD pipeline changes - validate with test deployment")
        
        # Collaboration workflow
        if categories.get("collaboration", 0) > 0:
            recommendations.append("👥 New collaboration files - notify relevant team members")
        
        # Batch processing suggestions
        if patterns.get("proposal_batch"):
            recommendations.append("📋 Multiple proposals detected - schedule dedicated review session")
        
        return recommendations
    
    def update_knowledge(self, report: Dict):
        """Update knowledge base with new review data."""
        # Add files to knowledge base
        for file_analysis in report["files"]:
            filepath = file_analysis["path"]
            self.knowledge["files"][filepath] = file_analysis
        
        # Update patterns
        self.knowledge["patterns"].update(report["patterns"])
        
        # Add review record
        review_record = {
            "timestamp": report["timestamp"],
            "files_count": report["total_files"],
            "categories": report["categories"],
            "recommendations": report["recommendations"]
        }
        self.knowledge["reviews"].append(review_record)
        
        # Keep only last 10 reviews
        self.knowledge["reviews"] = self.knowledge["reviews"][-10:]
        
        self._save_knowledge()
    
    def run_analysis(self) -> Dict:
        """Run complete analysis on new files."""
        new_files = self.get_new_files()
        if not new_files:
            return {"message": "No new files to analyze"}
        
        print(f"Analyzing {len(new_files)} new files...")
        report = self.build_review_report(new_files)
        self.update_knowledge(report)
        
        return report


def main():
    analyzer = ReviewAnalyzer()
    report = analyzer.run_analysis()
    
    if "message" in report:
        print(report["message"])
        return
    
    # Print enhanced summary
    print(f"\n📊 Review Analysis Complete")
    print(f"Files analyzed: {report['total_files']}")
    print(f"Categories: {', '.join(report['categories'].keys())}")
    
    # Risk assessment
    risk = report["risk_assessment"]
    print(f"\n🎯 Risk Assessment: {risk['overall_level']}")
    print(f"Max risk score: {risk['max_risk']}/10")
    print(f"High-risk files: {risk['high_risk_files']}")
    if risk["critical_patterns"]:
        print(f"Critical patterns: {', '.join(risk['critical_patterns'])}")
    
    # Consolidation opportunities
    consolidations = report["consolidation_opportunities"]
    total_opportunities = sum(len(v) for v in consolidations.values() if isinstance(v, list))
    if total_opportunities > 0:
        print(f"\n🔄 Consolidation Opportunities ({total_opportunities} found):")
        
        if consolidations.get("proposal_batching"):
            for batch in consolidations["proposal_batching"]:
                print(f"  📦 {batch['theme'].title()} batch: {len(batch['files'])} proposals")
                print(f"     → {batch['benefit']}")
        
        if consolidations.get("workflow_consolidation"):
            for wf in consolidations["workflow_consolidation"]:
                print(f"  🔄 Workflow merge: {len(wf['files'])} files")
                print(f"     → {wf['benefit']}")
        
        if consolidations.get("script_merging"):
            for script in consolidations["script_merging"]:
                print(f"  🔧 Script consolidation: {len(script['files'])} scripts")
                print(f"     → {script['benefit']}")
    
    # Priority matrix
    matrix = report["priority_matrix"]
    for level in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]:
        if matrix[level]:
            print(f"\n🔥 {level} Priority ({len(matrix[level])} files):")
            for item in matrix[level][:3]:  # Show top 3
                print(f"  • {item['path']} (risk: {item['risk_score']}) - {item['category']}")
    
    # Recommendations
    if report["recommendations"]:
        print(f"\n💡 Action Items:")
        for rec in report["recommendations"]:
            print(f"  {rec}")
    
    # Save detailed report
    report_file = Path("data/latest_review_report.json")
    report_file.parent.mkdir(exist_ok=True)
    with open(report_file, 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"\n📄 Detailed report: {report_file}")
    print(f"📚 Knowledge base: data/review_knowledge.json")


if __name__ == "__main__":
    main()
