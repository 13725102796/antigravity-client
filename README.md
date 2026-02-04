# Antigravity Client 🌌

An unofficial Python client for Google's internal "Antigravity" (Cloud Code Assist) API. This package allows you to access powerful Gemini models (like `gemini-3-pro-high`, `gemini-3-flash`) that are typically restricted to Google's IDE extensions.

**⚠️ DISCLAIMER: This is an UNOFFICIAL client. Use at your own risk. This library reverse-engineers the API used by the Cloud Code VS Code extension.**

## Features

- 🚀 **Access Advanced Models**: Use `gemini-3-pro-high` and other internal models.
- ⚡ **Streaming Support**: Full SSE streaming support for real-time responses.
- 🔐 **OAuth Integration**: Built-in authentication flow using Google's own client ID (replicating the official extension).
- 🛠️ **Drop-in Client**: Simple Pythonic API similar to other LLM clients.

## Installation

### Option 1: Install directly from Git (Recommended)

You can install this package directly from your GitHub repository:

```bash
pip install git+https://github.com/13725102796/antigravity-client.git
```

### Option 2: Clone and Install Editable

If you want to modify the code or keep it local:

```bash
# 1. Clone your repo
git clone https://github.com/13725102796/antigravity-client.git
cd antigravity-client

# 2. Install in editable mode
pip install -e .
```

### Option 3: Copy Folder

You can also simply copy the `google_antigravity` folder into your project root.

## Quick Start

### 1. Authenticate

First time usage requires logging in to obtain credentials (saved to `~/.google_antigravity_credentials.json`).

```bash
# Run this once in your terminal
python3 -c "from google_antigravity.auth import login; login()"
```

A browser window will open. Sign in with your Google account and allow the requested permissions.

### 2. Generate Content

```python
from google_antigravity.client import Client

client = Client()

# Stream response (Default model: gemini-3-flash)
print("🤖 Agent: ", end="")
for chunk in client.generate_content("Write a binary search in Python"):
    print(chunk, end="", flush=True)
print()
```

### 3. Using Specific Models

If you have higher quota or access, use the Pro models:

```python
# Try the high-powered model
stream = client.generate_content(
    "Explain quantum computing", 
    model="gemini-3-pro-high"
)
```

## Troubleshooting

- **429 Too Many Requests**: The `gemini-3-pro-high` model has strict rate limits in the sandbox environment. If you hit this, switch to `gemini-3-flash` or wait a few seconds. The client includes automatic retries.
- **Login Issues**: If the browser doesn't open, ensure port 51121 is free on localhost.

## License

MIT
