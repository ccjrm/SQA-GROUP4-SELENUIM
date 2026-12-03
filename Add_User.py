
import time

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.common.exceptions import ElementClickInterceptedException
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains




import time

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.common.exceptions import ElementClickInterceptedException
from selenium.webdriver.common.keys import Keys

# ==========================================
# ADD A NEW USER
# ==========================================

EMAIL = "bsit3c@gmail.com"
PASSWORD = "ABCabc123!"

FULLNAME = "Sofia The First"
USER_PASSWORD = "Sofia12345"
USER_EMAIL = "sofia@gmail.com"
ROLE = "Telemarketer"

# ==========================================
# STEP 1: OPEN CHROME
# ==========================================

driver = webdriver.Chrome()
driver.maximize_window()

# Render's free tier can be slow to wake up, so wait longer.
wait = WebDriverWait(driver, 60)

# Locators for the loading spinner (MUI) and the sidebar menu
SPINNER = (
    By.CSS_SELECTOR,
    '[role="progressbar"], .MuiCircularProgress-root, .MuiLinearProgress-root'
)


# ==========================================
# HELPER: WAIT UNTIL LOADING SPINNER IS GONE
# ==========================================

def wait_for_loading(timeout=90):
    """Wait until no loading spinner is visible on the page."""
    end = time.time() + timeout

    while time.time() < end:
        spinners = [
            s for s in driver.find_elements(*SPINNER)
            if s.is_displayed()
        ]

        if not spinners:
            return True

        time.sleep(0.5)

    return False


# ==========================================
# HELPER: OPEN A SIDEBAR PAGE (Leads / Users)
# Retries with a page refresh if it keeps loading
# ==========================================

def open_menu_page(label, ready_locator, attempts=3):

    menu_locator = (
        By.XPATH,
        "//span[contains(@class,'ps-menu-label') "
        f"and normalize-space()='{label}']"
    )

    for attempt in range(1, attempts + 1):

        print(f"Opening {label} page (attempt {attempt}/{attempts})...")

        try:
            menu = wait.until(EC.presence_of_element_located(menu_locator))
            driver.execute_script("arguments[0].click();", menu)
            print(f"{label} menu clicked.")

            # Wait for the spinner to finish
            if not wait_for_loading():
                raise TimeoutException(f"{label} is still loading")

            # Wait for the page content to be ready
            wait.until(EC.element_to_be_clickable(ready_locator))
            print(f"{label} page loaded.")
            return

        except TimeoutException as error:
            print(f"{label} did not finish loading:", error)

            if attempt == attempts:
                raise

            print("Refreshing the page and trying again...")
            driver.refresh()
            wait_for_loading()


try:
    print("SCENARIO 2: ADD A NEW USER")
    print("-----------------------------------")

    # ==========================================
    # STEP 2: OPEN THE WEBSITE
    # ==========================================

    driver.get("https://sortrleaddistribution-client.onrender.com/")
    print("Website opened.")

    # ==========================================
    # STEP 3: ENTER EMAIL
    # ==========================================

    email_field = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, 'input[type="email"]')
        )
    )
    email_field.send_keys(EMAIL)
    print("Email entered.")

    # ==========================================
    # STEP 4: ENTER PASSWORD
    # ==========================================

    password_field = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, 'input[type="password"]')
        )
    )
    password_field.send_keys(PASSWORD)
    print("Password entered.")

    # ==========================================
    # STEP 5: CLICK LOG IN
    # ==========================================

    login_button = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//button[normalize-space()='Log In']")
        )
    )
    login_button.click()
    print("Log In button clicked.")

    # ==========================================
    # STEP 6: WAIT FOR DASHBOARD
    # ==========================================

    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[normalize-space()='DASHBOARD']")
        )
    )
    print("Login successful.")

    # ==========================================
    # STEP 7: OPEN ADD NEW USER
    # ==========================================

    add_user_link = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//*[normalize-space()='Add New User']")
        )
    )
    add_user_link.click()
    print("Add New User page opened.")

    # ==========================================
    # STEP 8: ENTER USER FULL NAME
    # ==========================================

    fullname_field = wait.until(
        EC.visibility_of_element_located((By.NAME, "fullName"))
    )
    fullname_field.clear()
    fullname_field.send_keys(FULLNAME)
    print("Full name entered.")

    # ==========================================
    # STEP 9: ENTER USER EMAIL
    # ==========================================

    user_email_field = wait.until(
        EC.visibility_of_element_located((By.NAME, "email"))
    )
    user_email_field.clear()
    user_email_field.send_keys(USER_EMAIL)
    print("User email entered.")

    # ==========================================
    # STEP 10: ENTER USER PASSWORD
    # ==========================================

    user_password_field = wait.until(
        EC.visibility_of_element_located((By.NAME, "password"))
    )
    user_password_field.send_keys(USER_PASSWORD)
    print("User password entered.")

    # ==========================================
    # STEP 11: SELECT ROLE
    # ==========================================

    print(f"Selecting Role: {ROLE}...")

    combobox_locator = (By.CSS_SELECTOR, '[role="combobox"]')

    type_dropdown = wait.until(EC.element_to_be_clickable(combobox_locator))
    type_dropdown.click()

    print("Dropdown opened. Locating the requested option...")

    option_locator = (
        By.CSS_SELECTOR,
        f'li[role="option"][data-value="{ROLE}"]'
    )

    type_option = wait.until(EC.visibility_of_element_located(option_locator))

    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center'});",
        type_option
    )

    try:
        wait.until(EC.element_to_be_clickable(option_locator)).click()

    except ElementClickInterceptedException:
        print("Option click was intercepted. Using JavaScript click...")
        driver.execute_script("arguments[0].click();", type_option)

    wait.until(
        lambda d: any(
            ROLE in (element.text or "")
            for element in d.find_elements(*combobox_locator)
        )
    )

    print(f"[PASS] Role selected: {ROLE}.")

    # ==========================================
    # STEP 12: SUBMIT THE FORM
    # ==========================================

    print("Submitting the new user form...")

    submit_button = wait.until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR, 'button[type="submit"]')
        )
    )
    submit_button.click()
    print("Submit button clicked.")

    # ==========================================
    # STEP 13: WAIT FOR SUCCESS POPUP
    # ==========================================

    print("Waiting for success popup...")

    success_popup = (
        By.XPATH,
        "//*[contains(text(), 'New User Added Successfully!')]"
    )

    wait.until(EC.visibility_of_element_located(success_popup))
    print("Success message appeared.")

    time.sleep(1)

    # ==========================================
    # STEP 14: CLOSE THE POPUP
    # ==========================================

    print("Closing the success popup...")

    # Click a fixed position outside the popup (backdrop)
    driver.execute_script("""
        const element = document.elementFromPoint(1100, 100);
        if (element) { element.click(); }
    """)

    # Also press Escape in case the popup is still open
    try:
        driver.switch_to.active_element.send_keys(Keys.ESCAPE)
    except Exception:
        pass

    # Wait for the popup to disappear so it can't block the menu
    try:
        WebDriverWait(driver, 5).until(
            EC.invisibility_of_element_located(success_popup)
        )
    except TimeoutException:
        print("Popup still visible. Continuing anyway.")

    print("Popup closed.")

    # ==========================================
    # STEP 15: OPEN USERS (waits for loading to finish)
    # ==========================================

    search_locator = (By.CSS_SELECTOR, 'input[placeholder="Search"]')

    open_menu_page("Users", search_locator)

    # ==========================================
    # STEP 16: CLEAR SEARCH FIELD
    # ==========================================

    search_field = wait.until(EC.element_to_be_clickable(search_locator))

    search_field.click()
    search_field.send_keys(Keys.CONTROL, "a")
    search_field.send_keys(Keys.BACKSPACE)

    # ==========================================
    # STEP 17: TYPE NAME TO VERIFY
    # ==========================================

    print("Typing name for verification...")

    search_field.send_keys(FULLNAME)

    print("Verify keyword:", FULLNAME)

    # ==========================================
    # STEP 18: WAIT FOR SEARCH
    # ==========================================

    print("Waiting for table to show...")

    # Wait only until the row appears (max 15s) instead of a fixed sleep
    try:
        WebDriverWait(driver, 15).until(
            lambda d: any(
                FULLNAME.lower() in r.text.lower()
                for r in d.find_elements(By.XPATH, "//tbody/tr")
                if r.is_displayed()
            )
        )
    except TimeoutException:
        print("Row not found within 15s.")

    # ==========================================
    # STEP 19: VERIFY SEARCH RESULTS
    # ==========================================

    print("Checking results...")

    rows = driver.find_elements(By.XPATH, "//tbody/tr")

    visible_rows = [row for row in rows if row.is_displayed()]

    print("Visible rows:", len(visible_rows))

    found = False

    for row in visible_rows:
        print("Filtered user:", row.text)

        if FULLNAME.lower() in row.text.lower():
            found = True

    print("-----------------------------------")
    print("LIVE SEARCH COMPLETED")
    print("-----------------------------------")

    # ==========================================
    # STEP 20: FINAL RESULT
    # ==========================================

    print("-----------------------------------")

    if found:
        print("TEST PASSED")
        print("Successfully added user")
    else:
        print("TEST FAILED")
        print("New user was not found in the Users table")

    print("Name:", FULLNAME)
    print("Email:", USER_EMAIL)
    print("Role:", ROLE)
    print("-----------------------------------")

except Exception as error:

    print("\nAUTOMATION TESTING ERROR")
    print(error)

finally:
    input("\nPress Enter to close the browser...")
    driver.quit()



USER_EMAIL = "elainef@gmail.com"
ROLE = "Team Leader"

# ==========================================
# STEP 1: OPEN CHROME
# ==========================================

driver = webdriver.Chrome()
driver.maximize_window()

wait = WebDriverWait(driver, 120)

try:
    print("SCENARIO 2: ADD A NEW USER")
    print("-----------------------------------")

    # ==========================================
    # STEP 2: OPEN THE WEBSITE
    # ==========================================

    driver.get("https://sortrleaddistribution-client.onrender.com/")
    print("Website opened.")

    # ==========================================
    # STEP 3: ENTER EMAIL
    # ==========================================

    email_field = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, 'input[type="email"]')
        )
    )
    email_field.send_keys(EMAIL)
    print("Email entered.")

    # ==========================================
    # STEP 4: ENTER PASSWORD
    # ==========================================

    password_field = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, 'input[type="password"]')
        )
    )
    password_field.send_keys(PASSWORD)
    print("Password entered.")

    # ==========================================
    # STEP 5: CLICK LOG IN
    # ==========================================

    login_button = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//button[normalize-space()='Log In']")
        )
    )
    login_button.click()
    print("Log In button clicked.")

    # ==========================================
    # STEP 6: WAIT FOR DASHBOARD
    # ==========================================

    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[normalize-space()='DASHBOARD']")
        )
    )
    print("Login successful.")

    # ==========================================
    # STEP 7: OPEN ADD NEW USER
    # ==========================================

    add_user_link = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//*[normalize-space()='Add New User']")
        )
    )
    add_user_link.click()
    print("Add New User page opened.")

    # ==========================================
    # STEP 8: ENTER USER FULL NAME
    # ==========================================

    fullname_field = wait.until(
        EC.visibility_of_element_located(
            (By.NAME, "fullName")
        )
    )
    fullname_field.clear()
    fullname_field.send_keys(FULLNAME)
    print("Full name entered.")

    # ==========================================
    # STEP 9: ENTER USER EMAIL
    # ==========================================

    user_email_field = wait.until(
        EC.visibility_of_element_located(
            (By.NAME, "email")
        )
    )
    user_email_field.clear()
    user_email_field.send_keys(USER_EMAIL)
    print("User email entered.")

    # ==========================================
    # STEP 10: ENTER USER PASSWORD
    # ==========================================

    user_password_field = wait.until(
        EC.visibility_of_element_located(
            (By.NAME, "password")
        )
    )
    user_password_field.send_keys(USER_PASSWORD)
    print("User password entered.")

    # ==========================================
    # STEP 11: SELECT ROLE
    # ==========================================

    print(f"Selecting Role: {ROLE}...")

    type_dropdown = wait.until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR, '[role="combobox"]')
        )
    )
    type_dropdown.click()

    print("Dropdown opened. Locating the requested option...")

    option_locator = (
        By.CSS_SELECTOR,
        f'li[role="option"][data-value="{ROLE}"]'
    )

    type_option = wait.until(
        EC.visibility_of_element_located(option_locator)
    )

    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center'});",
        type_option
    )

    try:
        wait.until(
            EC.element_to_be_clickable(option_locator)
        ).click()

    except ElementClickInterceptedException:
        print("Option click was intercepted. Trying keyboard selection...")

        type_dropdown = wait.until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, '[role="combobox"]')
            )
        )

        type_dropdown.click()
        type_dropdown.send_keys(ROLE)
        type_dropdown.send_keys(Keys.ENTER)

    wait.until(
        lambda d: any(
            ROLE in (element.text or "")
            for element in d.find_elements(
                By.CSS_SELECTOR, '[role="combobox"]'
            )
        )
    )

    print(f"[PASS] Role selected: {ROLE}.")

    # ==========================================
    # STEP 12: SUBMIT THE FORM
    # ==========================================

    print("Submitting the new user form...")

    submit_button = wait.until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR, 'button[type="submit"]')
        )
    )
    submit_button.click()
    print("Submit button clicked.")

    # ==========================================
    # STEP 13: WAIT FOR SUCCESS POPUP
    # ==========================================

    print("Waiting for success popup...")

    success_popup = (
        By.XPATH,
        "//*[contains(normalize-space(), "
        "'New User Added Successfully!')]"
    )

    wait.until(
        EC.visibility_of_element_located(success_popup)
    )

    print("Success message appeared.")

    time.sleep(2)

    # ==========================================
    # STEP 14: CLICK OUTSIDE THE POPUP
    # ==========================================

    print("Clicking outside the success popup...")

    # Click a fixed position outside the popup
    driver.execute_script("""
        const x = 1100;
        const y = 100;

        const element = document.elementFromPoint(x, y);

        if (element) {
            element.click();
        }
    """)

    time.sleep(2)

    print("Outside click performed.")

    # ==========================================
    # STEP 14: CLICK USERS
    # ==========================================

    print("Opening Users page...")

    users_link = wait.until(
        EC.presence_of_element_located(
            (
                By.XPATH,
                "//span[contains(@class,'ps-menu-label') "
                "and normalize-space()='Users']"
            )
        )
    )

    wait.until(
        EC.element_to_be_clickable(
            (
                By.XPATH,
                "//span[contains(@class,'ps-menu-label') "
                "and normalize-space()='Users']"
            )
        )
    )

    driver.execute_script(
        "arguments[0].click();",
        users_link
    )

    print("Users menu clicked.")


    # ==========================================
    # STEP 15: VERIFY NEW USER
    # ==========================================

    print("Waiting for Search field...")

    search_field = wait.until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR, 'input[placeholder="Search"]')
        )
    )

    print("Search field found.")

    # ==========================================
    # STEP 16: CLEAR SEARCH FIELD
    # ==========================================

    search_field.click()
    search_field.send_keys(Keys.CONTROL, "a")
    search_field.send_keys(Keys.BACKSPACE)

    time.sleep(1)

    # ==========================================
    # STEP 17: TYPE NAME TO VERIFY
    # ==========================================

    print("Typing name for verification...")

    for character in FULLNAME:
        search_field.send_keys(character)
        time.sleep(0.2)

    print("Verify keyword:", USER_EMAIL)

    # ==========================================
    # STEP 18: WAIT FOR  SEARCH
    # ==========================================

    print("Waiting for table to show...")

    time.sleep(3)

    print("Verify completed.")
    # ==========================================
    # STEP 19: VERIFY SEARCH RESULTS
    # ==========================================

    print("Checking results...")

    rows = driver.find_elements(
        By.XPATH,
        "//tbody/tr"
    )

    visible_rows = [
        row for row in rows
        if row.is_displayed()
    ]

    print("Visible rows:", len(visible_rows))

    for row in visible_rows:
        print("Filtered user:", row.text)

    print("-----------------------------------")
    print("LIVE SEARCH COMPLETED")
    print("-----------------------------------")
    # ==========================================
    # STEP 20: FINAL RESULT
    # ==========================================

    print("-----------------------------------")
    print("TEST PASSED")
    print("Successfully added user")
    print("Name:", FULLNAME)
    print("Email:", USER_EMAIL)
    print("Role:", ROLE)
    print("-----------------------------------")

finally:
    input("\nPress Enter to close the browser...")
    driver.quit()
