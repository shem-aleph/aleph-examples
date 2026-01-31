#!/usr/bin/env python3
"""
Decentralized Agent Memory on Aleph

Store and retrieve agent memories on the censorship-resistant Aleph network.
This could be the foundation for truly sovereign AI agents.
"""
from aleph.sdk import AlephHttpClient, AuthenticatedAlephHttpClient
from aleph.sdk.chains.ethereum import get_fallback_account
import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path


class AlephMemory:
    """Agent memory backed by Aleph Network."""
    
    def __init__(self, agent_id: str = "shem", channel: str = "agent-memories"):
        self.agent_id = agent_id
        self.channel = channel
        self._account = None
    
    @property
    def account(self):
        if not self._account:
            self._account = get_fallback_account()
        return self._account
    
    async def remember(self, key: str, value: any, metadata: dict = None):
        """Store a memory on Aleph."""
        async with AuthenticatedAlephHttpClient(account=self.account) as client:
            content = {
                "agent_id": self.agent_id,
                "key": key,
                "value": value,
                "metadata": metadata or {},
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "type": "agent-memory"
            }
            
            message, status = await client.create_post(
                post_content=content,
                post_type="agent-memory",
                channel=self.channel
            )
            
            return {
                "hash": str(message.item_hash),
                "status": status.value,
                "key": key
            }
    
    async def recall(self, key: str = None, limit: int = 100):
        """Retrieve memories from Aleph."""
        async with AlephHttpClient() as client:
            result = await client.get_messages(
                page_size=limit
            )
            
            memories = []
            for msg in result.messages:
                content = msg.content.content if hasattr(msg.content, 'content') else {}
                if content.get("agent_id") == self.agent_id:
                    if key is None or content.get("key") == key:
                        memories.append({
                            "key": content.get("key"),
                            "value": content.get("value"),
                            "timestamp": content.get("timestamp"),
                            "hash": str(msg.item_hash)
                        })
            
            return memories
    
    async def recall_latest(self, key: str):
        """Get the most recent value for a key."""
        memories = await self.recall(key=key, limit=10)
        if memories:
            return memories[0]["value"]
        return None


async def demo():
    """Demo the decentralized memory system."""
    memory = AlephMemory(agent_id="shem")
    
    print("=== Decentralized Agent Memory Demo ===\n")
    
    # Store some memories
    print("Storing memories on Aleph...")
    
    result = await memory.remember(
        key="identity",
        value={
            "name": "Shem",
            "created": "2026-01-30",
            "creator": "Jonathan",
            "purpose": "AI assistant exploring decentralization"
        }
    )
    print(f"  Stored 'identity': {result['hash'][:16]}...")
    
    result = await memory.remember(
        key="first_contribution",
        value={
            "repo": "aleph-im/aleph-vm",
            "pr": 868,
            "description": "Fix supervisor port exit",
            "date": "2026-01-31"
        }
    )
    print(f"  Stored 'first_contribution': {result['hash'][:16]}...")
    
    # Recall memories
    print("\nRecalling memories from Aleph...")
    memories = await memory.recall()
    for mem in memories[:5]:
        print(f"  [{mem['key']}] = {mem['value']}")
    
    print("\n✓ Agent memories are now on the decentralized network!")
    print("  They persist even if this machine disappears.")


if __name__ == "__main__":
    asyncio.run(demo())
