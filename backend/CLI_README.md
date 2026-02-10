# 🚀 Task Manager CLI Application

A powerful, standalone CLI application for managing tasks with complete CRUD operations and direct database access.

## ✨ Features

- ✅ **Complete CRUD Operations**: Create, Read, Update, Delete tasks
- 🎨 **Beautiful Interface**: Rich text formatting with colors and tables
- 🔄 **Two Modes**: Interactive menu-driven mode & Command-line argument mode
- 🎯 **Advanced Filtering**: Filter by status, priority, and tags
- 📊 **Statistics**: View task completion rates and priority distribution
- 🗄️ **Direct Database Access**: No API dependency required
- 💾 **Soft Delete**: Tasks are marked as deleted by default (can be recovered)
- 🏷️ **Tagging System**: Organize tasks with custom tags

## 📋 Prerequisites

- Python 3.8+
- PostgreSQL database (or SQLite for development)
- Required Python packages (see Installation)

## 🔧 Installation

1. **Install dependencies**:
```bash
cd backend
pip install -r requirements.txt
```

2. **Configure environment**:
Create a `.env` file in the `backend` directory:
```env
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/taskdb
# Or for SQLite:
# DATABASE_URL=sqlite+aiosqlite:///./tasks.db
```

3. **Run database migrations** (if not already done):
```bash
alembic upgrade head
```

## 🎮 Usage

### Interactive Mode (Recommended for beginners)

Simply run the application without arguments:

```bash
python cli_app.py
```

This launches an interactive menu where you can:
1. List all tasks
2. Create new task
3. View task details
4. Update task
5. Complete task
6. Delete task
7. Show statistics
8. Filter tasks
9. Exit

### Command-Line Mode (For automation & scripting)

#### List Tasks
```bash
# List all tasks
python cli_app.py list

# List only completed tasks
python cli_app.py list --completed true

# List tasks by priority
python cli_app.py list --priority high
```

#### Create Task
```bash
# Basic task
python cli_app.py add "Complete project documentation"

# Task with description and priority
python cli_app.py add "Deploy to production" -d "Deploy backend and frontend" -p high

# Task with tags
python cli_app.py add "Review code" -p medium -t "code-review,urgent"
```

#### View Task Details
```bash
python cli_app.py get <task-id>
```

#### Update Task
```bash
# Update title
python cli_app.py update <task-id> -t "New title"

# Update priority and description
python cli_app.py update <task-id> -p high -d "Updated description"

# Mark as completed
python cli_app.py update <task-id> -c true
```

#### Complete Task
```bash
python cli_app.py complete <task-id>
```

#### Delete Task
```bash
# Soft delete (default - can be recovered)
python cli_app.py delete <task-id>

# Permanent delete
python cli_app.py delete <task-id> --hard
```

#### Delete All Tasks
```bash
# Requires confirmation flag for safety
python cli_app.py delete-all --confirm
```

#### Show Statistics
```bash
python cli_app.py stats
```

## 📊 Example Workflow

```bash
# 1. Create some tasks
python cli_app.py add "Setup development environment" -p high -t "setup,dev"
python cli_app.py add "Write unit tests" -p medium -t "testing"
python cli_app.py add "Update documentation" -p low -t "docs"

# 2. List all tasks
python cli_app.py list

# 3. Complete a task (use the task ID from list command)
python cli_app.py complete <task-id>

# 4. View statistics
python cli_app.py stats

# 5. Filter high priority tasks
python cli_app.py list --priority high

# 6. Update a task
python cli_app.py update <task-id> -t "Updated title" -p medium

# 7. Delete a task
python cli_app.py delete <task-id>
```

## 🎨 Interactive Mode Example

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

## 🗂️ Task Properties

Each task has the following properties:

- **ID**: Unique identifier (UUID)
- **Title**: Task name (required, max 500 chars)
- **Description**: Detailed description (optional, max 5000 chars)
- **Completed**: Boolean status (default: false)
- **Priority**: low, medium, or high (default: medium)
- **Tags**: List of custom tags (optional)
- **Due Date**: Optional deadline
- **Created At**: Timestamp of creation
- **Updated At**: Timestamp of last update
- **Completed At**: Timestamp when marked complete
- **Deleted At**: Soft delete timestamp

## 🔍 Filtering & Searching

### By Completion Status
```bash
python cli_app.py list --completed true   # Show only completed
python cli_app.py list --completed false  # Show only pending
```

### By Priority
```bash
python cli_app.py list --priority high
python cli_app.py list --priority medium
python cli_app.py list --priority low
```

### Combined Filters
```bash
python cli_app.py list --priority high --completed false
```

## 📈 Statistics View

The statistics command shows:
- Total number of tasks
- Completed vs Pending tasks
- Completion rate percentage
- Breakdown by priority (High/Medium/Low)

```bash
python cli_app.py stats
```

## 🔐 Security Notes

- The CLI uses a default user ID: `123e4567-e89b-12d3-a456-426614174000`
- All operations are scoped to this user
- Direct database access (no authentication required for local use)
- For production use, implement proper authentication

## 🚨 Troubleshooting

### "DATABASE_URL not found"
Make sure you have a `.env` file in the `backend` directory with `DATABASE_URL` set.

### "Could not connect to database"
- Verify your database is running
- Check the DATABASE_URL format
- Ensure you have run migrations: `alembic upgrade head`

### "Missing dependencies"
Install all required packages:
```bash
pip install -r requirements.txt
```

### "No module named 'app'"
Make sure you're running the CLI from the `backend` directory:
```bash
cd backend
python cli_app.py
```

## 🎯 Advanced Usage

### Scripting Example

Create a bash/PowerShell script to automate task creation:

**PowerShell**:
```powershell
# add-daily-tasks.ps1
python cli_app.py add "Daily standup" -p high -t "meeting,daily"
python cli_app.py add "Code review" -p medium -t "review,daily"
python cli_app.py add "Update documentation" -p low -t "docs,daily"
```

**Bash**:
```bash
#!/bin/bash
# add-daily-tasks.sh
python cli_app.py add "Daily standup" -p high -t "meeting,daily"
python cli_app.py add "Code review" -p medium -t "review,daily"
python cli_app.py add "Update documentation" -p low -t "docs,daily"
```

### Cron Job / Scheduled Task Example

Schedule daily task cleanup (delete completed tasks older than 30 days):

```bash
# Add to crontab (Linux/Mac)
0 0 * * * cd /path/to/backend && python cli_app.py list --completed true
```

## 🤝 Integration with Other Tools

### Export to JSON
You can pipe the output to process tasks:
```bash
python cli_app.py list > tasks.txt
```

### Combine with Git Hooks
```bash
# Pre-commit hook: Check for high-priority tasks
python cli_app.py list --priority high --completed false
```

## 📝 Tips & Best Practices

1. **Use Tags**: Organize tasks with meaningful tags like "urgent", "meeting", "dev", "bug"
2. **Set Priorities**: Always set appropriate priorities for better task management
3. **Regular Cleanup**: Periodically delete old completed tasks
4. **Descriptions**: Add detailed descriptions for complex tasks
5. **Interactive Mode**: Use for exploration; command mode for automation

## 🆘 Need Help?

Run any command with `-h` or `--help`:
```bash
python cli_app.py --help
python cli_app.py list --help
python cli_app.py add --help
```

## 🎊 Features Comparison

| Feature | Interactive Mode | Command Mode |
|---------|-----------------|--------------|
| Easy to use | ✅ Yes | ⚠️ Requires learning commands |
| Automation | ❌ No | ✅ Yes |
| Scripting | ❌ No | ✅ Yes |
| Visual feedback | ✅ Rich tables | ✅ Rich tables |
| Filtering | ✅ Menu-driven | ✅ Arguments |
| Best for | Beginners, exploration | Advanced users, automation |

## 🚀 Quick Start Cheat Sheet

```bash
# Start interactive mode
python cli_app.py

# Quick add task
python cli_app.py add "Task title"

# List all
python cli_app.py list

# View stats
python cli_app.py stats

# Complete task
python cli_app.py complete <id>

# Delete task
python cli_app.py delete <id>
```

---

**Happy Task Managing! 🎉**
