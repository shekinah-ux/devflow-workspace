#!/usr/bin/env python3
"""Document workflow integration with naming ecosystem and collaborative discussions."""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List


class DocumentWorkflow:
    def __init__(self, workspace_root: str = "."):
        self.root = Path(workspace_root).resolve()
        self.channels = ["nightly", "preview", "latest"]
        self.doc_types = {
            "proposal": {"channel": "preview", "requires_discussion": True},
            "spec": {"channel": "latest", "requires_discussion": True},
            "guide": {"channel": "latest", "requires_discussion": False},
            "notes": {"channel": "nightly", "requires_discussion": False},
            "meeting": {"channel": "preview", "requires_discussion": True}
        }
    
    def create_document(self, doc_name: str, doc_type: str, content: str = None) -> Dict:
        """Create document following naming convention with workflow."""
        if doc_type not in self.doc_types:
            raise ValueError(f"Invalid doc type. Use: {', '.join(self.doc_types.keys())}")
        
        config = self.doc_types[doc_type]
        channel = config["channel"]
        
        # Generate strict naming
        strict_name = f"{doc_name}_{channel}.md"
        doc_path = self.root / channel / strict_name
        
        # Create document with workflow metadata
        doc_content = self._generate_document_template(doc_name, doc_type, content)
        
        # Ensure channel directory exists
        doc_path.parent.mkdir(parents=True, exist_ok=True)
        doc_path.write_text(doc_content)
        
        # Register in version registry
        try:
            from version_registry import VersionRegistry
        except ImportError:
            import sys
            sys.path.append(str(self.root / "scripts"))
            from version_registry import VersionRegistry
        
        registry = VersionRegistry()
        registry.register_file(str(doc_path), "active")
        
        # Initialize discussion if required
        discussion_path = None
        if config["requires_discussion"]:
            discussion_path = self._create_discussion_thread(doc_path, doc_type)
        
        return {
            "document": str(doc_path),
            "strict_name": strict_name,
            "channel": channel,
            "type": doc_type,
            "discussion": discussion_path,
            "workflow_status": "created"
        }
    
    def _generate_document_template(self, doc_name: str, doc_type: str, content: str) -> str:
        """Generate document template with workflow metadata."""
        timestamp = datetime.now().isoformat()
        
        templates = {
            "proposal": f"""# {doc_name.replace('_', ' ').title()}

**Type**: Proposal
**Status**: Draft
**Created**: {timestamp}
**Channel**: preview
**Requires**: Discussion & Review

---

## Summary
{content or "Brief summary of the proposal..."}

## Problem Statement
*What problem does this solve?*

## Proposed Solution
*How do we solve it?*

## Implementation Plan
*Step-by-step implementation*

## Discussion Thread
See: `discussions/{doc_name}_discussion.md`

---
*This document follows the naming ecosystem workflow*
""",
            
            "spec": f"""# {doc_name.replace('_', ' ').title()} Specification

**Type**: Specification
**Status**: Draft
**Created**: {timestamp}
**Channel**: latest
**Version**: 1.0

---

## Overview
{content or "Technical specification overview..."}

## Requirements
*Functional and non-functional requirements*

## Architecture
*System design and architecture*

## API/Interface
*Public interfaces and contracts*

## Discussion Thread
See: `discussions/{doc_name}_discussion.md`

---
*This document follows the naming ecosystem workflow*
""",
            
            "guide": f"""# {doc_name.replace('_', ' ').title()} Guide

**Type**: Guide
**Created**: {timestamp}
**Channel**: latest

---

## Introduction
{content or "Guide introduction..."}

## Prerequisites
*What you need before starting*

## Step-by-Step Instructions
*Detailed instructions*

## Examples
*Practical examples*

## Troubleshooting
*Common issues and solutions*

---
*This document follows the naming ecosystem workflow*
""",
            
            "notes": f"""# {doc_name.replace('_', ' ').title()} Notes

**Type**: Notes
**Created**: {timestamp}
**Channel**: nightly

---

## Notes
{content or "Your notes here..."}

## Ideas
*Brainstorming and ideas*

## TODO
*Action items*

---
*This document follows the naming ecosystem workflow*
""",
            
            "meeting": f"""# {doc_name.replace('_', ' ').title()} Meeting

**Type**: Meeting Notes
**Date**: {timestamp}
**Channel**: preview
**Status**: Draft

---

## Attendees
*List of attendees*

## Agenda
{content or "Meeting agenda..."}

## Discussion Points
*Key discussion points*

## Decisions Made
*Decisions and outcomes*

## Action Items
*Follow-up actions*

## Discussion Thread
See: `discussions/{doc_name}_discussion.md`

---
*This document follows the naming ecosystem workflow*
"""
        }
        
        return templates.get(doc_type, templates["guide"])
    
    def _create_discussion_thread(self, doc_path: Path, doc_type: str) -> str:
        """Create discussion thread for collaborative documents."""
        doc_name = doc_path.stem.replace(f"_{doc_path.parent.name}", "")
        
        discussions_dir = self.root / "discussions"
        discussions_dir.mkdir(exist_ok=True)
        
        discussion_name = f"{doc_name}_discussion.md"
        discussion_path = discussions_dir / discussion_name
        
        discussion_content = f"""# Discussion: {doc_name.replace('_', ' ').title()}

**Document**: `{doc_path.relative_to(self.root)}`
**Type**: {doc_type}
**Created**: {datetime.now().isoformat()}
**Status**: Open

---

## Discussion Guidelines

1. **Sign your comments** with name and date
2. **Quote specific sections** when providing feedback
3. **Use clear action items** for decisions needed
4. **Mark resolved items** with ✅

---

## Comments & Feedback

### Initial Discussion
*Add your comments below...*

---

## Decisions Made
*Record final decisions here*

## Action Items
- [ ] Review document content
- [ ] Gather stakeholder feedback
- [ ] Finalize and approve

---

## Participants
- Document Author: {datetime.now().strftime('%Y-%m-%d')}

*Add your name when you participate in discussion*
"""
        
        discussion_path.write_text(discussion_content)
        return str(discussion_path)
    
    def add_discussion_comment(self, doc_name: str, comment: str, author: str) -> bool:
        """Add comment to document discussion."""
        discussion_path = self.root / "discussions" / f"{doc_name}_discussion.md"
        
        if not discussion_path.exists():
            return False
        
        # Read existing content
        content = discussion_path.read_text()
        
        # Add new comment
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')
        new_comment = f"""
### {author} - {timestamp}
{comment}

---
"""
        
        # Insert before "## Decisions Made"
        if "## Decisions Made" in content:
            content = content.replace("## Decisions Made", new_comment + "## Decisions Made")
        else:
            content += new_comment
        
        discussion_path.write_text(content)
        return True
    
    def promote_document(self, doc_path: str, target_channel: str) -> Dict:
        """Promote document between channels."""
        source_path = Path(doc_path)
        if not source_path.exists():
            raise FileNotFoundError(f"Document not found: {doc_path}")
        
        # Parse current naming
        current_name = source_path.name
        base_name = current_name.replace(f"_{source_path.parent.name}.md", "")
        
        # Generate target naming
        target_name = f"{base_name}_{target_channel}.md"
        target_path = self.root / target_channel / target_name
        
        # Create target directory
        target_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Copy content with updated metadata
        content = source_path.read_text()
        
        # Update channel in metadata
        updated_content = content.replace(
            f"**Channel**: {source_path.parent.name}",
            f"**Channel**: {target_channel}"
        )
        
        # Add promotion note
        promotion_note = f"\n*Promoted from {source_path.parent.name} to {target_channel} on {datetime.now().strftime('%Y-%m-%d')}*\n"
        updated_content = updated_content.replace("---\n*This document follows", promotion_note + "---\n*This document follows")
        
        target_path.write_text(updated_content)
        
        # Register new version
        try:
            from version_registry import VersionRegistry
        except ImportError:
            import sys
            sys.path.append(str(self.root / "scripts"))
            from version_registry import VersionRegistry
        
        registry = VersionRegistry()
        registry.register_file(str(target_path), "active")
        registry.set_purpose(str(source_path), "backup", schedule_days=30)
        
        return {
            "promoted_from": str(source_path),
            "promoted_to": str(target_path),
            "channel": target_channel,
            "status": "promoted"
        }
    
    def list_documents(self, channel: str = None, doc_type: str = None) -> Dict:
        """List documents in the ecosystem."""
        result = {}
        
        channels_to_check = [channel] if channel else self.channels
        
        for ch in channels_to_check:
            ch_dir = self.root / ch
            if not ch_dir.exists():
                continue
            
            docs = []
            for doc_path in ch_dir.glob("*.md"):
                # Parse document metadata
                try:
                    content = doc_path.read_text()
                    doc_info = self._parse_document_metadata(content, doc_path)
                    
                    if doc_type and doc_info.get("type") != doc_type:
                        continue
                    
                    docs.append(doc_info)
                except:
                    docs.append({
                        "name": doc_path.name,
                        "path": str(doc_path),
                        "type": "unknown",
                        "status": "unknown"
                    })
            
            result[ch] = docs
        
        return result
    
    def _parse_document_metadata(self, content: str, doc_path: Path) -> Dict:
        """Parse document metadata from content."""
        lines = content.split('\n')
        metadata = {
            "name": doc_path.name,
            "path": str(doc_path),
            "type": "unknown",
            "status": "unknown",
            "created": "unknown",
            "has_discussion": False
        }
        
        for line in lines[:20]:  # Check first 20 lines
            if "**Type**:" in line:
                metadata["type"] = line.split("**Type**:")[1].strip().lower()
            elif "**Status**:" in line:
                metadata["status"] = line.split("**Status**:")[1].strip().lower()
            elif "**Created**:" in line:
                metadata["created"] = line.split("**Created**:")[1].strip()
            elif "Discussion Thread" in line or "discussions/" in line:
                metadata["has_discussion"] = True
        
        return metadata


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Document workflow with naming ecosystem")
    parser.add_argument("action", choices=["create", "comment", "promote", "list"])
    parser.add_argument("--name", help="Document name")
    parser.add_argument("--type", choices=["proposal", "spec", "guide", "notes", "meeting"], help="Document type")
    parser.add_argument("--content", help="Initial content")
    parser.add_argument("--comment", help="Comment text")
    parser.add_argument("--author", help="Comment author")
    parser.add_argument("--source", help="Source document path")
    parser.add_argument("--channel", choices=["nightly", "preview", "latest"], help="Target channel")
    
    args = parser.parse_args()
    
    workflow = DocumentWorkflow()
    
    try:
        if args.action == "create":
            if not args.name or not args.type:
                print("❌ --name and --type required")
                return 1
            
            result = workflow.create_document(args.name, args.type, args.content)
            
            print(f"✅ Created: {result['document']}")
            print(f"📁 Channel: {result['channel']}")
            print(f"📄 Type: {result['type']}")
            if result['discussion']:
                print(f"💬 Discussion: {result['discussion']}")
        
        elif args.action == "comment":
            if not args.name or not args.comment or not args.author:
                print("❌ --name, --comment, and --author required")
                return 1
            
            success = workflow.add_discussion_comment(args.name, args.comment, args.author)
            if success:
                print(f"✅ Added comment to {args.name} discussion")
            else:
                print(f"❌ Discussion not found for {args.name}")
        
        elif args.action == "promote":
            if not args.source or not args.channel:
                print("❌ --source and --channel required")
                return 1
            
            result = workflow.promote_document(args.source, args.channel)
            print(f"⬆️  Promoted: {result['promoted_from']} → {result['promoted_to']}")
        
        elif args.action == "list":
            docs = workflow.list_documents(args.channel, args.type)
            
            print("📋 Documents in Ecosystem:")
            for channel, doc_list in docs.items():
                if doc_list:
                    print(f"\n{channel.upper()}:")
                    for doc in doc_list:
                        discussion_icon = "💬" if doc.get("has_discussion") else "📄"
                        print(f"  {discussion_icon} {doc['name']} ({doc['type']}) - {doc['status']}")
    
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
