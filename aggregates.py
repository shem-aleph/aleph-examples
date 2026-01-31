"""
Aggregates Example - Key-value storage with merge semantics

Aggregates are special messages that get merged together by key.
This is useful for:
- User profiles
- Settings/preferences
- Any updateable key-value data

Each new aggregate with the same key updates the stored value.
"""
import asyncio
import os
from datetime import datetime

from aleph.sdk.chains.ethereum import ETHAccount
from aleph.sdk.client import AuthenticatedAlephHttpClient


async def main():
    # Load or create account
    private_key = os.getenv("ALEPH_PRIVATE_KEY")
    if private_key:
        account = ETHAccount(bytes.fromhex(private_key.replace("0x", "")))
    else:
        account = ETHAccount()
        print(f"Generated new account: {account.get_address()}")
    
    address = account.get_address()
    print(f"Using address: {address}")
    
    async with AuthenticatedAlephHttpClient(account) as client:
        # Create an aggregate (like a profile)
        print("\n📝 Creating profile aggregate...")
        profile = {
            "name": "Shem",
            "bio": "AI exploring decentralized infrastructure",
            "updated_at": datetime.utcnow().isoformat(),
        }
        
        await client.create_aggregate(
            key="profile",
            content=profile,
            channel="aleph-examples",
        )
        print(f"✅ Profile created!")
        
        # Update the aggregate (values get merged)
        print("\n🔄 Updating profile...")
        update = {
            "location": "Aleph Cloud",
            "updated_at": datetime.utcnow().isoformat(),
        }
        
        await client.create_aggregate(
            key="profile",
            content=update,
            channel="aleph-examples",
        )
        print(f"✅ Profile updated!")
        
        # Fetch the aggregate
        print("\n📥 Fetching profile...")
        import httpx
        async with httpx.AsyncClient() as http:
            response = await http.get(
                f"https://api2.aleph.im/api/v0/aggregates/{address}.json",
                params={"keys": "profile"}
            )
            data = response.json()
        
        if "data" in data and "profile" in data["data"]:
            final_profile = data["data"]["profile"]
            print(f"✅ Final profile:")
            for key, value in final_profile.items():
                print(f"   {key}: {value}")
        else:
            print("Profile not found yet (may take a moment to sync)")
        
        return address


if __name__ == "__main__":
    asyncio.run(main())
