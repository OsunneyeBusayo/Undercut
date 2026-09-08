import time
import random
import uuid
import tempfile
import os
import json
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from selenium.common.exceptions import TimeoutException

import utils
from utils import Browser

BASE_URL = "https://www.jumia.com.ng/catalog/"
TOTAL_PAGES = 50
BATCH_SIZE = 7

def scrape_page(search_term, page_num, max_retries=3):
    url = f"{BASE_URL}?q={search_term}&page={page_num}"

    for attempt in range(1, max_retries + 1):
        try:
            results = []
            with Browser(headless=True) as browser:
                browser.driver.get(url)
                browser.wait_for_presence(By.CSS_SELECTOR, "article.prd", timeout=10)
                products = browser.driver.find_elements(By.CSS_SELECTOR, "article.prd")

                time.sleep(10)

                for product in products:
                    browser.driver.execute_script(
                        "arguments[0].scrollIntoView({block:'center'});", product
                    )
                    try:
                        name = product.find_element(By.CLASS_NAME, "name").text
                    except NoSuchElementException:
                        name = None
                    try:
                        price = product.find_element(By.CLASS_NAME, "prc").text
                    except NoSuchElementException:
                        price = None
                    try:
                        width = product.find_element(
                            By.CSS_SELECTOR, ".stars._s .in"
                        ).get_attribute("style")
                        rating = float(width.split(":")[1].replace("%", "").replace(";", "").strip()) / 20
                    except NoSuchElementException:
                        rating = None

                    results.append({"name": name, "price": price, "rating": rating, "page": page_num})

            return results

        except Exception as e:
            print(f"  page {page_num} attempt {attempt}/{max_retries} failed: {type(e).__name__}")
            if attempt == max_retries:
                return []  # give up, return empty rather than crash the batch
            time.sleep(random.uniform(1.5, 3.5))  # backoff before retry




def warm_up():
    print("Warming up...")
    start = time.perf_counter()
    with Browser(headless=True) as browser:
        browser.driver.get("https://www.jumia.com.ng/")
        browser.wait_for(By.TAG_NAME, "body", timeout=15)
    print(f"Warm-up done in {time.perf_counter() - start:.1f}s")


if __name__ == "__main__":
    warm_up()
    data = utils.batch_run("table",TOTAL_PAGES,BATCH_SIZE,scrape_page)
    with open("results_jumia.json", "w") as f:
        json.dump(data, f, indent=2)
    print(f"Done: {len(data)} products total")