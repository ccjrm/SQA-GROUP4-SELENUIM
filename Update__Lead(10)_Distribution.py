from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    ElementClickInterceptedException,
    WebDriverException,
)
import re
import time

# ==========================================
# TEL04: UPDATE 10 LEADS AND VERIFY BATCH 2
# Expected: after all 10 leads are successfully updated,
# the website automatically distributes 10 new leads.
# ==========================================

# TEST ACCOUNT
EMAIL = "lilac@gmail.com"
PASSWORD = "Cornbeef2!"
URL = "https://sortrleaddistribution-client.onrender.com/"

# TEST DATA
EXPECTED_LEAD_COUNT = 10
CALL_DISPOSITION = "Warm Lead"
PHONE_NUMBER = "61269310073"
REMARKS = "Updated by automated test - Warm Lead"
BATCH2_TIMEOUT = 180
POLL_INTERVAL = 4

if not CALL_DISPOSITION.strip():
    raise ValueError("CALL_DISPOSITION must not be empty.")
if not REMARKS.strip():
    raise ValueError("REMARKS must not be empty.")

ROW_SELECTOR = 'div[role="row"][data-rowindex]'

LEADS_MENU_XPATH = (
    "//li[contains(@class,'ps-menuitem-root')]"
    "[.//*[contains(translate(normalize-space(.), "
    "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'lead')]]"
)

SUBMIT_BUTTON_XPATH = (
    "//div[@role='dialog']//button[contains(normalize-space(),'UPDATE')] | "
    "//button[normalize-space()='UPDATE'] | "
    "//button[@type='submit']"
)

UPDATING_XPATH = (
    "//*[contains(normalize-space(.), 'Updating, please wait')][not(*)]"
)

DIALOG_XPATH = (
    "//div[@role='dialog'] | "
    "//*[contains(@class,'MuiModal-root')]"
)

# ==========================================
# CHROME SETUP
# ==========================================

options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
options.add_argument("--force-device-scale-factor=1")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-gpu")
options.add_argument("--disable-extensions")
options.add_argument("--no-first-run")

driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 30)

results = []


# ==========================================
# HELPERS
# ==========================================

def safe_click(element):
    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center'});", element
    )
    try:
        element.click()
    except ElementClickInterceptedException:
        driver.execute_script("arguments[0].click();", element)


def clear_and_type(element, value):
    element.click()
    element.send_keys(Keys.CONTROL, "a")
    element.send_keys(Keys.BACKSPACE)
    if value:
        element.send_keys(value)


def page_is_not_found():
    try:
        return driver.find_element(By.TAG_NAME, "body").text.strip().startswith(
            "Not Found"
        )
    except WebDriverException:
        return False


def dialog_is_open():
    return any(
        element.is_displayed()
        for element in driver.find_elements(By.XPATH, DIALOG_XPATH)
    )


def close_modals():
    for _ in range(3):
        if not dialog_is_open():
            return
        ActionChains(driver).send_keys(Keys.ESCAPE).perform()
        try:
            WebDriverWait(driver, 3).until(
                lambda d: not dialog_is_open()
            )
            return
        except TimeoutException:
            pass


def login():
    email_field = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, 'input[type="email"]')
        )
    )
    email_field.clear()
    email_field.send_keys(EMAIL)

    password_field = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, 'input[type="password"]')
        )
    )
    password_field.clear()
    password_field.send_keys(PASSWORD)

    login_button = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//button[normalize-space()='Log In']")
        )
    )
    safe_click(login_button)

    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, LEADS_MENU_XPATH)
        )
    )


def recover_if_broken_page():
    if page_is_not_found():
        print("  App opened a Not Found page. Returning to the app...")
        driver.get(URL)

        wait.until(
            lambda d: d.execute_script(
                "return document.readyState"
            ) == "complete"
        )

        wait.until(
            lambda d: d.find_elements(
                By.CSS_SELECTOR, 'input[type="email"]'
            )
            or d.find_elements(By.XPATH, LEADS_MENU_XPATH)
        )

        if driver.find_elements(By.CSS_SELECTOR, 'input[type="email"]'):
            login()

        wait.until(
            EC.visibility_of_element_located(
                (By.XPATH, LEADS_MENU_XPATH)
            )
        )


def wait_for_rows_stable(timeout=8):
    end_time = time.time() + timeout
    previous_count = -1
    stable_checks = 0

    while time.time() < end_time:
        count = len(driver.find_elements(By.CSS_SELECTOR, ROW_SELECTOR))

        if count > 0 and count == previous_count:
            stable_checks += 1
            if stable_checks >= 2:
                return
        else:
            stable_checks = 0

        previous_count = count
        time.sleep(0.3)


def get_lead_rows():
    return driver.find_elements(By.CSS_SELECTOR, ROW_SELECTOR)


def lead_key(row):
    """
    Use the lead's data-id when available.
    Otherwise use the first grid cell, expected to be the Lead ID column.
    """
    data_id = row.get_attribute("data-id")
    if data_id and data_id.strip():
        return data_id.strip()

    cells = row.find_elements(
        By.CSS_SELECTOR, '[role="gridcell"], [role="cell"]'
    )
    if cells:
        return cells[0].text.strip()

    return ""


def lead_summary(row):
    parts = [
        part.strip()
        for part in row.text.split("\n")
        if part.strip()
    ]
    return " | ".join(parts[:3])


def find_row(key):
    # First try the application's data-id attribute.
    rows = driver.find_elements(
        By.CSS_SELECTOR,
        f'{ROW_SELECTOR}[data-id="{key}"]'
    )
    if rows:
        return rows[0]

    # Otherwise match the first table cell, which should contain the Lead ID.
    xpath = (
        f"{ROW_SELECTOR}"
        f"[.//*[@role='gridcell' or @role='cell'][1]"
        f"[normalize-space()={repr(key)}]]"
    )
    rows = driver.find_elements(By.XPATH, xpath)
    return rows[0] if rows else None


def open_leads_page(force=True):
    recover_if_broken_page()
    close_modals()

    if not force and get_lead_rows():
        return

    leads_link = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, LEADS_MENU_XPATH)
        )
    )
    safe_click(leads_link)

    wait.until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, ROW_SELECTOR)
        )
    )
    wait_for_rows_stable()


def find_field(name, label_text, dropdown_index=None):
    is_dropdown = dropdown_index is not None

    if is_dropdown:
        found = driver.find_elements(
            By.XPATH,
            f"//input[@name='{name}']/preceding-sibling::*[@role='combobox']"
        )
    else:
        found = driver.find_elements(By.NAME, name)

    if found:
        return found[0]

    labels = driver.find_elements(
        By.XPATH,
        f"//label[starts-with(normalize-space(), '{label_text}')]"
    )

    for label in labels:
        if is_dropdown:
            label_id = label.get_attribute("id")
            if label_id:
                boxes = driver.find_elements(
                    By.XPATH,
                    f"//*[@role='combobox'][contains(@aria-labelledby, '{label_id}')]"
                )
                if boxes:
                    return boxes[0]
        else:
            target_id = label.get_attribute("for")
            if target_id:
                inputs = driver.find_elements(
                    By.XPATH, f"//*[@id='{target_id}']"
                )
                if inputs:
                    return inputs[0]

    if is_dropdown:
        boxes = driver.find_elements(
            By.XPATH,
            "(//div[@role='dialog'] | "
            "//*[contains(@class,'MuiModal-root')])"
            "//*[@role='combobox']"
        )
        if dropdown_index < len(boxes):
            return boxes[dropdown_index]

    return None


def phone_field():
    return find_field("phonenumber", "Phone Number")


def remarks_field():
    return find_field("remarks", "Remarks")


def disposition_dropdown():
    # Assumes Type is dropdown 1 and Call Disposition is dropdown 2.
    return find_field(
        "calldisposition",
        "Call Disposition",
        dropdown_index=1
    )


def select_disposition(value):
    dropdown = wait.until(
        lambda d: disposition_dropdown()
    )

    current = (dropdown.text or "").replace("\u200b", "").strip()
    if current == value:
        return

    safe_click(dropdown)

    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//ul[@role='listbox']")
        )
    )

    option = wait.until(
        EC.element_to_be_clickable(
            (
                By.XPATH,
                f"//ul[@role='listbox']//li[normalize-space()='{value}']"
            )
        )
    )
    safe_click(option)

    try:
        WebDriverWait(driver, 5).until(
            EC.invisibility_of_element_located(
                (By.XPATH, "//ul[@role='listbox']")
            )
        )
    except TimeoutException:
        ActionChains(driver).send_keys(Keys.ESCAPE).perform()


def get_disposition_text():
    dropdown = disposition_dropdown()
    if dropdown is None:
        return ""
    return (dropdown.text or "").replace("\u200b", "").strip()


def get_remarks_text():
    field = remarks_field()
    if field is None:
        return ""
    return (field.get_attribute("value") or "").strip()


def fill_required_fields(max_attempts=3):
    for attempt in range(1, max_attempts + 1):
        if not get_disposition_text():
            select_disposition(CALL_DISPOSITION)

        if not get_remarks_text():
            field = remarks_field()
            if field is None:
                return False, "Remarks field was not found."
            clear_and_type(field, REMARKS)

        disposition = get_disposition_text()
        remarks = get_remarks_text()

        if disposition == CALL_DISPOSITION and remarks:
            return True, "Required fields are filled."

        print(
            f"  Required field check failed "
            f"({attempt}/{max_attempts}); retrying..."
        )
        time.sleep(2)

    missing = []
    if get_disposition_text() != CALL_DISPOSITION:
        missing.append("Call Disposition")
    if not get_remarks_text():
        missing.append("Remarks")

    return False, "Could not fill: " + ", ".join(missing)


def click_edit_icon(row):
    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center'});", row
    )

    locators = [
        ".//*[@data-testid='EditIcon']/ancestor::*"
        "[self::button or self::a or @role='button'][1]",
        ".//*[self::button or self::a]"
        "[contains(translate(@aria-label,'EDIT','edit'),'edit')]",
        "(.//button[.//*[local-name()='svg']])[last()]",
    ]

    for xpath in locators:
        icons = row.find_elements(By.XPATH, xpath)
        if icons:
            safe_click(icons[0])
            return

    raise TimeoutException("Edit icon was not found in this lead row.")


def open_update_form(key, refresh=False):
    open_leads_page(force=refresh)

    row = find_row(key)
    if row is None:
        open_leads_page(force=True)
        row = find_row(key)

    if row is None:
        raise TimeoutException(
            f"Lead ID '{key}' was not found in the Leads table."
        )

    click_edit_icon(row)

    wait.until(
        lambda d: phone_field() is not None
        and phone_field().is_displayed()
        and phone_field().is_enabled()
    )


def submit_and_wait(timeout=30):
    """
    Submit the form and wait for the dialog/processing overlay to finish.
    A timeout is NOT treated as proof that saving failed; the caller must
    reopen the lead and verify the stored values.
    """
    submit_button = wait.until(
        EC.element_to_be_clickable((By.XPATH, SUBMIT_BUTTON_XPATH))
    )

    safe_click(submit_button)

    try:
        WebDriverWait(driver, timeout).until(
            lambda d: (
                page_is_not_found()
                or not dialog_is_open()
                or (
                    not d.find_elements(By.XPATH, UPDATING_XPATH)
                    and not any(
                        e.is_displayed()
                        for e in d.find_elements(By.XPATH, UPDATING_XPATH)
                    )
                    and not d.find_elements(
                        By.CSS_SELECTOR, "input:invalid, textarea:invalid"
                    )
                    and not dialog_is_open()
                )
            )
        )
        recover_if_broken_page()
        return True, "The form finished processing."
    except TimeoutException:
        invalid = driver.find_elements(
            By.CSS_SELECTOR, "input:invalid, textarea:invalid"
        )
        if invalid:
            return False, "Form validation blocked the update."

        return False, (
            "No clear completion response from the page; "
            "saved values will be checked directly."
        )


def verify_lead_saved(key):
    """
    Reopen a lead and verify the values stored by the application.
    Returns (saved, details).
    """
    close_modals()
    open_update_form(key, refresh=True)

    phone = phone_field()
    remarks = remarks_field()
    disposition = disposition_dropdown()

    saved_phone = phone.get_attribute("value") if phone else ""
    saved_remarks = remarks.get_attribute("value") if remarks else ""
    saved_disposition = (
        (disposition.text or "").replace("\u200b", "").strip()
        if disposition else ""
    )

    problems = []

    if digits(saved_phone) != digits(PHONE_NUMBER):
        problems.append(f"Phone Number saved as '{saved_phone}'")

    if REMARKS not in (saved_remarks or ""):
        problems.append("Remarks do not match")

    if saved_disposition != CALL_DISPOSITION:
        problems.append(
            f"Call Disposition saved as '{saved_disposition}'"
        )

    close_modals()

    if problems:
        return False, "; ".join(problems)

    return True, "Phone Number, Remarks, and Call Disposition verified."


def update_one_lead(key):
    """
    Update a lead, verify its persisted values, and retry once only
    when the saved values do not match the requested test data.
    """
    last_note = ""

    for attempt in range(1, 3):
        print(f"  Update attempt {attempt}/2...")

        close_modals()
        open_update_form(key, refresh=True)

        phone = phone_field()
        remarks = remarks_field()

        if phone is None or remarks is None:
            close_modals()
            return False, "Phone Number or Remarks field was not found."

        clear_and_type(phone, PHONE_NUMBER)
        clear_and_type(remarks, REMARKS)

        # Always set the requested disposition, even if another value exists.
        select_disposition(CALL_DISPOSITION)

        if (
            digits(phone_field().get_attribute("value")) != digits(PHONE_NUMBER)
            or get_remarks_text() != REMARKS
            or get_disposition_text() != CALL_DISPOSITION
        ):
            close_modals()
            last_note = "Could not confirm the required values before submission."
            print("  ", last_note)
            continue

        submitted, submit_note = submit_and_wait()
        print("  Submit response:", submit_note)

        # Verify from the saved form data, not just from the click response.
        try:
            saved, verify_note = verify_lead_saved(key)
        except (TimeoutException, WebDriverException) as error:
            saved = False
            verify_note = (
                "Could not reopen the lead for verification: "
                + (str(error) or type(error).__name__)
            )

        if saved:
            return True, verify_note

        last_note = verify_note
        print("  Saved-value verification failed:", verify_note)

        if attempt == 1:
            print("  Retrying this lead once...")

    return False, last_note or "Update could not be verified after two attempts."


def digits(value):
    return re.sub(r"\D", "", value or "")


def wait_for_batch2(previous_keys, timeout=BATCH2_TIMEOUT):
    """
    Wait for 10 lead IDs that were not present in Batch 1.
    This only verifies the website's backend distribution;
    it does not create or assign leads.
    """
    print("\nWaiting for automatic Batch 2 distribution...")
    print("The script will not click a manual distribution button.")

    end_time = time.time() + timeout
    last_count = -1

    while time.time() < end_time:
        try:
            recover_if_broken_page()

            # Refresh the list so newly assigned server data is loaded.
            driver.refresh()

            wait.until(
                lambda d: d.execute_script(
                    "return document.readyState"
                ) == "complete"
            )

            recover_if_broken_page()

            wait.until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, ROW_SELECTOR)
                )
            )
            wait_for_rows_stable()

            current_rows = get_lead_rows()
            current_keys = {
                lead_key(row)
                for row in current_rows
                if lead_key(row)
            }

            new_keys = current_keys - set(previous_keys)
            new_count = len(new_keys)

            if new_count != last_count:
                print(
                    f"  New lead IDs detected: "
                    f"{new_count}/{EXPECTED_LEAD_COUNT}"
                )
                last_count = new_count

            if new_count >= EXPECTED_LEAD_COUNT:
                print("\n===================================")
                print("BATCH 2 AUTOMATIC DISTRIBUTION")
                print("===================================")
                print("Batch 1: COMPLETED")
                print("Batch 2: 10 NEW LEADS DETECTED")
                print("===================================")
                return True, new_count

        except TimeoutException:
            print("  Leads table is not ready yet; checking again...")
        except WebDriverException as error:
            print("  Temporary browser/page issue:", str(error)[:150])

        time.sleep(POLL_INTERVAL)

    return False, max(last_count, 0)


# ==========================================
# MAIN TEST
# ==========================================

try:
    print("\n==========================================")
    print("TEL04: UPDATE 10 LEADS AND VERIFY BATCH 2")
    print("==========================================")

    # STEP 1: LOGIN
    print("\nLogging in...")
    driver.get(URL)

    wait.until(
        lambda d: d.execute_script(
            "return document.readyState"
        ) == "complete"
    )

    login()
    print("Login successful.")

    # STEP 2: OPEN LEADS
    print("\nOpening Leads page...")
    open_leads_page()
    print("Leads page opened.")

    # STEP 3: CHECK BATCH 1
    print("\nStep 1: Verifying Batch 1...")

    rows = get_lead_rows()
    leads = [
        (lead_key(row), lead_summary(row))
        for row in rows
    ]
    keys = [key for key, summary in leads]

    print(f"Expected assigned leads: {EXPECTED_LEAD_COUNT}")
    print(f"Assigned leads found: {len(leads)}")

    precondition_ok = (
        len(leads) == EXPECTED_LEAD_COUNT
        and all(keys)
        and len(set(keys)) == EXPECTED_LEAD_COUNT
    )

    updated_keys = []
    batch1_completed = False
    batch2_received = False
    batch2_count = 0

    if not precondition_ok:
        print("\nTEL04: TEST FAILED")
        print(
            "Batch 1 must contain exactly 10 leads "
            "with unique, readable Lead IDs."
        )
        print("No lead updates were started.")

    else:
        print("Batch 1 verified: 10 unique leads.")

        # STEP 4: UPDATE ALL 10 LEADS
        for number, (key, summary) in enumerate(leads, start=1):
            label = f"Lead {number}"

            print(
                f"\nUpdating lead {number}/{EXPECTED_LEAD_COUNT}: "
                f"{summary}"
            )

            try:
                # update_one_lead() opens the edit form itself.
                # Do not open it twice; that adds unnecessary runtime.
                ok, note = update_one_lead(key)

                if ok:
                    updated_keys.append(key)
                    results.append((label, "UPDATED", summary))
                    print("  Update saved and verified.")
                else:
                    results.append((label, "FAILED", note))
                    print("  FAILED:", note)

            except TimeoutException as error:
                close_modals()
                note = str(error) or "A required element did not appear."
                results.append((label, "ERROR", note))
                print("  ERROR:", note)

        # STEP 5: TRIGGER IS EXPECTED FROM THE WEBSITE AFTER LEAD 10
        print("\nStep 5: Checking automatic Batch 2 distribution...")

        batch1_completed = (
            len(updated_keys) == EXPECTED_LEAD_COUNT
            and len(set(updated_keys)) == EXPECTED_LEAD_COUNT
        )

        if batch1_completed:
            print("Batch 1 update count: 10/10")
            print(
                "All 10 updates were submitted. "
                "Waiting for the website's automatic distribution..."
            )

            batch2_received, batch2_count = wait_for_batch2(
                previous_keys=keys,
                timeout=BATCH2_TIMEOUT
            )
        else:
            print(
                f"Batch 1 incomplete: "
                f"{len(updated_keys)}/10 successfully submitted."
            )
            print("Batch 2 verification skipped.")

    # FINAL SUMMARY
    print("\n==========================================")
    print("TEL04 AUTOMATIC DISTRIBUTION SUMMARY")
    print("==========================================")

    for label, status, note in results:
        print(f"{status:<9} | {label:<14} | {note}")

    print("------------------------------------------")
    print(f"Batch 1 saved & verified: {len(updated_keys)}/10")
    print(f"Batch 2 received: {batch2_count}/10")

    if precondition_ok and batch1_completed and batch2_received:
        print("\nTEL04: TEST PASSED")
        print("All 10 leads were successfully updated.")
        print("The website automatically distributed Batch 2.")
        print(f"{batch2_count} new leads were detected.")
    else:
        print("\nTEL04: TEST FAILED")

        if not precondition_ok:
            print("Batch 1 did not meet the 10-lead precondition.")
        elif not batch1_completed:
            print("Not all 10 leads were successfully updated.")
        elif not batch2_received:
            print(
                f"No 10 new leads were detected within "
                f"{BATCH2_TIMEOUT} seconds."
            )
            print(
                "Check whether automatic distribution is enabled "
                "in the website backend."
            )

    print("==========================================")

except TimeoutException as error:
    print("\n==========================================")
    print("TEL04: TEST FAILED")
    print("A required element did not appear in time.")
    print("Details:", str(error))
    print("Current URL:", driver.current_url)
    print("==========================================")

except WebDriverException as error:
    print("\nBrowser error:", error)

except Exception as error:
    print("\nUnexpected error:")
    print("Error type:", type(error).__name__)
    print("Error details:", error)

finally:
    input("\nPress Enter to close the browser...")
    try:
        driver.quit()
    except Exception:
        pass
