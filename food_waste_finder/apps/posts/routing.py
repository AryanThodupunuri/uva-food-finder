"""
WebSocket URL routing for posts app.

Defines URL patterns for WebSocket connections to chat rooms.
Each post gets its own chat room accessible via /ws/chat/<post_id>/
"""

from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    # WebSocket URL pattern: /ws/chat/<post_id>/
    # Matches URLs like /ws/chat/1/, /ws/chat/123/, etc.
    re_path(r'ws/chat/(?P<post_id>\d+)/$', consumers.ChatConsumer.as_asgi()),
]

