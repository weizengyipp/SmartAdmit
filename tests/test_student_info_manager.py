import os
import sys
import json
import unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.student_info_manager import StudentInfoManager

class TestStudentInfoManager(unittest.TestCase):
    def _get_manager(self, test_file):
        with patch('src.student_info_manager.Config.STUDENT_INFO_FILE', test_file):
            if os.path.exists(test_file):
                os.remove(test_file)
            manager = StudentInfoManager()
        return manager
    
    def _cleanup(self, test_file):
        if os.path.exists(test_file):
            os.remove(test_file)
    
    def test_initial_empty(self):
        test_file = "data/test_empty.json"
        with patch('src.student_info_manager.Config.STUDENT_INFO_FILE', test_file):
            if os.path.exists(test_file):
                os.remove(test_file)
            manager = StudentInfoManager()
            
            self.assertEqual(manager.get_conversation_state(), "collecting_info")
            self.assertFalse(manager.has_basic_info())
            self.assertFalse(manager.has_recommendations())
            self.assertEqual(len(manager.get_missing_fields()), 12)
        
        self._cleanup(test_file)
    
    def test_update_basic_info(self):
        test_file = "data/test_update.json"
        with patch('src.student_info_manager.Config.STUDENT_INFO_FILE', test_file):
            if os.path.exists(test_file):
                os.remove(test_file)
            manager = StudentInfoManager()
            
            manager.update_basic_info("province", "山东省")
            manager.update_basic_info("score", "650")
            manager.update_basic_info("rank", "5000")
            manager.save_info()
            
            self.assertTrue(manager.has_basic_info())
            self.assertEqual(manager.student_info["basic_info"]["province"], "山东省")
            self.assertEqual(manager.student_info["basic_info"]["score"], "650")
            self.assertEqual(manager.student_info["basic_info"]["rank"], "5000")
        
        self._cleanup(test_file)
    
    def test_get_missing_fields(self):
        test_file = "data/test_missing.json"
        with patch('src.student_info_manager.Config.STUDENT_INFO_FILE', test_file):
            if os.path.exists(test_file):
                os.remove(test_file)
            manager = StudentInfoManager()
            
            manager.update_basic_info("province", "山东省")
            manager.update_basic_info("score", "650")
            
            missing = manager.get_missing_fields()
            self.assertIn("rank", missing)
            self.assertIn("subjects", missing)
            self.assertNotIn("province", missing)
            self.assertNotIn("score", missing)
        
        self._cleanup(test_file)
    
    def test_set_recommendations(self):
        test_file = "data/test_recs.json"
        with patch('src.student_info_manager.Config.STUDENT_INFO_FILE', test_file):
            if os.path.exists(test_file):
                os.remove(test_file)
            manager = StudentInfoManager()
            
            recommendations = ["冲刺-北京大学", "稳妥-山东大学", "保底-山东科技大学"]
            manager.set_recommendations(recommendations)
            
            self.assertTrue(manager.has_recommendations())
            self.assertEqual(len(manager.get_recommendations()), 3)
            self.assertIn("冲刺-北京大学", manager.get_recommendations())
        
        self._cleanup(test_file)
    
    def test_get_conversation_state(self):
        test_file = "data/test_state.json"
        with patch('src.student_info_manager.Config.STUDENT_INFO_FILE', test_file):
            if os.path.exists(test_file):
                os.remove(test_file)
            
            manager = StudentInfoManager()
            
            self.assertEqual(manager.get_conversation_state(), "collecting_info")
            
            manager.update_basic_info("province", "山东省")
            manager.save_info()
            self.assertEqual(manager.get_conversation_state(), "needs_recommendations")
            
            manager.update_basic_info("score", "650")
            manager.update_basic_info("rank", "5000")
            manager.update_basic_info("subjects", "物理化学")
            manager.update_preferences("major_preference", "计算机")
            manager.update_preferences("city_preference", "北京")
            manager.update_career_planning("employment_tendency", "互联网")
            manager.update_career_planning("graduate_study", "是")
            manager.update_career_planning("civil_service", "否")
            manager.update_career_planning("study_abroad", "否")
            manager.update_family_background("family_background", "普通")
            manager.update_family_background("budget", "中等")
            manager.save_info()
            
            self.assertEqual(manager.get_conversation_state(), "needs_recommendations")
            
            manager.set_recommendations(["冲刺-北京大学"])
            self.assertEqual(manager.get_conversation_state(), "ready_for_questioning")
        
        self._cleanup(test_file)
    
    def test_update_from_conversation_manager(self):
        test_file = "data/test_update_from_cm.json"
        with patch('src.student_info_manager.Config.STUDENT_INFO_FILE', test_file):
            if os.path.exists(test_file):
                os.remove(test_file)
            manager = StudentInfoManager()
            
            user_info = {
                "basic": {"province": "山东省", "score": "650"},
                "preferences": {"major_preference": "计算机", "city_preference": "北京"},
                "career_planning": {"graduate_study": "是", "civil_service": "否"},
                "family_background": {"family_background": "普通"}
            }
            
            manager.update_from_conversation_manager(user_info)
            
            self.assertEqual(manager.student_info["basic_info"]["province"], "山东省")
            self.assertEqual(manager.student_info["preferences"]["major_preference"], "计算机")
            self.assertEqual(manager.student_info["career_planning"]["graduate_study"], "是")
            self.assertEqual(manager.student_info["family_background"]["family_background"], "普通")
        
        self._cleanup(test_file)
    
    def test_get_info_for_prompt(self):
        test_file = "data/test_prompt.json"
        with patch('src.student_info_manager.Config.STUDENT_INFO_FILE', test_file):
            if os.path.exists(test_file):
                os.remove(test_file)
            manager = StudentInfoManager()
            
            manager.update_basic_info("province", "山东省")
            manager.update_basic_info("score", "650")
            manager.update_preferences("major_preference", "计算机")
            
            prompt_info = manager.get_info_for_prompt()
            
            self.assertIn("山东省", prompt_info)
            self.assertIn("650", prompt_info)
            self.assertIn("计算机", prompt_info)
            self.assertIn("基本信息", prompt_info)
            self.assertIn("偏好信息", prompt_info)
        
        self._cleanup(test_file)

if __name__ == "__main__":
    unittest.main()