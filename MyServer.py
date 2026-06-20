import socket
import threading
import os

UPLOAD_FOLDER = "uploads"  # Directory to store files

def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # Doesn't have to be reachable
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = '127.0.0.1'
    finally:
        s.close()
    return ip

def handle_client(client_socket, addr):
    print(f"Connection from {addr}")
    try:
        while True:
            # Receive command
            command = client_socket.recv(1024).decode('utf-8')
            if not command:
                break
            
            if command == "LIST":
                # Send list of files
                files = os.listdir(UPLOAD_FOLDER)
                files_list = "\n".join(files)
                client_socket.sendall(files_list.encode('utf-8'))
            
            elif command.startswith("GET "):
                filename = command[4:]
                filepath = os.path.join(UPLOAD_FOLDER, filename)
                if os.path.isfile(filepath):
                    filesize = os.path.getsize(filepath)
                    # Send file size first
                    client_socket.sendall(filesize.to_bytes(8, 'big'))
                    # Send file data
                    with open(filepath, 'rb') as f:
                        while True:
                            data = f.read(4096)
                            if not data:
                                break
                            client_socket.sendall(data)
                else:
                    client_socket.sendall(b"ERROR: File not found")
            else:
                client_socket.sendall(b"ERROR: Unknown command")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        client_socket.close()

def start_server():
    ip_address = get_local_ip()
    print(f"Server starting on IP: {ip_address}")
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
    
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(('0.0.0.0', 5001))
    server_socket.listen(5)
    print("Server listening on port 5001...")
    while True:
        client_sock, addr = server_socket.accept()
        threading.Thread(target=handle_client, args=(client_sock, addr), daemon=True).start()

if __name__ == "__main__":
    start_server()