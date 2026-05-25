import os

def load_skill(skill_name: str) -> str:
    path = os.path.join("skills", f"{skill_name}.md")
    if not os.path.exists(path):
        return f"# Missing skill: {skill_name}"
    with open(path, "r", encoding="utf-8") as f:
        return f.read()