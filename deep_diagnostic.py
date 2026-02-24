import time
import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def deep_diagnose():
    print("--- STARTING DEEP DIAGNOSTIC ---")
    options = Options()
    options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
    
    try:
        driver = webdriver.Chrome(options=options)
        print(f"Connected to: {driver.title}")
        
        # 1. Looking for the trigger button
        target_text = "Choose categories"
        print(f"Looking for button with text '{target_text}'...")
        buttons = driver.find_elements(By.XPATH, f"//button[contains(text(), '{target_text}')]")
        
        if not buttons:
            print("❌ Trigger button NOT found! Dumping all button text on page:")
            all_btns = driver.find_elements(By.TAG_NAME, "button")
            for b in all_btns[:10]:
                if b.is_displayed(): print(f"  - Button: {b.text}")
        else:
            btn = buttons[0]
            print(f"✅ Found button. Displayed: {btn.is_displayed()}, Enabled: {btn.is_enabled()}")
            driver.execute_script("arguments[0].scrollIntoView(true);", btn)
            time.sleep(1)
            try:
                btn.click()
                print("Clicked button. Waiting for modal...")
            except Exception as e:
                print(f"❌ Click failed: {str(e)}")
        
        # 2. Analyze Modal
        time.sleep(5)
        modals = driver.find_elements(By.CSS_SELECTOR, ".a-modal")
        if not modals:
            print("❌ Modal NOT found (checked for '.a-modal')")
            # Try a broader search
            modals = driver.find_elements(By.XPATH, "//*[@role='dialog']")
            if modals: print("✅ Found modal via role='dialog'")
            
        if modals:
            modal = modals[0]
            print("✅ Modal detected. Dumping structure...")
            
            # Save HTML for analysis
            with open("modal_dump.html", "w", encoding="utf-8") as f:
                f.write(modal.get_attribute("outerHTML"))
            print("💾 Saved modal HTML to 'modal_dump.html'")
            
            # List all selects
            selects = modal.find_elements(By.TAG_NAME, "select")
            print(f"Found {len(selects)} dropdowns:")
            for s in selects:
                print(f"  - ID: {s.get_attribute('id')}, Class: {s.get_attribute('class')}")
                # Print current options
                from selenium.webdriver.support.ui import Select
                try:
                    sel = Select(s)
                    print(f"    Options ([{len(sel.options)}]): {[o.text for o in sel.options[:5]]}...")
                except: pass
                
            # List all checkboxes
            checks = modal.find_elements(By.XPATH, ".//input[@type='checkbox']")
            print(f"Found {len(checks)} checkboxes:")
            for c in checks:
                parent = c.find_element(By.XPATH, "./..")
                print(f"  - ID: {c.get_attribute('id')}, Label Context: {parent.text}")

            # List buttons
            btns = modal.find_elements(By.TAG_NAME, "button")
            print(f"Found {len(btns)} buttons in modal:")
            for b in btns:
                if b.is_displayed(): print(f"  - Text: '{b.text}'")

        else:
            print("❌ No modal-like structures found.")
            
    except Exception as e:
        print(f"‼️ DIAGNOSTIC ERROR: {str(e)}")

if __name__ == "__main__":
    deep_diagnose()
