# GitHub Proxy Tool

This tool allows you to easily create a free HTTP/HTTPS proxy using GitHub Codespaces.

## How it works

GitHub Codespaces provides a Linux environment where you can run applications and forward ports. This tool runs a lightweight HTTP proxy server that you can connect to from your local machine.

## Prerequisites

- A GitHub account.
- Access to GitHub Codespaces (free tier available).

## Usage

1. **Open in Codespaces**:
   - Open this repository in a GitHub Codespace.
   - Or create a new Codespace and clone this repository.

2. **Run the Proxy**:

   Using the helper script (interactive):
   ```bash
   ./run.sh
   ```

   Or manually:
   ```bash
   python3 proxy.py --port 8080 --username user --password pass
   ```

3. **Port Forwarding**:
   - In the Codespaces interface (VS Code web or desktop), go to the "Ports" tab.
   - Find port 8080.
   - Right-click and set "Port Visibility" to **Public** (if you want to share it) or keep it **Private** (requires authentication via GitHub login on the client side, which might be tricky for standard proxy clients).
     - *Note*: Setting it to Public makes it accessible to anyone with the URL, so use the built-in authentication in `proxy.py`!

4. **Connect**:
   - Use the forwarded address as your proxy server.
   - Example with curl:
     ```bash
     export https_proxy=http://user:pass@<codespace-url>-8080.app.github.dev
     curl -v https://example.com
     ```

## Features

- HTTP and HTTPS (CONNECT) support.
- Basic Authentication support.
- Lightweight (no external dependencies).
