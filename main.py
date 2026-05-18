import os
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
from google import genai

# 初始化 FastAPI 應用程式
app = FastAPI()

# 【安全機制】從系統環境變數中讀取 API Key，避免將機密寫死在程式碼中
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

# 定義接收前端資料的資料模型
class WishRequest(BaseModel):
    wish: str

# 新增路由：當使用者連線到主網址 (/) 時，直接回傳 index.html 網頁檔案
@app.get("/")
async def read_index():
    # 取得目前這個 main.py 檔案所在的真實資料夾絕對路徑
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # 將資料夾路徑與 "index.html" 精確拼接起來
    file_path = os.path.join(current_dir, "index.html")
    # 透過絕對路徑回傳檔案，徹底避免伺服器路徑判定誤差導致找不到檔案的問題
    return FileResponse(file_path)

# 核心 AI 邏輯：呼叫 Gemini 模型
async def generate_divine_response(wish: str) -> str:
    prompt = f"""
    你現在是「天意傳聲筒」，一個負責傳達因果與等價交換法則的神聖存在。
    使用者向你許下了一個願望：{wish}
    
    請以莊重、神秘且帶有指引性質的語氣回應。提供三個不同層次的具體代價選項：
    1. 物質或慾望的克制。
    2. 時間與行動的投入。
    3. 善意與福報的迴向。
    結語請給予一段箴言。
    """
    try:
        # 使用非同步方式呼叫 gemini-2.5-flash 模型生成內容
        response = await client.aio.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        return response.text
    except Exception as e:
        # 捕捉並回傳 API 呼叫過程中可能發生的任何錯誤
        return f"天界通訊中斷，錯誤訊息：{str(e)}"

# 建立 POST 路由，處理來自前端的願望請求
@app.post("/api/ask_divine")
async def ask_divine(request: WishRequest):
    # 1. 印出凡人的願望
    print(f"🌟 [凡人許願]：{request.wish}")
    
    # 將願望字串傳遞給 AI 函數並等待結果
    divine_message = await generate_divine_response(request.wish)
    
    # 2. 【新增此行】印出 AI 給予的代價建議
    # 使用 \n 來換行，讓長篇大論的代價在日誌中也能排版整齊
    print(f"📜 [天意回覆]：\n{divine_message}\n-----------------------------")
    
    # 將 AI 生成的結果包裝成 JSON 格式回傳給前端網頁
    return {"message": divine_message}

# 本段程式碼新增了第二道 print 日誌指令，將 AI 模型生成的回覆內容同步輸出至伺服器終端機，實現完整的雙向對話監控 //(YU)

# 本檔案整合了靜態網頁派發與 API 路由，採用環境變數隱藏機密金鑰，並加入終端機日誌功能以利雲端維護 //(YU)