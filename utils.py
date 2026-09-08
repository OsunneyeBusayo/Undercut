import uuid
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException
from webdriver_manager.chrome import ChromeDriverManager

# Resolve once, share across all instances/threads
_DRIVER_PATH = ChromeDriverManager().install()

class Browser:
    def __init__(self, headless=False):
        chrome_options = webdriver.ChromeOptions()
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option("useAutomationExtension", False)
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--no-first-run")
        chrome_options.add_argument("--no-default-browser-check")
        chrome_options.add_argument("--disable-extensions")
        chrome_options.add_argument(f"--user-data-dir=/tmp/chrome-profile-{uuid.uuid4()}")
        if headless:
            chrome_options.add_argument("--headless=new")

        service = Service(_DRIVER_PATH)
        self.driver = webdriver.Chrome(service=service, options=chrome_options)

    def wait_for(self, by, value, timeout=10):
        return WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located((by, value))
        )

    def wait_for_clickable(self, by, value, timeout=10):
        return WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable((by, value))
        )

    def is_clickable(self, by, value, timeout=10):
        try:
            self.wait_for_clickable(by, value, timeout)
            return True
        except TimeoutException:
            return False

    def wait_for_presence(self, by, value, timeout=10):
        return WebDriverWait(self.driver, timeout).until(
            EC.presence_of_all_elements_located((by, value))
        )

    def quit(self):
        self.driver.quit()

    # Context manager support — this matters most for multithreading
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.quit()

def batch_run(search_term, total_pages, batch_size,scrape_page):
    all_results = []
    overall_start = time.perf_counter()

    for batch_start in range(1, total_pages + 1, batch_size):
        batch_pages = range(batch_start, min(batch_start + batch_size, total_pages + 1))
        batch_start_time = time.perf_counter()
        print(f"Starting batch: pages {batch_pages.start}-{batch_pages.stop - 1}")

        with ThreadPoolExecutor(max_workers=batch_size) as executor:
            futures = {}
            for p in batch_pages:
                futures[executor.submit(scrape_page, search_term, p)] = p
                time.sleep(0.3)

            for future in as_completed(futures):
                page_num = futures[future]
                try:
                    page_results = future.result()
                    all_results.extend(page_results)
                    print(f"  page {page_num}: {len(page_results)} products")
                except Exception as e:
                    print(f"  page {page_num} failed: {e}")

        batch_elapsed = time.perf_counter() - batch_start_time
        print(f"  batch took {batch_elapsed:.1f}s ({batch_elapsed / batch_size:.1f}s/page avg)")

    overall_elapsed = time.perf_counter() - overall_start
    print(f"\nTotal: {len(all_results)} products in {overall_elapsed:.1f}s "
          f"({overall_elapsed / total_pages:.1f}s/page avg)")

    return all_results