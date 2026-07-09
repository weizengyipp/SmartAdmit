#!/usr/bin/env python3
import os
import sys
import time
import threading
from config import Config
from src.conversation_manager import ConversationManager
from src.recorder import Recorder
from src.logging_config import setup_logging

logger = setup_logging()

WELCOME_MESSAGE = """
=========================================
  🎓 SmartAdmit - 高考志愿填报智能助手
=========================================

基于大模型技术，通过自然对话帮助你进行高考志愿填报
我们会通过引导对话开启你的报考思维，帮助你更明确对未来的想法

支持命令：
  /end   - 结束对话并保存信息

"""

def print_help():
    print(WELCOME_MESSAGE)

class ProgressDisplay:
    def __init__(self):
        self.running = False
        self.current_step = ""
        self.thread = None
        self.lock = threading.Lock()
    
    def _dot_animation(self):
        dots = ""
        while self.running:
            with self.lock:
                dots = dots + "." if len(dots) < 3 else ""
                sys.stdout.write(f"\r{self.current_step}{dots}")
                sys.stdout.flush()
            time.sleep(0.5)
    
    def start(self, step):
        self.current_step = step
        self.running = True
        self.thread = threading.Thread(target=self._dot_animation, daemon=True)
        self.thread.start()
    
    def update(self, step):
        with self.lock:
            print()
            self.current_step = step
    
    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=1)
        sys.stdout.write("\r" + " " * 100 + "\r")
        sys.stdout.flush()

def handle_command(cmd, conversation_manager, recorder):
    if cmd == "/end":
        logger.info("Ending conversation")
        recorder.end_conversation()
        
        logger.info("Closing conversation manager")
        conversation_manager.close()
        print("\n对话已结束，感谢使用SmartAdmit！")
        logger.info("Conversation ended")
        return True
    
    else:
        logger.warning(f"Unknown command: {cmd}")
        print(f"\n未知命令: {cmd}")
        print("可用命令: /end")
        return False

def main():
    logger.info("=" * 60)
    logger.info("SmartAdmit system starting")
    logger.info("=" * 60)
    
    print(WELCOME_MESSAGE)
    
    if not Config.has_api_key():
        logger.info("No API key found in keyring or environment")
        print("请输入智谱AI API密钥：")
        api_key = input("> ").strip()
        if not api_key:
            logger.error("API key input is empty")
            print("\n❌ API密钥不能为空")
            sys.exit(1)
        
        Config.set_api_key(api_key)
        
        if Config.save_api_key(api_key):
            logger.info("API key saved successfully")
            print("✅ API密钥已保存，下次启动无需再次输入")
        else:
            logger.warning("Failed to save API key")
            print("⚠️  密钥保存失败，下次启动仍需输入")
    else:
        logger.info("API key loaded from keyring/environment")
    
    try:
        logger.info("Validating configuration")
        Config.validate()
        logger.info("Configuration validation passed")
    except ValueError as e:
        logger.error(f"Configuration validation failed: {str(e)}")
        print(f"\n❌ 配置错误: {e}")
        sys.exit(1)
    
    logger.info("Initializing conversation manager")
    conversation_manager = ConversationManager()
    logger.info("Initializing recorder")
    recorder = Recorder()
    
    recorder.start_conversation()
    
    conversation_state = conversation_manager.get_conversation_state()
    logger.info(f"Conversation state: {conversation_state}")
    
    try:
        try:
            logger.info("Generating initial response")
            
            if conversation_state == "collecting_info":
                missing_fields = conversation_manager.get_missing_fields()
                if missing_fields:
                    fields_str = "、".join(missing_fields)
                    initial_input = f"开始收集考生信息，需要收集的信息包括：{fields_str}。请逐步提供这些信息。"
                else:
                    initial_input = "开始收集考生信息，请提供你的省份、分数、位次、选科组合等基本信息。"
            elif conversation_state == "needs_recommendations":
                initial_input = "根据你的基本信息，我来为你推荐院校。请稍等..."
            else:
                initial_input = "你好！很高兴再次见到你。根据我们之前的交流，我已经了解了你的情况和推荐院校。今天我们可以继续深入探讨你的选择，或者你有什么新的想法想要交流吗？"
            
            progress = ProgressDisplay()
            
            def progress_callback(step):
                progress.update(step)
            
            try:
                progress.start("正在初始化对话...")
                response = conversation_manager.generate_response(initial_input, progress_callback)
            finally:
                progress.stop()
            
            recorder.save_message("user", initial_input)
            recorder.save_message("assistant", response)
            
            print("\n🤖 SmartAdmit: ", end="")
            lines = response.split("\n")
            for i, line in enumerate(lines):
                if i > 0:
                    print("\n             ", end="")
                print(line, end="")
            
            print()
        except ValueError as e:
            logger.error(f"Validation error: {str(e)}")
            print(f"\n输入有误: {str(e)}")
        except ConnectionError as e:
            logger.error(f"Network error: {str(e)}")
            print("\n网络连接异常，请检查网络后重试")
        except Exception as e:
            logger.error(f"Unexpected error during initial response: {str(e)}")
            print("\n抱歉，系统出现异常，请稍后再试")
        
        while True:
            user_input = input("\n👤 你: ").strip()
            
            if not user_input:
                continue
            
            if user_input.startswith("/"):
                if handle_command(user_input, conversation_manager, recorder):
                    break
                continue
            
            recorder.save_message("user", user_input)
            
            try:
                logger.info("Processing user input")
                
                progress = ProgressDisplay()
                
                def progress_callback(step):
                    progress.update(step)
                
                try:
                    progress.start("正在处理你的请求...")
                    response = conversation_manager.generate_response(user_input, progress_callback)
                finally:
                    progress.stop()
                
                recorder.save_message("assistant", response)
                
                print("\n🤖 SmartAdmit: ", end="")
                lines = response.split("\n")
                for i, line in enumerate(lines):
                    if i > 0:
                        print("\n             ", end="")
                    print(line, end="")
                
                print()
            
            except ValueError as e:
                logger.error(f"Validation error: {str(e)}")
                print(f"\n输入有误: {str(e)}")
            except ConnectionError as e:
                logger.error(f"Network error: {str(e)}")
                print("\n网络连接异常，请检查网络后重试")
            except Exception as e:
                logger.error(f"Unexpected error during response generation: {str(e)}")
                print("\n抱歉，系统出现异常，请稍后再试")
    
    except KeyboardInterrupt:
        logger.info("Conversation interrupted by user")
        recorder.end_conversation()
        print("\n\n对话已中断，感谢使用SmartAdmit！")
        conversation_manager.close()
    
    except Exception as e:
        logger.error(f"Unexpected error in main loop: {str(e)}")
        recorder.end_conversation()
        print(f"\n发生意外错误: {str(e)}")
        conversation_manager.close()

if __name__ == "__main__":
    main()