import os
import json
import time

from base.storage_sense import Saver
from services.reports_manager.manager import Manager as reports_manager
from services.gemini.run_bot import Gemini
import random
class EndPoints:
    def __init__(self):
        self.end_point=''
        self.data_point=''
        self.make_request=''
        self.request_maker=''
        self.database=''
        self.reports_manager=reports_manager()
        self.reports_manager.service='data_enricher'
     
       
        self.storage_sense=Saver()
    
        
    def get_required_data_point(self,**kwargs):
        #self.output.write('Fetching Data for the End-Point'+kwargs.get('end_point')+'data_point'+kwargs.get('data_point'))
        end_point=getattr(self,kwargs.get('end_point'))
        data_point=getattr(end_point,kwargs.get('data_point'))
       
        return data_point(self,**kwargs)
    
    def internal_get_required_data_point(self,**kwargs):
    
        end_point=getattr(self,kwargs.get('end_point'))
        data_point=getattr(end_point,kwargs.get('data_point'))
        return data_point(self,**kwargs)
    class enrich:
        def __init__(self):
            self.reports_manager=reports_manager()
            self.reports_manager.service='data_enricher'
            pass
        def enrich(self,**kwargs):
                self.reports_manager.task_id=kwargs.get('uuid')
                self.reports_manager.run_id=kwargs.get('run_id')
                
                add_data=kwargs.get('add_data')
                service=add_data.get('service')
                data_point=kwargs.get('data_point')
                
                              
                add_data=kwargs.get('add_data')
                if add_data.get('data_source'):
                    data_source=add_data.get('data_source')
                    service=add_data.get('service')
                    if service=='openai':
                        from services.openai.run_bot import OpenAi
                        client=OpenAi()
                        client.reporter=self.reports_manager
                    if service=='gemini':
                        from services.gemini.run_bot import Gemini
                        client=Gemini()
                        client.reporter=self.reports_manager
                    gpt_responses_count=0
                    partial_responses_count=0
                    complete_responses_count=0
                    exception_in_openai_api_count=0
                    empty_responses_count=0
                    missing_column_rows=0
                    total_rows=0
                    
                    s=Saver() 
                    for source in data_source:
                          
                        if source['type']=='data_house':
                            
                            from base.datahouse_client import DataHouseClient

                            url = kwargs.get('add_data', {}).get('datahouse_url', None)

                            d = DataHouseClient(url=url)  # Pass URL here
                            d.request_maker.task_id = kwargs.get('uuid')
                            d.request_maker.run_id = kwargs.get('run_id')
                           
                            inputs=d.retrieve(object_type=source['object_type'],lock_results=source['lock_results'],lock_type=source.get('lock_type'),size=source['size'],filters=source['filters'],**{'uuid':kwargs.get('uuid')})
                            total_rows=len(inputs)
                            print(inputs)
                            prompt=add_data.get('prompt')
                            prompt+='\n Return the output as dict with following keys '+','.join(add_data.get('output_column_names'))+' . Dont comment anything. Not even python'
                            
                            if inputs:
                                results = []
                                for row in inputs['data']:
                                   
                                    column_found = 0
                                    _prompt = prompt
                                    skip_row = False  # Flag to skip if any value is "False"

                                    for column in add_data.get('columns', []):
                                        if '|' in column:
                                            names = column.split('|')
                                            value_found = False

                                            for name in names:
                                                value = row.get(name)
                                                # Skip if value is None, empty, or string "False"
                                                if value and str(value).strip().lower() != "false":
                                                    _prompt = _prompt.replace('{' + column + '}', str(value))
                                                    value_found = True
                                                    break

                                            if not value_found:
                                                skip_row = True
                                                break

                                        else:
                                            value = row.get(column)
                                            if value and str(value).strip().lower() != "false":
                                                column_found += 1
                                                _prompt = _prompt.replace('{' + column + '}', str(value))
                                            else:
                                                skip_row = True
                                                
                                                break

                                    if skip_row:
                                        self.reports_manager.report_performance(**{
                                                    'service': 'data_enricher',
                                                    'end_point': 'enrich',
                                                    'data_point': 'enrich',
                                                    'type': 'skipped_due_to_false_value',
                                                    'task': kwargs.get('uuid'),
                                                    'row_data': row,
                                                    'critical': False,
                                                    'timestamp': time.time()
                                                })
                                        continue
                                    if not column_found==len(add_data.get('columns')):
                                        self.reports_manager.report_performance(**{'service':'data_enricher','end_point':'enrich','data_point':'enrich',
                                                'type':'row_missing_required_columns','task':str(kwargs['uuid']),'row':row, 
                                                })    
                                        missing_column_rows+=1 
                                        continue
                                    
                                    try:
                                        
                                        
                                        resp=client.run_bot({'end_point':'Text_Generation','data_point':'names_and_generated_data',
                                                        'add_data':{'api_key':add_data.get('api_key'),
                                                                    'prompt':_prompt,'task_id':str(kwargs['uuid']),'run_id':str(kwargs.get('run_id'))
                                                                    }
                                                                                                    
                                                        })
                                       
                                       
                                    except Exception as e:
                                        self.reports_manager.report_performance(**{'service':'data_enricher','end_point':'enrich','data_point':'enrich',
                                        'type':'exception','string':{'name':'Insufficient Funds','args':'API Key is either expired or low balance'},'task':str(kwargs['uuid']),'error':e,
                                        }) 
                                        raise Exception('Insufficient Funds')
                                        
                                    if resp:
                                        _=row.copy()
                                        _.update(resp)
                                        _.update({'object_type':'profile'})
                                
                                        results.append(_)
                                    else:
                                        s.create_task_failures(kwargs.get('uuid'),data=[row])
                                if len(results)==0:
                                    pass
                                else:       
                                    s.create_task_outputs(kwargs.get('uuid'),data=results,block_name=kwargs.get('add_data').get('block_name'))
                                #s.add_output_block_to_consumed(kwargs.get('uuid'),key)
                                      

                        else:
                            
                            if source['type']=='task':
                                exclude_blocks=s.get_consumed_blocks(id=kwargs.get('uuid'))
                                resp=s.read_task_outputs(exclude_blocks=exclude_blocks,uuid=source.get('identifier'),keys=True,block_name=source.get('block_name'))                            
                                print(resp)
                                print(source.get('identifier'))
                                print(source.get('block_name'))

                                prompt=add_data.get('prompt')
                                prompt+='\n Return the output as dict with following keys '+','.join(add_data.get('output_column_names'))+' . Dont comment anything. Not even python'
                                
                                for key, value in resp.items():
                                    total_rows+=1
                                    results=[]
                                    
                                    for row in value:
                                        column_found=0
                                        _prompt=prompt
                                        for column in add_data.get('columns'):
                                            if '|' in column:
                                                names=column.split('|')
                                                for name in names:
                                                    if row.get(name):
                                                        _prompt=_prompt.replace('{'+column+'}', row.get(name))
                                        
                                            elif row.get(column):
                                                column_found+=1
                                                _prompt=_prompt.replace('{'+column+'}', row.get(column))
                                            else:
                                               pass
                                        if not column_found==len(add_data.get('columns')):
                                            self.reports_manager.report_performance(**{'service':'data_enricher','end_point':'enrich','data_point':'enrich',
                                                    'type':'row_missing_required_columns','task':str(kwargs['uuid']),'row':row, 
                                                    })    
                                            missing_column_rows+=1 
                                            continue

                                        try:
                                            
                                            resp=client.run_bot({'end_point':'Text_Generation','data_point':'names_and_generated_data',
                                                            'add_data':{'api_key':add_data.get('api_key'),
                                                                        'prompt':_prompt,'task_id':str(kwargs['uuid']),'run_id':str(kwargs.get('run_id'))
                                                                        }
                                                                                                        
                                                            })
                                         
                                             
                                        except Exception as e:
                                            import traceback
                                            self.reports_manager.report_performance(**{'service':'data_enricher','end_point':'enrich','data_point':'enrich',
                                                    'type':'error','task':str(kwargs['uuid']),'error':e,'traceback':traceback.format_exc() 
                                                    })   
                                            
                                           
                                        if resp:
                                            _=row.copy()
                                            _.update(resp)
                                            _.update({'object_type':'profile'})
                                    
                                            results.append(_)
                                            gpt_responses_count+=1
                                            count=0
                                            for column in add_data.get('output_column_names'):
                                                if resp.get(column):
                                                    count+=1
                                            if count==0:
                                                empty_responses_count+=1
                                            if count%len(add_data.get('output_column_names'))==0:
                                                complete_responses_count+=1
                                           
                                            else:
                                                partial_responses_count+=1

                                            
                                                
                                            
                                        else:
                                            self.reports_manager.report_performance(**{'service':'data_enricher','end_point':'enrich','data_point':'enrich',
                                                    'type':'failed_to_enrich','task':str(kwargs['uuid'])
                                                    }) 
                                            exception_in_openai_api_count+=1
                                            s.create_task_failures(kwargs.get('uuid'),data=[row])
                                            
                                    s.create_task_outputs(kwargs.get('uuid'),data=results,block_name=kwargs.get('add_data').get('block_name'))
                                    s.add_output_block_to_consumed(kwargs.get('uuid'),key)
                                      

                self.reports_manager.report_performance(**{'service':'data_enricher','end_point':'enrich','data_point':'enrich',
                                                                        'type':'data_acquired','task':str(kwargs['uuid']),
                                                                        'total_rows':total_rows,
                                                                        'total_rows_with_missing_column':missing_column_rows,
                                                                        'total_responses_from_gpt':gpt_responses_count,
                                                                        'total_empty_responses':empty_responses_count,'total_partial_responses':partial_responses_count,
                                                                        'total_complete_responses':complete_responses_count,'exception_in_openai_api':exception_in_openai_api_count

                                                                        })   
                if kwargs.get('add_data',{}).get('save_to_googlesheet',False):
                    print('pushing to google sheet')
                    s=Saver()
                    block_name=''
                    if kwargs.get('add_data',{}).get('block_name'):
                        block_name=kwargs.get('add_data',{}).get('block_name','')
                    outputs=s.read_task_outputs(kwargs.get('uuid'),keys=False,block_name=block_name)
                    print('outputs read: total size:'+str(len(outputs)))
                    print('pushing to')
                    print(add_data.get('spreadsheet_url'))
                    s.push_data_frame_to_google_sheet(update=True,**{'spreadsheet_url':add_data.get('spreadsheet_url'),
                                                        'worksheet_name':add_data.get('worksheet_name'),
                                                        'data':outputs
                                                        
                                                        })
        def enrich_social_media_profile(self,**kwargs):
            self.reports_manager.task_id=kwargs.get('uuid')
            self.reports_manager.run_id=kwargs.get('run_id')
            add_data=kwargs.get('add_data')
            service=add_data.get('service')
            data_point=kwargs.get('data_point')
            
                            
            add_data=kwargs.get('add_data')
            if add_data.get('data_source'):
                data_source=add_data.get('data_source')
                if add_data.get('service')=='openai':
                    from services.openai.run_bot import OpenAi
                    client=OpenAi()
                for source in data_source:
                    if source['type']=='data_house':
                        self.reports_manager.report_performance(**{'service':'data_enricher','end_point':'enrich','data_point':'enrich_social_media_profile',
                                        'type':'source_type_is_datahouse','task':str(kwargs['uuid'])
                                        }) 
                        from base.datahouse_client import DataHouseClient
                        import urllib
                        import re
                        from base.downloader import Downloader
                        downloader=Downloader()
                        d=DataHouseClient()
                        d.request_maker.task_id=kwargs.get('uuid')
                        d.request_maker.run_id=kwargs.get('run_id')
                        d.base_url=kwargs.get('add_data',{}).get('datahouse_url')
                        self.reports_manager.report_performance(**{'service':'data_enricher','end_point':'enrich','data_point':'enrich_social_media_profile',
                                        'type':'making_request_to_datahouse','task':str(kwargs['uuid']) 
                                        }) 
                        inputs=d.retrieve(object_type=source['object_type'],lock_results=source.get('lock_results',False),lock_type=source.get('lock_type'),filters=source['filters'],size=source.get('size',None),provide_for_profile_analysis=True,**{'uuid':kwargs.get('uuid')})
                        
                        self.reports_manager.report_performance(**{'service':'data_enricher','end_point':'enrich','data_point':'enrich_social_media_profile',
                                        'type':'request_finished_inputs_retrieved','task':str(kwargs['uuid']) 
                                        }) 
                        self.reports_manager.report_performance(**{'service':'data_enricher','end_point':'enrich','data_point':'enrich_social_media_profile',
                                        'type':'length_of_inputs__'+str(len(inputs['data'])),'task':str(kwargs['uuid']) 
                                        }) 
                        if inputs:

                            
                            
                            self.reports_manager.report_performance(**{'service':'data_enricher','end_point':'enrich','data_point':'enrich_social_media_profile',
                                        'type':'length_of_inputs__'+str(len(inputs['data'])),'task':str(kwargs['uuid']) 
                                        })
                            self.reports_manager.report_performance(**{'service':'data_enricher','end_point':'enrich','data_point':'enrich_social_media_profile',
                                        'type':'checking_inputs_that_meet_profile_analysis_criterion','task':str(kwargs['uuid']) 
                                        }) 
                            for profile in inputs['data']:
                                self.reports_manager.report_performance(**{
                                        'service': 'data_enricher',
                                        'end_point': 'enrich',
                                        'data_point': 'enrich_social_media_profile',
                                        'type': 'profiles_found',
                                        'profile': profile.get('username'),
                                        'task': kwargs.get('uuid'),
                                        'run_id': kwargs.get('run_id'),
                                        'critical': False,
                                        'timestamp': time.time(),
                                        
                                    })
                                
                                medias=[]
                                texts=[]
                                posts=profile['posts']
                                if not posts:

                                    self.reports_manager.report_performance(**{
                                        'service': 'data_enricher',
                                        'end_point': 'enrich',
                                        'data_point': 'enrich_social_media_profile',
                                        'type': 'posts_not_found',
                                        'task': kwargs.get('uuid'),
                                        'run_id': kwargs.get('run_id'),
                                        'profile': profile.get('username'),
                                        'critical': False,
                                        'timestamp': time.time(),
                                        
                                    })
                                    
                                    print('profile doesnt have posts')
                                    continue

                                
                                
                                for post in profile.get('posts',[])[0:5]:

                                    if len(post['text'])>0:

                                        texts.append(post['text'])
                                    updated_medias = []
                                 
                                    for url in post.get('medias', []):
                                        cleaned_url = url.replace("\\", "/")
                                        parsed_url = urllib.parse.urlparse(cleaned_url)
                                                            
                                        cleaned_url = urllib.parse.urlunparse(parsed_url)
                                        cleaned_url = re.sub(r"(?<!:)/{2,}", "/", cleaned_url)
                                        local_path = downloader.download_media(media_type='image', link=cleaned_url,save_to_local_storage=True)
                                        if local_path:
                                            self.reports_manager.report_performance(**{
                                                'service': 'data_enricher',
                                                'end_point': 'enrich',
                                                'data_point': 'enrich_social_media_profile',
                                                'type': 'post_media_download',
                                                'task': kwargs.get('uuid'),
                                                'run_id': kwargs.get('run_id'),
                                                'profile': profile.get('username'),
                                                'media_path' : local_path,
                                                'critical': False,
                                                'timestamp': time.time(),
                                                
                                            })
                                            medias.append(local_path['local_storage_file_path'])
                                        else:
                                            self.reports_manager.report_performance(**{
                                                'service': 'data_enricher',
                                                'end_point': 'enrich',
                                                'data_point': 'enrich_social_media_profile',
                                                'type': 'failed_media_download',
                                                'task': kwargs.get('uuid'),
                                                'run_id': kwargs.get('run_id'),
                                                'profile': profile.get('username'),
                                                'media_path' : local_path,
                                                'critical': False,
                                                'timestamp': time.time(),
                                                
                                            })

                                    post.pop('medias')
                                        #post['medias'] = updated_medias 
                                if not texts and not medias:
                                    print('neither text nor media found')
                                    continue
                                if profile.get('profile_info',{}).get('profile_picture'):
                                    url=profile.get('profile_info',{}).get('profile_picture')
                                    cleaned_url = url.replace("\\", "/")
                                    parsed_url = urllib.parse.urlparse(cleaned_url)
                                                        
                                    cleaned_url = urllib.parse.urlunparse(parsed_url)
                                    cleaned_url = re.sub(r"(?<!:)/{2,}", "/", cleaned_url)
                                    local_path = downloader.download_media(media_type='image', link=cleaned_url,save_to_local_storage=True)
                                    if local_path:
                                        profile['profile_info']['profile_picture']=local_path
                                
                                task = {
                                'service':kwargs.get('add_data', {}).get('service', ''),
                                'end_point':'MultiModalAnalysis',
                                'data_point':'analyze_content',
                                "uuid":kwargs.get('uuid'),
                                "run_id":kwargs.get('run_id'),
                                "add_data":{
                                    "text": f"""{kwargs.get('add_data', {}).get('prompt', '')}""",
                                    "image_paths": medias,
                                    "api_key": kwargs.get('add_data', {}).get('api_key', '')
                                }
                            }
                                from services.openai.run_bot import OpenAi
                                client=OpenAi()
                                s=Saver()
                                self.reports_manager.report_performance(**{
                                                'service': 'data_enricher',
                                                'end_point': 'enrich',
                                                'data_point': 'enrich_social_media_profile',
                                                'type': 'start_openai_bot',
                                                'task': kwargs.get('uuid'),
                                                'run_id': kwargs.get('run_id'),
                                                'profile': profile.get('username'),
                                                'media_path' : local_path,
                                                'critical': False,
                                                'timestamp': time.time(),
                                                
                                            })
                        
                                resp=client.run_bot(task)
                                self.reports_manager.report_performance(**{'service':'data_enricher','end_point':'enrich','data_point':'enrich',
                                        'type':'parsing_bot_response','task':str(kwargs['uuid']),
                                        }) 
                                try:
                                    resp_dict = json.loads(resp)
                                    print(resp_dict)
                                    self.reports_manager.report_performance(**{
                                                'service': 'data_enricher',
                                                'end_point': 'enrich',
                                                'data_point': 'enrich_social_media_profile',
                                                'type': 'end_openai_bot',
                                                'task': kwargs.get('uuid'),
                                                'run_id': kwargs.get('run_id'),
                                                'profile': profile.get('username'),
                                                'final_response': resp_dict,
                                                'media_path' : local_path,
                                                'critical': False,
                                                'timestamp': time.time(),
                                                
                                            })
                                except Exception as e:
                                    import traceback
                                    reports_manager.report_performance(**{
                                        'service': 'data_enricher',
                                        'end_point': 'enrich',
                                        'data_point': 'enrich_social_media_profile',
                                        'type': 'error_in_parsing_bot_response',
                                        'task': str(kwargs.get('uuid')),
                                        'run_id': kwargs.get('run_id'),
                                        'string': {'name': type(e).__name__, 'args': str(e)},
                                        'traceback': traceback.format_exc(),
                                        'critical': True,
                                        'timestamp': time.time(),
                                        
                                    })
                                    dp_output= {
                                    'object_type':'output',
                                    'data':{
                                    'inputs':[{
                                        'profile_info':profile.get('profile_info'),
                                        'posts':profile.get('posts')
                                    }],
                                    'output':resp_dict
                                }}
                                    
                                    s.create_task_outputs(kwargs.get('uuid'),block_name='dp_output',data=dp_output)
                                    continue
                                profile_dict=resp_dict
                                profile_dict.update({'username':profile.get('profile_info')['username'],'object_type':'profile','service':profile.get('profile_info').get('service')})
                                dp_output= {
                                    'object_type':'output',
                                    'data':{
                                    'inputs':[{
                                        'profile_info':profile.get('profile_info'),
                                        'posts':profile.get('posts')
                                    }],
                                    'output':resp_dict
                                }}
                                s.create_task_outputs(kwargs.get('uuid'),data=profile_dict,block_name=kwargs.get('add_data').get('block_name'))
                                s.create_task_outputs(kwargs.get('uuid'),block_name='dp_output',data=dp_output)

        def compare(self,**kwargs):
            cleaned_data=[]
            data=kwargs.get('data')
            fields_to_compare=kwargs.get('add_data').get('fields_to_compare')
            for row in data:
                append=0
                for field in fields_to_compare:
                
                    if field['key'] in row.keys():
                        if field['value']==int:
                            if type(row[field['key']])==int:
                                append+=1
                                continue
                        elif type(field['value'])==bool:
                            if type(row[field['key']])==bool:
                                
                                if row[field['key']] ==field['value']:
                                    append+=1
                                    continue
                            elif len(row[field['key']])>0:
                                append+=1
                                continue
                       
                if append==len(fields_to_compare):
                   
                    cleaned_data.append(row)
            return cleaned_data
        def remove_columns(self,**kwargs):
            data=kwargs.get('data')
            after_removal_data=[]
            columns_to_remove=kwargs.get('add_data').get('columns_to_remove',[])
            for row in data:
                for column in columns_to_remove:
                    row.pop(column,None)
                after_removal_data.append(row)
            return after_removal_data
        def remove_duplicates(self,**kwargs):
            data=kwargs.get('data')
            
            import pandas as pd
            df=pd.DataFrame.from_records(data).fillna(0)
            df.drop_duplicates(keep='last',inplace=True)
            return df.to_dict(orient='records')
        def check_for_presence_of_and_remove(self,**kwargs):
            final_data=[]
            data=kwargs.get('data')
            after_removal_data=[]
            check_for_presence_of=kwargs.get('add_data').get('check_for_presence_of',[])
            remove=False
            for row in data:             
                for check in check_for_presence_of:
                    key=check['key']
                    value=check['value']
                   
                    if value in row.get(key,''):
                        remove=True
                        break
                    else:
                        remove=False
                if remove:
                    pass
                else:
                    final_data.append(row)
            return final_data
                    
                        


    class Instagram:
        def __init__(self):
            pass
        def clean_user_followers(self,**kwargs):
            data_source=kwargs.get('add_data').get('data_source')
            outputs=[]
            for source in data_source:
                s=Saver()
                if source['type']=='storage_block':
                    
                    data=s.read_data_from_storage_block('users.'+source['identifier']+'.followers','instagram')
                elif source['type']=='task':
                    exclude_blocks=s.get_consumed_blocks(id=kwargs.get('uuid'))

                    resp=s.open_blocks_from_task_output(source['identifier'],exclude_blocks)
                    for key, value in resp.items():

                        k=kwargs.copy()
                        data=value
                        k.update({'data_point':'remove_columns','end_point':'Clean','data':data,'add_data':{'columns_to_remove':['last_scraped_at']}})
                        after_removed_column_data=self.internal_get_required_data_point(**k)
                        
                        outputs.append({'name':'uncleaned_data','data':data})
                        outputs.append({'name':'after_removed_columns','data':after_removed_column_data})
                        k=kwargs.copy()
                        k.update({'data_point':'check_for_presence_of_and_remove','end_point':'Clean','data':data})
                        check_for_presence_of=self.internal_get_required_data_point(**k)
                        outputs.append({'name':'check_for_presence_of','data':check_for_presence_of})
                        k=kwargs.copy()
                        k.update({'data_point':'compare','end_point':'Clean','data':check_for_presence_of})
                        compared_data=self.internal_get_required_data_point(**k)
                        k=kwargs.copy()
                        k.update({'data_point':'remove_duplicates','end_point':'Clean','data':compared_data})
                        duplicates_removed_data=self.internal_get_required_data_point(**k)
                        outputs.append({'name':'removed_duplicates','data':duplicates_removed_data})
                        
                        outputs.append({'name':'cleaned_data','data':duplicates_removed_data})
                        if kwargs.get('add_data',{}).get('save_to_googlesheet',False):
                            for output in outputs:

                                s.push_data_frame_to_google_sheet(**{'spreadsheet_url':'https://docs.google.com/spreadsheets/d/1wTVLDWlmfTTnkrltx1iBUppJ5J_9EBYuCVXa59mhaVM/edit?gid=0#gid=0',
                                                                'worksheet_name':output['name'],
                                                                'data':output['data']
                                                                
                                                                })
                        else:
                            address='.tasks.'+str(kwargs.get('uuid'))+'.outputs'
                            service='deep_stuff'
                            s.create_task_outputs(kwargs.get('uuid'),data=duplicates_removed_data)
                            
                        s.add_output_block_to_consumed(kwargs.get('uuid'),key)
                        #s.write_data_to_storage_block(address,service,duplicates_removed_data)
           
            
        