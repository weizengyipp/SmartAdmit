import httpx
import time
import logging
import json
from typing import Dict, Any, Optional, List
from config import Config
from src.logging_config import setup_logging

logger = setup_logging()

_RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}

class LLMClient:
    def __init__(self):
        logger.info("Initializing LLMClient")
        self.api_key = Config.get_api_key()
        self.api_base = Config.ZHIPUAI_API_BASE
        self.model = Config.ZHIPUAI_MODEL
        self.client = httpx.Client(timeout=30.0)
        logger.info(f"LLMClient initialized: model={self.model}, api_base={self.api_base}")
    
    def _build_headers(self):
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def _is_retryable_exception(self, e):
        if isinstance(e, httpx.HTTPStatusError):
            return e.response.status_code in _RETRYABLE_STATUS_CODES
        if isinstance(e, (httpx.ConnectError, httpx.ReadTimeout, httpx.WriteTimeout)):
            return True
        return False
    
    def _retry_with_backoff(self, func, max_retries=3, initial_delay=5.0):
        delay = initial_delay
        for attempt in range(max_retries):
            try:
                return func()
            except Exception as e:
                if not self._is_retryable_exception(e):
                    logger.error(f"API call failed with non-retryable error: {str(e)}")
                    raise
                logger.error(f"API call failed (attempt {attempt + 1}/{max_retries}): {str(e)}")
                if attempt < max_retries - 1:
                    logger.info(f"Retrying in {delay:.1f} seconds")
                    time.sleep(delay)
                    delay *= 2
                else:
                    raise
    
    def _parse_json_response(self, response) -> Dict[str, Any]:
        try:
            content_type = response.headers.get("content-type", "")
            if "application/json" not in content_type.lower():
                logger.warning(f"Unexpected content type: {content_type}")
                return {}
            return response.json()
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {str(e)}")
            return {}
    
    def chat(self, messages, web_search=False, search_query=None) -> str:
        start_time = time.time()
        
        def _chat():
            url = f"{self.api_base}/chat/completions"
            payload = {
                "model": self.model,
                "messages": messages,
                "temperature": 0.3,
                "max_tokens": 4096
            }
            
            if web_search:
                payload["tools"] = [{
                    "type": "web_search",
                    "web_search": {"search_query": search_query} if search_query else {}
                }]
                payload["tool_choice"] = "auto"
            
            logger.info(f"Calling chat API: url={url}, model={self.model}, web_search={web_search}")
            
            response = self.client.post(url, headers=self._build_headers(), json=payload)
            response.raise_for_status()
            return self._parse_json_response(response)
        
        result = self._retry_with_backoff(_chat)
        
        elapsed_time = time.time() - start_time
        logger.info(f"Chat API call completed in {elapsed_time:.2f} seconds")
        
        if isinstance(result, dict) and "choices" in result and result["choices"]:
            choice = result["choices"][0]
            if isinstance(choice, dict) and "message" in choice:
                content_length = len(choice["message"].get("content", ""))
                logger.debug(f"Chat response content length: {content_length} characters")
                return choice["message"].get("content", "")
        
        logger.warning("Chat API returned empty or invalid response")
        return ""
    
    def web_search(self, query, count=10) -> List[Dict[str, Any]]:
        start_time = time.time()
        
        def _search():
            url = f"{self.api_base}/web_search"
            payload = {
                "search_query": query,
                "search_engine": "search_std",
                "count": count,
                "search_recency_filter": "oneYear",
                "content_size": "high"
            }
            
            logger.info(f"Calling web_search API: url={url}, query={query}, count={count}")
            
            response = self.client.post(url, headers=self._build_headers(), json=payload)
            response.raise_for_status()
            return self._parse_json_response(response)
        
        result = self._retry_with_backoff(_search)
        
        elapsed_time = time.time() - start_time
        logger.info(f"Web search API call completed in {elapsed_time:.2f} seconds")
        
        if isinstance(result, dict) and "search_result" in result:
            search_results = result["search_result"]
            if isinstance(search_results, list):
                result_count = len(search_results)
                logger.info(f"Web search returned {result_count} results")
                return search_results
        
        logger.warning("Web search API returned empty result")
        return []
    
    def close(self):
        logger.info("Closing LLMClient HTTP connection")
        self.client.close()