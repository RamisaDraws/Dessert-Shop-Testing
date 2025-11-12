import unittest
import time
import csv
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException


class TestEcommerceOrder(unittest.TestCase):
    def setUp(self):
        """Runs before EACH test method - special name"""
        options = Options()
        
        # Detect if running in GitHub Actions or locally
        is_github_actions = os.getenv('GITHUB_ACTIONS') == 'true'
        
        if is_github_actions:
            # Configuration for GitHub Actions (Ubuntu)
            # Use the Chrome installed by the workflow
            options.binary_location = "/opt/chrome/chrome"
            chromedriver_path = "/usr/local/bin/chromedriver"
            
            # Try with minimal options first
            options.add_argument('--headless')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-gpu')
            options.add_argument('--disable-software-rasterizer')
            options.add_argument('--disable-extensions')
            options.add_argument('--disable-logging')
            options.add_argument('--disable-in-process-stack-traces')
            options.add_argument('--log-level=3')
            options.add_argument('--window-size=1920,1080')
            options.add_argument('--single-process')  # Run in single process mode
            options.add_argument('--disable-features=VizDisplayCompositor')
            
            self.base_url = "http://localhost/fos"
        else:
            # Configuration for local Windows testing
            options.binary_location = r"C:\Users\ramis\OneDrive\Desktop\testing\chrome-win32\chrome.exe"
            chromedriver_path = r"C:\Users\ramis\OneDrive\Desktop\testing\chromedriver-win32\chromedriver.exe"
            self.base_url = "http://localhost/fos"
        
        # Common options for both environments
        if not is_github_actions:
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
        
        options.add_argument('--disable-extensions')
        options.add_argument('--disable-popup-blocking')
        options.add_argument('--disable-notifications')
        options.add_argument('--disable-infobars')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_argument('--no-first-run')
        
        if not is_github_actions:
            options.add_argument('--start-maximized')
        
        service = Service(chromedriver_path)
        # Invoke Chrome browser
        self.driver = webdriver.Chrome(service=service, options=options)
        
        if not is_github_actions:
            self.driver.maximize_window()
            
        self.wait = WebDriverWait(self.driver, 10)

    def tearDown(self):
        """Runs after EACH test method - special name"""
        time.sleep(2)
        self.driver.quit()

    def scroll_to_element(self, element):
        """Helper method to scroll an element into view"""
        self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", element)
        time.sleep(0.5)

    def scroll_down(self, pixels=300):
        """Helper method to scroll down by specified pixels"""
        self.driver.execute_script(f"window.scrollBy(0, {pixels});")
        time.sleep(0.5)
    
    def remove_preloader(self):
        """Forcefully remove the preloader overlay using JavaScript"""
        try:
            self.driver.execute_script("""
                // Find and remove preloader2
                var preloader = document.getElementById('preloader2');
                if (preloader) {
                    preloader.remove();
                }
                // Also try to remove by display style
                var preloaders = document.querySelectorAll('[id*="preloader"]');
                preloaders.forEach(function(el) {
                    el.style.display = 'none';
                    el.remove();
                });
            """)
            time.sleep(0.2)
        except:
            pass
    
    def close_modal(self):
        """Close any open modals"""
        try:
            # Try to find and click the close button
            close_button = self.driver.find_element(By.CSS_SELECTOR, "#uni_modal_right .close")
            close_button.click()
            time.sleep(0.5)
        except:
            # If close button doesn't work, use JavaScript to hide modal
            try:
                self.driver.execute_script("""
                    $('#uni_modal_right').modal('hide');
                    $('.modal-backdrop').remove();
                    $('body').removeClass('modal-open');
                """)
                time.sleep(0.5)
            except:
                pass

    def save_screenshot(self, filename):
        """Take a screenshot starting from the calculation box container"""
        try:
            # Find the parent container that holds the calculations
            try:
                # First try to find the checkbox
                late_evening_checkbox = self.driver.find_element(By.ID, 'lateEveningDiscount')
                # Get its parent container (the box that contains all calculation elements)
                parent_container = late_evening_checkbox.find_element(By.XPATH, './ancestor::*[contains(@class, "card") or contains(@class, "container") or contains(@class, "box")][1]')
                # Scroll to show the parent container at the top
                self.driver.execute_script(
                    "arguments[0].scrollIntoView({behavior: 'instant', block: 'start'});", 
                    parent_container
                )
                time.sleep(0.5)
            except:
                # If can't find parent, try alternative approach
                try:
                    late_evening_checkbox = self.driver.find_element(By.ID, 'lateEveningDiscount')
                    # Get the parent element
                    parent = self.driver.execute_script("return arguments[0].parentElement;", late_evening_checkbox)
                    # Scroll to parent
                    self.driver.execute_script(
                        "arguments[0].scrollIntoView({behavior: 'instant', block: 'start'});", 
                        parent
                    )
                    time.sleep(0.3)
                    # Scroll up a bit more to ensure box border is visible
                    self.driver.execute_script("window.scrollBy(0, -60);")
                    time.sleep(0.5)
                except:
                    # Final fallback to SST section
                    try:
                        grand_total_section = self.driver.find_element(By.ID, 'sst-section')
                        self.driver.execute_script(
                            "arguments[0].scrollIntoView({behavior: 'instant', block: 'start'});", 
                            grand_total_section
                        )
                        self.driver.execute_script("window.scrollBy(0, -100);")
                        time.sleep(0.5)
                    except:
                        pass
            
            # Take screenshot
            self.driver.save_screenshot(filename)
            return filename
        except Exception as e:
            return None

    def read_test_cases_from_csv(self, filename='test_cases.csv'):
        """Read test cases from CSV file"""
        test_cases = []
        try:
            with open(filename, 'r') as file:
                csv_reader = csv.DictReader(file)
                for row in csv_reader:
                    test_cases.append(row)
            return test_cases
        except FileNotFoundError:
            print(f"ERROR: File '{filename}' not found!")
            return []
        except Exception as e:
            print(f"ERROR reading CSV file: {str(e)}")
            return []

    def clear_cart(self):
        """Helper method to clear all items from cart before test"""
        try:
            self.driver.get(f"{self.base_url}/index.php?page=cart_list")
            time.sleep(2)
            
            delete_buttons = self.driver.find_elements(By.CLASS_NAME, 'rem_cart')
            
            if len(delete_buttons) == 0:
                return
            
            while len(delete_buttons) > 0:
                try:
                    delete_buttons = self.driver.find_elements(By.CLASS_NAME, 'rem_cart')
                    if len(delete_buttons) == 0:
                        break
                    
                    delete_btn = delete_buttons[0]
                    self.scroll_to_element(delete_btn)
                    delete_btn.click()
                    time.sleep(1)
                    
                except Exception as e:
                    break
            
        except Exception as e:
            pass

    def run_single_test_case(self, test_case, case_number):
        """Helper method to run a single test case"""
        try:
            print(f"\n{'='*60}")
            print(f"Test Case {case_number}")
            print(f"{'='*60}")
            
            # Print input configuration
            print(f"Input Configuration:")
            print(f"  Chocolate Cake: {test_case['chocolate_cake_qty']}")
            print(f"  Donut: {test_case['donut_qty']}")
            print(f"  Eclair: {test_case['eclair_qty']}")
            print(f"  Latte: {test_case['latte_qty']}")
            print(f"  Lemon Iced Tea: {test_case['lemon_tea_qty']}")
            print(f"  Mocha: {test_case['mocha_qty']}")
            print(f"  Tiramisu: {test_case['tiramisu_qty']}")
            print(f"  Vanilla Slice: {test_case['vanilla_slice_qty']}")
            print(f"  Delivery: {test_case['delivery_option']}")
            print(f"  Expected Total: ${test_case['expected_total']}")
            
            # Clear cart
            self.clear_cart()
            time.sleep(1)
            
            # Navigate to homepage
            self.driver.get(f"{self.base_url}/")
            time.sleep(2)
            
            # Add items to cart
            items_to_add = [
                ('chocolate_cake_qty', 'Chocolate Cake ($25.50)'),
                ('donut_qty', 'Donut ($7.50)'),
                ('eclair_qty', 'Eclair ($7.00)'),
                ('latte_qty', 'Latte ($16.00)'),
                ('lemon_tea_qty', 'Lemon Iced Tea ($10.00)'),
                ('mocha_qty', 'Mocha ($15.00)'),
                ('tiramisu_qty', 'Tiramisu ($15.50)'),
                ('vanilla_slice_qty', 'Vanilla Slice ($9.50)'),
            ]
            
            for item_index, (qty_key, item_name) in enumerate(items_to_add):
                qty = int(test_case[qty_key])
                if qty > 0:
                    # Scroll to see items
                    if item_index > 0 and item_index % 4 == 0:
                        self.scroll_down(300)
                        time.sleep(0.5)
                    
                    try:
                        # Remove any preloader overlay
                        self.remove_preloader()
                        
                        view_buttons = self.driver.find_elements(By.CLASS_NAME, 'view_prod')
                        
                        if item_index < len(view_buttons):
                            view_button = view_buttons[item_index]
                            self.scroll_to_element(view_button)
                            time.sleep(0.3)
                            
                            # Remove preloader again before clicking
                            self.remove_preloader()
                            view_button.click()
                            time.sleep(1.5)
                            
                            # Wait for modal
                            modal = self.wait.until(
                                EC.visibility_of_element_located((By.ID, 'uni_modal_right'))
                            )
                            time.sleep(0.5)
                            
                            # Set quantity
                            if qty > 1:
                                plus_button = self.driver.find_element(By.ID, 'qty-plus')
                                for i in range(qty - 1):
                                    plus_button.click()
                                    time.sleep(0.3)
                            
                            time.sleep(0.5)
                            
                            # Remove preloader before adding to cart
                            self.remove_preloader()
                            
                            # Add to cart
                            add_to_cart_btn = self.driver.find_element(By.ID, 'add_to_cart_modal')
                            
                            # Enable console logging to debug AJAX
                            self.driver.execute_script("""
                                console.log('About to click Add to Cart');
                                window.ajaxSuccess = false;
                                $(document).ajaxComplete(function(event, xhr, settings) {
                                    console.log('AJAX completed:', settings.url, 'Status:', xhr.status, 'Response:', xhr.responseText);
                                    if (settings.url.indexOf('add_to_cart') > -1) {
                                        window.ajaxSuccess = (xhr.responseText == '1');
                                    }
                                });
                            """)
                            
                            add_to_cart_btn.click()
                            
                            # Wait longer for AJAX to complete - this is critical!
                            time.sleep(10)
                            
                            # Check if AJAX succeeded
                            ajax_success = self.driver.execute_script("return window.ajaxSuccess;")
                            if not ajax_success:
                                print(f"    ⚠️ AJAX may have failed for item")
                                time.sleep(5)  
                            
                            # Get console logs
                            logs = self.driver.get_log('browser')
                            for log in logs[-5:]:  # Last 5 logs
                                print(f"    Browser Log: {log}")
                            
                            # Remove preloader after adding to cart (AJAX completes)
                            self.remove_preloader()
                            time.sleep(1)
                            
                            # Close the modal
                            self.close_modal()
                            time.sleep(0.5)
                        
                    except (NoSuchElementException, TimeoutException) as e:
                        pass
            
            # Navigate to Cart page
            self.driver.execute_script("window.scrollTo(0, 0);")
            time.sleep(0.5)
            
            # Remove any preloader before clicking cart
            self.remove_preloader()
            
            try:
                cart_link = self.wait.until(
                    EC.element_to_be_clickable((By.XPATH, "//a[contains(@href, 'page=cart_list')]"))
                )
                cart_link.click()
                time.sleep(2)
                
                # Remove preloader after page loads
                self.remove_preloader()
                
            except TimeoutException:
                raise
            
            # Select late evening discount
            self.scroll_down(400)
            time.sleep(0.5)
            
            try:
                late_evening_checkbox = self.driver.find_element(By.ID, "lateEveningDiscount")
                self.scroll_to_element(late_evening_checkbox)
                
                if not late_evening_checkbox.is_selected():
                    self.driver.execute_script("arguments[0].click();", late_evening_checkbox)
                    time.sleep(1)
                
            except NoSuchElementException:
                raise
            
            # Click Calculate Bill
            self.scroll_down(200)
            time.sleep(0.5)
            
            try:
                calculate_btn = self.driver.find_element(By.ID, "calculateBill")
                self.scroll_to_element(calculate_btn)
                time.sleep(0.5)
                calculate_btn.click()
                time.sleep(2)
                
            except NoSuchElementException:
                raise
            
            # Verify Grand Total
            self.scroll_down(300)
            time.sleep(1)
            
            try:
                # Wait for SST section
                sst_section = self.wait.until(
                    EC.visibility_of_element_located((By.ID, 'sst-section'))
                )
                
                # Get grand total
                grand_total_element = self.driver.find_element(By.ID, 'grand-total')
                self.scroll_to_element(grand_total_element)
                time.sleep(0.5)
                
                computed_value = grand_total_element.text.strip()
                computed_value = computed_value.replace('$', '').replace(',', '').strip()
                expected_value = test_case['expected_total'].strip()
                
                computed_float = float(computed_value)
                expected_float = float(expected_value)
                
                print(f"  Computed Total: ${computed_float:.2f}")
                
                # Assert values match
                self.assertAlmostEqual(
                    computed_float, 
                    expected_float,
                    places=2,
                    msg=f"Expected ${expected_float:.2f}, but got ${computed_float:.2f}"
                )
                
                # Test PASSED
                print(f"\n{'='*60}")
                print(f"✓✓✓ TEST CASE {case_number} PASSED ✓✓✓")
                print(f"{'='*60}")
                self.save_screenshot(f"test_case_{case_number}_PASSED.png")
                print(f"Screenshot saved as test_case_{case_number}_PASSED.png\n")
                return True
                
            except (NoSuchElementException, AssertionError) as e:
                # Test FAILED
                print(f"\n{'='*60}")
                print(f"✗✗✗ TEST CASE {case_number} FAILED ✗✗✗")
                print(f"Error: {str(e)}")
                print(f"{'='*60}")
                self.save_screenshot(f"test_case_{case_number}_FAILED.png")
                print(f"Screenshot saved as test_case_{case_number}_FAILED.png\n")
                return False
            
        except Exception as e:
            # Unexpected error
            print(f"\n{'='*60}")
            print(f"✗✗✗ TEST CASE {case_number} ERROR ✗✗✗")
            print(f"Error: {str(e)}")
            print(f"{'='*60}")
            self.save_screenshot(f"test_case_{case_number}_ERROR.png")
            print(f"Screenshot saved as test_case_{case_number}_ERROR.png\n")
            return False

    def test_all_ecommerce_orders(self):
        """Main test method that runs all test cases from CSV file"""
        
        print("\n" + "="*70)
        print("STARTING AUTOMATED TEST SUITE FOR E-COMMERCE ORDER SYSTEM")
        print("="*70 + "\n")
        
        # Read test cases from CSV
        test_cases = self.read_test_cases_from_csv('test_cases.csv')
        
        if not test_cases:
            self.fail("No test cases found in CSV file!")
        
        print(f"Loaded {len(test_cases)} test cases from CSV file\n")
        
        # Track results
        results = []
        passed_count = 0
        failed_count = 0
        
        # Iterate through all test cases
        for i, test_case in enumerate(test_cases, start=1):
            result = self.run_single_test_case(test_case, i)
            results.append((i, result))
            
            if result:
                passed_count += 1
            else:
                failed_count += 1
            
            # Wait between test cases (except after the last one)
            if i < len(test_cases):
                time.sleep(3)
        
        # Print summary
        print("\n" + "="*70)
        print("TEST SUITE SUMMARY")
        print("="*70)
        print(f"Total Test Cases: {len(test_cases)}")
        print(f"Passed: {passed_count} ✓")
        print(f"Failed: {failed_count} ✗")
        print(f"Success Rate: {(passed_count/len(test_cases)*100):.1f}%")
        print("\nDetailed Results:")
        for case_num, result in results:
            status = "PASSED ✓" if result else "FAILED ✗"
            print(f"  Test Case {case_num}: {status}")
        print("="*70 + "\n")
        
        # Final assertion - fail if any test case failed
        self.assertEqual(
            failed_count, 
            0, 
            f"{failed_count} out of {len(test_cases)} test cases failed"
        )


if __name__ == "__main__":
    # Run with unittest
    unittest.main(verbosity=2)