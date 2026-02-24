#!/usr/bin/env python3

import socket
import select
import threading
import logging
import sys
import argparse
import base64
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import ThreadingMixIn
from urllib.parse import urlparse

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ThreadingHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True

class ProxyHandler(BaseHTTPRequestHandler):
    username = None
    password = None

    def _check_auth(self):
        if not self.username or not self.password:
            return True # No auth required

        auth_header = self.headers.get('Proxy-Authorization')
        if not auth_header:
            self.send_response(407)
            self.send_header('Proxy-Authenticate', 'Basic realm="Proxy"')
            self.end_headers()
            return False

        try:
            auth_type, encoded_creds = auth_header.split(' ', 1)
            if auth_type.lower() != 'basic':
                self.send_error(407, "Proxy Authentication Required (Basic)")
                return False

            decoded_creds = base64.b64decode(encoded_creds).decode('utf-8')
            u, p = decoded_creds.split(':', 1)

            if u == self.username and p == self.password:
                return True
            else:
                self.send_response(407)
                self.send_header('Proxy-Authenticate', 'Basic realm="Proxy"')
                self.end_headers()
                return False
        except Exception:
            self.send_error(407, "Proxy Authentication Required")
            return False

    def do_CONNECT(self):
        if not self._check_auth():
            return

        address = self.path.split(':')
        if len(address) == 2:
            host, port = address
            try:
                port = int(port)
            except ValueError:
                self.send_error(400, "Invalid port")
                return
        else:
            host = address[0]
            port = 443 # Default HTTPS port

        try:
            # Connect to destination
            remote_sock = socket.create_connection((host, port), timeout=30)
        except Exception as e:
            self.send_error(502, f"Bad Gateway: {e}")
            return

        self.send_response(200, "Connection Established")
        self.end_headers()
        try:
            self.wfile.flush()
        except Exception:
            pass

        # Tunnel data
        self._tunnel(self.connection, remote_sock)

    def do_GET(self):
        self._handle_http_request()

    def do_POST(self):
        self._handle_http_request()

    def do_PUT(self):
        self._handle_http_request()

    def do_DELETE(self):
        self._handle_http_request()

    def do_HEAD(self):
        self._handle_http_request()

    def _handle_http_request(self):
        if not self._check_auth():
            return

        parsed = urlparse(self.path)

        if not parsed.hostname:
            # Handle relative path (reverse proxy style or incomplete proxy request)
            host = self.headers.get('Host')
            if not host:
                self.send_error(400, "Bad Request: No Host specified")
                return
            port = 80
            if ':' in host:
                host, port_str = host.split(':')
                try:
                    port = int(port_str)
                except ValueError:
                    port = 80
            path = self.path
        else:
            host = parsed.hostname
            port = parsed.port if parsed.port else 80
            path = parsed.path
            if not path:
                path = '/'
            if parsed.query:
                path += '?' + parsed.query

        try:
            remote_sock = socket.create_connection((host, port), timeout=30)
            # Reconstruct request line
            remote_sock.sendall(f"{self.command} {path} {self.request_version}\r\n".encode())

            # Forward headers
            for header, value in self.headers.items():
                if header.lower() not in ['proxy-authorization', 'proxy-connection', 'connection', 'keep-alive']:
                    remote_sock.sendall(f"{header}: {value}\r\n".encode())

            # Enforce close to simplify tunneling
            remote_sock.sendall(b"Connection: close\r\n\r\n")

            # Forward body if present
            content_len = int(self.headers.get('Content-Length', 0))
            if content_len > 0:
                body = self.rfile.read(content_len)
                remote_sock.sendall(body)

            # Tunnel response (and any further interaction if keep-alive was supported, but we force close)
            self._tunnel(self.connection, remote_sock)

        except Exception as e:
            self.send_error(502, f"Bad Gateway: {e}")

    def _tunnel(self, client_sock, remote_sock):
        sockets = [client_sock, remote_sock]
        try:
            while True:
                readable, _, _ = select.select(sockets, [], [], 60)
                if not readable:
                    break
                for s in readable:
                    other = remote_sock if s is client_sock else client_sock
                    try:
                        data = s.recv(8192)
                    except OSError:
                        return

                    if not data:
                        return
                    try:
                        other.sendall(data)
                    except OSError:
                        return
        except Exception:
            pass
        finally:
            try:
                remote_sock.close()
            except Exception:
                pass
            # client_sock is closed by the server framework

def run(port=8080, username=None, password=None):
    ProxyHandler.username = username
    ProxyHandler.password = password

    # Allow address reuse
    ThreadingHTTPServer.allow_reuse_address = True
    server_address = ('0.0.0.0', port) # Listen on all interfaces

    try:
        httpd = ThreadingHTTPServer(server_address, ProxyHandler)
    except OSError as e:
        logger.error(f"Failed to start server on port {port}: {e}")
        return

    logger.info(f"Starting proxy server on port {port}...")
    if username and password:
        logger.info("Authentication enabled.")
    else:
        logger.warning("Authentication disabled! The proxy is open to anyone who can access the port.")

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        logger.info("Shutting down proxy server.")
        httpd.shutdown()

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Simple HTTP/HTTPS Proxy Server')
    parser.add_argument('--port', type=int, default=8080, help='Port to listen on')
    parser.add_argument('--username', type=str, help='Username for Basic Auth')
    parser.add_argument('--password', type=str, help='Password for Basic Auth')

    args = parser.parse_args()

    run(port=args.port, username=args.username, password=args.password)
