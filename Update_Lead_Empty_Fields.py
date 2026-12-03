
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    StaleElementReferenceException,
    ElementClickInterceptedException,
    ElementNotInteractableException
)

# ==========================================
# TC-WALD-10
# UPDATE LEAD WITH EMPTY REQUIRED FIELDS
# MODULE: TELEMARKETER
# ==========================================

EMAIL = "jamelamedriano31@gmail.com"
PASSWORD = "ABCabc123!"

URL = "https://sortrleaddistribution-client.onrender.com/"

WAIT_TIMEOUT = 60

VALID_DATA = {
    "name": "jamelamedriano",
    "type": "Restaurant",
    "phonenumber": "09123456789",
    "streetaddress": "dyan lang Street",
    "city": "San felipe",
    "postcode": "2000",
    "emailaddress": "wagna@gmail.com",
    "calldisposition": "Booked",
    "remarks": "Call ka maya at 20:30a"
}

DROPDOWN_FIELDS = ["type", "calldisposition"]

test_cases = [
    {"case": "Empty-01", "description": "Name empty", "blank": "name"},
    {"case": "Empty-02", "description": "Type unselected", "blank": "type"},
    {"case": "Empty-03", "description": "Phone Number empty", "blank": "phonenumber"},
    {"case": "Empty-04", "description": "Street Address empty", "blank": "streetaddress"},
    {"case": "Empty-05", "description": "City empty", "blank": "city"},
    {"case": "Empty-06", "description": "Postcode empty", "blank": "postcode"},
    {"case": "Empty-07", "description": "Email Address empty", "blank": "emailaddress"},
    {"case": "Empty-08", "description": "Call Disposition empty", "blank": "calldisposition"},
    {"case": "Empty-09", "description": "Remarks empty", "blank": "remarks"},
    {"case": "Empty-10", "description": "All Fields Empty", "blank": "ALL"}
]

results = []

# ==========================================
# LOCATORS
# ==========================================

LEADS_MENU_XPATH = (
    "//*[contains(@class,'ps-menuitem-root')]"
    "[.//*[contains(translate(normalize-space(.),"
    "'ABCDEFGHIJKLMNOPQRSTUVWXYZ',"
    "'abcdefghijklmnopqrstuvwxyz'),'leads')]]"
)

EDIT_BUTTON_XPATH = (
    "(//button[contains(translate(@aria-label,"
    "'EDIT','edit'),'edit')]"
    " | //*[@data-testid='EditIcon']/ancestor::button"
    " | //button[contains(translate(normalize-space(.),"
    "'EDIT','edit'),'edit')])[1]"
)

UPDATE_BUTTON_XPATH = (
    "//button[contains(translate(normalize-space(.),"
    "'ABCDEFGHIJKLMNOPQRSTUVWXYZ',"
    "'abcdefghijklmnopqrstuvwxyz'),'update')]"
)

DIALOG_XPATH = (
    "//div[@role='dialog']"
    " | //*[contains(@class,'MuiModal-root')]"
)

LISTBOX = (By.CSS_SELECTOR, "ul[role='listbox']")

# ==========================================
# BROWSER
# ==========================================

options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
options.page_load_strategy = "eager"

driver = webdriver.Chrome(options=options)
driver.set_page_load_timeout(60)

wait = WebDriverWait(driver, WAIT_TIMEOUT)


# ==========================================
# SAFE CLICK
# ==========================================

def safe_click(element):

    driver.execute_script(
        "arguments[0].scrollIntoView({block:'center'});",
        element
    )

    try:
        element.click()

    except (
        ElementClickInterceptedException,
        ElementNotInteractableException
    ):
        driver.execute_script(
            "arguments[0].click();",
            element
        )


# ==========================================
# STEP 1: LOGIN
# ==========================================



def login_telemarketer():

    print("\nSTEP 1: LOGIN")

    driver.get(URL)

    email = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, "input[type='email']")
        )
    )

    password = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, "input[type='password']")
        )
    )

    email.clear()
    email.send_keys(EMAIL)

    password.clear()
    password.send_keys(PASSWORD)

    print("Login credentials entered.")

    # Detect actual login button
    login_button = wait.until(
        EC.presence_of_element_located((
            By.XPATH,
            "//button[@type='submit'] | "
            "//button[contains(translate(normalize-space(.),"
            "'ABCDEFGHIJKLMNOPQRSTUVWXYZ',"
            "'abcdefghijklmnopqrstuvwxyz'),'login')] | "
            "//button[contains(translate(normalize-space(.),"
            "'ABCDEFGHIJKLMNOPQRSTUVWXYZ',"
            "'abcdefghijklmnopqrstuvwxyz'),'log in')]"
        ))
    )

    driver.execute_script(
        "arguments[0].scrollIntoView({block:'center'});",
        login_button
    )

    wait.until(
        EC.element_to_be_clickable((
            By.XPATH,
            "//button[@type='submit'] | "
            "//button[contains(translate(normalize-space(.),"
            "'ABCDEFGHIJKLMNOPQRSTUVWXYZ',"
            "'abcdefghijklmnopqrstuvwxyz'),'login')] | "
            "//button[contains(translate(normalize-space(.),"
            "'ABCDEFGHIJKLMNOPQRSTUVWXYZ',"
            "'abcdefghijklmnopqrstuvwxyz'),'log in')]"
        ))
    )

    login_button.click()

    print("LOGIN BUTTON CLICKED.")

    # Wait for dashboard transition
    def dashboard_detected(driver):

        current_url = driver.current_url.lower()

        # Check whether login form disappeared
        email_fields = driver.find_elements(
            By.CSS_SELECTOR,
            "input[type='email']"
        )

        password_fields = driver.find_elements(
            By.CSS_SELECTOR,
            "input[type='password']"
        )

        login_form_visible = any(
            element.is_displayed()
            for element in email_fields + password_fields
        )

        # Check Leads sidebar
        leads_elements = driver.find_elements(
            By.XPATH,
            LEADS_MENU_XPATH
        )

        leads_visible = any(
            element.is_displayed()
            for element in leads_elements
        )

        # Check common dashboard elements
        dashboard_elements = driver.find_elements(
            By.XPATH,
            "//*[contains(translate(normalize-space(.),"
            "'ABCDEFGHIJKLMNOPQRSTUVWXYZ',"
            "'abcdefghijklmnopqrstuvwxyz'),'dashboard')]"
        )

        dashboard_visible = any(
            element.is_displayed()
            for element in dashboard_elements
        )

        return (
            not login_form_visible
            and (
                leads_visible
                or dashboard_visible
                or "/dashboard" in current_url
            )
        )

    try:

        WebDriverWait(driver, 60).until(
            dashboard_detected
        )

        print("LOGIN SUCCESSFUL!")
        print("DASHBOARD DETECTED!")
        print("CURRENT URL:", driver.current_url)

        driver.save_screenshot(
            "dashboard_success.png"
        )

    except TimeoutException:

        print("\nLOGIN/DASHBOARD DETECTION FAILED")

        print("CURRENT URL:", driver.current_url)

        driver.save_screenshot(
            "login_debug.png"
        )

        print("Screenshot saved: login_debug.png")

        raise Exception(
            "Dashboard not detected. Check login_debug.png"
        )



# ==========================================
# STEP 2: OPEN LEADS
# ==========================================

def open_leads_page():

    print("\nSTEP 2: OPEN LEADS")

    leads = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, LEADS_MENU_XPATH)
        )
    )

    safe_click(leads)

    # Wait for lead list to appear.
    wait.until(
        lambda d: len(
            d.find_elements(
                By.XPATH,
                "//table/tbody/tr | //*[contains(@class,'MuiDataGrid-row')]"
            )
        ) > 0
    )

    print("LEAD LIST DISPLAYED!")


# ==========================================
# STEP 3: OPEN EXISTING LEAD
# ==========================================

def open_existing_lead():

    print("\nSTEP 3: OPEN EXISTING LEAD")

    # Select the first existing lead row.
    rows = wait.until(
        lambda d: [
            row for row in d.find_elements(
                By.XPATH,
                "//table/tbody/tr | //*[contains(@class,'MuiDataGrid-row')]"
            )
            if row.is_displayed()
        ]
    )

    if not rows:
        raise Exception("No existing lead found.")

    safe_click(rows[0])

    print("Existing lead selected.")


# ==========================================
# STEP 4: OPEN UPDATE FORM
# ==========================================

def open_update_form():

    print("\nSTEP 4: OPEN UPDATE FORM")

    edit_button = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, EDIT_BUTTON_XPATH)
        )
    )

    safe_click(edit_button)

    wait.until(
        EC.visibility_of_element_located(
            (By.NAME, "name")
        )
    )

    print("UPDATE LEAD FORM OPENED!")


# ==========================================
# FIND FORM FIELD
# ==========================================

def find_field(field_name):

    elements = driver.find_elements(
        By.NAME,
        field_name
    )

    for element in elements:
        if element.is_displayed():
            return element

    if field_name in DROPDOWN_FIELDS:

        boxes = driver.find_elements(
            By.XPATH,
            DIALOG_XPATH + "//*[@role='combobox']"
        )

        index = DROPDOWN_FIELDS.index(field_name)

        if index < len(boxes):
            return boxes[index]

    return None


# ==========================================
# GET DROPDOWN VALUE
# ==========================================

def get_dropdown_value(field_name):

    hidden = driver.find_elements(
        By.XPATH,
        f"//input[@name='{field_name}']"
    )

    if hidden:
        return (
            hidden[0].get_attribute("value") or ""
        ).strip()

    dropdown = find_field(field_name)

    if dropdown is None:
        return None

    return (dropdown.text or "").strip()


# ==========================================
# SET DROPDOWN VALUE
# ==========================================

def set_dropdown_value(field_name, value):

    dropdown = find_field(field_name)

    if dropdown is None:
        raise Exception(
            f"Dropdown not found: {field_name}"
        )

    current = get_dropdown_value(field_name)

    if value and current == value:
        return True

    if not value and current in ("", "Choose One", "Select"):
        return True

    safe_click(dropdown)

    wait.until(
        EC.visibility_of_element_located(LISTBOX)
    )

    if value:
        xpath = (
            f"//ul[@role='listbox']//li"
            f"[normalize-space()='{value}']"
        )
    else:
        xpath = (
            "//ul[@role='listbox']//li["
            "@data-value='' or "
            "normalize-space()='Choose One']"
        )

    options_found = [
        option for option in driver.find_elements(
            By.XPATH, xpath
        )
        if option.is_displayed()
    ]

    if not options_found:
        driver.switch_to.active_element.send_keys(Keys.ESCAPE)
        return False

    safe_click(options_found[0])

    return True


# ==========================================
# FILL FORM
# ==========================================

def fill_form(blank_field):

    print("Preparing form data...")

    for field, value in VALID_DATA.items():

        control = find_field(field)

        if control is None:
            raise Exception(
                f"Field not found: {field}"
            )

        blank_this = (
            blank_field == "ALL"
            or field == blank_field
        )

        target = "" if blank_this else value

        if field in DROPDOWN_FIELDS:

            if not set_dropdown_value(field, target):
                raise Exception(
                    f"Cannot set dropdown: {field}"
                )

        else:

            safe_click(control)

            control.send_keys(Keys.CONTROL, "a")
            control.send_keys(Keys.BACKSPACE)

            if target:
                control.send_keys(target)

    print("Form prepared.")


# ==========================================
# SUBMIT UPDATE
# ==========================================

def click_update():

    print("Clicking UPDATE...")

    button = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, UPDATE_BUTTON_XPATH)
        )
    )

    safe_click(button)


# ==========================================
# VALIDATION CHECK
# ==========================================

def check_validation():

    time.sleep(1)

    messages = []

    errors = driver.find_elements(
        By.CSS_SELECTOR,
        "[role='alert'], "
        ".MuiFormHelperText-root.Mui-error, "
        ".MuiAlert-root"
    )

    for error in errors:
        try:
            if error.is_displayed():
                message = error.text.strip()

                if message and message not in messages:
                    messages.append(message)

        except StaleElementReferenceException:
            pass

    form_buttons = driver.find_elements(
        By.XPATH,
        UPDATE_BUTTON_XPATH
    )

    form_open = any(
        button.is_displayed()
        for button in form_buttons
    )

    forms = driver.find_elements(
        By.XPATH,
        DIALOG_XPATH + "//form"
    )

    invalid = False

    if forms:
        invalid = not driver.execute_script(
            "return arguments[0].checkValidity();",
            forms[0]
        )

    return (
        form_open and (invalid or bool(messages)),
        messages,
        form_open
    )


# ==========================================
# STEP 5: RUN 10 TEST CASES
# ==========================================

def run_test_cases():

    print("\nSTEP 5: RUNNING 10 TEST CASES")

    for scenario in test_cases:

        case = scenario["case"]
        description = scenario["description"]
        blank = scenario["blank"]

        print("\n===================================")
        print("RUNNING:", case)
        print("DESCRIPTION:", description)
        print("===================================")

        try:

            # Reopen form if previous submission closed it.
            if not any(
                b.is_displayed()
                for b in driver.find_elements(
                    By.XPATH, UPDATE_BUTTON_XPATH
                )
            ):
                open_update_form()

            fill_form(blank)

            click_update()

            passed, messages, form_open = check_validation()

            if passed:
                status = "PASS"
                detail = "Required-field validation blocked update."

            elif not form_open:
                status = "FAIL"
                detail = "Form closed after update submission."

            else:
                status = "FAIL"
                detail = "No validation evidence detected."

            results.append({
                "case": case,
                "description": description,
                "status": status,
                "detail": detail
            })

            print(f"[{status}] {description}")

            for message in messages:
                print("Validation:", message)

        except Exception as error:

            print("[ERROR]", description)
            print(type(error).__name__, "-", error)

            results.append({
                "case": case,
                "description": description,
                "status": "ERROR",
                "detail": str(error)
            })

            driver.save_screenshot(
                f"{case}_error.png"
            )

            break


# ==========================================
# DISPLAY RESULTS
# ==========================================

def display_results():

    print("\n==========================================")
    print("TC-WALD-10 AUTOMATION RESULTS")
    print("==========================================")

    for result in results:

        print(
            result["case"],
            "|",
            result["description"],
            "|",
            result["status"]
        )

    passed = sum(
        r["status"] == "PASS"
        for r in results
    )

    failed = sum(
        r["status"] == "FAIL"
        for r in results
    )

    errors = sum(
        r["status"] == "ERROR"
        for r in results
    )

    print("\nTOTAL TEST CASES:", len(results))
    print("PASSED:", passed)
    print("FAILED:", failed)
    print("ERRORS:", errors)

    print("==========================================")
    print("AUTOMATION TESTING COMPLETED.")


# ==========================================
# MAIN
# ==========================================

try:

    print("\n==========================================")
    print("TC-WALD-10")
    print("UPDATE LEAD EMPTY REQUIRED FIELD TEST")
    print("==========================================")

    login_telemarketer()

    open_leads_page()

    open_existing_lead()

    open_update_form()

    run_test_cases()

    display_results()

except Exception as error:

    print("\nAUTOMATION TEST ERROR")
    print(type(error).__name__, "-", error)

    driver.save_screenshot(
        "1.png"
    )

finally:

    input("\nPress Enter to close browser...")
    driver.quit()
