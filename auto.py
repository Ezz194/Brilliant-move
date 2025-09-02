#!~/myweb/webscrap/bin/python
#pip install selenium requests thefuzz
import requests
import sys
import logging
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
from selenium.common.exceptions import NoSuchElementException, WebDriverException
from thefuzz import process

# ========== CONFIG ==========
WAIT_TIME = 1.5  # Seconds to wait after each step
# ============================

# Setup logging
logging.basicConfig(level=logging.INFO, format=' %(asctime)s -  %(levelname)s - %(message)s')

# Identifiers for fuzzy matching
identifiers = ['E-mail', 'Username', 'User ID', 'Login ID', 'Account ID', 'Account Name',
               'User Name', 'Email Address', 'Email', 'User Email']
secret = ['Password', 'Passcode', 'PIN', 'Security Code', 'Access Code', 'Secret Key',
          'Authentication Code', 'Verification Code', 'Login Password', 'Account Password',
          'User Password', 'Access Password', 'Security Password', 'Login Secret',
          'Account Secret', 'User Secret']

# Get input arguments
web, name, passwd = sys.argv[1:4]

# Check if URL exists
res = requests.get(web)
if res.status_code == requests.codes.ok:
    logging.info(f'URL exists: {web}')
else:
    logging.error(f'URL does not exist: {web}')
    sys.exit(1)

time.sleep(WAIT_TIME)

# Setup Firefox options
firefox_options = Options()
# firefox_options.add_argument("--headless")  # Disabled to make browser visible
driver = webdriver.Firefox(options=firefox_options)

try:
    # Open the URL
    driver.get(web)
    logging.info("Opened web page.")
    time.sleep(WAIT_TIME)

    # Save initial URL for comparison
    initial_url = driver.current_url

    # Get all input elements
    input_elements = driver.find_elements(By.TAG_NAME, 'input')
    logging.info(f"Found {len(input_elements)} input elements.")
    time.sleep(WAIT_TIME)

    username_field = None
    password_field = None

    # Match fields using fuzzy matching
    for input_elem in input_elements:
        attr_text = ' '.join([
            input_elem.get_attribute('id') or '',
            input_elem.get_attribute('name') or '',
            input_elem.get_attribute('placeholder') or '',
            input_elem.get_attribute('aria-label') or ''
        ]).strip()

        if not attr_text:
            continue

        match_id = process.extractOne(attr_text, identifiers)
        match_secret = process.extractOne(attr_text, secret)

        if match_id and match_id[1] > 75 and not username_field:
            username_field = input_elem
            logging.debug(f"Matched username field: {attr_text}")
        elif match_secret and match_secret[1] > 75 and not password_field:
            password_field = input_elem
            logging.debug(f"Matched password field: {attr_text}")

    time.sleep(WAIT_TIME)

    # Fill in the fields
    if username_field and password_field:
        username_field.clear()
        username_field.send_keys(name)
        time.sleep(WAIT_TIME)

        password_field.clear()
        password_field.send_keys(passwd)
        time.sleep(WAIT_TIME)

        logging.info("Credentials entered into form.")
    else:
        logging.error("Could not find both username and password fields.")
        sys.exit(1)
######################################################
    # Try to hover over and click a submit button
    submitted = False
    for button in driver.find_elements(By.TAG_NAME, 'button'):
        button_text = button.text.lower()
        if 'login' in button_text or 'log in' in button_text or 'sign in' in button_text or 'submit' in button_text:
            from selenium.webdriver.common.action_chains import ActionChains
            actions = ActionChains(driver)
            actions.move_to_element(button).pause(0.5).click().perform()  # Hover, wait, then click
            submitted = True
            logging.info("Hovered over login button and clicked.")
            break
    
    if not submitted:
        password_field.submit()
        logging.info("Form submitted using Enter key.")
#########################################
    time.sleep(WAIT_TIME * 2)  # Extra wait for login redirect

   # ✅ Improved login check: URL changed AND not still on login page
    current_url = driver.current_url
    if current_url != initial_url and initial_url.lower() not in current_url.lower():
        print("Login successful (URL changed and not a login page).")
    else:
        print("Login failed (still on login page or redirected to login handler).")
except WebDriverException as e:
    logging.error(f"Selenium WebDriver error: {e}")
except Exception as e:
    logging.error(f"Unexpected error occurred: {e}")
finally:
    time.sleep(7)  # Allow you to see the result before closing
    driver.quit()
    logging.info("Browser session closed.")
