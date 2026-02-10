"""Tests for chatbot features - /api/chat endpoint"""

import pytest
from uuid import uuid4, UUID
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch

from app.core.security import create_access_token
from app.models.chat import Conversation, Message
from app.models.task import Task


class TestChatEndpoint:
    """Tests for /api/chat endpoint - basic functionality"""
    
    def test_chat_creates_new_conversation(self, client: TestClient):
        """Test that first chat message creates a new conversation"""
        user_id = "123e4567-e89b-12d3-a456-426614174000"
        token = create_access_token(user_id)
        
        with patch('app.api.v1.endpoints.chat.Agent') as MockAgent:
            mock_agent = MockAgent.return_value
            mock_agent.run = AsyncMock(return_value="I can help you with tasks!")
            
            response = client.post(
                "/api/v1/chat/chat",
                json={"message": "Hello"},
                headers={"Authorization": f"Bearer {token}"}
            )
        
        assert response.status_code == 200
        data = response.json()
        assert "reply" in data
        assert "conversation_id" in data
        assert data["reply"] == "I can help you with tasks!"
    
    def test_chat_uses_existing_conversation(self, client: TestClient):
        """Test that subsequent messages use existing conversation"""
        user_id = "123e4567-e89b-12d3-a456-426614174000"
        token = create_access_token(user_id)
        
        with patch('app.api.v1.endpoints.chat.Agent') as MockAgent:
            mock_agent = MockAgent.return_value
            mock_agent.run = AsyncMock(return_value="First response")
            
            # First message - creates conversation
            response1 = client.post(
                "/api/v1/chat/chat",
                json={"message": "Hello"},
                headers={"Authorization": f"Bearer {token}"}
            )
            conversation_id = response1.json()["conversation_id"]
            
            # Second message - uses same conversation
            mock_agent.run = AsyncMock(return_value="Second response")
            response2 = client.post(
                "/api/v1/chat/chat",
                json={"message": "How are you?", "conversation_id": conversation_id},
                headers={"Authorization": f"Bearer {token}"}
            )
        
        assert response2.status_code == 200
        data = response2.json()
        assert data["conversation_id"] == conversation_id
        assert data["reply"] == "Second response"
    
    def test_chat_response_structure(self, client: TestClient):
        """Test that chat response has correct structure"""
        user_id = "123e4567-e89b-12d3-a456-426614174000"
        token = create_access_token(user_id)
        
        with patch('app.api.v1.endpoints.chat.Agent') as MockAgent:
            mock_agent = MockAgent.return_value
            mock_agent.run = AsyncMock(return_value="Test response")
            
            response = client.post(
                "/api/v1/chat/chat",
                json={"message": "Test"},
                headers={"Authorization": f"Bearer {token}"}
            )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data["reply"], str)
        assert isinstance(data["conversation_id"], str)
        # Verify conversation_id is valid UUID
        UUID(data["conversation_id"])
    
    def test_chat_conversation_not_found(self, client: TestClient):
        """Test that invalid conversation_id returns 404"""
        user_id = "123e4567-e89b-12d3-a456-426614174000"
        token = create_access_token(user_id)
        fake_conversation_id = str(uuid4())
        
        response = client.post(
            "/api/v1/chat/chat",
            json={"message": "Hello", "conversation_id": fake_conversation_id},
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 404
        assert "Conversation not found" in response.json()["detail"]


class TestMCPTools:
    """Tests for MCP tools - CRUD operations"""
    
    @pytest.mark.asyncio
    async def test_add_task_creates_task(self, test_session):
        """Test that add_task MCP tool creates a task"""
        from app.api.v1.endpoints.chat import add_task
        
        user_id = "123e4567-e89b-12d3-a456-426614174000"
        result = await add_task(
            user_id=user_id,
            title="Test Task",
            description="Test Description",
            priority="high",
            session=test_session
        )
        
        assert result["status"] == "created"
        assert result["title"] == "Test Task"
        assert "id" in result
    
    @pytest.mark.asyncio
    async def test_list_tasks_returns_all_tasks(self, test_session):
        """Test that list_tasks returns all user tasks"""
        from app.api.v1.endpoints.chat import add_task, list_tasks
        
        user_id = "123e4567-e89b-12d3-a456-426614174000"
        
        # Create two tasks
        await add_task(user_id=user_id, title="Task 1", session=test_session)
        await add_task(user_id=user_id, title="Task 2", session=test_session)
        
        # List all tasks
        result = await list_tasks(user_id=user_id, session=test_session)
        
        assert len(result) == 2
        # Tasks may be in any order, check both are present
        titles = [task["title"] for task in result]
        assert "Task 1" in titles
        assert "Task 2" in titles
    
    @pytest.mark.asyncio
    async def test_list_tasks_filters_by_status(self, test_session):
        """Test that list_tasks filters by completion status"""
        from app.api.v1.endpoints.chat import add_task, complete_task, list_tasks
        
        user_id = "123e4567-e89b-12d3-a456-426614174000"
        
        # Create tasks
        task1 = await add_task(user_id=user_id, title="Task 1", session=test_session)
        await add_task(user_id=user_id, title="Task 2", session=test_session)
        
        # Complete one task
        await complete_task(id=task1["id"], session=test_session)
        
        # List completed tasks
        completed = await list_tasks(user_id=user_id, status="completed", session=test_session)
        assert len(completed) == 1
        assert completed[0]["completed"] is True
        
        # List incomplete tasks
        incomplete = await list_tasks(user_id=user_id, status="incomplete", session=test_session)
        assert len(incomplete) == 1
        assert incomplete[0]["completed"] is False
    
    @pytest.mark.asyncio
    async def test_list_tasks_filters_by_priority(self, test_session):
        """Test that list_tasks filters by priority"""
        from app.api.v1.endpoints.chat import add_task, list_tasks
        
        user_id = "123e4567-e89b-12d3-a456-426614174000"
        
        # Create tasks with different priorities
        await add_task(user_id=user_id, title="High Priority", priority="high", session=test_session)
        await add_task(user_id=user_id, title="Low Priority", priority="low", session=test_session)
        
        # List high priority tasks
        high_tasks = await list_tasks(user_id=user_id, priority="high", session=test_session)
        assert len(high_tasks) == 1
        assert high_tasks[0]["priority"] == "high"
    
    @pytest.mark.asyncio
    async def test_update_task_modifies_fields(self, test_session):
        """Test that update_task modifies task fields"""
        from app.api.v1.endpoints.chat import add_task, update_task
        
        user_id = "123e4567-e89b-12d3-a456-426614174000"
        
        # Create task
        task = await add_task(user_id=user_id, title="Original Title", session=test_session)
        
        # Update task
        result = await update_task(
            id=task["id"],
            title="Updated Title",
            priority="high",
            session=test_session
        )
        
        assert result["status"] == "updated"
        assert result["id"] == task["id"]
    
    @pytest.mark.asyncio
    async def test_update_task_nonexistent_returns_error(self, test_session):
        """Test that update_task returns error for non-existent task"""
        from app.api.v1.endpoints.chat import update_task
        
        fake_id = str(uuid4())
        result = await update_task(id=fake_id, title="Updated", session=test_session)
        
        assert result["status"] == "error"
        assert "not found" in result["message"].lower()
    
    @pytest.mark.asyncio
    async def test_delete_task_removes_task(self, test_session):
        """Test that delete_task removes a task"""
        from app.api.v1.endpoints.chat import add_task, delete_task, list_tasks
        
        user_id = "123e4567-e89b-12d3-a456-426614174000"
        
        # Create task
        task = await add_task(user_id=user_id, title="To Delete", session=test_session)
        
        # Delete task
        result = await delete_task(id=task["id"], session=test_session)
        assert result["status"] == "deleted"
        
        # Verify task is deleted
        tasks = await list_tasks(user_id=user_id, session=test_session)
        assert len(tasks) == 0
    
    @pytest.mark.asyncio
    async def test_delete_task_nonexistent_returns_not_found(self, test_session):
        """Test that delete_task returns not_found for non-existent task"""
        from app.api.v1.endpoints.chat import delete_task
        
        fake_id = str(uuid4())
        result = await delete_task(id=fake_id, session=test_session)
        
        assert result["status"] == "not_found"
    
    @pytest.mark.asyncio
    async def test_complete_task_marks_completed(self, test_session):
        """Test that complete_task marks task as completed"""
        from app.api.v1.endpoints.chat import add_task, complete_task, list_tasks
        
        user_id = "123e4567-e89b-12d3-a456-426614174000"
        
        # Create task
        task = await add_task(user_id=user_id, title="To Complete", session=test_session)
        
        # Complete task
        result = await complete_task(id=task["id"], session=test_session)
        assert result["status"] == "completed"
        
        # Verify task is completed
        tasks = await list_tasks(user_id=user_id, session=test_session)
        assert tasks[0]["completed"] is True
    
    @pytest.mark.asyncio
    async def test_complete_task_nonexistent_returns_error(self, test_session):
        """Test that complete_task returns error for non-existent task"""
        from app.api.v1.endpoints.chat import complete_task
        
        fake_id = str(uuid4())
        result = await complete_task(id=fake_id, session=test_session)
        
        assert result["status"] == "error"
        assert "not found" in result["message"].lower()


class TestConversationPersistence:
    """Tests for conversation state persistence in database"""
    
    @pytest.mark.asyncio
    async def test_conversation_saved_to_db(self, client: TestClient, test_session):
        """Test that conversation is saved to database"""
        from sqlmodel import select
        
        user_id = "123e4567-e89b-12d3-a456-426614174000"
        token = create_access_token(user_id)
        
        with patch('app.api.v1.endpoints.chat.Agent') as MockAgent:
            mock_agent = MockAgent.return_value
            mock_agent.run = AsyncMock(return_value="Response")
            
            response = client.post(
                "/api/v1/chat/chat",
                json={"message": "Hello"},
                headers={"Authorization": f"Bearer {token}"}
            )
        
        conversation_id = response.json()["conversation_id"]
        
        # Verify conversation in DB
        result = await test_session.execute(
            select(Conversation).where(Conversation.id == UUID(conversation_id))
        )
        conversation = result.scalar_one_or_none()
        
        assert conversation is not None
        assert conversation.user_id == user_id
    
    @pytest.mark.asyncio
    async def test_messages_saved_to_db(self, client: TestClient, test_session):
        """Test that both user and assistant messages are saved to database"""
        from sqlmodel import select
        
        user_id = "123e4567-e89b-12d3-a456-426614174000"
        token = create_access_token(user_id)
        
        with patch('app.api.v1.endpoints.chat.Agent') as MockAgent:
            mock_agent = MockAgent.return_value
            mock_agent.run = AsyncMock(return_value="AI Response")
            
            response = client.post(
                "/api/v1/chat/chat",
                json={"message": "User message"},
                headers={"Authorization": f"Bearer {token}"}
            )
        
        conversation_id = response.json()["conversation_id"]
        
        # Verify messages in DB
        result = await test_session.execute(
            select(Message).where(Message.conversation_id == UUID(conversation_id))
        )
        messages = result.scalars().all()
        
        assert len(messages) == 2
        assert messages[0].role == "user"
        assert messages[0].content == "User message"
        assert messages[1].role == "assistant"
        assert messages[1].content == "AI Response"
    
    @pytest.mark.asyncio
    async def test_message_history_retrieved_in_order(self, client: TestClient, test_session):
        """Test that message history is retrieved in chronological order"""
        from sqlmodel import select
        
        user_id = "123e4567-e89b-12d3-a456-426614174000"
        token = create_access_token(user_id)
        
        with patch('app.api.v1.endpoints.chat.Agent') as MockAgent:
            mock_agent = MockAgent.return_value
            
            # First message
            mock_agent.run = AsyncMock(return_value="Response 1")
            response1 = client.post(
                "/api/v1/chat/chat",
                json={"message": "Message 1"},
                headers={"Authorization": f"Bearer {token}"}
            )
            conversation_id = response1.json()["conversation_id"]
            
            # Second message
            mock_agent.run = AsyncMock(return_value="Response 2")
            client.post(
                "/api/v1/chat/chat",
                json={"message": "Message 2", "conversation_id": conversation_id},
                headers={"Authorization": f"Bearer {token}"}
            )
        
        # Verify message order
        result = await test_session.execute(
            select(Message)
            .where(Message.conversation_id == UUID(conversation_id))
            .order_by(Message.created_at)
        )
        messages = result.scalars().all()
        
        assert len(messages) == 4  # 2 user + 2 assistant
        assert messages[0].content == "Message 1"
        assert messages[1].content == "Response 1"
        assert messages[2].content == "Message 2"
        assert messages[3].content == "Response 2"
    
    @pytest.mark.asyncio
    async def test_conversation_belongs_to_user(self, client: TestClient, test_session):
        """Test that conversation is associated with correct user"""
        from sqlmodel import select
        
        user_id = "123e4567-e89b-12d3-a456-426614174000"
        token = create_access_token(user_id)
        
        with patch('app.api.v1.endpoints.chat.Agent') as MockAgent:
            mock_agent = MockAgent.return_value
            mock_agent.run = AsyncMock(return_value="Response")
            
            response = client.post(
                "/api/v1/chat/chat",
                json={"message": "Hello"},
                headers={"Authorization": f"Bearer {token}"}
            )
        
        conversation_id = response.json()["conversation_id"]
        
        # Verify user ownership
        result = await test_session.execute(
            select(Conversation).where(Conversation.id == UUID(conversation_id))
        )
        conversation = result.scalar_one()
        
        assert conversation.user_id == user_id
    
    @pytest.mark.asyncio
    async def test_multiple_conversations_per_user(self, client: TestClient, test_session):
        """Test that a user can have multiple conversations"""
        from sqlmodel import select
        
        user_id = "123e4567-e89b-12d3-a456-426614174000"
        token = create_access_token(user_id)
        
        with patch('app.api.v1.endpoints.chat.Agent') as MockAgent:
            mock_agent = MockAgent.return_value
            mock_agent.run = AsyncMock(return_value="Response")
            
            # Create first conversation
            response1 = client.post(
                "/api/v1/chat/chat",
                json={"message": "Hello 1"},
                headers={"Authorization": f"Bearer {token}"}
            )
            
            # Create second conversation (no conversation_id)
            response2 = client.post(
                "/api/v1/chat/chat",
                json={"message": "Hello 2"},
                headers={"Authorization": f"Bearer {token}"}
            )
        
        conv_id_1 = response1.json()["conversation_id"]
        conv_id_2 = response2.json()["conversation_id"]
        
        # Verify different conversations
        assert conv_id_1 != conv_id_2
        
        # Verify both in DB
        result = await test_session.execute(
            select(Conversation).where(Conversation.user_id == user_id)
        )
        conversations = result.scalars().all()
        assert len(conversations) == 2


class TestChatAuth:
    """Tests for authentication and authorization on chat endpoint"""
    
    def test_chat_requires_authentication(self, client: TestClient):
        """Test that missing auth header returns 401 or 403"""
        response = client.post(
            "/api/v1/chat/chat",
            json={"message": "Hello"}
        )
        
        # FastAPI HTTPBearer may return 401 or 403 when no credentials provided
        assert response.status_code in [401, 403]
    
    def test_chat_rejects_invalid_token(self, client: TestClient):
        """Test that invalid token returns 401"""
        response = client.post(
            "/api/v1/chat/chat",
            json={"message": "Hello"},
            headers={"Authorization": "Bearer invalid.token.here"}
        )
        
        assert response.status_code == 401
    
    def test_chat_accepts_valid_token(self, client: TestClient):
        """Test that valid token allows access"""
        user_id = "123e4567-e89b-12d3-a456-426614174000"
        token = create_access_token(user_id)
        
        with patch('app.api.v1.endpoints.chat.Agent') as MockAgent:
            mock_agent = MockAgent.return_value
            mock_agent.run = AsyncMock(return_value="Response")
            
            response = client.post(
                "/api/v1/chat/chat",
                json={"message": "Hello"},
                headers={"Authorization": f"Bearer {token}"}
            )
        
        assert response.status_code == 200
    
    def test_chat_user_cannot_access_other_conversation(self, client: TestClient):
        """Test that user cannot access another user's conversation"""
        user1_id = "123e4567-e89b-12d3-a456-426614174000"
        user2_id = "223e4567-e89b-12d3-a456-426614174000"
        
        token1 = create_access_token(user1_id)
        token2 = create_access_token(user2_id)
        
        with patch('app.api.v1.endpoints.chat.Agent') as MockAgent:
            mock_agent = MockAgent.return_value
            mock_agent.run = AsyncMock(return_value="Response")
            
            # User 1 creates conversation
            response1 = client.post(
                "/api/v1/chat/chat",
                json={"message": "Hello"},
                headers={"Authorization": f"Bearer {token1}"}
            )
            conversation_id = response1.json()["conversation_id"]
            
            # User 2 tries to access User 1's conversation
            response2 = client.post(
                "/api/v1/chat/chat",
                json={"message": "Hijack attempt", "conversation_id": conversation_id},
                headers={"Authorization": f"Bearer {token2}"}
            )
        
        assert response2.status_code == 404
        assert "Conversation not found" in response2.json()["detail"]
