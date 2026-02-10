# 🎯 CLI Demo Examples - Copy & Paste Ready

## Quick Demo Workflow

### 1. Start Interactive Mode
```bash
cd backend
python cli_app.py
```

### 2. Create Some Sample Tasks
```bash
# High priority work task
python cli_app.py add "Deploy production release" -d "Deploy v2.0 to production servers" -p high -t "deployment,urgent,work"

# Medium priority tasks
python cli_app.py add "Code review for PR #123" -d "Review authentication changes" -p medium -t "code-review,backend"
python cli_app.py add "Update API documentation" -d "Document new endpoints" -p medium -t "docs,api"

# Low priority tasks
python cli_app.py add "Refactor old code" -d "Clean up legacy modules" -p low -t "refactoring,technical-debt"
python cli_app.py add "Team meeting prep" -d "Prepare agenda for weekly sync" -p low -t "meeting,team"
```

### 3. View All Tasks
```bash
python cli_app.py list
```

Expected output:
```
                                 📋 Task List                                  
┌─┬────────────────────────────┬──────────┬─────────┬─────────────┬───────────┐
│#│ Title                      │ Status   │ Priority│ Tags        │ Created   │
├─┼────────────────────────────┼──────────┼─────────┼─────────────┼───────────┤
│1│ Deploy production release  │ ⏹️  Todo  │ 🔴 high │ deployment..│ 2025-12-..│
│2│ Code review for PR #123    │ ⏹️  Todo  │ 🟡 med..│ code-revie..│ 2025-12-..│
│3│ Update API documentation   │ ⏹️  Todo  │ 🟡 med..│ docs, api   │ 2025-12-..│
│4│ Refactor old code          │ ⏹️  Todo  │ 🟢 low  │ refactorin..│ 2025-12-..│
│5│ Team meeting prep          │ ⏹️  Todo  │ 🟢 low  │ meeting, t..│ 2025-12-..│
└─┴────────────────────────────┴──────────┴─────────┴─────────────┴───────────┘
```

### 4. View Task Details
```bash
# Get the task ID from the list above, then:
python cli_app.py get <task-id>
```

### 5. Complete Some Tasks
```bash
# Complete the code review task (use actual task ID)
python cli_app.py complete <task-id>

# Or multiple tasks
python cli_app.py complete <task-id-1>
python cli_app.py complete <task-id-2>
```

### 6. Filter Tasks
```bash
# Show only high priority tasks
python cli_app.py list --priority high

# Show only pending tasks
python cli_app.py list --completed false

# Show only completed tasks
python cli_app.py list --completed true
```

### 7. View Statistics
```bash
python cli_app.py stats
```

Expected output:
```
┌─ 📊 Task Statistics ─┐
│ Total Tasks: 5       │
│ Completed: 2 (40.0%) │
│ Pending: 3           │
│                      │
│ By Priority:         │
│   🔴 High: 1         │
│   🟡 Medium: 2       │
│   🟢 Low: 2          │
└──────────────────────┘
```

### 8. Update a Task
```bash
# Change priority
python cli_app.py update <task-id> -p high

# Change title and description
python cli_app.py update <task-id> -t "New Title" -d "New description"

# Mark as completed (alternative to complete command)
python cli_app.py update <task-id> -c true
```

### 9. Delete a Task
```bash
# Soft delete (default - can be recovered)
python cli_app.py delete <task-id>

# Hard delete (permanent)
python cli_app.py delete <task-id> --hard
```

## 🎮 Interactive Mode Demo

When you run `python cli_app.py`, you'll see:

```
============================================================
🚀 Task Manager CLI - Interactive Mode
============================================================

Commands:
  [1] List all tasks
  [2] Create new task
  [3] View task details
  [4] Update task
  [5] Complete task
  [6] Delete task
  [7] Show statistics
  [8] Filter tasks
  [9] Exit

Enter choice [1]:
```

### Example Interactive Session

1. Choose **[2]** to create a task
   - Enter title: "My new task"
   - Enter description: "This is a test"
   - Select priority: "high"
   - Enter tags: "test,demo"

2. Choose **[1]** to list tasks
   - See your newly created task in a beautiful table

3. Choose **[7]** to view statistics
   - See completion rates and priority breakdown

4. Choose **[5]** to complete a task
   - Enter the task number from the list
   - Task is marked as completed

5. Choose **[9]** to exit

## 🚀 Automation Examples

### Daily Task Script (PowerShell)
```powershell
# daily-tasks.ps1
cd backend

Write-Host "Adding daily tasks..." -ForegroundColor Cyan

python cli_app.py add "Daily standup meeting" -p high -t "meeting,daily"
python cli_app.py add "Check emails" -p medium -t "communication,daily"
python cli_app.py add "Code review" -p medium -t "review,daily"
python cli_app.py add "Update documentation" -p low -t "docs,daily"

Write-Host "`nToday's tasks:" -ForegroundColor Green
python cli_app.py list --completed false
```

### Daily Task Script (Bash)
```bash
#!/bin/bash
# daily-tasks.sh

cd backend

echo "Adding daily tasks..."

python3 cli_app.py add "Daily standup meeting" -p high -t "meeting,daily"
python3 cli_app.py add "Check emails" -p medium -t "communication,daily"
python3 cli_app.py add "Code review" -p medium -t "review,daily"
python3 cli_app.py add "Update documentation" -p low -t "docs,daily"

echo -e "\nToday's tasks:"
python3 cli_app.py list --completed false
```

### Weekly Report Script
```bash
#!/bin/bash
# weekly-report.sh

echo "=== Weekly Task Report ===" > report.txt
echo "" >> report.txt

echo "All Tasks:" >> report.txt
python3 cli_app.py list >> report.txt

echo "" >> report.txt
echo "Statistics:" >> report.txt
python3 cli_app.py stats >> report.txt

echo "Report saved to report.txt"
```

## 🎯 Use Case Examples

### For Developers
```bash
# Sprint planning
python cli_app.py add "Implement user authentication" -p high -t "feature,sprint-1"
python cli_app.py add "Add unit tests" -p high -t "testing,sprint-1"
python cli_app.py add "Update API docs" -p medium -t "docs,sprint-1"

# View sprint tasks
python cli_app.py list --priority high
```

### For Project Managers
```bash
# Project tasks
python cli_app.py add "Client meeting" -p high -t "meeting,client"
python cli_app.py add "Review budget" -p medium -t "finance,planning"
python cli_app.py add "Team retrospective" -p medium -t "meeting,team"

# Track progress
python cli_app.py stats
```

### For Personal Use
```bash
# Daily todos
python cli_app.py add "Grocery shopping" -p medium -t "personal,errands"
python cli_app.py add "Gym workout" -p low -t "personal,health"
python cli_app.py add "Read chapter 5" -p low -t "personal,learning"

# Check what's left
python cli_app.py list --completed false
```

## 🔥 Power User Tips

### Combine with grep/findstr
```bash
# Find tasks with specific tag (Linux/Mac)
python cli_app.py list | grep "urgent"

# Find tasks with specific tag (Windows)
python cli_app.py list | findstr "urgent"
```

### Pipe to file
```bash
# Save task list
python cli_app.py list > tasks_$(date +%Y%m%d).txt

# Save statistics
python cli_app.py stats > stats_report.txt
```

### Quick aliases (Linux/Mac)
```bash
# Add to ~/.bashrc or ~/.zshrc
alias tasks='cd /path/to/backend && python3 cli_app.py'
alias tasks-add='cd /path/to/backend && python3 cli_app.py add'
alias tasks-list='cd /path/to/backend && python3 cli_app.py list'
alias tasks-stats='cd /path/to/backend && python3 cli_app.py stats'

# Usage
tasks list
tasks-add "New task" -p high
```

### Quick aliases (Windows PowerShell)
```powershell
# Add to $PROFILE
function tasks { cd C:\path\to\backend; python cli_app.py $args }
function tasks-add { cd C:\path\to\backend; python cli_app.py add $args }
function tasks-list { cd C:\path\to\backend; python cli_app.py list $args }

# Usage
tasks list
tasks-add "New task" -p high
```

## 🎊 Real-World Scenarios

### Scenario 1: Starting a New Project
```bash
# Setup phase
python cli_app.py add "Setup development environment" -p high -t "setup,dev"
python cli_app.py add "Initialize git repository" -p high -t "setup,git"
python cli_app.py add "Create project structure" -p high -t "setup,structure"
python cli_app.py add "Setup CI/CD pipeline" -p medium -t "devops,ci-cd"

# Check setup tasks
python cli_app.py list --priority high
```

### Scenario 2: Bug Fixing Sprint
```bash
# Add bugs
python cli_app.py add "Fix login timeout issue" -p high -t "bug,critical,auth"
python cli_app.py add "Resolve memory leak" -p high -t "bug,critical,performance"
python cli_app.py add "Fix UI alignment" -p low -t "bug,ui"

# Track progress
python cli_app.py stats
```

### Scenario 3: Release Preparation
```bash
# Pre-release checklist
python cli_app.py add "Run all tests" -p high -t "release,testing"
python cli_app.py add "Update changelog" -p high -t "release,docs"
python cli_app.py add "Build production bundle" -p high -t "release,build"
python cli_app.py add "Deploy to staging" -p high -t "release,deployment"
python cli_app.py add "Notify stakeholders" -p medium -t "release,communication"

# View release tasks
python cli_app.py list --priority high
```

---

**Try these examples to see the CLI in action!** 🚀
