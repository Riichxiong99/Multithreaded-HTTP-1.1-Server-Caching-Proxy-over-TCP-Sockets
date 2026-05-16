import socket
import os
import sys
import datetime
import time
from email.utils import parsedate_to_datetime,formatdate
import threading


# create a TCP socket
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

# host and port number
HOST = 'localhost'
PORT = 8080

# bind socket to address and port
server_socket.bind((HOST,PORT))

# listen for connections
server_socket.listen(5)


def handle_client(client_socket, client_address):
    print(f"Client address is....{client_address}")
    request_data = client_socket.recv(4096)

    #parse bytes into string
    request_string = request_data.decode('utf-8')
    lines = request_string.split('\n')
    #print(lines)
    line_one = lines[0].split(' ') 
    http_method = line_one[0]
    path = line_one[1]
    http_version = line_one[2].strip()
    
    # parse headers
    headers = {}
    for line in lines[1:]:
        if ':' in line:
            key,value = line.split(':',1)
            key = key.strip()
            value = value.strip()
            headers[key] = value

    # Determine the HTTP response
    # HTTP RESPONSE - 505
    supported_http_verion = ['HTTP/1.1','HTTP/1.0']
    if http_version not in supported_http_verion:
        response = "HTTP/1.1 505 HTTP Version Not Supported\r\n\r\n"
        client_socket.send(response.encode('utf-8'))
        client_socket.close()
        return

    # HTTP RESPONSE - 403
    if '..' in path:
        response = "HTTP/1.1 403 Forbidden\r\n\r\n"
        client_socket.send(response.encode('utf-8'))
        client_socket.close()
        return

    
    # HTTP RESPONSE - 304
    filename = path[1:]

    if os.path.exists(filename):
        with open(filename,'r') as f:
            file_content = f.read()

        if 'If-Modified-Since' in headers:

            file_last_modified_time = int(os.path.getmtime(filename))
            client_file_date = parsedate_to_datetime(headers['If-Modified-Since']).timestamp()

            if file_last_modified_time <= client_file_date:
                response = "HTTP/1.1 304 Not Modified\r\n\r\n"
                client_socket.send(response.encode('utf-8'))
                client_socket.close()
                return

        # HTTP RESPONSE - 200
        file_modified_time = os.path.getmtime(filename)
        last_modified_date = formatdate(file_modified_time,usegmt=True)

        response = "HTTP/1.1 200 OK\r\n" 
        response += f"Last-Modified: {last_modified_date}\r\n"
        response += "\r\n"
        response += file_content        
    
    else:
        # HTTP RESPONSE - 404
        response = "HTTP/1.1 404 Not Found\r\n\r\nFile not found!"

    client_socket.send(response.encode('utf-8'))
    client_socket.close()


while True:
    client_socket,client_address = server_socket.accept()
    client_multithread = threading.Thread(
        target = handle_client, 
        args =(client_socket,client_address)
    )
    client_multithread.start()