import random
import time
import threading
import requests
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import subprocess
import sys

# ---------------- CONFIG ----------------
CHROMEDRIVER_PATH = r"./chromedriver"
CHROME_BINARY_PATH = r"/usr/bin/google-chrome"

# IPRoyal Proxy Configuration
IPROYAL_USERNAME = "f2wSTy0"
IPROYAL_PASSWORD = "8CR2Iiyr2lbfM72"
IPROYAL_HOST = "us4.4g.iproyal.com"
IPROYAL_PORT = 7488

VISIT_LINKS = [
    "https://rumble.com/v712xa2-cryptocurrency-trading-course-from-beginner-to-expert.html?e9s=src_v1_cbl%2Csrc_v1_upp_a",
]

THREADS_PER_BATCH = 1
TOTAL_BATCHES = 1000
THREAD_START_DELAY = 6

# # For IP verification through proxy
# PROXIES = {
#     'http': f'http://{IPROYAL_USERNAME}:{IPROYAL_PASSWORD}@{IPROYAL_HOST}:{IPROYAL_PORT}',
#     'https': f'http://{IPROYAL_USERNAME}:{IPROYAL_PASSWORD}@{IPROYAL_HOST}:{IPROYAL_PORT}',
# }
# # ----------------------------------------

# def verify_proxy_with_requests(session_id=None):
#     """Verify proxy is working using requests library"""
#     try:
#         username = IPROYAL_USERNAME
#         if session_id:
#             username = f"{IPROYAL_USERNAME}_session-{session_id}"
        
#         # IPRoyal requires credentials in URL format with proper encoding
#         from urllib.parse import quote
#         encoded_user = quote(username, safe='')
#         encoded_pass = quote(IPROYAL_PASSWORD, safe='')
        
#         proxy = {
#             'http': f'http://{encoded_user}:{encoded_pass}@{IPROYAL_HOST}:{IPROYAL_PORT}',
#             'https': f'http://{encoded_user}:{encoded_pass}@{IPROYAL_HOST}:{IPROYAL_PORT}',
#         }
        
#         print(f"[DEBUG] Testing proxy: {IPROYAL_HOST}:{IPROYAL_PORT}")
#         print(f"[DEBUG] Username: {username}")
        
#         # Test with HTTP first (simpler)
#         response = requests.get('http://api.ipify.org?format=json', proxies=proxy, timeout=20)
#         ip_data = response.json()
#         return ip_data.get('ip')
#     except Exception as e:
#         print(f"[ERROR] Proxy verification failed: {e}")
#         print(f"[DEBUG] Full proxy string: http://{username}:***@{IPROYAL_HOST}:{IPROYAL_PORT}")
#         return None

# def start_chrome_with_proxy_via_ssh_tunnel(session_id, port=9090):
#     """
#     Alternative: Use SSH local port forwarding or external proxy tool
#     This function would start a local SOCKS/HTTP proxy that forwards to IPRoyal
#     """
#     # This is a placeholder for advanced setup
#     pass

# def build_chrome_driver_with_extension(session_id=None, headless=False):
#     """
#     Use Chrome with custom proxy using --proxy-server and disable security features
#     """
#     username = IPROYAL_USERNAME
#     if session_id:
#         username = f"{IPROYAL_USERNAME}_session-{session_id}"
    
#     options = Options()
#     options.binary_location = CHROME_BINARY_PATH
    
#     # Critical: Set proxy server with auth in URL format
#     proxy_url = f"http://{username}:{IPROYAL_PASSWORD}@{IPROYAL_HOST}:{IPROYAL_PORT}"
    
#     # This won't work for HTTP auth, but we'll try a workaround
#     options.add_argument(f'--proxy-server={IPROYAL_HOST}:{IPROYAL_PORT}')
    
#     if headless:
#         options.add_argument("--headless=new")
    
#     options.add_argument("--disable-blink-features=AutomationControlled")
#     options.add_argument("--no-sandbox")
#     options.add_argument("--disable-gpu")
#     options.add_argument("--disable-dev-shm-usage")
#     options.add_argument("--ignore-certificate-errors")
    
#     options.add_experimental_option("excludeSwitches", ["enable-automation"])
#     options.add_experimental_option('useAutomationExtension', False)
    
#     options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
#     service = Service(CHROMEDRIVER_PATH)
#     driver = webdriver.Chrome(service=service, options=options)
    
#     # Try to inject proxy credentials via CDP (Chrome DevTools Protocol)
#     try:
#         driver.execute_cdp_cmd('Network.enable', {})
#         driver.execute_cdp_cmd('Network.setExtraHTTPHeaders', {
#             'headers': {
#                 'Proxy-Authorization': f'Basic {encode_credentials(username, IPROYAL_PASSWORD)}'
#             }
#         })
#     except Exception as e:
#         print(f"[WARN] Could not set proxy auth via CDP: {e}")
    
#     driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
#     return driver

# def encode_credentials(username, password):
#     """Base64 encode credentials for Basic auth"""
#     import base64
#     credentials = f"{username}:{password}"
#     return base64.b64encode(credentials.encode()).decode()

# def run_browser_with_proxy(link, thread_id, session_id, headless=False):
#     """Open Selenium Chrome through IPRoyal proxy and simulate human activity."""
    
#     # First verify proxy works with requests
#     print(f"[Thread {thread_id}] Verifying proxy connection with requests library...")
#     proxy_ip = verify_proxy_with_requests(session_id)
    
#     if proxy_ip:
#         print(f"[Thread {thread_id}] ✅ Proxy verified! IP: {proxy_ip}")
#     else:
#         print(f"[Thread {thread_id}] ⚠️ Proxy verification failed! Check credentials.")
#         print(f"[Thread {thread_id}] Proxy: {IPROYAL_HOST}:{IPROYAL_PORT}")
#         print(f"[Thread {thread_id}] Username: {IPROYAL_USERNAME}")
#         return
    
#     try:
#         print(f"[Thread {thread_id}] Starting Chrome (Note: Selenium may not support HTTP proxy auth directly)...")
#         driver = build_chrome_driver_with_extension(session_id, headless=headless)
        
#         # Check if we're actually using proxy in Selenium
#         print(f"[Thread {thread_id}] Checking Selenium's IP...")
#         driver.get("https://api.ipify.org?format=json")
#         time.sleep(3)
        
#         try:
#             selenium_ip = driver.find_element(By.TAG_NAME, "body").text
#             print(f"[Thread {thread_id}] Selenium IP: {selenium_ip}")
            
#             if proxy_ip not in selenium_ip:
#                 print(f"[Thread {thread_id}] ⚠️ WARNING: Selenium is NOT using proxy!")
#                 print(f"[Thread {thread_id}] Expected: {proxy_ip}, Got: {selenium_ip}")
#                 print(f"[Thread {thread_id}] This is a known limitation with HTTP auth proxies in Selenium.")
#         except Exception as e:
#             print(f"[Thread {thread_id}] Could not check IP: {e}")
        
#     except WebDriverException as e:
#         print(f"[Thread {thread_id}] ❌ Failed to start ChromeDriver: {e}")
#         return
#     except Exception as e:
#         print(f"[Thread {thread_id}] ❌ Error: {e}")
#         return

#     try:
#         print(f"[Thread {thread_id}] Navigating to target URL...")
#         driver.get(link)
#         time.sleep(random.uniform(12, 13))

#         try:
#             play_button = WebDriverWait(driver, 10).until(
#                 EC.element_to_be_clickable((By.XPATH, "//video[@muted and @playsinline]"))
#             )
            
#             driver.execute_script("arguments[0].click();", play_button)
#             time.sleep(2)
#             driver.execute_script("arguments[0].click();", play_button)
#             driver.find_element(By.TAG_NAME, "body").click()
#             driver.find_element(By.TAG_NAME, "body").send_keys(Keys.SPACE)
#             print(f"[Thread {thread_id}] ✅ Video playback initiated.")
            
#         except Exception as e:
#             print(f"[Thread {thread_id}] ⚠️ Play button: {e}")

#         stay = random.randint(120, 140)
#         print(f"[Thread {thread_id}] Watching for {stay}s...")
#         time.sleep(stay)

#     except Exception as e:
#         print(f"[Thread {thread_id}] ❌ Error during browsing: {e}")
#     finally:
#         try:
#             driver.quit()
#         except Exception:
#             pass
#         print(f"[Thread {thread_id}] Browser closed.")

# def worker_thread(thread_id):
#     """Thread worker"""
#     print(f"[Thread {thread_id}] Starting worker with IPRoyal proxy.")
#     session_id = f"t{thread_id}_{int(time.time())}"
#     time.sleep(random.uniform(1, 3))
#     run_browser_with_proxy(random.choice(VISIT_LINKS), thread_id, session_id, headless=False)
#     print(f"[Thread {thread_id}] Worker completed.")

# if __name__ == "__main__":
#     print("=" * 80)
#     print("IPRoyal Residential Proxy Bot")
#     print(f"Proxy: {IPROYAL_HOST}:{IPROYAL_PORT}")
#     print(f"Username: {IPROYAL_USERNAME}")
#     print(f"Password: {'*' * len(IPROYAL_PASSWORD)}")
#     print("=" * 80)
    
#     # Test proxy connection first
#     print("\n🔍 Testing proxy connection before starting...")
#     test_ip = verify_proxy_with_requests("test")
#     if test_ip:
#         print(f"✅ Proxy works! Your IP through proxy: {test_ip}\n")
#     else:
#         print("❌ Proxy test failed!")
#         print("\nPossible issues:")
#         print("1. Wrong username/password")
#         print("2. Wrong proxy host/port")
#         print("3. IPRoyal account not active or out of traffic")
#         print("4. Network firewall blocking the connection")
#         print("\nDouble-check your IPRoyal dashboard credentials:")
#         print(f"   Host: {IPROYAL_HOST}")
#         print(f"   Port: {IPROYAL_PORT}")
#         print(f"   Username: {IPROYAL_USERNAME}")
#         print(f"   Password length: {len(IPROYAL_PASSWORD)} characters")
#         response = input("\nDo you want to continue anyway? (y/n): ")
#         if response.lower() != 'y':
#             print("Exiting...")
#             sys.exit(1)
    
#     print("\n⚠️  IMPORTANT NOTE:")
#     print("Selenium + Chrome doesn't natively support HTTP proxy authentication.")
#     print("This script will verify the proxy works (using requests library),")
#     print("but Selenium may still use your direct connection.")
#     print("\nRECOMMENDED SOLUTIONS:")
#     print("1. Install selenium-wire: pip install blinker==1.7.0 selenium-wire")
#     print("2. Use a local proxy tool (Privoxy, tinyproxy) as intermediary")
#     print("3. Use Firefox instead (better proxy support)")
#     print("=" * 80 + "\n")
    
#     for batch in range(TOTAL_BATCHES):
#         print(f"\n=== Batch {batch+1}/{TOTAL_BATCHES} ===")
#         threads = []
        
#         for i in range(THREADS_PER_BATCH):
#             t = threading.Thread(target=worker_thread, args=(i+1 + batch*THREADS_PER_BATCH,))
#             t.start()
#             threads.append(t)
#             time.sleep(THREAD_START_DELAY)

#         for t in threads:
#             t.join()

#         print(f"=== Finished Batch {batch+1}/{TOTAL_BATCHES} ===")
        
#         if batch != TOTAL_BATCHES - 1:
#             time.sleep(random.uniform(12, 13))
    
#     print("\n" + "=" * 80)
#     print("All batches completed!")
#     print("=" * 80)

from seleniumwire import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
import time
import random


def build_selenium_wire_driver(session_id, headless=False):
    """Build a selenium-wire Chrome driver with IPRoyal proxy authentication."""
    chrome_opts = Options()
    
    # Essential stability arguments
    chrome_opts.add_argument("--no-sandbox")
    chrome_opts.add_argument("--disable-dev-shm-usage")
    chrome_opts.add_argument("--disable-gpu")
    chrome_opts.add_argument("--disable-software-rasterizer")
    chrome_opts.add_argument("--disable-extensions")
    chrome_opts.add_argument("--disable-blink-features=AutomationControlled")
    
    # User agent to avoid detection
    chrome_opts.add_argument("--user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    # Window size (important even in headless)
    chrome_opts.add_argument("--window-size=1920,1080")
    chrome_opts.add_argument("--start-maximized")
    
    # Disable automation flags
    chrome_opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_opts.add_experimental_option('useAutomationExtension', False)
    
    if headless:
        chrome_opts.add_argument("--headless=new")  # Use new headless mode
    
    # Set binary location only if it's not the default
    if CHROME_BINARY_PATH and CHROME_BINARY_PATH != "/usr/bin/google-chrome":
        chrome_opts.binary_location = CHROME_BINARY_PATH
    
    # Selenium-wire proxy configuration with authentication
    seleniumwire_options = {
        'proxy': {
            'http':  f'http://{IPROYAL_USERNAME}:{IPROYAL_PASSWORD}@{IPROYAL_HOST}:{IPROYAL_PORT}',
            'https': f'http://{IPROYAL_USERNAME}:{IPROYAL_PASSWORD}@{IPROYAL_HOST}:{IPROYAL_PORT}',
            'no_proxy': 'localhost,127.0.0.1'
        },
        'connection_timeout': 30,  # Increase connection timeout
        'verify_ssl': False,  # Disable SSL verification for proxy
    }
    
    try:
        service = Service(CHROMEDRIVER_PATH)
        driver = webdriver.Chrome(
            service=service, 
            options=chrome_opts, 
            seleniumwire_options=seleniumwire_options
        )
        
        # Set page load timeout
        driver.set_page_load_timeout(30)
        
        # Execute CDP commands to hide automation
        driver.execute_cdp_cmd('Network.setUserAgentOverride', {
            "userAgent": 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        return driver
    except Exception as e:
        print(f"Failed to create driver: {e}")
        raise


def verify_proxy_with_requests(session_id):
    """Verify proxy is working using requests library."""
    import requests
    
    proxy_url = f'http://{IPROYAL_USERNAME}:{IPROYAL_PASSWORD}@{IPROYAL_HOST}:{IPROYAL_PORT}'
    proxies = {
        'http': proxy_url,
        'https': proxy_url
    }
    
    try:
        response = requests.get('https://api.ipify.org?format=json', proxies=proxies, timeout=10)
        if response.status_code == 200:
            proxy_ip = response.json().get('ip')
            print(f"[Session {session_id}] Proxy verified. IP: {proxy_ip}")
            return proxy_ip
        else:
            print(f"[Session {session_id}] Proxy verification failed. Status: {response.status_code}")
            return None
    except Exception as e:
        print(f"[Session {session_id}] Proxy verification error: {e}")
        return None


def run_browser_with_proxy(link, thread_id, session_id, headless=False):
    """Open Selenium Chrome through IPRoyal proxy and simulate human activity."""
    print(f"[Thread {thread_id}] Verifying proxy with requests...")
    proxy_ip = verify_proxy_with_requests(session_id)

    if not proxy_ip:
        print(f"[Thread {thread_id}] Proxy verification failed via requests. Aborting this thread.")
        return

    driver = None
    try:
        print(f"[Thread {thread_id}] Starting Chrome via selenium-wire (this should use the proxy with auth).")
        driver = build_selenium_wire_driver(session_id=session_id, headless=headless)
        
        # Give browser a moment to fully initialize
        time.sleep(2)

        # Quick check: ask api.ipify from within the browser
        try:
            print(f"[Thread {thread_id}] Verifying IP via browser...")
            driver.get("https://api.ipify.org?format=json")
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            time.sleep(1)
            selenium_ip_text = driver.find_element(By.TAG_NAME, "body").text
            print(f"[Thread {thread_id}] Selenium (browser) ipify response: {selenium_ip_text}")
            if proxy_ip not in selenium_ip_text:
                print(f"[Thread {thread_id}] ⚠️ Selenium ipify IP doesn't match requests IP. Expected {proxy_ip}.")
        except Exception as e:
            print(f"[Thread {thread_id}] Warning: couldn't verify browser IP: {e}")

        # Navigate to the target Rumble page
        print(f"[Thread {thread_id}] Navigating to {link}")
        driver.get(link)
        time.sleep(random.uniform(4, 6))

        # Try robust playback approach
        played = False

        try:
            # Wait for video element to appear
            print(f"[Thread {thread_id}] Looking for video element...")
            WebDriverWait(driver, 12).until(EC.presence_of_element_located((By.TAG_NAME, "video")))
            
            # Mute + play via JS for better autoplay behavior
            play_result = driver.execute_script("""
                (function(){
                    const v = document.querySelector('video');
                    if(!v) return 'no_video';
                    try{ 
                        v.muted = true; 
                        v.play(); 
                        return 'play_called'; 
                    } catch(e) { 
                        return 'error: ' + e.message; 
                    }
                })();
            """)
            print(f"[Thread {thread_id}] Play attempt result: {play_result}")
            time.sleep(2)
            
            # check playback state
            is_playing = driver.execute_script("""
                const v = document.querySelector('video');
                if(!v) return false;
                return (!v.paused && !v.ended && v.readyState > 2);
            """)
            if is_playing:
                print(f"[Thread {thread_id}] ✅ Video playback initiated via JS .play() (muted).")
                played = True
        except TimeoutException:
            print(f"[Thread {thread_id}] No <video> element found quickly.")
        except Exception as e:
            print(f"[Thread {thread_id}] Video play error: {e}")

        if not played:
            try:
                # Fallback: click a play overlay/button
                play_btn = WebDriverWait(driver, 8).until(
                    EC.element_to_be_clickable((By.XPATH, "//button[contains(@class,'play') or contains(@aria-label,'play')]"))
                )
                driver.execute_script("arguments[0].click();", play_btn)
                time.sleep(1)
                print(f"[Thread {thread_id}] ✅ Clicked a play button fallback.")
                played = True
            except Exception:
                # final fallback: focus body and send SPACE
                try:
                    body = driver.find_element(By.TAG_NAME, "body")
                    body.click()
                    body.send_keys(Keys.SPACE)
                    time.sleep(1)
                    print(f"[Thread {thread_id}] ⚠️ Sent SPACE to body as fallback (may or may not start playback).")
                    played = True
                except Exception as e:
                    print(f"[Thread {thread_id}] Play fallbacks failed: {e}")

        # Stay on page for random time to simulate watching
        stay = random.randint(120, 140)
        print(f"[Thread {thread_id}] Watching for {stay} seconds...")
        for i in range(stay):
            if i % 30 == 0:  # Progress update every 30 seconds
                print(f"[Thread {thread_id}] Still watching... {i}/{stay}s")
            time.sleep(1)

    except WebDriverException as e:
        print(f"[Thread {thread_id}] WebDriver error: {e}")
    except Exception as e:
        print(f"[Thread {thread_id}] Error in browsing thread: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if driver:
            try:
                driver.quit()
                print(f"[Thread {thread_id}] Browser closed successfully.")
            except Exception as e:
                print(f"[Thread {thread_id}] Error closing browser: {e}")


# Example usage:
if __name__ == "__main__":
    # Test the function
    test_link = "https://t.co/9SiaUUmhtS"
    run_browser_with_proxy(test_link, thread_id=1, session_id="test_session_1", headless=False)