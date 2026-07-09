import os
import sys
import time
import datetime
import unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.search_service import SearchService

_current_year = datetime.datetime.now().year

class TestSearchService(unittest.TestCase):
    def setUp(self):
        self.mock_results = [
            {"title": "测试结果1", "content": "测试内容1", "link": "http://example.com/1"},
            {"title": "测试结果2", "content": "测试内容2", "link": "http://example.com/2"}
        ]
        self.mock_llm_client = MagicMock()
        self.mock_llm_client.web_search.return_value = self.mock_results
    
    def test_search_with_injected_llm_client(self):
        service = SearchService(self.mock_llm_client)
        
        results = service.search("北京大学 分数线")
        
        self.mock_llm_client.web_search.assert_called_once()
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]["title"], "测试结果1")
        
        service.close()
    
    def test_search_with_type(self):
        service = SearchService(self.mock_llm_client)
        
        results = service.search("北京大学", "scores")
        
        self.mock_llm_client.web_search.assert_called_once()
        call_args = self.mock_llm_client.web_search.call_args[0][0]
        self.assertIn("录取分数线", call_args)
        self.assertIn(str(_current_year), call_args)
        self.assertIn(str(_current_year - 1), call_args)
        self.assertIn(str(_current_year - 2), call_args)
        self.assertIn(str(_current_year - 3), call_args)
        
        service.close()
    
    def test_cache(self):
        service = SearchService(self.mock_llm_client)
        
        results1 = service.search("测试查询")
        results2 = service.search("测试查询")
        
        self.assertEqual(self.mock_llm_client.web_search.call_count, 1)
        self.assertEqual(results1, results2)
        
        service.close()
    
    def test_cache_trim(self):
        service = SearchService(self.mock_llm_client)
        service.MAX_CACHE_SIZE = 3
        
        for i in range(5):
            service.search(f"测试查询{i}")
        
        self.assertEqual(len(service.cache), 3)
        
        service.close()
    
    def test_search_college_scores(self):
        service = SearchService(self.mock_llm_client)
        
        results = service.search_college_scores("北京大学")
        
        self.mock_llm_client.web_search.assert_called_once()
        call_args = self.mock_llm_client.web_search.call_args[0][0]
        self.assertIn("北京大学", call_args)
        self.assertIn("录取分数线", call_args)
        self.assertIn(str(_current_year), call_args)
        self.assertIn(str(_current_year - 1), call_args)
        self.assertIn(str(_current_year - 2), call_args)
        self.assertIn(str(_current_year - 3), call_args)
        
        service.close()
    
    def test_search_province_rank(self):
        service = SearchService(self.mock_llm_client)
        
        results = service.search_province_rank("山东省")
        
        self.mock_llm_client.web_search.assert_called_once()
        call_args = self.mock_llm_client.web_search.call_args[0][0]
        self.assertIn("山东省", call_args)
        self.assertIn("一分一段表", call_args)
        
        service.close()
    
    def test_search_major_employment(self):
        service = SearchService(self.mock_llm_client)
        
        results = service.search_major_employment("计算机科学")
        
        self.mock_llm_client.web_search.assert_called_once()
        call_args = self.mock_llm_client.web_search.call_args[0][0]
        self.assertIn("计算机科学", call_args)
        self.assertIn("就业前景", call_args)
        
        service.close()
    
    def test_search_college_admission(self):
        service = SearchService(self.mock_llm_client)
        
        results = service.search_college_admission("北京大学")
        
        self.mock_llm_client.web_search.assert_called_once()
        call_args = self.mock_llm_client.web_search.call_args[0][0]
        self.assertIn("北京大学", call_args)
        self.assertIn("招生计划", call_args)
        
        service.close()
    
    def test_search_college_warnings(self):
        service = SearchService(self.mock_llm_client)
        
        results = service.search_college_warnings("北京大学")
        
        self.mock_llm_client.web_search.assert_called_once()
        call_args = self.mock_llm_client.web_search.call_args[0][0]
        self.assertIn("北京大学", call_args)
        self.assertIn("负面评价", call_args)
        
        service.close()
    
    def test_search_trend(self):
        service = SearchService(self.mock_llm_client)
        
        results = service.search_trend("人工智能")
        
        self.mock_llm_client.web_search.assert_called_once()
        call_args = self.mock_llm_client.web_search.call_args[0][0]
        self.assertIn("人工智能", call_args)
        self.assertIn("未来发展趋势", call_args)
        
        service.close()
    
    def test_search_templates(self):
        service = SearchService(self.mock_llm_client)
        
        templates = service.SEARCH_TEMPLATES
        self.assertIn("scores", templates)
        self.assertIn("rank", templates)
        self.assertIn("employment", templates)
        self.assertIn("admission", templates)
        self.assertIn("evaluation", templates)
        self.assertIn("major_detail", templates)
        self.assertIn("warnings", templates)
        self.assertIn("trend", templates)
        
        service.close()
    
    def test_close_without_llm_client(self):
        service = SearchService(None)
        service.close()

if __name__ == "__main__":
    unittest.main()