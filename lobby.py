# lobby.py
import socket
import threading
import subprocess
import os
import random
import json
import protocol
import sys
import config
import time

# 檔案路徑
STORAGE_DIR = "server_storage"
DB_FILE = "server_db.json"
if not os.path.exists(STORAGE_DIR): os.makedirs(STORAGE_DIR)

# Global Data
games = {}
users = { "dev": {}, "player": {} }
rooms = {} 

# 用於處理重複登入
active_sessions = {}
session_lock = threading.Lock()

HOST = "0.0.0.0"
PORT = config.SERVER_PORT 

# 載入資料庫
def load_db():
    global games, users
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, 'r') as f:
                data = json.load(f)
                games.update(data.get("games", {}))
                u_data = data.get("users", {})
                users["dev"].update(u_data.get("dev", {}))
                users["player"].update(u_data.get("player", {}))
                print("[System] Database loaded.")
        except:
            print("[System] Database load error, starting fresh.")

# 儲存資料庫
def save_db():
    with open(DB_FILE, 'w') as f:
        json.dump({"games": games, "users": users}, f, indent=4)
# 發現遊戲結束，則刪除房間
def monitor_game_processes():
    print("[System] Room Monitor Started.")
    while True:
        try:
            time.sleep(1)
            for rid in list(rooms.keys()):
                room = rooms.get(rid)
                if not room: continue
                if room["status"] == "PLAYING" and room.get("proc"):
                    exit_code = room["proc"].poll()
                    if exit_code is not None:
                        print(f"[System] Game in Room {rid} finished. Deleting room.")
                        try: room["proc"].wait()
                        except: pass
                        del rooms[rid]
        except Exception as e:
            print(f"[System] Monitor Error: {e}")


# 當使用者斷線或登出時呼叫此函式。
def cleanup_user_from_rooms(username):
    if not username: return
    for rid in list(rooms.keys()):
        room = rooms.get(rid)
        if not room: continue

        if username in room["players"]:
            print(f"[Room] Removing {username} from Room {rid}")
            try: room["players"].remove(username)
            except: pass
            
            # 若遊戲正在進行中有人斷線
            if room["status"] == "PLAYING":
                print(f"[Room] Room {rid} aborted (Disconnect).")
                if room.get("proc"):
                    try:
                        room["proc"].terminate()
                        room["proc"].wait()
                    except: pass
                del rooms[rid]
            # 若房間沒人
            elif len(room["players"]) == 0:
                print(f"[Room] Room {rid} deleted (Empty).")
                del rooms[rid]
# 處理單一用戶連線
def handle_client(conn, addr):
    print(f"Connected by {addr}")
    current_user = None
    current_role = None 
    
    try:
        while True:
            req = protocol.recv_json(conn)
            if not req: break
            
            cmd = req.get("command")
            
            # 註冊與登入
            if cmd == "register":
                u = req["username"]; p = req["password"]; role = req["role"]
                if role not in users:
                    protocol.send_json(conn, {"status": "fail", "msg": "Invalid role"})
                elif u in users[role]:
                    protocol.send_json(conn, {"status": "fail", "msg": "User exists"})
                else:
                    users[role][u] = p; save_db()
                    protocol.send_json(conn, {"status": "success", "msg": "Registered"})

            elif cmd == "login":
                u = req["username"]; 
                p = req["password"]; 
                role = req["role"]
                if role in users and users[role].get(u) == p:
                    with session_lock:
                        key = (role, u)
                        if key in active_sessions:
                            old_conn = active_sessions[key]
                            try: old_conn.shutdown(socket.SHUT_RDWR)
                            except: pass
                            try: old_conn.close()
                            except: pass
                        
                        active_sessions[key] = conn
                        current_user = u; current_role = role
                    protocol.send_json(conn, {"status": "success", "msg": f"Welcome {u}"})
                else:
                    protocol.send_json(conn, {"status": "fail", "msg": "Invalid credentials"})

            # 開發者功能
            elif cmd == "upload_game":
                if current_role != "dev": 
                    protocol.send_json(conn, {"status": "fail", "msg": "Denied"})
                    continue
                
                meta = req["metadata"]
                game_name = meta["name"]

                if game_name in games:
                    original_author = games[game_name]["author"]
                    if original_author != current_user:
                        print(f"[Auth] {current_user} tried to overwrite {game_name} owned by {original_author}")
                        protocol.send_json(conn, {
                            "status": "fail", 
                            "msg": f"Permission Denied: 此遊戲由 {original_author} 擁有，您無法修改。"
                        })
                        continue 

                protocol.send_json(conn, {"status": "ready_to_receive"})
                fpath = protocol.recv_file(conn, STORAGE_DIR)
                
                old_ratings = games.get(game_name, {}).get("ratings", [])
                
                games[game_name] = {
                    "version": meta["version"], 
                    "desc": meta["desc"],
                    "filename": os.path.basename(fpath), 
                    "author": current_user,
                    "ratings": old_ratings
                }
                save_db()
                protocol.send_json(conn, {"status": "success", "msg": "Uploaded"})

            elif cmd == "delete_game":
                if current_role != "dev": continue
                gname = req["name"]
                
                if gname in games:
                    original_author = games[gname]["author"]
                    if original_author != current_user:
                        protocol.send_json(conn, {
                            "status": "fail", 
                            "msg": f"Permission Denied: 您不是 {gname} 的作者 ({original_author})。"
                        })
                    else:
                        del games[gname]
                        save_db()
                        protocol.send_json(conn, {"status": "success", "msg": "Deleted"})
                else: 
                    protocol.send_json(conn, {"status": "fail", "msg": "Not found"})

            elif cmd == "list_games":
                out = {}
                for k,v in games.items():
                    rs = v.get("ratings", [])
                    avg = sum(r['score'] for r in rs)/len(rs) if rs else 0
                    latest_comments = rs[-10:][::-1]
                    out[k] = {
                        "version": v["version"], 
                        "desc": v["desc"], 
                        "author": v["author"], 
                        "rating_avg": f"{avg:.1f} ({len(rs)})",
                        "comments": latest_comments
                    }
                protocol.send_json(conn, {"status": "success", "games": out})

            elif cmd == "download_game":
                if req["name"] in games:
                    path = os.path.join(STORAGE_DIR, games[req["name"]]["filename"])
                    if os.path.exists(path):
                        protocol.send_json(conn, {"status": "success", "found": True})
                        protocol.send_file(conn, path)
                    else: protocol.send_json(conn, {"status": "fail", "msg": "File missing"})
                else: protocol.send_json(conn, {"status": "fail", "msg": "Not found"})

            # 房間與遊戲管理
            elif cmd == "create_room":
                if req["game_name"] not in games:
                    protocol.send_json(conn, {"status": "fail", "msg": "Game not found"})
                    continue
                rid = str(random.randint(1000, 9999))
                rooms[rid] = {"game": req["game_name"], "players": [current_user], "status": "WAITING", "proc": None}
                print(f"[Room] {rid} created by {current_user}")
                protocol.send_json(conn, {"status": "success", "room_id": rid})

            elif cmd == "list_rooms":
                valid = {}
                for rid, r in rooms.items():
                    if r["status"] != "ENDED":
                        valid[rid] = {k:v for k,v in r.items() if k != "proc"}
                protocol.send_json(conn, {"status": "success", "rooms": valid})

            elif cmd == "join_room":
                rid = req["room_id"]
                if rid in rooms and rooms[rid]["status"] == "WAITING":
                    if current_user in rooms[rid]["players"]:
                        protocol.send_json(conn, {"status": "fail", "msg": "Already joined"})
                        continue
                    rooms[rid]["players"].append(current_user)
                    protocol.send_json(conn, {"status": "success", "msg": "Joined"})

                    if len(rooms[rid]["players"]) == 2:
                        rooms[rid]["status"] = "PLAYING"
                        gp = random.randint(20000, 30000)
                        rooms[rid]["port"] = gp
                        gfile = games[rooms[rid]["game"]]["filename"]
                        gpath = os.path.join(STORAGE_DIR, gfile)
                        print(f"[Room {rid}] Launching Server on port {gp}")
                        rooms[rid]["proc"] = subprocess.Popen([sys.executable, gpath, "server", str(gp)])
                else:
                    protocol.send_json(conn, {"status": "fail", "msg": "Room invalid"})

            elif cmd == "check_room_status":
                rid = req["room_id"]
                if rid in rooms:
                    rd = {k:v for k,v in rooms[rid].items() if k != "proc"}
                    protocol.send_json(conn, {"status": "success", "room_data": rd})
                else:
                    protocol.send_json(conn, {"status": "fail"})

            elif cmd == "rate_game":
                g = req["game"]
                if g in games:
                    if "ratings" not in games[g]: games[g]["ratings"] = []
                    games[g]["ratings"].append({"user": current_user, "score": int(req["score"]), "comment": req["comment"]})
                    save_db()
                protocol.send_json(conn, {"status": "success"})

    except Exception as e:
        print(f"Connection lost with {addr}: {e}")
    # 處理當 Client 斷線
    finally:
        if current_user:
            cleanup_user_from_rooms(current_user)
            with session_lock:
                key = (current_role, current_user)
                if active_sessions.get(key) == conn:
                    del active_sessions[key]
                    print(f"[System] User {current_user} logged out cleanly.")
        try: conn.close()
        except: pass

if __name__ == "__main__":
    load_db()
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"Lobby Server running on {HOST}:{PORT}")
    
    threading.Thread(target=monitor_game_processes, daemon=True).start()
    
    while True:
        conn, addr = server.accept()
        threading.Thread(target=handle_client, args=(conn, addr)).start()