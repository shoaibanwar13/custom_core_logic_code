from base.browser import Browser
from base.basic_crawler import Crawler
class BulkUserInfoScrapingBorwser(Browser):
    def __init__(self):
          super().__init__()
          self.crawler=Crawler()

    def load_page_and_get_request(self, wait_timeout=50, max_retries=5, **kwargs):
        """
        Waits until a web page is fully loaded and has at least one of:
        <input>, <button>, or <form>. Ensures the page is ready for user interaction.
        """
        from selenium.common.exceptions import WebDriverException
        import time
        import traceback
        proxy_info = self.driver.capabilities.get("proxy")  # pass dict: {"ip": "...", "port": "..."}
        last_error_cause = None

        for attempt in range(max_retries):
            print(f"\n⏳ Waiting for full page load (Attempt {attempt + 1})")
            start_time = time.time()

            # Log start
            self.reporter.report_performance(**{
                'service': 'instagram',
                'end_point': 'page_load',
                'data_point': 'start',
                'page': self.driver.current_url,
                'type': 'page_loading_start',
                'task': kwargs.get('uuid'),
                'run_id': kwargs.get('run_id'),
                'critical': False,
                'timestamp': start_time,
                'max_attempts': attempt + 1,
            })
         
            while time.time() - start_time < wait_timeout:
                try:
                    page_state = self.driver.execute_script("return document.readyState;")
                    try:
                        web_profile_info=self.crawler.find_request(identifiers=['web_profile_info'],exclude_params=[],wait_time=3)
                    except Exception as e:
                        pass
                    if web_profile_info:
                        return web_profile_info
                    if page_state != 'complete':
                        print(f"   → Waiting: readyState = {page_state}")
                        time.sleep(5)
                        continue

                    has_required_elements = self.driver.execute_script("""
                        return (
                            document.getElementsByTagName('input').length > 0 ||
                            document.getElementsByTagName('button').length > 0 ||
                            document.getElementsByTagName('form').length > 0
                        );
                    """)
                    body_text = self.driver.execute_script("return document.body.innerText")

                    ERROR_CATEGORY_MAP = {
                        "ERR_PROXY_CONNECTION_FAILED": "proxy_issue",
                        "ERR_INTERNET_DISCONNECTED": "internet_issue",
                        "ERR_NAME_NOT_RESOLVED": "internet_issue",   # DNS failure
                        "ERR_CONNECTION_REFUSED": "platform_issue",
                        "ERR_TIMED_OUT": "internet_issue",
                        "ERR_EMPTY_RESPONSE":"proxy_issue"
                    }

                    # Scan body text for error signatures
                    for err, category in ERROR_CATEGORY_MAP.items():
                        if err in body_text:
                            last_error_cause = category
                            if last_error_cause == "proxy_issue":
                                self.reporter.report_performance(**{
                                    'service': 'instagram',
                                    'end_point': 'page_load',
                                    'data_point': 'proxy_failed',
                                    'type': 'proxy_issue',
                                    "cause": last_error_cause,
                                    "proxy":proxy_info,
                                    'page': self.driver.current_url,
                                    'task': kwargs.get('uuid'),
                                    'run_id': kwargs.get('run_id'),
                                    'critical': True,
                                    'timestamp': time.time(),
                                    'max_attempts': attempt + 1,
                                })
                            """ raise RuntimeError(
                                f"Chrome error page detected ({err}): {body_text[:120]}
                            )" """
                    if 'login' in self.driver.current_url:
                        self.reporter.report_performance(**{
                                    'service': 'instagram',
                                    'end_point': 'page_load',
                                    'data_point': 'proxy_failed',
                                    'type': 'login_page_opened',
                                    "cause": "login_page",
                                    "proxy":proxy_info,
                                    'page': self.driver.current_url,
                                    'task': kwargs.get('uuid'),
                                    'run_id': kwargs.get('run_id'),
                                    'critical': True,
                                    'timestamp': time.time(),
                                    'max_attempts': attempt + 1,
                                })
                        return False
                    if "this page isn't available" in self.driver.page_source:
                        self.reporter.report_performance(**{
                                    'service': 'instagram',
                                    'end_point': 'page_load',
                                    'data_point': 'proxy_failed',
                                    'type': 'page_not_available_for_user',
                                    "cause": "page_not_available_for_user",
                                    "proxy":proxy_info,
                                    'page': self.driver.current_url,
                                    'task': kwargs.get('uuid'),
                                    'run_id': kwargs.get('run_id'),
                                    'critical': True,
                                    'timestamp': time.time(),
                                    'max_attempts': attempt + 1,
                                })
                        
                        return False
                    if has_required_elements:
                        end_time = time.time()
                        latency = round(end_time - start_time, 2)
                        print(f"✅ Page fully loaded in {latency} seconds with interactive elements.")

                        self.reporter.report_performance(**{
                            'service': 'instagram',
                            'end_point': 'page_load',
                            'data_point': 'page_loaded',
                            'page': self.driver.current_url,
                            'type': 'page_loaded_successfully',
                            "proxy": proxy_info,
                            'task': kwargs.get('uuid'),
                            'run_id': kwargs.get('run_id'),
                            'critical': False,
                            'timestamp': time.time(),
                            'max_attempts': attempt + 1,
                            'page_load_time': latency,
                        })
                        return  # ✅ Only return if successful

                    print("⚠️ No <input>, <button>, or <form> found — page may not be ready.")
                    time.sleep(1)

                except WebDriverException as e:
                    print(f"[!] WebDriver error: {e}")
                    time.sleep(2)

            # If we reach here, page did not load in this attempt
            if attempt < max_retries - 1:
                print("🔁 Page may be stuck. Refreshing...")
                try:
                    self.reporter.report_performance(**{
                        'service': 'instagram',
                        'end_point': 'page_load',
                        'data_point': 'page_refresh',
                        'type': 'page_not_load',
                        "cause": last_error_cause,
                        "proxy":proxy_info,
                        'page': self.driver.current_url,
                        'task': kwargs.get('uuid'),
                        'run_id': kwargs.get('run_id'),
                        'critical': False,
                        'timestamp': time.time(),
                        'max_attempts': attempt + 1,
                    })
                    self.driver.refresh()
                    time.sleep(3)
                    self.reporter.report_performance(**{
                        'service': 'instagram',
                        'end_point': 'page_load',
                        'data_point': 'page_refresh',
                        'type': 'page_refresh_successfully',
                        'page': self.driver.current_url,
                        'task': kwargs.get('uuid'),
                        'run_id': kwargs.get('run_id'),
                        'critical': False,
                        'timestamp': time.time(),
                        'max_attempts': attempt + 1,
                    })
                except Exception as e:
                    self.reporter.report_performance(**{
                        'service': 'instagram',
                        'end_point': 'page_load',
                        'data_point': 'page_refresh',
                        'type': 'exception_page_refresh',
                        'page': self.driver.current_url,
                        'task': kwargs.get('uuid'),
                        'run_id': kwargs.get('run_id'),
                        'critical': True,
                        'timestamp': time.time(),
                        'max_attempts': attempt + 1,
                        'string': {
                            'name': type(e).__name__,
                            'args': str(e)
                        },
                        'traceback': traceback.format_exc()
                    })
                    print(f"[!] Refresh failed: {e}")
            else:
                end_time = time.time()
                latency = round(end_time - start_time, 2)
                print("❌ All retries exhausted. Giving up.")

                self.reporter.report_performance(**{
                    'service': 'instagram',
                    'end_point': 'page_load',
                    'data_point': 'end',
                    'type': 'page_failed_to_load_after_retries',
                    "cause": last_error_cause,
                    'page': self.driver.current_url,
                    'task': kwargs.get('uuid'),
                    'run_id': kwargs.get('run_id'),
                    'critical': True,
                    'timestamp': end_time,
                    'max_attempts': attempt + 1,
                    'latency': latency
                })

        return False

        
    def visit(self, url,**kwargs):
            """Visit URL and wait until page is fully loaded"""
            print(f"\n🌐 Visiting: {url}")
            if 'http' in url or 'https' in url:
                pass
            else:
                url='https://'+url
            self.driver.get(url)
            wait_timeout = kwargs.pop("wait_timeout", 50)
            max_retries = kwargs.pop("max_retries", 5)
            return self.load_page_and_get_request(wait_timeout=wait_timeout, max_retries=max_retries, **kwargs)
            

        

