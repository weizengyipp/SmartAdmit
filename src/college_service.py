import json
import os
from config import Config
from src.logging_config import setup_logging

logger = setup_logging()

class CollegeService:
    def __init__(self):
        logger.info("Initializing CollegeService")
        self.colleges = []
        self._load_data()
    
    def _load_data(self):
        logger.info(f"Loading college data from: {Config.COLLEGE_DATA_PATH}")
        try:
            with open(Config.COLLEGE_DATA_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.colleges = data.get("colleges", [])
            logger.info(f"Loaded {len(self.colleges)} colleges from {Config.COLLEGE_DATA_PATH}")
        except FileNotFoundError:
            logger.error(f"College data file not found: {Config.COLLEGE_DATA_PATH}")
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse college data JSON: {str(e)}")
        except Exception as e:
            logger.error(f"Failed to load college data: {str(e)}")
    
    def get_all_colleges(self):
        return self.colleges
    
    def search_by_name(self, name):
        logger.debug(f"search_by_name called with: {name}")
        name = name.lower()
        results = [c for c in self.colleges if name in c.get("name", "").lower() or name in c.get("short_name", "").lower()]
        logger.debug(f"search_by_name returned {len(results)} results")
        return results
    
    def search_by_city(self, city):
        logger.debug(f"search_by_city called with: {city}")
        city = city.lower()
        results = [c for c in self.colleges if city in c.get("city", "").lower()]
        logger.debug(f"search_by_city returned {len(results)} results")
        return results
    
    def search_by_type(self, type_name):
        logger.debug(f"search_by_type called with: {type_name}")
        type_name = type_name.lower()
        results = [c for c in self.colleges if type_name in c.get("type", "").lower()]
        logger.debug(f"search_by_type returned {len(results)} results")
        return results
    
    def search_by_tags(self, tags):
        logger.debug(f"search_by_tags called with: {tags}")
        if not isinstance(tags, list):
            tags = [tags]
        tag_set = set(t.lower() for t in tags)
        results = [c for c in self.colleges if tag_set.intersection(c.get("tags", []))]
        logger.debug(f"search_by_tags returned {len(results)} results")
        return results
    
    def get_college_by_id(self, college_id):
        logger.debug(f"get_college_by_id called with: {college_id}")
        for c in self.colleges:
            if c.get("id") == college_id:
                logger.debug(f"get_college_by_id found: {c.get('name')}")
                return c
        logger.debug(f"get_college_by_id not found: {college_id}")
        return None
    
    def get_matching_colleges(self, filters):
        logger.debug(f"get_matching_colleges called with filters: {filters}")
        results = self.colleges
        
        if "city" in filters:
            results = [c for c in results if filters["city"].lower() in c.get("city", "").lower()]
            logger.debug(f"After city filter: {len(results)} colleges")
        
        if "type" in filters:
            results = [c for c in results if filters["type"].lower() in c.get("type", "").lower()]
            logger.debug(f"After type filter: {len(results)} colleges")
        
        if "tags" in filters:
            tag_set = set(t.lower() for t in filters["tags"])
            results = [c for c in results if tag_set.intersection(c.get("tags", []))]
            logger.debug(f"After tags filter: {len(results)} colleges")
        
        if "major" in filters:
            major = filters["major"].lower()
            results = [c for c in results if any(major in m.get("name", "").lower() for m in c.get("strong_majors", []))]
            logger.debug(f"After major filter: {len(results)} colleges")
        
        logger.debug(f"get_matching_colleges returned {len(results)} results")
        return results
    
    def get_college_summary(self, college):
        if not college:
            return ""
        
        return {
            "name": college.get("name"),
            "short_name": college.get("short_name"),
            "type": college.get("type"),
            "city": college.get("city"),
            "tags": college.get("tags", []),
            "strong_majors": [m.get("name") for m in college.get("strong_majors", [])],
            "highlights": college.get("highlights", []),
            "employment": college.get("employment", {}),
            "warnings": college.get("warnings", [])
        }
    
    def get_colleges_for_prompt(self, colleges):
        summaries = []
        for college in colleges[:5]:
            summary = self.get_college_summary(college)
            summaries.append(summary)
        logger.debug(f"get_colleges_for_prompt prepared {len(summaries)} college summaries")
        return json.dumps(summaries, ensure_ascii=False, indent=2)