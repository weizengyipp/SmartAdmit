import os
import sys
import json
import unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.recorder import Recorder

class TestRecorder(unittest.TestCase):
    def setUp(self):
        test_dir = "tests/test_conversations"
        if os.path.exists(test_dir):
            for f in os.listdir(test_dir):
                os.remove(os.path.join(test_dir, f))
        
        self.test_conversation_data = {
            "user_info": {
                "basic": {"province": "山东省", "score": "650"},
                "preferences": {"city_preference": "北京"},
                "career_planning": {},
                "family_background": {}
            },
            "conversation_history": [
                {"role": "user", "content": "你好"},
                {"role": "assistant", "content": "您好！我是SmartAdmit..."}
            ],
            "search_records": [],
            "recommendations": []
        }
    
    @patch("src.recorder.Config.CONVERSATION_DIR", new="tests/test_conversations")
    def test_start_conversation(self):
        recorder = Recorder()
        
        conversation_id = recorder.start_conversation()
        
        self.assertIsNotNone(conversation_id)
        self.assertIsNotNone(recorder.current_filepath)
        self.assertTrue(os.path.exists(recorder.current_filepath))
        
        with open(recorder.current_filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        self.assertIn("conversation_id", data)
        self.assertIn("start_time", data)
        self.assertIsNone(data["end_time"])
        self.assertEqual(data["messages"], [])
        
        os.remove(recorder.current_filepath)
    
    @patch("src.recorder.Config.CONVERSATION_DIR", new="tests/test_conversations")
    def test_save_message(self):
        recorder = Recorder()
        recorder.start_conversation()
        
        filepath = recorder.save_message("user", "你好")
        
        self.assertIsNotNone(filepath)
        self.assertTrue(os.path.exists(filepath))
        
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        self.assertEqual(len(data["messages"]), 1)
        self.assertEqual(data["messages"][0]["role"], "user")
        self.assertEqual(data["messages"][0]["content"], "你好")
        self.assertIn("time", data["messages"][0])
        
        filepath = recorder.save_message("assistant", "您好！")
        
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        self.assertEqual(len(data["messages"]), 2)
        self.assertEqual(data["messages"][1]["role"], "assistant")
        self.assertEqual(data["messages"][1]["content"], "您好！")
        
        os.remove(filepath)
    
    @patch("src.recorder.Config.CONVERSATION_DIR", new="tests/test_conversations")
    def test_save_message_no_conversation(self):
        recorder = Recorder()
        
        filepath = recorder.save_message("user", "你好")
        
        self.assertIsNone(filepath)
    
    @patch("src.recorder.Config.CONVERSATION_DIR", new="tests/test_conversations")
    def test_update_user_info(self):
        recorder = Recorder()
        recorder.start_conversation()
        
        user_info = {
            "basic": {"province": "山东省", "score": "650"},
            "preferences": {},
            "career_planning": {},
            "family_background": {}
        }
        
        filepath = recorder.update_user_info(user_info)
        
        self.assertIsNotNone(filepath)
        
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        self.assertEqual(data["user_info"]["basic"]["province"], "山东省")
        self.assertEqual(data["user_info"]["basic"]["score"], "650")
        
        os.remove(filepath)
    
    @patch("src.recorder.Config.CONVERSATION_DIR", new="tests/test_conversations")
    def test_add_search_record(self):
        recorder = Recorder()
        recorder.start_conversation()
        
        filepath = recorder.add_search_record("北京大学 分数线", 5)
        
        self.assertIsNotNone(filepath)
        
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        self.assertEqual(len(data["search_records"]), 1)
        self.assertEqual(data["search_records"][0]["query"], "北京大学 分数线")
        self.assertEqual(data["search_records"][0]["results"], 5)
        
        os.remove(filepath)
    
    @patch("src.recorder.Config.CONVERSATION_DIR", new="tests/test_conversations")
    def test_add_recommendation(self):
        recorder = Recorder()
        recorder.start_conversation()
        
        recommendation = {
            "college": "北京大学",
            "type": "冲刺",
            "reason": "位次匹配度高"
        }
        
        filepath = recorder.add_recommendation(recommendation)
        
        self.assertIsNotNone(filepath)
        
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        self.assertEqual(len(data["recommendations"]), 1)
        self.assertEqual(data["recommendations"][0]["college"], "北京大学")
        
        os.remove(filepath)
    
    @patch("src.recorder.Config.CONVERSATION_DIR", new="tests/test_conversations")
    def test_end_conversation(self):
        import time
        recorder = Recorder()
        recorder.start_conversation()
        
        recorder.save_message("user", "你好")
        recorder.save_message("assistant", "您好！")
        
        time.sleep(0.01)
        
        filepath = recorder.end_conversation("测试总结")
        
        self.assertIsNotNone(filepath)
        
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        self.assertIsNotNone(data["end_time"])
        self.assertEqual(data["summary"], "测试总结")
        self.assertGreaterEqual(data["duration"], 0)
        
        os.remove(filepath)
    
    @patch("src.recorder.Config.CONVERSATION_DIR", new="tests/test_conversations")
    def test_end_conversation_no_conversation(self):
        recorder = Recorder()
        
        filepath = recorder.end_conversation("测试总结")
        
        self.assertIsNone(filepath)
    
    @patch("src.recorder.Config.CONVERSATION_DIR", new="tests/test_conversations")
    def test_save_conversation(self):
        recorder = Recorder()
        
        filepath = recorder.save_conversation(self.test_conversation_data, "测试总结")
        
        self.assertIsNotNone(filepath)
        self.assertTrue(os.path.exists(filepath))
        
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        self.assertIn("conversation_id", data)
        self.assertIn("user_info", data)
        self.assertEqual(data["user_info"]["basic"]["province"], "山东省")
        self.assertEqual(data["summary"], "测试总结")
        self.assertIn("search_records", data)
        
        os.remove(filepath)
    
    @patch("src.recorder.Config.CONVERSATION_DIR", new="tests/test_conversations")
    def test_list_conversations(self):
        import time
        recorder = Recorder()
        
        recorder.save_conversation(self.test_conversation_data, "测试总结")
        time.sleep(0.01)
        recorder.save_conversation(self.test_conversation_data, "测试总结2")
        
        conversations = recorder.list_conversations()
        
        self.assertEqual(len(conversations), 2)
        self.assertEqual(conversations[0]["user_info"]["province"], "山东省")
        
        for conv in conversations:
            filepath = os.path.join("tests/test_conversations", conv["filename"])
            if os.path.exists(filepath):
                os.remove(filepath)
    
    @patch("src.recorder.Config.CONVERSATION_DIR", new="tests/test_conversations")
    def test_load_conversation(self):
        recorder = Recorder()
        
        filepath = recorder.save_conversation(self.test_conversation_data, "测试总结")
        filename = os.path.basename(filepath)
        
        loaded = recorder.load_conversation(filename)
        
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded["user_info"]["basic"]["province"], "山东省")
        self.assertEqual(loaded["summary"], "测试总结")
        
        os.remove(filepath)
    
    @patch("src.recorder.Config.CONVERSATION_DIR", new="tests/test_conversations")
    def test_load_conversation_not_found(self):
        recorder = Recorder()
        
        loaded = recorder.load_conversation("nonexistent.json")
        
        self.assertIsNone(loaded)
    
    @patch("src.recorder.Config.CONVERSATION_DIR", new="tests/test_conversations")
    def test_ensure_dir(self):
        if os.path.exists("tests/test_conversations"):
            os.rmdir("tests/test_conversations")
        
        recorder = Recorder()
        
        self.assertTrue(os.path.exists("tests/test_conversations"))

if __name__ == "__main__":
    unittest.main()