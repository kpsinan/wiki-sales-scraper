import csv
import sys
import requests
from bs4 import BeautifulSoup

TARGET_URL = "https://en.wikipedia.org/wiki/List_of_best-selling_video_games"

class WikiSalesExtractor:
    def __init__(self):
        # Using a Session is a good senior dev habit for connection pooling, 
        # even if we're only making one request right now.
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        })

    def get_page_html(self):
        print(f"-> Fetching Wikipedia page...")
        resp = self.session.get(TARGET_URL, timeout=10)
        
        # Pragmatic error handling: if it's not 200, just bail out. 
        # No need for 4 layers of try/except blocks.
        if resp.status_code != 200:
            print(f"Fatal: Wikipedia returned status code {resp.status_code}")
            sys.exit(1)
            
        return resp.text

    def _parse_sales_figure(self, raw_text):
        """
        Business logic: Wikipedia sales numbers are messy text like '82.9[b]'.
        We need actual floats so the resulting CSV is useful for data analysis.
        """
        # Strip out Wiki citation brackets like [a], [b], etc.
        clean_text = raw_text.split('[')[0].strip()
        # Remove commas just in case editors format numbers as '50,000'
        clean_text = clean_text.replace(',', '')
        
        try:
            return float(clean_text)
        except ValueError:
            return 0.0  # Fallback for empty or corrupted cells

    def extract_top_games(self, html):
        soup = BeautifulSoup(html, "html.parser")
        
        # Grab the first wikitable on the page
        wiki_table = soup.find("table", class_="wikitable")
        if not wiki_table:
            raise ValueError("Wikipedia DOM changed; couldn't locate the main 'wikitable'.")

        extracted_games = []
        
        # Skip the header row
        for row in wiki_table.find_all("tr")[1:]:
            
            # Wikipedia relies heavily on rowspan for merged cells (like platforms), 
            # which breaks strict column indexing. Game titles are always wrapped in <i>.
            title_node = row.find("i")
            if not title_node:
                continue
                
            game_title = title_node.text.strip()
            
            # Navigate relative to the title to find the other columns safely
            title_td = title_node.find_parent(["td", "th"])
            sales_td = title_td.find_next_sibling(["td", "th"])
            platform_td = sales_td.find_next_sibling(["td", "th"]) if sales_td else None
            date_td = platform_td.find_next_sibling(["td", "th"]) if platform_td else None

            if not sales_td or not date_td:
                continue
                
            # Run the sales string through our cleaner
            sales_millions = self._parse_sales_figure(sales_td.text)
            
            # Clean citations off the release dates too
            release_date = date_td.text.split('[')[0].strip()

            extracted_games.append({
                "game_title": game_title,
                "sales_millions": sales_millions,
                "release_date": release_date
            })

        return extracted_games


if __name__ == "__main__":
    extractor = WikiSalesExtractor()
    html_content = extractor.get_page_html()
    
    games_data = extractor.extract_top_games(html_content)
    print(f"-> Successfully extracted {len(games_data)} games.")
    
    # Let standard Python IO exceptions bubble up naturally
    output_file = "wiki_top_games.csv"
    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["game_title", "sales_millions", "release_date"])
        writer.writeheader()
        writer.writerows(games_data)
        
    print(f"-> Data saved to {output_file}")