import re
import json
import datetime
from src.llm_client import LLMClient
from src.college_service import CollegeService
from src.search_service import SearchService
from src.prompts import build_system_prompt, build_summary_prompt
from src.skills.skill_loader import SkillLoader
from src.logging_config import setup_logging

logger = setup_logging()

class ConversationManager:
    def __init__(self, llm_client=None):
        logger.info("Initializing ConversationManager")
        self.llm_client = llm_client or LLMClient()
        self.college_service = CollegeService()
        self.search_service = SearchService(self.llm_client)
        self.skill_loader = SkillLoader()
        
        self.user_info = {
            "basic": {},
            "preferences": {},
            "career_planning": {},
            "family_background": {}
        }
        self.conversation_history = []
        self.search_records = []
        self.recommendations = []
        
        logger.info("ConversationManager initialized successfully")
    
    def update_user_info(self, key, value):
        category = None
        if key in ["province", "score", "rank", "subjects", "special_requirements"]:
            category = "basic"
        elif key in ["city_preference", "major_preference", "major_acceptance"]:
            category = "preferences"
        elif key in ["employment_tendency", "graduate_study", "civil_service", "study_abroad", "career_goal", "obedience_policy"]:
            category = "career_planning"
        elif key in ["family_background", "industry_resources", "budget"]:
            category = "family_background"
        
        if category:
            self.user_info[category][key] = value
            logger.info(f"Updated user info: {category}.{key} = {value}")
    
    def extract_user_info(self, response):
        pass
    
    def _extract_and_update_user_info(self, user_input):
        logger.info("Extracting user info from input using LLM")
        
        extract_prompt = f"""请从以下用户输入中提取结构化信息，只返回JSON格式。

[用户输入]
{user_input}

[已有的用户信息]
{json.dumps(self.user_info, ensure_ascii=False)}

[需要提取的字段]
1. basic: province(省份)、score(分数)、rank(位次)、subjects(选科组合)
2. preferences: city_preference(城市偏好)、major_preference(专业偏好)
3. career_planning: employment_tendency(就业倾向)、graduate_study(读研计划)、civil_service(考公意向)、study_abroad(留学计划)
4. family_background: family_background(家庭背景)、budget(经济预算)

[提取规则]
1. 如果用户输入中包含某个字段的信息，提取并更新该字段
2. 如果用户输入中没有包含某个字段的信息，保留已有值不变
3. 只返回更新后的字段，不需要返回所有字段
4. 只返回JSON格式，不要包含其他文字
5. JSON格式示例：{{"basic": {{"province": "福建", "score": "590"}}, "preferences": {{"major_preference": "临床医学"}}}}
"""
        
        messages = [
            {"role": "system", "content": "你是一个专业的信息提取助手，请准确提取信息并返回JSON格式。"},
            {"role": "user", "content": extract_prompt}
        ]
        
        try:
            result = self.llm_client.chat(messages)
            
            start_idx = result.find("{")
            end_idx = result.rfind("}") + 1
            if start_idx != -1 and end_idx != -1:
                json_str = result[start_idx:end_idx]
                extracted_data = json.loads(json_str)
                
                if extracted_data.get("basic"):
                    for k, v in extracted_data["basic"].items():
                        if v:
                            self.update_user_info(k, v)
                
                if extracted_data.get("preferences"):
                    for k, v in extracted_data["preferences"].items():
                        if v:
                            self.update_user_info(k, v)
                
                if extracted_data.get("career_planning"):
                    for k, v in extracted_data["career_planning"].items():
                        if v:
                            self.update_user_info(k, v)
                
                if extracted_data.get("family_background"):
                    for k, v in extracted_data["family_background"].items():
                        if v:
                            self.update_user_info(k, v)
                
                logger.info(f"User info updated from extraction: {json.dumps(self.user_info, ensure_ascii=False)}")
            else:
                logger.debug("No JSON found in extraction response")
        except json.JSONDecodeError as e:
            logger.debug(f"JSON decode error during extraction: {str(e)}")
        except Exception as e:
            logger.error(f"Failed to extract user info: {str(e)}")
    
    def extract_search_queries(self, text):
        pattern = r"【搜索:(.*?)】"
        queries = re.findall(pattern, text)
        if queries:
            logger.debug(f"Extracted {len(queries)} search queries: {queries}")
        return queries
    
    def perform_search(self, query, progress_callback=None):
        logger.info(f"Performing search: {query}")
        results = self.search_service.search(query)
        self.search_records.append({
            "query": query,
            "time": self._get_current_time(),
            "results": len(results)
        })
        logger.info(f"Search completed, got {len(results)} results")
        return results
    
    def _get_current_time(self):
        return datetime.datetime.now().isoformat()
    
    def summarize_search_results(self, query, results):
        if not results:
            return ""
        
        results_text = "\n".join([
            f"{i+1}. {result.get('title', '')}: {result.get('content', '')[:200]}"
            for i, result in enumerate(results[:5])
        ])
        
        summary_prompt = f"""请总结以下搜索结果，用简洁的语言告知用户：

搜索关键词：{query}

搜索结果：
{results_text}

总结要求：
1. 只返回总结后的内容，不要列出原始搜索结果
2. 语言自然流畅，适合直接告知用户
3. 如果有多个结果，整合关键信息
4. 不要提到"搜索"、"网页"、"来源"等词汇
"""
        
        messages = [
            {"role": "system", "content": "你是一个专业的信息总结助手"},
            {"role": "user", "content": summary_prompt}
        ]
        
        try:
            summary = self.llm_client.chat(messages)
            logger.info("Search results summarized successfully")
            return summary
        except Exception as e:
            logger.error(f"Failed to summarize search results: {str(e)}")
            return ""
    
    def get_college_data_for_prompt(self):
        filters = {}
        if self.user_info["preferences"].get("city_preference"):
            filters["city"] = self.user_info["preferences"]["city_preference"]
        if self.user_info["preferences"].get("major_preference"):
            filters["major"] = self.user_info["preferences"]["major_preference"]
        
        colleges = self.college_service.get_matching_colleges(filters)
        logger.debug(f"Found {len(colleges)} matching colleges with filters: {filters}")
        return self.college_service.get_colleges_for_prompt(colleges)
    
    def format_user_info(self):
        info_parts = []
        
        if self.user_info["basic"]:
            info_parts.append("基本信息：")
            for k, v in self.user_info["basic"].items():
                info_parts.append(f"  {k}: {v}")
        
        if self.user_info["preferences"]:
            info_parts.append("偏好信息：")
            for k, v in self.user_info["preferences"].items():
                info_parts.append(f"  {k}: {v}")
        
        if self.user_info["career_planning"]:
            info_parts.append("职业规划：")
            for k, v in self.user_info["career_planning"].items():
                info_parts.append(f"  {k}: {v}")
        
        if self.user_info["family_background"]:
            info_parts.append("家庭背景：")
            for k, v in self.user_info["family_background"].items():
                info_parts.append(f"  {k}: {v}")
        
        result = "\n".join(info_parts) if info_parts else "尚未收集到考生信息"
        return result
    
    def format_conversation_history(self):
        history = []
        for msg in self.conversation_history[-10:]:
            role = "用户" if msg["role"] == "user" else "助手"
            history.append(f"{role}: {msg['content']}")
        return "\n".join(history)
    
    def process_search_queries(self, response, progress_callback=None):
        search_queries = self.extract_search_queries(response)
        if search_queries:
            for query in search_queries:
                if progress_callback:
                    progress_callback(f"正在检索信息，检索关键词：{query}")
                results = self.perform_search(query, progress_callback)
                if progress_callback:
                    progress_callback(f"正在总结搜索结果：{query}")
                summary = self.summarize_search_results(query, results)
                response = response.replace(f"【搜索:{query}】", summary)
        return response
    
    def _get_stage_instruction(self):
        missing_fields = self.get_missing_fields()
        state = self.get_conversation_state()
        
        if state == "collecting_info" and missing_fields:
            fields_str = "、".join(missing_fields)
            return f"""
[当前阶段指令 - 信息收集阶段]
注意：你目前处于信息收集阶段，必须先收集以下缺失信息才能进入推荐阶段：{fields_str}

提问规则：
1. 每次收集3-4项信息，不要一次性提出收集过多项. 提问规则：每次回复最多包含3-4项信息，将问题按相关性分组（基本信息、专业偏好、职业规划、家庭背景），逐步引导考生提供信息，避免给考生造成压力。信息
2. 将问题按相关性分组（如：基本信息组、偏好组、职业规划组），逐步提问
3. 先问最重要的信息（省份、分数、位次、选科组合），再问其他信息
4. 如果考生一次性提供了多个信息，要给予肯定，然后继续收集剩余信息

在此阶段，禁止直接推荐院校！
即使考生询问推荐，也应先礼貌地引导考生提供缺失的信息。
请使用友好、鼓励性的语言逐步引导考生提供信息。
"""
        elif state == "needs_recommendations":
            return """
[当前阶段指令 - 推荐准备阶段]
注意：考生基本信息已收集，但尚未生成院校推荐。
请根据收集到的信息，为考生推荐冲刺/稳妥/保底三类院校。
推荐前可以先确认考生的职业规划和家庭背景，确保推荐更加精准。
"""
        else:
            return """
[当前阶段指令 - 推荐与咨询阶段]
注意：考生信息已收集完毕，院校推荐已生成。
请根据考生的问题进行详细解答，提供专业的志愿填报建议。
可以深入分析院校详情、专业前景、就业情况等。
"""
    
    def generate_response(self, user_input, progress_callback=None):
        logger.info(f"Generating response for input")
        
        self.conversation_history.append({"role": "user", "content": user_input})
        
        if progress_callback:
            progress_callback("正在准备对话数据...")
        
        college_data = self.get_college_data_for_prompt()
        user_info_str = self.format_user_info()
        conversation_history_str = self.format_conversation_history()
        
        stage_instruction = self._get_stage_instruction()
        
        logger.debug("Building system prompt")
        system_prompt = build_system_prompt(
            college_data=college_data,
            user_info=user_info_str,
            conversation_history=conversation_history_str
        )
        
        system_prompt = stage_instruction + "\n\n" + system_prompt
        
        messages = [
            {"role": "system", "content": system_prompt},
            *self.conversation_history[-5:]
        ]
        
        try:
            if progress_callback:
                progress_callback("正在请求大模型...")
            
            response = self.llm_client.chat(messages)
            
            state = self.get_conversation_state()
            if state == "collecting_info":
                if any(keyword in response for keyword in ["冲刺", "稳妥", "保底", "推荐", "院校"]):
                    logger.warning("LLM returned recommendations during collecting_info phase, injecting corrective instruction")
                    corrective_prompt = f"""
请重新回答，你目前处于信息收集阶段，必须先收集以下缺失信息：{'、'.join(self.get_missing_fields())}
在收集完所有信息之前，不要推荐任何院校！
请用友好的方式引导考生提供缺失的信息。
"""
                    messages_correct = [
                        {"role": "system", "content": stage_instruction + "\n\n" + corrective_prompt},
                        {"role": "user", "content": user_input}
                    ]
                    response = self.llm_client.chat(messages_correct)
            
            if progress_callback:
                progress_callback("正在处理搜索查询...")
            
            response = self.process_search_queries(response, progress_callback)
            
            self._extract_and_update_user_info(user_input)
            
            self.conversation_history.append({"role": "assistant", "content": response})
            
            logger.info(f"Response generated successfully")
            return response
            
        except Exception as e:
            logger.error(f"Failed to generate response: {str(e)}")
            return "抱歉，我现在有点忙，请稍后再试。"
    
    def generate_summary(self):
        logger.info("Generating conversation summary")
        
        conversation_text = "\n".join(
            [f"{msg['role']}: {msg['content']}" for msg in self.conversation_history]
        )
        
        summary_prompt = build_summary_prompt(conversation_text)
        
        messages = [
            {"role": "system", "content": "你是一个专业的总结助手，请生成简洁明了的总结。"},
            {"role": "user", "content": summary_prompt}
        ]
        
        try:
            summary = self.llm_client.chat(messages)
            logger.info("Conversation summary generated successfully")
            return summary
        except Exception as e:
            logger.error(f"Failed to generate summary: {str(e)}")
            return "无法生成总结，请稍后再试。"
    
    def get_conversation_data(self):
        return {
            "user_info": self.user_info,
            "conversation_history": self.conversation_history,
            "search_records": self.search_records,
            "recommendations": self.recommendations
        }
    
    REQUIRED_FIELDS = [
        "province",
        "score",
        "rank",
        "subjects",
        "family_background",
        "budget",
        "major_preference",
        "city_preference",
        "employment_tendency",
        "graduate_study",
        "civil_service",
        "study_abroad"
    ]
    
    def get_conversation_state(self):
        has_basic = len(self.user_info["basic"]) > 0
        has_recs = len(self.recommendations) > 0
        
        if not has_basic:
            return "collecting_info"
        elif has_basic and not has_recs:
            return "needs_recommendations"
        else:
            return "ready_for_questioning"
    
    def get_missing_fields(self):
        all_info = {
            **self.user_info.get("basic", {}),
            **self.user_info.get("preferences", {}),
            **self.user_info.get("career_planning", {}),
            **self.user_info.get("family_background", {})
        }
        
        missing = [field for field in self.REQUIRED_FIELDS if field not in all_info or not all_info[field]]
        return missing
    
    def close(self):
        logger.info("Closing ConversationManager")
        self.llm_client.close()
        self.search_service.close()
        logger.info("ConversationManager closed")