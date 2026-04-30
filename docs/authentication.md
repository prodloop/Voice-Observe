# Authentication

The SDK uses your Prodloop API key for authentication automatically.

Initialize with your key:

```python
ProdloopClient(api_key="sk_live_...")
```

## Environment variable pattern

```bash
export PRODLOOP_API_KEY="sk_live_..."
```

```python
import os
from prodloop import ProdloopClient

client = ProdloopClient(api_key=os.environ["PRODLOOP_API_KEY"])
```
