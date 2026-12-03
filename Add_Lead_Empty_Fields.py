
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.common.exceptions import ElementClickInterceptedException
from selenium.webdriver.common.keys import Keys
import time

# ==========================================
# SCENARIO 2: ADD A NEW LEAD
# AUTOMATED EMPTY FIELD VALIDATION TESTING
# ==========================================

EMAIL = "songsongmyka08@gmail.com"
PASSWORD = "Bsit123"

driver = webdriver.Chrome()
driver.maximize_window()

wait = WebDriverWait(driver, 20)

# ==========================================
# TEST CASES
# ==========================================

test_cases = [
    {
        "case": "Empty-01",
        "description": "Empty Name",
        "name": "",
        "type": "Schools",
        "phone": "61 472 567 453",
        "street": "143 Test Street",
        "city": "San Fernando",
        "postcode": "2000",
        "email": "juan@gmail.com"
    },
    {
        "case": "Empty-02",
        "description": "Empty Type",
        "name": "Dela Cruz, Juan M.",
        "type": "",
        "phone": "61 472 567 453",
        "street": "143 Test Street",
        "city": "San Fernando",
        "postcode": "2000",
        "email": "juan@gmail.com"
    },
    {
        "case": "Empty-03",
        "description": "Empty Phone",
        "name": "Dela Cruz, Juan M.",
        "type": "Schools",
        "phone": "",
        "street": "143 Test Street",
        "city": "San Fernando",
        "postcode": "2000",
        "email": "juan@gmail.com"
    },
    {
        "case": "Empty-04",
        "description": "Empty Street",
        "name": "Dela Cruz, Juan M.",
        "type": "Schools",
        "phone": "61 472 567 453",
        "street": "",
        "city": "San Fernando",
        "postcode": "2000",
        "email": "juan@gmail.com"
    },
    {
        "case": "Empty-05",
        "description": "Empty City",
        "name": "Dela Cruz, Juan M.",
        "type": "Schools",
        "phone": "61 472 567 453",
        "street": "143 Test Street",
        "city": "",
        "postcode": "2000",
        "email": "juan@gmail.com"
    },
    {
        "case": "Empty-06",
        "description": "Empty Postcode",
        "name": "Dela Cruz, Juan M.",
        "type": "Schools",
        "phone": "61 472 567 453",
        "street": "143 Test Street",
        "city": "San Fernando",
        "postcode": "",
        "email": "juan@gmail.com"
    },
    {
        "case": "Empty-07",
        "description": "Empty Email",
        "name": "Dela Cruz, Juan M.",
        "type": "Schools",
        "phone": "61 472 567 453",
        "street": "143 Test Street",
        "city": "San Fernando",
        "postcode": "2000",
        "email": ""
    },
    {
        "case": "Empty-08",
        "description": "All Fields Empty",
        "name": "",
        "type": "",
        "phone": "",
        "street": "",
        "city": "",
        "postcode": "",
        "email": ""
    }
]

results = []

# ==========================================
# FIELD LOCATORS
# ==========================================

fields = {
    "name": (By.NAME, "name"),
    "phone": (By.NAME, "phonenumber"),
    "street": (By.NAME, "streetaddress"),
    "city": (By.NAME, "city"),
    "postcode": (By.NAME, "postcode"),
    "email": (By.NAME, "emailaddress")
}

type_locator = (By.CSS_SELECTOR, '[role="combobox"]')

submit_locator = (
    By.CSS_SELECTOR,
    'button[type="submit"]'
)

# ==========================================
# FUNCTION: SELECT LEAD TYPE
# ==========================================

def select_lead_type(lead_type):

    if not lead_type:
        return

    dropdown = wait.until(
        EC.element_to_be_clickable(type_locator)
    )

    dropdown.click()

    option_locator = (
        By.CSS_SELECTOR,
        f'li[role="option"][data-value="{lead_type}"]'
    )

    option = wait.until(
        EC.visibility_of_element_located(option_locator)
    )

    driver.execute_script(
        "arguments[0].scrollIntoView({block:'center'});",
        option
    )

    try:
        wait.until(
            EC.element_to_be_clickable(option_locator)
        ).click()

    except ElementClickInterceptedException:

        dropdown = wait.until(
            EC.element_to_be_clickable(type_locator)
        )

        dropdown.click()
        dropdown.send_keys(lead_type)
        dropdown.send_keys(Keys.ENTER)

    print(f"Lead type selected: {lead_type}")


# ==========================================
# FUNCTION: CHECK VALIDATION
# ==========================================

def check_validation():

    submit_button = wait.until(
        EC.presence_of_element_located(submit_locator)
    )

    form = submit_button.find_element(
        By.XPATH, "./ancestor::form"
    )

    # Check HTML required-field validation
    form_valid = driver.execute_script(
        "return arguments[0].checkValidity();",
        form
    )

    # Check visible application validation messages
    error_elements = driver.find_elements(
        By.CSS_SELECTOR,
        "[role='alert'], "
        ".MuiFormHelperText-root.Mui-error, "
        ".error, "
        ".invalid-feedback"
    )

    visible_errors = [
        element.text.strip()
        for element in error_elements
        if element.is_displayed() and element.text.strip()
    ]

    if not form_valid or visible_errors:
        return True, visible_errors

    return False, []


# ==========================================
# FUNCTION: CLEAR ALL FORM FIELDS
# ==========================================


def clear_form():

    print("Clearing all form fields...")

    # Clear all text inputs
    for field, locator in fields.items():

        element = wait.until(
            EC.visibility_of_element_located(locator)
        )

        element.click()

        # Select everything and delete
        element.send_keys(Keys.CONTROL, "a")
        element.send_keys(Keys.BACKSPACE)

        # Verify that the field is empty
        if element.get_attribute("value") != "":
            element.clear()

    # Reset Lead Type dropdown
    dropdown = wait.until(
        EC.element_to_be_clickable(type_locator)
    )

    dropdown.click()

    options = driver.find_elements(
        By.CSS_SELECTOR,
        'li[role="option"]'
    )

    for option in options:

        data_value = option.get_attribute("data-value")
        option_text = option.text.strip().lower()

        if data_value == "" or "select" in option_text:
            option.click()
            break

    print("All form fields are now empty.")



# ==========================================
# MAIN AUTOMATION
# ==========================================

try:

    print("\n===================================")
    print("ADD A NEW LEAD")
    print("EMPTY FIELD VALIDATION TESTING")
    print("===================================")

    # STEP 1: OPEN WEBSITE

    driver.get(
        "https://sortrleaddistribution-client.onrender.com/"
    )

    print("Website opened.")

    # STEP 2: LOGIN

    email_field = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, 'input[type="email"]')
        )
    )

    email_field.send_keys(EMAIL)

    password_field = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, 'input[type="password"]')
        )
    )

    password_field.send_keys(PASSWORD)

    login_button = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//button[normalize-space()='Log In']")
        )
    )

    login_button.click()

    print("Login submitted.")

    # STEP 3: WAIT FOR DASHBOARD

    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[normalize-space()='DASHBOARD']")
        )
    )

    print("Login successful.")

    # STEP 4: OPEN ADD NEW LEAD

    add_lead_link = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//*[normalize-space()='Add New Lead']")
        )
    )

    add_lead_link.click()

    print("Add New Lead page opened.")

    # ==========================================
    # STEP 5: LOOP THROUGH ALL TEST CASES
    # ==========================================

    for data in test_cases:

        print("\n-----------------------------------")
        print(f"RUNNING {data['case']}")
        print(f"DESCRIPTION: {data['description']}")
        print("-----------------------------------")

        try:

            # FILL NAME
            name_field = wait.until(
                EC.visibility_of_element_located(
                    fields["name"]
                )
            )
            name_field.send_keys(data["name"])

            # SELECT TYPE
            select_lead_type(data["type"])

            # FILL PHONE
            phone_field = wait.until(
                EC.visibility_of_element_located(
                    fields["phone"]
                )
            )
            phone_field.send_keys(data["phone"])

            # FILL STREET
            street_field = wait.until(
                EC.visibility_of_element_located(
                    fields["street"]
                )
            )
            street_field.send_keys(data["street"])

            # FILL CITY
            city_field = wait.until(
                EC.visibility_of_element_located(
                    fields["city"]
                )
            )
            city_field.send_keys(data["city"])

            # FILL POSTCODE
            postcode_field = wait.until(
                EC.visibility_of_element_located(
                    fields["postcode"]
                )
            )
            postcode_field.send_keys(data["postcode"])

            # FILL EMAIL
            lead_email_field = wait.until(
                EC.visibility_of_element_located(
                    fields["email"]
                )
            )
            lead_email_field.send_keys(data["email"])

            print("Form fields completed.")

            # SUBMIT FORM
            submit_button = wait.until(
                EC.element_to_be_clickable(submit_locator)
            )

            submit_button.click()

            print("Submit button clicked.")

            time.sleep(1)

            # CHECK VALIDATION
            validation_found, messages = check_validation()

            if validation_found:

                status = "PASS"

                print(f"[PASS] {data['case']}")
                print("Validation message detected.")

                for message in messages:
                    print("Message:", message)

            else:

                status = "FAIL"

                print(f"[FAIL] {data['case']}")
                print("Expected validation was not detected.")

            results.append({
                "Test Case": data["case"],
                "Description": data["description"],
                "Status": status
            })

            # CLEAR FORM BEFORE NEXT TEST
            clear_form()

        except Exception as error:

            print(f"[ERROR] {data['case']}")
            print(error)

            results.append({
                "Test Case": data["case"],
                "Description": data["description"],
                "Status": "ERROR"
            })

            # Stop if the form cannot be reset
            if "Cannot reset Lead Type" in str(error):
                raise

    # ==========================================
    # STEP 6: DISPLAY FINAL TEST RESULTS
    # ==========================================

    print("\n===================================")
    print("AUTOMATION TESTING RESULTS")
    print("===================================")

    for result in results:

        print(
            result["Test Case"],
            "|",
            result["Description"],
            "|",
            result["Status"]
        )

    passed = sum(
        1 for result in results
        if result["Status"] == "PASS"
    )

    failed = sum(
        1 for result in results
        if result["Status"] == "FAIL"
    )

    errors = sum(
        1 for result in results
        if result["Status"] == "ERROR"
    )

    print("\n===================================")
    print("TOTAL TEST CASES:", len(results))
    print("PASSED:", passed)
    print("FAILED:", failed)
    print("ERRORS:", errors)
    print("===================================")

    print("\nAUTOMATION TESTING COMPLETED.")

except Exception as error:

    print("\nAUTOMATION TESTING ERROR")
    print(error)

finally:

    input("\nPress Enter to close the browser...")
    driver.quit()
