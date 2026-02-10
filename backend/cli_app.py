#!/usr/bin/env python3
"""
Standalone CLI Task Manager
Complete CRUD operations with direct database access
No API dependency required
"""

import sys
import os
import asyncio
from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import Optional, List
import argparse
from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt, Confirm
from rich.panel import Panel
from rich import box

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from sqlmodel import select, col
    from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
    from sqlalchemy.orm import sessionmaker
    from dotenv import load_dotenv
    from app.models.task import Task
except ImportError as e:
    print(f"Error: Missing dependencies. {e}")
    print("Please run: pip install -r requirements.txt")
    sys.exit(1)

# Load environment variables
load_dotenv()

# Console for rich output
console = Console()

# Default user ID for CLI operations
CLI_USER_ID = UUID("123e4567-e89b-12d3-a456-426614174000")

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    console.print("[red]Error: DATABASE_URL not found in environment variables[/red]")
    console.print("[yellow]Please create a .env file with DATABASE_URL[/yellow]")
    sys.exit(1)


class TaskCLI:
    """Task Manager CLI with direct database access"""
    
    def __init__(self):
        self.engine = create_async_engine(
            DATABASE_URL,
            echo=False,
            pool_pre_ping=True,
        )
        self.async_session_factory = sessionmaker(
            self.engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autocommit=False,
            autoflush=False,
        )
    
    async def get_session(self):
        """Get database session"""
        async with self.async_session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()
    
    async def close(self):
        """Close database connections"""
        await self.engine.dispose()
    
    # ==================== CREATE ====================
    
    async def create_task(
        self,
        title: str,
        description: Optional[str] = None,
        priority: str = "medium",
        tags: Optional[List[str]] = None,
        due_date: Optional[datetime] = None
    ) -> Task:
        """Create a new task"""
        async with self.async_session_factory() as session:
            now = datetime.utcnow()  # Use timezone-naive datetime
            task = Task(
                id=uuid4(),
                user_id=CLI_USER_ID,
                title=title,
                description=description,
                priority=priority,
                tags=tags or [],
                due_date=due_date,
                completed=False,
                created_at=now,
                updated_at=now
            )
            session.add(task)
            await session.commit()
            await session.refresh(task)
            
            console.print(f"\n[green]✅ Task created successfully![/green]")
            console.print(f"[cyan]ID:[/cyan] {task.id}")
            console.print(f"[cyan]Title:[/cyan] {task.title}")
            return task
    
    # ==================== READ ====================
    
    async def list_tasks(
        self,
        filter_completed: Optional[bool] = None,
        filter_priority: Optional[str] = None,
        filter_tags: Optional[List[str]] = None
    ):
        """List all tasks with optional filters"""
        async with self.async_session_factory() as session:
            statement = select(Task).where(
                Task.user_id == CLI_USER_ID,
                Task.deleted_at.is_(None)
            )
            
            # Apply filters
            if filter_completed is not None:
                statement = statement.where(Task.completed == filter_completed)
            if filter_priority:
                statement = statement.where(Task.priority == filter_priority)
            if filter_tags:
                # Filter by tags (tasks that have any of the specified tags)
                for tag in filter_tags:
                    statement = statement.where(col(Task.tags).contains([tag]))
            
            statement = statement.order_by(Task.created_at.desc())
            
            result = await session.execute(statement)
            tasks = result.scalars().all()
            
            if not tasks:
                console.print("\n[yellow]📋 No tasks found.[/yellow]")
                return []
            
            # Create rich table
            table = Table(title="📋 Task List", box=box.ROUNDED)
            table.add_column("#", style="cyan", width=3)
            table.add_column("Title", style="white", width=30)
            table.add_column("Status", style="green", width=12)
            table.add_column("Priority", style="yellow", width=10)
            table.add_column("Tags", style="magenta", width=15)
            table.add_column("Created", style="blue", width=12)
            
            for idx, task in enumerate(tasks, 1):
                status = "✅ Done" if task.completed else "⏹️  Todo"
                priority_emoji = {"low": "🟢", "medium": "🟡", "high": "🔴"}
                priority_display = f"{priority_emoji.get(task.priority, '')} {task.priority}"
                tags_display = ", ".join(task.tags[:3]) if task.tags else "-"
                created_display = task.created_at.strftime("%Y-%m-%d")
                
                table.add_row(
                    str(idx),
                    task.title[:30],
                    status,
                    priority_display,
                    tags_display,
                    created_display
                )
            
            console.print()
            console.print(table)
            console.print(f"\n[dim]Total: {len(tasks)} task(s)[/dim]")
            return tasks
    
    async def get_task(self, task_id: UUID) -> Optional[Task]:
        """Get a single task by ID"""
        async with self.async_session_factory() as session:
            statement = select(Task).where(
                Task.id == task_id,
                Task.user_id == CLI_USER_ID,
                Task.deleted_at.is_(None)
            )
            result = await session.execute(statement)
            task = result.scalar_one_or_none()
            
            if not task:
                console.print(f"\n[red]❌ Task not found: {task_id}[/red]")
                return None
            
            # Display detailed task info
            console.print()
            console.print(Panel.fit(
                f"[cyan]Title:[/cyan] {task.title}\n"
                f"[cyan]Description:[/cyan] {task.description or 'N/A'}\n"
                f"[cyan]Status:[/cyan] {'✅ Completed' if task.completed else '⏹️  Todo'}\n"
                f"[cyan]Priority:[/cyan] {task.priority}\n"
                f"[cyan]Tags:[/cyan] {', '.join(task.tags) if task.tags else 'N/A'}\n"
                f"[cyan]Due Date:[/cyan] {task.due_date.strftime('%Y-%m-%d %H:%M') if task.due_date else 'N/A'}\n"
                f"[cyan]Created:[/cyan] {task.created_at.strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"[cyan]Updated:[/cyan] {task.updated_at.strftime('%Y-%m-%d %H:%M:%S')}",
                title=f"Task Details ({task.id})",
                border_style="cyan"
            ))
            return task
    
    # ==================== UPDATE ====================
    
    async def update_task(
        self,
        task_id: UUID,
        title: Optional[str] = None,
        description: Optional[str] = None,
        priority: Optional[str] = None,
        completed: Optional[bool] = None,
        tags: Optional[List[str]] = None,
        due_date: Optional[datetime] = None
    ) -> Optional[Task]:
        """Update an existing task"""
        async with self.async_session_factory() as session:
            statement = select(Task).where(
                Task.id == task_id,
                Task.user_id == CLI_USER_ID,
                Task.deleted_at.is_(None)
            )
            result = await session.execute(statement)
            task = result.scalar_one_or_none()
            
            if not task:
                console.print(f"\n[red]❌ Task not found: {task_id}[/red]")
                return None
            
            # Update fields
            updated = False
            if title is not None:
                task.title = title
                updated = True
            if description is not None:
                task.description = description
                updated = True
            if priority is not None:
                task.priority = priority
                updated = True
            if completed is not None:
                task.completed = completed
                if completed:
                    task.completed_at = datetime.utcnow()  # Use timezone-naive datetime
                else:
                    task.completed_at = None
                updated = True
            if tags is not None:
                task.tags = tags
                updated = True
            if due_date is not None:
                task.due_date = due_date
                updated = True
            
            if updated:
                task.updated_at = datetime.utcnow()  # Use timezone-naive datetime
                await session.commit()
                await session.refresh(task)
                console.print(f"\n[green]✅ Task updated successfully![/green]")
                console.print(f"[cyan]ID:[/cyan] {task.id}")
                console.print(f"[cyan]Title:[/cyan] {task.title}")
            else:
                console.print("\n[yellow]ℹ️  No changes made.[/yellow]")
            
            return task
    
    async def complete_task(self, task_id: UUID) -> Optional[Task]:
        """Mark a task as completed"""
        return await self.update_task(task_id, completed=True)
    
    async def uncomplete_task(self, task_id: UUID) -> Optional[Task]:
        """Mark a task as not completed"""
        return await self.update_task(task_id, completed=False)
    
    # ==================== DELETE ====================
    
    async def delete_task(self, task_id: UUID, soft_delete: bool = True) -> bool:
        """Delete a task (soft delete by default)"""
        async with self.async_session_factory() as session:
            statement = select(Task).where(
                Task.id == task_id,
                Task.user_id == CLI_USER_ID,
                Task.deleted_at.is_(None)
            )
            result = await session.execute(statement)
            task = result.scalar_one_or_none()
            
            if not task:
                console.print(f"\n[red]❌ Task not found: {task_id}[/red]")
                return False
            
            if soft_delete:
                # Soft delete - mark as deleted
                now = datetime.utcnow()  # Use timezone-naive datetime
                task.deleted_at = now
                task.updated_at = now
                await session.commit()
                console.print(f"\n[green]✅ Task deleted (soft): {task.title}[/green]")
            else:
                # Hard delete - remove from database
                await session.delete(task)
                await session.commit()
                console.print(f"\n[green]✅ Task deleted (permanent): {task.title}[/green]")
            
            return True
    
    async def delete_all_tasks(self, confirm: bool = False) -> int:
        """Delete all tasks (requires confirmation)"""
        if not confirm:
            console.print("\n[red]❌ Deletion cancelled. Use --confirm to proceed.[/red]")
            return 0
        
        async with self.async_session_factory() as session:
            statement = select(Task).where(
                Task.user_id == CLI_USER_ID,
                Task.deleted_at.is_(None)
            )
            result = await session.execute(statement)
            tasks = result.scalars().all()
            
            count = len(tasks)
            now = datetime.utcnow()  # Use timezone-naive datetime
            
            for task in tasks:
                task.deleted_at = now
                task.updated_at = now
            
            await session.commit()
            console.print(f"\n[green]✅ Deleted {count} task(s)[/green]")
            return count
    
    # ==================== STATISTICS ====================
    
    async def show_statistics(self):
        """Show task statistics"""
        async with self.async_session_factory() as session:
            # Get all active tasks
            statement = select(Task).where(
                Task.user_id == CLI_USER_ID,
                Task.deleted_at.is_(None)
            )
            result = await session.execute(statement)
            tasks = result.scalars().all()
            
            if not tasks:
                console.print("\n[yellow]📋 No tasks found.[/yellow]")
                return
            
            # Calculate statistics
            total = len(tasks)
            completed = sum(1 for t in tasks if t.completed)
            pending = total - completed
            high_priority = sum(1 for t in tasks if t.priority == "high")
            medium_priority = sum(1 for t in tasks if t.priority == "medium")
            low_priority = sum(1 for t in tasks if t.priority == "low")
            
            # Completion rate
            completion_rate = (completed / total * 100) if total > 0 else 0
            
            # Display statistics
            console.print()
            console.print(Panel.fit(
                f"[cyan]Total Tasks:[/cyan] {total}\n"
                f"[green]Completed:[/green] {completed} ({completion_rate:.1f}%)\n"
                f"[yellow]Pending:[/yellow] {pending}\n"
                f"\n"
                f"[cyan]By Priority:[/cyan]\n"
                f"  [red]🔴 High:[/red] {high_priority}\n"
                f"  [yellow]🟡 Medium:[/yellow] {medium_priority}\n"
                f"  [green]🟢 Low:[/green] {low_priority}",
                title="📊 Task Statistics",
                border_style="cyan"
            ))


# ==================== INTERACTIVE MODE ====================

async def interactive_mode():
    """Interactive menu-driven mode"""
    cli = TaskCLI()
    tasks_cache = []  # Cache for quick access by number
    
    try:
        while True:
            console.print("\n" + "="*60)
            console.print("[bold cyan]🚀 Task Manager CLI - Interactive Mode[/bold cyan]")
            console.print("="*60)
            console.print("\n[cyan]Commands:[/cyan]")
            console.print("  [1] List all tasks")
            console.print("  [2] Create new task")
            console.print("  [3] View task details")
            console.print("  [4] Update task")
            console.print("  [5] Complete task")
            console.print("  [6] Delete task")
            console.print("  [7] Show statistics")
            console.print("  [8] Filter tasks")
            console.print("  [9] Exit")
            
            choice = Prompt.ask("\n[yellow]Enter choice[/yellow]", default="1")
            
            try:
                if choice == "1":
                    # List all tasks
                    tasks_cache = await cli.list_tasks()
                
                elif choice == "2":
                    # Create new task
                    title = Prompt.ask("[cyan]Task title[/cyan]")
                    description = Prompt.ask("[cyan]Description[/cyan] (optional)", default="")
                    priority = Prompt.ask(
                        "[cyan]Priority[/cyan]",
                        choices=["low", "medium", "high"],
                        default="medium"
                    )
                    tags_input = Prompt.ask("[cyan]Tags[/cyan] (comma-separated, optional)", default="")
                    tags = [t.strip() for t in tags_input.split(",") if t.strip()]
                    
                    await cli.create_task(
                        title=title,
                        description=description or None,
                        priority=priority,
                        tags=tags
                    )
                    tasks_cache = []  # Clear cache
                
                elif choice == "3":
                    # View task details
                    if not tasks_cache:
                        tasks_cache = await cli.list_tasks()
                    
                    if tasks_cache:
                        task_num = Prompt.ask("[cyan]Enter task number[/cyan]")
                        try:
                            idx = int(task_num) - 1
                            if 0 <= idx < len(tasks_cache):
                                await cli.get_task(tasks_cache[idx].id)
                            else:
                                console.print("[red]Invalid task number[/red]")
                        except ValueError:
                            console.print("[red]Please enter a valid number[/red]")
                
                elif choice == "4":
                    # Update task
                    if not tasks_cache:
                        tasks_cache = await cli.list_tasks()
                    
                    if tasks_cache:
                        task_num = Prompt.ask("[cyan]Enter task number[/cyan]")
                        try:
                            idx = int(task_num) - 1
                            if 0 <= idx < len(tasks_cache):
                                task_id = tasks_cache[idx].id
                                
                                console.print("\n[dim]Leave blank to keep current value[/dim]")
                                title = Prompt.ask("[cyan]New title[/cyan]", default="")
                                description = Prompt.ask("[cyan]New description[/cyan]", default="")
                                priority = Prompt.ask(
                                    "[cyan]New priority[/cyan]",
                                    choices=["", "low", "medium", "high"],
                                    default=""
                                )
                                
                                await cli.update_task(
                                    task_id=task_id,
                                    title=title or None,
                                    description=description or None,
                                    priority=priority or None
                                )
                                tasks_cache = []  # Clear cache
                            else:
                                console.print("[red]Invalid task number[/red]")
                        except ValueError:
                            console.print("[red]Please enter a valid number[/red]")
                
                elif choice == "5":
                    # Complete task
                    if not tasks_cache:
                        tasks_cache = await cli.list_tasks()
                    
                    if tasks_cache:
                        task_num = Prompt.ask("[cyan]Enter task number to complete[/cyan]")
                        try:
                            idx = int(task_num) - 1
                            if 0 <= idx < len(tasks_cache):
                                await cli.complete_task(tasks_cache[idx].id)
                                tasks_cache = []  # Clear cache
                            else:
                                console.print("[red]Invalid task number[/red]")
                        except ValueError:
                            console.print("[red]Please enter a valid number[/red]")
                
                elif choice == "6":
                    # Delete task
                    if not tasks_cache:
                        tasks_cache = await cli.list_tasks()
                    
                    if tasks_cache:
                        task_num = Prompt.ask("[cyan]Enter task number to delete[/cyan]")
                        try:
                            idx = int(task_num) - 1
                            if 0 <= idx < len(tasks_cache):
                                if Confirm.ask(f"[red]Delete task '{tasks_cache[idx].title}'?[/red]"):
                                    await cli.delete_task(tasks_cache[idx].id)
                                    tasks_cache = []  # Clear cache
                            else:
                                console.print("[red]Invalid task number[/red]")
                        except ValueError:
                            console.print("[red]Please enter a valid number[/red]")
                
                elif choice == "7":
                    # Show statistics
                    await cli.show_statistics()
                
                elif choice == "8":
                    # Filter tasks
                    filter_completed = Prompt.ask(
                        "[cyan]Show[/cyan]",
                        choices=["all", "completed", "pending"],
                        default="all"
                    )
                    filter_priority = Prompt.ask(
                        "[cyan]Priority filter[/cyan]",
                        choices=["all", "low", "medium", "high"],
                        default="all"
                    )
                    
                    completed_filter = None if filter_completed == "all" else (filter_completed == "completed")
                    priority_filter = None if filter_priority == "all" else filter_priority
                    
                    tasks_cache = await cli.list_tasks(
                        filter_completed=completed_filter,
                        filter_priority=priority_filter
                    )
                
                elif choice == "9":
                    console.print("\n[green]👋 Goodbye![/green]")
                    break
                
                else:
                    console.print("[red]Invalid choice. Please try again.[/red]")
            
            except KeyboardInterrupt:
                console.print("\n[yellow]Operation cancelled[/yellow]")
                continue
    
    finally:
        await cli.close()


# ==================== COMMAND LINE MODE ====================

async def command_mode(args):
    """Command-line argument mode"""
    cli = TaskCLI()
    
    try:
        if args.command == "list":
            await cli.list_tasks(
                filter_completed=args.completed if hasattr(args, 'completed') else None,
                filter_priority=args.priority if hasattr(args, 'priority') else None
            )
        
        elif args.command == "add":
            await cli.create_task(
                title=args.title,
                description=args.description,
                priority=args.priority,
                tags=args.tags.split(",") if args.tags else []
            )
        
        elif args.command == "get":
            await cli.get_task(UUID(args.id))
        
        elif args.command == "update":
            await cli.update_task(
                task_id=UUID(args.id),
                title=args.title,
                description=args.description,
                priority=args.priority,
                completed=args.completed
            )
        
        elif args.command == "complete":
            await cli.complete_task(UUID(args.id))
        
        elif args.command == "delete":
            await cli.delete_task(UUID(args.id), soft_delete=not args.hard)
        
        elif args.command == "delete-all":
            await cli.delete_all_tasks(confirm=args.confirm)
        
        elif args.command == "stats":
            await cli.show_statistics()
    
    finally:
        await cli.close()


# ==================== MAIN ====================

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Task Manager CLI - Complete CRUD operations",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode
  python cli_app.py
  
  # List all tasks
  python cli_app.py list
  
  # Add a new task
  python cli_app.py add "Complete project" -d "Finish by Friday" -p high -t "work,urgent"
  
  # Get task details
  python cli_app.py get <task-id>
  
  # Complete a task
  python cli_app.py complete <task-id>
  
  # Update a task
  python cli_app.py update <task-id> -t "New title" -p low
  
  # Delete a task
  python cli_app.py delete <task-id>
  
  # Show statistics
  python cli_app.py stats
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # List command
    parser_list = subparsers.add_parser("list", help="List all tasks")
    parser_list.add_argument("--completed", type=lambda x: x.lower() == 'true', 
                            help="Filter by completion status (true/false)")
    parser_list.add_argument("--priority", choices=["low", "medium", "high"],
                            help="Filter by priority")
    
    # Add command
    parser_add = subparsers.add_parser("add", help="Add a new task")
    parser_add.add_argument("title", help="Task title")
    parser_add.add_argument("-d", "--description", help="Task description")
    parser_add.add_argument("-p", "--priority", choices=["low", "medium", "high"], 
                           default="medium", help="Task priority")
    parser_add.add_argument("-t", "--tags", help="Comma-separated tags")
    
    # Get command
    parser_get = subparsers.add_parser("get", help="Get task details")
    parser_get.add_argument("id", help="Task ID")
    
    # Update command
    parser_update = subparsers.add_parser("update", help="Update a task")
    parser_update.add_argument("id", help="Task ID")
    parser_update.add_argument("-t", "--title", help="New title")
    parser_update.add_argument("-d", "--description", help="New description")
    parser_update.add_argument("-p", "--priority", choices=["low", "medium", "high"],
                              help="New priority")
    parser_update.add_argument("-c", "--completed", type=lambda x: x.lower() == 'true',
                              help="Completion status (true/false)")
    
    # Complete command
    parser_complete = subparsers.add_parser("complete", help="Mark task as completed")
    parser_complete.add_argument("id", help="Task ID")
    
    # Delete command
    parser_delete = subparsers.add_parser("delete", help="Delete a task")
    parser_delete.add_argument("id", help="Task ID")
    parser_delete.add_argument("--hard", action="store_true", 
                              help="Permanent delete (default is soft delete)")
    
    # Delete all command
    parser_delete_all = subparsers.add_parser("delete-all", help="Delete all tasks")
    parser_delete_all.add_argument("--confirm", action="store_true",
                                   help="Confirm deletion of all tasks")
    
    # Stats command
    subparsers.add_parser("stats", help="Show task statistics")
    
    args = parser.parse_args()
    
    # Run interactive mode if no command specified
    if not args.command:
        try:
            asyncio.run(interactive_mode())
        except KeyboardInterrupt:
            console.print("\n[green]👋 Goodbye![/green]")
    else:
        # Run command mode
        asyncio.run(command_mode(args))


if __name__ == "__main__":
    main()
