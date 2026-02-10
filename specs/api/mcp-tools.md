# MCP Tools Specification: Task Management

This document defines the Model Context Protocol (MCP) tools exposed by the Todo App backend to allow AI agents to manage user tasks.

## Tools Overview

| Tool Name | Purpose |
|-----------|---------|
| `add_task` | Create a new task with title, due date, and priority. |
| `list_tasks` | Retrieve tasks with optional filtering by status or priority. |
| `update_task` | Modify an existing task's properties. |
| `delete_task` | Permanently remove a task. |
| `complete_task` | Mark a specific task as completed. |

---

## 1. `add_task`

**Purpose**: Allows the agent to create a new task on behalf of the user.

**Parameters**:
- `title` (string, required): The name of the task.
- `description` (string, optional): Detailed notes about the task.
- `priority` (string, optional): One of "low", "medium", "high". Defaults to "medium".
- `due_date` (string, optional): ISO 8601 formatted date/time string (e.g., "2026-01-02T15:00:00Z").

**Example Input**:
```json
{
  "title": "Buy groceries",
  "priority": "high",
  "due_date": "2026-01-02T10:00:00Z"
}
```

**Example Output**:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Buy groceries",
  "status": "created"
}
```

---

## 2. `list_tasks`

**Purpose**: Retrieves a list of the user's tasks, optionally filtered.

**Parameters**:
- `status` (string, optional): Filter by completion status ("completed" or "incomplete").
- `priority` (string, optional): Filter by priority level.
- `limit` (number, optional): Maximum number of tasks to return (default: 20).

**Example Input**:
```json
{
  "status": "incomplete",
  "limit": 5
}
```

**Example Output**:
```json
[
  {
    "id": "...",
    "title": "Finish report",
    "completed": false,
    "priority": "high"
  }
]
```

---

## 3. `update_task`

**Purpose**: Updates one or more fields of an existing task.

**Parameters**:
- `id` (string, required): The unique UUID of the task to update.
- `title` (string, optional): New title.
- `description` (string, optional): New description.
- `priority` (string, optional): New priority.
- `due_date` (string, optional): New due date.

**Example Input**:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "priority": "low"
}
```

**Example Output**:
```json
{
  "id": "...",
  "status": "updated"
}
```

---

## 4. `delete_task`

**Purpose**: Permanently deletes a task from the user's list.

**Parameters**:
- `id` (string, required): The unique UUID of the task to delete.

**Example Input**:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Example Output**:
```json
{
  "status": "deleted"
}
```

---

## 5. `complete_task`

**Purpose**: A convenience tool to mark a task as completed.

**Parameters**:
- `id` (string, required): The unique UUID of the task to complete.

**Example Input**:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Example Output**:
```json
{
  "status": "completed"
}
```
