import os
import sys
import unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.skills.skill_loader import SkillLoader

class TestSkillLoader(unittest.TestCase):
    def setUp(self):
        self.test_skill_content = """---
name: smartadmit_consultant
title: 高考志愿填报智能顾问
description: 以自然对话方式帮助考生进行高考志愿填报
required_fields:
  - province
  - score
  - rank
---

# 角色定位
你是一名专业的高考志愿填报智能顾问。

# 辅导技能说明
## 引导对话能力
- 通过开放式问题引导考生思考

## 质疑思维能力
- 质疑考生对院校的认知

## 倒推志愿逻辑
- 从职业目标倒推专业选择

# 思维链框架
1. 建立信任
2. 分数定位
3. 专业研判

# 分析方法
- 三年平均位次基准法

# 输出指导
- 以自然对话方式与考生交流

# 工具调用
- search_college_scores
"""

    def test_load_skill(self):
        skill_loader = SkillLoader()
        skill = skill_loader.get_skill()
        
        self.assertIsNotNone(skill)
        self.assertIn("meta", skill)
        self.assertIn("sections", skill)
        self.assertIn("full_content", skill)
        
        meta = skill["meta"]
        self.assertEqual(meta.get("name"), "smartadmit_consultant")
        self.assertEqual(meta.get("title"), "高考志愿填报智能顾问")
        self.assertIn("以自然对话方式帮助考生进行高考志愿填报", meta.get("description", ""))
        self.assertIn("省份", meta.get("required_fields", []))
        self.assertIn("分数", meta.get("required_fields", []))
        self.assertIn("排名位次", meta.get("required_fields", []))
        
        sections = skill["sections"]
        self.assertIn("角色定位", sections)
        self.assertIn("辅导技能说明", sections)
        self.assertIn("思维链框架", sections)
        self.assertIn("分析方法", sections)
        self.assertIn("输出指导", sections)
        self.assertIn("工具调用", sections)
        
        self.assertIn("专业的高考志愿填报智能顾问", sections["角色定位"])
        self.assertIn("开放式问题引导考生思考", sections["辅导技能说明"])
        self.assertIn("三年平均位次基准法", sections["分析方法"])

    def test_get_skill_prompt(self):
        skill_loader = SkillLoader()
        prompt = skill_loader.get_skill_prompt()
        
        self.assertIsNotNone(prompt)
        self.assertIn("高考志愿填报智能顾问", prompt)
        self.assertIn("角色定位", prompt)
        self.assertIn("辅导技能说明", prompt)
        self.assertIn("思维链框架", prompt)
        self.assertIn("分析方法", prompt)
        self.assertIn("输出指导", prompt)
        self.assertIn("工具调用", prompt)

    def test_get_required_fields(self):
        skill_loader = SkillLoader()
        fields = skill_loader.get_required_fields()
        
        self.assertIsInstance(fields, list)
        self.assertIn("省份", fields)
        self.assertIn("分数", fields)
        self.assertIn("排名位次", fields)
        self.assertIn("学科组合", fields)
        self.assertIn("专业偏好", fields)
        self.assertIn("家庭经济情况", fields)

    def test_list_skills(self):
        skill_loader = SkillLoader()
        skills = skill_loader.list_skills()
        
        self.assertEqual(len(skills), 1)
        self.assertIn("meta", skills[0])

if __name__ == "__main__":
    unittest.main()