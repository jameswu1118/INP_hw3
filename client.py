# client.py
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import socket
import protocol
import os
import sys
import subprocess
import config

# 設定連線資訊
SERVER_IP = config.SERVER_HOST
PORT = config.SERVER_PORT
DOWNLOAD = "downloads"

# 顏色設定
THEMES = {
    "dark": {
        "bg": "#1e1e1e", "panel": "#252526", "fg": "#d4d4d4", "heading": "#ffffff",
        "input_bg": "#3c3c3c", "input_fg": "#ffffff", "btn_bg": "#0e639c", "btn_fg": "#ffffff",
        "btn_active": "#1177bb", "success": "#4ec9b0", "error": "#f48771",
        "tree_bg": "#2d2d2d", "tree_fg": "#d4d4d4", "tree_sel": "#094771"
    },
    "light": {
        "bg": "#f3f3f3", "panel": "#ffffff", "fg": "#333333", "heading": "#000000",
        "input_bg": "#ffffff", "input_fg": "#000000", "btn_bg": "#007acc", "btn_fg": "#ffffff",
        "btn_active": "#0098ff", "success": "#008000", "error": "#cd3131",
        "tree_bg": "#ffffff", "tree_fg": "#000000", "tree_sel": "#cce8ff"
    }
}

# 字體設定
FONTS = {
    "h1": ("Segoe UI", 20, "bold"), "h2": ("Segoe UI", 14, "bold"),
    "body": ("Segoe UI", 11), "small": ("Segoe UI", 9), "code": ("Consolas", 10)
}

# 初始化程式
class GameStoreApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Game Store System (Final)")
        self.root.geometry("800x650") 
        
        self.sock = None
        self.username = None
        self.role = None
        self.download_dir = None
        
        self.is_dark = True
        self.colors = THEMES["dark"]
        
        self.setup_styles()
        self.apply_theme_to_root()
        self.connect_server()
        
        self.show_login_frame()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def toggle_theme(self):
        self.is_dark = not self.is_dark
        self.colors = THEMES["dark"] if self.is_dark else THEMES["light"]
        self.setup_styles()
        self.apply_theme_to_root()
        if hasattr(self, 'current_view'):
            self.current_view()

    def apply_theme_to_root(self):
        self.root.configure(bg=self.colors["bg"])

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview", background=self.colors["tree_bg"], foreground=self.colors["tree_fg"], fieldbackground=self.colors["tree_bg"], font=FONTS["body"], rowheight=30)
        style.map("Treeview", background=[('selected', self.colors["tree_sel"])])
        style.configure("Treeview.Heading", background=self.colors["panel"], foreground=self.colors["fg"], font=FONTS["small"])
        style.configure("Vertical.TScrollbar", background=self.colors["panel"], troughcolor=self.colors["bg"])

    def create_btn(self, parent, text, cmd, bg=None, fg=None, width=None):
        btn_bg = bg if bg else self.colors["btn_bg"]
        btn_fg = fg if fg else self.colors["btn_fg"]
        btn = tk.Button(parent, text=text, command=cmd, bg=btn_bg, fg=btn_fg, font=FONTS["body"], activebackground=self.colors["btn_active"], activeforeground=btn_fg, relief="flat", cursor="hand2", width=width)
        if not width: btn.config(padx=15, pady=5)
        return btn

    def create_entry(self, parent, show=None):
        return tk.Entry(parent, show=show, bg=self.colors["input_bg"], fg=self.colors["input_fg"], insertbackground=self.colors["fg"], font=FONTS["body"], relief="flat", highlightthickness=1, highlightbackground=self.colors["fg"], highlightcolor=self.colors["btn_bg"])

    def add_theme_switch(self, parent):
        txt = "☀ Light" if self.is_dark else "☾ Dark"
        btn = tk.Button(parent, text=txt, command=self.toggle_theme, bg=self.colors["bg"], fg=self.colors["fg"], font=FONTS["small"], bd=0, cursor="hand2", activebackground=self.colors["bg"])
        btn.place(relx=1.0, x=-10, y=10, anchor="ne")
    # 建立 TCP 連線至 Server
    def connect_server(self):
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((SERVER_IP, PORT))
        except Exception as e:
            messagebox.showerror("Connection Error", f"無法連線至伺服器: {e}")
            self.root.destroy()
    # 關閉 Socket 連線
    def on_close(self):
        if self.sock: 
            try: self.sock.close()
            except: pass
        self.root.destroy()

    def clear_frame(self):
        for w in self.root.winfo_children(): w.destroy()
    # 顯示登入與註冊介面
    def show_login_frame(self):
        self.current_view = self.show_login_frame
        self.clear_frame()
        self.add_theme_switch(self.root)
        card = tk.Frame(self.root, bg=self.colors["panel"], padx=40, pady=40)
        card.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(card, text="Game Store Login", font=FONTS["h1"], bg=self.colors["panel"], fg=self.colors["heading"]).pack(pady=(0, 20))
        
        tk.Label(card, text="Username", font=FONTS["small"], bg=self.colors["panel"], fg=self.colors["fg"]).pack(anchor="w")
        self.e_user = self.create_entry(card); self.e_user.pack(fill="x", pady=(5, 15))
        self.e_user.insert(0, "")
        
        tk.Label(card, text="Password", font=FONTS["small"], bg=self.colors["panel"], fg=self.colors["fg"]).pack(anchor="w")
        self.e_pwd = self.create_entry(card, show="*"); self.e_pwd.pack(fill="x", pady=(5, 15))
        self.e_pwd.insert(0, "")

        tk.Label(card, text="Role", font=FONTS["small"], bg=self.colors["panel"], fg=self.colors["fg"]).pack(anchor="w")
        self.v_role = tk.StringVar(value="player")
        role_frame = tk.Frame(card, bg=self.colors["panel"]); role_frame.pack(fill="x", pady=(5, 20))
        for text, val in [("Player", "player"), ("Developer", "dev")]:
            tk.Radiobutton(role_frame, text=text, variable=self.v_role, value=val, bg=self.colors["panel"], fg=self.colors["fg"], selectcolor=self.colors["bg"], activebackground=self.colors["panel"], font=FONTS["body"]).pack(side="left", padx=(0, 10))

        btn_frame = tk.Frame(card, bg=self.colors["panel"]); btn_frame.pack(fill="x")
        self.create_btn(btn_frame, "Login", self.do_login, width=12).pack(side="left", padx=(0, 10))
        self.create_btn(btn_frame, "Register", self.do_register, bg=self.colors["bg"], width=12).pack(side="left")
    # 處理登入，發送帳密給 Server 驗證
    def do_login(self):
        u = self.e_user.get(); p = self.e_pwd.get(); r = self.v_role.get()
        if not u or not p: return
        try:
            protocol.send_json(self.sock, {"command":"login", "username":u, "password":p, "role":r})
            res = protocol.recv_json(self.sock)
            if res["status"] == "success":
                self.username = u; self.role = r
                self.download_dir = os.path.join(DOWNLOAD, u)
                if not os.path.exists(self.download_dir): os.makedirs(self.download_dir)
                messagebox.showinfo("Success", res["msg"])
                self.show_main_menu()
            else: messagebox.showerror("Error", res["msg"])
        except Exception as e: messagebox.showerror("Error", str(e))
    # 處理登入，發送帳密給 Server 驗證
    def do_register(self):
        u = self.e_user.get(); p = self.e_pwd.get(); r = self.v_role.get()
        if not u or not p: return
        try:
            protocol.send_json(self.sock, {"command":"register", "username":u, "password":p, "role":r})
            res = protocol.recv_json(self.sock)
            messagebox.showinfo("Register", res["msg"])
        except Exception as e: messagebox.showerror("Error", str(e))
    # 顯示主功能選單
    def show_main_menu(self):
        self.current_view = self.show_main_menu
        self.clear_frame()
        self.add_theme_switch(self.root)
        container = tk.Frame(self.root, bg=self.colors["bg"]); container.pack(expand=True)
        header = tk.Frame(container, bg=self.colors["bg"]); header.pack(pady=(0, 30))
        tk.Label(header, text=f"Hi, {self.username}", font=FONTS["h1"], bg=self.colors["bg"], fg=self.colors["heading"]).pack()
        tk.Label(header, text=("Developer" if self.role=="dev" else "Player"), font=FONTS["body"], bg=self.colors["bg"], fg=self.colors["success"]).pack()
        btn_grid = tk.Frame(container, bg=self.colors["bg"]); btn_grid.pack()
        items = [("瀏覽/評分", self.show_browse), ("安裝遊戲", self.show_install), ("遊玩大廳", self.show_lobby), ("作者模式", self.show_dev), ("離開", self.on_close)]
        for i, (t, c) in enumerate(items):
            b = self.create_btn(btn_grid, t, c, width=20)
            b.config(height=3)
            b.grid(row=i//2, column=i%2, padx=10, pady=10)

    def back(self): 
        self.show_main_menu()

    # 瀏覽遊戲
    def show_browse(self):
        self.current_view = self.show_browse
        self.clear_frame()
        self.add_theme_switch(self.root)
        main_layout = tk.Frame(self.root, bg=self.colors["bg"], padx=20, pady=20); main_layout.pack(fill="both", expand=True)
        header = tk.Frame(main_layout, bg=self.colors["bg"]); header.pack(fill="x", pady=(0, 10))
        tk.Label(header, text="瀏覽遊戲", font=FONTS["h2"], bg=self.colors["bg"], fg=self.colors["heading"]).pack(side="left")
        self.create_btn(header, "返回", self.back, bg=self.colors["panel"], fg=self.colors["fg"]).pack(side="right")
        paned = tk.PanedWindow(main_layout, orient=tk.VERTICAL, bg=self.colors["bg"], sashwidth=6, sashrelief="flat"); paned.pack(fill="both", expand=True)
        top_f = tk.Frame(paned, bg=self.colors["bg"]); paned.add(top_f, height=300)
        cols = ("遊戲名稱", "版本", "作者", "評分", "遊戲說明")
        tv = ttk.Treeview(top_f, columns=cols, show="headings")
        for c in cols: tv.heading(c, text=c)
        sc = ttk.Scrollbar(top_f, orient="vertical", command=tv.yview); tv.configure(yscrollcommand=sc.set)
        sc.pack(side="right", fill="y"); tv.pack(side="left", fill="both", expand=True)
        
        self.games_cache = {}
        try:
            protocol.send_json(self.sock, {"command":"list_games"})
            res = protocol.recv_json(self.sock)
            if res["status"] == "success":
                self.games_cache = res["games"]
                for n, d in res["games"].items(): tv.insert("", "end", values=(n, d['version'], d['author'], d['rating_avg'], d['desc']))
        except: messagebox.showerror("Err", "Fetch failed")

        bot_f = tk.LabelFrame(paned, text="詳細資訊與留言", bg=self.colors["bg"], fg=self.colors["heading"], font=FONTS["h2"], padx=10, pady=10); paned.add(bot_f)
        txt = tk.Text(bot_f, font=FONTS["code"], bg=self.colors["input_bg"], fg=self.colors["input_fg"], state="disabled", wrap="word", bd=0, padx=10, pady=10); txt.pack(fill="both", expand=True)

        # 顯示詳細資訊與留言
        def on_select(e):
            sel = tv.selection()
            if not sel: return
            gn = tv.item(sel[0], "values")[0]
            if gn in self.games_cache:
                d = self.games_cache[gn]
                
                comments = d.get('comments', [])
                
                content = f"【遊戲】: {gn}\n【作者】: {d['author']}\n【評分】: {d['rating_avg']}\n【簡介】: {d['desc']}\n" + "-"*40 + "\n【最新留言】:\n"
                
                if not comments: 
                    content += "(尚無留言)\n"
                else:
                    for i, c in enumerate(comments): 
                        content += f"#{i+1} [{c['user']}] 給分:{c['score']} -> {c['comment']}\n"
                
                txt.config(state="normal"); txt.delete("1.0", "end"); txt.insert("1.0", content); txt.config(state="disabled")
                
        tv.bind("<<TreeviewSelect>>", on_select)

        # 右鍵點擊評分
        def rate(e):
            item = tv.selection()
            if not item: return
            gn = tv.item(item, "values")[0]
            top = tk.Toplevel(self.root); top.title("Rate Game"); top.configure(bg=self.colors["panel"])
            tk.Label(top, text=f"評分: {gn}", font=FONTS["h2"], bg=self.colors["panel"], fg=self.colors["heading"]).pack(pady=10)
            tk.Label(top, text="分數 (1-5):", bg=self.colors["panel"], fg=self.colors["fg"]).pack()
            se = self.create_entry(top); se.pack(pady=5)
            tk.Label(top, text="留言:", bg=self.colors["panel"], fg=self.colors["fg"]).pack()
            ce = self.create_entry(top); ce.pack(pady=5)
            def send():
                val = se.get()
                if not val.isdigit() or not (1 <= int(val) <= 5): messagebox.showwarning("提示", "評分必須介於 1 到 5 之間！"); return
                protocol.send_json(self.sock, {"command":"rate_game", "game":gn, "score":val, "comment":ce.get()})
                protocol.recv_json(self.sock); messagebox.showinfo("OK", "Rated!"); top.destroy(); self.show_browse()
            self.create_btn(top, "送出", send).pack(pady=15)
        tv.bind("<Button-3>", rate)
        if sys.platform=='darwin': tv.bind("<Button-2>", rate)
        lbl_hint = tk.Label(top_f, text="* 右鍵點擊遊戲可進行評分", bg=self.colors["bg"], fg=self.colors["fg"], font=FONTS["small"])
        lbl_hint.pack(side="bottom", anchor="w")
    # 安裝遊戲
    def show_install(self):
        self.current_view = self.show_install
        self.clear_frame()
        self.add_theme_switch(self.root)
        main = tk.Frame(self.root, bg=self.colors["bg"], padx=20, pady=20); main.pack(fill="both", expand=True)
        header = tk.Frame(main, bg=self.colors["bg"]); header.pack(fill="x", pady=(0, 10))
        tk.Label(header, text="安裝與更新", font=FONTS["h2"], bg=self.colors["bg"], fg=self.colors["heading"]).pack(side="left")
        self.create_btn(header, "返回", self.back, bg=self.colors["panel"], fg=self.colors["fg"]).pack(side="right")
        lb = tk.Listbox(main, bg=self.colors["input_bg"], fg=self.colors["input_fg"], font=FONTS["body"], bd=0, highlightthickness=1, highlightbackground=self.colors["fg"], selectbackground=self.colors["tree_sel"]); lb.pack(fill="both", expand=True, pady=10)
        protocol.send_json(self.sock, {"command":"list_games"}); res = protocol.recv_json(self.sock); gmap = {}
        if res["status"] == "success":
            for n, d in res["games"].items(): txt = f"{n} (最新版本: v{d['version']})"; lb.insert("end", txt); gmap[txt] = n
        # 執行下載
        def dl():
            sel = lb.curselection()
            if not sel: return
            gn = gmap[lb.get(sel[0])]
            protocol.send_json(self.sock, {"command":"download_game", "name":gn})
            r = protocol.recv_json(self.sock)
            if r["status"] == "success": protocol.recv_file(self.sock, self.download_dir); messagebox.showinfo("OK", f"{gn} 下載成功！\n路徑: {self.download_dir}")
            else: messagebox.showerror("Err", r["msg"])
        self.create_btn(main, "下載選取的遊戲", dl).pack(pady=5)
    # 遊戲大廳
    def show_lobby(self):
        self.current_view = self.show_lobby
        self.clear_frame()
        self.add_theme_switch(self.root)
        main = tk.Frame(self.root, bg=self.colors["bg"], padx=20, pady=20); main.pack(fill="both", expand=True)
        header = tk.Frame(main, bg=self.colors["bg"]); header.pack(fill="x", pady=(0, 10))
        tk.Label(header, text="遊戲大廳", font=FONTS["h2"], bg=self.colors["bg"], fg=self.colors["heading"]).pack(side="left")
        act = tk.Frame(header, bg=self.colors["bg"]); act.pack(side="right")
        self.create_btn(act, "建立房間", lambda: self.lobby_action("create"), bg=self.colors["success"]).pack(side="left", padx=5)
        self.create_btn(act, "加入房間", lambda: self.lobby_action("join")).pack(side="left", padx=5)
        self.create_btn(act, "返回", self.back, bg=self.colors["panel"], fg=self.colors["fg"]).pack(side="left", padx=5)
        cols = ("ID", "Game", "Players", "Status")
        self.tv_room = ttk.Treeview(main, columns=cols, show="headings")
        for c in cols: self.tv_room.heading(c, text=c); self.tv_room.column(c, width=100, anchor="center")
        self.tv_room.pack(fill="both", expand=True)
        # 重新整理房間列表
        def ref():
            for i in self.tv_room.get_children(): self.tv_room.delete(i)
            protocol.send_json(self.sock, {"command":"list_rooms"})
            r = protocol.recv_json(self.sock)
            if r["status"] == "success":
                for rid, rd in r["rooms"].items(): self.tv_room.insert("", "end", values=(rid, rd['game'], f"{len(rd['players'])}/2", rd['status']))
        self.create_btn(main, "重新整理列表", ref, bg=self.colors["panel"], fg=self.colors["fg"]).pack(pady=10)
        ref()
    # 處理建立或加入房間
    def lobby_action(self, action):
        if action == "create":
            gn = simpledialog.askstring("Create", "輸入遊戲名稱:")
            if not gn: return
            if not self.check_installed(gn): return
            protocol.send_json(self.sock, {"command":"create_room", "game_name":gn})
            r = protocol.recv_json(self.sock)
            if r["status"] == "success": self.wait_room(r["room_id"], gn)
            else: messagebox.showerror("Err", r["msg"])
        elif action == "join":
            sel = self.tv_room.selection()
            if not sel: messagebox.showwarning("提示", "請先選擇一個房間"); return
            rid = self.tv_room.item(sel, "values")[0]; gn = self.tv_room.item(sel, "values")[1]
            if not self.check_installed(gn): return
            protocol.send_json(self.sock, {"command":"join_room", "room_id":rid})
            r = protocol.recv_json(self.sock)
            if r["status"] == "success": self.wait_room(rid, gn)
            else: messagebox.showerror("Err", r["msg"])
    # 檢查本地是否已有該遊戲檔案
    def check_installed(self, gn):
        p1 = os.path.join(self.download_dir, f"{gn}.py"); p2 = os.path.join(self.download_dir, "")
        if not os.path.exists(p1) and not os.path.exists(p2):
            messagebox.showwarning("Err", f"尚未安裝 {gn}，請先下載！"); return False
        return True
    # 等待室畫面
    def wait_room(self, rid, gn):
        self.current_view = lambda: self.wait_room(rid, gn)
        self.clear_frame()
        self.add_theme_switch(self.root)
        card = tk.Frame(self.root, bg=self.colors["panel"], padx=40, pady=40); card.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(card, text=f"Waiting in Room {rid}", font=FONTS["h1"], bg=self.colors["panel"], fg=self.colors["heading"]).pack()
        tk.Label(card, text=f"Game: {gn}", font=FONTS["h2"], bg=self.colors["panel"], fg=self.colors["fg"]).pack(pady=10)
        status_lbl = tk.Label(card, text="等待其他玩家加入...", font=FONTS["body"], bg=self.colors["panel"], fg=self.colors["success"]); status_lbl.pack(pady=20)
        def poll():
            try:
                protocol.send_json(self.sock, {"command":"check_room_status", "room_id":rid})
                r = protocol.recv_json(self.sock)
                if not r: messagebox.showerror("Err", "與伺服器斷線"); self.root.destroy(); return
                if r["status"] == "fail": messagebox.showerror("Err", "房間已關閉"); self.show_lobby(); return
                if r["room_data"]["status"] == "PLAYING":
                    status_lbl.config(text="遊戲開始！正在啟動...", fg=self.colors["success"])
                    self.launch_game(gn, r["room_data"]["port"])
                    self.show_main_menu()
                else: self.root.after(1000, poll)
            except: self.root.destroy()
        poll()
    # 啟動遊戲 Client
    def launch_game(self, gn, port):
        script = f"{gn}.py"; 
        if gn == "rps": script = "rps.py"
        path = os.path.abspath(os.path.join(self.download_dir, script))
        if not os.path.exists(path): messagebox.showerror("Err", "Game file missing"); return
        
        cmd = [sys.executable, script, "client", SERVER_IP, str(port), self.username]
        game_dir = os.path.dirname(path)
        try: subprocess.Popen(cmd, cwd=game_dir)
        except Exception as e: messagebox.showerror("Err", str(e))
    # 上架與下架遊戲
    def show_dev(self):
        if self.role != "dev": messagebox.showwarning("Denied", "此功能僅限開發者使用"); return
        self.current_view = self.show_dev
        self.clear_frame()
        self.add_theme_switch(self.root)
        main = tk.Frame(self.root, bg=self.colors["bg"], padx=20, pady=20); main.pack(fill="both", expand=True)
        header = tk.Frame(main, bg=self.colors["bg"]); header.pack(fill="x", pady=(0, 20))
        tk.Label(header, text="開發者後台", font=FONTS["h2"], bg=self.colors["bg"], fg=self.colors["heading"]).pack(side="left")
        self.create_btn(header, "返回", self.back, bg=self.colors["panel"], fg=self.colors["fg"]).pack(side="right")
        form = tk.Frame(main, bg=self.colors["panel"], padx=20, pady=20); form.pack(fill="both")
        def add_field(l): tk.Label(form, text=l, font=FONTS["body"], bg=self.colors["panel"], fg=self.colors["fg"]).pack(anchor="w"); e=self.create_entry(form); e.pack(fill="x", pady=(0, 10)); return e
        en = add_field("遊戲名稱:"); ev = add_field("版本:"); ed = add_field("遊戲說明:"); ef = add_field("檔案位址 (eg: game/GUI.py):"); ef.insert(0, "")
        # 上架遊戲
        def upload():
            if not os.path.exists(ef.get()): messagebox.showerror("Err", "File not found"); return
            protocol.send_json(self.sock, {"command":"upload_game", "metadata":{"name":en.get(),"version":ev.get(),"desc":ed.get()}})
            r = protocol.recv_json(self.sock)
            if r["status"] == "ready_to_receive":
                protocol.send_file(self.sock, ef.get()); fr = protocol.recv_json(self.sock); messagebox.showinfo("OK", fr["msg"])
            else: messagebox.showerror("Err", r["msg"])
        self.create_btn(form, "上架 / 更新遊戲", upload, bg=self.colors["success"]).pack(pady=10)
        tk.Label(form, text="下架遊戲 (輸入名稱)", font=FONTS["body"], bg=self.colors["panel"], fg=self.colors["error"]).pack(anchor="w", pady=(20, 0))
        edel = self.create_entry(form); edel.pack(fill="x")
        # 下架遊戲
        def delete():
            protocol.send_json(self.sock, {"command":"delete_game", "name":edel.get()})
            r = protocol.recv_json(self.sock); messagebox.showinfo("Res", r["msg"])
        self.create_btn(form, "確認下架", delete, bg=self.colors["error"]).pack(pady=10)

if __name__ == "__main__":
    root = tk.Tk()
    app = GameStoreApp(root)
    root.mainloop()