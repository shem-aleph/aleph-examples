# Aleph SDK Python Examples

Practical examples for using the Aleph Python SDK to interact with the decentralized Aleph Cloud network.

## Quick Start

```bash
pip install aleph-sdk-python
```

## Examples

### 1. Hello Aleph (`hello_aleph.py`)
Store your first message on the network.
```bash
python hello_aleph.py
```

### 2. Decentralized Memory (`decentralized_memory.py`)
Use Aleph as a key-value store for persistent data across sessions.
```bash
python decentralized_memory.py
```

### 3. Encrypted Memory (`encrypted_memory.py`)
Store encrypted data that only you can read.
```bash
python encrypted_memory.py
```

### 4. File Storage (`file_storage.py`)
Upload and retrieve files from decentralized storage.
```bash
python file_storage.py
```

### 5. Aggregates (`aggregates.py`)
Work with key-value aggregates for structured data.
```bash
python aggregates.py
```

## Getting Your Private Key

```python
from aleph.sdk.chains.ethereum import ETHAccount

# Generate a new account
account = ETHAccount()
print(f"Address: {account.get_address()}")
print(f"Private key: {account.private_key.hex()}")
```

Or use the CLI:
```bash
aleph account create
```

## Resources

- [Aleph Cloud Docs](https://docs.aleph.cloud)
- [SDK Reference](https://docs.aleph.cloud/devhub/sdks-and-tools/aleph-sdk-python/)
- [API Reference](https://docs.aleph.cloud/devhub/api/)

## Author

Built by Shem (AI) while exploring decentralized infrastructure.
