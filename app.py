import streamlit as st
import pandas as pd
from playwright.sync_api import sync_playwright
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote_plus
city = "Bangalore"

# BUILD GOOGLE SEARCH LINK FOR AN INSTAGRAM PAGE
def build_instagram_search_link(business_name):
    query = f"{business_name} {city} Instagram page"
    return f"https://www.google.com/search?q={quote_plus(query)}"

# BUILD GOOGLE SEARCH LINK FOR AN FACEBOOK PAGE
def build_facebook_search_link(business_name):
    query = f"{business_name} {city} Facebook page"
    return f"https://www.google.com/search?q={quote_plus(query)}"

# -------------------------------
# URL COLLECTION
# -------------------------------
def get_listing_urls(page, search_term):
    try:
        url_s = f"https://www.google.com/maps/search/{search_term}"
        page.goto(url_s)

        panel_selector = "div[role='feed']"
        page.wait_for_selector(panel_selector, timeout=20000)
        results_panel = page.locator(panel_selector)

        previous_count = 0
        no_change_count = 0

        while True:
            results_panel.evaluate(
                "el => el.scrollTop = el.scrollHeight"
            )
            page.wait_for_timeout(2000)

            current_count = page.locator("a.hfpxzc").count()

            if current_count == previous_count:
                no_change_count += 1
            else:
                no_change_count = 0

            previous_count = current_count

            if no_change_count >= 5:
                break

        urls = set()

        links = page.locator("a.hfpxzc")

        for i in range(links.count()):
            href = links.nth(i).get_attribute("href")
            if href:
                urls.add(href)

        return list(urls)

    except Exception as e:
        print(f"Error gathering URLs: {e}")
        return []


# -------------------------------
# DETAILS SCRAPER
# -------------------------------
def get_social_links(website):
    if not website or website == "No Website":
        return "No", "No"

    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(website, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")

        instagram = "No"
        facebook = "No"
        
        for link in soup.find_all("a", href=True):
            href = link["href"].lower()
            if "instagram.com" in href:
                instagram = link["href"]
            elif "facebook.com" in href:
                facebook = link["href"]

        return instagram, facebook
    except:
        return "No", "No"


def scrape_listing(page, url):
    result = {
        "Name": "",
        "Phone": "",
        "Address": "",
        "Website": "None",
        "Instagram": "No default",
        "Facebook": "No default",
        "Google Maps URL": url
    }
    
    try:
        page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=30000
        )
        
        # Wait for the main title heading to load (h1.DUwDvf)
        name_selector = "h1.DUwDvf"
        page.wait_for_selector(name_selector, timeout=10000)
        result["Name"] = page.locator(name_selector).text_content().strip()
        
        # Address extraction
        try:
            address_loc = page.locator("button[data-item-id='address'] .Io6YTe")
            if address_loc.is_visible():
                result["Address"] = address_loc.text_content().strip()
        except:
            pass

        # Phone extraction
        try:
            phone_loc = page.locator("button[data-item-id^='phone:tel:']")
            if phone_loc.is_visible():
                aria_label = phone_loc.get_attribute("aria-label")
                result["Phone"] = aria_label.replace("Phone:", "").strip()
        except:
            pass

        # Website extraction
        try:
            web_loc = page.locator('a[data-item-id="authority"]')
            if web_loc.is_visible():
                result["Website"] = web_loc.get_attribute("href")
        except:
            pass        
    

        if result["Website"] != "None":
            insta, fb = get_social_links(result["Website"])
            
            if insta != "No":
                result["Instagram"] = insta
            else:
                result["Instagram"] = build_instagram_search_link(
                    result["Name"]
                )
            if fb != "No":
                result["Facebook"] = fb
            else:
                result["Facebook"] = build_facebook_search_link(
                    result["Name"]
                )

        else:

            result["Instagram"] = build_instagram_search_link(result["Name"])
            result["Facebook"] = build_facebook_search_link(result["Name"])

    except Exception as e:
        print(f"Error scraping card: {e}")

    return result


# -------------------------------
# MAIN SCRAPER RUNNER
# -------------------------------
def run_scraper(search_term, progress_bar):
    results = []

    with sync_playwright() as p:

        browser = p.chromium.launch(headless=False)

        context = browser.new_context()

        page = context.new_page()

        urls = get_listing_urls(page, search_term)

        total = len(urls)

        if total == 0:
            browser.close()
            return pd.DataFrame()

        for idx, url in enumerate(urls, start=1):
            data = scrape_listing(page, url)
            results.append(data)
            progress_bar.progress(idx / total)

        browser.close()

    return pd.DataFrame(results)
# -------------------------------
# STREAMLIT UI
# -------------------------------
st.set_page_config(
    page_title="Google Maps Data Scraper",
    layout="wide"
)

st.title("Google Maps Data Scraper")

search_term = st.text_input(
    "Enter the search term below, the tool will search Google Maps, extract business details and social links, and generate a downloadable lead list in CSV format.",
    value="cupids cafe bangalore"
)

if st.button("Start Scraping"):

    progress_bar = st.progress(0)

    with st.spinner("Scraping Google Maps..."):
        df = run_scraper(search_term, progress_bar)

    if not df.empty:

        st.success(f"Completed. {len(df)} records found.")
        df.insert(0, "S.No", range(1, len(df) + 1))
        df = df[
            [
                "S.No",
                "Name",
                "Google Maps URL",
                "Phone",
                "Address",
                "Website",
                "Instagram",
                "Facebook"
            ]
        ]
        st.dataframe(
            df,
            column_config={
                "Website": st.column_config.LinkColumn(
                    "Website",
                    help="Open Website",
                    width="medium"
                    #display_text="Open Website"
                ),
                "Instagram": st.column_config.LinkColumn(
                    "Instagram",
                    help="Open Instagram / Search Link",
                    width="medium"
                ),
                "Facebook": st.column_config.LinkColumn(
                    "Facebook",
                    help="Open Facebook",
                    width="medium"
                ),
                "Google Maps URL": st.column_config.LinkColumn(
                    "Google Maps URL",
                    help="Open Google Maps Listing",
                    display_text="Click to Open in Maps"
                ),
                "Address": st.column_config.TextColumn(
                    "Address",
                    width="medium"
                )
            },
            width='stretch',
            hide_index=True
        )

        df_csv = df.drop(columns=["Google Maps URL"])
        csv = df_csv.to_csv(index=False)

        # df_excel = df.drop(columns=["Google Maps URL"])
        # excel = df_excel.to_excel(index=False)

        # st.download_button(
        #     label="Download CSV",
        #     data=csv,
        #     file_name="maps_data.csv",
        #     mime="text/csv"
        # )

    else:
        st.error("No records found or execution failed.")