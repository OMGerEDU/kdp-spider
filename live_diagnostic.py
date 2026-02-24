import time
import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

def live_capture():
    print("--- LIVE MODAL CAPTURE ---")
    print("1. Open your Chrome browser manually (port 9222).")
    print("2. Navigate to the KDP 'Edit Title Details' page.")
    print("3. MANUALLY CLICK the 'Choose categories' button so the modal is visible.")
    print("4. Once the modal is open, I will detect it and read its structure.")
    print("\nWaiting for modal to appear...")
    
    options = Options()
    options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
    
    try:
        driver = webdriver.Chrome(options=options)
        
        while True:
            # Look for all popovers/modals
            modals = driver.find_elements(By.CSS_SELECTOR, ".a-popover, .a-modal, [role='dialog']")
            
            target_modal = None
            for m in modals:
                text = m.text.lower()
                if "category" in text or "placement" in text:
                    target_modal = m
                    break
            
            if target_modal:
                print("\n✅ CATEGORY MODAL DETECTED!")
                modal = target_modal
                
                # Capture the full HTML
                html_content = modal.get_attribute("outerHTML")
                with open("live_modal_dump.html", "w", encoding="utf-8") as f:
                    f.write(html_content)
                
                print("💾 Saved modal structure to 'live_modal_dump.html'")
                
                # Analyze Dropdowns
                selects = modal.find_elements(By.TAG_NAME, "select")
                print(f"\nFound {len(selects)} dropdowns in modal:")
                for i, s in enumerate(selects):
                    from selenium.webdriver.support.ui import Select
                    try:
                        sel = Select(s)
                        print(f"  {i+1}. ID: {s.get_attribute('id')} | Current: '{sel.first_selected_option.text}'")
                    except: pass
                
                # Analyze Checkboxes
                checks = modal.find_elements(By.XPATH, ".//input[@type='checkbox']")
                print(f"\nFound {len(checks)} checkboxes in modal:")
                for i, c in enumerate(checks[:10]): # Show first 10
                    parent = c.find_element(By.XPATH, "./..")
                    print(f"  {i+1}. Label Context: '{parent.text.strip()}'")
                
                print("\n--- CAPTURE COMPLETE ---")
                print("Please send me the 'live_modal_dump.html' content or the logs above.")
                break
            
            time.sleep(2)
            
    except Exception as e:
        print(f"‼️ ERROR: {str(e)}")

if __name__ == "__main__":
    live_capture()
