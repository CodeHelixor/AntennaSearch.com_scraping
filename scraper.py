#!/usr/bin/env python3
"""
AntennaSearch.com Web Scraper
Optimized single-file scraping script with GUI
"""

import os
import sys
import time
import threading
from pathlib import Path
from tkinter import *
from tkinter import ttk, messagebox
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException


class AntennaSearchScraper:
    """Optimized scraper for AntennaSearch.com"""
    
    def __init__(self):
        self.driver = None
        self.base_url = "https://antennasearch.com"
        self.chromedriver_path = Path(__file__).parent / "chromedriver.exe"
        
    def _setup_driver(self):
        """Configure and initialize Chrome WebDriver with optimizations"""
        if not self.chromedriver_path.exists():
            raise FileNotFoundError(
                f"ChromeDriver not found at: {self.chromedriver_path}"
            )
        
        # Optimized Chrome options
        chrome_options = Options()
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Performance optimizations
        chrome_options.add_argument("--disable-extensions")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        
        # Optional: Run headless (uncomment if needed)
        # chrome_options.add_argument("--headless")
        
        # Initialize service
        service = Service(str(self.chromedriver_path))
        
        try:
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.implicitly_wait(10)
            return True
        except WebDriverException as e:
            print(f"Error initializing WebDriver: {e}")
            return False
    
    def open_website(self, city=None, state=None):
        """Open AntennaSearch.com and automatically fill form with city/state"""
        if not self.driver:
            if not self._setup_driver():
                return False
        
        try:
            print(f"Opening {self.base_url}...")
            self.driver.get(self.base_url)
            
            # Wait for page to load completely
            WebDriverWait(self.driver, 15).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
            
            print(f"Successfully opened {self.base_url}")
            print(f"Page title: {self.driver.title}")
            
            # If city or state provided, fill form and submit
            if city or state:
                if self.fill_and_submit_form(city, state):
                    print("Form submitted successfully!")
                    return True
                else:
                    print("Warning: Form submission failed, but page is open")
                    return True
            else:
                print("No location specified - opened homepage")
                return True
            
        except TimeoutException:
            print("Timeout waiting for page to load")
            return False
        except Exception as e:
            print(f"Error opening website: {e}")
            return False
    
    def fill_and_submit_form(self, city=None, state=None):
        """Fill the address input field and submit the form"""
        try:
            # Build address string from city and state
            address_parts = []
            if city:
                address_parts.append(city.strip())
            if state:
                address_parts.append(state.strip())
            
            address_text = ", ".join(address_parts) if address_parts else ""
            
            if not address_text:
                print("No address to fill")
                return False
            
            print(f"Filling address field with: {address_text}")
            
            # Wait for the address input field to be present and clickable
            address_input = WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.ID, "address1"))
            )
            
            # Wait for it to be clickable
            WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.ID, "address1"))
            )
            
            # Clear any existing value and fill the address
            address_input.clear()
            address_input.send_keys(address_text)
            
            print(f"Address entered: {address_text}")
            
            # Wait a moment for the input to register
            time.sleep(0.5)
            
            # Find and click the submit button
            # Submit button is: button with type="submit" inside form id="mainForm"
            submit_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "form#mainForm button[type='submit']"))
            )
            
            print("Clicking submit button...")
            
            # Scroll to button if needed and click
            self.driver.execute_script("arguments[0].scrollIntoView(true);", submit_button)
            time.sleep(0.3)
            submit_button.click()
            
            # Wait for form submission (wait for URL change or page load)
            print("Waiting for form submission...")
            time.sleep(2)
            
            # Wait for the new page to load
            WebDriverWait(self.driver, 15).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
            
            print(f"Form submitted! Current URL: {self.driver.current_url}")
            
            # Wait for results table to load and click the row with id="id0"
            time.sleep(1)  # Give page time to render
            if self.click_table_row_id0():
                print("Successfully clicked table row id0")
            else:
                print("Warning: Could not click table row id0")
            
            return True
            
        except TimeoutException as e:
            print(f"Timeout while filling/submitting form: {e}")
            return False
        except Exception as e:
            print(f"Error filling/submitting form: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def click_table_row_id0(self):
        """Click the table row with id='id0' on the results page"""
        try:
            print("\n" + "-"*50)
            print("Looking for table row with id='id0'...")
            
            # Wait for the table row to be present
            # Try multiple strategies to find the element
            row_element = None
            
            # Strategy 1: Direct ID lookup
            try:
                row_element = WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.ID, "id0"))
                )
                print("Found row with id='id0' using ID selector")
            except TimeoutException:
                print("Row with id='id0' not found using ID selector, trying alternatives...")
            
            # Strategy 2: XPath for tr element with id
            if not row_element:
                try:
                    row_element = WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.XPATH, "//tr[@id='id0']"))
                    )
                    print("Found row with id='id0' using XPath")
                except TimeoutException:
                    print("Row with id='id0' not found using XPath")
            
            # Strategy 3: CSS selector
            if not row_element:
                try:
                    row_element = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, "tr#id0"))
                    )
                    print("Found row with id='id0' using CSS selector")
                except TimeoutException:
                    print("Row with id='id0' not found using CSS selector")
            
            # Strategy 4: Wait for table to load and search all rows
            if not row_element:
                print("Trying to find table and search for row with id='id0'...")
                try:
                    # Wait for any table to appear
                    WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.TAG_NAME, "table"))
                    )
                    
                    # Get all tr elements and find the one with id="id0"
                    all_rows = self.driver.find_elements(By.TAG_NAME, "tr")
                    for row in all_rows:
                        try:
                            if row.get_attribute("id") == "id0":
                                row_element = row
                                print("Found row with id='id0' by searching all table rows")
                                break
                        except:
                            continue
                except Exception as e:
                    print(f"Error searching for table rows: {e}")
            
            # Click the found row
            if row_element:
                print("Row found! Clicking row with id='id0'...")
                
                # Scroll to the row element
                self.driver.execute_script(
                    "arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", 
                    row_element
                )
                time.sleep(0.5)
                
                # Try multiple click methods
                clicked = False
                
                # Method 1: Click on the link inside the row (preferred method)
                try:
                    link_in_row = row_element.find_element(By.TAG_NAME, "a")
                    if link_in_row:
                        print("Found link inside row, clicking link...")
                        self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", link_in_row)
                        time.sleep(0.3)
                        self.driver.execute_script("arguments[0].click();", link_in_row)
                        clicked = True
                        print("Clicked link inside row using JavaScript")
                except Exception as e:
                    print(f"Clicking link in row failed: {e}")
                
                # Method 2: JavaScript click on the row itself
                if not clicked:
                    try:
                        self.driver.execute_script("arguments[0].click();", row_element)
                        clicked = True
                        print("Clicked row using JavaScript")
                    except Exception as e:
                        print(f"JavaScript click failed: {e}")
                
                # Method 3: Regular click if JS click didn't work
                if not clicked:
                    try:
                        row_element.click()
                        clicked = True
                        print("Clicked row using regular click")
                    except Exception as e:
                        print(f"Regular click failed: {e}")
                
                if clicked:
                    # Wait for navigation or content change
                    print("Waiting for page to respond to click...")
                    time.sleep(2)
                    
                    # Wait for page to load (handle both same-page and navigation cases)
                    try:
                        WebDriverWait(self.driver, 15).until(
                            lambda d: d.execute_script("return document.readyState") == "complete"
                        )
                    except:
                        pass
                    
                    print(f"Row clicked successfully! Current URL: {self.driver.current_url}")
                    print("-"*50 + "\n")
                    return True
                else:
                    print("Warning: Could not click the row element")
                    print("-"*50 + "\n")
                    return False
            else:
                print("Error: Could not find table row with id='id0'")
                print("Available table rows on page:")
                try:
                    all_rows = self.driver.find_elements(By.TAG_NAME, "tr")
                    for i, row in enumerate(all_rows[:10]):  # Show first 10 rows
                        row_id = row.get_attribute("id")
                        if row_id:
                            print(f"  Row {i}: id='{row_id}'")
                except:
                    pass
                print("-"*50 + "\n")
                return False
                
        except TimeoutException as e:
            print(f"Timeout while looking for table row: {e}")
            print("-"*50 + "\n")
            return False
        except Exception as e:
            print(f"Error clicking table row: {e}")
            import traceback
            traceback.print_exc()
            print("-"*50 + "\n")
            return False
    
    def wait_for_element(self, by, value, timeout=10):
        """Wait for an element to be present"""
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, value))
            )
            return element
        except TimeoutException:
            print(f"Element not found: {by}={value}")
            return None
    
    def get_page_source(self):
        """Get the current page source"""
        if self.driver:
            return self.driver.page_source
        return None
    
    def close(self):
        """Close the browser and clean up"""
        if self.driver:
            self.driver.quit()
            self.driver = None
            print("Browser closed")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()


class SearchGUI:
    """Modern GUI for AntennaSearch.com scraper"""
    
    def __init__(self):
        self.root = Tk()
        self.root.title("AntennaSearch.com Scraper")
        self.root.geometry("550x400")
        self.root.resizable(False, False)
        self.root.configure(bg="#f0f0f0")
        
        # Center the window
        self.center_window()
        
        # Variables
        self.city_var = StringVar()
        self.state_var = StringVar()
        self.scraper = None
        self.submit_btn = None
        
        # Setup UI
        self.create_widgets()
        
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
    
    def create_widgets(self):
        """Create and layout all GUI widgets"""
        
        # Main container with padding
        main_frame = Frame(self.root, bg="#f0f0f0", padx=50, pady=35)
        main_frame.pack(fill=BOTH, expand=True)
        
        # Title
        title_label = Label(
            main_frame,
            text="AntennaSearch.com",
            font=("Segoe UI", 26, "bold"),
            bg="#f0f0f0",
            fg="#2c3e50"
        )
        title_label.pack(pady=(0, 8))
        
        subtitle_label = Label(
            main_frame,
            text="Enter Location Details",
            font=("Segoe UI", 11),
            bg="#f0f0f0",
            fg="#7f8c8d"
        )
        subtitle_label.pack(pady=(0, 25))
        
        # City input section
        city_frame = Frame(main_frame, bg="#f0f0f0")
        city_frame.pack(fill=X, pady=(0, 18))
        
        city_label = Label(
            city_frame,
            text="City Name:",
            font=("Segoe UI", 10, "bold"),
            bg="#f0f0f0",
            fg="#34495e",
            anchor="w"
        )
        city_label.pack(fill=X, pady=(0, 6))
        
        city_entry = Entry(
            city_frame,
            textvariable=self.city_var,
            font=("Segoe UI", 11),
            relief=SOLID,
            borderwidth=1,
            highlightthickness=1,
            highlightcolor="#3498db",
            highlightbackground="#bdc3c7"
        )
        city_entry.pack(fill=X, ipady=8)
        
        # State input section
        state_frame = Frame(main_frame, bg="#f0f0f0")
        state_frame.pack(fill=X, pady=(0, 25))
        
        state_label = Label(
            state_frame,
            text="State Name:",
            font=("Segoe UI", 10, "bold"),
            bg="#f0f0f0",
            fg="#34495e",
            anchor="w"
        )
        state_label.pack(fill=X, pady=(0, 6))
        
        state_entry = Entry(
            state_frame,
            textvariable=self.state_var,
            font=("Segoe UI", 11),
            relief=SOLID,
            borderwidth=1,
            highlightthickness=1,
            highlightcolor="#3498db",
            highlightbackground="#bdc3c7"
        )
        state_entry.pack(fill=X, ipady=8)
        
        # Submit button - make it more visible
        self.submit_btn = Button(
            main_frame,
            text="🔍 Search & Open Browser",
            command=self.on_submit,
            font=("Segoe UI", 13, "bold"),
            bg="#3498db",
            fg="white",
            activebackground="#2980b9",
            activeforeground="white",
            relief=FLAT,
            cursor="hand2",
            padx=30,
            pady=15,
            borderwidth=0
        )
        self.submit_btn.pack(fill=X, pady=(5, 0), ipady=8)
        
        # Bind Enter key to submit
        city_entry.bind("<Return>", lambda e: self.on_submit())
        state_entry.bind("<Return>", lambda e: self.on_submit())
        
        # Info label
        info_label = Label(
            main_frame,
            text="(Leave blank to search all locations)",
            font=("Segoe UI", 9),
            bg="#f0f0f0",
            fg="#95a5a6"
        )
        info_label.pack(pady=(12, 0))
        
        # Focus on city entry
        city_entry.focus()
    
    def on_submit(self):
        """Handle submit button click"""
        city = self.city_var.get().strip()
        state = self.state_var.get().strip()
        
        # Disable submit button to prevent multiple clicks
        if self.submit_btn:
            self.submit_btn.config(state=DISABLED, text="Opening... Please wait")
            self.root.update()
        
        # Open browser immediately - no confirmation needed
        # Open browser in separate thread to keep GUI responsive
        threading.Thread(
            target=self.open_browser,
            args=(city, state),
            daemon=False
        ).start()
        
        # Show message and close GUI after delay
        self.root.after(1000, self.root.destroy)
    
    def open_browser(self, city, state):
        """Open browser with search parameters"""
        try:
            scraper = AntennaSearchScraper()
            if scraper.open_website(city=city if city else None, 
                                     state=state if state else None):
                print("\n" + "="*50)
                print("Browser opened successfully!")
                print(f"Location: {city if city else 'All'} {state if state else ''}")
                print("You can now interact with the page.")
                print("="*50 + "\n")
                
                # Keep script running until browser is closed
                try:
                    while scraper.driver:
                        scraper.driver.current_url
                        import time
                        time.sleep(1)
                except:
                    print("\nBrowser closed by user.")
                    scraper.close()
            else:
                print("ERROR: Failed to open browser. Check console for details.")
                messagebox.showerror(
                    "Error",
                    "Failed to open browser. Check console for details."
                )
        except Exception as e:
            print(f"ERROR: An error occurred: {str(e)}")
            messagebox.showerror(
                "Error",
                f"An error occurred: {str(e)}"
            )
    
    def run(self):
        """Start the GUI application"""
        self.root.mainloop()


def main():
    """Main execution function"""
    # Create and run GUI
    app = SearchGUI()
    app.run()


if __name__ == "__main__":
    main()

