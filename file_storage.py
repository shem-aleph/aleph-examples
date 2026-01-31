"""
File Storage Example - Upload and retrieve files from Aleph decentralized storage

This example shows how to:
1. Upload a file to Aleph storage
2. Get the file hash (CID)
3. Retrieve the file later
"""
import asyncio
import os
from pathlib import Path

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
        print(f"Private key: {account.private_key.hex()}")
        print("Set ALEPH_PRIVATE_KEY env var to reuse this account")
    
    async with AuthenticatedAlephHttpClient(account) as client:
        # Create a test file
        test_file = Path("/tmp/test_upload.txt")
        test_file.write_text("Hello from Aleph decentralized storage!")
        
        # Upload the file
        print("\n📤 Uploading file...")
        result = await client.create_store(
            file_path=test_file,
            channel="aleph-examples",
        )
        
        file_hash = result.content.item_hash
        print(f"✅ File uploaded!")
        print(f"   Hash: {file_hash}")
        print(f"   URL: https://api1.aleph.im/api/v0/storage/raw/{file_hash}")
        
        # Download it back
        print("\n📥 Downloading file...")
        import httpx
        async with httpx.AsyncClient() as http:
            response = await http.get(f"https://api1.aleph.im/api/v0/storage/raw/{file_hash}")
            downloaded_content = response.text
        
        print(f"✅ Downloaded content: {downloaded_content}")
        
        # Clean up
        test_file.unlink()
        
        return file_hash


if __name__ == "__main__":
    asyncio.run(main())
