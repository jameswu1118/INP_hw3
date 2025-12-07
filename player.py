import socket
import protocol
import os
import time
import subprocess
import sys
import config

SERVER_IP = config.SERVER_HOST
PORT = config.SERVER_PORT

LOCAL_ID = sys.argv[1] if len(sys.argv) > 1 else "player1"
DOWNLOAD_DIR = os.path.join("downloads", LOCAL_ID)

if not os.path.exists(DOWNLOAD_DIR): os.makedirs(DOWNLOAD_DIR)

def auth_menu(sock):
    while True:
        print(f"\n=== Welcome to Game Store (Client: {LOCAL_ID}) ===")
        print("1. Login")
        print("2. Register")
        print("3. Exit")
        choice = input("Select: ")

        if choice == "1":
            user = input("Username: ")
            pwd = input("Password: ")
            protocol.send_json(sock, {
                "command": "login", 
                "username": user, 
                "password": pwd, 
                "role": "player"
            })
            resp = protocol.recv_json(sock)
            if resp["status"] == "success":
                print(f"Login Success! {resp['msg']}")
                return user
            else:
                print(f"Login Failed: {resp['msg']}")

        elif choice == "2":
            user = input("New Username: ")
            pwd = input("Set Password: ")
            protocol.send_json(sock, {
                "command": "register", 
                "username": user, 
                "password": pwd, 
                "role": "player"
            })
            resp = protocol.recv_json(sock)
            print(f"Register Result: {resp['msg']}")
        
        elif choice == "3":
            return None
        
        else:
            print("Invalid input.")

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.connect((SERVER_IP, PORT))
    except:
        print(f"Cannot connect to server at {SERVER_IP}:{PORT}")
        return

    current_user = auth_menu(sock)
    if not current_user:
        sock.close()
        return
    
    print(f"Logged in as {current_user}. Storage: {DOWNLOAD_DIR}")

    while True:
        print(f"\n=== Player Menu ({current_user}) ===")
        print("1. List Games (P1)")
        print("2. Download/Update Game (P2)")
        print("3. Create Room (P3)")
        print("4. Join Room & Play (P3)")
        print("5. Rate Game (P4)")
        print("6. Exit")
        choice = input("Select: ")
        
        try:
            if choice == "1":
                protocol.send_json(sock, {"command": "list_games"})
                res = protocol.recv_json(sock)
                if not res: break 

                print("\n--- Game Store ---")
                if not res["games"]: print("No games available.")
                for name, info in res["games"].items():
                    print(f"[{name}] Ver: {info['version']} | Rating: {info['rating_avg']} | {info['desc']}")

            elif choice == "2":
                name = input("Enter Game Name: ")
                protocol.send_json(sock, {"command": "download_game", "name": name})
                header = protocol.recv_json(sock)
                if not header: break

                if header["status"] == "success":
                    path = protocol.recv_file(sock, DOWNLOAD_DIR)
                    print(f"Successfully downloaded to {path}")
                else:
                    print("Download failed:", header.get("msg"))

            elif choice == "3":
                name = input("Game Name to play: ")
                protocol.send_json(sock, {"command": "create_room", "game_name": name})
                res = protocol.recv_json(sock)
                if not res: break

                if res["status"] == "success":
                    print(f"Room Created! ID: {res['room_id']}. Waiting for players...")
                    wait_for_game_start(sock, res["room_id"])
                else:
                    print("Create failed:", res.get("msg"))

            elif choice == "4":
                protocol.send_json(sock, {"command": "list_rooms"})
                res = protocol.recv_json(sock)
                if not res: break
                
                rooms = res["rooms"]
                print("\n--- Rooms ---")
                for rid, rdata in rooms.items():
                    print(f"ID: {rid} | Game: {rdata['game']} | Players: {len(rdata['players'])}/2 | Status: {rdata['status']}")
                
                rid = input("Enter Room ID: ")
                protocol.send_json(sock, {"command": "join_room", "room_id": rid})
                res = protocol.recv_json(sock)
                if not res: break

                if res["status"] == "success":
                    print("Joined room. Waiting for game to start...")
                    wait_for_game_start(sock, rid)
                else:
                    print("Failed:", res.get("msg"))

            elif choice == "5":
                g = input("Game Name: ")
                s = input("Score (1-5): ")
                c = input("Comment: ")
                protocol.send_json(sock, {"command": "rate_game", "game": g, "score": s, "comment": c})
                protocol.recv_json(sock)
                print("Thanks for feedback!")

            elif choice == "6":
                break
        except Exception as e:
            print(f"Connection error (Logged out?): {e}")
            break

def wait_for_game_start(sock, room_id):
    """輪詢 Server 查詢房間狀態"""
    while True:
        try:
            protocol.send_json(sock, {"command": "check_room_status", "room_id": room_id})
            res = protocol.recv_json(sock)
            if not res: return

            room_data = res.get("room_data", {})
            
            status = room_data.get("status")
            if status == "PLAYING":
                game_port = room_data["port"]
                print(f"\n>>> GAME STARTING ON PORT {game_port} <<<")
                
                game_script = "rps.py" 
                local_game_path = os.path.join(DOWNLOAD_DIR, game_script)
                
                if not os.path.exists(local_game_path):
                    print(f"Error: Game file {game_script} not found in {DOWNLOAD_DIR}. Please download first!")
                    return

                print("Launching game client...")
                try:
                    subprocess.call([sys.executable, local_game_path, "client", SERVER_IP, str(game_port)])
                except Exception as e:
                    print(f"Failed to launch game: {e}")
                
                print("\nGame finished. Returning to Lobby.")
                break
            
            time.sleep(1)
            print(".", end="", flush=True)
        except:
            print("Connection lost.")
            break

if __name__ == "__main__":
    main()