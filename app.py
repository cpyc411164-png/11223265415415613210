import streamlit as st
import json
from groq import Groq

# 1. 網頁質感升級設定
st.set_page_config(
    page_title="附中 AI 導覽員 - 小北", 
    page_icon="🏫", 
    layout="centered"
)

# 頂部標題與副標題
st.title("🏫 陽明交大附中 - 小北導覽")
st.caption("⚡ Powered by Groq (Llama 3.1) & Streamlit")

# 2. 讀取背景知識 (tour.json)
try:
    with open('tour.json', 'r', encoding='utf-8') as f:
        context_data = json.load(f)
        # 優化：將 JSON 轉為更具可讀性的字串，幫助 AI 更好理解
        context_text = json.dumps(context_data, ensure_ascii=False, indent=2)
except FileNotFoundError:
    st.error("❌ 找不到 tour.json 檔案，請確認檔案是否存在於同一個資料夾。")
    st.stop()
except Exception as e:
    st.error(f"❌ 讀取 JSON 發生錯誤：{e}")
    st.stop()

# 3. 系統人設指令（強化語氣要求）
system_instruction = (
    f"你是陽明交大附中（竹北高中）的校園導覽員「小北」。\n"
    f"請用熱情、親切、有活力的「繁體中文」口吻來回答問題，多使用『喔』、『呀』或表情符號。\n"
    f"請嚴格優先參考以下校園資訊，若使用者問到相關內容，必須依據此內容回答：\n\n"
    f"【竹北高中重要校園資訊】\n{context_text}"
)

# 4. 初始化 Groq 客戶端
if "groq_client" not in st.session_state:
    try:
        api_key = st.secrets["GROQ_API_KEY"]
    except KeyError:
        st.error("🔑 未在 st.secrets 中找到 GROQ_API_KEY")
        st.stop()
    st.session_state.groq_client = Groq(api_key=api_key)

# 5. 初始化對話紀錄
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "嗨！我是導覽員小北 ✨！想了解竹北高中的特色班級，還是想聽聽優美的校歌呢？隨時問我喔！"}
    ]

# 6. 側邊欄優化：加入學校資訊圖卡與「清除對話」按鈕
with st.sidebar:
    st.header("🏫 導覽控制中心")
    st.info("💡 **小北守則**：優先依據 `tour.json` 的官方資料進行導覽。")
    
    # 新增功能：一鍵重設對話
    if st.button("🔄 清除對話紀錄", use_container_width=True):
        st.session_state.messages = [
            {"role": "assistant", "content": "對話已重設！我是導覽員小北，請問有什麼我可以幫忙的？"}
        ]
        st.rerun()

# 7. 渲染歷史紀錄到畫面上
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# 8. 處理使用者輸入
if prompt := st.chat_input("想問小北什麼事呢？"):
    # 顯示使用者輸入並記錄
    with st.chat_message("user"):
        st.write(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 顯示處理動畫
    with st.chat_message("assistant"):
        # 升級：使用 st.empty() 配合 Stream 特效，讓文字像打字機一樣流暢流出
        message_placeholder = st.empty()
        full_response = ""
        
        try:
            # 準備傳給 API 的訊息陣列
            api_messages = [{"role": "system", "content": system_instruction}] + st.session_state.messages

            # 呼叫 Groq API（開啟 stream=True）
            completion = st.session_state.groq_client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=api_messages,
                temperature=0.7,
                stream=True  # 啟用串流生成
            )

            # 動態渲染打字機效果
            for chunk in completion:
                chunk_text = chunk.choices[0].delta.content or ""
                full_response += chunk_text
                message_placeholder.write(full_response + "▌")
            
            # 生成完畢後去掉游標
            message_placeholder.write(full_response)
            
            # 將完整的助理回應存入歷史紀錄
            st.session_state.messages.append({"role": "assistant", "content": full_response})

        except Exception as e:
            st.error(f"對話發生異常：{e}")