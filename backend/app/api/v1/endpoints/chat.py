from typing import List, Optional
from uuid import UUID, uuid4
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlmodel import select

from app.api.deps import CurrentUser, DatabaseSession
from app.models.chat import Conversation, Message
from app.models.task import Task
from app.repositories.task_repository import TaskRepository
from app.schemas.task import TaskCreate, TaskUpdate



# Mocking MCP SDK for implementation (not needed for basic functionality)
try:
    from mcp import Server
except ImportError:
    class Server: 
        def __init__(self, name): self.name = name
        def tool(self): return lambda f: f

# Task Management AI Agent
import re
from uuid import UUID as UUIDType

class TaskAgent:
    """AI agent that manages tasks through natural language commands"""
    
    def __init__(self, name: str = "TaskAssistant", instructions: str = "You are a helpful task manager assistant."):
        self.name = name
        self.instructions = instructions
    
    async def run(self, message: str, history: list, session, user_id: str) -> str:
        """Parse user message and execute task commands"""
        msg_lower = message.lower().strip()
        
        # --- ADD/CREATE TASK ---
        if any(word in msg_lower for word in ['add', 'create', 'new task']):
            return await self._handle_add_task(message, session, user_id)
        
        # --- LIST/SHOW TASKS ---
        elif any(word in msg_lower for word in ['list', 'show', 'all tasks', 'my tasks', 'get tasks', 'what tasks']):
            return await self._handle_list_tasks(message, session, user_id)
        
        # --- COMPLETE/FINISH TASK ---
        elif any(word in msg_lower for word in ['complete', 'finish', 'done', 'mark as done']):
            return await self._handle_complete_task(message, session, user_id)
        
        # --- DELETE/REMOVE TASK ---
        elif any(word in msg_lower for word in ['delete', 'remove']):
            return await self._handle_delete_task(message, session, user_id)
        
        # --- UPDATE/EDIT TASK ---
        elif any(word in msg_lower for word in ['update', 'edit', 'change']):
            return await self._handle_update_task(message, session, user_id)
        
        # --- HELP/UNKNOWN ---
        else:
            return self._get_help_message()
    
    async def _handle_add_task(self, message: str, session, user_id: str) -> str:
        """Extract task details and create it"""
        # Remove command words
        for word in ['add', 'create', 'new', 'task', 'a']:
            message = re.sub(rf'\b{word}\b', '', message, flags=re.IGNORECASE)
        
        title = message.strip()
        
        # Extract priority
        priority = "medium"
        if re.search(r'\b(high|important|urgent)\b', title, re.IGNORECASE):
            priority = "high"
            title = re.sub(r'\b(high|important|urgent)\b', '', title, flags=re.IGNORECASE)
        elif re.search(r'\blow\b', title, re.IGNORECASE):
            priority = "low"
            title = re.sub(r'\blow\b', '', title, flags=re.IGNORECASE)
        
        # Extract tags (words starting with #)
        tags = re.findall(r'#(\w+)', title)
        title = re.sub(r'#\w+', '', title)
        
        title = title.strip()
        if not title:
            return "❌ Please specify a task title. Example: 'Add a task to buy groceries'"
        
        # Create the task
        result = await add_task(user_id, title, None, priority, None, session)
        
        if result.get("status") == "created":
            priority_emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}
            tags_str = f" #{' #'.join(tags)}" if tags else ""
            return f"✅ Created task: **{title}** {priority_emoji.get(priority, '')} ({priority} priority){tags_str}"
        else:
            return f"❌ Failed to create task: {result.get('message', 'Unknown error')}"
    
    async def _handle_list_tasks(self, message: str, session, user_id: str) -> str:
        """List tasks with optional filters"""
        msg_lower = message.lower()
        
        # Detect filters
        status_filter = None
        priority_filter = None
        
        if any(word in msg_lower for word in ['complete', 'completed', 'done', 'finished']):
            status_filter = "completed"
        elif any(word in msg_lower for word in ['incomplete', 'pending', 'active', 'not done']):
            status_filter = "incomplete"
        
        if 'high' in msg_lower:
            priority_filter = "high"
        elif 'low' in msg_lower:
            priority_filter = "low"
        elif 'medium' in msg_lower:
            priority_filter = "medium"
        
        # Get tasks
        tasks = await list_tasks(user_id, status_filter, priority_filter, session)
        
        if not tasks:
            return "📋 You have no tasks yet. Try: 'Add a task to buy groceries'"
        
        # Format response
        response = f"📋 **Your Tasks** ({len(tasks)} total):\n\n"
        priority_emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}
        
        for i, task in enumerate(tasks, 1):
            status = "✅" if task["completed"] else "⬜"
            emoji = priority_emoji.get(task["priority"], "")
            response += f"{i}. {status} **{task['title']}** {emoji}\n"
            response += f"   ID: `{task['id'][:8]}...` | Priority: {task['priority']}\n\n"
        
        return response.strip()
    
    async def _handle_complete_task(self, message: str, session, user_id: str) -> str:
        """Mark a task as complete"""
        # Extract task ID (look for UUID or number)
        task_id_match = re.search(r'([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})', message, re.IGNORECASE)
        
        if not task_id_match:
            # Try to get task by number
            number_match = re.search(r'\b(\d+)\b', message)
            if number_match:
                task_num = int(number_match.group(1))
                tasks = await list_tasks(user_id, "incomplete", None, session)
                if task_num <= len(tasks):
                    task_id = tasks[task_num - 1]["id"]
                else:
                    return f"❌ Task #{task_num} not found. Use 'list tasks' to see your tasks."
            else:
                return "❌ Please specify a task ID or number. Example: 'complete task 1'"
        else:
            task_id = task_id_match.group(1)
        
        # Complete the task
        result = await complete_task(task_id, session)
        
        if result.get("status") == "completed":
            return f"✅ Task marked as complete!"
        else:
            return f"❌ {result.get('message', 'Failed to complete task')}"
    
    async def _handle_delete_task(self, message: str, session, user_id: str) -> str:
        """Delete a task"""
        # Extract task ID
        task_id_match = re.search(r'([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})', message, re.IGNORECASE)
        
        if not task_id_match:
            number_match = re.search(r'\b(\d+)\b', message)
            if number_match:
                task_num = int(number_match.group(1))
                tasks = await list_tasks(user_id, None, None, session)
                if task_num <= len(tasks):
                    task_id = tasks[task_num - 1]["id"]
                else:
                    return f"❌ Task #{task_num} not found."
            else:
                return "❌ Please specify a task ID or number. Example: 'delete task 1'"
        else:
            task_id = task_id_match.group(1)
        
        # Delete the task
        result = await delete_task(task_id, session)
        
        if result.get("status") == "deleted":
            return f"🗑️ Task deleted successfully!"
        else:
            return f"❌ Failed to delete task"
    
    async def _handle_update_task(self, message: str, session, user_id: str) -> str:
        """Update a task"""
        return "🔄 Update functionality coming soon! For now, you can delete and recreate the task."
    
    def _get_help_message(self) -> str:
        """Return help message"""
        return """👋 **Task Manager Assistant**

I can help you manage your tasks! Try these commands:

📝 **Add tasks:**
- "Add a task to buy groceries"
- "Create a high priority task to finish project"

📋 **List tasks:**
- "Show my tasks"
- "List all high priority tasks"
- "What are my incomplete tasks?"

✅ **Complete tasks:**
- "Complete task 1"
- "Mark task 2 as done"

🗑️ **Delete tasks:**
- "Delete task 3"
- "Remove task 1"

Just tell me what you'd like to do!"""


router = APIRouter()
mcp_server = Server("todo-task-manager")

# --- MCP Tools Implementation ---

@mcp_server.tool()
async def add_task(
    user_id: str,
    title: str,
    description: Optional[str] = None,
    priority: str = "medium",
    due_date: Optional[str] = None,
    session: DatabaseSession = None
) -> dict:
    """Create a new task."""
    repo = TaskRepository(session)
    task_data = TaskCreate(
        title=title,
        description=description,
        priority=priority,
        due_date=datetime.fromisoformat(due_date.replace("Z", "+00:00")) if due_date else None
    )
    task = await repo.create(UUID(user_id), task_data)
    return {"id": str(task.id), "title": task.title, "status": "created"}

@mcp_server.tool()
async def list_tasks(
    user_id: str,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    session: DatabaseSession = None
) -> List[dict]:
    """List tasks with optional filters."""
    repo = TaskRepository(session)
    tasks = await repo.get_by_user(UUID(user_id))
    
    filtered = tasks
    if status == "completed":
        filtered = [t for t in filtered if t.completed]
    elif status == "incomplete":
        filtered = [t for t in filtered if not t.completed]
    
    if priority:
        filtered = [t for t in filtered if t.priority == priority]
        
    return [{"id": str(t.id), "title": t.title, "completed": t.completed, "priority": t.priority} for t in filtered]

@mcp_server.tool()
async def update_task(
    id: str,
    title: Optional[str] = None,
    description: Optional[str] = None,
    priority: Optional[str] = None,
    due_date: Optional[str] = None,
    session: DatabaseSession = None
) -> dict:
    """Update an existing task."""
    repo = TaskRepository(session)
    task_update = TaskUpdate(
        title=title,
        description=description,
        priority=priority,
        due_date=datetime.fromisoformat(due_date.replace("Z", "+00:00")) if due_date else None
    )
    task = await repo.update(UUID(id), task_update)
    if not task:
        return {"status": "error", "message": "Task not found"}
    return {"id": str(task.id), "status": "updated"}

@mcp_server.tool()
async def delete_task(id: str, session: DatabaseSession = None) -> dict:
    """Delete a task."""
    repo = TaskRepository(session)
    success = await repo.delete(UUID(id))
    return {"status": "deleted" if success else "not_found"}

@mcp_server.tool()
async def complete_task(id: str, session: DatabaseSession = None) -> dict:
    """Mark a task as completed."""
    repo = TaskRepository(session)
    task = await repo.update(UUID(id), TaskUpdate(completed=True))
    if not task:
        return {"status": "error", "message": "Task not found"}
    return {"id": str(task.id), "status": "completed"}

# --- Chat API Endpoint ---

class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[UUID] = None

class ChatResponse(BaseModel):
    reply: str
    conversation_id: UUID

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(
    request: ChatRequest,
    current_user: CurrentUser,
    session: DatabaseSession
) -> ChatResponse:
    # 1. Get or Create Conversation
    if request.conversation_id:
        conversation = await session.get(Conversation, request.conversation_id)
        if not conversation or conversation.user_id != current_user:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        conversation = Conversation(user_id=current_user)
        session.add(conversation)
        await session.commit()
        await session.refresh(conversation)

    # 2. Fetch History (Persistent)
    history_result = await session.execute(
        select(Message).where(Message.conversation_id == conversation.id).order_by(Message.created_at)
    )
    history = history_result.scalars().all()
    
    agent_history = [{"role": m.role, "content": m.content} for m in history]

    # 3. Store User Message
    user_msg = Message(conversation_id=conversation.id, role="user", content=request.message)
    session.add(user_msg)
    
    # 4. Run Agent (Stateless)
    agent = TaskAgent(
        name="TodoAssistant", 
        instructions="You are a helpful task manager assistant. Help users manage their tasks through natural language commands."
    )
    ai_reply = await agent.run(request.message, history=agent_history, session=session, user_id=str(current_user))

    # 5. Store Assistant Message
    assistant_msg = Message(conversation_id=conversation.id, role="assistant", content=ai_reply)
    session.add(assistant_msg)
    
    await session.commit()

    return ChatResponse(reply=ai_reply, conversation_id=conversation.id)
