import json
import os
import uuid
import datetime
from config import Config
from src.logging_config import setup_logging

logger = setup_logging()

class Recorder:
    def __init__(self):
        logger.info("Initializing Recorder")
        self.conversation_dir = Config.CONVERSATION_DIR
        self.conversation_data = None
        self.current_filepath = None
        logger.info(f"Conversation directory: {self.conversation_dir}")
        self._ensure_dir()
    
    def _ensure_dir(self):
        if not os.path.exists(self.conversation_dir):
            logger.info(f"Creating conversation directory: {self.conversation_dir}")
            os.makedirs(self.conversation_dir, exist_ok=True)
    
    def _generate_filename(self):
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        return f"conv_{timestamp}.json"
    
    def start_conversation(self):
        filename = self._generate_filename()
        self.current_filepath = os.path.join(self.conversation_dir, filename)
        
        self.conversation_data = {
            "conversation_id": str(uuid.uuid4()),
            "start_time": datetime.datetime.now().isoformat(),
            "end_time": None,
            "duration": 0,
            "user_info": {},
            "messages": [],
            "search_records": [],
            "recommendations": [],
            "summary": ""
        }
        
        logger.info(f"Started new conversation: {self.current_filepath}")
        self._save_current()
        return self.conversation_data["conversation_id"]
    
    def save_message(self, role, content):
        if not self.conversation_data:
            logger.warning("No conversation started, cannot save message")
            return None
        
        message = {
            "role": role,
            "content": content,
            "time": datetime.datetime.now().isoformat()
        }
        self.conversation_data["messages"].append(message)
        
        logger.info(f"Saved message: {role}")
        return self._save_current()
    
    def update_user_info(self, user_info):
        if not self.conversation_data:
            logger.warning("No conversation started, cannot update user info")
            return None
        
        self.conversation_data["user_info"] = user_info
        logger.info(f"Updated user info")
        return self._save_current()
    
    def add_search_record(self, query, results_count):
        if not self.conversation_data:
            logger.warning("No conversation started, cannot add search record")
            return None
        
        record = {
            "query": query,
            "time": datetime.datetime.now().isoformat(),
            "results": results_count
        }
        self.conversation_data["search_records"].append(record)
        logger.info(f"Added search record: {query}")
        return self._save_current()
    
    def add_recommendation(self, recommendation):
        if not self.conversation_data:
            logger.warning("No conversation started, cannot add recommendation")
            return None
        
        self.conversation_data["recommendations"].append(recommendation)
        logger.info(f"Added recommendation")
        return self._save_current()
    
    def end_conversation(self, summary=""):
        if not self.conversation_data:
            logger.warning("No conversation started, cannot end conversation")
            return None
        
        self.conversation_data["end_time"] = datetime.datetime.now().isoformat()
        self.conversation_data["summary"] = summary
        
        start_time = datetime.datetime.fromisoformat(self.conversation_data["start_time"])
        end_time = datetime.datetime.fromisoformat(self.conversation_data["end_time"])
        self.conversation_data["duration"] = int((end_time - start_time).total_seconds())
        
        logger.info(f"Ending conversation, duration: {self.conversation_data['duration']}s")
        return self._save_current()
    
    def _save_current(self):
        if not self.current_filepath or not self.conversation_data:
            logger.warning("Cannot save: no filepath or conversation data")
            return None
        
        try:
            with open(self.current_filepath, "w", encoding="utf-8") as f:
                json.dump(self.conversation_data, f, ensure_ascii=False, indent=2)
            logger.debug(f"Conversation saved to: {self.current_filepath}")
            return self.current_filepath
        except FileNotFoundError:
            logger.error(f"Failed to save conversation: directory not found - {self.conversation_dir}")
            return None
        except PermissionError:
            logger.error(f"Failed to save conversation: permission denied - {self.current_filepath}")
            return None
        except Exception as e:
            logger.error(f"Failed to save conversation: {str(e)}")
            return None
    
    def save_conversation(self, conversation_data, summary=""):
        filename = self._generate_filename()
        filepath = os.path.join(self.conversation_dir, filename)
        
        logger.info(f"Saving conversation to: {filepath}")
        
        history = conversation_data.get("conversation_history", [])
        start_time = history[0].get("time", datetime.datetime.now().isoformat()) if history else datetime.datetime.now().isoformat()
        
        message_count = len(history)
        user_info_keys = list(conversation_data.get("user_info", {}).keys())
        search_count = len(conversation_data.get("search_records", []))
        
        data = {
            "conversation_id": str(uuid.uuid4()),
            "start_time": start_time,
            "end_time": datetime.datetime.now().isoformat(),
            "duration": 0,
            "user_info": conversation_data.get("user_info", {}),
            "messages": history,
            "search_records": conversation_data.get("search_records", []),
            "recommendations": conversation_data.get("recommendations", []),
            "summary": summary
        }
        
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.info(f"Conversation saved successfully: {message_count} messages, {len(user_info_keys)} info categories, {search_count} searches")
            return filepath
        except FileNotFoundError:
            logger.error(f"Failed to save conversation: directory not found - {self.conversation_dir}")
            return None
        except PermissionError:
            logger.error(f"Failed to save conversation: permission denied - {filepath}")
            return None
        except Exception as e:
            logger.error(f"Failed to save conversation: {str(e)}")
            return None
    
    def list_conversations(self):
        logger.info(f"Listing conversations from: {self.conversation_dir}")
        try:
            files = sorted([f for f in os.listdir(self.conversation_dir) if f.startswith("conv_")])
            logger.info(f"Found {len(files)} conversation files")
            
            conversations = []
            for file in files:
                filepath = os.path.join(self.conversation_dir, file)
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        conversations.append({
                            "filename": file,
                            "conversation_id": data.get("conversation_id"),
                            "start_time": data.get("start_time"),
                            "end_time": data.get("end_time"),
                            "user_info": data.get("user_info", {}).get("basic", {})
                        })
                except Exception as e:
                    logger.warning(f"Failed to read conversation file: {file}, error: {str(e)}")
            
            return conversations
        except FileNotFoundError:
            logger.warning(f"Conversation directory not found: {self.conversation_dir}")
            return []
        except Exception as e:
            logger.error(f"Failed to list conversations: {str(e)}")
            return []
    
    def load_conversation(self, filename):
        filepath = os.path.join(self.conversation_dir, filename)
        logger.info(f"Loading conversation: {filepath}")
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
                logger.info(f"Conversation loaded: {len(data.get('messages', []))} messages")
                return data
        except FileNotFoundError:
            logger.error(f"Failed to load conversation: file not found - {filepath}")
            return None
        except json.JSONDecodeError:
            logger.error(f"Failed to load conversation: invalid JSON - {filepath}")
            return None
        except Exception as e:
            logger.error(f"Failed to load conversation: {str(e)}")
            return None