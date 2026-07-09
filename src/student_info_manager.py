import json
import os
import datetime
from config import Config
from src.logging_config import setup_logging

logger = setup_logging()

class StudentInfoManager:
    REQUIRED_FIELDS = [
        "province",
        "score",
        "rank",
        "subjects",
        "family_background",
        "budget",
        "major_preference",
        "city_preference",
        "employment_tendency",
        "graduate_study",
        "civil_service",
        "study_abroad"
    ]
    
    def __init__(self):
        self.info_file = Config.STUDENT_INFO_FILE
        self.student_info = self._load_info()
    
    def _load_info(self):
        if not os.path.exists(self.info_file):
            logger.info(f"Student info file not found: {self.info_file}, creating new")
            return self._create_empty_info()
        
        try:
            with open(self.info_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                logger.info(f"Student info loaded successfully")
                return data
        except json.JSONDecodeError:
            logger.error(f"Failed to load student info: invalid JSON, creating new")
            return self._create_empty_info()
        except Exception as e:
            logger.error(f"Failed to load student info: {str(e)}, creating new")
            return self._create_empty_info()
    
    def _create_empty_info(self):
        return {
            "basic_info": {},
            "preferences": {},
            "career_planning": {},
            "family_background": {},
            "recommendations": [],
            "last_updated": None
        }
    
    def save_info(self):
        self.student_info["last_updated"] = datetime.datetime.now().isoformat()
        
        try:
            os.makedirs(os.path.dirname(self.info_file), exist_ok=True)
            with open(self.info_file, "w", encoding="utf-8") as f:
                json.dump(self.student_info, f, ensure_ascii=False, indent=2)
            logger.info(f"Student info saved successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to save student info: {str(e)}")
            return False
    
    def update_basic_info(self, key, value):
        self.student_info["basic_info"][key] = value
        logger.info(f"Updated basic info: {key} = {value}")
    
    def update_preferences(self, key, value):
        self.student_info["preferences"][key] = value
        logger.info(f"Updated preferences: {key} = {value}")
    
    def update_career_planning(self, key, value):
        self.student_info["career_planning"][key] = value
        logger.info(f"Updated career planning: {key} = {value}")
    
    def update_family_background(self, key, value):
        self.student_info["family_background"][key] = value
        logger.info(f"Updated family background: {key} = {value}")
    
    def update_from_conversation_manager(self, user_info):
        if user_info.get("basic"):
            for k, v in user_info["basic"].items():
                self.update_basic_info(k, v)
        
        if user_info.get("preferences"):
            for k, v in user_info["preferences"].items():
                self.update_preferences(k, v)
        
        if user_info.get("career_planning"):
            for k, v in user_info["career_planning"].items():
                self.update_career_planning(k, v)
        
        if user_info.get("family_background"):
            for k, v in user_info["family_background"].items():
                self.update_family_background(k, v)
        
        self.save_info()
    
    def has_basic_info(self):
        basic = self.student_info.get("basic_info", {})
        return len(basic) > 0
    
    def has_recommendations(self):
        recommendations = self.student_info.get("recommendations", [])
        return len(recommendations) > 0
    
    def get_missing_fields(self):
        all_info = {
            **self.student_info.get("basic_info", {}),
            **self.student_info.get("preferences", {}),
            **self.student_info.get("career_planning", {}),
            **self.student_info.get("family_background", {})
        }
        
        missing = [field for field in self.REQUIRED_FIELDS if field not in all_info or not all_info[field]]
        return missing
    
    def set_recommendations(self, recommendations):
        self.student_info["recommendations"] = recommendations
        logger.info(f"Set {len(recommendations)} recommendations")
        self.save_info()
    
    def get_recommendations(self):
        return self.student_info.get("recommendations", [])
    
    def get_info_for_prompt(self):
        info_parts = []
        
        if self.student_info.get("basic_info"):
            info_parts.append("基本信息：")
            for k, v in self.student_info["basic_info"].items():
                info_parts.append(f"  {k}: {v}")
        
        if self.student_info.get("preferences"):
            info_parts.append("偏好信息：")
            for k, v in self.student_info["preferences"].items():
                info_parts.append(f"  {k}: {v}")
        
        if self.student_info.get("career_planning"):
            info_parts.append("职业规划：")
            for k, v in self.student_info["career_planning"].items():
                info_parts.append(f"  {k}: {v}")
        
        if self.student_info.get("family_background"):
            info_parts.append("家庭背景：")
            for k, v in self.student_info["family_background"].items():
                info_parts.append(f"  {k}: {v}")
        
        if self.student_info.get("recommendations"):
            info_parts.append("推荐院校：")
            for rec in self.student_info["recommendations"]:
                info_parts.append(f"  - {rec}")
        
        return "\n".join(info_parts) if info_parts else "尚未收集到考生信息"
    
    def get_conversation_state(self):
        has_basic = self.has_basic_info()
        has_recs = self.has_recommendations()
        
        if not has_basic:
            return "collecting_info"
        elif has_basic and not has_recs:
            return "needs_recommendations"
        else:
            return "ready_for_questioning"