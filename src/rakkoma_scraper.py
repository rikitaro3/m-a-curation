import requests
from bs4 import BeautifulSoup
import csv
import time
import random
import re

BASE_URL = "https://rakkoma.com/project/list"
PARAMS = {
    "sale_subtype[]": [103, 301, 399],
    "sale_type[]": 3,
    "sitesell_status": 9,
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36"
}

OUTPUT_FILE = "data/rakkoma_data.csv"

def get_category(icon_class_list):
    if "fa-desktop" in icon_class_list:
        return "Web Service"
    if "fa-mobile-alt" in icon_class_list:
        return "App"
    return "Other"

def scrape():
    with open(OUTPUT_FILE, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Title', 'Price', 'Status', 'Date', 'Views', 'Requests', 'Category', 'URL', 'ImageURL'])
        
        page = 1
        while True:
            print(f"Scraping page {page}...")
            params = PARAMS.copy()
            params['page'] = page
            
            try:
                response = requests.get(BASE_URL, params=params, headers=HEADERS)
                response.raise_for_status()
            except requests.RequestException as e:
                print(f"Error fetching page {page}: {e}")
                break

            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find all project list items
            # Filters out potential 'ads' or other list items if they don't look like projects
            # However, the structure showed <li class="project_list ...">
            items = soup.find_all('li', class_='project_list')
            
            if not items:
                print("No items found on this page. Ending.")
                break
                
            item_count = 0
            for item in items:
                # Skip if it is an ad (check for ad tag or different structure)
                # Ads usually have 'ads_content' class in the link or 'ads_tag'
                if item.find(class_='ads_tag'):
                    continue
                
                # Main Link
                link_tag = item.find('a')
                if not link_tag:
                    continue
                item_url = "https://rakkoma.com" + link_tag.get('href')
                
                # Title
                title_tag = item.find(class_='project_list_name')
                title = title_tag.find('h3').get_text(strip=True) if title_tag else "N/A"
                
                # Check Category Icon
                icon = title_tag.find('i', class_='project_list_icon')
                category = "Unknown"
                if icon:
                    category = get_category(icon.get('class'))
                
                # Price
                price_tag = item.find(class_='project_list_price_item')
                price = price_tag.get_text(strip=True) if price_tag else "N/A"
                
                # Status (Sold?)
                status_tag = item.find(class_='project_corner_tag')
                status = status_tag.get_text(strip=True) if status_tag else "N/A"
                
                # Ensure we only get "成約済み" (Status 9) as requested, though URL filters it.
                
                # Date
                date_div = item.find(class_='project_list_state')
                date_span = date_div.find(class_='date') if date_div else None
                date = date_span.find_all('span')[-1].get_text(strip=True) if date_span else "N/A"
                
                # Views
                view_div = item.find(class_='view-count')
                views = view_div.find('span').get_text(strip=True) if view_div else "N/A"
                
                # Requests (Negotiations)
                req_div = item.find(class_='request-count')
                requests_val = req_div.find('span', class_='bold') if req_div else None
                requests_count = requests_val.get_text(strip=True) if requests_val else "N/A"

                # Image
                img_tag = item.find('img', class_='project_list_image')
                img_url = img_tag.get('src') if img_tag else "N/A"

                writer.writerow([title, price, status, date, views, requests_count, category, item_url, img_url])
                item_count += 1
            
            print(f"  Found {item_count} items.")
            
            # Check for next page
            pagination = soup.find('div', class_='pagination')
            next_link = None
            if pagination:
                # Look for 'next' rel attribute or text
                next_a = pagination.find('a', attrs={'rel': 'next'})
                if next_a:
                    next_link = next_a
            
            if not next_link:
                print("No next page found. Finished.")
                break
                
            page += 1
            time.sleep(random.uniform(1, 3)) # Polite delay

if __name__ == "__main__":
    scrape()
