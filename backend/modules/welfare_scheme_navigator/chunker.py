from typing import List, Dict

def convert_json_to_text(data: Dict) -> str:
    # Use the pre-formatted text field from the JSON
    return data.get("text", "")


def chunk_json_data(json_data: List[Dict]) -> List[str]:

    chunks = []

    for item in json_data:

        text = convert_json_to_text(item)

        chunks.append(text)

    return chunks