# 🚀 Quick Start - Task Manager CLI

Get started with the Task Manager CLI in 3 simple steps!

## ⚡ Super Quick Start

### Windows (PowerShell)
```powershell
backend
.\start_cli.ps1
```

### Linux/Mac (Bash)
```bash
cd backend
chmod +x start_cli.sh
./start_cli.sh
```

## 📦 Step-by-Step Setup

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Database
Create a `.env` file in the `backend` directory:
```env
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/taskdb
```

Or use SQLite for quick testing:
```env
DATABASE_URL=sqlite+aiosqlite:///./tasks.db
```

### 3. Run Database Migrations
```bash
alembic upgrade head
```

### 4. Start the CLI

**Interactive Mode** (Recommended for beginners):
```bash
python cli_app.py
```

**Command Mode** (For quick operations):
```bash
# Add a task
python cli_app.py add "My first task" -p high

# List all tasks
python cli_app.py list

# Show statistics
python cli_app.py stats
```

## 🎮 Common Operations

### Create Tasks
```bash
# Simple task
python cli_app.py add "Complete project"

# Task with details
python cli_app.py add "Write documentation" -d "API docs needed" -p high -t "docs,urgent"
```

### View Tasks
```bash
# List all tasks
python cli_app.py list

# Filter by status
python cli_app.py list --completed false

# Filter by priority
python cli_app.py list --priority high
```

### Update Tasks
```bash
# Get task ID from list command first
python cli_app.py list

# Complete a task
python cli_app.py complete <task-id>

# Update task details
python cli_app.py update <task-id> -t "New title" -p medium
```

### Delete Tasks
```bash
# Soft delete (can be recovered)
python cli_app.py delete <task-id>

# Permanent delete
python cli_app.py delete <task-id> --hard
```

### Statistics
```bash
python cli_app.py stats
```

## 🎨 Interactive Mode Features

When you run `python cli_app.py` without arguments, you get an interactive menu:

1. **List all tasks** - View all your tasks in a beautiful table
2. **Create new task** - Step-by-step task creation
3. **View task details** - See full details of any task
4. **Update task** - Modify existing tasks
5. **Complete task** - Mark tasks as done
6. **Delete task** - Remove tasks (with confirmation)
7. **Show statistics** - View task analytics
8. **Filter tasks** - Filter by status, priority, or tags
9. **Exit** - Close the application

## 💡 Tips

- **Use task numbers**: In interactive mode, tasks are numbered for easy reference
- **Filters are powerful**: Combine filters to find exactly what you need
- **Soft delete is default**: Deleted tasks can be recovered from the database
- **Tags are flexible**: Add multiple tags separated by commas
- **Colors help**: 🔴 High, 🟡 Medium, 🟢 Low priority

## 🆘 Troubleshooting

### "DATABASE_URL not found"
Create a `.env` file with your database URL.

### "Could not connect to database"
1. Check if your database is running
2. Verify the DATABASE_URL format
3. Run migrations: `alembic upgrade head`

### "Missing dependencies"
Install requirements: `pip install -r requirements.txt`

### "No module named 'app'"
Run from the backend directory: `cd backend`

## 📚 More Information

For complete documentation, see:
- [CLI_README.md](backend/CLI_README.md) - Full CLI documentation
- [README.md](README.md) - Project overview

## 🎯 Example Workflow

```bash
# Start with some tasks
python cli_app.py add "Setup environment" -p high
python cli_app.py add "Write tests" -p medium
python cli_app.py add "Deploy" -p low

# View all tasks
python cli_app.py list

# Complete the first task
python cli_app.py complete <task-id>

# Check your progress
python cli_app.py stats

# Filter to see what's left
python cli_app.py list --completed false
```

---

**Ready to manage your tasks? Start now!** 🎉

```bash
cd backend
python cli_app.py
```
