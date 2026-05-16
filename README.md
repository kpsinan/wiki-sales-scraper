# Wikipedia Sales Scraper: Video Game Edition

A targeted Python web scraper built to extract, clean, and format data from [Wikipedia's Best-Selling Video Games](https://en.wikipedia.org/wiki/List_of_best-selling_video_games) list.

Unlike generic scraping tutorials, this project was built to handle real-world, messy HTML. It bypasses Wikipedia's complex use of merged table cells (`rowspan`) and cleans raw citation strings into usable data types for analysis.

## 🚀 Technical Highlights
* **Domain-Specific Parsing:** Uses DOM traversal (`find_parent`, `find_next_sibling`) to anchor data extraction to italicized (`<i>`) game titles, completely avoiding the data-shifting bugs caused by Wikipedia's merged platform columns.
* **Data Sanitization:** Implements a custom `_parse_sales_figure` method to strip out Wikipedia citation brackets (e.g., `82.9[b]`) and comma formatting, converting raw strings into clean Python `floats` ready for data science applications.
* **Connection Pooling:** Utilizes `requests.Session()` to maintain persistent connection configurations, demonstrating Senior-level networking habits.
* **Pragmatic Error Handling:** Fails fast and exits gracefully on non-200 HTTP statuses or shifting DOM structures without over-engineering exception blocks.

## 🛠️ Tech Stack
* **Language:** Python 3.10+
* **Libraries:** `requests`, `BeautifulSoup4`

## 💻 Usage

1. Clone the repository and install dependencies:
   ```bash
   pip install -r requirements.txt