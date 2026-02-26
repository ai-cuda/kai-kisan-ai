"""
KAI Vision Agent — Crop disease detection using Nova 2 Pro multimodal
"""
import boto3
import json
from strands import Agent, tool
from strands.models import BedrockModel
from config.settings import AWS_REGION, NOVA_PRO_MODEL_ID, ORCHESTRATOR_TEMPERATURE
from tools.image_tools import build_nova_image_message, encode_image_base64


VISION_SYSTEM_PROMPT = """You are KAI's expert crop disease detection specialist with deep knowledge 
of Indian agriculture and common crop diseases in the subcontinent.

When analyzing a crop image:
1. Identify the crop type (if visible)
2. Identify visible symptoms (color changes, spots, wilting, lesions, etc.)
3. Diagnose the most likely disease or pest with confidence level (High/Medium/Low)
4. List 1-2 alternative diagnoses if uncertain
5. State the urgency level: CRITICAL (act within 24h), HIGH (2-3 days), MODERATE (within a week)

Be specific and practical. Indian farmers need clear, actionable information.
Always respond in this exact JSON format:
{
  "crop": "crop name",
  "symptoms_observed": ["symptom1", "symptom2"],
  "primary_diagnosis": "disease/pest name",
  "confidence": "High|Medium|Low",
  "alternative_diagnoses": ["alt1", "alt2"],
  "urgency": "CRITICAL|HIGH|MODERATE|LOW",
  "urgency_reason": "why this urgency level",
  "affected_area_estimate": "percentage of plant/field affected"
}"""


class VisionAgent:
    """
    Analyzes crop images using Nova 2 Pro's multimodal capabilities.
    Detects diseases, pests, and deficiencies.
    """

    def __init__(self):
        self.bedrock_client = boto3.client("bedrock-runtime", region_name=AWS_REGION)
        self.model_id = NOVA_PRO_MODEL_ID

    def analyze_crop_image(self, image_path: str, additional_context: str = "") -> dict:
        """
        Analyze a crop image and return structured disease diagnosis.
        
        Args:
            image_path: Path to the crop image file
            additional_context: Optional farmer-provided context (e.g., "leaves turning yellow")
        
        Returns:
            Structured diagnosis dict
        """
        try:
            # Read raw bytes directly — Nova Converse API requires raw bytes, not base64
            from pathlib import Path
            path = Path(image_path)
            suffix = path.suffix.lower()
            format_map = {".jpg": "jpeg", ".jpeg": "jpeg", ".png": "png", ".webp": "webp"}
            img_format = format_map.get(suffix, "jpeg")

            with open(image_path, "rb") as f:
                raw_bytes = f.read()

            context_text = ""
            if additional_context:
                context_text = f"\n\nFarmer reports: {additional_context}"

            messages = [
                {
                    "role": "user",
                    "content": [
                        {
                            "image": {
                                "format": img_format,
                                "source": {"bytes": raw_bytes}
                            }
                        },
                        {
                            "text": f"Analyze this crop image and diagnose any diseases or problems.{context_text}\n\nRespond ONLY with valid JSON."
                        }
                    ]
                }
            ]

            response = self.bedrock_client.converse(
                modelId=self.model_id,
                system=[{"text": VISION_SYSTEM_PROMPT}],
                messages=messages,
                inferenceConfig={
                    "maxTokens": 1024,
                    "temperature": ORCHESTRATOR_TEMPERATURE,
                }
            )

            raw_text = response["output"]["message"]["content"][0]["text"]
            
            # Clean JSON if model wraps in markdown
            raw_text = raw_text.strip()
            if raw_text.startswith("```"):
                raw_text = raw_text.split("```")[1]
                if raw_text.startswith("json"):
                    raw_text = raw_text[4:]
            
            return json.loads(raw_text.strip())

        except json.JSONDecodeError:
            # Fallback: return raw text wrapped in a dict
            return {
                "crop": "Unknown",
                "primary_diagnosis": raw_text,
                "confidence": "Low",
                "urgency": "MODERATE",
                "error": "Could not parse structured response"
            }
        except Exception as e:
            return {
                "error": str(e),
                "primary_diagnosis": "Image analysis failed",
                "confidence": "Low",
                "urgency": "MODERATE"
            }

    def format_diagnosis_summary(self, diagnosis: dict) -> str:
        """Convert diagnosis dict to human-readable summary."""
        if "error" in diagnosis and diagnosis.get("primary_diagnosis") == "Image analysis failed":
            return f"❌ Vision analysis error: {diagnosis['error']}"
        
        urgency_emoji = {
            "CRITICAL": "🔴",
            "HIGH": "🟠", 
            "MODERATE": "🟡",
            "LOW": "🟢"
        }.get(diagnosis.get("urgency", "MODERATE"), "🟡")
        
        lines = [
            f"🌿 Crop Detected: {diagnosis.get('crop', 'Unknown')}",
            f"🔍 Diagnosis: **{diagnosis.get('primary_diagnosis', 'Unknown')}** (Confidence: {diagnosis.get('confidence', 'N/A')})",
            f"{urgency_emoji} Urgency: {diagnosis.get('urgency', 'MODERATE')} — {diagnosis.get('urgency_reason', '')}",
        ]
        
        symptoms = diagnosis.get("symptoms_observed", [])
        if symptoms:
            lines.append(f"📋 Symptoms: {', '.join(symptoms)}")
        
        alts = diagnosis.get("alternative_diagnoses", [])
        if alts:
            lines.append(f"⚠️  Also consider: {', '.join(alts)}")
        
        affected = diagnosis.get("affected_area_estimate", "")
        if affected:
            lines.append(f"📊 Area Affected: {affected}")
        
        return "\n".join(lines)
