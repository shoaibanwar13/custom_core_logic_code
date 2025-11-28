from base.storage_sense import Saver
from services.reports_manager.manager import Manager


class Gemini:
    def __init__(self):
        self.task = {}
        super().__init__()

        
        self.end_point = "user_info"
        self.data_point = ""
        self.task = {}
        self.reporter=Manager()
        self.storage_sense = Saver()
        self.storage_sense.service = "instagram"
        self.storage_sense.userId = "hamza"
    def run_bot(self, task):
        
        from services.gemini.end_points import EndPoints
        e=EndPoints()
        e.reporter=self.reporter
        resp=e.get_required_data_point(**task)
        return resp
task={
        "service":"gemini",
        "end_point":"Text_Generation",
        "data_point":"names_and_generated_data",
        "add_data":{
            "prompt":"",
            "api_key":"<gemini-API-key>",
        },
}

task={
        "service":"gemini",
        "end_point":"MultiModalAnalysis",
        "data_point":"analyze_content",
        "add_data":{
            "text":"",
            "image_paths":[],
            "api_key":"<gemini-API-key>",
        },
}
# g=Gemini()
# g.run_bot(task)