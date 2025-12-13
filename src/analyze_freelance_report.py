import re
import collections

# Define categories and their keywords
CATEGORIES = {
    "Scraping & Data Collection": ["スクレイピング", "収集", "リスト作成", "抽出", "クローリング", "データ収集"],
    "Excel/VBA/GAS Automation": ["Excel", "エクセル", "VBA", "マクロ", "ガス", "GAS", "スプレッドシート", "Spreadsheet"],
    "AI & LLM": ["AI", "ChatGPT", "GPT", "LLM", "生成AI", "プロンプト", "Gemini"],
    "SNS & LINE Automation": ["Instagram", "インスタ", "LINE", "ライン", "Twitter", "X", "SNS", "YouTube", "TikTok"],
    "Web Development (sys/app)": ["開発", "システム", "アプリ", "PHP", "React", "Vue", "Python", "Ruby", "AWS", "Laravel", "Next.js"],
    "Web Design & LP": ["デザイン", "LP", "ホームページ", "Web制作", "バナー", "ロゴ", "コーディング"],
    "Business Ops & Support": ["事務", "経理", "入力", "ライティング", "秘書", "アンケート", "記事", "動画編集"]
}

def parse_price(price_str):
    # Extract numbers from strings like "5,000 ~ 10,000 JPY" or "Negotiable"
    if "Negotiable" in price_str or "後で決める" in price_str:
        return None
    
    # Find all numbers (removing commas)
    matches = re.findall(r'(\d{1,3}(?:,\d{3})*)', price_str)
    if not matches:
        return None
    
    # Convert to integers
    values = [int(m.replace(',', '')) for m in matches]
    if not values:
        return None
        
    # Return average of range, or the single value
    return sum(values) / len(values)

def analyze_report(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()

    # Simple parsing of Markdown table
    # Skip header lines, look for lines starting with |
    lines = content.split('\n')
    data = []
    
    for line in lines:
        if not line.strip().startswith('|'):
            continue
        if "---" in line or "Title" in line: # Skip header/separator
            continue
            
        parts = [p.strip() for p in line.split('|')]
        if len(parts) < 5:
            continue
            
        # parts[0] is empty (before first |), parts[1] is Source, parts[2] is Title, parts[3] is Price
        title = parts[2]
        price_str = parts[3]
        
        data.append({
            "title": title,
            "price_str": price_str,
            "price_val": parse_price(price_str)
        })

    print(f"Total analyzed items: {len(data)}")
    
    category_stats = collections.defaultdict(lambda: {"count": 0, "prices": []})
    uncategorized = []

    for item in data:
        matched = False
        for cat, keywords in CATEGORIES.items():
            if any(k.lower() in item["title"].lower() for k in keywords):
                category_stats[cat]["count"] += 1
                if item["price_val"]:
                    category_stats[cat]["prices"].append(item["price_val"])
                matched = True
                # Don't break, an item can belong to multiple categories (e.g. AI + Writing)
                # But for simple stats, maybe we want primary category? 
                # Let's allow multiple for now to see full reach of keywords
        
        if not matched:
            uncategorized.append(item["title"])

    # Output Report
    print("\n--- Demand Analysis ---")
    
    # Sort by count desc
    sorted_cats = sorted(category_stats.items(), key=lambda x: x[1]['count'], reverse=True)
    
    for cat, stats in sorted_cats:
        count = stats["count"]
        prices = stats["prices"]
        avg_price = sum(prices) / len(prices) if prices else 0
        
        print(f"## {cat}")
        print(f"- Count: {count} items")
        if avg_price > 0:
            print(f"- Est. Avg Price: {avg_price:,.0f} JPY")
        else:
            print(f"- Est. Avg Price: N/A (Negotiable only)")
        print()

    print("\n--- Sample Uncategorized Items (Top 5) ---")
    for t in uncategorized[:5]:
        print(f"- {t}")

if __name__ == "__main__":
    analyze_report("data/freelance_report.md")
