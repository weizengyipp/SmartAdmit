import os
import sys
import unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.conversation_manager import ConversationManager

class TestConversationManager(unittest.TestCase):
    def setUp(self):
        self.mock_colleges = [
            {
                "id": "C0001",
                "name": "北京大学",
                "short_name": "北大",
                "type": "综合类",
                "city": "北京",
                "tags": ["985", "211"],
                "strong_majors": [{"name": "计算机科学与技术"}],
                "highlights": ["科研实力雄厚"],
                "employment": {"employment_rate": "98%"},
                "warnings": ["学习压力较大"]
            }
        ]
    
    @patch("src.conversation_manager.LLMClient")
    @patch("src.conversation_manager.CollegeService")
    @patch("src.conversation_manager.SearchService")
    def test_initialization(self, mock_search, mock_college, mock_llm):
        mock_college.return_value.get_all_colleges.return_value = self.mock_colleges
        mock_college.return_value.get_matching_colleges.return_value = self.mock_colleges
        mock_college.return_value.get_colleges_for_prompt.return_value = "[]"
        
        manager = ConversationManager()
        
        self.assertEqual(manager.user_info, {
            "basic": {},
            "preferences": {},
            "career_planning": {},
            "family_background": {}
        })
        self.assertEqual(manager.conversation_history, [])
        self.assertEqual(manager.search_records, [])
        self.assertEqual(manager.recommendations, [])
        
        manager.close()
    
    @patch("src.conversation_manager.LLMClient")
    @patch("src.conversation_manager.CollegeService")
    @patch("src.conversation_manager.SearchService")
    def test_update_user_info(self, mock_search, mock_college, mock_llm):
        mock_college.return_value.get_all_colleges.return_value = self.mock_colleges
        mock_college.return_value.get_matching_colleges.return_value = self.mock_colleges
        mock_college.return_value.get_colleges_for_prompt.return_value = "[]"
        
        manager = ConversationManager()
        
        manager.update_user_info("province", "山东省")
        self.assertEqual(manager.user_info["basic"]["province"], "山东省")
        
        manager.update_user_info("score", "650")
        self.assertEqual(manager.user_info["basic"]["score"], "650")
        
        manager.update_user_info("city_preference", "北京")
        self.assertEqual(manager.user_info["preferences"]["city_preference"], "北京")
        
        manager.update_user_info("major_preference", "计算机")
        self.assertEqual(manager.user_info["preferences"]["major_preference"], "计算机")
        
        manager.update_user_info("career_goal", "进大厂")
        self.assertEqual(manager.user_info["career_planning"]["career_goal"], "进大厂")
        
        manager.update_user_info("family_background", "普通家庭")
        self.assertEqual(manager.user_info["family_background"]["family_background"], "普通家庭")
        
        manager.close()
    
    @patch("src.conversation_manager.LLMClient")
    @patch("src.conversation_manager.CollegeService")
    @patch("src.conversation_manager.SearchService")
    def test_extract_search_queries(self, mock_search, mock_college, mock_llm):
        mock_college.return_value.get_all_colleges.return_value = self.mock_colleges
        mock_college.return_value.get_matching_colleges.return_value = self.mock_colleges
        mock_college.return_value.get_colleges_for_prompt.return_value = "[]"
        
        manager = ConversationManager()
        
        text = "我想了解【搜索:北京大学 分数线】和【搜索:计算机专业 就业前景】"
        queries = manager.extract_search_queries(text)
        
        self.assertEqual(len(queries), 2)
        self.assertEqual(queries[0], "北京大学 分数线")
        self.assertEqual(queries[1], "计算机专业 就业前景")
        
        manager.close()
    
    @patch("src.conversation_manager.LLMClient")
    @patch("src.conversation_manager.CollegeService")
    @patch("src.conversation_manager.SearchService")
    def test_format_user_info(self, mock_search, mock_college, mock_llm):
        mock_college.return_value.get_all_colleges.return_value = self.mock_colleges
        mock_college.return_value.get_matching_colleges.return_value = self.mock_colleges
        mock_college.return_value.get_colleges_for_prompt.return_value = "[]"
        
        manager = ConversationManager()
        
        formatted = manager.format_user_info()
        self.assertEqual(formatted, "尚未收集到考生信息")
        
        manager.update_user_info("province", "山东省")
        manager.update_user_info("score", "650")
        
        formatted = manager.format_user_info()
        self.assertIn("基本信息", formatted)
        self.assertIn("province: 山东省", formatted)
        self.assertIn("score: 650", formatted)
        
        manager.close()
    
    @patch("src.conversation_manager.LLMClient")
    @patch("src.conversation_manager.CollegeService")
    @patch("src.conversation_manager.SearchService")
    def test_format_conversation_history(self, mock_search, mock_college, mock_llm):
        mock_college.return_value.get_all_colleges.return_value = self.mock_colleges
        mock_college.return_value.get_matching_colleges.return_value = self.mock_colleges
        mock_college.return_value.get_colleges_for_prompt.return_value = "[]"
        
        manager = ConversationManager()
        
        manager.conversation_history = [
            {"role": "user", "content": "你好"},
            {"role": "assistant", "content": "您好！我是SmartAdmit..."}
        ]
        
        formatted = manager.format_conversation_history()
        self.assertIn("用户: 你好", formatted)
        self.assertIn("助手: 您好！我是SmartAdmit...", formatted)
        
        manager.close()
    
    @patch("src.conversation_manager.LLMClient")
    @patch("src.conversation_manager.CollegeService")
    @patch("src.conversation_manager.SearchService")
    def test_get_college_data_for_prompt(self, mock_search, mock_college, mock_llm):
        mock_college.return_value.get_all_colleges.return_value = self.mock_colleges
        mock_college.return_value.get_matching_colleges.return_value = self.mock_colleges
        mock_college.return_value.get_colleges_for_prompt.return_value = '[{"name": "北京大学"}]'
        
        manager = ConversationManager()
        
        data = manager.get_college_data_for_prompt()
        self.assertIn("北京大学", data)
        
        manager.update_user_info("city_preference", "北京")
        manager.update_user_info("major_preference", "计算机")
        
        data = manager.get_college_data_for_prompt()
        
        mock_college.return_value.get_matching_colleges.assert_called_with(
            {"city": "北京", "major": "计算机"}
        )
        
        manager.close()
    
    @patch("src.conversation_manager.LLMClient")
    @patch("src.conversation_manager.CollegeService")
    @patch("src.conversation_manager.SearchService")
    def test_get_conversation_data(self, mock_search, mock_college, mock_llm):
        mock_college.return_value.get_all_colleges.return_value = self.mock_colleges
        mock_college.return_value.get_matching_colleges.return_value = self.mock_colleges
        mock_college.return_value.get_colleges_for_prompt.return_value = "[]"
        
        manager = ConversationManager()
        
        manager.update_user_info("province", "山东省")
        manager.conversation_history = [{"role": "user", "content": "你好"}]
        manager.search_records = [{"query": "test", "time": "2024-01-01", "results": 5}]
        
        data = manager.get_conversation_data()
        
        self.assertIn("user_info", data)
        self.assertIn("conversation_history", data)
        self.assertIn("search_records", data)
        self.assertIn("recommendations", data)
        self.assertEqual(data["user_info"]["basic"]["province"], "山东省")
        
        manager.close()
    
    @patch("src.conversation_manager.LLMClient")
    @patch("src.conversation_manager.CollegeService")
    @patch("src.conversation_manager.SearchService")
    def test_summarize_search_results(self, mock_search, mock_college, mock_llm):
        mock_college.return_value.get_all_colleges.return_value = self.mock_colleges
        mock_college.return_value.get_matching_colleges.return_value = self.mock_colleges
        mock_college.return_value.get_colleges_for_prompt.return_value = "[]"
        
        mock_llm_instance = MagicMock()
        mock_llm.return_value = mock_llm_instance
        mock_llm_instance.chat.return_value = "这是搜索结果的总结"
        
        manager = ConversationManager()
        
        results = [
            {"title": "测试标题", "content": "测试内容"}
        ]
        
        summary = manager.summarize_search_results("测试查询", results)
        
        self.assertEqual(summary, "这是搜索结果的总结")
        mock_llm_instance.chat.assert_called_once()
        
        empty_summary = manager.summarize_search_results("测试查询", [])
        self.assertEqual(empty_summary, "")
        
        manager.close()

if __name__ == "__main__":
    unittest.main()