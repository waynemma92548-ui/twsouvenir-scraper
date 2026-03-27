import os
import json
import requests
from bs4 import BeautifulSoup

TARGET_URL   = "https://twsouvenir.github.io/"
APPS_SCRIPT_URL = os.environ["APPS_SCRIPT_URL"]   # 從 GitHub Secret 讀取

def fetch_tables():
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    resp = requests.get(TARGET_URL, headers=headers, timeout=15)
    resp.encoding = resp.apparent_encoding
    soup = BeautifulSoup(resp.text, "html.parser")

    all_tables = []
    for table in soup.find_all("table"):
        rows = []
        for tr in table.find_all("tr"):
            cells = [td.get_text(strip=True) for td in tr.find_all(["th", "td"])]
            if any(cells):
                rows.append(cells)
        if rows:
            # 補齊每列長度
            max_cols = max(len(r) for r in rows)
            rows = [r + [""] * (max_cols - len(r)) for r in rows]
            all_tables.append(rows)

    return all_tables

def push_to_sheets(table_data):
    resp = requests.post(
        APPS_SCRIPT_URL,
        json=table_data,
        headers={"Content-Type": "application/json"},
        timeout=30
    )
    print("回應：", resp.text)

def main():
    print("抓取中：", TARGET_URL)
    tables = fetch_tables()

    if not tables:
        print("❌ 沒有找到表格，可能是動態載入，請告知！")
        return

    print(f"✅ 找到 {len(tables)} 個表格，第一個共 {len(tables[0])} 行")
    push_to_sheets(tables[0])   # 先寫入第一個表格
    print("🎉 完成！")

if __name__ == "__main__":
    main()
