import json
import time
from base.storage_sense import Saver
from base.browser import Browser
import re
from base.downloader import Downloader
downloader=Downloader()
import random
from google.genai import types
from google import genai
import os
import json
import time
from base.storage_sense import Saver
from base.browser import Browser
from services.reports_manager.manager import Manager as reports_manager
import random
import traceback
import logging
import sys
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(logging.Formatter("%(message)s"))
handler.stream.reconfigure(encoding='utf-8')
logger.addHandler(handler)
from tabulate import tabulate
# from google.genai.types import ClientError, BlockedPromptError
class EndPoints:

    def __init__(self):
        self.end_point=''
        self.data_point=''
        self.make_request=''
        self.request_maker=''
        self.database=''

        self.storage_sense=Saver()
        self.browser=Browser()
        
        
    def get_required_data_point(self,**kwargs):
        #self.output.write('Fetching Data for the End-Point'+kwargs.get('end_point')+'data_point'+kwargs.get('data_point'))
        end_point=getattr(self,kwargs.get('end_point'))
        data_point=getattr(end_point,kwargs.get('data_point'))
        return data_point(self,**kwargs)
    
    def internal_get_required_data_point(self,**kwargs):
    
        end_point=getattr(self,kwargs.get('end_point'))
        data_point=getattr(end_point,kwargs.get('data_point'))
        return data_point(self,**kwargs)
    class Authenticate:
        def __init__(self):
            self.storage_sense = Saver()

        def API_token_authorization(self, **kwargs):
            
            api_key = kwargs.get('api_key')
            add_data = kwargs.get('add_data', {})
            
            from services.reports_manager.manager import Manager as reports_manager
            reports_manager_instance = reports_manager()
            reports_manager_instance.service = 'gemini'
            reports_manager_instance.run_id = add_data.get('run_id')
            reports_manager_instance.task_id = add_data.get('task_id')
            try:
                client = genai.Client(api_key=api_key)
                reports_manager_instance.report_performance(**{
                        'service': 'gemini',
                        'end_point': 'Authentication',
                        'data_point': 'API_token_authorization',
                        'type': 'auth_success',
                        'task': kwargs.get('uuid'),
                        'run_id': kwargs.get('run_id'),
                        'critical':True,
                        'timestamp': time.time()
                    })
                return 'success', client
            except Exception as e:
                    print(f"An unexpected client error occurred: {e}")
                    reports_manager_instance.report_performance(**{
                    'service': 'gemini',
                    'end_point': 'Authentication',
                    'data_point': 'API_token_authorization',
                    'type': 'gemini_unexpected_error',
                    'task': kwargs.get('uuid'),
                    'run_id': kwargs.get('run_id'),
                    'string': {'name': type(e).__name__, 'args': str(e)},
                    'traceback': traceback.format_exc(),
                    'critical': True,
                    'timestamp': time.time()
                })
                    logger.error(f"Unexpected Error in API_token_authorization: {e}\n{traceback.format_exc()}")
                    return 'unexpected_error', None
            
    class Text_Generation:
        def __init__(self):
            self.storage_sense = Saver()
        def names_and_generated_data(self, **kwargs):
            
            TOTAL_FILLED_FIELDS = 0
            TOTAL_EMPTY_FIELDS = 0
            FIELD_EMPTY_COUNTS = {}
            ALL_AVAILABLE_COUNT = 0
            PARTIAL_AVAILABLE_COUNT = 0
            ZERO_AVAILABLE_COUNT = 0
            
            
            add_data = kwargs.get('add_data', {})
            print("add_data",add_data)
            from services.reports_manager.manager import Manager as reports_manager
            reports_manager_instance = reports_manager()
            reports_manager_instance.service = 'gemini'  
            reports_manager_instance.run_id = add_data.get('run_id')
            reports_manager_instance.task_id = add_data.get('task_id')
            print(add_data.get('run_id'), add_data.get('task_id'))

            prompt = add_data.get('prompt')
            api_key = add_data.get('api_key')        
            config = types.GenerateContentConfig(
        temperature=0.5, 
)
            if not api_key:
                print("Error: API key not provided.")
                return None
            try:
                time_started=time.time()
                reports_manager_instance.report_performance(**{
                            'service': 'gemini',
                            'end_point': 'Text_Genration',
                            'data_point': 'names_and_generated_data',
                            'type': 'Enrichment_started',
                            'task': kwargs.get('uuid'),
                            'run_id': kwargs.get('run_id'),
                            'critical': False,
                            'timestamp': time_started
                        })
                bot = EndPoints.Authenticate().API_token_authorization(api_key=api_key, kwargs=kwargs)[1]
                config = types.GenerateContentConfig(
                temperature=0.5, 
        )
                response = bot.models.generate_content(
                model='gemini-2.0-flash',
                config=config,
                contents=add_data.get('prompt')
                )

                output_tokens = response.usage_metadata.candidates_token_count if hasattr(response.usage_metadata, 'candidates_token_count') else 0
                input_tokens=response.usage_metadata.prompt_token_count if hasattr(response.usage_metadata, 'prompt_token_count') else 0
                total_tokens=response.usage_metadata.total_token_count if hasattr(response.usage_metadata, 'total_token_count') else 0
                total_cost = (input_tokens*0.0000001) + (output_tokens*0.0000004)
                total_cost = f'{total_cost:.6f}'
                print(f"Total Cost of Request: {total_cost}")
                response_text = response.text
                pattern = r"```json|```"
                response_text_clean = re.sub(pattern, "", response_text)

                try:
                    response_dict = json.loads(response_text_clean)
                    if not isinstance(response_dict, dict):
                        response_dict = {"raw_response": response_text_clean}
                    parse_status = 'succesfully_parsed_profile_enrich'
                except json.JSONDecodeError:
                    response_dict = {"raw_response": response_text_clean}
                    parse_status = 'failed_parsing_profile_enrich'

               
                filled_fields, empty_fields = 0, 0
                for field, value in response_dict.items():
                    if value:
                        filled_fields += 1
                    else:
                        empty_fields += 1
                        FIELD_EMPTY_COUNTS[field] = FIELD_EMPTY_COUNTS.get(field, 0) + 1

                TOTAL_FILLED_FIELDS += filled_fields
                TOTAL_EMPTY_FIELDS += empty_fields

             
                if filled_fields == 0:
                    ZERO_AVAILABLE_COUNT += 1
                elif empty_fields == 0:
                    ALL_AVAILABLE_COUNT += 1
                else:
                    PARTIAL_AVAILABLE_COUNT += 1

              
                print("\nGemini Response:",output_tokens,input_tokens)
                print(tabulate([[k, v] for k, v in response_dict.items()],
                            headers=["Field", "Value"], tablefmt="fancy_grid"))
                print(f"Filled Fields: {filled_fields}, Empty Fields: {empty_fields}\n")

         
                reports_manager_instance.report_performance(**{
                    'service': 'gemini',
                    'end_point': 'Text_Generation',
                    'data_point': 'enrichment_process_with_gemini',
                    'type': parse_status,
                    'task': kwargs.get('uuid'),
                    'response': response_dict,
                    'filled_fields': filled_fields,
                    'empty_fields': empty_fields,
                    'input_tokens':input_tokens,
                    'output_tokens': output_tokens,
                    'response_time':time_started - time.time(),
                    'timestamp': time.time()
                })
                # 'filled_fields': filled_fields,
                # 'empty_fields': empty_fields,
                

                return response_dict

            except Exception as e:
               
                error_trace = traceback.format_exc()
                reports_manager_instance.report_performance(**{
                    'service': 'gemini',
                    'end_point': 'Text_Generation',
                    'data_point': 'names_and_generated_data',
                    'type': 'gemini_unexpected_response_error',
                    'task': kwargs.get('uuid'),
                    'string': {'name': type(e).__name__, 'args': str(e)},
                    'traceback': error_trace,
                    'timestamp': time.time()
                })

                
                return None
            
    class MultiModalAnalysis:
        def analyze_content(instructions, **kwargs):
            TOTAL_FILLED_FIELDS = 0
            TOTAL_EMPTY_FIELDS = 0
            FIELD_EMPTY_COUNTS = {}
            ALL_AVAILABLE_COUNT = 0
            PARTIAL_AVAILABLE_COUNT = 0
            ZERO_AVAILABLE_COUNT = 0
            add_data = kwargs.get('add_data', {})
            print("add_data",add_data)
            from services.reports_manager.manager import Manager as reports_manager
            reports_manager_instance = reports_manager()
            reports_manager_instance.service = 'gemini'  
            reports_manager_instance.run_id = add_data.get('run_id')
            reports_manager_instance.task_id = add_data.get('task_id')
            print(add_data.get('run_id'), add_data.get('task_id'))
            """
            Analyzes text and/or images using the Gemini API.

            Args:
                instructions (str): Instructions for the analysis.
                **kwargs: Keyword arguments containing 'add_data' (dict).
                    add_data should contain:
                        text (str, optional): Text to analyze.
                        image_paths (list of str, optional): Paths to image files.
                        api_key (str): Gemini API key.

            Returns:
                list: A list of analysis results from the Gemini API, or None on error.
            """
            add_data = kwargs.get('add_data', {})
            text = add_data.get('text')
            image_paths = add_data.get('image_paths', [])
            api_key = add_data.get('api_key')

            if not api_key:
                print("Error: API key not provided.")
                return None
            
            try:
                time_started=time.time()
                reports_manager_instance.report_performance(**{
                            'service': 'gemini',
                            'end_point': 'MultiModalAnalysis',
                            'data_point': 'analyze_content',
                            'type': 'Profile_Analysis_started_with_gemini',
                            'task': kwargs.get('uuid'),
                            'run_id': kwargs.get('run_id'),
                            'critical': False,
                            'timestamp': time_started
                        })
                bot = EndPoints.Authenticate().API_token_authorization(api_key=api_key, kwargs=kwargs)[1]
            except Exception as e:
                reports_manager.report_performance(**{'service':'gemini',
                                                      'end_point':'MultiModalAnalysis',
                                                      'data_point':'analyze_content',
                                                      'type':'error_in_authentication',
                                                      'task':str(kwargs['uuid']),
                                                      'run_id': kwargs.get('run_id'),
                                                      'error':e, 
                                        })
                 
            else:
                reports_manager.report_performance(**{'service':'gemini',
                                                      'end_point':'MultiModalAnalysis',
                                                      'data_point':'analyze_content',
                                                      'type':'authentication_successful',
                                                      'task':str(kwargs['uuid']),
                                                      'run_id': kwargs.get('run_id'), 
                                        }) 
            
            if image_paths and isinstance(image_paths, list):
                    try:
                        response = bot.models.generate_content(
                        model="gemini-2.0-flash",
                        contents=[image_paths, text]
                    )
                        output_tokens = response.usage_metadata.candidates_token_count if hasattr(response.usage_metadata, 'candidates_token_count') else 0
                        input_tokens=response.usage_metadata.prompt_token_count if hasattr(response.usage_metadata, 'prompt_token_count') else 0
                        total_tokens=response.usage_metadata.total_token_count if hasattr(response.usage_metadata, 'total_token_count') else 0
                        total_cost = (input_tokens*0.0000001) + (output_tokens*0.0000004)
                        total_cost = f'{total_cost:.6f}'
                        print(f"Total Cost of Request: {total_cost}")
                        response_text = response.text
                        pattern = r"```json|```"
                        response_text_clean = re.sub(pattern, "", response_text)

                        try:
                            response_dict = json.loads(response_text_clean)
                            if not isinstance(response_dict, dict):
                                response_dict = {"raw_response": response_text_clean}
                            parse_status = 'succesfully_parsed_profile_enrich'
                        except json.JSONDecodeError:
                            response_dict = {"raw_response": response_text_clean}
                            parse_status = 'failed_parsing_profile_enrich'

                        filled_fields, empty_fields = 0, 0
                        for field, value in response_dict.items():
                            if value:
                                filled_fields += 1
                            else:
                                empty_fields += 1
                                FIELD_EMPTY_COUNTS[field] = FIELD_EMPTY_COUNTS.get(field, 0) + 1

                        TOTAL_FILLED_FIELDS += filled_fields
                        TOTAL_EMPTY_FIELDS += empty_fields

                    
                        if filled_fields == 0:
                            ZERO_AVAILABLE_COUNT += 1
                        elif empty_fields == 0:
                            ALL_AVAILABLE_COUNT += 1
                        else:
                            PARTIAL_AVAILABLE_COUNT += 1

                    
                        print("\nGemini Response:",output_tokens,input_tokens)
                        print(tabulate([[k, v] for k, v in response_dict.items()],
                                    headers=["Field", "Value"], tablefmt="fancy_grid"))
                        print(f"Filled Fields: {filled_fields}, Empty Fields: {empty_fields}\n")

                        reports_manager_instance.report_performance(**{
                            'service': 'gemini',
                            'end_point': 'MultiModalAnalysis',
                            'data_point': 'Profile_Analysis_process_with_gemini',
                            'type': parse_status,
                            'task': kwargs.get('uuid'),
                            'response': response_dict,
                            'filled_fields': filled_fields,
                            'empty_fields': empty_fields,
                            'input_tokens':input_tokens,
                            'output_tokens': output_tokens,
                            'response_time':time_started - time.time(),
                            'timestamp': time.time()
                        })
                        # 'filled_fields': filled_fields,
                        # 'empty_fields': empty_fields,
                        

                        return response_dict                    
                            
                    except Exception as e:
               
                        error_trace = traceback.format_exc()
                        reports_manager_instance.report_performance(**{
                            'service': 'gemini',
                            'end_point': 'MultiModalAnalysis',
                            'data_point': 'analyze_content',
                            'type': 'gemini_unexpected_response_error',
                            'task': kwargs.get('uuid'),
                            'run_id': kwargs.get('run_id'),
                            'string': {'name': type(e).__name__, 'args': str(e)},
                            'traceback': error_trace,
                            'timestamp': time.time()
                        })
                        
                        return None 
                        

                
            
        

