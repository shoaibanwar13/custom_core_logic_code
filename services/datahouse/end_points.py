import os
import json
import time
from services.instagram.parsers import Parser
from base.storage_sense import Saver
from base.request_maker import Request
from django.conf import settings
from base.datahouse_client import DataHouseClient
import random
import pandas as pd
class EndPoints:
    def __init__(self):
       
        self.make_request=''
        self.request_maker=Request()
        self.retrieve = self.retrieve(self)  # pass reference to parent
 
        self.storage_sense=Saver()
      
        
    def get_required_data_point(self,**kwargs):
        #self.output.write('Fetching Data for the End-Point'+kwargs.get('end_point')+'data_point'+kwargs.get('data_point'))
        end_point=getattr(self,kwargs.get('end_point'))
        data_point=getattr(end_point,kwargs.get('data_point'))
       
        return data_point(**kwargs)
    
    def internal_get_required_data_point(self,**kwargs):
    
        end_point=getattr(self,kwargs.get('end_point'))
        data_point=getattr(end_point,kwargs.get('data_point'))
        return data_point(**kwargs)

    class update: 
        def __init__(self):
            self.request_maker=Request()                                                  
        def send_update_to_client(self,**kwargs):
                add_data=kwargs.get('add_data')                              
                add_data=kwargs.get('add_data')
                if add_data.get('data_source'):
                    data_source=add_data.get('data_source')
                    print(data_source)
                    for source in data_source:
                        results=[]
                        s=Saver()   
                        keys=[]                    
                        if source['type']=='task':
                            exclude_blocks=s.get_consumed_blocks(id=kwargs.get('uuid'))
                            resp=s.read_task_outputs(exclude_blocks=exclude_blocks,uuid=source.get('identifier'),keys=True,block_name=source.get('block_name'),size=1000)                                                 
                            for key, value in resp.items():
                                
                                for row in value:
                                    if row.get('service')=='task_manager':
                                         print('tm log out ign')
                                         continue
                                    row.update({'task_uuid':source.get('identifier')})
                                    
                                    results.append(row)   
                                keys.append(key) 
                            if len(results)>1:
                                from base.request_maker import Request
                                r=Request()
                                r.task_id=kwargs.get('uuid')
                                r.run_id=kwargs.get('run_id')
                                import uuid
                            
                                r.initialize_request_session()
                                import pandas as pd
                                df=pd.DataFrame(results)
                                df.fillna(False,inplace=True)
                                print(add_data.get('datahouse_url'))
                                url=add_data.get('datahouse_url')
                                results=EndPoints.update().convert_timestamps(df)
                                results=df.to_dict(orient='records')
                                for row in results:
                                    try:
                                          json.dumps(row)
                                    except Exception as e:
                                         print(e)
                                         print(row.keys())
                                resp=r.make_request(end_point='audience',data_point='send_update_to_client',url=url,r_type='post',payload=json.dumps({'method':'create','data':results,'task_uuid':source.get('identifier')}))
                                if resp['status']=='error':
                                    print('Failed to send update to client. Client is Offline Most Likely or wrong url')
                                else:
                                    for key in keys:
                                        s.add_output_block_to_consumed(kwargs.get('uuid'),key)

        def send_update_to_client_latest(self, **kwargs):
            add_data = kwargs.get('add_data')
            if not add_data or not add_data.get('data_source'):
                return False
            
            data_source = add_data.get('data_source')
            all_logs = []  # Collect logs from all sources

            for source in data_source:
                results = []
                s = Saver()
                s.file_extension='.csv'
                keys = []

                if source['type'] == 'task':
                    exclude_blocks = s.get_consumed_blocks(id=kwargs.get('uuid'))
                    resp = s.read_task_outputs(
                        exclude_blocks=exclude_blocks,
                        uuid=source.get('identifier'),
                        keys=True,
                        block_name=source.get('block_name'),
                        size=1000
                    )

                    for key, value in resp.items():
                        
                        for row in value:
                            if row.get('service') == 'task_manager':
                                print('tm log out ign')
                                continue
                            row.update({
                                'task_uuid': source.get('identifier'),
                              
                            })
                            results.append(row)
                        keys.append(key.split('.')[0])

                    if len(results) >= 1:
                        from base.request_maker import Request
                        r = Request()
                        r.task_id = kwargs.get('uuid')
                        r.run_id = kwargs.get('run_id')
                        r.initialize_request_session()
                        r.session.headers.update({"Content-Type": "application/json"})

                        import pandas as pd
                        df = pd.DataFrame(results)
                        df.fillna(False, inplace=True)

                        url = kwargs.get('add_data', {}).get('client_url', False)
                        if not url:
                            return False

                        results = EndPoints.update().convert_timestamps(df)
                        results = df.to_dict(orient='records')

                        # Send ALL results in one request
                        try:
                            payload = {
                                'method': 'create',
                                'data': results,  # all rows here
                                'task_uuid': source.get('identifier')
                            }

                            resp = r.make_request(
                                end_point='audience',
                                data_point='send_update_to_client',
                                url=url,
                                r_type='post',
                                payload=json.dumps(payload)
                            )
                            print(resp)
                        except Exception as e:
                            print(f"❌ Error sending update: {e}")

                    for key in keys:
                        s=Saver()
                        s.add_output_block_to_consumed(kwargs.get('uuid'), key)

            #                 folder_path = str(kwargs.get('run_id'))
            #                 log_data = {}
            #                 task = kwargs.get('uuid')

            #                 consumed_inputs = s.get_consumed_blocks(id=task)
            #                 resp = s.read_task_outputs_for_run_id(
            #                     uuid=task,
            #                     run_id=kwargs.get('run_id'),
            #                     exclude_blocks=consumed_inputs,
            #                     keys=True
            #                 )

            #                 consumed_inputs = []
            #                 for key, value in resp.items():
            #                     row = value[0]
            #                     run_id = row.get('run_id')

            #                     if run_id not in log_data:
            #                         log_data[run_id] = []
            #                     log_data[run_id].append(row)
            #                     consumed_inputs.append(key)

            #                 for id in consumed_inputs:
            #                     s.add_output_block_to_consumed(id=task, output_block=id)

            #                 for log_list in log_data.values():
            #                     all_logs.extend(log_list)

            # # ---- Metrics Calculation (Outside Loop) ----
            # logs = sorted(
            #     (log for log in all_logs if isinstance(log, dict) and "timestamp" in log),
            #     key=lambda x: x["timestamp"]
            # )

            # empty_count = 0
            # available_count = 0
            # partial_count = 0
            # total_input_tokens = 0
            # total_output_tokens = 0
            # unique_profiles = set()
            # total_response_time = 0

            # for row in logs:
            #     if row.get("type") == "succesfully_parsed_response_as_json":
            #         run_id = row.get("run_id")
            #         unique_profiles.add(run_id)

            #         filled = row.get("filled_fields", 0)
            #         empty = row.get("empty_fields", 0)
            #         response_time = row.get("response_time", 0)

            #         print("Run ID:", run_id)

            #         if filled == 0:
            #             empty_count += 1
            #         elif empty == 0:
            #             available_count += 1
            #         else:
            #             partial_count += 1

            #         try:
            #             total_output_tokens += int(row.get("output_tokens", 0))
            #             total_input_tokens += int(row.get("input_tokens", 0))
            #             total_response_time += float(response_time)
            #         except (ValueError, TypeError):
            #             pass

            # # ---- Reporting ----
            # from services.reports_manager.manager import Manager as reports_manager
            # reports_manager_instance = reports_manager()
            # reports_manager_instance.service = 'Openai'
            # reports_manager_instance.run_id = add_data.get('run_id')
            # reports_manager_instance.task_id = add_data.get('task_id')

            # reports_manager_instance.report_performance(**{
            #     'service': 'Openai',
            #     'end_point': 'enrichment',
            #     'data_point': 'data_enrichment',
            #     'type': 'enrichment_finished',
            #     'task': kwargs.get('uuid'),
            #     'run_id': kwargs.get('run_id'),
            #     'total_profiles': len(unique_profiles),
            #     'empty_available': empty_count,
            #     'available_count': available_count,
            #     'partial_count': partial_count,
            #     'total_response_time': total_response_time,
            #     'total_output_tokens': total_output_tokens,
            #     'total_input_tokens': total_input_tokens,
            #     'critical': False,
            #     'timestamp': time.time()
            # })

 
        def convert_timestamps(self,df):
                        import pandas as pd
                        import numpy as np
                        """
                        Converts timestamp columns in a pandas DataFrame to datetime format.

                        Args:
                            df (pd.DataFrame): The input DataFrame.

                        Returns:
                            pd.DataFrame: The DataFrame with timestamp columns converted to datetime.
                        """
                        for col in df.columns:
                                if col=='datetime' or col=='taken_at' or col=='device_timestamp' or col=='carousel_last_edited_at' or col =='created_time':
                                
                                    df[col] = df[col].astype(str) # Convert datetime to string in a vectorized manner

                        return df

    class retrieve: # Renamed from 'retr' for clarity and consistency
        def __init__(self,parent):
            # Initialize once in constructor
            self.client = DataHouseClient()
            self.parent = parent  # Can be used if needed


        def retrieve_from_datahouse1(self,**kwargs):

            add_data = kwargs.get('add_data', {})
            data_source = add_data.get('data_source', [])
            source = data_source[0]
            object_type = source.get('object_type')
            filter = source.get("filters")
            


        def retrieve_from_datahouse(self, **kwargs):



            """
            Retrieves data from the Aadml Data House using the DataHouseClient.
            Expected kwargs:
                - add_data: dictionary containing 'data_source' with 'object_type' and 'filters'.
            """
            add_data = kwargs.get('add_data', {})
            data_source = add_data.get('data_source', [])
            uuid = kwargs.get('uuid')
            
            self.client.base_url=add_data.get('datahouse_url')
            if not data_source:
                print("Error: No data_source provided for retrieve_from_datahouse.")
                return False
            

            # Assuming data_source is a list, and we're interested in the first item for now
            source_config = data_source[0]
            object_type = source_config.get('object_type')
            filters = source_config.get('filters', [])
            size = source_config.get('size', 30)
            lock_results = source_config.get('lock_results', False)
            lock_type = source_config.get('lock_type', False)
            provide_for_profile_analysis = source_config.get('provide_for_profile_analysis', False)

            if not object_type:
                print("Error: 'object_type' missing in data_source for retrieve_from_datahouse.")
                return False

            # Use the DataHouseClient instance from the parent EndPoints class
            retrieved_data = self.client.retrieve(
                object_type=object_type,
                filters=filters,
                size=size,
                lock_results=lock_results,
                lock_type=lock_type,
                provide_for_profile_analysis=provide_for_profile_analysis,
                ref_id=kwargs.get('ref_id'),
                uuid = kwargs.get("uuid")

            )

            if retrieved_data is not None and retrieved_data is not False:
                if not retrieved_data['data']:
                     return False
                for row in retrieved_data['data']:
                     row.update({'object_type':object_type})   
                s=Saver()
                print("blockkkkk",kwargs.get('add_data').get('block_name'))
                s.create_task_outputs(kwargs.get('uuid'),data=retrieved_data['data'],block_name=kwargs.get('add_data').get('block_name'))
                print(f"Successfully retrieved data from Data House for object_type: {object_type}")
                return retrieved_data
            else:
                print(f"Failed to retrieve data from Data House for object_type: {object_type}")
                return False                                            
                                            
