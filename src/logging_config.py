import logging
import os
import datetime
from config import Config

_smartadmit_configured = False

def setup_logging():
    log_dir = os.path.dirname(Config.LOG_FILE)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir, exist_ok=True)
    
    log_filename = os.path.basename(Config.LOG_FILE)
    log_name, log_ext = os.path.splitext(log_filename)
    today = datetime.datetime.now().strftime("%Y%m%d")
    log_file = os.path.join(log_dir, f"{log_name}_{today}{log_ext}")
    
    level = getattr(logging, Config.LOG_LEVEL.upper(), logging.INFO)
    
    logger = logging.getLogger("smartadmit")
    logger.setLevel(level)
    
    global _smartadmit_configured
    if _smartadmit_configured:
        return logger
    
    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(module)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    _smartadmit_configured = True
    
    return logger