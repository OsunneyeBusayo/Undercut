import time
import random
import uuid
import tempfile
import os
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from selenium.common.exceptions import TimeoutException

import utils
from utils import Browser

BASE_URL = "https://www.konga.com/search"
BATCH_SIZE = 2
def scrape_page(search_term, page_num, max_retries=3):
    url = f"{BASE_URL}?q={search_term}&page={page_num-1}"
    for attempt in range(1, max_retries + 1):
        try:
            results = []
            with Browser(headless=True) as browser:
                browser.driver.get(url)
                time.sleep(5)
                browser.wait_for_presence(By.CSS_SELECTOR, '[data-test-id="product-card"]', timeout=10)
                products = browser.driver.find_elements(By.CSS_SELECTOR, '[data-test-id="product-card"]')

                for product in products:
                    browser.driver.execute_script(
                        "arguments[0].scrollIntoView({block:'center'});", product
                    )
                    try:
                        name = product.find_element(By.CSS_SELECTOR,'[data-test-id="product-card-title"]').text
                    except NoSuchElementException:
                        name = None
                    try:
                        price = product.find_element(
                            By.CSS_SELECTOR,
                            "span.text-xs.font-semibold.text-gray-900"
                        ).text
                    except NoSuchElementException:
                        price = None
                    stars = product.find_elements(By.CSS_SELECTOR, "svg.fill-yellow-400")
                    rating = len(stars) if stars else None

                    results.append({"name": name, "price": price, "rating": rating, "page": page_num})
                    browser.driver.save_screenshot(f"page-{page_num}.png")
                return results
        except Exception as e:
            print(f"  page {page_num} attempt {attempt}/{max_retries} failed: {type(e).__name__}")
            if attempt == max_retries:
                return []  # give up, return empty rather than crash the batch
            time.sleep(random.uniform(1.5, 3.5))  # backoff before retry

def get_total_pages(search_term, max_retries=3):
    url = f"{BASE_URL}?q={search_term}&page=1"

    for attempt in range(1, max_retries + 1):
        try:
            with Browser(headless=True) as browser:
                browser.driver.get(url)
                browser.wait_for_presence(By.CSS_SELECTOR, '[data-test-id="product-card"]', timeout=10)

                pagination = browser.driver.find_element(By.CSS_SELECTOR, 'nav[aria-label="Pagination"]')
                last_page_button = pagination.find_element(
                    By.CSS_SELECTOR, 'button[aria-label="Next page"]'
                ).find_element(By.XPATH, "preceding-sibling::button[1]")

                return int(last_page_button.get_attribute("aria-label").replace("Page ", ""))

        except Exception as e:
            print(f"get_total_pages attempt {attempt}/{max_retries} failed: {type(e).__name__}: {e}")
            if attempt == max_retries:
                raise  # don't silently continue with an unknown page count
            time.sleep(random.uniform(1.5, 3.5))
if __name__ == "__main__":
  # warm_up()
    data = utils.batch_run("sugar",get_total_pages("rice"),BATCH_SIZE,scrape_page)
    with open("results_konga.json", "w") as f:
        json.dump(data, f, indent=2)
    print(f"Done: {len(data)} products total")
