import os
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
from google import genai
import uvicorn

app = FastAPI()

# 從環境變數讀取金鑰
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

class WishRequest(BaseModel):
    wish: str

# 修正：使用絕對路徑來鎖定 index.html 的位置
@app.get("/")
async def read_index():
    # 取得目前這個 main.py 檔案所在的真實資料夾絕對路徑
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # 將資料夾路徑與 "index.html" 精確拼接起來
    file_path = os.path.join(current_dir, "index.html")
    return FileResponse(file_path)

# 核心 AI 邏輯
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
        response = await client.aio.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"天界通訊中斷，錯誤訊息：{str(e)}"

@app.post("/api/ask_divine")
async def ask_divine(request: WishRequest):
    divine_message = await generate_divine_response(request.wish)
    return {"message": divine_message}

# 本檔案已更新為使用絕對路徑讀取前端 HTML 檔案，避免路徑解析錯誤 //(YU)