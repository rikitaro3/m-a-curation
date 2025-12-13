import csv
import re
from collections import Counter
from statistics import mean, median

def parse_price(price_str):
    if not price_str or price_str == "N/A":
        return 0
    return int(price_str.replace(",", ""))

def parse_requests(req_str):
    if not req_str or req_str == "N/A":
        return 0
    return int(req_str)

keywords = {
    "AI": ["AI", "ChatGPT", "GPT"],
    "Matching": ["マッチング", "CtoC"],
    "SaaS/Tool": ["ツール", "SaaS", "自動化", "システム"],
    "Media/Portal": ["メディア", "ポータル", "サイト", "ブログ", "記事"],
    "App": ["アプリ", "iOS", "Android"],
    "Niche": ["特化", "専門"],
}

data = []
with open("data/rakkoma_data.csv", "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        row["price_val"] = parse_price(row["Price"])
        row["requests_val"] = parse_requests(row["Requests"])
        data.append(row)

print(f"Total items: {len(data)}")

# Analyze by keyword
results = {}
for key, words in keywords.items():
    items_in_category = [d for d in data if any(w in d["Title"] for w in words)]
    count = len(items_in_category)
    if count > 0:
        prices = [d["price_val"] for d in items_in_category]
        requests = [d["requests_val"] for d in items_in_category]
        results[key] = {
            "count": count,
            "avg_price": mean(prices),
            "median_price": median(prices),
            "max_price": max(prices),
            "avg_requests": mean(requests),
        }

print("\n--- Analysis by Category/Keyword ---")
for key, stats in sorted(results.items(), key=lambda x: x[1]['avg_price'], reverse=True):
    print(f"[{key}] Count: {stats['count']}")
    print(f"  Avg Price: {stats['avg_price']:,.0f} JPY")
    print(f"  Median Price: {stats['median_price']:,.0f} JPY")
    print(f"  Max Price: {stats['max_price']:,.0f} JPY")
    print(f"  Avg Requests: {stats['avg_requests']:.1f}")
    print("-" * 30)

# Top 5 by Price
print("\n--- Top 5 Highest Sales ---")
top_price = sorted(data, key=lambda x: x["price_val"], reverse=True)[:5]
for item in top_price:
    print(f"{item['price_val']:,} JPY - {item['Title']}")

# Top 5 by Popularity (Requests)
print("\n--- Top 5 Most Popular (Requests) ---")
top_req = sorted(data, key=lambda x: x["requests_val"], reverse=True)[:5]
for item in top_req:
    print(f"{item['requests_val']} Requests - {item['Title']} ({item['price_val']:,} JPY)")
