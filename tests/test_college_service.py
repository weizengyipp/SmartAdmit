import os
import sys
import json
import unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.college_service import CollegeService

class TestCollegeService(unittest.TestCase):
    def setUp(self):
        self.test_data = {
            "colleges": [
                {
                    "id": "C0001",
                    "name": "北京大学",
                    "short_name": "北大",
                    "type": "综合类",
                    "city": "北京",
                    "province": "北京",
                    "tags": ["双一流", "985", "211"],
                    "rank": 1,
                    "strong_majors": [
                        {"name": "计算机科学与技术", "discipline_rating": "A+"},
                        {"name": "物理学", "discipline_rating": "A+"}
                    ],
                    "description": "中国顶尖综合性研究型大学",
                    "highlights": ["科研实力雄厚", "师资力量顶尖"],
                    "employment": {
                        "employment_rate": "98%",
                        "main_sectors": ["互联网", "金融"],
                        "average_salary": "较高",
                        "further_study_rate": "60%"
                    },
                    "warnings": ["学习压力较大", "北京生活成本高"]
                },
                {
                    "id": "C0002",
                    "name": "清华大学",
                    "short_name": "清华",
                    "type": "综合类",
                    "city": "北京",
                    "province": "北京",
                    "tags": ["双一流", "985", "211"],
                    "rank": 2,
                    "strong_majors": [
                        {"name": "电气工程", "discipline_rating": "A+"},
                        {"name": "计算机科学与技术", "discipline_rating": "A+"}
                    ],
                    "description": "中国顶尖理工科大学",
                    "highlights": ["工程实力强", "科研平台好"],
                    "employment": {
                        "employment_rate": "99%",
                        "main_sectors": ["互联网", "制造业"],
                        "average_salary": "高",
                        "further_study_rate": "65%"
                    },
                    "warnings": ["课业负担重"]
                }
            ]
        }
    
    @patch("src.college_service.Config.COLLEGE_DATA_PATH", new="tests/test_colleges.json")
    def test_load_data(self):
        with open("tests/test_colleges.json", "w", encoding="utf-8") as f:
            json.dump(self.test_data, f, ensure_ascii=False)
        
        service = CollegeService()
        self.assertEqual(len(service.colleges), 2)
        
        os.remove("tests/test_colleges.json")
    
    @patch("src.college_service.Config.COLLEGE_DATA_PATH", new="tests/test_colleges.json")
    def test_search_by_name(self):
        with open("tests/test_colleges.json", "w", encoding="utf-8") as f:
            json.dump(self.test_data, f, ensure_ascii=False)
        
        service = CollegeService()
        
        results = service.search_by_name("北京大学")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["name"], "北京大学")
        
        results = service.search_by_name("北大")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["short_name"], "北大")
        
        os.remove("tests/test_colleges.json")
    
    @patch("src.college_service.Config.COLLEGE_DATA_PATH", new="tests/test_colleges.json")
    def test_search_by_city(self):
        with open("tests/test_colleges.json", "w", encoding="utf-8") as f:
            json.dump(self.test_data, f, ensure_ascii=False)
        
        service = CollegeService()
        
        results = service.search_by_city("北京")
        self.assertEqual(len(results), 2)
        
        os.remove("tests/test_colleges.json")
    
    @patch("src.college_service.Config.COLLEGE_DATA_PATH", new="tests/test_colleges.json")
    def test_search_by_tags(self):
        with open("tests/test_colleges.json", "w", encoding="utf-8") as f:
            json.dump(self.test_data, f, ensure_ascii=False)
        
        service = CollegeService()
        
        results = service.search_by_tags("985")
        self.assertEqual(len(results), 2)
        
        results = service.search_by_tags(["985", "211"])
        self.assertEqual(len(results), 2)
        
        os.remove("tests/test_colleges.json")
    
    @patch("src.college_service.Config.COLLEGE_DATA_PATH", new="tests/test_colleges.json")
    def test_get_college_by_id(self):
        with open("tests/test_colleges.json", "w", encoding="utf-8") as f:
            json.dump(self.test_data, f, ensure_ascii=False)
        
        service = CollegeService()
        
        college = service.get_college_by_id("C0001")
        self.assertIsNotNone(college)
        self.assertEqual(college["name"], "北京大学")
        
        college = service.get_college_by_id("C9999")
        self.assertIsNone(college)
        
        os.remove("tests/test_colleges.json")
    
    @patch("src.college_service.Config.COLLEGE_DATA_PATH", new="tests/test_colleges.json")
    def test_get_matching_colleges(self):
        with open("tests/test_colleges.json", "w", encoding="utf-8") as f:
            json.dump(self.test_data, f, ensure_ascii=False)
        
        service = CollegeService()
        
        results = service.get_matching_colleges({"city": "北京"})
        self.assertEqual(len(results), 2)
        
        results = service.get_matching_colleges({"city": "上海"})
        self.assertEqual(len(results), 0)
        
        results = service.get_matching_colleges({"major": "计算机"})
        self.assertEqual(len(results), 2)
        
        os.remove("tests/test_colleges.json")
    
    def test_get_college_summary(self):
        college = self.test_data["colleges"][0]
        service = CollegeService()
        
        summary = service.get_college_summary(college)
        
        self.assertEqual(summary["name"], "北京大学")
        self.assertEqual(summary["short_name"], "北大")
        self.assertEqual(summary["type"], "综合类")
        self.assertEqual(summary["city"], "北京")
        self.assertIn("985", summary["tags"])
        self.assertIn("计算机科学与技术", summary["strong_majors"])
        self.assertIn("科研实力雄厚", summary["highlights"])
        self.assertEqual(summary["employment"]["employment_rate"], "98%")
        self.assertIn("学习压力较大", summary["warnings"])
    
    def test_get_college_summary_empty(self):
        service = CollegeService()
        result = service.get_college_summary(None)
        self.assertEqual(result, "")

if __name__ == "__main__":
    unittest.main()