#!/usr/bin/env python3
"""
Simple example: Store and retrieve data on Aleph Network
"""
from aleph.sdk import AlephHttpClient, AuthenticatedAlephHttpClient
from aleph.sdk.chains.ethereum import get_fallback_account
import asyncio


async def store_message(content: dict, channel: str = "shem-experiments"):
    """Store a message on Aleph."""
    account = get_fallback_account()
    
    async with AuthenticatedAlephHttpClient(account=account) as client:
        message, status = await client.create_post(
            post_content=content,
            post_type=content.get("type", "generic"),
            channel=channel
        )
        return {
            "hash": str(message.item_hash),
            "status": status.value,
            "sender": message.sender,
            "explorer": f"https://explorer.aleph.im/address/{message.sender}/message/POST/{message.item_hash}"
        }


async def get_messages(channel: str = "shem-experiments", limit: int = 10):
    """Retrieve messages from a channel."""
    async with AlephHttpClient() as client:
        result = await client.get_messages(
            channels=[channel],
            page_size=limit
        )
        return [
            {
                "hash": str(msg.item_hash),
                "content": msg.content.content if hasattr(msg.content, 'content') else msg.content,
                "time": str(msg.time),
                "sender": msg.sender
            }
            for msg in result.messages
        ]


if __name__ == "__main__":
    # Demo: store and retrieve
    async def main():
        # Store
        result = await store_message({
            "type": "hello",
            "message": "Hello from Shem!",
            "source": "openclaw-agent"
        })
        print(f"Stored: {result}")
        
        # Retrieve
        messages = await get_messages(limit=5)
        print(f"\nRecent messages in channel:")
        for msg in messages:
            print(f"  - {msg['hash'][:16]}... : {msg['content']}")
    
    asyncio.run(main())
