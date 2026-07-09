# SmartAdmit - 高考志愿填报智能助手技术博客

## 一、项目背景与问题

### 1.1 高考志愿填报的痛点

高考志愿填报是每个考生和家庭面临的重大决策，但这个过程充满挑战：

- **信息过载**：全国有2000多所高校，数千个专业，信息繁杂且分散
- **决策难度高**：需要综合考虑分数、位次、专业、城市、就业等多个维度
- **缺乏专业指导**：大多数家庭缺乏专业的志愿填报知识和经验
- **时间紧迫**：高考出分后只有短短几天时间进行志愿填报
- **风险高**：一次填报失误可能导致落榜或被调剂到不理想的专业

### 1.2 传统解决方案的不足

传统的志愿填报方式主要有以下问题：

- **纸质资料**：查阅厚厚的招生章程和录取分数线书籍，效率低下
- **简单工具**：一些志愿填报软件仅提供分数匹配，缺乏深度分析
- **人工咨询**：专业咨询费用高昂，且咨询师水平参差不齐
- **信息滞后**：无法获取最新的招生政策和就业数据

### 1.3 我们的解决方案

SmartAdmit 利用大语言模型技术，打造一个智能志愿填报助手，具备以下核心能力：

- **自然对话交互**：通过对话方式收集考生信息，模拟专业咨询师的沟通方式
- **智能信息收集**：自动识别考生提供的关键信息（分数、位次、专业偏好等）
- **动态院校推荐**：根据收集的信息实时调整推荐方案
- **深度质疑引导**：通过开放式问题帮助考生深入思考自己的选择
- **实时信息检索**：联网获取最新的分数线、招生计划和就业数据

---

## 二、关键技术实现

### 2.1 架构设计

SmartAdmit 采用模块化架构，主要包含以下核心模块：

```
┌─────────────────────────────────────────────────────────────┐
│                      交互层 (main.py)                       │
│                命令行界面、对话流程控制                       │
├─────────────────────────────────────────────────────────────┤
│                  对话管理层 (conversation_manager.py)        │
│         LLM调用、信息提取、搜索管理、推荐生成                  │
├─────────────────────────────────────────────────────────────┤
│              技能系统 (skills/SKILL.md + skill_loader.py)    │
│           角色定位、辅导技能、思维链框架、分析方法             │
├─────────────────────────────────────────────────────────────┤
│              数据层 (student_info_manager.py)                │
│             考生信息管理、状态追踪、持久化存储                 │
├─────────────────────────────────────────────────────────────┤
│  服务层：LLM客户端 | 院校数据服务 | 搜索服务 | 日志服务        │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 自然语言信息提取

**问题**：如何从考生的自然语言对话中提取结构化信息？

**解决方案**：使用大模型进行结构化信息提取，而非传统的正则表达式：

```python
def extract_structured_info_from_conversation(self):
    conversation_text = "\n".join(
        [f"{msg['role']}: {msg['content']}" for msg in self.conversation_history]
    )
    
    extract_prompt = f"""请从以下对话内容中提取考生信息和推荐院校，返回JSON格式。

[对话内容]
{conversation_text}

[提取要求]
1. 提取考生基本信息：province、score、rank、subjects
2. 提取考生偏好：city_preference、major_preference、major_acceptance
3. 提取职业规划：employment_tendency、graduate_study、civil_service、study_abroad、career_goal
4. 提取家庭背景：family_background、industry_resources、budget
5. 提取推荐院校：recommendations(数组，格式为"层次-院校名称")
6. 如果某字段没有信息，返回空字符串或空数组
7. 只返回JSON格式，不要包含其他文字
"""
    
    result = self.llm_client.chat(messages)
    structured_data = json.loads(result)
    return structured_data
```

**亮点**：
- 使用大模型进行信息提取，比正则表达式更准确、更灵活
- 支持复杂的自然语言表达，无需编写大量正则规则
- 返回标准化的JSON格式，便于后续处理和存储

### 2.3 实时进度展示

**问题**：如何让用户了解系统正在处理中，避免长时间等待？

**解决方案**：实现进度展示类，在处理过程中显示实时步骤和打点动画：

```python
class ProgressDisplay:
    def __init__(self):
        self.running = False
        self.current_step = ""
        self.thread = None
    
    def _dot_animation(self):
        dots = ""
        while self.running:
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
        self.current_step = step
    
    def stop(self):
        self.running = False
```

**进度步骤**：
- 正在初始化对话...
- 正在准备对话数据...
- 正在请求大模型...
- 正在检索信息，检索关键词：XXXX
- 正在总结搜索结果：XXXX

**亮点**：使用独立线程显示打点动画，不阻塞主流程，每个步骤隔行显示，用户体验良好。

### 2.4 API重试机制

**问题**：大模型接口调用可能失败，如何保证系统稳定性？

**解决方案**：实现带指数退避的重试机制，重试间隔为5秒：

```python
def _retry_with_backoff(self, func, max_retries=3, initial_delay=5.0):
    delay = initial_delay
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if not self._is_retryable_exception(e):
                raise
            if attempt < max_retries - 1:
                time.sleep(delay)
                delay *= 2
            else:
                raise
```

**亮点**：支持429、500、502、503、504等可重试状态码，使用指数退避策略，最多重试3次。

### 2.5 动态年份计算

**问题**：如何确保系统始终使用当年的高考信息？

**解决方案**：在提示词中动态计算当前年份及历史年份：

```python
import datetime

_current_year = datetime.datetime.now().year
_prev_year = _current_year - 1
_prev_2_year = _current_year - 2
_prev_3_year = _current_year - 3

SHARED_INSTRUCTIONS = f"""
[核心指令]
...
10. 当前年份为{_current_year}年，所有涉及高考分数线、招生计划、位次数据等信息均以{_current_year}年为准
...
[搜索指令]
- 院校{_current_year}年录取分数线
- 省份{_current_year}年高考位次数据（一分一段表）
- 参考{_prev_year}-{_prev_3_year}年历史分数线数据进行对比分析
"""
```

**亮点**：系统自动获取当前年份，无需手动更新代码，确保信息的时效性和准确性。

### 2.6 统一Skill架构

**问题**：如何让大模型具备专业的志愿填报咨询能力？

**解决方案**：设计统一的Skill系统，包含：

- **角色定位**：定义大模型作为专业志愿填报顾问的身份
- **辅导技能说明**：引导对话能力、质疑思维能力、倒推志愿逻辑
- **思维链框架**：建立信任→分数定位→专业研判→三维取舍→风险控制→个性化适配
- **分析方法**：三年平均位次基准法、就业三维验证法、专业壁垒评估模型等
- **输出指导**：自然对话、动态推荐、风险提示等要求

**效果**：通过Skill系统，大模型能够按照专业的咨询流程与考生对话，提供高质量的建议。

### 2.4 动态院校推荐

**问题**：如何根据考生信息实时调整院校推荐？

**解决方案**：实现多维度筛选和动态调整机制：

```python
def get_college_data_for_prompt(self):
    filters = {}
    if self.user_info["preferences"].get("city_preference"):
        filters["city"] = self.user_info["preferences"]["city_preference"]
    if self.user_info["preferences"].get("major_preference"):
        filters["major"] = self.user_info["preferences"]["major_preference"]
    
    colleges = self.college_service.get_matching_colleges(filters)
    return self.college_service.get_colleges_for_prompt(colleges)
```

**特点**：
- 支持按城市、专业、类型等多维度筛选
- 推荐分为冲刺/稳妥/保底三个层次
- 每个层次推荐1-2所院校，避免信息过载

### 2.5 联网搜索与结果总结

**问题**：如何获取最新的招生数据和就业信息？

**解决方案**：集成智谱AI Web Search API，实现：

```python
def summarize_search_results(self, query, results):
    summary_prompt = f"""请总结以下搜索结果，用简洁的语言告知用户：
    搜索关键词：{query}
    搜索结果：{results_text}
    总结要求：
    1. 只返回总结后的内容，不要列出原始搜索结果
    2. 语言自然流畅，适合直接告知用户
    3. 如果有多个结果，整合关键信息
    4. 不要提到"搜索"、"网页"、"来源"等词汇
    """
    
    summary = self.llm_client.chat(messages)
    return summary
```

**亮点**：
- 搜索结果由大模型总结后呈现，不直接展示原始搜索结果
- 自动搜索当年及最近3年数据进行综合判断
- 支持多种搜索类型：分数线、位次、就业、招生计划等

### 2.6 考生信息持久化

**问题**：如何在多次对话中保持考生信息的连续性？

**解决方案**：设计考生信息管理系统，实现：

```python
def get_conversation_state(self):
    has_basic = self.has_basic_info()
    has_recs = self.has_recommendations()
    
    if not has_basic:
        return "collecting_info"
    elif has_basic and not has_recs:
        return "needs_recommendations"
    else:
        return "ready_for_questioning"
```

**状态管理**：
- `collecting_info`：正在收集考生基本信息
- `needs_recommendations`：已有基本信息，需要生成推荐院校
- `ready_for_questioning`：已有基本信息和推荐院校，可以进行质疑和引导对话

### 2.7 对话结束建议生成

**问题**：如何在对话结束时提供有价值的总结？

**解决方案**：生成针对性建议，而非简单总结：

```python
def generate_end_advice(self):
    advice_prompt = f"""请根据对话内容，给考生提供以下建议：
    1. 建议考生可以进一步了解哪些信息
    2. 提醒考生需要注意哪些风险
    3. 建议考生理清哪些思路问题
    4. 语言简洁明了，实用性强
    5. 不要生成对话总结，只给出建议
    """
```

---

## 三、项目亮点

### 3.1 自然对话流程

不同于传统的问卷式信息收集，SmartAdmit通过自然对话方式收集信息，让考生感觉像是在与专业咨询师交流。

### 3.2 质疑思维引导

系统不仅仅是收集信息，更重要的是通过质疑和引导帮助考生深入思考：

- "你为什么觉得这所学校适合你？"
- "你对这个专业的了解有多少？"
- "读研对你的职业发展真的必要吗？"

### 3.3 倒推志愿逻辑

从职业目标出发，倒推专业选择、院校层次、分数位次要求，形成完整的决策链条。

### 3.4 实时信息同步

对话过程中，考生信息和推荐院校实时保存，即使中断对话也不会丢失数据。

### 3.5 多维度风险提示

在结束建议中，系统会提醒考生注意：
- 退档风险：位次匹配度、服从调剂情况
- 专业调剂风险：被调到不喜欢的专业
- 地域适应风险：生活成本、气候差异
- 就业风险：行业变化、竞争压力

### 3.6 智能年份处理

搜索年份通过代码动态获取，无需手动维护，确保系统长期可用。

---

## 四、技术经验

### 4.1 大模型应用经验

1. **Prompt Engineering**：精心设计的系统提示词是大模型输出质量的关键
2. **信息提取**：正则表达式是从自然语言中提取结构化信息的有效手段
3. **思维链引导**：通过Skill系统引导大模型按照专业流程思考
4. **结果总结**：让大模型总结搜索结果可以提升用户体验

### 4.2 系统设计经验

1. **模块化架构**：清晰的模块划分便于维护和扩展
2. **状态管理**：明确的状态机设计可以简化复杂的对话流程
3. **数据持久化**：合理的持久化策略确保用户数据的安全性和连续性
4. **日志系统**：完善的日志记录便于问题排查和系统优化

### 4.3 实践教训

1. **信息提取的复杂性**：自然语言表达方式多样，需要支持多种模式
2. **数据一致性**：多个模块共享数据时，需要确保数据同步
3. **用户体验**：错误处理和友好提示对用户体验至关重要
4. **测试覆盖**：完善的测试用例可以确保代码质量和功能正确性

---

## 五、使用效果

### 5.1 功能验证

通过单元测试验证，所有59个测试用例全部通过，覆盖：

- 配置管理
- 院校数据服务
- 搜索服务
- 对话管理
- 考生信息管理
- 记录器

### 5.2 用户交互示例

**首次对话**：
```
🤖 SmartAdmit: 你好！我是SmartAdmit高考志愿填报智能助手。我需要收集一些信息来帮助你进行志愿填报，包括：省份、分数、位次、科目组合、家庭社会经济信息、院校专业兴趣、就学地点、就业兴趣、是否想考研、考公或出国深造等。请问你是哪个省份的考生？
```

**信息收集**：
```
👤 我是山东省的考生，高考分数650分，全省排名5000名，选科是物理化学，我想学计算机专业，想去北京上学。
🤖 SmartAdmit: 好的，我已经记录了你的信息。你提到想学计算机专业，请问你了解计算机专业的具体课程设置和就业方向吗？你未来有考研的打算吗？
```

**院校推荐**：
```
🤖 SmartAdmit: 根据你的分数和位次，我为你推荐以下院校：
冲刺：北京大学、清华大学
稳妥：北京航空航天大学、北京邮电大学
保底：北京理工大学、北京交通大学

对于每所学校，我可以提供更详细的信息，你想了解哪所学校？
```

**质疑引导**：
```
🤖 SmartAdmit: 你提到想去北京上学，是因为北京的发展机会更多吗？还是有其他考虑？如果去北京上学，你了解北京的生活成本吗？
```

**结束对话**：
```
👤 你: /end

对话已结束，感谢使用SmartAdmit！
```

系统直接退出，对话记录会被保存，但考生信息不会持久化到文件中。

---

## 六、存在的问题与改进方向

### 6.1 当前问题

1. **信息提取精度**：正则表达式的信息提取方式有限，对于复杂表达可能无法准确识别
2. **LLM调用稳定性**：网络波动或API限流可能导致响应失败
3. **数据更新频率**：内置院校数据需要定期更新
4. **多轮对话管理**：长对话时可能出现上下文丢失问题
5. **用户意图识别**：复杂问题的意图识别能力有限

### 6.2 改进方向

1. **引入意图识别模型**：使用更先进的NLP技术进行信息提取
2. **增加容错机制**：对LLM调用失败增加重试和降级策略
3. **数据自动化更新**：定期从官方渠道获取最新院校数据
4. **对话摘要优化**：长对话时自动生成对话摘要，减少上下文长度
5. **增加多模态支持**：支持语音输入、图片上传等多种交互方式
6. **用户画像构建**：基于对话历史构建更完整的用户画像

### 6.3 未来规划

- **移动端适配**：开发手机App，方便考生随时使用
- **数据可视化**：提供志愿填报方案的可视化展示
- **社交功能**：支持考生之间交流经验和分享方案
- **家长端**：为家长提供辅助决策界面
- **AI面试模拟**：帮助考生准备大学面试

---

## 七、结语

SmartAdmit 通过大语言模型技术，为高考志愿填报提供了一种全新的解决方案。它不仅是一个工具，更是一个专业的志愿填报顾问，通过自然对话和深度引导，帮助考生做出更明智的选择。

虽然当前还存在一些不足之处，但随着技术的不断进步和用户反馈的持续优化，SmartAdmit 将成为高考志愿填报领域的得力助手，帮助更多考生实现他们的大学梦想。

---

## 附录：项目文件结构

```
SmartAdmit/
├── main.py                    # 主入口
├── config.py                  # 配置管理
├── .env                       # 环境变量
├── .gitignore                 # Git忽略配置
├── requirements.txt           # 依赖列表
├── README.md                  # 项目说明
├── TECH_BLOG.md               # 技术博客
├── data/
│   ├── colleges.json          # 院校数据
│   ├── student_info.json      # 考生信息
│   └── conversations/         # 对话记录
├── src/
│   ├── llm_client.py          # LLM客户端
│   ├── conversation_manager.py # 对话管理
│   ├── college_service.py     # 院校数据服务
│   ├── search_service.py      # 搜索服务
│   ├── recorder.py            # 记录器
│   ├── prompts.py             # 提示词定义
│   ├── logging_config.py      # 日志配置
│   ├── student_info_manager.py # 考生信息管理
│   └── skills/
│       ├── SKILL.md           # 统一Skill定义
│       └── skill_loader.py    # Skill加载器
└── tests/
    ├── test_config.py         # 配置测试
    ├── test_college_service.py # 院校服务测试
    ├── test_search_service.py  # 搜索服务测试
    ├── test_conversation_manager.py # 对话管理测试
    ├── test_recorder.py        # 记录器测试
    ├── test_skill_loader.py    # Skill加载器测试
    └── test_student_info_manager.py # 考生信息管理测试
```