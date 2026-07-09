import os
import sys
import re
from typing import TYPE_CHECKING
from dotenv import load_dotenv


load_dotenv()

class Config:
    _runtime_api_key = None
    
    ZHIPUAI_API_BASE = os.getenv("ZHIPUAI_API_BASE", "https://open.bigmodel.cn/api/paas/v4")
    ZHIPUAI_MODEL = os.getenv("ZHIPUAI_MODEL", "glm-4.5-air")
    
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("LOG_FILE", "logs/smartadmit.log")
    
    COLLEGE_DATA_PATH = os.getenv("COLLEGE_DATA_PATH", "data/colleges.json")
    CONVERSATION_DIR = os.getenv("CONVERSATION_DIR", "data/conversations")
    STUDENT_INFO_FILE = os.getenv("STUDENT_INFO_FILE", "data/student_info.json")
    
    SEARCH_CACHE_TTL = int(os.getenv("SEARCH_CACHE_TTL", "3600"))
    MAX_SEARCH_RESULTS = int(os.getenv("MAX_SEARCH_RESULTS", "10"))
    
    KEYRING_SERVICE_NAME = "smartadmit_service"
    KEYRING_API_KEY_USERNAME = "zhipuai_api_key"
    
    VALID_LOG_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
    
    @staticmethod
    def validate():
        errors = []
        
        api_key = Config.get_api_key()
        if not api_key:
            errors.append("ZHIPUAI_API_KEY is not set. Please set it in .env file or enter it when prompted.")
        
        if not Config.ZHIPUAI_API_BASE:
            errors.append("ZHIPUAI_API_BASE is not set in environment variables")
        
        if not Config.ZHIPUAI_MODEL:
            errors.append("ZHIPUAI_MODEL is not set in environment variables")
        
        if Config.LOG_LEVEL.upper() not in Config.VALID_LOG_LEVELS:
            errors.append(f"LOG_LEVEL must be one of {Config.VALID_LOG_LEVELS}, got {Config.LOG_LEVEL}")
        
        if Config.SEARCH_CACHE_TTL <= 0:
            errors.append(f"SEARCH_CACHE_TTL must be greater than 0, got {Config.SEARCH_CACHE_TTL}")
        
        if Config.MAX_SEARCH_RESULTS <= 0:
            errors.append(f"MAX_SEARCH_RESULTS must be greater than 0, got {Config.MAX_SEARCH_RESULTS}")
        
        college_data_dir = os.path.dirname(Config.COLLEGE_DATA_PATH)
        if college_data_dir and not os.path.exists(college_data_dir):
            errors.append(f"College data directory does not exist: {college_data_dir}")
        
        if errors:
            raise ValueError("\n".join(errors))
    
    @staticmethod
    def _get_api_key_from_env() -> str:
        key = os.getenv("ZHIPUAI_API_KEY", "")
        if key and not key.startswith("your_") and not key.startswith("YOUR_"):
            return key
        return ""
    
    @staticmethod
    def _get_api_key_from_keyring() -> str:
        try:
            import keyring
            return keyring.get_password(Config.KEYRING_SERVICE_NAME, Config.KEYRING_API_KEY_USERNAME) or ""
        except ImportError:
            return ""
        except Exception:
            return ""
    
    @staticmethod
    def get_api_key() -> str:
        if Config._runtime_api_key:
            return Config._runtime_api_key
        key = Config._get_api_key_from_keyring()
        if key:
            return key
        return Config._get_api_key_from_env()
    
    @staticmethod
    def set_api_key(api_key: str):
        Config._runtime_api_key = api_key
    
    @staticmethod
    def has_api_key() -> bool:
        return bool(Config.get_api_key())
    
    @staticmethod
    def save_api_key_to_keyring(api_key: str) -> bool:
        try:
            import keyring
            keyring.set_password(Config.KEYRING_SERVICE_NAME, Config.KEYRING_API_KEY_USERNAME, api_key)
            return True
        except ImportError:
            return False
        except Exception:
            return False
    
    @staticmethod
    def save_api_key_to_env_file(api_key: str) -> bool:
        env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
        try:
            if os.path.exists(env_path):
                with open(env_path, "r", encoding="utf-8") as f:
                    content = f.read()
                content = re.sub(r"ZHIPUAI_API_KEY=.*", f"ZHIPUAI_API_KEY={api_key}", content)
            else:
                content = f"ZHIPUAI_API_KEY={api_key}\n"
            
            with open(env_path, "w", encoding="utf-8") as f:
                f.write(content)
            return True
        except Exception:
            return False
    
    @staticmethod
    def save_api_key(api_key: str) -> bool:
        if Config.save_api_key_to_keyring(api_key):
            return True
        return Config.save_api_key_to_env_file(api_key)