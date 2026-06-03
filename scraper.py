from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
import pandas as pd
import time
import argparse


def setup_driver(headless: bool = False) -> webdriver.Chrome:
    options = Options()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--lang=pt-BR")
    return webdriver.Chrome(options=options)


def scroll_feed(driver: webdriver.Chrome, pause: float = 2.0) -> None:
    """Scroll the results feed until no new results appear."""
    last_count = 0
    no_change_streak = 0

    while no_change_streak < 3:
        try:
            feed = driver.find_element(By.CSS_SELECTOR, 'div[role="feed"]')
            driver.execute_script(
                "arguments[0].scrollTop = arguments[0].scrollHeight", feed
            )
            time.sleep(pause)

            current = driver.find_elements(By.XPATH, '//a[contains(@href, "/place/")]')
            count = len(current)

            if count == last_count:
                no_change_streak += 1
            else:
                no_change_streak = 0
                last_count = count

        except NoSuchElementException:
            break


def get_place_links(driver: webdriver.Chrome) -> list:
    """Return unique (url, feed_name) tuples from the feed."""
    elements = driver.find_elements(By.XPATH, '//a[contains(@href, "/place/")]')
    seen = set()
    links = []
    for el in elements:
        href = el.get_attribute("href")
        if href and href not in seen:
            seen.add(href)
            feed_name = (el.get_attribute("aria-label") or el.text or "").strip()
            links.append((href, feed_name))
    return links


def extract_text(driver: webdriver.Chrome, selectors: list, default: str = "") -> str:
    """Try multiple CSS selectors and return the first match."""
    for selector in selectors:
        try:
            el = driver.find_element(By.CSS_SELECTOR, selector)
            text = el.text.strip()
            if text:
                return text
        except NoSuchElementException:
            continue
    return default


def scrape_place(driver: webdriver.Chrome, url: str, feed_name: str = "") -> dict:
    """Navigate to a place detail page and extract all available fields."""
    record = {
        "nome": "",
        "avaliacao": "",
        "num_avaliacoes": "",
        "categoria": "",
        "endereco": "",
        "telefone": "",
        "site": "",
        "url": url,
    }

    try:
        driver.get(url)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "h1"))
        )
    except TimeoutException:
        record["nome"] = feed_name
        return record

    # Name
    record["nome"] = extract_text(driver, ["h1.DUwDvf", "h1"]).split(":")[0].strip()
    if not record["nome"]:
        record["nome"] = feed_name

    # Rating
    record["avaliacao"] = extract_text(
        driver, ['div.F7nice span[aria-hidden="true"]', 'span.MW4etd']
    )

    # Review count
    try:
        el = driver.find_element(By.CSS_SELECTOR, "div.F7nice span[aria-label]")
        record["num_avaliacoes"] = (
            el.get_attribute("aria-label")
            .replace("avaliações", "")
            .replace("avaliação", "")
            .strip()
        )
    except NoSuchElementException:
        pass

    # Category
    record["categoria"] = extract_text(
        driver, ["button.DkEaL", 'span[jsaction*="category"]']
    )

    # Address
    try:
        el = driver.find_element(By.CSS_SELECTOR, 'button[data-item-id="address"]')
        record["endereco"] = el.text.strip()
    except NoSuchElementException:
        pass

    # Phone
    try:
        els = driver.find_elements(
            By.XPATH, '//button[starts-with(@data-item-id, "phone")]'
        )
        if els:
            label = els[0].get_attribute("aria-label") or ""
            record["telefone"] = (
                label.replace("Número de telefone:", "")
                .replace("Telefone:", "")
                .replace("Phone:", "")
                .strip()
            )
    except Exception:
        pass

    # Website
    try:
        el = driver.find_element(By.CSS_SELECTOR, 'a[data-item-id="authority"]')
        record["site"] = el.get_attribute("href") or ""
    except NoSuchElementException:
        pass

    return record


def main():
    parser = argparse.ArgumentParser(
        description="Google Maps scraper — extracts business name, rating, address, phone and website."
    )
    parser.add_argument(
        "--query",
        default="buffet infantil São Paulo",
        help='Search term (default: "buffet infantil São Paulo")',
    )
    parser.add_argument(
        "--output",
        default="results.csv",
        help="Output CSV filename (default: results.csv)",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run Chrome in headless mode (no visible browser window)",
    )
    args = parser.parse_args()

    query = args.query.replace(" ", "+")
    url = f"https://www.google.com/maps/search/{query}"

    print(f"\n🔍 Query   : {args.query}")
    print(f"📄 Output  : {args.output}")
    print(f"🖥  Headless: {args.headless}\n")

    driver = setup_driver(headless=args.headless)

    try:
        driver.get(url)
        time.sleep(5)

        print("⏳ Scrolling feed to load all results...")
        scroll_feed(driver)

        links = get_place_links(driver)
        print(f"✅ Found {len(links)} places. Collecting details...\n")

        results = []
        for i, (link, feed_name) in enumerate(links, 1):
            print(f"  [{i:>3}/{len(links)}] Scraping...", end="\r")
            record = scrape_place(driver, link, feed_name)
            if record["nome"]:
                results.append(record)
            time.sleep(1.2)

        df = pd.DataFrame(results).drop_duplicates(subset=["nome"])
        df.to_csv(args.output, index=False, encoding="utf-8-sig")

        print(f"\n\n✅ Done! {len(df)} places saved to '{args.output}'")
        print(df[["nome", "avaliacao", "telefone", "site"]].head(10).to_string(index=False))

    finally:
        driver.quit()


if __name__ == "__main__":
    main()
