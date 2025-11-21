import requests
from bs4 import BeautifulSoup
import json
import time
from urllib.parse import urljoin

class SamsaraCustomerScraper:
    def __init__(self):
        self.base_url = "https://www.samsara.com"
        self.customers_url = "https://www.samsara.com/customers"
        self.headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        
    def scrape_customer_list(self):
        """Get all customer story URLs"""
        try:
            response = requests.get(self.customers_url, headers=self.headers)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            links = []
            for link in soup.find_all('a', href=True):
                href = link['href']
                if '/customers/' in href and href != '/customers':
                    full_url = urljoin(self.base_url, href)
                    if full_url not in links:
                        links.append(full_url)
            
            print(f"Found {len(links)} customer stories")
            return links
        except Exception as e:
            print(f"Error: {e}")
            return []
    
    def scrape_customer_story(self, url):
        """Scrape a single customer story"""
        try:
            response = requests.get(url, headers=self.headers)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract title
            title = soup.find('h1')
            title_text = title.text.strip() if title else ''
            company = title_text.split(':')[0].strip() if ':' in title_text else title_text
            
            # Extract content (filter out navigation)
            exclude_keywords = [
                'Products Cameras', 'Equipment Tracking', 'Fleet Telematics',
                'Support Center', 'Privacy Notice', 'Terms of Service'
            ]
            
            content_parts = []
            for elem in soup.find_all(['p', 'h2', 'h3', 'li']):
                text = elem.text.strip()
                if len(text) > 50:
                    is_nav = any(kw.lower() in text.lower() for kw in exclude_keywords)
                    if not is_nav:
                        content_parts.append(text)
            
            return {
                'url': url,
                'company': company,
                'content': ' '.join(content_parts)
            }
        except Exception as e:
            print(f"Error scraping {url}: {e}")
            return None
    
    def scrape_all(self, limit=20):
        """Scrape all customer stories"""
        links = self.scrape_customer_list()
        if not links:
            return []
        
        stories = []
        for i, url in enumerate(links[:limit]):
            print(f"Scraping {i+1}/{min(len(links), limit)}: {url}")
            story = self.scrape_customer_story(url)
            if story and story['content']:
                stories.append(story)
            time.sleep(1)
        
        return stories
    
    def save(self, stories, filename='customer_stories.json'):
        """Save stories to JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(stories, f, indent=2, ensure_ascii=False)
        print(f"Saved {len(stories)} stories")

if __name__ == "__main__":
    scraper = SamsaraCustomerScraper()
    stories = scraper.scrape_all()
    scraper.save(stories)
