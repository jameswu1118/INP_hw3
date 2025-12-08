# CLI.py
import sys
import socket
import time
import os

# Lobby Server 啟動，負責協調兩位玩家的對戰流程
def game_server(port):
    print(f"[Game Server] Listening on port {port}", flush=True)
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server.bind(("0.0.0.0", int(port)))
        server.listen(2)
        
        players = []
        player_names = []
        
        print("[Game Server] Waiting for 2 players...", flush=True)
        
        # 等待兩位玩家連線
        while len(players) < 2:
            conn, addr = server.accept()
            print(f"[Game Server] Connection from {addr}", flush=True)
            
            try:
                username = conn.recv(1024).decode().strip()
                if not username: username = f"Player{len(players)+1}"
                player_names.append(username)
                print(f"[Game Server] Joined: {username}", flush=True)
            except:
                player_names.append(f"Player{len(players)+1}")

            conn.sendall(f"WELCOME {player_names[-1]}\n".encode())
            players.append(conn)
        
        # 遊戲開始
        time.sleep(0.5)
        for p in players: 
            p.sendall(b"START\n")
        # 接收玩家出拳
        moves = [] 
        for idx, p in enumerate(players):
            try:
                data = p.recv(1024).decode().strip()
                moves.append(data)
                print(f"[Game Server] {player_names[idx]} moved: {data}", flush=True)
            except:
                moves.append("quit")
        # 判定輸贏
        p1_move = moves[0]
        p2_move = moves[1]
        name1 = player_names[0]
        name2 = player_names[1]
        
        res = f"{name1}({p1_move}) vs {name2}({p2_move})\n"
        
        if p1_move == "quit" or p2_move == "quit": 
            res += "Disconnect."
        elif p1_move == p2_move: 
            res += "DRAW"
        elif (p1_move=="R" and p2_move=="S") or (p1_move=="S" and p2_move=="P") or (p1_move=="P" and p2_move=="R"):
            res += f"{name1} Wins!"
        else:
            res += f"{name2} Wins!"
        
        # 發送結果並結束
        for p in players: 
            try:
                p.sendall((res).encode())
                p.close()
            except: pass
            
    except Exception as e:
        print(f"[Game Server] Error: {e}")
    finally:
        server.close()
        print("[Game Server] Game Over.", flush=True)

# 提供終端機介面，讓玩家輸入文字進行對戰
def game_client(ip, port, username):
    print(f"=== CLI Game ===")
    print(f"User: {username}")
    print(f"Connecting to {ip}:{port}...")
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((ip, int(port)))
        
        sock.sendall(username.encode())
        
        msg = sock.recv(1024).decode()
        print(f"Server: {msg.strip()}")
        print("Waiting for opponent...")
        
        start = sock.recv(1024).decode()
        if "START" in start:
            print("\n GAME START! ")
            while True:
                move = input("Enter Move (R/P/S): ").strip().upper()
                if move in ['R', 'P', 'S']:
                    break
                print("Invalid input. Please enter R, P, or S.")
            
            sock.sendall(move.encode())
            print("Move sent! Waiting for result...")
            
            res = sock.recv(1024).decode()
            print("\n" + "="*30)
            print(f"RESULT: {res.strip()}")
            print("="*30 + "\n")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'sock' in locals(): sock.close()
        input("Press Enter to exit...")
        
if __name__ == "__main__":
    if len(sys.argv) < 2: exit()

    mode = sys.argv[1]
    
    if mode == 'server':
        game_server(sys.argv[2])
    elif mode == 'client':
        u_name = sys.argv[4] if len(sys.argv) > 4 else "Unknown"
        game_client(sys.argv[2], sys.argv[3], u_name)