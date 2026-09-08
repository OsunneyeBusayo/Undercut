from concurrent.futures import ThreadPoolExecutor
import time
from utils import Browser

def load_page(n):
    start = time.perf_counter()
    with Browser(headless=True) as browser:
        browser.driver.get("https://example.com")
        elapsed = time.perf_counter() - start
        print(f"page {n} loaded in {elapsed:.1f}s")
    return elapsed

start = time.perf_counter()
with ThreadPoolExecutor(max_workers=2) as executor:
    list(executor.map(load_page, [1, 2]))
print(f"total: {time.perf_counter() - start:.1f}s")