# protocol.py
import socket
import json
import struct
import os

# [4 bytes][payload]
# send packet
def send_json(sock, data):
    json_bytes = json.dumps(data).encode("utf-8")
    header = struct.pack('!I', len(json_bytes))
    sock.sendall(header + json_bytes)
    
# receive packet
def recv_json(sock):
    header = recv_all(sock, 4)
    if not header:
        return None
    length = struct.unpack('!I', header)[0]
    payload = recv_all(sock, length)
    return json.loads(payload.decode("utf-8"))

# receive all packet
def recv_all(sock, n):
    data = b''
    while len(data) < n:
        packet = sock.recv(n - len(data))
        if not packet:
            return None
        data += packet
    return data

# transport file protocol
# send file
def send_file(sock, filepath):
    filesize = os.path.getsize(filepath)
    filename = os.path.basename(filepath)
    send_json(sock, {"filename": filename, "size": filesize})
    
    with open(filepath, 'rb') as f:
        while True:
            bytes_read = f.read(4096)
            if not bytes_read: break
            sock.sendall(bytes_read)
            
# receive file
def recv_file(sock, dest_folder):
    metadata = recv_json(sock)
    if not metadata: return None
    
    filepath = os.path.join(dest_folder, metadata['filename'])
    filesize = metadata['size']
    received = 0
    
    with open(filepath, 'wb') as f:
        while received < filesize:
            chunk_size = 4096 if (filesize - received) > 4096 else (filesize - received)
            chunk = recv_all(sock, chunk_size)
            f.write(chunk)
            received += len(chunk)
    return filepath