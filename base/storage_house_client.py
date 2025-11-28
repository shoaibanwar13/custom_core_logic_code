
class StorageHouseClient:
    def __init__(self):
        from django.conf import settings

        self.storage_house_url=settings.STORAGE_HOUSE_URL
    def save_to_storage_house(self,media_type,bucket_name,base64_text):

            from django.conf import settings
            from base.request_maker import Request
            url=self.storage_house_url
            r=Request()
            r.initialize_request_session()
            # r.task_id=self.reporter.task_id
            # r.run_id=self.reporter.run_id
            resp=r.make_request(end_point='storage_house_client',data_point='save_to_storage_house',url=url,r_type='post',_json={'file_data':base64_text,'bucket_name':bucket_name,'media_type':media_type})
            if resp and resp['status']=='success':
                data=resp['data']
                return data['file_path']
        
        
            
            return False
    'media\\screenshots/3380c603-b262-4863-b076-6bf8bf6f1560.jpg'