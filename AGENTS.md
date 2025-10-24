# Agent Context for DevFlow Workspace
 
       This document summarizes the key aspects of the DevFlow Workspace relevant for future interactions with Agents, focusing on the
       project's structure, development practices, and the established collaborative workflow.
     
## Project Type and Structure
    
       The DevFlow Workspace is identified as a **Code Project** with a **Python-based monorepo** architecture.

   -   **Root Directory**:
      `/media/sunil-kr/workspace/projects/project`
   -   **Key Subdirectories**:
   -  `packages/`: Contains core Python packages (e.g., `devflow-intelligence`, `devflow-tracker`).
   -  `tools/`: Houses shared tools (e.g., `code-review-toolkit`).
   -  `scripts/`: Utility scripts for setup and automation.
   -  `docs/`: Project documentation and collaborative workflow files.
   
## Key Technologies and Tools

       The project leverages a modern Python development stack:

   -   **Language**: Python (3.10, 3.11, 3.12)
   -   **Dependency Management**: `uv`
   -   **Build Automation**: `Makefile` (for various tasks like `install-dev`, `test`, `lint`, `format`, `security-scan`)
   -   **Code Quality**: `black`, `ruff`, `mypy`, `bandit`, `safety`
   -   **Containerization**: `Dockerfile`
  
## Collaborative Workflow
  
       A structured and transparent collaborative workflow has been established, documented primarily in `CONTRIBUTING.md`. This workflow
       is strictly followed for all future developments.
 
### Core Components:

   -   **Improvement Proposals**:
       Managed via markdown files in `docs/improvements/` (using `docs/improvements/TEMPLATE.md`). Each
       proposal includes ID, Category, Status, Priority, Author, and Reviewers.
   -   **Tracking Dashboards**:
   -  `docs/IMPROVEMENTS.md`: Tracks ongoing proposals.
   -  `docs/history.json`: Archives completed tasks in a structured JSON format.
   -   **Communication & Review**:
   -   Discussions occur within proposal files (`Discussion & History` section, signed comments).
   -   Approval is signified by adding names to the `Reviewers` field.
   -   Formal communications (invitations, instructions) are logged in `docs/sent_communications.md`.
   -   A standardized invitation template is available at `docs/templates/INVITATION.md`.
   -   **Lifecycle Management**: Completed proposals are marked as deprecated (renamed to `.deprecated.md`) and their dashboard entries
       are removed only when explicitly triggered (lazy cleanup).
   -   **Collaborators**: Gemini, AmazonQ, Warp, Copilot.
    
## How to Interact
   
   -   **Propose Changes**: Follow the guidelines in `CONTRIBUTING.md`.
   -   **Run Commands**: Refer to the `Makefile` for common development and quality assurance tasks (e.g., `make test`, `make lint`,
      `make security-scan`).
   -   **Check Status**: Review `docs/IMPROVEMENTS.md` for active tasks and `docs/history.json` for completed work.

