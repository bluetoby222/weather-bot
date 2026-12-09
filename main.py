import requests
from bs4 import BeautifulSoup

# ==========================================
# 1. 設定區（請填入你剛剛取得的資料）
# ==========================================
TELEGRAM_TOKEN = "9222565753:AAGLmRjw3iOONi-qqDpjxId5eaoWFAPlrEQ"
TELEGRAM_CHAT_ID = "9232984771"

# 指定地點經緯度（預設為台北市，可自行修改）
LATITUDE = 25.0330
LONGITUDE = 121.5654
CITY_NAME = "台北市"


def send_telegram_message(text):
    """透過 Telegram Bot 發送訊息"""
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text
    }
    response = requests.post(url, data=payload, timeout=10)
    print("Telegram 發送狀態:", response.status_code)


def check_rain_probability():
    """一、透過 Open-Meteo API 取得每日最高降雨機率"""
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={LATITUDE}&longitude={LONGITUDE}"
        f"&daily=precipitation_probability_max"
        f"&timezone=Asia%2FTaipei&forecast_days=1"
    )
    res = requests.get(url, timeout=10).json()
    
    # 取得今日最高降雨機率
    max_prob = res["daily"]["precipitation_probability_max"][0]
    print(f"{CITY_NAME} 今日最高降雨機率: {max_prob}%")

    # 判斷是否超過 60%
    if max_prob > -1:
        return f"☔ 【帶傘提醒】\n{CITY_NAME}今日最高降雨機率為 {max_prob}%（超過 60%），出門請記得帶傘！"
    return None


def check_typhoon_suspension():
    """二、爬取行政院人事行政總處停班停課訊息"""
    url = "https://www.dgpa.gov.tw/typh/daily/nds.html"
    headers = {"User-Agent": "Mozilla/5.0"}
    res = requests.get(url, headers=headers, timeout=10)
    res.encoding = "utf-8"  # 避免中文亂碼

    soup = BeautifulSoup(res.text, "html.parser")
    table = soup.find("table")
    
    if not table:
        return "📢 【停班停課資訊】\n目前無法取得網頁資料。"

    rows = table.find_all("tr")
    results = []
    for row in rows:
        cols = [col.get_text(strip=True) for col in row.find_all(["td", "th"])]
        # 過濾掉標題列與空白列
        if len(cols) >= 2 and cols[0] != "縣市名稱":
            results.append(f"• {cols[0]}：{cols[1]}")
        elif len(cols) == 1 and "無停班停課" in cols[0]:
            results.append(f"• {cols[0]}")

    info_text = "\n".join(results) if results else "• 目前無停班停課訊息"
    return f"📢 【台灣停班停課訊息】\n{info_text}"


if __name__ == "__main__":
    messages = []

    # 1. 檢查降雨機率（超過 60% 才加入通知清單）
    rain_msg = check_rain_probability()
    if rain_msg:
        messages.append(rain_msg)

    # 2. 取得停班停課訊息
    suspension_msg = check_typhoon_suspension()
    messages.append(suspension_msg)

    # 合併訊息並發送
    final_message = "\n\n".join(messages)
    send_telegram_message(final_message)
