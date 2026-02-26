"""
KAI Tools — image encoding + knowledge base search
"""
import base64
import json
import boto3
from pathlib import Path
from strands import tool
from config.settings import AWS_REGION, NOVA_EMBEDDING_MODEL_ID

# ── Image Encoding ────────────────────────────────────────────────────────────

def encode_image_base64(image_path: str) -> tuple[str, str]:
    """Encode a local image to base64. Returns (base64_data, media_type)."""
    path = Path(image_path)
    suffix = path.suffix.lower()
    media_type_map = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".webp": "image/webp",
    }
    media_type = media_type_map.get(suffix, "image/jpeg")
    with open(image_path, "rb") as f:
        data = base64.b64encode(f.read()).decode("utf-8")
    return data, media_type


def build_nova_image_message(image_path: str, text_prompt: str) -> list[dict]:
    """Build a Nova-compatible multimodal message with image + text."""
    b64_data, media_type = encode_image_base64(image_path)
    return [
        {
            "role": "user",
            "content": [
                {
                    "image": {
                        "format": media_type.split("/")[1],
                        "source": {
                            "bytes": base64.b64decode(b64_data)
                        }
                    }
                },
                {
                    "text": text_prompt
                }
            ]
        }
    ]


# ── Knowledge Base Search ─────────────────────────────────────────────────────

def load_crop_kb() -> list[dict]:
    """Load the local crop disease knowledge base."""
    kb_path = Path(__file__).parent.parent / "knowledge_base" / "crop_diseases.json"
    if kb_path.exists():
        with open(kb_path) as f:
            return json.load(f)
    return []


@tool
def search_crop_knowledge_base(query: str, crop_name: str = "") -> str:
    """
    Search the KAI crop disease knowledge base for treatment information.
    
    Args:
        query: The disease or symptom to search for (e.g., "early blight tomato")
        crop_name: Optional crop name to filter results (e.g., "tomato")
    
    Returns:
        Relevant disease information and treatment recommendations as a string.
    """
    kb = load_crop_kb()
    if not kb:
        return "Knowledge base not available. Falling back to web search."
    
    query_lower = query.lower()
    crop_lower = crop_name.lower()
    
    results = []
    for entry in kb:
        # Simple keyword matching — in production, use Nova Multimodal Embeddings
        entry_text = json.dumps(entry).lower()
        if query_lower in entry_text or (crop_lower and crop_lower in entry_text):
            results.append(entry)
    
    if not results:
        return f"No specific information found for '{query}'. Recommend web search for latest protocols."
    
    output = []
    for r in results[:3]:  # Top 3 matches
        output.append(
            f"Disease: {r.get('name', 'Unknown')}\n"
            f"Crop: {r.get('crop', 'General')}\n"
            f"Symptoms: {r.get('symptoms', 'N/A')}\n"
            f"Treatment: {r.get('treatment', 'N/A')}\n"
            f"Prevention: {r.get('prevention', 'N/A')}\n"
            f"Organic Option: {r.get('organic_treatment', 'N/A')}\n"
        )
    return "\n---\n".join(output)
