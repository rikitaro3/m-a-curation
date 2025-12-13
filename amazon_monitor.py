import json
import time
import random
import requests
import os
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

CONFIG_FILE = "config.json"
HISTORY_FILE = "price_history.csv"

def load_config():
    if not os.path.exists(CONFIG_FILE):
        print(f"Error: {CONFIG_FILE} not found.")
        return None
    with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def send_line_notify(token, message):
    url = "https://notify-api.line.me/api/notify"
    headers = {"Authorization": f"Bearer {token}"}
    data = {"message": message}
    try:
        response = requests.post(url, headers=headers, data=data)
        print(f"LINE Notification sent: {response.status_code}")
    except Exception as e:
        print(f"Failed to send LINE notification: {e}")

def get_driver():
    options = Options()
    options.add_argument("--headless") # Run in background
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    options.add_argument("--window-size=1280,720")
    
    # Mute audio
    options.add_argument("--mute-audio")
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    return driver

def check_amazon_item(driver, item):
    asin = item['asin']
    url = f"https://www.amazon.co.jp/dp/{asin}"
    print(f"Checking {item['name']} ({asin})...")
    
    try:
        driver.get(url)
        time.sleep(random.uniform(3, 6))
        
        price = None
        stock_status = "Unknown"
        
        # Try finding price
        selectors = [
            "span.a-price-whole",
            ".a-price > span.a-offscreen",
            "#priceblock_ourprice", 
            "#priceblock_dealprice", 
            "#corePrice_feature_div .a-price-whole",
            "#corePriceDisplay_desktop_feature_div .a-price-whole",
            ".header-price" # Sometimes used in books
        ]
        
        for selector in selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                for el in elements:
                    txt = el.text.strip()
                    if not txt:
                        # Try getting textContent if hidden
                        txt = el.get_attribute("textContent").strip()
                    
                    clean_txt = txt.replace(",", "").replace("￥", "").replace("¥", "").strip()
                    if clean_txt.isdigit():
                        price = int(clean_txt)
                        print(f"  Found price using selector: {selector}")
                        break
                if price: break
            except:
                continue
        
        if not price:
            print(f"  Failed to find price. Saving debug screenshot...")
            driver.save_screenshot(f"debug_{asin}.png")
            
            # Simple check for captcha
            if "Robot Check" in driver.title or "ロボット" in driver.title:
                print("  DETECTED: Amazon Robot Check/Captcha")
                
        # Try finding stock status
        try:
            availability = driver.find_element(By.ID, "availability")
            stock_status = availability.text.strip()
        except:
            stock_status = "Check manually"

        print(f"  Result: Price={price}, Status={stock_status}")
        return price, stock_status
        
    except Exception as e:
        print(f"  Error checking {asin}: {e}")
        return None, "Error"

def save_history(asin, name, price, stock):
    file_exists = os.path.exists(HISTORY_FILE)
    with open(HISTORY_FILE, 'a', encoding='utf-8') as f:
        if not file_exists:
            f.write("Timestamp,ASIN,Name,Price,Stock\n")
        f.write(f"{datetime.now()},{asin},{name},{price},{stock}\n")

def main():
    config = load_config()
    if not config:
        return

    line_token = config.get("line_token")
    if line_token == "YOUR_LINE_NOTIFY_TOKEN":
        print("Warning: LINE Token is not set in config.json. Notifications will allow be printed.")
    
    items = config.get("items", [])
    if not items:
        print("No items to check.")
        return

    driver = get_driver()
    
    try:
        for item in items:
            price, stock = check_amazon_item(driver, item)
            
            save_history(item['asin'], item['name'], price, stock)
            
            # Notification Logic
            msg = None
            if price:
                 # Price drop check (simple example)
                if 'target_price' in item and price <= item['target_price']:
                    msg = f"\n💰 値下げ検知!\n{item['name']}\n現在価格: ¥{price:,}\n目標価格: ¥{item['target_price']:,}"
                
                # Check for "Available" if it was OOS (State tracking needed for robust OOS logic, skipping for simple MVP)
                if "在庫あり" in stock or "通常" in stock:
                     # Just notify current status for MVP
                     pass
            
            if msg:
                print(f"Sending Notification: {msg}")
                if line_token and line_token != "YOUR_LINE_NOTIFY_TOKEN":
                    send_line_notify(line_token, msg)
            
            # Rate limiting between items
            time.sleep(random.uniform(5, 10))
            
    finally:
        driver.quit()
        print("Check completed.")

if __name__ == "__main__":
    main()
