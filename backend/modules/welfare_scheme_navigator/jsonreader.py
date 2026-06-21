import os
import json
from typing import List

def read_json(json_path: str) -> List[dict]:

    if not os.path.exists(json_path):
        raise FileNotFoundError(f"{json_path} not found")

    with open(json_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data.get("schemes", [])