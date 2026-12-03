from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    ElementClickInterceptedException
)
import time
import re

# ==========================================
# SCENARIO 5: SEND AN EMAIL
# FIVE NEGATIVE TEST CASES
# ==========================================

# TEST ACCOUNT CREDENTIALS
EMAIL = "jamelamedriano31@gmail.com"
PASSWORD = "ABCabc123!"

# TEST DATA
LEAD_NAME = "Willow Boutique Demo 233"
EXPECTED_RECIPIENT = "lead233@demo-business233.example"

SUBJECT_TEMPLATE = (
    "Congratulations! You're Eligible for a Free Hot Water System Upgrade"
)

WEBSITE = "https://sortrleaddistribution-client.onrender.com/"

# ==========================================
# EMAIL MESSAGE
# ==========================================

MESSAGE_TEXT = """Dear Chille Mansi,

We are thrilled to inform you that you have been deemed eligible
for a FREE hot water system upgrade under our exclusive offer,
supported by State and Federal rebates.

For more information, please contact us.

Best regards,
Pancit Canton
"""

# ==========================================
# PLACEHOLDER VALUES
# ==========================================

PLACEHOLDER_VALUES = {
    "[Customer's Name]": "Chille Mansi",
    "[Your Contact Information]": "1300 000 000",
    "[Your Website URL]": "https://example.com",
    "[Telemarketer Name]": "Pancit Canton"
}

# ==========================================
# TEST CASES
# ==========================================

TEST_CASES = [
    {
        "name": "TEST 1: EMPTY FROM",
        "empty_field": "From"
    },
    {
        "name": "TEST 2: EMPTY TO",
        "empty_field": "To"
    },
    {
        "name": "TEST 4: EMPTY TEXT",
        "empty_field": "Text"
    }
]

# ==========================================
# CONFIGURE CHROME
# ==========================================

options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
options.add_argument("--force-device-scale-factor=1")

driver = webdriver.Chrome(options=options)

wait = WebDriverWait(driver, 60)
short_wait = WebDriverWait(driver, 15)

RESULTS = []


# ==========================================
# FIND INPUT FIELDS
# ==========================================

def find_input_by_label(label):

    if label == "To":

        elements = driver.find_elements(
            By.XPATH,
            f"//input[@value='{EXPECTED_RECIPIENT}']"
        )

        for element in elements:
            if element.is_displayed():
                return element

    selectors = [
        f"//label[normalize-space()='{label}']/following::input[1]",

        f"//*[normalize-space()='{label}']"
        "/ancestor::div[contains(@class,'MuiFormControl-root')]//input",

        f"//*[normalize-space()='{label}']/following::input[1]"
    ]

    for selector in selectors:

        elements = driver.find_elements(
            By.XPATH,
            selector
        )

        for element in elements:

            if element.is_displayed():
                return element

    raise Exception(
        f"Cannot locate {label} field."
    )


def fill_field(label, value):

    field = find_input_by_label(label)

    field.click()
    field.send_keys(Keys.CONTROL, "a")
    field.send_keys(Keys.BACKSPACE)

    if value:
        field.send_keys(value)

    return field


# ==========================================
# SUBJECT DROPDOWN
# ==========================================

def get_subject_dropdown():

    return wait.until(
        EC.element_to_be_clickable(
            (
                By.XPATH,
                "//*[normalize-space()='Subject']"
                "/ancestor::div[contains(@class,'MuiFormControl-root')]"
                "//*[self::div or self::input]"
                "[@role='combobox' or @aria-haspopup='listbox']"
            )
        )
    )


def select_subject():

    print("Opening Subject dropdown...")

    dropdown = get_subject_dropdown()
    dropdown.click()

    subject_option_xpath = (
        "//*[@role='option' and normalize-space(.)="
        "concat('Congratulations! You', \"'\", "
        "'re Eligible for a Free Hot Water System Upgrade')]"
    )

    subject_option = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, subject_option_xpath)
        )
    )

    subject_option.click()

    print("Subject template selected.")

    time.sleep(0.2)


# ==========================================
# CLEAR SUBJECT - TEST 3 AND TEST 5
# ==========================================

def clear_subject():

    print("Clearing Subject field...")

    subject_input = wait.until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, 'input[name="subject"]')
        )
    )

    driver.execute_script("""
        const input = arguments[0];

        const setter = Object.getOwnPropertyDescriptor(
            HTMLInputElement.prototype,
            'value'
        ).set;

        setter.call(input, '');

        input.dispatchEvent(
            new Event('input', { bubbles: true })
        );

        input.dispatchEvent(
            new Event('change', { bubbles: true })
        );
    """, subject_input)

    time.sleep(0.2)

    current_value = subject_input.get_attribute("value")
    dropdown = get_subject_dropdown()
    displayed_value = dropdown.text.strip()

    print("Hidden Subject value:", repr(current_value))
    print("Displayed Subject value:", repr(displayed_value))

    if current_value != "" or displayed_value != "":
        raise Exception(
            "Subject is still selected. "
            "MUI Select did not accept the empty value."
        )

    print("Subject successfully cleared.")
    print("Subject: EMPTY")


# ==========================================
# TEXT AREA
# ==========================================

def get_text_area():

    return wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//textarea[@name='text']")
        )
    )


def fill_text(value):

    text_area = get_text_area()

    text_area.click()
    text_area.send_keys(Keys.CONTROL, "a")
    text_area.send_keys(Keys.BACKSPACE)

    if value:
        text_area.send_keys(value)

    return text_area


# ==========================================
# WAIT FOR TEMPLATE TEXT
# ==========================================

def wait_for_template_text():

    text_area_xpath = "//textarea[@name='text']"

    wait.until(
        lambda d: bool(
            d.find_element(
                By.XPATH,
                text_area_xpath
            ).get_attribute("value").strip()
        )
    )

    text_area = get_text_area()
    message_text = text_area.get_attribute("value")

    for placeholder, replacement in PLACEHOLDER_VALUES.items():

        if placeholder in message_text:

            message_text = message_text.replace(
                placeholder,
                replacement
            )

            print("Replaced:", placeholder)

    fill_text(message_text)

    print("Email template text populated.")


# ==========================================
# TEST 1 ONLY: FIX TEMPLATE WAITING
# ==========================================

def wait_for_template_text_test1():

    print("Waiting for email template text (Test 1)...")

    text_area_xpath = "//textarea[@name='text']"
    message_text = ""

    try:
        WebDriverWait(driver, 12).until(
            lambda d: bool(
                d.find_element(
                    By.XPATH,
                    text_area_xpath
                ).get_attribute("value").strip()
            )
        )

        message_text = get_text_area().get_attribute("value")

    except TimeoutException:
        print(
            "Template text did not load in time. "
            "Using the prepared message for Test 1."
        )

    if not message_text.strip():
        message_text = MESSAGE_TEXT

    for placeholder, replacement in PLACEHOLDER_VALUES.items():

        if placeholder in message_text:

            message_text = message_text.replace(
                placeholder,
                replacement
            )

            print("Replaced:", placeholder)

    fill_text(message_text)

    print("Test 1 email text is ready.")


# ==========================================
# PREPARE EMAIL FIELDS
# ==========================================

def prepare_email(empty_field, test):

    print("\nPreparing email fields...")

    if empty_field == "From":
        fill_field("From", "")
        print("From: EMPTY")
    else:
        fill_field("From", EMAIL)
        print("From: FILLED")

    if empty_field == "To":
        fill_field("To", "")
        print("To: EMPTY")
    else:
        fill_field("To", EXPECTED_RECIPIENT)
        print("To: FILLED")

    if empty_field == "Subject":
        subject_value = ""
        print("Subject:", repr(subject_value))
        clear_subject()
    else:
        select_subject()
        print("Subject: FILLED")

    if empty_field == "Text":
        fill_text("")
        print("Text: EMPTY")

    elif empty_field == "Subject":
        fill_text(MESSAGE_TEXT)
        print("Text: FILLED")

    else:
        if empty_field == "From":
            wait_for_template_text_test1()
        else:
            wait_for_template_text()

        print("Text: FILLED")


# ==========================================
# OPEN EMAIL MODAL
# ==========================================

def open_email_modal():

    target_row_xpath = (
        "//*[@role='row' and "
        f".//*[normalize-space()='{LEAD_NAME}']]"
    )

    target_row = wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, target_row_xpath)
        )
    )

    icon = target_row.find_element(
        By.CSS_SELECTOR,
        'svg[data-testid="AttachEmailIcon"]'
    )

    email_button = icon.find_element(
        By.XPATH,
        "./ancestor::button[1]"
    )

    driver.execute_script(
        "arguments[0].scrollIntoView({block:'center'});",
        email_button
    )

    try:
        email_button.click()

    except ElementClickInterceptedException:
        driver.execute_script(
            "arguments[0].click();",
            email_button
        )

    wait.until(
        EC.visibility_of_element_located(
            (
                By.XPATH,
                "//*[normalize-space()='Send An Email']"
            )
        )
    )

    print("Email modal opened.")


# ==========================================
# CHECK VALIDATION
# ==========================================

def check_validation():

    time.sleep(0.3)

    modal = driver.find_elements(
        By.XPATH,
        "//*[normalize-space()='Send An Email']"
    )

    modal_open = any(
        element.is_displayed()
        for element in modal
    )

    if not modal_open:
        print("Validation failed: Modal closed.")
        return False

    invalid_fields = driver.execute_script(
        """
        return document.querySelectorAll(
            'input:invalid, textarea:invalid'
        ).length;
        """
    )

    error_selectors = [
        "[role='alert']",
        ".MuiFormHelperText-root.Mui-error",
        ".Mui-error"
    ]

    visible_errors = []

    for selector in error_selectors:

        elements = driver.find_elements(
            By.CSS_SELECTOR,
            selector
        )

        for element in elements:

            if element.is_displayed() and element.text.strip():
                visible_errors.append(element.text)

    if invalid_fields > 0:
        print("TEST PASSED: Browser validation detected.")
        return True

    if visible_errors:
        print("TEST PASSED: Application validation detected.")

        for error in visible_errors:
            print("Validation:", error)

        return True

    print("TEST FAILED: No validation detected.")
    return False


# ==========================================
# CLOSE EMAIL MODAL - IMPROVED
# ==========================================

def close_email_modal():

    modal_title_xpath = "//*[normalize-space()='Send An Email']"

    # Try common close controls, including MUI's CloseIcon.
    close_selectors = [
        "//button[@aria-label='Close']",
        "//button[@aria-label='close']",
        "//button[@title='Close']",
        "//button[normalize-space()='Cancel']",
        "//button[normalize-space()='Close']",
        "//button[.//*[name()='svg' and @data-testid='CloseIcon']]",
        "//*[@role='dialog']//button[.//*[name()='svg']]"
    ]

    modal_was_found = bool(
        driver.find_elements(By.XPATH, modal_title_xpath)
    )

    if not modal_was_found:
        print("No email modal is currently open.")
        return

    for selector in close_selectors:

        buttons = driver.find_elements(
            By.XPATH,
            selector
        )

        for button in buttons:

            try:
                if not button.is_displayed() or not button.is_enabled():
                    continue

                # Avoid clicking Send or any unrelated button.
                button_text = button.text.strip().lower()
                if button_text == "send":
                    continue

                driver.execute_script(
                    "arguments[0].click();",
                    button
                )

                try:
                    WebDriverWait(driver, 4).until(
                        EC.invisibility_of_element_located(
                            (By.XPATH, modal_title_xpath)
                        )
                    )

                    print(
                        "Current Send An Email modal closed. "
                        "Back on Leads page."
                    )
                    return

                except TimeoutException:
                    # Try the next close method.
                    pass

            except Exception:
                pass

    # Fallback 1: send Escape to the active element and body.
    try:
        driver.switch_to.active_element.send_keys(Keys.ESCAPE)
    except Exception:
        pass

    try:
        driver.find_element(
            By.TAG_NAME,
            "body"
        ).send_keys(Keys.ESCAPE)
    except Exception:
        pass

    try:
        WebDriverWait(driver, 5).until(
            EC.invisibility_of_element_located(
                (By.XPATH, modal_title_xpath)
            )
        )

        print(
            "Current Send An Email modal closed using Escape."
        )
        return

    except TimeoutException:
        pass

    # Fallback 2: click the visible MUI backdrop, if present.
    backdrops = driver.find_elements(
        By.CSS_SELECTOR,
        ".MuiBackdrop-root"
    )

    for backdrop in backdrops:

        try:
            if backdrop.is_displayed():
                driver.execute_script(
                    "arguments[0].click();",
                    backdrop
                )

                WebDriverWait(driver, 5).until(
                    EC.invisibility_of_element_located(
                        (By.XPATH, modal_title_xpath)
                    )
                )

                print(
                    "Current Send An Email modal closed "
                    "using the backdrop."
                )
                return

        except Exception:
            pass

    # Do not silently continue while the old modal remains open.
    raise TimeoutException(
        "Could not close the Send An Email modal. "
        "The modal is still visible."
    )


# ==========================================
# MAIN AUTOMATION
# ==========================================

try:

    print("\n==========================================")
    print("SCENARIO 5: SEND AN EMAIL")
    print("FIVE NEGATIVE TEST CASES")
    print("==========================================")

    # ==========================================
    # STEP 1: OPEN APPLICATION
    # ==========================================

    print("\nStep 1: Opening application...")
    driver.get(WEBSITE)

    # ==========================================
    # STEP 2: LOGIN
    # ==========================================

    print("\nStep 2: Logging in...")

    wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, 'input[type="email"]')
        )
    ).send_keys(EMAIL)

    driver.find_element(
        By.CSS_SELECTOR,
        'input[type="password"]'
    ).send_keys(PASSWORD)

    driver.find_element(
        By.XPATH,
        "//button[normalize-space()='Log In']"
    ).click()

    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[normalize-space()='DASHBOARD']")
        )
    )

    print("TEST PASSED: Login successful.")

    # ==========================================
    # STEP 3: OPEN LEADS PAGE
    # ==========================================

    print("\nStep 3: Opening Leads page...")

    leads_link = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//*[normalize-space()='Leads']")
        )
    )

    leads_link.click()

    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[normalize-space()='ASSIGNED LEADS']")
        )
    )

    print("Leads page opened.")

    # ==========================================
    # STEP 4: SEARCH TARGET LEAD
    # ==========================================

    print("\nStep 4: Searching for target lead...")

    search_box = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, 'input[placeholder="Search"]')
        )
    )

    search_box.clear()
    search_box.send_keys(LEAD_NAME)

    target_row_xpath = (
        "//*[@role='row' and "
        f".//*[normalize-space()='{LEAD_NAME}']]"
    )

    target_row = wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, target_row_xpath)
        )
    )

    if EXPECTED_RECIPIENT.lower() not in target_row.text.lower():
        raise Exception(
            "Expected recipient was not found."
        )

    print("TEST PASSED: Target lead verified.")

    # ==========================================
    # STEP 5: LOOP TEST 1, TEST 2, AND TEST 4
    # ==========================================

    for test in TEST_CASES:

        print("\n")
        print("==========================================")
        print(test["name"])
        print("==========================================")

        empty_field = test["empty_field"]

        try:
            open_email_modal()
            prepare_email(empty_field, test)

            print("\nFIELD CONFIGURATION")
            print("------------------------------------------")

            for field in ["From", "To", "Subject", "Text"]:
                status = (
                    "EMPTY"
                    if field == empty_field
                    else "FILLED"
                )
                print(field + ":", status)

            print("------------------------------------------")

            send_button_xpath = (
                "//button[@type='submit' and "
                "normalize-space()='Send']"
            )

            send_button = wait.until(
                EC.presence_of_element_located(
                    (By.XPATH, send_button_xpath)
                )
            )

            driver.execute_script(
                "arguments[0].scrollIntoView({block:'center'});",
                send_button
            )

            print("\nChecking Send button...")

            if not send_button.is_enabled():
                print("TEST PASSED: Send button is disabled.")
                result = "PASSED"
            else:
                print("Clicking Send button...")
                send_button.click()
                print("Send button clicked.")
                print("\nChecking validation...")

                passed = check_validation()
                result = "PASSED" if passed else "FAILED"

            RESULTS.append({
                "test": test["name"],
                "empty_field": empty_field,
                "result": result
            })

            print("\nRESULT:", result)

            close_email_modal()

        except Exception as test_error:

            print("\nTEST ERROR:", test["name"])
            print("Error type:", type(test_error).__name__)
            print("Error details:", test_error)

            # Prevent a second result entry if the test result
            # was already recorded before a modal-close problem.
            already_recorded = any(
                item["test"] == test["name"]
                for item in RESULTS
            )

            if not already_recorded:
                RESULTS.append({
                    "test": test["name"],
                    "empty_field": empty_field,
                    "result": "ERROR"
                })

            try:
                close_email_modal()
            except Exception as close_error:
                print("Modal cleanup issue:", close_error)

    # ==========================================
    # SEPARATE TEST 3: EMPTY SUBJECT
    # ==========================================

    test3 = {
        "name": "TEST 3: EMPTY SUBJECT",
        "empty_field": "Subject",
        "subject_value": ""
    }

    print("\n")
    print("==========================================")
    print(test3["name"])
    print("==========================================")

    try:
        print("Opening a NEW Send An Email modal for Test 3...")
        open_email_modal()

        prepare_email("Subject", test3)

        print("\nFIELD CONFIGURATION")
        print("------------------------------------------")

        for field in ["From", "To", "Subject", "Text"]:
            status = "EMPTY" if field == "Subject" else "FILLED"
            print(field + ":", status)

        print("------------------------------------------")

        send_button_xpath = (
            "//button[@type='submit' and "
            "normalize-space()='Send']"
        )

        send_button = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, send_button_xpath)
            )
        )

        driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});",
            send_button
        )

        print("\nChecking Send button...")

        if not send_button.is_enabled():
            print("TEST PASSED: Send button is disabled.")
            result = "PASSED"
        else:
            print("Clicking Send button...")
            send_button.click()
            print("Send button clicked.")
            print("\nChecking validation...")

            passed = check_validation()
            result = "PASSED" if passed else "FAILED"

        RESULTS.append({
            "test": test3["name"],
            "empty_field": "Subject",
            "result": result
        })

        print("\nRESULT:", result)

        close_email_modal()

    except Exception as test_error:

        print("\nTEST ERROR:", test3["name"])
        print("Error type:", type(test_error).__name__)
        print("Error details:", test_error)

        already_recorded = any(
            item["test"] == test3["name"]
            for item in RESULTS
        )

        if not already_recorded:
            RESULTS.append({
                "test": test3["name"],
                "empty_field": "Subject",
                "result": "ERROR"
            })

        try:
            close_email_modal()
        except Exception as close_error:
            print("Modal cleanup issue:", close_error)

    # ==========================================
    # SEPARATE TEST 5: EMPTY ALL FIELDS
    # ==========================================

    test5 = {
        "name": "TEST 5: EMPTY ALL FIELDS",
        "empty_field": "ALL"
    }

    print("\n")
    print("==========================================")
    print(test5["name"])
    print("==========================================")

    try:
        # Ensure the previous modal is closed before opening a new one.
        wait.until(
            EC.invisibility_of_element_located(
                (By.XPATH, "//*[normalize-space()='Send An Email']")
            )
        )

        print("Previous email modal is closed.")
        print("Opening a NEW Send An Email modal for Test 5...")

        open_email_modal()

        print("\nClearing ALL email fields...")

        # FROM
        fill_field("From", "")
        print("From: EMPTY")

        # TO
        fill_field("To", "")
        print("To: EMPTY")

        # SUBJECT
        clear_subject()
        print("Subject: EMPTY")

        # TEXT
        fill_text("")
        print("Text: EMPTY")

        print("\nFIELD CONFIGURATION")
        print("------------------------------------------")
        print("From: EMPTY")
        print("To: EMPTY")
        print("Subject: EMPTY")
        print("Text: EMPTY")
        print("------------------------------------------")

        send_button_xpath = (
            "//button[@type='submit' and "
            "normalize-space()='Send']"
        )

        send_button = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, send_button_xpath)
            )
        )

        driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});",
            send_button
        )

        print("\nChecking Send button...")

        if not send_button.is_enabled():
            print("TEST PASSED: Send button is disabled.")
            result = "PASSED"
        else:
            print("Clicking Send button...")
            send_button.click()
            print("Send button clicked.")
            print("\nChecking validation...")

            passed = check_validation()
            result = "PASSED" if passed else "FAILED"

        RESULTS.append({
            "test": test5["name"],
            "empty_field": "ALL (From, To, Subject, Text)",
            "result": result
        })

        print("\nRESULT:", result)

        close_email_modal()

    except Exception as test_error:

        print("\nTEST ERROR:", test5["name"])
        print("Error type:", type(test_error).__name__)
        print("Error details:", test_error)

        already_recorded = any(
            item["test"] == test5["name"]
            for item in RESULTS
        )

        if not already_recorded:
            RESULTS.append({
                "test": test5["name"],
                "empty_field": "ALL (From, To, Subject, Text)",
                "result": "ERROR"
            })

        try:
            close_email_modal()
        except Exception as close_error:
            print("Modal cleanup issue:", close_error)

    # ==========================================
    # STEP 6: FINAL TEST RESULTS
    # ==========================================

    print("\n")
    print("==========================================")
    print("FINAL TEST RESULTS")
    print("==========================================")

    for result in RESULTS:
        print("------------------------------------------")
        print("Test:", result["test"])
        print("Empty Field:", result["empty_field"])
        print("Result:", result["result"])

    # ==========================================
    # STEP 7: SUMMARY
    # ==========================================

    passed_count = sum(
        1 for item in RESULTS
        if item["result"] == "PASSED"
    )

    failed_count = sum(
        1 for item in RESULTS
        if item["result"] == "FAILED"
    )

    error_count = sum(
        1 for item in RESULTS
        if item["result"] == "ERROR"
    )

    print("\n==========================================")
    print("TEST EXECUTION SUMMARY")
    print("==========================================")

    print("Total Tests:", len(RESULTS))
    print("Passed:", passed_count)
    print("Failed:", failed_count)
    print("Errors:", error_count)

    print("==========================================")
    print("SCENARIO 5: AUTOMATION FINISHED")
    print("==========================================")

except TimeoutException:

    print("\nSCENARIO 5: TEST FAILED")
    print("A required element did not appear in time.")
    print("Current URL:", driver.current_url)

except Exception as error:

    print("\nSCENARIO 5: AUTOMATION ERROR")
    print("Error type:", type(error).__name__)
    print("Error details:", error)

finally:
    input("\nPress Enter to close the browser...")
    driver.quit()