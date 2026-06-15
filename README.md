# Google Maps Lead Scraper

A Streamlit application that uses Playwright to scrape Google Maps business listings and generate lead lists.

## Features

* Search businesses on Google Maps
* Automatically scroll through all available results
* Extract:

  * Business Name
  * Phone Number
  * Address
  * Website
  * Instagram Link
  * Facebook Link
* Generate Google search links for Instagram and Facebook when direct links are not available
* Display results in Streamlit
* Export results to CSV

## Tech Stack

* Python
* Streamlit
* Playwright
* Pandas
* Requests
* BeautifulSoup

## Installation

Clone the repository:

```bash
git clone <your-repository-url>
cd google-maps-lead-scraper
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the environment:

### Windows

```bash
venv\Scripts\activate
```

### Git Bash

```bash
source venv/Scripts/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Install Playwright browsers:

```bash
playwright install
```

## Running the Application

```bash
streamlit run app.py
```

## Usage

1. Enter a search term such as:

   * cafes in bommanahalli
   * schools in bangalore
   * hospitals in electronic city

2. Click **Start Scraping**

3. Wait for the scraper to complete

4. Review results in the table

5. Download the CSV file

## Output Fields

* Name
* Phone
* Address
* Website
* Instagram
* Facebook

## Notes

* The application relies on Google Maps page structure and may require updates if Google changes its interface.
* Scraping large result sets may take several minutes.
* Use responsibly and comply with applicable website terms and policies.

## Version

Release 1.0
