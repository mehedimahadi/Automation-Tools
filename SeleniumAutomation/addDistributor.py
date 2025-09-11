from selenium import webdriver
from selenium.webdriver import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException, ElementClickInterceptedException
import time
import pandas as pd


class DistributorAutomation:
    """Handles automation of distributor creation with retries."""

    def __init__(self, driver, matrix, max_retries=3):
        self.driver = driver
        self.wait = WebDriverWait(driver, 100)
        self.matrix = matrix
        self.max_retries = max_retries

    def login(self, username, password):
        """Logs into the application with provided credentials."""
        self.driver.get("http:")

        try:
            username_field = self.wait.until(EC.presence_of_element_located((By.ID, "Username")))
            password_field = self.wait.until(EC.presence_of_element_located((By.ID, "passwordInput")))

            username_field.send_keys(username)
            password_field.send_keys(password)

            login_button = self.wait.until(EC.element_to_be_clickable((By.XPATH, "/html/body/div/div/div[2]/div/form/button")))
            login_button.click()

            self.wait.until(EC.presence_of_element_located((By.CLASS_NAME, "das-title-bg")))
            print("✅ Login successful.")
        except TimeoutException:
            print("❌ Login failed: Page elements not found.")

    def open_configuration(self):
        """Navigates to the distributor configuration page."""
        try:
            config_menu = self.wait.until(EC.element_to_be_clickable(
                (By.XPATH, "/html/body/div/aside/div[2]/div[4]/div/div/nav/ul/li[2]/a")))
            config_menu.click()

            distributor_config = self.wait.until(EC.element_to_be_clickable(
                (By.XPATH, "/html/body/div/aside/div[2]/div[4]/div/div/nav/ul/li[2]/ul/li[1]/a/p")))
            distributor_config.click()

            print("✅ Configuration page opened.")
        except TimeoutException:
            print("❌ Failed to open configuration page.")

    def create_distributor(self):
        """Iterates through Excel data and creates distributors with retry handling."""
        for k, row in enumerate(self.matrix):
            distributor_name = str(row[2]).strip() if row[2] else "Unknown"

            for attempt in range(1, self.max_retries + 1):
                try:
                    print(f"\n➡️ Processing distributor {k+1}: {distributor_name} (Attempt {attempt})")

                    # Open distributor page
                    distributor = self.wait.until(EC.element_to_be_clickable(
                        (By.XPATH, "/html/body/div/div[1]/div/div/div/div[1]/div/div[1]/ul/li[7]/a")))
                    distributor.click()

                    create_button = self.wait.until(EC.element_to_be_clickable(
                        (By.XPATH, "/html/body/div/div[1]/div/div/div/div[1]/div/div[2]/div/div[1]/div[1]/div/div/div/div/div[6]/a")))
                    create_button.click()

                    # Representative
                    self.select_dropdown(
                        "/html/body/div/div[1]/div/div/div/div/div/form/div/div[1]/fieldset/div[1]/div[1]/span[1]/span[1]/span/span[1]",
                        row[10]
                    )

                    # Fill details
                    self.fill_input("txtStockiestName", row[2])
                    self.fill_input("txtProviderName", row[3])
                    self.fill_input("txtphonenmbr", row[7])
                    self.fill_input("txtStockiestAddress", row[6])
                    self.fill_input("txtnid", row[7])
                    self.fill_input("txtOPbalance", row[13])

                    # Dropdowns
                    self.select_dropdown(
                        "/html/body/div/div[1]/div/div/div/div/div/form/div/div[1]/fieldset/div[3]/div[9]/span[1]/span[1]/span/span[1]",
                        row[4]
                    )
                    self.select_dropdown(
                        "/html/body/div/div[1]/div/div/div/div/div/form/div/div[1]/fieldset/div[3]/div[10]/span[1]/span[1]/span/span[1]",
                        row[5]
                    )
                    self.select_dropdown(
                        "/html/body/div/div[1]/div/div/div/div/div/form/div/div[1]/fieldset/div[3]/div[11]/span[1]/span[1]/span/span[1]",
                        row[12]
                    )

                    save = self.wait.until(EC.element_to_be_clickable(
                        (By.XPATH, "/html/body/div/div[1]/div/div/div/div/div/div/div/div[3]/button/span")))
                    save.click()

                    print(f"✅ Distributor '{distributor_name}' added successfully.")
                    break

                except (TimeoutException, NoSuchElementException, ElementClickInterceptedException) as e:
                    print(f"⚠️ Error while adding distributor '{distributor_name}': {e}")
                    if attempt < self.max_retries:
                        print("🔄 Retrying...")
                        time.sleep(3)
                    else:
                        print(f"❌ Failed to add distributor '{distributor_name}' after {self.max_retries} attempts.")

    def fill_input(self, element_id, value):
        """Helper method to fill input fields by ID."""
        if value is None or str(value).lower() == "nan":
            return  # Skip empty values
        field = self.wait.until(EC.presence_of_element_located((By.ID, element_id)))
        field.clear()
        field.send_keys(str(value).strip())
        field.send_keys(Keys.RETURN)

    def select_dropdown(self, xpath, value):
        """Helper method to select values from dropdown menus."""
        if value is None or str(value).lower() == "nan":
            return  # Skip empty values
        dropdown = self.wait.until(EC.element_to_be_clickable((By.XPATH, xpath)))
        dropdown.click()
        time.sleep(1)

        search_box = self.wait.until(EC.presence_of_element_located((By.CLASS_NAME, "select2-search__field")))
        search_box.send_keys(str(value).strip())
        search_box.send_keys(Keys.RETURN)


if __name__ == "__main__":
    # Load Excel file
    df = pd.read_excel(r"D:\Projects\EH & Agrovet Ltd\dealer database 280725.xlsx", engine="openpyxl")
    matrix = df.values.tolist()

    # Setup ChromeDriver
    service = Service(r"D:\Automation\chromedriver-win64 (2)\chromedriver-win64\chromedriver.exe")
    driver = webdriver.Chrome(service=service)

    try:
        bot = DistributorAutomation(driver, matrix)
        bot.login("Mehedi", "Mehedi123")
        bot.open_configuration()
        bot.create_distributor()
    finally:
        driver.quit()
        print("🚪 Browser closed.")
