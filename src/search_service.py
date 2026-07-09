import time
import hashlib
import datetime
from typing import Dict, Any, Optional, List
from config import Config
from src.logging_config import setup_logging
from src.llm_client import LLMClient

logger = setup_logging()

class SearchService:
    @property
    def CURRENT_YEAR(self):
        return datetime.datetime.now().year
    
    SEARCH_TEMPLATES: Dict[str, str] = {
        "scores": "{college} {year_range}录取分数线",
        "rank": "{province} {year_range}高考一分一段表",
        "employment": "{major} {year_range}就业前景 薪资",
        "admission": "{college} {year_range}招生计划",
        "evaluation": "{college} 评价 口碑",
        "major_detail": "{college} {major} 学科评估",
        "warnings": "{college} 负面评价 注意事项",
        "trend": "{major} 未来发展趋势"
    }
    
    MAX_CACHE_SIZE = 100
    
    def __init__(self, llm_client: Optional[LLMClient] = None):
        logger.info("Initializing SearchService")
        self.llm_client = llm_client
        self.cache: Dict[str, Dict[str, Any]] = {}
        logger.info(f"SearchService initialized with cache capacity: {self.MAX_CACHE_SIZE}")
    
    def _get_cache_key(self, query: str) -> str:
        return hashlib.md5(query.encode()).hexdigest()
    
    def _is_cache_valid(self, cache_key: str) -> bool:
        if cache_key not in self.cache:
            return False
        cached_time = self.cache[cache_key]["timestamp"]
        is_valid = (time.time() - cached_time) < Config.SEARCH_CACHE_TTL
        if not is_valid:
            logger.debug(f"Cache entry expired for key: {cache_key}")
        return is_valid
    
    def _trim_cache(self) -> None:
        if len(self.cache) >= self.MAX_CACHE_SIZE:
            oldest_key = min(self.cache.keys(), key=lambda k: self.cache[k]["timestamp"])
            oldest_query = self.cache[oldest_key]["query"]
            del self.cache[oldest_key]
            logger.info(f"Cache trimmed, removed oldest entry: {oldest_query}")
    
    def _get_year_range(self) -> str:
        year_range = [str(self.CURRENT_YEAR - i) for i in range(4)]
        return "、".join(year_range) + "年"
    
    def search(self, query: str, search_type: Optional[str] = None) -> List[Dict[str, Any]]:
        year_range = self._get_year_range()
        
        if search_type and search_type in self.SEARCH_TEMPLATES:
            template = self.SEARCH_TEMPLATES[search_type]
            if "{year_range}" in template:
                if search_type in ["scores", "admission", "evaluation", "warnings"]:
                    query = template.format(college=query, year_range=year_range)
                elif search_type in ["employment", "trend"]:
                    query = template.format(major=query, year_range=year_range)
                else:
                    query = template.format(province=query, year_range=year_range)
            else:
                query = template.format(**{"college": query} if search_type in ["scores", "admission", "evaluation", "warnings"] else {"major": query} if search_type in ["employment", "trend"] else {"province": query})
        
        cache_key = self._get_cache_key(query)
        
        if self._is_cache_valid(cache_key):
            logger.info(f"Cache hit for query: {query}")
            return self.cache[cache_key]["results"]
        
        if self.llm_client is None:
            logger.error("LLMClient is not initialized, cannot perform web search")
            return []
        
        logger.info(f"Performing web search for: {query}")
        results = self.llm_client.web_search(query, count=Config.MAX_SEARCH_RESULTS)
        
        self._trim_cache()
        self.cache[cache_key] = {
            "timestamp": time.time(),
            "query": query,
            "results": results
        }
        
        logger.info(f"Web search completed, got {len(results)} results, cached")
        return results
    
    def search_college_scores(self, college_name: str) -> List[Dict[str, Any]]:
        logger.debug(f"search_college_scores called with: {college_name}")
        return self.search(college_name, "scores")
    
    def search_province_rank(self, province: str) -> List[Dict[str, Any]]:
        logger.debug(f"search_province_rank called with: {province}")
        return self.search(province, "rank")
    
    def search_major_employment(self, major: str) -> List[Dict[str, Any]]:
        logger.debug(f"search_major_employment called with: {major}")
        return self.search(major, "employment")
    
    def search_college_admission(self, college_name: str) -> List[Dict[str, Any]]:
        logger.debug(f"search_college_admission called with: {college_name}")
        return self.search(college_name, "admission")
    
    def search_college_evaluation(self, college_name: str) -> List[Dict[str, Any]]:
        logger.debug(f"search_college_evaluation called with: {college_name}")
        return self.search(college_name, "evaluation")
    
    def search_major_detail(self, college_name: str, major: str) -> List[Dict[str, Any]]:
        logger.debug(f"search_major_detail called with: {college_name}, {major}")
        return self.search(f"{college_name} {major}", "major_detail")
    
    def search_college_warnings(self, college_name: str) -> List[Dict[str, Any]]:
        logger.debug(f"search_college_warnings called with: {college_name}")
        return self.search(college_name, "warnings")
    
    def search_trend(self, major: str) -> List[Dict[str, Any]]:
        logger.debug(f"search_trend called with: {major}")
        return self.search(major, "trend")
    
    def close(self) -> None:
        logger.info("Closing SearchService")
        logger.info(f"SearchService closed, cache size: {len(self.cache)}")