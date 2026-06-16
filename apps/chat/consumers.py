import json
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser

from .models import Conversation, Message


class ChatConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.conversation_id = self.scope['url_route']['kwargs']['conversation_id']
        self.room_group_name = f'chat_{self.conversation_id}'

        if isinstance(self.scope['user'], AnonymousUser):
            await self.close()
            return

        can_access = await self._user_can_access()
        if not can_access:
            await self.close()
            return

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name,
        )
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name,
        )

    async def receive_json(self, content):
        msg_type = content.get('type', 'message')

        if msg_type == 'message':
            message_text = content.get('message', '')
            if not message_text.strip():
                return

            message = await self._save_message(message_text)

            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    'message': {
                        'id': message.id,
                        'sender': self.scope['user'].username,
                        'sender_id': self.scope['user'].id,
                        'content': message_text,
                        'sent_at': message.sent_at.isoformat(),
                    },
                },
            )

        elif msg_type == 'typing':
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'typing_indicator',
                    'user_id': self.scope['user'].id,
                    'username': self.scope['user'].username,
                },
            )

    async def chat_message(self, event):
        await self.send_json(event['message'])

    async def typing_indicator(self, event):
        await self.send_json({
            'type': 'typing',
            'user_id': event['user_id'],
            'username': event['username'],
        })

    @database_sync_to_async
    def _user_can_access(self):
        try:
            conv = Conversation.objects.get(pk=self.conversation_id)
            user = self.scope['user']
            return (
                user == conv.client or
                user == conv.agent or
                user.role == 'ADMIN' or
                (user.role == 'AGENT' and conv.status == 'OPEN')
            )
        except Conversation.DoesNotExist:
            return False

    @database_sync_to_async
    def _save_message(self, content):
        return Message.objects.create(
            conversation_id=self.conversation_id,
            sender=self.scope['user'],
            content=content,
        )
