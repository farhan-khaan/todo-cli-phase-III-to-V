"""create conversation and message tables

Revision ID: 0002
Revises: 0001
Create Date: 2025-02-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
import sqlmodel
from sqlalchemy.dialects.postgresql import UUID


# revision identifiers, used by Alembic.
revision = '0002'
down_revision = '0001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create conversation and message tables with indexes"""
    
    # Create conversation table
    op.create_table(
        'conversation',
        sa.Column('id', UUID(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for conversation table
    op.create_index('idx_conversation_user_id', 'conversation', ['user_id'])
    op.create_index('idx_conversation_created_at', 'conversation', [sa.text('created_at DESC')])
    
    # Create message table
    op.create_table(
        'message',
        sa.Column('id', UUID(), nullable=False),
        sa.Column('conversation_id', UUID(), nullable=False),
        sa.Column('role', sa.String(length=50), nullable=False),
        sa.Column('content', sa.String(length=5000), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversation.id'], ondelete='CASCADE')
    )
    
    # Create indexes for message table
    op.create_index('idx_message_conversation_id', 'message', ['conversation_id'])
    op.create_index('idx_message_created_at', 'message', [sa.text('created_at DESC')])
    op.create_index('idx_message_role', 'message', ['role'])


def downgrade() -> None:
    """Drop message and conversation tables and indexes"""
    
    # Drop message table indexes first
    op.drop_index('idx_message_role', 'message')
    op.drop_index('idx_message_created_at', 'message')
    op.drop_index('idx_message_conversation_id', 'message')
    
    # Drop message table
    op.drop_table('message')
    
    # Drop conversation table indexes
    op.drop_index('idx_conversation_created_at', 'conversation')
    op.drop_index('idx_conversation_user_id', 'conversation')
    
    # Drop conversation table
    op.drop_table('conversation')
