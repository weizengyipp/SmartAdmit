import os
import sys
import unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config

class TestConfig(unittest.TestCase):
    def test_default_config(self):
        self.assertEqual(Config.ZHIPUAI_API_BASE, "https://open.bigmodel.cn/api/paas/v4")
        self.assertEqual(Config.ZHIPUAI_MODEL, "glm-4.5-air")
        self.assertEqual(Config.LOG_LEVEL, "INFO")
        self.assertEqual(Config.LOG_FILE, "logs/smartadmit.log")
        self.assertEqual(Config.COLLEGE_DATA_PATH, "data/colleges.json")
        self.assertEqual(Config.CONVERSATION_DIR, "data/conversations")
        self.assertEqual(Config.SEARCH_CACHE_TTL, 3600)
        self.assertEqual(Config.MAX_SEARCH_RESULTS, 10)
    
    @patch.object(Config, 'get_api_key', return_value="test_key")
    def test_validate_with_all_valid_config(self, mock_api_key):
        try:
            Config.validate()
        except ValueError:
            self.fail("Config.validate() raised ValueError unexpectedly")
    
    @patch.object(Config, 'get_api_key', return_value="")
    def test_validate_missing_api_key(self, mock_api_key):
        with self.assertRaises(ValueError):
            Config.validate()
    
    @patch.object(Config, 'get_api_key', return_value="test_key")
    @patch.object(Config, 'LOG_LEVEL', "INVALID")
    def test_validate_invalid_log_level(self, mock_api_key):
        with self.assertRaises(ValueError):
            Config.validate()
    
    @patch.object(Config, 'get_api_key', return_value="test_key")
    @patch.object(Config, 'SEARCH_CACHE_TTL', -1)
    def test_validate_invalid_cache_ttl(self, mock_api_key):
        with self.assertRaises(ValueError):
            Config.validate()
    
    @patch.object(Config, 'get_api_key', return_value="test_key")
    @patch.object(Config, 'MAX_SEARCH_RESULTS', 0)
    def test_validate_invalid_max_results(self, mock_api_key):
        with self.assertRaises(ValueError):
            Config.validate()
    
    @patch.object(Config, 'get_api_key', return_value="test_key")
    def test_validate_valid_log_levels(self, mock_api_key):
        for level in ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]:
            with patch.object(Config, 'LOG_LEVEL', level):
                try:
                    Config.validate()
                except ValueError:
                    self.fail(f"Config.validate() raised ValueError for valid log level: {level}")

if __name__ == "__main__":
    unittest.main()