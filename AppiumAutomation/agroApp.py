from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
import time
import values   # Import inputs from values.py


class AgroAutomation:
    def __init__(self):
        options = UiAutomator2Options()
        options.platform_name = "Android"
        options.device_name = "emulator-5554"
        options.automation_name = "UiAutomator2"
        options.no_reset = True

        self.driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
        self.wait = WebDriverWait(self.driver, 20)

    def open_app(self):
        """Find and launch Demo Agro app"""
        for _ in range(5):
            try:
                app_icon = self.driver.find_element(
                    AppiumBy.ANDROID_UIAUTOMATOR,
                    'new UiSelector().text("Demo Agro")'
                )
                app_icon.click()
                print("✅ Demo Agro App Launched")
                return
            except:
                try:
                    self.driver.find_element(
                        AppiumBy.ANDROID_UIAUTOMATOR,
                        'new UiScrollable(new UiSelector().scrollable(true)).scrollBackward()'
                    )
                except:
                    print("❌ Unable to scroll further.")
                    break
        raise Exception("App not found after scrolling.")

    def login(self):
        """Login with username & password"""
        fields = self.wait.until(EC.presence_of_all_elements_located(
            (AppiumBy.CLASS_NAME, "android.widget.EditText")
        ))

        if len(fields) >= 2:
            fields[0].send_keys(values.USERNAME)
            self.driver.press_keycode(66)
            print(f"Username: {values.USERNAME}")

            fields[1].send_keys(values.PASSWORD)
            self.driver.press_keycode(66)
            print(f"Password: {values.PASSWORD}")
        else:
            raise Exception("Login fields not found.")

    def make_payment(self):
        """Navigate and create payment"""
        # Navigate Payment -> New Payment -> Overall
        self.wait_and_click('Payment')
        self.wait_and_click('New Payment')
        self.wait_and_click('Overall')

        # Select Fiscal Year
        self.select_dropdown("- Year -", values.FISCAL_YEAR)

        # Select Territory
        self.select_dropdown("- Select Territory -", values.TERRITORY)

        # Select Stockiest
        self.select_dropdown("- Select Stockiest -", values.STOCKIEST)

        # Enter M.R. Number & Payment Amount
        fields = self.wait.until(EC.presence_of_all_elements_located(
            (AppiumBy.CLASS_NAME, "android.widget.EditText")
        ))

        if len(fields) >= 2:
            fields[0].send_keys(values.MR_NUMBER)
            self.driver.press_keycode(66)
            print(f"M.R. Number: {values.MR_NUMBER}")

            fields[1].send_keys(values.PAYMENT_AMOUNT)
            self.driver.press_keycode(66)
            print(f"Payment Amount: {values.PAYMENT_AMOUNT}")

        # Select Payment Method
        self.select_dropdown("-- Select Payment Method --", values.PAYMENT_METHOD)

        # Pick Date
        self.wait_and_click("Payment Date")
        self.wait_and_click("OK")

        # Next
        self.wait_and_click("Next")

    def wait_and_click(self, description):
        el = self.wait.until(EC.presence_of_element_located((
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().descriptionContains("{description}")'
        )))
        el.click()

    def select_dropdown(self, dropdown_text, select_value):
        """Click dropdown and select value"""
        self.wait_and_click(dropdown_text)
        self.wait_and_click(select_value)

    def quit(self):
        self.driver.quit()


if __name__ == "__main__":
    automate = AgroAutomation()
    automate.open_app()
    time.sleep(3)
    automate.login()
    time.sleep(3)
    automate.make_payment()
    time.sleep(3)
    automate.quit()
