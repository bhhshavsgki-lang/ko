# GitHub Proxy Tool

This tool allows you to easily create a free HTTP/HTTPS proxy using GitHub Codespaces or GitHub Actions.

## How it works

- **Codespaces**: Runs a lightweight proxy server on a Codespace and forwards the port securely.
- **GitHub Actions**: Runs the proxy server on a runner and exposes it via an **Ngrok Tunnel**.

## Prerequisites

- A GitHub account.
- An [Ngrok Account](https://ngrok.com) (free) and Authtoken.

## Usage

### Option 1: GitHub Codespaces (Interactive)

1. **Open in Codespaces**:
   - Open this repository in a GitHub Codespace.
   - Or create a new Codespace and clone this repository.

2. **Run the Proxy**:
   ```bash
   ./run.sh
   ```

3. **Port Forwarding**:
   - In the "Ports" tab, set visibility to **Public** (use auth!) or **Private**.

4. **Connect**:
   - Use the forwarded address as your proxy.

### Option 2: GitHub Actions (Automated)

1. **Go to Actions**:
   - Navigate to the "Actions" tab in your forked repository.

2. **Run Workflow**:
   - Select "Start Proxy Server (Ngrok)" from the left sidebar.
   - Click "Run workflow".
   - **Required**: Enter your **Ngrok Authtoken**.
   - **Recommended**: Enter a Username and Password for the proxy.

3. **Get Proxy URL**:
   - Click on the running job.
   - Expand the "Create Ngrok Tunnel" step.
   - Look for the URL (e.g., `https://random-name.ngrok-free.app`).

4. **Connect**:
   - Use the URL as your proxy server.

   **Example with curl**:
   ```bash
   export https_proxy=http://user:pass@random-name.ngrok-free.app
   curl -v https://example.com
   ```

## Features

- HTTP and HTTPS (CONNECT) support.
- Basic Authentication support.
- Lightweight (no external dependencies for Python script).
- Ngrok integration for GitHub Actions (more reliable than free Cloudflare tunnels).
