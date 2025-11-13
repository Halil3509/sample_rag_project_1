"""Tests for the conversation memory module."""
import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime


@pytest.mark.unit
class TestConversationMemory:
    """Test cases for ConversationMemory class."""
    
    @patch('backend.rag.memory.create_engine')
    def test_memory_initialization(self, mock_create_engine):
        """Test memory module initializes correctly."""
        from backend.rag.memory import ConversationMemory
        
        mock_engine = Mock()
        mock_create_engine.return_value = mock_engine
        
        memory = ConversationMemory()
        
        assert memory is not None
        assert hasattr(memory, 'engine')
    
    @patch('backend.rag.memory.create_engine')
    def test_generate_conversation_id(self, mock_create_engine):
        """Test conversation ID generation."""
        from backend.rag.memory import ConversationMemory
        
        memory = ConversationMemory()
        conv_id = memory.generate_conversation_id()
        
        assert isinstance(conv_id, str)
        assert len(conv_id) > 0
    
    @patch('backend.rag.memory.create_engine')
    def test_add_message(self, mock_create_engine):
        """Test adding messages to conversation."""
        from backend.rag.memory import ConversationMemory
        
        mock_engine = Mock()
        mock_connection = Mock()
        mock_engine.connect.return_value.__enter__ = Mock(return_value=mock_connection)
        mock_engine.connect.return_value.__exit__ = Mock(return_value=False)
        mock_create_engine.return_value = mock_engine
        
        memory = ConversationMemory()
        
        # Should not raise an exception
        memory.add_message("conv123", "user", "Hello")
        memory.add_message("conv123", "assistant", "Hi there!")
    
    @patch('backend.rag.memory.create_engine')
    def test_get_conversation_history(self, mock_create_engine):
        """Test retrieving conversation history."""
        from backend.rag.memory import ConversationMemory
        
        mock_engine = Mock()
        mock_connection = Mock()
        mock_result = Mock()
        
        # Mock the query result
        mock_result.fetchall = Mock(return_value=[
            ("user", "Hello", datetime.now()),
            ("assistant", "Hi there!", datetime.now())
        ])
        mock_connection.execute = Mock(return_value=mock_result)
        
        mock_engine.connect.return_value.__enter__ = Mock(return_value=mock_connection)
        mock_engine.connect.return_value.__exit__ = Mock(return_value=False)
        mock_create_engine.return_value = mock_engine
        
        memory = ConversationMemory()
        history = memory.get_conversation_history("conv123")
        
        assert isinstance(history, list)
    
    @patch('backend.rag.memory.create_engine')
    def test_get_conversation_context(self, mock_create_engine):
        """Test getting formatted conversation context."""
        from backend.rag.memory import ConversationMemory
        
        mock_engine = Mock()
        mock_connection = Mock()
        mock_result = Mock()
        
        mock_result.fetchall = Mock(return_value=[
            ("user", "What is AI?", datetime.now()),
            ("assistant", "AI is artificial intelligence", datetime.now())
        ])
        mock_connection.execute = Mock(return_value=mock_result)
        
        mock_engine.connect.return_value.__enter__ = Mock(return_value=mock_connection)
        mock_engine.connect.return_value.__exit__ = Mock(return_value=False)
        mock_create_engine.return_value = mock_engine
        
        memory = ConversationMemory()
        context = memory.get_conversation_context("conv123")
        
        assert isinstance(context, str)
    
    @patch('backend.rag.memory.create_engine')
    def test_get_total_conversations(self, mock_create_engine):
        """Test getting total conversation count."""
        from backend.rag.memory import ConversationMemory
        
        mock_engine = Mock()
        mock_connection = Mock()
        mock_result = Mock()
        mock_result.scalar = Mock(return_value=42)
        mock_connection.execute = Mock(return_value=mock_result)
        
        mock_engine.connect.return_value.__enter__ = Mock(return_value=mock_connection)
        mock_engine.connect.return_value.__exit__ = Mock(return_value=False)
        mock_create_engine.return_value = mock_engine
        
        memory = ConversationMemory()
        total = memory.get_total_conversations()
        
        assert isinstance(total, int)
        assert total >= 0


@pytest.mark.integration
@pytest.mark.requires_postgres
class TestConversationMemoryIntegration:
    """Integration tests for ConversationMemory with real database."""
    
    @pytest.mark.skip(reason="Requires running PostgreSQL instance")
    def test_memory_with_real_database(self):
        """Test memory operations with actual PostgreSQL connection."""
        from backend.rag.memory import ConversationMemory
        
        memory = ConversationMemory()
        conv_id = memory.generate_conversation_id()
        
        # Add messages
        memory.add_message(conv_id, "user", "Test message")
        memory.add_message(conv_id, "assistant", "Test response")
        
        # Retrieve history
        history = memory.get_conversation_history(conv_id)
        
        assert len(history) >= 2

