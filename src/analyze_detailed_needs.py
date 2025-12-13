import csv
import re
from collections import Counter

SNS_KEYWORDS = ["SNS", "Instagram", "インスタ", "LINE", "ライン", "Twitter", "X", "YouTube", "TikTok", "DM"]
SCRAPE_KEYWORDS = ["スクレイピング", "収集", "リスト", "抽出", "クローリング", "Amazon", "楽天", "EC"]

def parse_price_range(price_str):
    if not price_str or "Negotiable" in price_str or "後で決める" in price_str:
        return None
    matches = re.findall(r'(\d{1,3}(?:,\d{3})*)', price_str)
    if not matches:
        return None
    values = [int(m.replace(',', '')) for m in matches]
    return sum(values) / len(values)

def analyze_details():
    sns_jobs = []
    scrape_jobs = []

    with open('data/freelance_requests.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            title = row['Title']
            desc = row.get('Description', '')
            price_str = row['Price']
            url = row['URL']
            
            full_text = (title + " " + desc).lower()
            
            # Classify
            is_sns = any(k.lower() in full_text for k in SNS_KEYWORDS)
            is_scrape = any(k.lower() in full_text for k in SCRAPE_KEYWORDS)
            
            item = {
                "title": title,
                "desc": desc,
                "price_str": price_str,
                "price_val": parse_price_range(price_str),
                "url": url
            }
            
            if is_sns:
                sns_jobs.append(item)
            if is_scrape:
                scrape_jobs.append(item)

    print(f"Found {len(sns_jobs)} SNS/LINE jobs and {len(scrape_jobs)} Scraping jobs.")

    def analyze_group(jobs, name):
        print(f"\n### Detailed Analysis: {name}")
        
        # Extract specific tasks (simple heuristic)
        tasks = []
        prices = []
        
        for j in jobs:
            t = j['title']
            if j['price_val']:
                prices.append(j['price_val'])
            
            # Categorize sub-tasks
            if "DM" in t or "メッセージ" in t:
                tasks.append("Auto-DM/Message")
            elif "投稿" in t:
                tasks.append("Auto-Post")
            elif "予約" in t:
                tasks.append("Booking/Reservation")
            elif "ステップ" in t or "Lステップ" in t:
                tasks.append("L-Step/Marketing flow")
            elif "Amazon" in t or "楽天" in t or "EC" in t:
                tasks.append("EC Data (Amazon/Rakuten)")
            elif "リスト" in t or "営業" in t:
                tasks.append("Business/Sales List")
            elif "画像" in t or "動画" in t:
                tasks.append("Media Processing")
            else:
                tasks.append("Other/General")

        task_counts = Counter(tasks)
        print("#### Top Sub-categories:")
        for task, count in task_counts.most_common():
            print(f"- {task}: {count}")
            
        avg_price = sum(prices) / len(prices) if prices else 0
        print(f"#### Average Price: {avg_price:,.0f} JPY")
        
        print("#### Representative High-Price Examples:")
        sorted_jobs = sorted(jobs, key=lambda x: x['price_val'] if x['price_val'] else 0, reverse=True)
        for j in sorted_jobs[:3]:
            if j['price_val']:
                print(f"- {j['title']} ({j['price_str']})")

    analyze_group(sns_jobs, "SNS & LINE Automation")
    analyze_group(scrape_jobs, "Scraping & Data Collection")

if __name__ == "__main__":
    analyze_details()
