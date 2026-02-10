#!/usr/bin/env python3
import sys
import os
import argparse
import asyncio
from typing import Optional, List
from datetime import datetime, timedelta

try:
    import httpx
    from jose import jwt
    from dotenv import load_dotenv
except ImportError as e:
    print(f"Error: Missing dependencies. {e}")
    print("Please run: pip install -r requirements.txt")
    sys.exit(1)

# Load environment variables
load_dotenv()

API_URL = "http://localhost:8000/api/v1"
AUTH_SECRET = os.getenv("AUTH_SECRET", "S1gihSshcb8nFQvCxGflH7MOibR7es94")
AUTH_ALGORITHM = os.getenv("AUTH_ALGORITHM", "HS256")
USER_ID = "123e4567-e89b-12d3-a456-426614174000"  # Test User ID

def generate_token() -> str:
    """Generate a valid JWT token for the CLI user"""
    expire = datetime.utcnow() + timedelta(days=365)
    to_encode = {
        "sub": USER_ID,
        "exp": expire
    }
    return jwt.encode(to_encode, AUTH_SECRET, algorithm=AUTH_ALGORITHM)

async def get_client(token: str):
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    return httpx.AsyncClient(base_url=API_URL, headers=headers, timeout=10.0)

async def list_tasks(args):
    token = generate_token()
    async with await get_client(token) as client:
        try:
            response = await client.get("/tasks")
            if response.status_code == 200:
                tasks = response.json()
                if not tasks:
                    print("No tasks found.")
                    return

                print(f"{'ID':<38} | {'Status':<10} | {'Priority':<8} | {'Title'}")
                print("-" * 80)
                for task in tasks:
                    status = "✅ Done" if task['completed'] else "⏹️ Todo"
                    print(f"{task['id']:<38} | {status:<10} | {task['priority']:<8} | {task['title']}")
            else:
                print(f"Error: {response.status_code} - {response.text}")
        except httpx.ConnectError:
            print("Error: Could not connect to backend. Is the server running?")

async def add_task(args):
    token = generate_token()
    async with await get_client(token) as client:
        payload = {
            "title": args.title,
            "description": args.description,
            "priority": args.priority,
            "tags": args.tags.split(",") if args.tags else []
        }
        try:
            response = await client.post("/tasks", json=payload)
            if response.status_code in (200, 201):
                task = response.json()
                print(f"✅ Task created: {task['id']}")
                print(f"Title: {task['title']}")
            else:
                print(f"Error: {response.status_code} - {response.text}")
        except httpx.ConnectError:
            print("Error: Could not connect to backend.")

async def complete_task(args):
    token = generate_token()
    async with await get_client(token) as client:
        payload = {"completed": True}
        try:
            response = await client.patch(f"/tasks/{args.id}", json=payload)
            if response.status_code == 200:
                print(f"✅ Task marked as completed: {args.id}")
            else:
                print(f"Error: {response.status_code} - {response.text}")
        except httpx.ConnectError:
            print("Error: Could not connect to backend.")

async def delete_task(args):
    token = generate_token()
    async with await get_client(token) as client:
        try:
            response = await client.delete(f"/tasks/{args.id}")
            if response.status_code == 204:
                print(f"🗑️ Task deleted: {args.id}")
            else:
                print(f"Error: {response.status_code} - {response.text}")
        except httpx.ConnectError:
            print("Error: Could not connect to backend.")

def main():
    parser = argparse.ArgumentParser(description="Task CLI Tool")
    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # List
    subparsers.add_parser("list", help="List all tasks")

    # Add
    parser_add = subparsers.add_parser("add", help="Add a new task")
    parser_add.add_argument("title", help="Task title")
    parser_add.add_argument("--description", "-d", help="Task description")
    parser_add.add_argument("--priority", "-p", choices=["low", "medium", "high"], default="medium")
    parser_add.add_argument("--tags", "-t", help="Comma separated tags")

    # Complete
    parser_complete = subparsers.add_parser("complete", help="Mark task as complete")
    parser_complete.add_argument("id", help="Task ID")

    # Delete
    parser_delete = subparsers.add_parser("delete", help="Delete a task")
    parser_delete.add_argument("id", help="Task ID")

    args = parser.parse_args()

    if args.command == "list":
        asyncio.run(list_tasks(args))
    elif args.command == "add":
        asyncio.run(add_task(args))
    elif args.command == "complete":
        asyncio.run(complete_task(args))
    elif args.command == "delete":
        asyncio.run(delete_task(args))
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
