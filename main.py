import os
import pandas as pd
from PyQt5.QtWidgets import QApplication, QMainWindow, QFileDialog, QMessageBox, QCheckBox
from PyQt5.uic import loadUiType
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import sys
import time
import socket

# ─────────────────────────────────────────────
#  KDP Selectors
# ─────────────────────────────────────────────
KDP_NEW_PAPERBACK_URL = "https://kdp.amazon.com/en_US/title-setup/paperback/new/details"

KDP = {
    "title":            (By.ID, "data-print-book-title"),
    "subtitle":         (By.ID, "data-print-book-subtitle"),
    "first_name":       (By.ID, "data-print-book-primary-author-first-name"),
    "last_name":        (By.ID, "data-print-book-primary-author-last-name"),
    "description_frame":(By.XPATH, "//iframe[@class='cke_wysiwyg_frame cke_reset']"),
    "description_body": (By.XPATH, "//body[@class='cke_editable cke_editable_themed cke_contents_ltr cke_show_borders']"),
    "publish_right":    (By.ID, "public-domain"),
    "keyword_0":        (By.ID, "data-print-book-keywords-0"),
    "keyword_1":        (By.ID, "data-print-book-keywords-1"),
    "keyword_2":        (By.ID, "data-print-book-keywords-2"),
    "keyword_3":        (By.ID, "data-print-book-keywords-3"),
    "keyword_4":        (By.ID, "data-print-book-keywords-4"),
    "keyword_5":        (By.ID, "data-print-book-keywords-5"),
    "keyword_6":        (By.ID, "data-print-book-keywords-6"),
    "choose_categories":(By.XPATH, "//button[contains(text(),'Choose categories')]"),
    "category_search":   (By.XPATH, "//input[@placeholder='Search categories']"),
    "category_save":     (By.XPATH, "//button[contains(text(),'Save categories')]"),
    "adult_no":         (By.XPATH, "//input[@name='data[print_book][is_adult_content]-radio']"),
    "adult_yes":        (By.XPATH, "(//input[@name='data[print_book][is_adult_content]-radio'])[2]"),
    "save_page1":       (By.ID, "save-and-continue-announce"),
    "lcb_checkbox":     (By.XPATH, "//*[@id='data-view-is-lcb']"),
    "paper_cream":      (By.ID, "a-autoid-0-announce"),
    "paper_white":      (By.ID, "a-autoid-1-announce"),
    "no_bleed":         (By.ID, "a-autoid-4-announce"),
    "bleed":            (By.ID, "a-autoid-5-announce"),
    "cover_matte":      (By.ID, "a-autoid-6-announce"),
    "cover_glossy":     (By.ID, "a-autoid-7-announce"),
    "interior_upload":  (By.ID, "data-print-book-publisher-interior-file-upload-AjaxInput"),
    "interior_success": (By.XPATH, "//div[@id='data-print-book-publisher-interior-file-upload-success']/div/i"),
    "cover_choice":     (By.XPATH, "//div[@id='data-print-book-publisher-cover-choice-accordion']/div[2]/div/div/a/h5"),
    "cover_upload":     (By.XPATH, "//input[@id='data-print-book-publisher-cover-file-upload-AjaxInput']"),
    "cover_success":    (By.XPATH, "//div[@id='data-print-book-publisher-cover-file-upload-success']/div/i"),
    "launch_preview":   (By.ID, "print-preview-noconfirm-announce"),
    "approve_preview":  (By.XPATH, "//a[contains(text(),'Approve')]"),
    "save_page2":       (By.ID, "save-and-continue-announce"),
    "worldwide_rights": (By.XPATH, "//div[@id='data-print-book-worldwide-rights-accordion']/div/div/div/a/i"),
    "price_us":         (By.XPATH, "//input[@name='data[print_book][amazon_channel][us][price_vat_exclusive]']"),
    "save_publish":     (By.ID, "save-announce"),
}

# CSV column mapping (0-indexed)
COL = {
    "interior_path": 0,
    "cover_path":    1,
    "title":         2,
    "subtitle":      3,
    "first_name":    5,
    "last_name":     7,
    "description":   9,
    "keyword_1":     10,
    "keyword_2":     11,
    "keyword_3":     12,
    "keyword_4":     13,
    "keyword_5":     14,
    "keyword_6":     15,
    "keyword_7":     16,
    "price":         17,
    "cat1":          18,
    "cat2":          19,
}

WAIT_TIMEOUT = 30
ui, _ = loadUiType('spiderkdp.ui')

class MainApp(QMainWindow, ui):
    def __init__(self, parent=None):
        super(MainApp, self).__init__(parent)
        self.setupUi(self)
        self._path_xl = None
        self._driver = None
        self._setup_buttons()
        self._setup_combos()
        self.launch_button.setEnabled(False)
        self.is_running = False
        self.data_df = None

        # Professional modern styling
        self.setStyleSheet("""
            /* Main window background */
            QMainWindow {
                background-color: #f5f7fa;
            }
            
            /* Input fields (ComboBox, SpinBox, LineEdit) */
            QComboBox, QSpinBox, QLineEdit {
                background-color: white;
                color: #2c3e50;
                border: 1px solid #dcdfe6;
                border-radius: 4px;
                padding: 4px;
                min-height: 22px;
            }
            
            QComboBox:hover, QSpinBox:hover, QLineEdit:hover {
                border-color: #409eff;
            }
            
            QComboBox:focus, QSpinBox:focus, QLineEdit:focus {
                border-color: #5468FF;
            }

            /* Dropdown menu styling */
            QComboBox QAbstractItemView {
                background-color: white;
                color: #2c3e50;
                selection-background-color: #FF9F43; /* Vivid Orange for selected item */
                selection-color: white;
                border: 1px solid #dcdfe6;
                outline: 0px;
            }
            
            /* Buttons */
            QPushButton {
                background-color: #4c5d73;
                color: white;
                border-radius: 4px;
                padding: 6px 12px;
                font-weight: bold;
            }
            
            QPushButton:hover {
                background-color: #5d708a;
            }
            
            QPushButton:pressed {
                background-color: #3b4a5c;
            }
            
            QPushButton:disabled {
                background-color: #c0c4cc;
            }
        """)

        # Label updates
        self.label_21.setText("CSV Details :")
        self.label_27.setText("CSV File :")
        self.export_butn.setText("Export CSV")

        # Remote debugging checkbox
        self.use_existing_chrome = QCheckBox("Use Existing Chrome (Port 9222)", self)
        self.use_existing_chrome.setToolTip("Start Chrome with: chrome.exe --remote-debugging-port=9222")
        self.use_existing_chrome.setStyleSheet("color: #2c3e50; font-weight: bold; margin-left: 20px;")
        # Insert into the CSV path row for maximum visibility
        self.horizontalLayout_20.addWidget(self.use_existing_chrome)

        # Side Log Panel
        from PyQt5.QtWidgets import QTextEdit, QLabel
        log_label = QLabel("Automation Logs", self)
        log_label.setStyleSheet("color: white; font-weight: bold; margin-left: 10px; margin-top: 10px;")
        self.verticalLayout_4.addWidget(log_label)
        
        self.side_log = QTextEdit(self)
        self.side_log.setReadOnly(True)
        self.side_log.setPlaceholderText("Logs will appear here...")
        self.side_log.setStyleSheet("""
            background-color: #1e293b;
            color: #e2e8f0;
            font-family: 'Consolas', monospace;
            font-size: 10px;
            border: none;
            padding: 5px;
            margin: 5px;
            border-radius: 4px;
        """)
        # Insert at the bottom of the left menu
        self.verticalLayout_4.addWidget(self.side_log)

    def _setup_combos(self):
        self.bleed.addItems(["Bleed", "No Bleed"])
        self.publish.addItems(["Publish", "Draft"])
        self.paper_type.addItems(["Cream", "White"])
        self.cover_finish.addItems(["Matte", "Glossy"])
        self.adult_content.addItems(["No", "Yes"])

    def _setup_buttons(self):
        self.browse_button.clicked.connect(self._browse_csv)
        self.export_butn.clicked.connect(self._export_template)
        self.check_button.clicked.connect(self._validate_csv)
        self.launch_button.clicked.connect(self._launch_automation)
        self.stop_button.clicked.connect(self._stop_automation)

    def _log(self, msg: str):
        self.statusBar().showMessage(msg)
        if hasattr(self, 'side_log'):
            from datetime import datetime
            timestamp = datetime.now().strftime("%H:%M:%S")
            self.side_log.append(f"[{timestamp}] {msg}")
            # Auto-scroll to bottom
            self.side_log.verticalScrollBar().setValue(self.side_log.verticalScrollBar().maximum())
        QApplication.processEvents()

    def _browse_csv(self):
        path, _ = QFileDialog.getOpenFileName(self, 'Open CSV file', os.path.expanduser('~'), "CSV files (*.csv)")
        if path:
            self.excel_path.setText(path)
            self._path_xl = path
            self.launch_button.setEnabled(False)

    def _export_template(self):
        desktop = os.path.join(os.path.expanduser('~'), 'Desktop', 'KDP_Template_2026.csv')
        try:
            columns = [
                'Interior File Path', 'Cover File Path', 'Title', 'Subtitle',
                'Prefix', 'First Name', 'Middle Name', 'Last Name', 'Suffix',
                'Description', 'Keyword 1', 'Keyword 2', 'Keyword 3', 'Keyword 4',
                'Keyword 5', 'Keyword 6', 'Keyword 7', 'Price ($)', 'Category 1', 'Category 2'
            ]
            example = [[
                r'C:\books\interior.pdf', r'C:\books\cover.pdf', 'My Amazing Book', 'A Hierarchical Adventure',
                '', 'John', '', 'Doe', '', 'This book uses the new 2024 category system!',
                'manga', 'comics', 'action', 'adventure', 'graphic', 'novel', 'shonen', '9.99', 
                'Comics & Graphic Novels > Manga > Action & Adventure Manga', 
                'Comics & Graphic Novels > Graphic Novels > Action & Adventure'
            ]]
            df = pd.DataFrame(example, columns=columns)
            df.to_csv(desktop, index=False, encoding='utf-8-sig')
            QMessageBox.information(self, "Success", f"CSV template created:\n{desktop}")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def _validate_csv(self):
        if not self._path_xl:
            QMessageBox.warning(self, "Warning", "Select CSV file.")
            return
        try:
            df = pd.read_csv(self._path_xl)
            if df.empty:
                QMessageBox.warning(self, "Empty", "CSV is empty.")
                return
            
            rows_to_check = min(len(df), self.number_tabs.value())
            missing = []
            for idx in range(rows_to_check):
                row = df.iloc[idx]
                if pd.isna(row.iloc[COL['title']]) or not str(row.iloc[COL['title']]).strip():
                    missing.append(f"Row {idx+1}: Missing Title")
            
            if missing:
                QMessageBox.warning(self, "Missing", "\n".join(missing))
                return

            self.data_df = df
            self.launch_button.setEnabled(True)
            QMessageBox.information(self, "Success", "CSV Validated!")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def _stop_automation(self):
        self.is_running = False
        self._log("Stopping automation...")

    def _launch_automation(self):
        if self._driver:
            try: self._driver.quit()
            except: pass

        self.is_running = True
        self.launch_button.setEnabled(False)
        self.stop_button.setEnabled(True)

        try:
            options = Options()
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            
            if self.use_existing_chrome.isChecked():
                # Verify if port 9222 is open
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    if s.connect_ex(('127.0.0.1', 9222)) != 0:
                        QMessageBox.critical(self, "Chrome Not Found", 
                            "Could not find an open Chrome window on port 9222.\n\n"
                            "Please close Chrome and run this in CMD:\n"
                            'chrome.exe --remote-debugging-port=9222 --user-data-dir="C:\\ChromeProfile"')
                        return

                self._log("Connecting to existing Chrome on port 9222...")
                options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
            
            # Selenium 4.10+ automatically handles driver management for new instances
            self._driver = webdriver.Chrome(options=options)
            wait = WebDriverWait(self._driver, WAIT_TIMEOUT)

            nbr_tabs = self.number_tabs.value()
            processed = 0

            for idx in range(len(self.data_df)):
                if not self.is_running or processed >= nbr_tabs:
                    break
                
                row = self.data_df.iloc[idx]
                self._log(f"Uploading book {idx+1}/{nbr_tabs}: {row.iloc[COL['title']]}")
                
                self._driver.get(KDP_NEW_PAPERBACK_URL)
                
                # --- Page 1: Details ---
                wait.until(EC.presence_of_element_located(KDP["title"])).send_keys(str(row.iloc[COL['title']]))
                if not pd.isna(row.iloc[COL['subtitle']]):
                    self._driver.find_element(*KDP["subtitle"]).send_keys(str(row.iloc[COL['subtitle']]))
                
                self._driver.find_element(*KDP["first_name"]).send_keys(str(row.iloc[COL['first_name']]))
                self._driver.find_element(*KDP["last_name"]).send_keys(str(row.iloc[COL['last_name']]))
                
                # Description (iFrame)
                wait.until(EC.frame_to_be_available_and_switch_to_it(KDP["description_frame"]))
                self._driver.find_element(*KDP["description_body"]).send_keys(str(row.iloc[COL['description']]))
                self._driver.switch_to.default_content()
                
                self._driver.find_element(*KDP["publish_right"]).click()
                
                # Keywords
                for i in range(7):
                    key = f"keyword_{i}"
                    col_key = f"keyword_{i+1}"
                    if not pd.isna(row.iloc[COL[col_key]]):
                        self._driver.find_element(*KDP[key]).send_keys(str(row.iloc[COL[col_key]]))

                # Categories
                cat1 = str(row.iloc[COL['cat1']]).strip()
                if cat1 and cat1.lower() != 'nan':
                    self._select_categories(cat1, str(row.iloc[COL['cat2']]))

                # Adult content
                if self.adult_content.currentText() == "No":
                    self._driver.find_element(*KDP["adult_no"]).click()
                else:
                    self._driver.find_element(*KDP["adult_yes"]).click()

                # Save & Continue
                self._driver.find_element(*KDP["save_page1"]).click()
                
                processed += 1
                self._log(f"Book {processed} Page 1 Complete.")
                time.sleep(2)

            self._log("Automation Finished.")
            QMessageBox.information(self, "Finished", f"Processed {processed} books successfully.")

        except Exception as e:
            self._log(f"Automation Error: {str(e)}")
            QMessageBox.critical(self, "Error", f"An error occurred during automation:\n{str(e)}")
        finally:
            self.is_running = False
            self.launch_button.setEnabled(True)
            self.stop_button.setEnabled(False)

    def _select_categories(self, cat1, cat2):
        try:
            self._log("Process: Categories Modal")
            btn = WebDriverWait(self._driver, 15).until(EC.element_to_be_clickable(KDP["choose_categories"]))
            self._driver.execute_script("arguments[0].scrollIntoView(true);", btn)
            time.sleep(1)
            btn.click()
            time.sleep(4) 

            def handle_hierarchy(full_path):
                if not full_path or full_path.lower() == 'nan': return
                
                # Split path: "Category > Subcategory > Placement"
                parts = [p.strip() for p in full_path.replace(' > ', '>').replace(' / ', '>').split('>')]
                self._log(f"Mapping: {' -> '.join(parts)}")
                
                modal = self._driver.find_elements(By.CSS_SELECTOR, ".a-modal")
                root = modal[0] if modal else self._driver
                
                for i, part in enumerate(parts):
                    # 1. Look for Dropdowns (Category/Subcategory)
                    dropdowns = root.find_elements(By.XPATH, ".//select[contains(@class, 'a-native-dropdown')]")
                    found_dd = False
                    for dd in dropdowns:
                        if not dd.is_displayed(): continue
                        from selenium.webdriver.support.ui import Select
                        s = Select(dd)
                        # Check if any option matches current part
                        for opt in s.options:
                            if part.lower() in opt.text.lower():
                                self._log(f"Match Level {i+1}: '{opt.text}'")
                                s.select_by_visible_text(opt.text)
                                time.sleep(3) # Wait for UI to update
                                found_dd = True
                                break
                        if found_dd: break
                    
                    if found_dd: continue

                    # 2. Look for Checkboxes (Placements)
                    checkboxes = root.find_elements(By.XPATH, f".//span[contains(text(), '{part}')]/preceding-sibling::input[@type='checkbox']")
                    if not checkboxes: # Try text itself if it's the label
                        checkboxes = root.find_elements(By.XPATH, f".//label[contains(., '{part}')]//input[@type='checkbox']")
                    
                    if checkboxes:
                        for cb in checkboxes:
                            if not cb.is_selected() and cb.is_displayed():
                                self._log(f"Checking placement: '{part}'")
                                self._driver.execute_script("arguments[0].click();", cb)
                                time.sleep(1)
                                return True
                
                return False

            # Process Category 1 and Category 2 from CSV
            handle_hierarchy(cat1)
            handle_hierarchy(cat2)

            time.sleep(2)
            save_btns = self._driver.find_elements(By.XPATH, "//button[contains(text(),'Save categories')]")
            if save_btns:
                self._log("Action: Saving Categories")
                self._driver.execute_script("arguments[0].scrollIntoView(true);", save_btns[0])
                save_btns[0].click()
                time.sleep(3)
            else:
                self._log("FAIL: Save button hidden")
        except Exception as e:
            self._log(f"Categorization Error: {str(e)}")

def main():
    app = QApplication(sys.argv)
    window = MainApp()
    window.show()
    sys.exit(app.exec_())
if __name__ == "__main__":
    main()
