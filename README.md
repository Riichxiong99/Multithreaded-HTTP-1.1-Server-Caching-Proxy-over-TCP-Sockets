# Multithreaded HTTP/1.1 Server & Caching Proxy over TCP Sockets

A from-scratch implementation of an HTTP/1.1 web server and a caching HTTP proxy, both built on raw TCP sockets with Python's `threading` module. Written for CMPT 371 (Data Communications and Networking).

---

## Components

### `server.py` — HTTP Web Server

A multithreaded HTTP server that listens on `localhost:8080`. Each incoming connection is handled in its own thread, allowing concurrent clients.

**Features:**
- Serves static files from the current working directory
- Parses HTTP request line and headers manually (no frameworks)
- Supports `If-Modified-Since` / `Last-Modified` for conditional GET requests
- Returns appropriate HTTP status codes

| Status | Condition |
|--------|-----------|
| `200 OK` | File found and returned |
| `304 Not Modified` | File unchanged since client's cached version |
| `403 Forbidden` | Path traversal (`..`) detected |
| `404 Not Found` | Requested file does not exist |
| `505 HTTP Version Not Supported` | Version is not HTTP/1.0 or HTTP/1.1 |

---

### `proxy.py` — Caching HTTP Proxy

A multithreaded HTTP proxy that listens on `localhost:5050`. It forwards client requests to origin servers and caches responses in memory using a thread-safe dictionary.

**Features:**
- Parses the full request URL and connects directly to the origin server
- In-memory cache keyed by `host + path`
- Uses `If-Modified-Since` on repeat requests to validate cached content
- Serves stale-but-valid content directly from cache on `304 Not Modified`
- Returns `502 Bad Gateway` if the origin server is unreachable
- Thread-safe cache access via `threading.Lock`

---

## Usage

### 1. Start the web server

```bash
python3 server.py
```

The server listens on `localhost:8080`. Place any files you want to serve in the same directory.

### 2. Access directly

```bash
curl http://localhost:8080/test.html
```

### 3. Start the proxy

```bash
python3 proxy.py
```

The proxy listens on `localhost:5050`.

### 4. Access through the proxy

```bash
curl --proxy http://localhost:5050 http://localhost:8080/test.html
```

Repeat the command to observe cache hits — the proxy will send `If-Modified-Since` to the server and serve from cache if the file hasn't changed.

---

## Project Structure

```
.
├── server.py     # Multithreaded HTTP/1.1 web server (port 8080)
├── proxy.py      # Multithreaded caching HTTP proxy (port 5050)
└── test.html     # Sample HTML file for testing
```

---

## Requirements

- Python 3.x (standard library only — no external dependencies)
