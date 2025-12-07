import socket
import protocol
import os
import sys
import config

SERVER_IP = config.SERVER_HOST
PORT = config.SERVER_PORT

def auth_menu(sock):
    while True:
        print("\n=== Developer Portal ===")
        print("1. Login")
        print("2. Register")
        print("3. Exit")
        choice = input("Select: ")

        if choice == "1":
            user = input("Dev Username: ")
            pwd = input("Password: ")
            protocol.send_json(sock, {
                "command": "login", 
                "username": user, 
                "password": pwd, 
                "role": "dev"
            })
            resp = protocol.recv_json(sock)
            if resp["status"] == "success":
                print(f"Login Success! {resp['msg']}")
                return user
            else:
                print(f"Login Failed: {resp['msg']}")

        elif choice == "2":
            user = input("New Dev Username: ")
            pwd = input("Set Password: ")
            protocol.send_json(sock, {
                "command": "register", 
                "username": user, 
                "password": pwd, 
                "role": "dev"
            })
            resp = protocol.recv_json(sock)
            print(f"Register Result: {resp['msg']}")
        
        elif choice == "3":
            return None

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.connect((SERVER_IP, PORT))
    except:
        print(f"Server not running at {SERVER_IP}:{PORT}")
        return

    current_user = auth_menu(sock)
    if not current_user:
        sock.close()
        return
    
    while True:
        print(f"\n=== Developer Menu ({current_user}) ===")
        print("1. Upload/Update Game (D1/D2)")
        print("2. Delete Game (D3)")
        print("3. Exit")
        choice = input("Select: ")
        
        try:
            if choice == "1":
                name = input("Game Name (e.g. rps): ")
                version = input("Version: ")
                desc = input("Description: ")
                path = input("File Path (e.g. rps.py): ")
                
                if not os.path.exists(path):
                    print(f"File '{path}' not found! Please check path.")
                    continue

                protocol.send_json(sock, {
                    "command": "upload_game",
                    "metadata": {"name": name, "version": version, "desc": desc}
                })
                
                res = protocol.recv_json(sock)
                if not res: break

                if res["status"] == "ready_to_receive":
                    protocol.send_file(sock, path)
                    print(protocol.recv_json(sock)["msg"])
                else:
                    print(f"Server error: {res.get('msg')}")

            elif choice == "2":
                name = input("Game Name to delete: ")
                protocol.send_json(sock, {"command": "delete_game", "name": name})
                print(protocol.recv_json(sock)["msg"])

            elif choice == "3":
                break
        except Exception as e:
            print(f"Connection error: {e}")
            break

    sock.close()

if __name__ == "__main__":
    main()