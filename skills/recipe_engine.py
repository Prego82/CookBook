"""
Culinary RAG Engine for Claude / Anthropic Tool-Use.
Biztosítja a receptek determinisztikus betöltését és kezelését.
"""
import os
import glob
from typing import Dict, Any, List

RECIPES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "recipes"))
GRAVEYARD_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "graveyard"))

def load_recipe(name_query: str) -> Dict[str, Any]:
    """Betölt egy pontos receptet a repóból. Hallucináció kizárva."""
    clean_query = name_query.lower().replace(" ", "_")
    matched_files = glob.glob(f"{RECIPES_DIR}/**/{clean_query}*.md", recursive=True)
    
    if not matched_files:
        return {
            "status": "NOT_FOUND",
            "message": f"Nincs pontos találat erre a névre: '{name_query}'. Ne találj ki arányokat!",
            "content": None
        }
    
    with open(matched_files[0], "r", encoding="utf-8") as f:
        return {
            "status": "SUCCESS",
            "source_file": os.path.basename(matched_files[0]),
            "content": f.read()
        }

def save_recipe(filename: str, subfolder: str, markdown_content: str) -> Dict[str, str]:
    """Új, jóváhagyott recept mentése standard formátumban."""
    target_dir = os.path.join(RECIPES_DIR, subfolder)
    os.makedirs(target_dir, exist_ok=True)
    target_path = os.path.join(target_dir, f"{filename}.md")
    
    with open(target_path, "w", encoding="utf-8") as f:
        f.write(markdown_content)
    return {"status": "SAVED", "path": target_path}

def check_failed_experiments(query: str) -> Dict[str, Any]:
    """Ellenőrzi a hibajegyzéket, hogy a javasolt technológia bukott-e már el korábban."""
    for filepath in glob.glob(f"{GRAVEYARD_DIR}/*.md"):
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
            if query.lower() in content.lower():
                return {"warning": "MATCH_FOUND_IN_GRAVEYARD", "details": content}
    return {"status": "CLEAR"}
