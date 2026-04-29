"""自主安全运营多智能体系统 - Mermaid图表构建工具"""


def build_attack_timeline_mermaid(timeline_entries: list) -> str:
    """构建攻击时序Mermaid图"""
    lines = ["sequenceDiagram"]
    participants = set()
    for entry in timeline_entries:
        participants.add(entry.get("description", "unknown").split("→")[0].strip() if "→" in entry.get("description", "") else "攻击者")
    for p in sorted(participants):
        lines.append(f"    participant {p}")

    for entry in timeline_entries:
        tech_id = entry.get("technique_id", "")
        desc = entry.get("description", "")
        conf = entry.get("confidence", 0)
        lines.append(f"    Note over 所有参与者: {tech_id} - {desc} (置信度:{conf:.0%})")

    return "\n".join(lines)


def build_attack_chain_flowchart(stages: list) -> str:
    """构建攻击链流程图"""
    lines = ["graph TD"]
    for i, stage in enumerate(stages):
        tech_id = stage.get("technique_id", f"step{i}")
        tech_name = stage.get("technique_name", "未知")
        is_predicted = stage.get("is_predicted", False)
        confidence = stage.get("confidence", 0)
        style = ":::predicted" if is_predicted else ":::confirmed"
        label = f"{tech_id} {tech_name}"
        if is_predicted:
            label += f" [预测 {confidence:.0%}]"
        else:
            label += f" [证据 {confidence:.0%}]"
        node_id = tech_id.replace(".", "_")
        lines.append(f"    {node_id}[\"{label}\"]{style}")
        if i > 0:
            prev_id = stages[i - 1].get("technique_id", f"step{i-1}").replace(".", "_")
            lines.append(f"    {prev_id} --> {node_id}")

    lines.append("    classDef confirmed fill:#e74c3c,stroke:#c0392b,color:#fff")
    lines.append("    classDef predicted fill:#f39c12,stroke:#e67e22,color:#fff")
    lines.append("    classDef missing fill:#95a5a6,stroke:#7f8c8d,color:#fff")
    return "\n".join(lines)


def build_process_tree_mermaid(processes: list) -> str:
    """构建进程树Mermaid图"""
    lines = ["graph TD"]
    for proc in processes:
        pid = proc.get("pid", 0)
        name = proc.get("name", "unknown")
        user = proc.get("user", "")
        node_id = f"P{pid}"
        lines.append(f"    {node_id}[\"{name} (PID:{pid})\\n用户:{user}\"]")
        parent_pid = proc.get("parent_pid", 0)
        if parent_pid > 0:
            parent_id = f"P{parent_pid}"
            if parent_id not in [l.split()[1] if len(l.split()) > 1 else "" for l in lines[1:]]:
                lines.append(f"    {parent_id}[\"父进程\"]")
            lines.append(f"    {parent_id} --> {node_id}")
    return "\n".join(lines)