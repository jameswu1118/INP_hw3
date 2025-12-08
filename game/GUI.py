# GUI.py
import sys
import socket
import threading
import time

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
        print("[Game Server] Waiting for 2 players", flush=True)
        
        # 等待兩位玩家連線
        while len(players) < 2:
            conn, addr = server.accept()
            print(f"[Game Server] Connection from {addr}", flush=True)
            
            try:
                name = conn.recv(1024).decode().strip()
                if not name: name = f"Player{len(players)+1}"
                player_names.append(name)
                print(f"[Game Server] Player joined: {name}", flush=True)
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
                print(f"[Game Server] {player_names[idx]} played {data}", flush=True)
            except:
                moves.append("quit")
        
        # 判定輸贏
        p1_move = moves[0]
        p2_move = moves[1]
        name1 = player_names[0]
        name2 = player_names[1]
        
        res = f"{name1}:{p1_move} vs {name2}:{p2_move}\n"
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

# 提供視窗介面，讓玩家進行連線與出拳
class RPSClientGUI:
    def __init__(self, server_ip, server_port, username):
        global tk, messagebox
        import tkinter as tk
        from tkinter import messagebox

        self.server_ip = server_ip
        self.server_port = int(server_port)
        self.username = username
        self.sock = None
        
        # 初始化視窗
        self.root = tk.Tk()
        self.root.title(f"RPS Battle - {self.username}")
        self.root.geometry("400x450")
        
        # 標題與狀態
        tk.Label(self.root, text="= 猜拳對戰 =", font=("Arial", 20, "bold")).pack(pady=15)
        self.lbl_status = tk.Label(self.root, text="正在連線至遊戲伺服器...", font=("Arial", 12), fg="blue")
        self.lbl_status.pack(pady=10)
        
        # 建立出拳按鈕
        self.btn_frame = tk.Frame(self.root)
        self.btn_frame.pack(pady=20)
        
        self.btn_r = tk.Button(self.btn_frame, text="✊\n石頭", font=("Arial", 16), bg="#ffcccc", width=8, height=3,
                               command=lambda: self.send_move("R"))
        self.btn_r.grid(row=0, column=0, padx=5)
        
        self.btn_p = tk.Button(self.btn_frame, text="✋\n布", font=("Arial", 16), bg="#ccffcc", width=8, height=3,
                               command=lambda: self.send_move("P"))
        self.btn_p.grid(row=0, column=1, padx=5)
        
        self.btn_s = tk.Button(self.btn_frame, text="✌️\n剪刀", font=("Arial", 16), bg="#ccccff", width=8, height=3,
                               command=lambda: self.send_move("S"))
        self.btn_s.grid(row=0, column=2, padx=5)
        
        # 初始狀態鎖定按鈕
        self.toggle_buttons(False)
        
        threading.Thread(target=self.network_thread, daemon=True).start()
        # 當視窗被關閉時的處理
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.mainloop()

    # 開始或停用所有按鈕
    def toggle_buttons(self, state):
        s = "normal" if state else "disabled"
        self.btn_r.config(state=s)
        self.btn_p.config(state=s)
        self.btn_s.config(state=s)
    
    # 發送出拳動作給 Server
    def send_move(self, move):
        if self.sock:
            try:
                self.sock.sendall(move.encode())
                move_map = {"R": "石頭", "P": "布", "S": "剪刀"}
                self.lbl_status.config(text=f"你出了: {move_map.get(move)}\n等待對手...", fg="orange")
                self.toggle_buttons(False)
            except:
                messagebox.showerror("Error", "Send failed")
                self.root.destroy()

    def network_thread(self):
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((self.server_ip, self.server_port))
            
            self.sock.sendall(self.username.encode())
            
            self.sock.recv(1024)
            self.root.after(0, lambda: self.lbl_status.config(text="連線成功！等待對手加入...", fg="gray"))
            
            start_msg = self.sock.recv(1024).decode()
            if "START" in start_msg:
                self.root.after(0, lambda: self.lbl_status.config(text="遊戲開始！請出拳！", fg="red"))
                self.root.after(0, lambda: self.toggle_buttons(True))
            
            result_msg = self.sock.recv(1024).decode()
            self.root.after(0, lambda: self.show_result(result_msg))
            
        except Exception as e:
            print(f"Network Error: {e}")
            try: self.root.after(0, lambda: self.lbl_status.config(text="連線中斷", fg="red"))
            except: pass

    # 顯示遊戲結果
    def show_result(self, result):
        messagebox.showinfo("遊戲結果", result)
        self.root.destroy()

    # 關閉視窗時
    def on_close(self):
        if self.sock: 
            try: self.sock.close()
            except: pass
        self.root.destroy()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python rps.py [server|client] [args...]")
        exit()

    mode = sys.argv[1]
    
    if mode == 'server':
        game_server(sys.argv[2])
    elif mode == 'client':
        user_name = sys.argv[4] if len(sys.argv) > 4 else "UnknownPlayer"
        RPSClientGUI(sys.argv[2], sys.argv[3], user_name)