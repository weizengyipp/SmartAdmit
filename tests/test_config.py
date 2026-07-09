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
    
    def test_validate_with_all_valid_config(self):
        Config.ZHIPUAI_API_KEY = "test_key"
        Config.ZHIPUAI_API_BASE = "https://open.bigmodel.cn/api/paas/v4"
        Config.ZHIPUAI_MODEL = "glm-4"
        Config.LOG_LEVEL = "INFO"
        Config.SEARCH_CACHE_TTL = 3600
        Config.MAX_SEARCH_RESULTS = 10
        try:
            Config.validate()
        except ValueError:
            self.fail("Config.validate() raised ValueError unexpectedly")
    
    def test_validate_missing_api_key(self):
        Config.ZHIPUAI_API_KEY = ""
        with self.assertRaises(ValueError):
            Config.validate()
    
    def test_validate_invalid_log_level(self):
        Config.ZHIPUAI_API_KEY = "test_key"
        Config.LOG_LEVEL = "INVALID"
        with self.assertRaises(ValueError):
            Config.validate()
    
    def test_validate_invalid_cache_ttl(self):
        Config.ZHIPUAI_API_KEY = "test_key"
        Config.SEARCH_CACHE_TTL = -1
        with self.assertRaises(ValueError):
            Config.validate()
    
    def test_validate_invalid_max_results(self):
        Config.ZHIPUAI_API_KEY = "test_key"
        Config.MAX_SEARCH_RESULTS = 0
        with self.assertRaises(ValueError):
            Config.validate()
    
    def test_validate_valid_log_levels(self):
        Config.ZHIPUAI_API_KEY = "test_key"
        Config.SEARCH_CACHE_TTL = 3600
        Config.MAX_SEARCH_RESULTS = 10
        for level in ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]:
            Config.LOG_LEVEL = level
            try:
                Config.validate()
            except ValueError:
                self.fail(f"Config.validate() raised ValueError for valid log level: {level}")

if __name__ == "__main__":
    unittest.main()