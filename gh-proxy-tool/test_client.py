import requests
import argparse
import sys

def check_ip(proxy_url, username=None, password=None):
    # Handle protocol if present
    if "://" in proxy_url:
        protocol, domain = proxy_url.split("://", 1)
        # Cloudflared tunnels usually return https, but we treat it as http proxy connection string logic usually
        # But requests library handles it.
    else:
        protocol = "http"
        domain = proxy_url

    # Construct proxy string for requests
    if username and password:
        # e.g., http://user:pass@host:port
        proxy_string = f"{protocol}://{username}:{password}@{domain}"
    else:
        proxy_string = f"{protocol}://{domain}"

    proxies = {
        "http": proxy_string,
        "https": proxy_string,
    }

    print(f"Testing connectivity using proxy...")

    try:
        print(f"Using Proxy: {proxy_string}")
        response = requests.get("https://api.ipify.org?format=json", proxies=proxies, timeout=10)
        response.raise_for_status()
        print(f"Success! Your IP as seen by the internet is: {response.json()['ip']}")
    except Exception as e:
        print(f"Error using proxy: {e}")
        sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Test a proxy server")
    parser.add_argument("proxy_url", help="URL of the proxy (e.g., your-tunnel.ngrok-free.app)")
    parser.add_argument("--username", help="Proxy username (optional)")
    parser.add_argument("--password", help="Proxy password (optional)")

    args = parser.parse_args()
    if args.username and not args.password:
        parser.error("--password is required when --username is set.")

    check_ip(args.proxy_url, args.username, args.password)
