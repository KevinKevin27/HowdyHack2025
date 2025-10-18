from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

# --- Configuration ---
# NOTE: Use the direct public URL for the flashcard deck
DECK_URL = "https://knowt.com/flashcards/ac875165-5c15-4038-9fb9-70ff78d5502f" 
TERM_DEF_DELIMITER = '╚' # Separates Term from Definition (custom character)
ROW_DELIMITER = '╔'      # Separates individual Flashcards/Rows (custom character)

# Initialize WebDriver
driver = webdriver.Chrome()

# ----------------------------------------------------------------------
## 1. Export Flashcard Data
# ----------------------------------------------------------------------
full_export_text = ""

try:
    print(f"Navigating directly to deck page: {DECK_URL}")
    driver.get(DECK_URL)
    
    # Wait for the page to load, indicated by the presence of the deck options button
    options_button_selector = 'button[id$="options-menu"]'
    options_button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, options_button_selector))
    )
    
    # Click the Three-Dot Options Button
    options_button.click()
    
    # Click the Export option in the dropdown
    export_button_xpath = '//div[text()=" Export"]'
    export_button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.XPATH, export_button_xpath))
    )
    
    # Use JavaScript to click in case of interception
    driver.execute_script("arguments[0].click();", export_button)
    
    # 3. SET AND ACTIVATE CUSTOM DELIMITERS
    
    # --- Term-Definition Delimiter Setup ---
    # Selector for the input field: input with the 'bold' class
    term_def_input_selector = 'input.bold.knowt-1n8wid8' 
    term_def_input = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, term_def_input_selector))
    )
    
    # Find the clickable parent element for the custom option
    # It's two parents up from the input based on your HTML structure, or we can use the main radio button label class
    term_def_container_selector = 'div.animatedRadioButtons_fancyRadiosLabel__I8tAW:has(input.bold)'
    term_def_container = driver.find_element(By.CSS_SELECTOR, term_def_container_selector)
    
    # 1. Set the custom delimiter value
    term_def_input.clear()
    term_def_input.send_keys(TERM_DEF_DELIMITER)
    print(f"Set Term-Definition delimiter to: {TERM_DEF_DELIMITER}")
    
    # 2. Click the container to activate the custom delimiter option (crucial step!)
    driver.execute_script("arguments[0].click();", term_def_container)
    print("Activated custom Term-Definition delimiter option.")
    
    
    # --- Row Delimiter Setup ---
    # Selector for the input field: input lacking 'bold' class
    row_input_selector = 'input.knowt-1n8wid8:not(.bold)' 
    row_input = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, row_input_selector))
    )
    
    # Find the clickable parent element for the custom row option
    row_container_selector = 'div.animatedRadioButtons_fancyRadiosLabel__I8tAW:has(input:not(.bold))'
    row_container = driver.find_element(By.CSS_SELECTOR, row_container_selector)
    
    # 1. Set the custom delimiter value
    driver.execute_script("arguments[0].value = '';", row_input)
    row_input.send_keys(ROW_DELIMITER) 
    print(f"Set Row delimiter to: {ROW_DELIMITER}")
    
    # 2. Click the container to activate the custom row delimiter option (crucial step!)
    driver.execute_script("arguments[0].click();", row_container)
    print("Activated custom Row delimiter option.")
    
    
    # 4. Wait for the Export Dialog and Extract the text
    export_textarea_selector = 'textarea.hide-scrollbar'
    export_textarea = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, export_textarea_selector))
    )
    
    # Give a small moment for the textarea content to update after setting delimiters
    time.sleep(0.5) 
    
    # 5. Extract the full text content from the textarea
    full_export_text = export_textarea.get_attribute('value')
    print("Raw data extraction successful.")

except Exception as e:
    print(f"Error during export process: {e}")
    driver.quit()
    exit()

# ----------------------------------------------------------------------
## 2. Process and Display Flashcards
# ----------------------------------------------------------------------
flashcards = []
if full_export_text:
    try:
        # Split the full text into individual flashcard entries using the custom row delimiter '╔'
        card_entries = full_export_text.split(ROW_DELIMITER)
        
        for entry in card_entries:
            cleaned_entry = entry.strip()
            
            if not cleaned_entry:
                continue

            # Split into Term and Definition using the custom inner delimiter '╚'
            parts = cleaned_entry.split(TERM_DEF_DELIMITER, 1)
            
            term = parts[0].strip()
            definition = ""

            if len(parts) == 2:
                definition = parts[1].strip()
            
            # Skip artifact card if it's completely empty or just boilerplate
            if not term and not definition:
                continue

            flashcards.append((term, definition))

        print("\n" + "="*50)
        print(f"✨ Knowt Flashcard Export Results ({len(flashcards)} Cards) ✨")
        print("="*50 + "\n")
        
        for i, (term, definition) in enumerate(flashcards, 1):
            print(f"CARD {i}:")
            print(f"  > TERM:        {term}")
            print(f"  > DEFINITION:  {definition}")
            print("-" * 50)
            
        print(f"\nProcessing complete. Scraped {len(flashcards)} terms/definitions.")
        
    except Exception as e:
        print(f"Error during data parsing: {e}")

# --- Finalization ---
driver.quit()