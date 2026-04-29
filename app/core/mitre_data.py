"""自主安全运营多智能体系统 - MITRE ATT&CK数据查询引擎"""
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class MitreData:
    """MITRE ATT&CK数据内存查询引擎"""

    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self.tactics = self._load_json("tactics.json")
        self.techniques = self._load_json("enterprise_attack_simplified.json")
        self.relationships = self._load_json("technique_relationships.json")
        self._index = {}
        self._build_index()

    def _load_json(self, filename: str) -> list | dict:
        filepath = self.data_dir / filename
        if not filepath.exists():
            logger.warning(f"MITRE数据文件不存在: {filepath}")
            return [] if filename != "technique_relationships.json" else {}
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)

    def _build_index(self):
        """构建ID→技术查找索引"""
        if isinstance(self.techniques, list):
            for t in self.techniques:
                self._index[t.get("id", "")] = t

    def get_technique(self, technique_id: str) -> dict | None:
        """按ATT&CK ID查找技术"""
        return self._index.get(technique_id)

    def get_prerequisites(self, technique_id: str) -> list[dict]:
        """获取某技术的前置技术"""
        rel = self.relationships.get(technique_id, {})
        prereq_ids = rel.get("typical_prerequisites", [])
        return [self._index.get(tid, {"id": tid, "name": tid}) for tid in prereq_ids]

    def get_next_stages(self, technique_id: str) -> list[dict]:
        """获取某技术的后续阶段技术"""
        rel = self.relationships.get(technique_id, {})
        next_ids = rel.get("typical_next_stages", [])
        return [self._index.get(tid, {"id": tid, "name": tid}) for tid in next_ids]

    def search_by_behavior(self, description: str, top_k: int = 5) -> list[dict]:
        """按行为描述搜索相关技术(关键词匹配)"""
        results = []
        desc_lower = description.lower()
        for tech in (self.techniques if isinstance(self.techniques, list) else []):
            name = tech.get("name", "").lower()
            tech_desc = tech.get("description", "").lower()
            if any(kw in name or kw in tech_desc for kw in desc_lower.split()):
                results.append(tech)
        return results[:top_k]

    def get_tactics_for_technique(self, technique_id: str) -> list[dict]:
        """获取某技术所属的战术"""
        tech = self.get_technique(technique_id)
        if not tech:
            return []
        tactic_name = tech.get("tactic", "")
        if isinstance(self.tactics, list):
            return [t for t in self.tactics if t.get("short_name", "") == tactic_name or t.get("name", "").lower() == tactic_name]
        return []

    def get_matrix_grid(self) -> dict:
        """返回ATT&CK矩阵网格结构(战术→技术列表)"""
        grid = {}
        if isinstance(self.tactics, list):
            for tactic in self.tactics:
                tactic_name = tactic.get("short_name", tactic.get("name", ""))
                grid[tactic_name] = []
        if isinstance(self.techniques, list):
            for tech in self.techniques:
                tactic = tech.get("tactic", "")
                if tactic in grid:
                    grid[tactic].append(tech)
                elif tactic.replace("-", "_") in grid:
                    grid[tactic.replace("-", "_")].append(tech)
        return grid