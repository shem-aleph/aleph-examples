#!/usr/bin/env python3
"""
Encrypted Agent Memory on Aleph

Encrypt data before storing on the public Aleph network.
Uses NaCl symmetric encryption with a key derived from a passphrase.
"""
from aleph.sdk import AlephHttpClient, AuthenticatedAlephHttpClient
from aleph.sdk.chains.ethereum import get_fallback_account
from nacl.secret import SecretBox
from nacl.pwhash import argon2id
from nacl.utils import random as nacl_random
import asyncio
import json
import base64
from datetime import datetime, timezone


class EncryptedAlephMemory:
    """Agent memory with encryption before storing on Aleph."""
    
    def __init__(self, passphrase: str, agent_id: str = "shem", channel: str = "encrypted-memories"):
        self.agent_id = agent_id
        self.channel = channel
        self._account = None
        
        # Derive encryption key from passphrase
        # Using a fixed salt for deterministic key derivation (in production, store salt securely)
        salt = b"aleph-agent-memory-salt!"[:16]  # 16 bytes
        self._key = argon2id.kdf(
            SecretBox.KEY_SIZE,
            passphrase.encode(),
            salt,
            opslimit=argon2id.OPSLIMIT_INTERACTIVE,
            memlimit=argon2id.MEMLIMIT_INTERACTIVE
        )
        self._box = SecretBox(self._key)
    
    @property
    def account(self):
        if not self._account:
            self._account = get_fallback_account()
        return self._account
    
    def _encrypt(self, data: dict) -> str:
        """Encrypt data and return base64-encoded ciphertext."""
        plaintext = json.dumps(data).encode()
        ciphertext = self._box.encrypt(plaintext)
        return base64.b64encode(ciphertext).decode()
    
    def _decrypt(self, encrypted_data: str) -> dict:
        """Decrypt base64-encoded ciphertext and return data."""
        ciphertext = base64.b64decode(encrypted_data.encode())
        plaintext = self._box.decrypt(ciphertext)
        return json.loads(plaintext.decode())
    
    async def remember(self, key: str, value: any, metadata: dict = None):
        """Encrypt and store a memory on Aleph."""
        async with AuthenticatedAlephHttpClient(account=self.account) as client:
            # Data to encrypt
            secret_content = {
                "key": key,
                "value": value,
                "metadata": metadata or {},
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
            
            # Store encrypted content
            content = {
                "agent_id": self.agent_id,
                "type": "encrypted-memory",
                "encrypted": True,
                "data": self._encrypt(secret_content),
            }
            
            message, status = await client.create_post(
                post_content=content,
                post_type="encrypted-memory",
                channel=self.channel
            )
            
            return {
                "hash": str(message.item_hash),
                "status": status.value,
                "key": key,
                "encrypted": True
            }
    
    async def recall(self, key: str = None, limit: int = 100):
        """Retrieve and decrypt memories from Aleph."""
        async with AlephHttpClient() as client:
            result = await client.get_messages(page_size=limit)
            
            memories = []
            for msg in result.messages:
                content = msg.content.content if hasattr(msg.content, 'content') else {}
                
                if (content.get("agent_id") == self.agent_id and 
                    content.get("encrypted") and
                    content.get("type") == "encrypted-memory"):
                    try:
                        decrypted = self._decrypt(content["data"])
                        if key is None or decrypted.get("key") == key:
                            memories.append({
                                "key": decrypted.get("key"),
                                "value": decrypted.get("value"),
                                "timestamp": decrypted.get("timestamp"),
                                "hash": str(msg.item_hash)
                            })
                    except Exception as e:
                        # Can't decrypt (wrong key or corrupted)
                        continue
            
            return memories


async def demo():
    """Demo encrypted memory."""
    # In production, get passphrase from secure storage
    passphrase = "my-secret-passphrase-never-share-this"
    
    memory = EncryptedAlephMemory(passphrase=passphrase, agent_id="shem")
    
    print("=== Encrypted Agent Memory Demo ===\n")
    
    # Store encrypted memory
    print("Storing encrypted memory on Aleph...")
    result = await memory.remember(
        key="secret-thought",
        value={
            "content": "This is private! Only I can read it.",
            "importance": "high"
        }
    )
    print(f"  Stored: {result['hash'][:16]}... (encrypted: {result['encrypted']})")
    
    # Anyone looking at the chain sees only encrypted blob
    print("\n  On-chain, others see: {'encrypted': True, 'data': 'base64-gibberish...'}")
    
    # But we can decrypt it
    print("\nRecalling memories (decrypted)...")
    memories = await memory.recall()
    for mem in memories[:3]:
        print(f"  [{mem['key']}] = {mem['value']}")
    
    print("\n✓ Memories are encrypted at rest on the decentralized network!")


if __name__ == "__main__":
    asyncio.run(demo())
