from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    ElementClickInterceptedException,
    StaleElementReferenceException,
)
import time
import re
import urllib.request

# ==========================================
# LOGIN & DISTRIBUTION (10 PER BATCH)
# ==========================================

EMAIL = "sofia@gmail.com"
PASSWORD = "Sofia12345"
URL = "https://sortrleaddistribution-client.onrender.com/"

BATCH_SIZE = 10
FIRST_LEAD = 13
TOTAL_BATCHES = 2
TARGET_STATUS = "Completed"

# Real lead rows only (excludes the table header row)
ROW_SELECTOR = 'div[role="row"][data-rowindex], tbody tr'

# Case-insensitive match on the Leads menu item (works for "Leads" or "LEADS")
LEADS_MENU_XPATH = (
    "//li[contains(@class,'ps-menuitem-root')]"
    "[.//*[contains(translate(normalize-space(.), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', "
    "'abcdefghijklmnopqrstuvwxyz'), 'lead')]]"
)

# ==========================================
# STEP 1: OPEN CHROME
# ==========================================

driver = webdriver.Chrome()
driver.maximize_window()

wait = WebDriverWait(driver, 30)
slow_wait = WebDriverWait(driver, 120)  # for the first load / login (Render cold start)


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def warm_up_server(url, attempts=4, timeout=90):
    """Ping the site first so a sleeping Render server wakes up before the
    browser starts waiting on it."""
    print("Warming up the server (can take up to a minute if it was asleep)...")
    for attempt in range(1, attempts + 1):
        started = time.time()
        try:
            with urllib.request.urlopen(url, timeout=timeout) as response:
                response.read(1)
            print(f"Server responded in {time.time() - started:.1f}s.")
            return
        except Exception as error:
            print(f"Warm-up attempt {attempt}/{attempts} failed: {error}")
    print("Warm-up did not succeed; continuing anyway.")


def safe_click(element):
    driver.execute_script(
        "arguments[0].scrollIntoView({block:'center'});", element
    )
    try:
        element.click()
    except ElementClickInterceptedException:
        driver.execute_script("arguments[0].click();", element)


def click_text(text):
    element = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, f"//*[normalize-space()='{text}']")
        )
    )
    safe_click(element)
    return element


def get_lead_rows():
    """Visible lead rows that contain text (header row is not matched)."""
    rows = driver.find_elements(By.CSS_SELECTOR, ROW_SELECTOR)
    result = []
    for row in rows:
        try:
            if row.is_displayed() and row.text.strip():
                result.append(row)
        except StaleElementReferenceException:
            continue
    return result


def extract_lead_id(text):
    match = re.search(r"LD-\d+", text)
    return match.group(0) if match else None


def found_lead_ids():
    ids = set()
    for row in get_lead_rows():
        try:
            lead_id = extract_lead_id(row.text)
        except StaleElementReferenceException:
            continue
        if lead_id:
            ids.add(lead_id)
    return ids


def verify_batch(expected_ids):
    slow_wait.until(lambda d: set(expected_ids).issubset(found_lead_ids()))

    found = found_lead_ids()
    missing = [lead_id for lead_id in expected_ids if lead_id not in found]
    if missing:
        raise Exception(f"Missing leads: {', '.join(missing)}")

    print(f"[PASS] All {len(expected_ids)} expected leads are displayed.")


def open_leads_page():
    leads_menu = slow_wait.until(
        EC.element_to_be_clickable((By.XPATH, LEADS_MENU_XPATH))
    )
    safe_click(leads_menu)
    print("Leads menu clicked.")

    # Wait for real lead rows (not just the header)
    slow_wait.until(lambda d: len(get_lead_rows()) > 0)


# ==========================================
# UPDATE LEAD STATUS
# ==========================================

def update_lead_status(lead_id):
    print(f"Updating {lead_id}...")

    row_xpath = (
        f"//tr[contains(.,'{lead_id}')]"
        f" | //*[@role='row'][contains(.,'{lead_id}')]"
    )

    row = wait.until(
        EC.presence_of_element_located((By.XPATH, row_xpath))
    )

    driver.execute_script(
        "arguments[0].scrollIntoView({block:'center'});", row
    )

    dropdowns = row.find_elements(
        By.CSS_SELECTOR, "select, [role='combobox']"
    )

    if not dropdowns:
        raise Exception(f"Status dropdown not found for {lead_id}")

    dropdown = dropdowns[0]

    if dropdown.tag_name.lower() == "select":
        # NATIVE HTML DROPDOWN
        Select(dropdown).select_by_visible_text(TARGET_STATUS)
    else:
        # MATERIAL UI DROPDOWN
        driver.execute_script("arguments[0].click();", dropdown)

        option = wait.until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    f"//*[@role='option' and "
                    f"normalize-space()='{TARGET_STATUS}']",
                )
            )
        )
        option.click()

    # UPDATE OR SAVE BUTTON (only if the row has one)
    update_xpath = (
        ".//button[normalize-space()='Update' "
        "or normalize-space()='Save']"
    )

    try:
        WebDriverWait(driver, 5).until(
            lambda d: d.find_element(By.XPATH, row_xpath)
            .find_elements(By.XPATH, update_xpath)
        )
        row = driver.find_element(By.XPATH, row_xpath)
        driver.execute_script(
            "arguments[0].click();",
            row.find_elements(By.XPATH, update_xpath)[0],
        )
    except (TimeoutException, StaleElementReferenceException):
        # No Update/Save button: the status saves on selection
        pass

    # VERIFY STATUS (waits only as long as the app needs)
    wait.until(
        lambda d: TARGET_STATUS.lower()
        in d.find_element(By.XPATH, row_xpath).text.lower()
    )

    print(f"[PASS] {lead_id} marked as {TARGET_STATUS}.")


# ==========================================
# AUTOMATIC BATCH REQUEST & DISTRIBUTION
# ==========================================

def process_batch(batch_number):
    first = FIRST_LEAD + ((batch_number - 1) * BATCH_SIZE)

    expected_ids = [
        f"LD-{number}" for number in range(first, first + BATCH_SIZE)
    ]

    print("\n===================================")
    print(f"REQUESTING BATCH {batch_number}")
    print(f"Expected: LD-{first} to LD-{first + BATCH_SIZE - 1}")
    print("===================================")

    # REQUEST BATCH AUTOMATICALLY
    if batch_number == 1:
        button_text = "Request Batch / Load Leads"
    else:
        button_text = "Request Next Batch / Load Leads"

    request_button = slow_wait.until(
        EC.element_to_be_clickable(
            (
                By.XPATH,
                f"//*[self::button or @role='button']"
                f"[normalize-space()='{button_text}']",
            )
        )
    )

    safe_click(request_button)

    print(f"[PASS] Batch {batch_number} request submitted.")

    # WAIT FOR EXPECTED LEADS
    verify_batch(expected_ids)

    # UPDATE ALL LEADS IN THE BATCH, ONE BY ONE
    for lead_id in expected_ids:
        update_lead_status(lead_id)

    print("-----------------------------------")
    print(f"BATCH {batch_number}: TEST PASSED")
    print(f"{BATCH_SIZE} leads processed.")
    print("-----------------------------------")


# ==========================================
# MAIN TEST
# ==========================================

try:
    print("SCENARIO: LOGIN & DISTRIBUTION")
    print("-----------------------------------")

    # STEP 2: OPEN WEBSITE
    warm_up_server(URL)
    driver.get(URL)
    print("Website opened.")

    # STEP 3: ENTER EMAIL (the app shows "Loading..." first)
    email_field = slow_wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, "input[type='email']")
        )
    )
    email_field.clear()
    email_field.send_keys(EMAIL)
    print("Email entered.")

    # STEP 4: ENTER PASSWORD
    password_field = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, "input[type='password']")
        )
    )
    password_field.clear()
    password_field.send_keys(PASSWORD)
    print("Password entered.")

    # STEP 5: CLICK LOG IN
    login_button = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//button[normalize-space()='Log In']")
        )
    )
    login_button.click()
    print("Log In button clicked.")

    # STEP 6: VERIFY LOGIN
    slow_wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[normalize-space()='DASHBOARD']")
        )
    )
    print("[PASS] Login successful.")

    # STEP 7: CLICK LEADS AND VERIFY LEAD LIST
    open_leads_page()
    print("[PASS] Lead list displayed.")

    # STEP 8: AUTOMATICALLY PROCESS ALL BATCHES
    for batch_number in range(1, TOTAL_BATCHES + 1):
        process_batch(batch_number)

    # ==========================================
    # FINAL TEST RESULTS
    # ==========================================

    print("\n===================================")
    print("LOGIN & DISTRIBUTION: TEST PASSED")
    print("-----------------------------------")
    print(f"Total batches: {TOTAL_BATCHES}")
    print(f"Total leads processed: {TOTAL_BATCHES * BATCH_SIZE}")
    print(f"Final status: {TARGET_STATUS}")
    print("===================================")


except TimeoutException:
    print("\nTEST FAILED")
    print("A required element did not appear within the waiting time.")
    print("Current URL:", driver.current_url)
    print(
        "Page text:",
        driver.find_element(By.TAG_NAME, "body").text[:1500],
    )

except Exception as error:
    print("\nTEST FAILED")
    print("Unexpected error:")
    print(error)
    print("Current URL:", driver.current_url)

finally:
    input("\nPress Enter to close the browser...")
    driver.quit()