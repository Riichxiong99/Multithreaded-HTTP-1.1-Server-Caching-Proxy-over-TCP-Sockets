import socket
import os
import sys
import datetime
import time
from email.utils import parsedate_to_datetime 
from urllib.parse import urlparse
import threading

# create a TCP socket
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

# host and port number
HOST = 'localhost'
PORT = 5050

# bind socket to address and port
server_socket.bind((HOST,PORT))

# listen for connections
server_socket.listen(5)

cache = {}
cache_lock = threading.Lock()

# main loop
def handle_client(client_socket,client_address):

    print(f"Client address is....{client_address}")
    request_data = client_socket.recv(4096)

    #parse bytes into string
    request_string = request_data.decode('utf-8')
    lines = request_string.split('\n')
    line_one = lines[0].split(' ')

    http_method = line_one[0]
    url = line_one[1]
    http_version = line_one[2].strip()

    # Parse URL
    parse_URL = urlparse(url)
    host = parse_URL.hostname
    path = parse_URL.path if parse_URL.path else '/'
    port = parse_URL.port if parse_URL.port else 80
    
    # Check if request is in the cache
    key = f"{host}{path}"
    
    cache_modified_date = None
    with cache_lock:
        if key in cache:
            # Check last modified date from the server.
            # curl --proxy http://localhost:5050 http://localhost:8080/test.html
            cache_modified_date = cache[key]['last_modified'] 
        else:
            print(f"Client address's {client_address} request not stored in cache.")

    # Make connection to host server
    original_server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    print("Proxy server connected to origin server")

    try:
        original_server_socket.connect((host,port))

        # GET /test.html HTTP/1.1\r\n
        # Host: localhost:8080\r\n
        # Connection: close\r\n
        # \r\n

        # Construct the request
        request = f"{http_method} {path} {http_version}\r\n"
        request += f"Host: {host}:{port}\r\n"

        if key in cache:
            request += f"If-Modified-Since: {cache_modified_date}\r\n"
            print("Client request found in cache.")

        request += "Connection: close\r\n"
        request += "\r\n"
        original_server_socket.send(request.encode('utf-8'))
 
        # Receives request from main server
        response = b''
        while True:
            request_data = original_server_socket.recv(4096)
            if not request_data:
                break
            response += request_data
            print("Response received from origin server.")

        # Need to store response in the cache
        response_string = response.decode('utf-8', errors='ignore')

        if '304 Not Modified' in response_string:
            client_socket.send(cache[key]['response'])
            print("304 Not Modified received from origin server")
            print(f"Response sent to client address{client_address} from Cache!!!") 

        else: 
            response_lines = response_string.split('\n')
        
            last_modified = None
            for line in response_lines:
                if line.lower().startswith('last-modified:'):
                    last_modified = line.split(':', 1)[1].strip()
                    break
                    
            # Store in cache if we got a Last-Modified header
            if last_modified:
                with cache_lock:
                    cache[key] = {
                        'response': response,
                        'last_modified': last_modified
                    }
            print("New response stored in cache")
            client_socket.send(response)
            print(f"Response forwarded to client{client_address} from origin server")

    except Exception as e:
        print(f"Error: {e}")
        response = "HTTP/1.1 502 Bad Gateway\r\n\r\n"
        client_socket.send(response.encode('utf-8'))

    finally:
        client_socket.close()
        original_server_socket.close()


while True:
    client_socket,client_address = server_socket.accept()

    client_multithread = threading.Thread(
        target = handle_client,
        args=(client_socket,client_address)
    )

    client_multithread.start()



    