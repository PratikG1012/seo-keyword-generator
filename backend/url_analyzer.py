import requests
from bs4 import BeautifulSoup
import re

def extract_topic_from_url(url):
    """
    Scrapes a URL and extracts the core topic based on SEO elements.
    """
    try:
        # Add a user-agent to avoid being blocked by basic bots protection
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 1. Try H1 tags (often the most relevant to the page content)
        h1 = soup.find('h1')
        if h1 and h1.get_text().strip():
            return clean_text(h1.get_text())
            
        # 2. Try Title tag
        title = soup.title
        if title and title.string:
            # Titles often contain site names like "Nike | Shoes", so we take the first part
            main_title = title.string.split('|')[0].split('-')[0].strip()
            if main_title:
                return clean_text(main_title)
        
        # 3. Try Meta Description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc and meta_desc.get('content'):
            # Take the first few words of description
            desc = meta_desc.get('content').split('.')[0].strip()
            return clean_text(desc[:50])
            
        return "Unknown Topic"
        
    except Exception as e:
        print(f"Scraping error: {e}")
        return None

def clean_text(text):
    # Remove special characters and extra whitespace
    text = re.sub(r'[^\w\s]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text.lower()
