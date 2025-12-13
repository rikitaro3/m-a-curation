import urllib.request
import urllib.parse
from bs4 import BeautifulSoup
import json
import csv
import html
import time
import random
import os
from datetime import datetime

# Configuration
KEYWORDS = ["ツール作成", "自動化", "業務改善", "スクレイピング", "マクロ"]
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8"
}
OUTPUT_CSV = "data/freelance_requests.csv"
OUTPUT_MD = "data/freelance_report.md"

def fetch_html(url):
    print(f"Fetching: {url}")
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req) as response:
            return response.read().decode('utf-8')
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None

def scrape_crowdworks(keyword):
    results = []
    base_url = "https://crowdworks.jp/public/jobs/search"
    params = {
        "keywords": keyword,
        "keep_search_criteria": "true",
        "order": "new",
        "hide_expired": "true"
    }
    url = f"{base_url}?{urllib.parse.urlencode(params)}"
    
    html_content = fetch_html(url)
    if not html_content:
        return results

    soup = BeautifulSoup(html_content, 'html.parser')
    vue_container = soup.find(id="vue-container")
    
    if vue_container and vue_container.get("data"):
        try:
            data = json.loads(html.unescape(vue_container["data"]))
            job_offers = data.get("searchResult", {}).get("job_offers", [])
            
            for item in job_offers:
                offer = item.get("job_offer", {})
                payment = item.get("payment", {}).get("fixed_price_payment", {})
                
                title = offer.get("title", "No Title")
                desc = offer.get("description_digest", "")
                
                # Payment logic
                min_b = payment.get("min_budget")
                max_b = payment.get("max_budget")
                price = "Negotiable"
                if min_b and max_b:
                    price = f"{int(min_b):,} ~ {int(max_b):,} JPY"
                elif min_b:
                    price = f"{int(min_b):,} JPY ~"
                
                results.append({
                    "Source": "CrowdWorks",
                    "Title": title,
                    "Price": price,
                    "URL": f"https://crowdworks.jp/public/jobs/{offer.get('id')}",
                    "Description": desc.replace("\n", " ")[:100] + "..."
                })
        except Exception as e:
            print(f"Error parsing CW JSON: {e}")
            
    return results

def scrape_lancers(keyword):
    results = []
    base_url = "https://www.lancers.jp/work/search"
    params = {
        "keyword": keyword,
        "open": "1", # Open jobs only
        "show_description": "1",
        "sort": "started" # Newest
    }
    url = f"{base_url}?{urllib.parse.urlencode(params)}"
    
    html_content = fetch_html(url)
    if not html_content:
        return results

    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Lancers structure varies, looking for the main list
    # Use generic classes found in previous dump
    
    # Try finding items by looking for common containers
    # Based on dump: <div class="c-media ..."> or links with c-media__title
    
    links = soup.find_all("a", class_="c-media__title")
    
    for link in links:
        try:
            item_url = link.get("href")
            if item_url.startswith("/"):
                item_url = "https://www.lancers.jp" + item_url
            
            title = link.get_text(strip=True)
            
            # Find parent to locate price
            parent = link.find_parent(class_="c-media__content")
            parent_row = link.find_parent(class_="c-media")
            
            price = "N/A"
            price_tag = None
            if parent_row:
                price_tag = parent_row.find(class_="p-search-job-media__price")
            
            if price_tag:
                 price = price_tag.get_text(strip=True)
            
            results.append({
                "Source": "Lancers",
                "Title": title,
                "Price": price,
                "URL": item_url,
                "Description": "See details"
            })
        except Exception as e:
            print(f"Error parsing Lancers item: {e}")
            continue

    return results

def main():
    all_results = []
    seen_urls = set()
    
    print(f"Starting scrape for keywords: {KEYWORDS}")
    
    for keyword in KEYWORDS:
        print(f"\n--- Searching for: {keyword} ---")
        
        # CrowdWorks
        cw_items = scrape_crowdworks(keyword)
        print(f"CrowdWorks: Found {len(cw_items)} items")
        for item in cw_items:
            if item["URL"] not in seen_urls:
                all_results.append(item)
                seen_urls.add(item["URL"])
        
        time.sleep(2) # Polite delay
        
        # Lancers
        lancers_items = scrape_lancers(keyword)
        print(f"Lancers: Found {len(lancers_items)} items")
        for item in lancers_items:
             if item["URL"] not in seen_urls:
                all_results.append(item)
                seen_urls.add(item["URL"])
                
        time.sleep(2)

    # Sort items by source then title
    all_results.sort(key=lambda x: (x["Source"], x["Title"]))

    # Save CSV
    with open(OUTPUT_CSV, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=["Source", "Title", "Price", "URL", "Description"])
        writer.writeheader()
        writer.writerows(all_results)
    
    print(f"\nSaved {len(all_results)} unique items to {OUTPUT_CSV}")

    # Generate Report
    with open(OUTPUT_MD, 'w', encoding='utf-8') as f:
        f.write("# Freelance Job Requests Report\n")
        f.write(f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
        f.write(f"**Keywords:** {', '.join(KEYWORDS)}\n")
        f.write(f"**Total Items:** {len(all_results)}\n\n")
        
        f.write("| Source | Title | Price | Link |\n")
        f.write("| --- | --- | --- | --- |\n")
        
        for item in all_results:
            clean_title = item['Title'].replace("|", "｜")
            f.write(f"| {item['Source']} | {clean_title} | {item['Price']} | [Link]({item['URL']}) |\n")

    print(f"Saved report to {OUTPUT_MD}")

if __name__ == "__main__":
    main()
