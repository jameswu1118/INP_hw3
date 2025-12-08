# Intro2 Network Programming HW3
## spec
**55 分**
- [x] D1: 開發者上架一款新遊戲
- [x] D2: 開發者更新已上架遊戲版本
- [x] D2: 開發者下架一款遊戲
- [x] P1: 玩家瀏覽遊戲商城與詳細資訊
- [x] P2: 玩家下載並更新遊戲版本
- [x] P3: 玩家建立房間並啟動遊戲
- [x] P4: 玩家對遊戲進行評分與留言

**15 分**
- [x] G1: CLI
- [x] G2: GUI
- [ ] G3: Multiple

**15 分**
- [ ] 系統架構與正確性
- [ ] 使用者體驗與介面設計
- [ ] 程式碼品質與文件

**15 分** 
- [ ] 口頭問答與系統理解

**20 分(加分)**
- [ ] Plugin
## 環境
- Python Version: 3.10.18
- Visual Studio Code
- GUI: Tkinter

## 檔案結構
```
GameStore               
├── README.md
├── config.md
├── client.py
├── games/
│   ├── CLI.py
│   └── GUI.py
├── downloads/
└── server_storage/
```

## 執行方式
1. 修改 config\.py 的 IP 和 Port (預設: IP = linux1, Port = 8888)
2. 將 `config.py`、`protocol.py`、`lobby.py`上傳至 Linux Host
3. 執行指令
```
python lobby.py // 執行在系計中 Linux Host
python client.py // 執行在 Local Host
```

## 功能操作
### 登入系統
```
Login + Register
├── Login
│   ├── Username
│   └── Password
├── Register
│   ├── Username
│   └── Password
└── Role
    ├── Player
    └── Developer
```
#### 登入
- 具有帳號密碼
- 輸入帳號密碼進行登入
- 帳密錯誤，無法進入
- 如果登入已登入帳號，前者帳號會失去功能
#### 註冊
- 不具有帳號密碼
- 輸入帳號密碼進行註冊
- 如果註冊已存在帳號，則無法註冊
#### 身分
- Player: 無法使用"作者模式"功能
- Developer: 所有功能都能使用，包括 Player 功能
```
GameStore
├── 瀏覽 + 評論
│   ├── 瀏覽
│   ├── 評論
│   │   ├── 分數
│   │   └── 留言
│   └── 離開
├── 安裝遊戲
│   ├── 下載遊戲
│   └── 返回
├── 遊玩大廳
│   ├── 瀏覽遊戲
│   ├── 建立房間
│   │   └── 遊戲名稱
│   ├── 加入房間
│   └── 返回
├── 作者模式
│   ├── 上架遊戲
│   │   ├── 遊戲名稱
│   │   ├── 版本
│   │   ├── 遊戲說明
│   │   └── 檔案位址
│   ├── 下架遊戲
│   │   └── 遊戲名稱
│   └── 返回
└── 離開
```
### 大廳系統
#### 瀏覽 + 評論
- 瀏覽開發者已上傳的遊戲資訊 (遊戲名稱, 版本, 作者, 評分, 遊戲說明)
- **"滑鼠右鍵"** 點選遊戲可以進行遊戲評論
- 評論內容包括: 分數 (1 - 5 分) 以及 留言
- 如果分數不在規定範圍，會提示錯誤
- **"滑鼠左鍵"** 點選遊戲可以查看留言以及遊戲資訊
#### 安裝遊戲
- 點選想下載的遊戲，並點選下載按鈕，即可下載
- 遊戲檔案會存放在 `downloads` 的帳號名稱資料夾底下
- 會顯示最新版本，可由玩家自行下載更新，覆蓋原本檔案
- 如果遊戲版本不相同，並且遊戲檔案無重大改變，仍可正常運行
#### 遊玩大廳
- 遊玩大廳能夠顯示目前的房間狀況，包括遊戲、房間 ID、玩家人數...
- 如果**玩家**或**開發者**沒有安裝遊戲，即為 `downloads` 內的帳號資料夾沒有檔案，則無法建立房間或是加入房間
- 建立房間，輸入想遊玩的遊戲名稱，即可以進入等待狀況
- 加入房間，點選想遊玩遊戲的房間，即可進入遊戲
- 如果超過人數限制，則無法進入
- 如果未點選想加入房間，則會提示錯誤
#### 作者模式
- 作者模式僅有開發者身分才能啟用
- 上架遊戲，必須填寫遊戲資訊，包括: 遊戲名稱, 版本, 遊戲說明, 檔案位址
- 已上架的遊戲檔案，會存放在 `server_storage` 資料夾內
- 遊戲檔案位址格式: `game/game.py`
- 下架遊戲，必須填寫遊戲名稱，即可下架
- 如果要更新遊戲，則重新上架該遊戲即可，會覆蓋原本版本
- 不允許**非開法者帳號**進行該遊戲的操作
#### 離開
- `client.py` 程式結束
### 遊戲
#### 猜拳 CLI
- 在終端機上面輸入 (R/P/S)
#### 猜拳 GUI
- 在遊戲畫面點選 (剪刀/石頭/布)

## 資料庫
```json!
{
    "games": {
        "gui": {
            "version": "number",
            "desc": "description",
            "filename": "filename",
            "author": "username",
            "ratings": [
                {
                    "user": "username",
                    "score": number,
                    "comment": "comment"
                }
            ]
        }
    },
    "users": {
        "dev": {
            "username": "password"
        },
        "player": {
            "username": "password"
        }
    }
}
```
## 封包格式
### Protocol
```
      HEADER                Payload
[ 4 bytes Length ] + [ JSON Payload string ]
```

### 註冊
- command
```json!
{
    "command": "register",
    "username": "",
    "password": "",
    "role": ""  // "player" or "dev"
}
```
- response
```json!
{
    "status": "",  // "success" or "fail"
    "msg": "Registration successful"
}
```
### 登入
- request (client -> server)
```json!
{
    "command": "login",
    "username": "1",
    "password": "",
    "role": "" // "player" or "dev"
}
```
- response (server -> client)
```json!
{
    "status": "",  // "success" or "fail"
    "msg": "Registration successful"
}
```
### 開發者
#### 上傳請求
- request
```json!
{
    "command": "upload_game",
    "metadata": {
        "name": "", // game name
        "version": "", // game version
        "desc": "" // game description
    }
}
```
- response
```json!
{ "status": "ready_to_receive" }
```
#### 傳送檔案
- request
```json!
{
    "filename": "",
    "size": 1024  // 檔案大小 (bytes)
}
```
- response
```json!
{ "status": "success", "msg": "Uploaded" }
```
#### 刪除檔案
- request
```json!
{
    "command": "delete_game",
    "name": "" // game name
}
```
- response
```json!
{ "status": "success", "msg": "Deleted" }
```
### 商城
#### 遊戲列表
- request
```json!
{ "command": "list_games" }
```
- response
```json!
{
    "status": "success",
    "games": {
        "": { // game name
            "version": "",
            "desc": "",
            "author": "",
            "rating_avg": ""
        },
        "snake": { ... }
    }
}
```
#### 下載請求
- request
```json!
{
    "command": "download_game",
    "name": "" // game name
}
```
- response
```json!
{ "status": "success", "found": true } // success
{ "status": "fail", "msg": "..." } // fail
```
#### 傳送檔案
```json!
{ 
    "filename": "", 
    "size": 1024 // 檔案大小 (bytes)
}
```
#### 遊戲評分
- request
```json!
{
    "command": "rate_game",
    "game": "",
    "score": "",
    "comment": ""
}
```
- response
```json!
{ "status": "success" }
```
### 遊戲大廳
#### 建立房間
- request
```json!
{
    "command": "create_room",
    "game_name": ""
}
```
- response
```json!
{
    "status": "success",
    "room_id": ""
}
```
#### 房間列表
- request
```json!
{ "command": "list_rooms" }
```
- response
```json!
{
    "status": "success",
    "rooms": {
        "": { // room_id
            "game": "", // game name
            "players": [""],
            "status": "WAITING"
        }
    }
}{
    "status": "success",
    "rooms": {
        "1234": {
            "game": "rps",
            "players": ["p1"],
            "status": "WAITING"
        }
    }
}
```
#### 加入房間
- request
```json!
{
    "command": "join_room",
    "room_id": ""
}
```
- response
```json!
{ "status": "success", "msg": "Joined" }
```

#### 查詢房間狀態
- request
```json!
{
    "command": "check_room_status",
    "room_id": ""
}
```
- response (waiting)
```json!
{
    "status": "success",
    "room_data": {
        "status": "WAITING",
        "players": [""],
        "game": "",
        "port": 0
    }
}
```
- response (playing)
```json!
{
    "status": "success",
    "room_data": {
        "status": "PLAYING",
        "players": ["", ""],
        "game": "",
        "port": // game server port
    }
}
```