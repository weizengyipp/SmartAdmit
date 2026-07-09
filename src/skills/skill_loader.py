import os
import re
from typing import Dict, Any, List


class SkillLoader:
    def __init__(self, skills_dir: str | None = None):
        if skills_dir is None:
            skills_dir = os.path.join(os.path.dirname(__file__))
        self.skills_dir = skills_dir
        self.skill: Dict[str, Any] = {}
        self._load_skill()

    def _load_skill(self):
        skill_file = os.path.join(self.skills_dir, "SKILL.md")
        if os.path.exists(skill_file):
            try:
                self.skill = self._parse_skill(skill_file)
            except Exception as e:
                print(f"Failed to load skill: {e}")

    def _parse_skill(self, skill_file: str) -> Dict[str, Any]:
        with open(skill_file, "r", encoding="utf-8") as f:
            content = f.read()

        parts = content.split("---")
        if len(parts) < 3:
            return {"meta": {}, "sections": {}, "full_content": content}

        front_matter = parts[1].strip()
        body = parts[2].strip()

        meta = {}
        current_key = None
        current_list = []
        
        for line in front_matter.split("\n"):
            stripped_line = line.strip()
            if not stripped_line or stripped_line.startswith("#"):
                continue
            
            if ":" in stripped_line and not stripped_line.startswith("-"):
                if current_key and current_list:
                    meta[current_key] = current_list
                    current_list = []
                
                key, value = stripped_line.split(":", 1)
                current_key = key.strip()
                value = value.strip()
                
                if value.startswith("[") and value.endswith("]"):
                    items = re.findall(r'"([^"]*)"|(\w+)', value)
                    meta[current_key] = [item[0] or item[1] for item in items if item[0] or item[1]]
                elif value:
                    meta[current_key] = value
                else:
                    current_list = []
            elif stripped_line.startswith("-") and current_key:
                item = stripped_line[1:].strip()
                item = item.strip('"').strip("'")
                current_list.append(item)
        
        if current_key and current_list:
            meta[current_key] = current_list

        sections = {}
        current_section = None
        section_content = []

        for line in body.split("\n"):
            if line.startswith("# "):
                if current_section:
                    sections[current_section] = "\n".join(section_content).strip()
                current_section = line[2:].strip()
                section_content = []
            else:
                section_content.append(line)

        if current_section:
            sections[current_section] = "\n".join(section_content).strip()

        return {
            "meta": meta,
            "sections": sections,
            "full_content": content
        }

    def get_skill(self) -> Dict[str, Any]:
        return self.skill

    def get_skill_prompt(self) -> str:
        skill = self.get_skill()
        if not skill:
            return ""

        sections = skill.get("sections", {})
        meta = skill.get("meta", {})

        prompt_parts = []

        if meta.get("title"):
            prompt_parts.append(f"# {meta['title']}")

        if meta.get("description"):
            prompt_parts.append(f"## 技能描述\n{meta['description']}")

        if sections.get("角色定位"):
            prompt_parts.append(f"## 角色定位\n{sections['角色定位']}")

        if sections.get("辅导技能说明"):
            prompt_parts.append(f"## 辅导技能说明\n{sections['辅导技能说明']}")

        if sections.get("思维链框架"):
            prompt_parts.append(f"## 思维链框架\n{sections['思维链框架']}")

        if sections.get("分析方法"):
            prompt_parts.append(f"## 分析方法\n{sections['分析方法']}")

        if sections.get("输出指导"):
            prompt_parts.append(f"## 输出指导\n{sections['输出指导']}")

        if sections.get("工具调用"):
            prompt_parts.append(f"## 工具调用\n{sections['工具调用']}")

        return "\n\n".join(prompt_parts)

    def get_required_fields(self) -> List[str]:
        skill = self.get_skill()
        return skill.get("meta", {}).get("required_fields", [])

    def list_skills(self) -> List[Dict[str, Any]]:
        return [self.skill] if self.skill else []