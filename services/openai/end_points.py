import os
import json
import time
from base.storage_sense import Saver
from base.browser import Browser
from services.reports_manager.manager import Manager as reports_manager
import random
from openai import OpenAI
import openai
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
from openai import (
    AuthenticationError,   RateLimitError,
    APIConnectionError, APIError, BadRequestError, OpenAIError
)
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

         
       
        import logging

        logger = logging.getLogger(__name__)

        def API_token_authorization(self, **kwargs):
            api_key = kwargs.get('api_key')
            add_data = kwargs.get('add_data', {})
            
            from services.reports_manager.manager import Manager as reports_manager
            reports_manager_instance = reports_manager()
            reports_manager_instance.service = 'Openai'
            reports_manager_instance.run_id = add_data.get('run_id')
            reports_manager_instance.task_id = add_data.get('task_id')

            try:
                client = OpenAI(api_key=api_key)
               
                client.models.list()
                
                 
                reports_manager_instance.report_performance(**{
                    'service': 'Openai',
                    'end_point': 'Auth',
                    'data_point': 'API_token_authorization',
                    'type': 'auth_success',
                    'task': kwargs.get('uuid'),
                    'run_id': kwargs.get('run_id'),
                    'critical':True,
                    'timestamp': time.time()
                })

                return 'success', client

            except AuthenticationError as e:
                reports_manager_instance.report_performance(**{
                    'service': 'Openai',
                    'end_point': 'Auth',
                    'data_point': 'API_token_authorization',
                    'type': 'auth_error',
                    'task': kwargs.get('uuid'),
                    'run_id': kwargs.get('run_id'),
                    'string': {'name': type(e).__name__, 'args': str(e)},
                    'traceback': traceback.format_exc(),
                    'critical': True,
                    'timestamp': time.time()
                })
                logger.error(f"AuthenticationError: {e}")
                return 'auth_error', None

            except RateLimitError as e:
                reports_manager_instance.report_performance(**{
                    'service': 'Openai',
                    'end_point': 'Auth',
                    'data_point': 'API_token_authorization',
                    'type': 'rate_limit_error',
                    'task': kwargs.get('uuid'),
                    'run_id': kwargs.get('run_id'),
                    'string': {'name': type(e).__name__, 'args': str(e)},
                    'traceback': traceback.format_exc(),
                    'critical': True,
                    'timestamp': time.time()
                })
                logger.error(f"RateLimitError: {e}")
                return 'rate_limit_error', None

            except APIError as e:
                reports_manager_instance.report_performance(**{
                    'service': 'Openai',
                    'end_point': 'Auth',
                    'data_point': 'API_token_authorization',
                    'type': 'openai_api_error',
                    'task': kwargs.get('uuid'),
                    'run_id': kwargs.get('run_id'),
                    'string': {'name': type(e).__name__, 'args': str(e)},
                    'traceback': traceback.format_exc(),
                    'critical': True,
                    'timestamp': time.time()
                })
                logger.error(f"APIError: {e}")
                return 'api_error', None

            except Exception as e:
                reports_manager_instance.report_performance(**{
                    'service': 'Openai',
                    'end_point': 'Auth',
                    'data_point': 'API_token_authorization',
                    'type': 'openai_unexpected_error',
                    'task': kwargs.get('uuid'),
                    'run_id': kwargs.get('run_id'),
                    'string': {'name': type(e).__name__, 'args': str(e)},
                    'traceback': traceback.format_exc(),
                    'critical': True,
                    'timestamp': time.time()
                })
                logger.error(f"Unexpected Error in API_token_authorization: {e}\n{traceback.format_exc()}")
                return 'unexpected_error', None

    class Models:
        def __init__(self):
            self.storage_sense = Saver()
        def models(self, **kwargs):
            openai.api_key = kwargs.get('api_key')
            models = openai.models.list()
            return 'success',models
    class Text_Generation:
        def __init__(self):
            self.storage_sense = Saver()
            self.reports_manager=reports_manager()
        def generate_content(self, **kwargs):
            from services.reports_manager.manager import Manager as reports_manager
            reports_manager_instance=reports_manager()
            reports_manager_instance.run_id=kwargs.get('run_id')
            reports_manager_instance.task_id=kwargs.get('uuid')
            api_key=kwargs.get('add_data',{}).get('api_key','')
            
            try:
                
                
                reports_manager_instance.report_performance(**{
                            'service': 'Openai',
                            'end_point': 'Text_Genration',
                            'data_point': 'generate_content',
                            'type': 'Ai_auth_check_started',
                            'task': kwargs.get('uuid'),
                            'run_id': kwargs.get('run_id'),
                            'critical': False,
                            'timestamp': time.time()
                        })
                bot = EndPoints.Authenticate().API_token_authorization(**{'api_key': api_key})
                bot = bot[1]
            except Exception as e:
                reports_manager.report_performance(**{
                            'service': 'Openai',
                            'end_point': 'Text_Generation',
                            'data_point': 'generate_content',
                            'type': 'authentication_error',
                            'task': kwargs.get('uuid'),
                            'run_id': kwargs.get('run_id'),
                            'string': {'name': type(e).__name__, 'args': str(e)},
                            'traceback': traceback.format_exc(),
                            'critical': True,
                            'timestamp': time.time()
                        })
            else:

                reports_manager.report_performance(**{
                            'service': 'Openai',
                            'end_point': 'Text_Generation',
                            'data_point': 'generate_content',
                            'type': 'authentication_successful',
                            'task': kwargs.get('uuid'),
                            'run_id': kwargs.get('run_id'),
                            'critical': False,
                            'timestamp': time.time()
                        })
            completion = bot.chat.completions.create(
                model = 'gpt-4-turbo',
                messages = [
                    {
                        'role':'system','content':'You are a helpful assistant.',

                    },
                    {
                        'role':'user',
                        'content':kwargs.get('prompt')
                    }
                ]
            )
            try:
                content=completion.choices[0].message.content
                
                content=content.strip()
                res=content[content.find('{'):content.rfind('}')+1]
                res = json.loads(res)
                reports_manager.report_performance(**{
                    'service': 'Openai',
                    'end_point': 'Text_Generation',
                    'data_point': 'generate_content',
                    'type': 'openai_ready_for_enrichment',
                    'task': kwargs.get('uuid'),
                    'run_id': kwargs.get('run_id'),
                    'response': res
                })
                return res
            except Exception as e:
                reports_manager.report_performance(**{
                            'service': 'Openai',
                            'end_point': 'Text_Generation',
                            'data_point': 'generate_content',
                            'type': 'error_in_parsing_response_as_json',
                            'task': kwargs.get('uuid'),
                            'run_id': kwargs.get('run_id'),
                            'string': {'name': type(e).__name__, 'args': str(e)},
                            'response':res,
                            'traceback': traceback.format_exc(),
                            'critical': True,
                            'timestamp': time.time()
                        }) 
                return False
         
                
    
        
        def reply_generation(self, **kwargs):
            from services.reports_manager.manager import Manager as reports_manager
            reports_manager=reports_manager()
            reports_manager.run_id=kwargs.get('run_id')
            reports_manager.task_id=kwargs.get('uuid')
            add_data=kwargs.get('add_data',{})

            bot = EndPoints.Authenticate().API_token_authorization(**{'api_key':add_data.get('api_key')})
            bot = bot[1]
           
            
            #print(f""+add_data.get('prompt')+""+add_data.get('caption')+"",)
            resp = bot.chat.completions.create(
                model='gpt-4o',
                messages = [
                    {
                        'role':'system','content':'You are a helpful assistant.',

                    },
                    {
                        'role':'user',
                        'content':f""+add_data.get('prompt')+""+add_data.get('caption')+"",
                    }
                ],

                max_tokens=100,
                temperature=0.7,
                n = 1
            )
            #print(resp)
            comments = resp.choices[0].message.content.split('\n')
            comments = [comment.strip() for comment in comments if comment.strip()]
            print("Generated Comments: \n",comments)
            return 'success',comments
        
        def relative_reply(self, **kwargs):
            from services.reports_manager.manager import Manager as reports_manager
            reports_manager=reports_manager()
            reports_manager.run_id=kwargs.get('run_id')
            reports_manager.task_id=kwargs.get('uuid')
            bot = EndPoints.Authenticate().API_token_authorization(**{'api_key':kwargs.get('api_key')})
            bot = bot[1]            
            
            resp = bot.chat.completions.create(
                model = 'gpt-4o',
                messages = [
                    {
                        'role':'system','content':'You are a helpful assistant',

                    },
                    {
                        'role':'user',
                        'content':f"""Post content :{kwargs.get('post_caption')}
                        Other Comments:
                        1. {kwargs.get('comments')[0]},
                        2. {kwargs.get('comments')[1]},
                        3. {kwargs.get('comments')[2]}
                        Wrtie a unique, realistic comment that adds to the conversation. Avoid sumarizing or repeating the comments. The comment should reflect individual perspective, respond to the post's content and engage with the mix of opinions from other users in a conversational tone. It should feel authentic, as if written by a person with their own viewpoint on the topic."""
                    }
                ],
                # prompt = f"The following is a social media post caption:{caption}. Write three relevant and contexual comments",
                max_tokens=80,
                temperature=0.7,
                n = 1
            )
            comment = resp.choices[0].message.content
            print(comment)
            return 'success', comment
        
        
           
        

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
            reports_manager_instance.service = 'Openai'  
            reports_manager_instance.run_id = add_data.get('run_id')
            reports_manager_instance.task_id = add_data.get('task_id')
            print(add_data.get('run_id'), add_data.get('task_id'))

            prompt = add_data.get('prompt')
            api_key = add_data.get('api_key')
            

            try:
                time_started=time.time()
                reports_manager_instance.report_performance(**{
                            'service': 'Openai',
                            'end_point': 'Text_Genration',
                            'data_point': 'names_and_generated_data',
                            'type': 'Enrichment_started',
                            'task': kwargs.get('uuid'),
                            'run_id': kwargs.get('run_id'),
                            'critical': False,
                            'timestamp': time_started
                        })
                bot = EndPoints.Authenticate().API_token_authorization(api_key=api_key, kwargs=kwargs)[1]
                resp = bot.chat.completions.create(
                    model='gpt-4o',
                    messages=[{"role": 'user', 'content': prompt}],
                    max_tokens=30,
                    temperature=0.7
                )

                
                response_text = resp.choices[0].message.content.strip()
                input_tokens = resp.usage.prompt_tokens if hasattr(resp.usage, 'prompt_tokens') else 0
                output_tokens = resp.usage.completion_tokens if hasattr(resp.usage, 'completion_tokens') else 0
                response_text_clean = response_text.replace('```python', '').replace('```', '')

                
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

              
                print("\nGPT Response:",output_tokens,input_tokens)
                print(tabulate([[k, v] for k, v in response_dict.items()],
                            headers=["Field", "Value"], tablefmt="fancy_grid"))
                print(f"Filled Fields: {filled_fields}, Empty Fields: {empty_fields}\n")

         
                # classify response availability
                if filled_fields == 0:
                    availability_status = "zero_available"   # all fields empty
                elif empty_fields == 0:
                    availability_status = "all_available"    # all fields filled
                else:
                    availability_status = "partial_available"  # mix of filled and empty

                # log report
                reports_manager_instance.report_performance(**{
                    'service': 'Openai',
                    'end_point': 'Text_Generation',
                    'data_point': 'enrichment_process_with_openai',
                    'type': parse_status,
                    'task': kwargs.get('uuid'),
                    'run_id': kwargs.get('run_id'),             # ✅ always include
                    'response': response_dict,
                    'filled_fields': filled_fields,
                    'empty_fields': empty_fields,
                    'availability_status': availability_status, # ✅ new field
                    'input_tokens': input_tokens,
                    'output_tokens': output_tokens,
                    'response_time': time.time() - time_started,
                    'timestamp': time.time()
                })
                # 'filled_fields': filled_fields,
                # 'empty_fields': empty_fields,
                

                return response_dict

            except Exception as e:
               
                error_trace = traceback.format_exc()
                reports_manager_instance.report_performance(**{
                    'service': 'Openai',
                    'end_point': 'Text_Generation',
                    'data_point': 'names_and_generated_data',
                    'type': 'openai_unexpected_response_error',
                    'task': kwargs.get('uuid'),
                    'string': {'name': type(e).__name__, 'args': str(e)},
                    'traceback': error_trace,
                    'timestamp': time.time()
                })

                
                return None

        

    class Image_Generation:
        def __init__(self):
            pass
        def generate_image(self, **kwargs):
            client = EndPoints.Authenticate().API_token_authorization(**{'api_key':kwargs.get('api_key')})
            client = client[1]

            res = client.images.generate(
                model='dall-e-3',
                prompt="Create a social media post which has a dark grey background with 'NorthRays Innovations' written in the top right corner of the image in a box. Now, write a line 'NorthRays, Developing Solutions' in the middle of the image in another rectangular shape. After this, write a line below as 'CEO:Hamza Zubair'. Please try to add all the details precisely. Make the image more presentable with good effects.",
                n=1,
                size="1024x1024"
            )
            print(res)
            image_url = res['data'][0]['url']
            print("Generated Image URL: ", image_url)

            image_data = requests.get(image_url).content
            with open("generated_image.png", "wb") as file:
                file.write(image_data)


            return image_url
    class ImageAnalysis:
        def upload_and_analyze_image(instructions,**kwargs):
            """
            Uploads an image to the OpenAI API and analyzes it based on the given instructions.

            Args:
                image_path (str): Path to the image file to be uploaded.
                instructions (str): Instructions for the analysis (e.g., "Describe the image", "Generate a caption for the image").

            Returns:
                str: The analysis result from the OpenAI API.
            """
            add_data=kwargs.get('add_data',{})
            image_path=add_data.get('image_path')
            instructions=add_data.get('instructions',{})
            api_key = add_data.get('api_key')
            if not api_key:
                reports_manager.report_performance(**{
                    'service': 'openai',
                    'end_point': 'ImageAnalysis',
                    'data_point': 'upload_and_analyze_image',
                    'type': 'missing_api_key',
                    'task': str(kwargs.get('uuid')),
                    'run_id': kwargs.get('run_id'),
                    'critical': True,
                    'timestamp': time.time()
                })
            bot = EndPoints.Authenticate().API_token_authorization(**{'api_key':add_data.get('api_key')})
            bot = bot[1]
            
            try:
                reports_manager.report_performance(**{
                    'service': 'Openai',
                    'end_point': 'ImageAnalysis',
                    'data_point': 'upload_and_analyze_image',
                    'type': 'image_analysis_started',
                    'task': kwargs.get('uuid'),
                    'run_id': kwargs.get('run_id'),
                    'timestamp': time.time()
                })

                # Upload the image
                with open(image_path, "rb") as f:
                    file_response =bot.files.create(
                        file=f,
                        purpose="vision"  # Use "image" purpose for image files
                    )
                    file_id = file_response.id

                # Create an assistant with file retrieval tool
                f=open(image_path, "rb")

                assistant_response = bot.beta.assistants.create(
                    model="gpt-4-turbo",  # Use a model suitable for image analysis 
                    instructions=instructions, 
                    tools=[{"type": "file_search"}]
                )
              

                assistant_id = assistant_response.id

                # Create a thread
                thread_response = bot.beta.threads.create()
                thread_id = thread_response.id

                # Add a message to the thread
                print(file_response.to_dict())
                message_response = bot.beta.threads.messages.create(
                    thread_id=thread_id,
                    role="user",
                    content=[
                    {
                        "type": "text",
                        "text": "Analyse image"
                    },
                    {
                        "type": "image_file",
                        "image_file": {"file_id": file_id}
                    },
                    ]
                )

                # Run the assistant
                run_response = bot.beta.threads.runs.create(
                    thread_id=thread_id,
                    assistant_id=assistant_id
                )
                run_id = run_response.id

                # Get the run results
                while True:
                    run_results = bot.beta.threads.runs.retrieve(
                        thread_id=thread_id,
                        run_id=run_id
                    )
                    status = run_results.status
                    

                    if status == "completed":
                        usage = run_results.usage
                        
                        break

                # Retrieve the assistant's response
                messages = bot.beta.threads.messages.list(thread_id=thread_id)
                assistant_message = next(
                    (
                        message
                        for message in messages.data
                        if message.role == "assistant"
                    ),
                    None
                )

                if assistant_message:
                    reports_manager.report_performance(**{
                    'service': 'Openai',
                    'end_point': 'ImageAnalysis',
                    'data_point': 'upload_and_analyze_image',
                    'type': 'analysis_successful',
                    'task': kwargs.get('uuid'),
                    'run_id': kwargs.get('run_id'),
                    'response': assistant_message.content,
                    'timestamp': time.time()
                })
                    return assistant_message.content
                else:
                    reports_manager.report_performance(**{
                    'service': 'Openai',
                    'end_point': 'ImageAnalysis',
                    'data_point': 'upload_and_analyze_image',
                    'type': 'no_response_from_assistant',
                    'task': kwargs.get('uuid'),
                    'run_id': kwargs.get('run_id'),
                    'timestamp': time.time()
                     })
                    return "No response from the assistant."

            except Exception as e:
                print(f"Error: {e}")
                reports_manager.report_performance(**{
                'service': 'Openai',
                'end_point': 'ImageAnalysis',
                'data_point': 'upload_and_analyze_image',
                'type': 'error_in_image_analysis',
                'task': kwargs.get('uuid'),
                'run_id': kwargs.get('run_id'),
                'string': {'name': type(e).__name__, 'args': str(e)},
                'traceback': traceback.format_exc(),
                'critical': True,
                'timestamp': time.time()
                })
                return None
            

    class MultiModalAnalysis:
        def analyze_content(instructions, **kwargs):
            from services.reports_manager.manager import Manager as reports_manager
            reports_manager=reports_manager()
            reports_manager.run_id=kwargs.get('run_id')
            reports_manager.task_id=kwargs.get('uuid')
            """
            Analyzes text and/or images using the OpenAI API assistant.

            Args:
                instructions (str): Instructions for the analysis.
                **kwargs: Keyword arguments containing 'add_data' (dict).
                    add_data should contain:
                        text (str, optional): Text to analyze.
                        image_paths (list of str, optional): Paths to image files.
                        api_key (str): OpenAI API key.

            Returns:
                list: A list of analysis results from the OpenAI API, or None on error.
            """
            add_data = kwargs.get('add_data', {})
            text = add_data.get('text', None)
            instructions = add_data.get('text')
            image_paths = add_data.get('image_paths', [])
            api_key = add_data.get('api_key')
            # Track start time
            start_time = time.time()
            if not api_key:
                reports_manager.report_performance(**{
                'service': 'openai',
                'end_point': 'MultiModalAnalysis',
                'data_point': 'enrich_social_media_profile',
                'type': 'missing_api_key',
                'task': str(kwargs.get('uuid')),
                'run_id': kwargs.get('run_id'),
                'critical': True,
                'timestamp': time.time(),
                'started_time': start_time
                 })
                
                print("Error: API key not provided.")
                return None
            from services.reports_manager.manager import Manager as reports_manager
            reports_manager=reports_manager()
            reports_manager.run_id=kwargs.get('run_id')
            reports_manager.task_id=kwargs.get('uuid')
            try:
                reports_manager.report_performance(**{
                    'service': 'openai',
                    'end_point': 'MultiModalAnalysis',
                    'data_point': 'enrich_social_media_profile',
                    'type': 'auth_started',
                    'task': str(kwargs.get('uuid')),
                    'run_id': kwargs.get('run_id'),
                    'critical': False,
                    'timestamp': time.time()
                })
                bot = EndPoints.Authenticate().API_token_authorization(**{'api_key': api_key})
                bot = bot[1]
            except Exception as e:

                reports_manager.report_performance(**{
                'service': 'openai',
                'end_point': 'MultiModalAnalysis',
                'data_point': 'enrich_social_media_profile',
                'type': 'error_in_authentication',
                'task': str(kwargs.get('uuid')),
                'run_id': kwargs.get('run_id'),
                'string': {'name': type(e).__name__, 'args': str(e)},
                'traceback': traceback.format_exc(),
                'critical': True,
                'timestamp': time.time()
                     })
            else:

                reports_manager.report_performance(**{
                'service': 'openai',
                'end_point': 'MultiModalAnalysis',
                'data_point': 'enrich_social_media_profile',
                'type': 'authentication_successful',
                'task': str(kwargs.get('uuid')),
                'run_id': kwargs.get('run_id'),
                'critical': False,
                'timestamp': time.time()
                })
            try:
                file_ids = []
                if image_paths and isinstance(image_paths, list):
                    for image_path in image_paths[0:8]:
                     
                        # image_path = image_path[0]
                        if not os.path.exists(image_path):
                            reports_manager.report_performance(**{
                            'service': 'openai',
                            'end_point': 'MultiModalAnalysis',
                            'data_point': 'enrich_social_media_profile',
                            'type': 'image_file_not_found',
                            'task': str(kwargs.get('uuid')),
                            'run_id': kwargs.get('run_id'),
                            'file': image_path,
                            'critical': True,
                            'timestamp': time.time()
                             })
                            print(f"Warning: Image file not found: {image_path}")
                            continue
                        try:
                            reports_manager.report_performance(**{
                                'service': 'openai',
                                'end_point': 'MultiModalAnalysis',
                                'data_point': 'enrich_social_media_profile',
                                'type': 'uploading_media_to_openai',
                                'task': str(kwargs.get('uuid')),
                                'run_id': kwargs.get('run_id'),
                                'critical': False,
                                'timestamp': time.time()
                            })
                            with open(image_path, "rb") as f:
                                file_response = bot.files.create(
                                    file=f,
                                    purpose="vision"
                                )
                                file_ids.append(file_response.id)
                        except Exception as e:
                            reports_manager.report_performance(**{
                            'service': 'openai',
                            'end_point': 'MultiModalAnalysis',
                            'data_point': 'enrich_social_media_profile',
                            'type': 'error_in_upload',
                            'task': str(kwargs.get('uuid')),
                            'run_id': kwargs.get('run_id'),
                            'string': {'name': type(e).__name__, 'args': str(e)},
                            'traceback': traceback.format_exc(),
                            'critical': True,
                            'timestamp': time.time()
                        })

                message_content = []
                if text:
                    message_content.append({"type": "text", "text": text})

                for file_id in file_ids:
                    message_content.append({"type": "image_file", "image_file": {"file_id": file_id}})

                if not message_content:
                    reports_manager.report_performance(**{
                        'service': 'openai',
                        'end_point': 'MultiModalAnalysis',
                        'data_point': 'enrich_social_media_profile',
                        'type': 'no_text_or_images_provided_exiting',
                        'task': str(kwargs.get('uuid')),
                        'run_id': kwargs.get('run_id'),
                        'critical': True,
                        'timestamp': time.time()
                        })
                    print("Error: No text or images provided.")
                    return None
                reports_manager.report_performance(**{
                    'service': 'openai',
                    'end_point': 'MultiModalAnalysis',
                    'data_point': 'enrich_social_media_profile',
                    'type': 'creating_assistant_with_gpt-4_turbo',
                    'task': str(kwargs.get('uuid')),
                    'run_id': kwargs.get('run_id'),
                    'critical': False,
                    'timestamp': time.time()
                })
                assistant_response = bot.beta.assistants.create(
                    model="gpt-4-turbo",
                    instructions=instructions,
                    tools=[{"type": "file_search"}]
                )
                assistant_id = assistant_response.id

                thread_response = bot.beta.threads.create()

                thread_id = thread_response.id
                reports_manager.report_performance(**{
                    'service': 'openai',
                    'end_point': 'MultiModalAnalysis',
                    'data_point': 'enrich_social_media_profile',
                    'type': 'created_thread',
                    'task': str(kwargs.get('uuid')),
                    'run_id': kwargs.get('run_id'),
                    'critical': False,
                    'timestamp': time.time()
                })

                message_response = bot.beta.threads.messages.create(
                    thread_id=thread_id,
                    role="user",
                    content=message_content
                )
                reports_manager.report_performance(**{
                    'service': 'openai',
                    'end_point': 'MultiModalAnalysis',
                    'data_point': 'enrich_social_media_profile',
                    'type': 'got_message_response',
                    'task': str(kwargs.get('uuid')),
                    'run_id': kwargs.get('run_id'),
                    'critical': False,
                    'timestamp': time.time()
                })
                run_response = bot.beta.threads.runs.create(
                    thread_id=thread_id,
                    assistant_id=assistant_id
                )
                run_id = run_response.id
                reports_manager.report_performance(**{
                    'service': 'openai',
                    'end_point': 'MultiModalAnalysis',
                    'data_point': 'enrich_social_media_profile',
                    'type': 'got_run_response',
                    'task': str(kwargs.get('uuid')),
                    'run_id': kwargs.get('run_id'),
                    'critical': False,
                    'timestamp': time.time()
                })
                while True:
                    run_results = bot.beta.threads.runs.retrieve(
                        thread_id=thread_id,
                        run_id=run_id
                    )
                    status = run_results.status
                    if status == "completed":

                        usage = run_results.usage
                        input_tokens = usage.prompt_tokens if hasattr(usage, "prompt_tokens") else 0
                        output_tokens = usage.completion_tokens if hasattr(usage, "completion_tokens") else 0
                        total_tokens = input_tokens + output_tokens
                        print("Input:", input_tokens, "Output:", output_tokens, "Total:", total_tokens)

                        reports_manager.report_performance(**{
                        'service': 'openai',
                        'end_point': 'MultiModalAnalysis',
                        'data_point': 'enrich_social_media_profile',
                        'type': 'tokens_usage',
                        'task': str(kwargs.get('uuid')),
                        'run_id': kwargs.get('run_id'),
                        'input_tokens':input_tokens,
                        'output_tokens': total_tokens,
                        'total_tokens': total_tokens,
                        'critical': False,
                        'timestamp': time.time()
                         })

                        reports_manager.report_performance(**{
                        'service': 'openai',
                        'end_point': 'MultiModalAnalysis',
                        'data_point': 'enrich_social_media_profile',
                        'type': 'retrieve_from_threads_completed',
                        'task': str(kwargs.get('uuid')),
                        'run_id': kwargs.get('run_id'),
                        'critical': False,
                        'timestamp': time.time()
                         })
                    
                        break
                    elif status=='failed' and run_results.last_error.code=='rate_limit_exceeded':
                        reports_manager.report_performance(**{
                        'service': 'openai',
                        'end_point': 'MultiModalAnalysis',
                        'data_point': 'enrich_social_media_profile',
                        'type': 'rate_limit_exceeded_for_api_key',
                        'task': str(kwargs.get('uuid')),
                        'run_id': kwargs.get('run_id'),
                        'critical': True,
                        'timestamp': time.time()
                            })
                        return False

                messages = bot.beta.threads.messages.list(thread_id=thread_id)
                assistant_messages = [
                    message.content for message in messages.data if message.role == "assistant"
                ]
                # import traceback
                # print(traceback.format_exc())       
                if assistant_messages:
                    end_time = time.time()
                    reports_manager.report_performance(**{
                    'service': 'openai',
                    'end_point': 'MultiModalAnalysis',
                    'data_point': 'enrich_social_media_profile',
                    'type': 'assistant_message_found_stopping_bot',
                    'task': str(kwargs.get('uuid')),
                    'run_id': kwargs.get('run_id'),
                    'assistant_response': assistant_messages,
                    'critical': False,
                    'timestamp': time.time(),
                    'end_time': end_time
                     })
                    return assistant_messages[0][0].text.value
                else:
                    reports_manager.report_performance(**{
                    'service': 'openai',
                    'end_point': 'MultiModalAnalysis',
                    'data_point': 'enrich_social_media_profile',
                    'type': 'got_no_response_from_assistant_failed',
                    'task': str(kwargs.get('uuid')),
                    'run_id': kwargs.get('run_id'),
                    'critical': True,
                    'timestamp': time.time()
                        })
                    return ["No response from the assistant."]
                
            except Exception as e:
                reports_manager.report_performance(**{
                    'service': 'openai',
                    'end_point': 'MultiModalAnalysis',
                    'data_point': 'enrich_social_media_profile',
                    'type': 'encountered_error',
                    'task': str(kwargs.get('uuid')),
                    'run_id': kwargs.get('run_id'),
                    'string': {'name': type(e).__name__, 'args': str(e)},
                    'traceback': traceback.format_exc(),
                    'critical': True,
                    'timestamp': time.time()
                })
                print(f"Error: {e}")
                # import traceback
                # print(traceback.format_exc())
                return None
            
        # Example usage
        # Example usage

