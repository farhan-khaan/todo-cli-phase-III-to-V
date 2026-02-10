#!/usr/bin/env python3
import sys
import os
import asyncio
import httpx
from jose import jwt
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

API_URL = "http://localhost:8000/api/v1"
AUTH_SECRET = os.getenv("AUTH_SECRET", "S1gihSshcb8nFQvCxGflH7MOibR7es94")
AUTH_ALGORITHM = os.getenv("AUTH_ALGORITHM", "HS256")
USER_ID = "123e4567-e89b-12d3-a456-426614174000"

def generate_token() -> str:
    # Use timezone-aware objects to avoid deprecation warnings
    expire = datetime.now(timezone.utc) + timedelta(days=365)
    to_encode = {"sub": USER_ID, "exp": expire}
    return jwt.encode(to_encode, AUTH_SECRET, algorithm=AUTH_ALGORITHM)

async def get_tasks(client):
    try:
        response = await client.get("/tasks")
        return response.json() if response.status_code == 200 else []
    except:
        return None

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header():
    print("=" * 70)
    print("   🚀 TASK MANAGER CLI - Interactive Mode")
    print("=" * 70)

def print_help():
    print("\n   [ Commands ]")
    print("   - add <title>       | Example: add 'Finish Hackathon'")
    print("   - done <number>     | Example: done 1")
    print("   - delete <number>   | Example: delete 2")
    print("   - refresh           | Manually refresh the list")
    print("   - exit              | Close the manager")
    print("-" * 70)

async def main_loop():
    token = generate_token()
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    async with httpx.AsyncClient(base_url=API_URL, headers=headers, timeout=10.0) as client:
        while True:
            tasks = await get_tasks(client)
            clear_screen()
            print_header()
            
            if tasks is None:
                print("\n   ❌ Error: Could not connect to backend.")
                print("      Make sure 'uvicorn app.main:app' is running.")
            elif not tasks:
                print("\n   📋 Your task list is empty.")
            else:
                print(f"\n   {'#':<3} | {'Status':<10} | {'Title'}")
                print("   " + "-" * 60)
                for idx, task in enumerate(tasks, 1):
                    status = "✅ Done" if task['completed'] else "⏹️ Todo"
                    print(f"   {idx:<3} | {status:<10} | {task['title']}")
            
            print_help()
            
            try:
                # Use a small wait to allow seeing the output if requested by user
                cmd_input = await asyncio.to_thread(input, "\n   Action > ")
                if not cmd_input.strip(): continue
                
                parts = cmd_input.split(None, 1)
                action = parts[0].lower()
                arg = parts[1] if len(parts) > 1 else None

                if action == 'exit':
                    break
                elif action == 'refresh':
                    continue
                elif action == 'add' and arg:
                    print(f"   Adding '{arg}'...")
                    await client.post("/tasks", json={"title": arg})
                elif action == 'done' and arg:
                    try:
                        idx = int(arg) - 1
                        task_id = tasks[idx]['id']
                        await client.patch(f"/tasks/{task_id}", json={"completed": True})
                    except (ValueError, IndexError):
                        print("   ❌ Invalid task number.")
                        await asyncio.sleep(1)
                elif action == 'delete' and arg:
                    try:
                        idx = int(arg) - 1
                        task_id = tasks[idx]['id']
                        await client.delete(f"/tasks/{task_id}")
                    except (ValueError, IndexError):
                        print("   ❌ Invalid task number.")
                        await asyncio.sleep(1)
                else:
                    print(f"   ❓ Unknown command: {action}")
                    await asyncio.sleep(1)

            except EOFError:
                break
            except Exception as e:
                print(f"   ❌ Error: {e}")
                await asyncio.sleep(2)

if __name__ == "__main__":
    try:
        asyncio.run(main_loop())
    except KeyboardInterrupt:
        print("\n   👋 Goodbye!")
