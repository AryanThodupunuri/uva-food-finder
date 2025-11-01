"""
WebSocket consumer for chat functionality.

Handles real-time messaging for post-specific chat rooms.
Each post has its own chat room identified by post_id.
"""

import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import User
from .models import Message, PostModel


class ChatConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for chat rooms per post."""
    
    async def connect(self):
        """Handle WebSocket connection."""
        # Extract post_id from URL route
        self.post_id = self.scope['url_route']['kwargs']['post_id']
        # Create room group name for this post
        self.room_group_name = f'post_{self.post_id}'
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        # Accept the WebSocket connection
        await self.accept()
    
    async def disconnect(self, close_code):
        """Handle WebSocket disconnection."""
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        """Handle message received from WebSocket."""
        # Parse JSON data
        data = json.loads(text_data)
        message_content = data.get('message', '').strip()
        user = self.scope['user']
        
        # Only process messages from authenticated users
        if not user.is_authenticated:
            await self.send(text_data=json.dumps({
                'error': 'Authentication required'
            }))
            return
        
        # Only process non-empty messages
        if not message_content:
            return
        
        # Save message to database (using sync_to_async wrapper)
        post = await self.get_post(self.post_id)
        if not post:
            await self.send(text_data=json.dumps({
                'error': 'Post not found'
            }))
            return
        
        # Create message in database
        message = await self.create_message(post, user, message_content)
        
        # Get user's display name
        user_name = user.get_full_name() or user.username or user.email
        
        # Send message to room group (broadcast to all connected clients)
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message_content,
                'user': user_name,
                'user_email': user.email,
                'timestamp': message.created_at.isoformat(),
                'post_id': self.post_id,
            }
        )
    
    async def chat_message(self, event):
        """Receive message from room group and send to WebSocket."""
        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'message': event['message'],
            'user': event['user'],
            'user_email': event['user_email'],
            'timestamp': event['timestamp'],
            'post_id': event['post_id'],
        }))
    
    @database_sync_to_async
    def get_post(self, post_id):
        """Get post by ID (async wrapper for database query)."""
        try:
            return PostModel.objects.get(pk=post_id)
        except PostModel.DoesNotExist:
            return None
    
    @database_sync_to_async
    def create_message(self, post, user, content):
        """Create and save message to database (async wrapper)."""
        message = Message.objects.create(
            post=post,
            sender=user,
            content=content
        )
        return message

