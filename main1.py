import json
import time
import winsound  # for sound alert (Windows only)
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup


# ========== Load URLs and Benchmark Prices from JSON ==========
try:
    with open("data.json", "r", encoding="utf-8") as f:
        data = json.load(f)
except Exception as e:
    print(f"Error loading data.json: {e}")
    data = []


# ========== Setup Chrome with webdriver-manager ==========
def setup_driver():
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # run without opening browser
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")

    try:
        driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()), options=chrome_options
        )
        return driver
    except Exception as e:
        print(f"Error setting up Chrome driver: {e}")
        return None


# ========== Function to get price ==========
def get_price(driver, url):
    try:
        driver.get(url)
        time.sleep(3)  # wait for page to load

        soup = BeautifulSoup(driver.page_source, "html.parser")
        price_section = soup.select_one("#corePriceDisplay_desktop_feature_div")

        if price_section:
            price_span = price_section.select_one("span.a-price-whole")
            if price_span:
                price_text = price_span.get_text(strip=True).replace(",", "")
                return int(price_text)  # convert to integer
    except Exception as e:
        print(f"Error fetching price for {url}: {e}")

    return None


# ========== Main Logic ==========
def check_prices():
    driver = setup_driver()
    if not driver:
        return

    for item in data:
        url = item.get("url")
        benchmark = item.get("benchmark_price")

        if not url or benchmark is None:
            print("Invalid record in JSON, skipping...")
            continue

        print(f"\nChecking product: {url}")
        price = get_price(driver, url)

        if price is not None:
            print(f" Current Price: {price} | Benchmark: {benchmark}")
            if price < benchmark:
                print("ALERT: Price is below benchmark! Playing sound...")
                try:
                    winsound.Beep(1000, 1000)  # 1000 Hz for 1 sec
                except Exception as e:
                    print(f"Beep failed: {e}")
            else:
                print("Price is above benchmark.")
        else:
            print("Could not fetch price.")

    driver.quit()


# ========== Run Every 1 Hour ==========
if __name__ == "__main__":
    while True:
        print("\n===== Starting New Price Check =====")
        check_prices()
        print("Waiting 1 hour before next check...\n")
        try:
            time.sleep(3600)  # wait 1 hour
        except KeyboardInterrupt:
            print("Program interrupted by user. Exiting...")
            break
