import time
import random
import json
import utils
import os
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from utils import Browser

BASE_URL ="https://jiji.ng/search"



from selenium.common.exceptions import NoSuchElementException, TimeoutException

def scrape_page(search_term, max_retries=3):
    url = f"{BASE_URL}?query={search_term}"
    for attempt in range(1, max_retries + 1):
        try:
            results = []
            with Browser(headless=False) as browser:
                browser.driver.get(url)
                print(browser.driver.title)
                try:
                    browser.wait_for_presence(By.CLASS_NAME, "masonry-item", timeout=15)
                except TimeoutException:
                    print(f"attempt {attempt}: no products found, retrying")
                    time.sleep(random.uniform(1.5, 3.5))
                    continue
                total = load_all_products(browser.driver, "masonry-item")
                print(f"loaded {total} products after scrolling")
                products = browser.driver.find_elements(By.CLASS_NAME, "masonry-item")
                print(f"found {len(products)} products")

                for product in products:
                    try:
                        name = product.find_element(By.CLASS_NAME, "b-list-advert-base__data__title").text
                    except NoSuchElementException:
                        name = None
                    try:
                        price = product.find_element(By.CLASS_NAME, "b-list-advert-base__data__price").text
                    except NoSuchElementException:
                        price = None
                    try:
                        rating = product.find_element(By.CLASS_NAME, "b-list-advert-base__label__inner").text
                    except NoSuchElementException:
                        rating = None
                    try:
                        description = product.find_element(
                            By.CSS_SELECTOR, ".b-advert-title-inner.qa-advert-title.b-advert-title-inner--div"
                        ).text
                    except NoSuchElementException:
                        description = None

                    results.append({"name": name, "price": price, "rating": rating, "description": description})
                return results

        except Exception as e:
            print(f"attempt {attempt}/{max_retries} failed: {type(e).__name__}: {e}")
            if attempt == max_retries:
                return []
            time.sleep(random.uniform(1.5, 3.5))
def load_all_products(driver, selector, max_scrolls=50, pause=1.5):
    last_count = 0
    stable_rounds = 0

    for _ in range(max_scrolls):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(pause)

        current_count = len(driver.find_elements(By.CLASS_NAME, selector))

        if current_count == last_count:
            stable_rounds += 1
            if stable_rounds >= 3:  # no growth for 3 consecutive scrolls — assume done
                break
        else:
            stable_rounds = 0

        last_count = current_count

    return last_count

if __name__ == "__main__":
  # warm_up()
    data = scrape_page("table")
    with open("results_jiji.json", "w",encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False,indent=2)
    print(f"Done: {len(data)} products total")