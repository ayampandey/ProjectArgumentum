from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import time

class Scraper:
    """
    A robust web scraper using Selenium to handle dynamic websites and bypass basic anti-scraping measures
    """
    def __init__(self):
        """
        Initializes the Selemium WebDriver.
        It sets up Chrome in headless mode for efficiency
        """
        try:
            options = webdriver.ChromeOptions()
            options.add_argument("--headless")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--window-size=1920,1080")
            options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")

            # Use webdriver-manager to automatically handle the driver
            service = ChromeService(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
            print("Selenium WebDriver initialized successfully.")

        except Exception as e:
            print(f"Error initializing WebDriver: {e}")
            self.driver = None

    def get_judgment_text(self, url):
        """
        Navigates to a URL, waits for content to load, and extracts judgment text.

        Args:
            url(str): The URL of the judgment page.

        Returns:
            str: The cleaned text of the judgment, or None if an error occurs.
        """
        if not self.driver:
            print("WebDriver not available. Cannot scrape.")
            return None

        try:
            print(f"Navigating to {url}...")
            self.driver.get(url)

            # Wait for the main content div to be present in the DOM.
            # This is a more reliable way to wait than a fixed time.sleep()
            # The selector targets the main content div on IndianKanoon.
            wait = WebDriverWait(self.driver, 20) # Wait up to 20 seconds
            wait.until(EC.presence_of_element_located((By.CLASS_NAME, 'judgments')))

            # Once the element is loaded, get the page source for BeautifulSoup
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')

            content_div = soup.find('div', class_='judgments')
            if not content_div:
                print(f"Warning: Could not find the 'judgments' div on {url} even after waiting.")
                return None

            # Extract and Clean Text
            text = content_div.get_text(separator='\n', strip=True)

            # A small delay to be polite
            time.sleep(1)

            return text

        except Exception as e:
            print(f"An error occured while scraping {url}: {e}")
            return None

    def close(self):
        """
        Properly closes the Selenium WebDriver session.
        """
        if self.driver:
            self.driver.quit()
            print("WebDriver session closed.")
