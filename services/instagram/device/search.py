from base.device import Device
from base.storage_sense import Saver
from uiautomator2 import Direction
from services.instagram.device.locator import Locator
from services.reports_manager.manager import Manager
from uiautomator2 import Direction
from services.instagram.run_bot import Instagram
from crawl.models import Interaction
from services.instagram.device.xpaths import Xpaths
import time
import random
from django.utils import timezone
class Search(Instagram):
    
    def __init__(self):
        super().__init__()
        self.current_page=None
       
        self.locator=Locator()
        self.xpaths=Xpaths()
        from services.reports_manager.manager import Manager
        self.reporter=Manager()
      
    def report(self,type,data_point,screenshot=False):
        report={'service':'instagram','end_point':'run_bot','data_point':data_point,
                                                    'type':type,'task':self.task['uuid']
                                                    }
        if screenshot:
            imagebin=self.device.screenshot(format='raw')
            pth=self.storage_sense.save_screenshot(imagebin)  
            report.update({'screenshot':pth})
             
        self.reporter.report_performance(**report)   
        return pth
    def ensure_page_is_search_page(self,query):
      
        self.locator.identify_current_page()
        if self.locator.page=='search_results_page':
            
            
            self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'ensure_page_is_search_page',
                                    'type':'current_page_is_search_results_page','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })
            


            elem,_info=self.locator.locate(**{'touch_point':'get_search_text'})
            
            if elem.info:
                self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'ensure_page_is_search_page',
                                    'type':'found_enter_search_text_field','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })
                
                text=elem.info['text']
       
                if text==query:
                    self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'ensure_page_is_search_page',
                                    'type':'search_text_field_already_filled_with_input','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })
                    return 'search_results_page'

        
        else:
            elem,_info=self.locator.locate(**{'touch_point':'get_search_button'})
            if elem:
                
                elem.click()
                self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'ensure_page_is_search_page',
                                    'type':'clicked_search_button','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })

    def make_search(self,**kwargs):
       
       
        query=kwargs.get('query')
        #self.ensure_page_is_search_page(query)
       
        
       
        
        if self.locator.locate_by_xpath(self.xpaths.Navigation().click_search_button(),click=True,retries=3):
            self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'make_search',
                                                'type':'clicked_search_button','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                                })
        else:
            self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'make_search',
                                                'type':'search_button_not_found','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                                })
            
        
        if self.locator.locate_by_xpath(xpath=self.xpaths.Search().enter_search_query(),click=True):
            self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'make_search',
                                    'type':'clicked_searched_query_box','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })
            self.device.clear_text()
            self.device.send_keys(query)
            self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'make_search',
                                    'type':'entered_input_in_search_query_box','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })
            time.sleep(0.089)
            self.device.press('enter')
            self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'make_search',
                                    'type':'pressed_enter','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })
            self.current_page='search_results'
        else:
       
            
            self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'make_search',
                                    'type':'search_query_box_not_found','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })
        self.current_page='search_page'
        return self
    def find_user_from_search_results(self,**kwargs):
        if not self.locator.locate_by_xpath(xpath=self.xpaths.Navigation().click_search_button(),retries=10):
            self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'find_user_from_search_results',
                                                'type':'navigation_not_found','task':self.task['uuid']
                                                })
            
            if self.locator.locate_by_xpath(self.xpaths.Posts().get_share_post_button(),click=True,retries=5):
                self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'find_user_from_search_results',
                                                'type':'share_post_page_found','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                                })
                self.device.press('back')
                self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'find_user_from_search_results',
                                                'type':'went_back','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                                })
            elif self.locator.locate_by_xpath(self.xpaths.Posts().click_your_story_button(),click=True,retries=5):
                self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'find_user_from_search_results',
                                                'type':'found_click_your_story_button','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                                })
                self.device.press('back')
                self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'find_user_from_search_results',
                                                'type':'went_back','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url) 
                                                })
                if self.locator.locate_by_xpath(self.xpaths.Posts().click_discard_photo(),click=True,retries=5):
                    self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'find_user_from_search_results',
                                                'type':'found_click_discard_photo','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url) 
                                                })
                    self.device.press('back')
                    self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'find_user_from_search_results',
                                                'type':'went_back','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)     
                                                })
                self.device.press('back')
                self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'find_user_from_search_results',
                                                'type':'went_back','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                                })
        query=kwargs.get('query')
    
        if not self.locator.locate_by_xpath(self.xpaths.SearchResults().get_accounts_section(),retries=5):
            self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'find_user_from_search_results',
                                                'type':'current_page_is_not_accounts_section','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                                })
            self.make_search(**kwargs)
            return self.find_user_from_search_results(**kwargs)
        else:
            elem=self.locator.locate_by_xpath(self.xpaths.SearchResults().get_search_text())
            self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'find_user_from_search_results',
                                    'type':'found_search_text_box','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })
            if elem.text==query:
                self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'find_user_from_search_results',
                                    'type':'search_box_already_filled_with_query','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })
                pass
            else:
                self.make_search(**kwargs)
                return self.find_user_from_search_results(**kwargs)  
            if self.locator.locate_by_xpath(self.xpaths.SearchResults().get_accounts_section(),retries=5,click=True):    
                self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'find_user_from_search_results',
                                    'type':'identified_and_clicked_accounts_section_from_search_results_page','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })    
                time.sleep(2)
                for i in range(0,2):
                    results=self.locator.locate_by_xpath(self.xpaths.SearchResults().accounts_section_results__username(),retries=10,elements=True)
                    if results:
                        self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'find_user_from_search_results',
                                    'type':'acquired_results_from_accounts_section','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    }) 
                        for res in results:
                            info=res.info
                            username=info.get('text')
                            print(username)
                            if username==query:
                                self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'find_user_from_search_results',
                                    'type':'target_user_found_in_results','target_user':username,'task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })  
                                res.click()
                                self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'find_user_from_search_results',
                                    'type':'clicked_target_user_from_search_results','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    }) 
                            
                            return True
                    return False
                #self.device.swipe_ext(Direction.FORWARD)

                
          
        return self

class Profile:
    def __init__(self):
        self.current_page=None
     
        self.xpaths=Xpaths()
        self.profile_page=self.xpaths.ProfilePage()
        self.locator=Locator()
        from services.reports_manager.manager import Manager
        self.reporter=Manager()
      
    def report(self,type,data_point,screenshot=False):
        report={'service':'instagram','end_point':'run_bot','data_point':data_point,
                                                    'type':type,'task':self.task['uuid']
                                                    }
        if screenshot:
            imagebin=self.device.screenshot(format='raw')
            pth=self.storage_sense.save_screenshot(imagebin)  
            report.update({'screenshot':pth})
             
        self.reporter.report_performance(**report)   
        return pth
    def ensure_page_is_profile_page(self):
        
        
        
       
        gfo=self.locator.locate_by_xpath(self.profile_page.get_followers(),retries=2)
        gfl=self.locator.locate_by_xpath(self.profile_page.get_following(),retries=2)
        gusr=self.locator.locate_by_xpath(self.profile_page.get_username(),retries=2)
        if gfo or gusr or gfl:
            self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'ensure_page_is_profile_page',
                                    'type':'current_page_is_profile_page','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    }) 
            return True
        else:
            self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'ensure_page_is_profile_page',
                                    'type':'current_page_is_not_profile_page','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    }) 
            
            
            return False
    def interact_with_profile(self,**kwargs):
        
        interactions=[]
        self.ensure_page_is_profile_page()
        for interaction in kwargs.get('interactions'):
            interactions.append(interaction)

       
        
        interaction_count=0
        if 'follow' in interactions:
           
            
            elem=self.locator.locate_by_xpath(self.profile_page.follow_button(),retries=2)
            if elem:
                self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                                            'type':'identified_follow_button','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
    
                
                if 'Following' in elem.info.get('contentDescription')   or 'Requested' in elem.info.get('contentDescription') or 'Message' in elem.info.get('contentDescription'):
                    
                    self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                                                    'type':'already_following_user','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid'] })
                    print('Already Following user')
                else:
                    
                    
                    elem.click()
                    
                    if self.locator.locate_by_xpath(self.xpaths.ProfilePage().get_review_this_account_before_following_text(),retries=4):
                        self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                                            'type':'identified_review_this_account_before_following_text','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)})
                        if self.locator.locate_by_xpath(self.xpaths.ProfilePage().click_follow_button_from_review_account(),retries=4,click=True):
                            self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                                            'type':'clicked_follow_button_from_review_account','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)})
                            time.sleep(1)
                        else:
                            self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                                            'type':'failed_to_click_follow_button_from_review_account','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)})
                            return False
                    self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                                            'type':'clicked_follow_button','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)})
                    self.device.screen_off()
                    self.device.screen_on()
                    time.sleep(1)
                    self.device.screen_on()
                    self.device.unlock()
                    
                    
                    
                    interaction_count+=1

                    i={'from_username':self.task['profile'],'to_username':self.target_profile,'activity':'follow','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'object_type':'interactions','service':'instagram','details':{},'task_uuid':self.task['uuid'],'timestamp':timezone.now()}
                    self.storage_sense.create_task_outputs(self.task_uuid,data=i,block_name='interactions')
                   
                    time.sleep(2)

                    
            else:     
                self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                                            'type':'not_found_follow_button','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
        if 'see_story' in interactions:
                if self.locator.locate_by_xpath(self.xpaths.ProfilePage().has_unseen_story(),retries=5):
                    self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                        'type':'target_user_has_unseen_story','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})

                if self.locator.locate_by_xpath(self.xpaths.ProfilePage().has_unseen_story(),retries=5,click=True):
                    time.sleep(2)
                    self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                            'type':'clicked_user_story','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                    i={'from_username':self.task['profile'],'to_username':self.target_profile,'activity':'watch_story','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'object_type':'interactions','service':'instagram','details':{},'task_uuid':self.task['uuid'],'timestamp':timezone.now()}
                    self.storage_sense.create_task_outputs(self.task_uuid,data=[i],block_name='interactions')
                    if not self.locator.locate_by_xpath(self.xpaths.ProfilePage().get_username(),retries=5):
                        self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                            'type':'current_page_is_story_page','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})

                        if self.locator.locate_by_xpath(self.xpaths.StoryPage().like_story(),retries=5,click=True):
                            self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                                'type':'liked_target_users_story','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                            time.sleep(1)
                            i={'from_username':self.task['profile'],'to_username':self.target_profile,'activity':'like_story','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'object_type':'interactions','service':'instagram','details':{},'task_uuid':self.task['uuid'],'timestamp':timezone.now()}
                            self.storage_sense.create_task_outputs(self.task_uuid,data=[i],block_name='interactions')
                            
                        time.sleep(2)   
                        self.device.press('back') 
                        self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                            'type':'went_back','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                    else:
                        self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                                'type':'story_xpath_not_found','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})

                
                else:
                    if self.locator.locate_by_xpath(self.xpaths.ProfilePage().alternative_story_seen(),retries=5,click=True):
                        time.sleep(2)
                        self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                                'type':'clicked_user_story','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                        i={'from_username':self.task['profile'],'to_username':self.target_profile,'activity':'watch_story','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'object_type':'interactions','service':'instagram','details':{},'task_uuid':self.task['uuid'],'timestamp':timezone.now()}
                        self.storage_sense.create_task_outputs(self.task_uuid,data=[i],block_name='interactions')
                        if not self.locator.locate_by_xpath(self.xpaths.ProfilePage().get_username(),retries=5):
                            self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                                'type':'current_page_is_story_page','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})

                            if self.locator.locate_by_xpath(self.xpaths.StoryPage().like_story(),retries=5,click=True):
                                self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                                    'type':'liked_target_users_story','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                                time.sleep(1)
                                i={'from_username':self.task['profile'],'to_username':self.target_profile,'activity':'like_story','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'object_type':'interactions','service':'instagram','details':{},'task_uuid':self.task['uuid'],'timestamp':timezone.now()}
                                self.storage_sense.create_task_outputs(self.task_uuid,data=[i],block_name='interactions')
                                
                            time.sleep(2)   
                            self.device.press('back') 
                            self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                                'type':'went_back','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                        else:
                            self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                                    'type':'story_xpath_not_found','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                    else:
                       time.sleep(2)   
                    #    self.device.press('back')
                       self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                                'type':'story_xpath_not_found','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})

        if 'watch_highlights' in interactions:
            highlights= self.locator.locate_by_xpath(self.xpaths.ProfilePage().get_highlights(),elements=True,retries=5)
            if highlights: 
                self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                    'type':'found_highlights','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                for highlight in highlights:
                    highlight.click()
                    time.sleep(random.randint(1,5))
                    self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                        'type':'clicked_highlight','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                    i={'from_username':self.task['profile'],'to_username':self.target_profile,'activity':'watch_highlight','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'object_type':'interactions','service':'instagram','details':{},'task_uuid':self.task['uuid'],'timestamp':timezone.now()}
                    self.storage_sense.create_task_outputs(self.task_uuid,data=[i],block_name='interactions')
                    if not self.locator.locate_by_xpath(self.xpaths.ProfilePage().get_username(),retries=5):
                        self.device.press('back') 
                        self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                            'type':'went_back','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                    interaction_count+=1 
                    
        
            else:
                self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                    'type':'highlights_not_found','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})

        if 'dm' in interactions:
            messages=kwargs.get('messages')
            reachout_message = messages[0].get('reachout_message', None)
            if len(reachout_message)>0:
                message=random.choice(reachout_message) 
                kwargs.update({'message':reachout_message})       
                if self.send_dm(**kwargs):
                    interaction_count+=1
                    i={'from_username':self.task['profile'],'to_username':self.target_profile,'activity':'dm','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'object_type':'interactions','service':'instagram','details':{'message_content':message},'task_uuid':self.task['uuid'],'timestamp':timezone.now()}

                    self.storage_sense.create_task_outputs(self.task_uuid,data=[i],block_name='interactions')
                    self.device.press('back')
                    self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                                            'type':'not_found_follow_button','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                    if not self.locator.locate_by_xpath(self.xpaths.ProfilePage().get_username(),retries=5):
                        self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                                            'type':'current_page_is_not_profile_page','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                        self.device.press('back')
                        self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                                            'type':'went_back','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                    self.locator.page=None
                    self.locator.sub_page=None
        

        if 'open_latest_post' in interactions or 'like_latest_post' in interactions:   
                 
            elems=self.locator.locate_by_xpath(self.xpaths.ProfilePage().get_first_post_of_user(),elements=True,retries=3)
            if elems:
                self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                    'type':'found_user_posts','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                elems[0].click()
                time.sleep(random.randint(1,3))
                self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                    'type':'clicked_latest_post','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                i={'from_username':self.task['profile'],'to_username':self.target_profile,'activity':'open_post','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'object_type':'interactions','service':'instagram','details':{},'task_uuid':self.task['uuid'],'timestamp':timezone.now()}
                self.storage_sense.create_task_outputs(self.task_uuid,data=[i],block_name='interactions')
                if 'like_latest_post' in interactions:
                    self.locator.locate_by_xpath(self.xpaths.Posts().get_like_button(),elements=False,click=True,retries=3)
                    self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                        'type':'liked_latest_post','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                    self.device.screen_off()    
                    i={'from_username':self.task['profile'],'to_username':self.target_profile,'activity':'like_post','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'object_type':'interactions','service':'instagram','details':{},'task_uuid':self.task['uuid'],'timestamp':timezone.now()}
                    self.storage_sense.create_task_outputs(self.task_uuid,data=[i],block_name='interactions')
                    self.device.screen_on()  

            else:
                self.device.swipe_ext(Direction.FORWARD)
                self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                    'type':'swiped_to_see_user_posts','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                
                if self.locator.locate_by_xpath(self.xpaths.ProfilePage().get_first_post_of_user(),click=True):
                    self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                        'type':'clicked_latest_post','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                    i={'from_username':self.task['profile'],'to_username':self.target_profile,'activity':'open_post','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'object_type':'interactions','service':'instagram','details':{},'task_uuid':self.task['uuid'],'timestamp':timezone.now()}
                    self.storage_sense.create_task_outputs(self.task_uuid,data=[i],block_name='interactions')       
                    pass
                else:
                    return
            self.device.swipe_ext(Direction.BACKWARD)
            self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                'type':'performed_backward_swipe','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})   
        if 'go_through_posts' in interactions:
            for i in range(0,3):
                
                self.device.swipe_ext(Direction.FORWARD)
                self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_profile',
                    'type':'swiped_to_next_post','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                time.sleep(2)
                i={'from_username':self.task['profile'],'to_username':self.target_profile,'activity':'swipe_post_from_profile','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'object_type':'interactions','service':'instagram','details':{},'task_uuid':self.task['uuid'],'timestamp':timezone.now()}
                self.storage_sense.create_task_outputs(self.task_uuid,data=[i],block_name='interactions')
       
        return interaction_count        
    def send_dm(self,step=0,bypass_step=False,**kwargs):
        elem=self.locator.locate_by_xpath(self.xpaths.ProfilePage().get_username(),retries=4)
        self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'send_dm',
                                    'type':'ensured_page_is_profile_page','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })
        if elem and elem.text==self.target_profile:
            self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'send_dm',
                                    'type':'current_page_is_target_user_profile_page','target_profile':self.target_profile,'task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })
            pass
        else:
            self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'send_dm',
                                    'type':'current_page_is_not_target_user_profile_page','target_profile':self.target_profile,'task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })
            return False
        if self.locator.locate_by_xpath(self.xpaths.ProfilePage().send_message_to_user_button(),click=True,retries=5): 
            self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'send_dm',
                                    'type':'clicked_send_message_button','target_profile':self.target_profile,'task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })          
        
            if self.locator.locate_by_xpath(self.xpaths.Messenger().get_messages_requests_are_changing_text(),retries=3):
                self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'send_dm',
                                    'type':'identified_messages_requests_are_changing_popup','target_profile':self.target_profile,'task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })
                if self.locator.locate_by_xpath(self.xpaths.Messenger().click_ok_button_on_message_request_change_box(),retries=5,click=True):
                    self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'send_dm',
                                    'type':'clicked_ok_on_message_requests_are_changing_popup','target_profile':self.target_profile,'task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })
                    pass
                else:
                    self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'send_dm',
                                    'type':'failed_to_click_ok_on_message_requests_are_changing_popup','target_profile':self.target_profile,'task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })  
                    return False
            if self.locator.locate_by_xpath(self.xpaths.Messenger().check_cant_message_text(),retries=3):
                self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'send_dm',
                                    'type':'cant_message_target_user','target_profile':self.target_profile,'task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })
                return False
            if self.locator.locate_by_xpath(self.xpaths.Messenger().enter_message(),retries=5,click=True):
                    self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'send_dm',
                                    'type':'clicked_message_text_box','target_profile':self.target_profile,'task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })
                    self.device.send_keys(kwargs.get('message'))
                    if self.locator.locate_by_xpath(self.xpaths.Messenger().send_dm(),retries=6,click=True):
                
                        self.device.screen_off()
                        self.device.screen_on()
                        time.sleep(1)
                        self.device.screen_on()
                        time.sleep(2)
                        self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'send_dm',
                                    'type':'sent_dm_to_target_user','target_profile':self.target_profile,'task':    self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })
                        i={'from_username':self.task['profile'],'to_username':self.target_profile,'activity':'dm','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'object_type':'interactions','service':'instagram','details':{'message_content':kwargs.get('message')}}
                        self.storage_sense.create_task_outputs(self.task_uuid,data=[i],block_name='interactions')
                        
                        return True
                        
                        
            else:
                self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'send_dm',
                                    'type':'failed_to_identify_page','target_profile':self.target_profile,'task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })
                return False
                

class Post:
    def __init__(self):
        self.current_page=None
        self.xpaths=Xpaths()
        self.locator=Locator()
        from services.reports_manager.manager import Manager
        self.reporter=Manager()
      
    
    def ensure_page_is_posts_page(self):
      
        self.locator.identify_current_page()
        if self.locator.page=='posts_page':
            self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'ensure_page_is_posts_page',
                                    'type':'current_page_is_posts_page','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })
            return True
        else:
            self.reporter.report_performance(**{'service':'instagram','end_point':'run_bot','data_point':'ensure_page_is_posts_page',
                                    'type':'current_page_is_not_posts_page','task':self.task['uuid'],'screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url)
                                    })  
            return False

    def interact_with_post(self,**kwargs):
        """         if not self.ensure_page_is_posts_page():
            return False """
        interactions=[]
        for interaction in kwargs.get('interactions'):
            interactions.append(interaction)
       
       
        if 'share_as_story' in interactions:
            self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_post',
                'type':'sharing_latest_post_as_story','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})    
            if self.locator.locate_by_xpath(self.xpaths.Posts().get_like_button(),click=True,retries=5):
                self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_post',
                    'type':'clicked_post_options_button','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                time.sleep(2)
                if self.locator.locate_by_xpath(self.xpaths.Posts().get_share_post_button(),click=True,retries=5):#_(**{'touch_point':'get_share_post_button'})
                    self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_post',
                        'type':'clicked_share_post_button','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                    time.sleep(2)
                    elem=self.locator.locate_by_xpath(self.xpaths.SharePostPage().click_share_button())
                    if not elem:
                        self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_post',
                            'type':'failed_to_identify_share_button','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                        return False
                    self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_post',
                        'type':'identified_share_button','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                
                    bounds=elem.info.get('bounds')            
                    x1,x2,y1,y2=bounds.get('left'),bounds.get('right'),bounds.get('top'),bounds.get('bottom')
                    for i in range(0,3):
                        self.device.swipe_ext(Direction.HORIZ_FORWARD,box=(x1,y1,1000,y2))
                        self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_post',
                            'type':'swiped_to_find_add_post_to_story_button','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                        time.sleep(1)
                        try:
                            
                            self.device(text="Add to story").click()
                            self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_post',
                                'type':'clicked_add_to_story_button','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']}) 
                        except Exception as e:
                            self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_post',
                                'type':'failed_to_click_add_to_story_button','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                            clicked=False
                        else:
                            self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_post',
                                'type':'clicked_add_to_story_button','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                            clicked=True
                            break
                    if clicked:

                        loading=True
                        time_start=time.time()
                        self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_post',
                            'type':'waiting_for_story_editor_to_load','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})        
                        while loading:

                            if self.locator.locate_by_xpath(self.xpaths.Posts().check_story_loading_status(),retries=4):
                                self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_post',
                                    'type':'story_editor_loaded','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                                pass
                            else:
                                self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_post',
                                    'type':'story_editor_not_loaded_yet','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                                loading=False
                            if time.time()-time_start>180:
                                self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_post',
                                    'type':'story_editor_loading_timed_out','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                                print('time xceeded')
                                loading=False
                            
                            print('still loading')
                            print(time.time()-time_start)
                        if self.locator.locate_by_xpath(self.xpaths.Posts().click_your_story_button(),click=True,retries=4):
                            self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_post',
                                'type':'clicked_your_story_button_to_share_post','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                            time.sleep(2)
                            self.device.press("back")
                            self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_post',
                                'type':'exited_story_editor','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})
                            time.sleep(2)
                            self.locator.locate_by_xpath(self.xpaths.HomePage().click_home_button(),click=True)
                            self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_post',
                                'type':'navigated_to_home_page','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})  
                            time.sleep(2)
                            self.device(text="Your story").click()
                            self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_post',
                                'type':'opened_own_story','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})            
                            time.sleep(2)

                            i={'from_username':self.task['profile'],'to_username':self.target_profile,'activity':'share_post_as_story','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'object_type':'interactions','service':'instagram','details':{},'task_uuid':self.task['uuid'],'timestamp':timezone.now()}
                            self.storage_sense.create_task_outputs(self.task_uuid,data=[i],block_name='interactions')

            else:
                self.reporter.report_performance(**{'service':'instagram','end_point':'Profile','data_point':'interact_with_post',
                'type':'sharing_latest_post_as_story_failed','screenshot':self.storage_sense.save_screenshot(self.device,to_storage_house=True,storage_house_url=self.storage_house_url),'task':self.task['uuid']})    
class CheckNotifications:
    def __init__(self):
            self.current_page=None
            self.xpaths=Xpaths()
            self.locator=Locator()
            from services.reports_manager.manager import Manager
            self.reporter=Manager()
    def check_inbox_notifications(self, **kwargs):
        import time, re, uuid
        from django.utils import timezone

        print("\n=== DEBUG: check_inbox_notifications START ===")

        self.device.press("back")
        time.sleep(5)

        # Open notifications (click). If not found, return empty
        if not self.locator.locate_by_xpath(self.xpaths.HomePage().new_notification_btn(), click=True):
            print("DEBUG: No notification button found!")
            return []

        time.sleep(6)
        notifications = []
        seen_keys = set()
        max_scroll, scroll_count = 20, 0
        stop_at_yesterday = False
        found_today_section = False

        ignore_exact = {
            "Today", "You're all caught up", "Following",
            "See new activity for letslovecamarena"
        }

        # ✅ Extract ONLY the primary username (first one in text)
        def extract_primary_username(txt):
            """Extract only the FIRST username from notification text"""
            # Match username at the start of the text
            match = re.match(r'^([A-Za-z0-9._]{3,30})', txt)
            if match:
                username = match.group(1)
                # Enhanced blacklist for common false positives
                blacklist = {
                    "today", "yesterday", "days", "day", "hours", "hour",
                    "minutes", "minute", "ago", "last", "see", "new",
                    "follow", "you", "your", "reply", "notifications",
                    "show", "more", "earlier", "activity"
                }
                if username.lower() not in blacklist:
                    return [username]
            return []

        # ✅ Check if notification is within 2 hours
        def is_within_time_limit(txt):
            """Check if notification is ≤2h old, reject 1d, 2d, etc."""
            # Reject if contains days notation
            if re.search(r'\b\d+\s*d\b', txt, flags=re.I):
                return False
            
            # Check hours - must be ≤2h
            match = re.search(r'(\d+)\s*h', txt)
            if match:
                hours = int(match.group(1))
                return hours <= 2
            
            # If no time found, might be "just now" or similar - accept
            return True

        # ✅ Classify activity type
        def classify_activity(note: str):
            note_lower = note.lower()
            if "started following you" in note_lower:
                return "follow"
            elif "liked" in note_lower:
                return "like"
            elif "commented" in note_lower:
                return "comment"
            elif "sent you a message" in note_lower or "messaged you" in note_lower:
                return "message"
            elif "mentioned you" in note_lower:
                return "mention"
            elif "tagged you" in note_lower:
                return "tag"
            elif "shared" in note_lower:
                return "share"
            elif "added a photo" in note_lower or "story" in note_lower:
                return "story"
            return None

        # ==== MAIN SCROLL LOOP ====
        while scroll_count < max_scroll and not stop_at_yesterday:
            print(f"\n--- SCROLL ROUND {scroll_count} ---")
            time.sleep(1)

            # Expand "Show more"
            while self.locator.locate_by_xpath(self.xpaths.HomePage().show_more(), click=True):
                print("DEBUG: Clicked 'Show more'")
                time.sleep(1)

            items = self.locator.locate_by_xpath(self.xpaths.HomePage().all_notification_text(), elements=True) or []
            print(f"DEBUG: Found {len(items)} items")

            for item in items:
                try:
                    txt = (item.text or "").strip()
                    if not txt:
                        continue

                    # Track "Today" section
                    if txt == "Today":
                        found_today_section = True
                        print("DEBUG: Found 'Today' section")
                        continue

                    # Ignore known non-notification texts
                    if txt in ignore_exact or txt.replace(":", "").isdigit():
                        continue

                    # Check for older section headers
                    if txt in ["Yesterday", "Last 7 days", "Last 30 days", "Earlier"]:
                        print(f"DEBUG: Found section header '{txt}' - will stop after this batch")
                        stop_at_yesterday = True
                        continue

                    # ✅ CRITICAL: Time restriction (≤2h only, reject days)
                    if not is_within_time_limit(txt):
                        print(f"SKIP: Time limit exceeded (>2h or has days): {txt}")
                        continue

                    # Extract username
                    from_users = extract_primary_username(txt)
                    if not from_users:
                        print(f"SKIP: No valid username found in: {txt}")
                        continue

                    # Classify activity
                    activity = classify_activity(txt)
                    if activity is None:
                        print(f"SKIP: No recognizable activity in: {txt}")
                        continue

                    normalized_title = re.sub(r'\s+', ' ', txt).strip().lower()

                    # ✅ Only one username now, so only one entry per notification
                    from_user = from_users[0]
                    key = (from_user.lower(), activity, normalized_title)
                    
                    if key in seen_keys:
                        print(f"DEBUG: Duplicate skipped: {key}")
                        continue

                    notifications.append((from_user, activity, normalized_title, txt))
                    seen_keys.add(key)
                    print(f"ADDED: {from_user} | {activity} | {txt[:50]}...")

                except Exception as e:
                    print(f"ERROR processing item: {e}")

            if stop_at_yesterday:
                break

            if self.device(scrollable=True).exists:
                print("DEBUG: Scrolling down...")
                self.device(scrollable=True).scroll.vert.forward(steps=80)
                time.sleep(2.5)
                scroll_count += 1
            else:
                break

        # ==== Only build interactions if Today section exists ====
        if not found_today_section or not notifications:
            print("DEBUG: No 'Today' notifications found. No interactions will be created.")
            return []

        # ==== Build interactions ====
        interactions = []
        for from_user, activity, normalized_title, raw_txt in notifications:
            i = {
                'uuid': str(uuid.uuid4()),
                'from_username': from_user,
                'to_username': self.task.get('profile'),
                'activity': activity,
                'object_type': 'interactions',
                'screenshot': self.storage_sense.save_screenshot(
                    self.device, to_storage_house=True, storage_house_url=self.storage_house_url
                ),
                'service': 'instagram',
                'details': {
                    'title': raw_txt,
                    'normalized_title': normalized_title
                },
                'task_uuid': self.task.get('uuid'),
                'timestamp': timezone.now()
            }
            interactions.append(i)
            print(f"INTERACTION BUILT: {from_user} - {activity}")

        # Save results
        self.storage_sense.create_task_outputs(
            id=kwargs.get('uuid'),
            data=interactions,
            block_name='interactions'
        )
        print(f"DEBUG: Stored {len(interactions)} interactions")

        print("\n=== FINAL 'Today' NOTIFICATIONS (≤2h) ===")
        for f, a, n, r in notifications:
            print(f" • {f} | {a} | {r}")

        return [r for (_f, _a, _n, r) in notifications]




class ViewMessagesActivity():
    def __init__(self):
            self.current_page=None
            self.xpaths=Xpaths()
            self.locator=Locator()
            from services.reports_manager.manager import Manager
            self.reporter=Manager()
    
     
    def view_messages_activity(self, **kwargs):
        import time
        import re
        import hashlib
        from django.utils import timezone
        add_data=kwargs.get('add_data', {})

        interaction_count = 0
        print("\n=== DEBUG: view_messages_activity START ===")

        self.device.press("back")
        time.sleep(6)

        # Open inbox
        if not self.locator.locate_by_xpath(
            self.xpaths.HomePage().click_inbox_button(), click=True, retries=5
        ):
            print("DEBUG: Inbox button not found")
            return interaction_count

        time.sleep(5)

        if not self.locator.locate_by_xpath(
            self.xpaths.Messenger().get_messenger_page_identifier(), retries=5
        ):
            print("DEBUG: Not in Messenger page")
            return interaction_count

        seen_users = set()
        max_scroll, scroll_count = add_data.get("max_scroll", 2), 0
        conversation_limit = add_data.get("conversation_limit", 200)

        stale_scrolls = add_data.get("stale_scrolls", 0)
        max_stale_scrolls = add_data.get("max_stale_scrolls", 3)

        # ✅ Load existing interactions to avoid duplicates
        existing_interactions = set()
        try:
            stored_data = self.storage_sense.get_task_outputs(
                id=self.task["uuid"],
                block_name="interactions"
            )
            if stored_data:
                for record in stored_data:
                    # Create hash from conversation pair + messages
                    if isinstance(record, dict) and record.get("activity") == "message_seen":
                        from_user = record.get("from_username", "")
                        to_user = record.get("to_username", "")
                        messages = record.get("details", [])
                        
                        for msg in messages:
                            # Create unique key: from_user + to_user + message_text + timestamp
                            msg_key = f"{from_user}:{to_user}:{msg.get('text', '')}:{msg.get('timestamp', '')}"
                            msg_hash = hashlib.md5(msg_key.encode()).hexdigest()
                            existing_interactions.add(msg_hash)
            
            print(f"DEBUG: Loaded {len(existing_interactions)} existing message hashes")
        except Exception as e:
            print(f"DEBUG: Could not load existing interactions: {e}")

        timestamp_patterns = [
            r"^(Today|Yesterday) \d{1,2}:\d{2} [APM]{2}$",
            r"^(Mon|Tue|Wed|Thu|Fri|Sat|Sun) \d{1,2}:\d{2} [APM]{2}$",
            r"^(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d{1,2}, \d{1,2}:\d{2} [APM]{2}$"
        ]

        skip_patterns = [
            "Someone in the chat",
            "Tap and hold",
            "You turned off",
            "New messages will disappear",
            "Change",
            "Turn on",
            "followers ·",
            " posts",
            "You both follow",
            "View Profile",
        ]

        def is_timestamp(text):
            for pat in timestamp_patterns:
                if re.match(pat, text.strip(), re.IGNORECASE):
                    return True
            return False

        def is_system_message(text):
            t = text.lower()
            for pat in skip_patterns:
                if pat.lower() in t:
                    return True
            if re.search(r"\d+[kKmM]?\s+(followers|posts)", text):
                return True
            if text.startswith("@"):
                return True
            return False

        def get_message_direction(bounds):
            screen_width = self.device.info.get("displayWidth", 1080)
            mid_x = (bounds["left"] + bounds["right"]) // 2
            return "incoming" if mid_x < screen_width // 2 else "outgoing"

        def create_message_hash(from_user, to_user, text, timestamp):
            """Create unique hash for message deduplication"""
            msg_key = f"{from_user}:{to_user}:{text}:{timestamp}"
            return hashlib.md5(msg_key.encode()).hexdigest()

        # === Process inbox ===
        while scroll_count < max_scroll and len(seen_users) < conversation_limit:
            prev_seen_count = len(seen_users)

            conversations = self.locator.locate_by_xpath(
                self.xpaths.Messenger().get_all_conversations(), elements=True, retries=5
            ) or []

            if not conversations:
                print("DEBUG: No conversations found in current view")
                break

            print(f"DEBUG: Found {len(conversations)} conversations on screen")

            for idx, conv in enumerate(conversations):
                if len(seen_users) >= conversation_limit:
                    print("DEBUG: Reached conversation limit")
                    break

                username = None
                try:
                    tv = conv.child(className="android.widget.TextView", instance=0)
                    if tv.exists:
                        username = (tv.get_text() or "").strip()
                except:
                    pass

                if not username:
                    username = f"user_{idx}"

                if username in seen_users:
                    continue  # already processed

                try:
                    bounds = conv.info.get("bounds")
                    if bounds:
                        x = (bounds["left"] + bounds["right"]) // 2
                        y = (bounds["top"] + bounds["bottom"]) // 2
                        self.device.click(x, y)
                    else:
                        conv.click()

                    print(f"DEBUG: Opening conversation with {username}")
                    time.sleep(3)

                    if not self.locator.locate_by_xpath(
                        self.xpaths.Messenger().get_individual_conversation_page_identifier(),
                        retries=5,
                    ):
                        print(f"DEBUG: Could not open conversation for {username}")
                        self.device.press("back")
                        time.sleep(2)
                        continue

                    # Update header if available
                    header = self.device(resourceId="com.instagram.android:id/header_title")
                    if header.exists:
                        header_name = header.get_text().strip()
                        if header_name:
                            print(f"DEBUG: Updated username from '{username}' to '{header_name}'")
                            username = header_name

                    # === Collect only visible messages ===
                    messages_data = []
                    seen_message_ids = set()
                    new_messages_count = 0  # Track only NEW messages

                    all_text_views = self.device(className="android.widget.TextView")

                    outgoing_seen_flag = False
                    seen_state_elements = self.device(resourceId="com.instagram.android:id/seen_state_text")
                    if seen_state_elements.exists and len(seen_state_elements) > 0:
                        outgoing_seen_flag = True
                        print(f"DEBUG: Seen state found for conversation with {username}")

                    message_elements = []

                    # Text messages
                    text_elements = self.device(resourceId="com.instagram.android:id/direct_text_message_text_view")
                    for i in range(len(text_elements)):
                        elem = text_elements[i]
                        if elem.exists:
                            bounds = elem.info.get("bounds")
                            y_pos = bounds.get("top", 0) if bounds else 0
                            message_elements.append({
                                "element": elem,
                                "type": "text",
                                "y_pos": y_pos,
                                "bounds": bounds
                            })

                    # Voice messages
                    voice_elements = self.device(resourceId="com.instagram.android:id/message_content_voice_bubble_container")
                    for i in range(len(voice_elements)):
                        elem = voice_elements[i]
                        if elem.exists:
                            bounds = elem.info.get("bounds")
                            y_pos = bounds.get("top", 0) if bounds else 0
                            message_elements.append({
                                "element": elem,
                                "type": "voice",
                                "y_pos": y_pos,
                                "bounds": bounds
                            })

                    # Media messages
                    media_elements = self.device(resourceId="com.instagram.android:id/media_container")
                    for i in range(len(media_elements)):
                        elem = media_elements[i]
                        if elem.exists:
                            bounds = elem.info.get("bounds")
                            y_pos = bounds.get("top", 0) if bounds else 0
                            message_elements.append({
                                "element": elem,
                                "type": "media",
                                "y_pos": y_pos,
                                "bounds": bounds
                            })

                    # Extract timestamps
                    timestamps_map = {}
                    for i in range(len(all_text_views)):
                        tv = all_text_views[i]
                        if tv.exists:
                            text = (tv.get_text() or "").strip()
                            if is_timestamp(text):
                                bounds = tv.info.get("bounds")
                                if bounds:
                                    y_pos = bounds.get("top", 0)
                                    timestamps_map[y_pos] = text
                                    print(f"DEBUG: Found timestamp '{text}' at y={y_pos}")

                    message_elements.sort(key=lambda x: x["y_pos"])
                    print(f"DEBUG: Found {len(message_elements)} messages and {len(timestamps_map)} timestamps")

                    for msg_info in message_elements:
                        elem = msg_info["element"]
                        mtype = msg_info["type"]
                        msg_y = msg_info["y_pos"]
                        bounds = msg_info["bounds"]

                        if not elem.exists:
                            continue

                        try:
                            msg_text = ""
                            if mtype == "text":
                                msg_text = (elem.get_text() or "").strip()
                                if is_system_message(msg_text):
                                    print(f"DEBUG: Skipping system/meta: {msg_text}")
                                    continue
                            elif mtype == "voice":
                                msg_text = "[Voice Message]"
                            elif mtype == "media":
                                msg_text = "[Media Attachment]"

                            msg_id = f"{msg_y}_{msg_text[:50]}"
                            if msg_id in seen_message_ids:
                                continue
                            seen_message_ids.add(msg_id)

                            closest_timestamp = None
                            min_distance = float('inf')
                            for ts_y, ts_text in timestamps_map.items():
                                if ts_y <= msg_y:
                                    distance = msg_y - ts_y
                                    if distance < min_distance:
                                        min_distance = distance
                                        closest_timestamp = ts_text

                            direction = get_message_direction(bounds) if bounds else "incoming"
                            if direction == "outgoing":
                                from_user = self.task["profile"]
                                to_user = username
                            else:
                                from_user = username
                                to_user = self.task["profile"]

                            # ✅ Check if message already exists
                            msg_hash = create_message_hash(
                                from_user, 
                                to_user, 
                                msg_text, 
                                closest_timestamp if closest_timestamp else "No timestamp"
                            )

                            if msg_hash in existing_interactions:
                                print(f"DEBUG: Skipping duplicate message: {msg_text[:30]}...")
                                continue

                            # ✅ Add to existing set to prevent duplication in this run
                            existing_interactions.add(msg_hash)

                            seen_flag = outgoing_seen_flag if direction == "outgoing" else False

                            msg_record = {
                                "from": from_user,
                                "to": to_user,
                                "text": msg_text,
                                "type": mtype,
                                "direction": direction,
                                "seen": seen_flag,
                                "timestamp": closest_timestamp if closest_timestamp else "No timestamp",
                                "message_hash": msg_hash  # Store hash for future reference
                            }

                            messages_data.append(msg_record)
                            new_messages_count += 1
                            print(f"DEBUG: Added NEW message: {msg_record}")

                        except Exception as e:
                            print(f"DEBUG: Error parsing message: {e}")

                    # ✅ Only create interaction if there are NEW messages
                    if new_messages_count > 0:
                        interaction_count += 1
                        interaction_record = {
                            "from_username": username,
                            "to_username": self.task["profile"],
                            "activity": "message_seen",
                            "screenshot": self.storage_sense.save_screenshot(
                                self.device, to_storage_house=True, storage_house_url=self.storage_house_url
                            ),
                            "object_type": "interactions",
                            "service": "instagram",
                            "details": messages_data,
                            "task_uuid": self.task["uuid"],
                            "timestamp": timezone.now(),
                        }
                        self.storage_sense.create_task_outputs(
                            self.task["uuid"], data=interaction_record, block_name="interactions"
                        )
                        print(f"DEBUG: Recorded interaction for {username} with {new_messages_count} NEW messages")
                    else:
                        print(f"DEBUG: No new messages for {username}, skipping interaction record")

                    seen_users.add(username)
                    self.device.press("back")
                    time.sleep(2)

                except Exception as e:
                    print(f"ERROR opening conversation {username}: {e}")
                    self.device.press("back")
                    time.sleep(2)

            # === Scroll inbox ===
            if len(seen_users) == prev_seen_count:
                stale_scrolls += 1
                print(f"DEBUG: No new users (stale {stale_scrolls})")
                if stale_scrolls >= max_stale_scrolls:
                    print("DEBUG: Max stale scrolls reached, stopping inbox scroll")
                    break
            else:
                stale_scrolls = 0

            self.device.swipe_ext("up", scale=1)
            scroll_count += 1
            time.sleep(3)

        print(f"\n=== DEBUG: Completed. Total interactions recorded: {interaction_count} ===")
        return interaction_count