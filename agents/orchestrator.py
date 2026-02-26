"""
KAI Orchestrator — The brain of Kisan AI
Coordinates VisionAgent, ResearchAgent, WeatherAgent, and AdvisoryAgent
using the "Agents as Tools" pattern from Strands Agents SDK
"""
import time
from dataclasses import dataclass, field
from typing import Optional
from agents.vision_agent import VisionAgent
from agents.research_agent import ResearchAgent
from agents.weather_agent import WeatherAgent
from agents.advisory_agent import AdvisoryAgent


@dataclass
class KAIAnalysisResult:
    """Structured result from a full KAI analysis."""
    # Input
    image_path: Optional[str] = None
    farmer_query: str = ""
    location: str = ""
    language: str = "english"
    
    # Agent outputs
    diagnosis: dict = field(default_factory=dict)
    diagnosis_summary: str = ""
    treatment_info: str = ""
    weather_info: str = ""
    final_advice: str = ""
    voice_script: str = ""
    
    # Metadata
    crop_name: str = ""
    disease_name: str = ""
    urgency: str = ""
    processing_time_seconds: float = 0.0
    agents_used: list = field(default_factory=list)
    error: Optional[str] = None


class KAIOrchestrator:
    """
    KAI's main orchestrator using the "Agents as Tools" pattern.
    
    Workflow:
    1. VisionAgent: Analyze crop image → get structured diagnosis
    2. ResearchAgent: Look up treatment protocols for diagnosed disease
    3. WeatherAgent: Get weather forecast and spray timing
    4. AdvisoryAgent: Synthesize everything into farmer-friendly advice
    
    All agents run with appropriate Nova models:
    - Vision + Research: Nova 2 Pro (complex multimodal reasoning)
    - Weather + Advisory: Nova 2 Lite (fast, cost-efficient)
    """

    def __init__(self):
        print("🌾 Initializing KAI — Kisan AI...")
        self.vision_agent = VisionAgent()
        self.research_agent = ResearchAgent()
        self.weather_agent = WeatherAgent()
        self.advisory_agent = AdvisoryAgent()
        print("✅ KAI ready to help farmers!")

    def analyze(
        self,
        image_path: Optional[str] = None,
        query: str = "",
        location: str = "Maharashtra",
        language: str = "english",
        farmer_context: str = "",
        verbose: bool = True,
    ) -> KAIAnalysisResult:
        """
        Full KAI analysis pipeline.
        
        Args:
            image_path: Path to crop image (optional if query-only)
            query: Farmer's text query or symptom description
            location: Indian state or city
            language: Preferred language (english, hindi, marathi, etc.)
            farmer_context: Additional context from farmer
            verbose: Print progress updates
        
        Returns:
            KAIAnalysisResult with all agent outputs
        """
        start_time = time.time()
        result = KAIAnalysisResult(
            image_path=image_path,
            farmer_query=query,
            location=location,
            language=language,
        )

        def log(msg):
            if verbose:
                print(msg)

        try:
            # ── Step 1: Vision Analysis ───────────────────────────────────────
            if image_path:
                log("\n🔍 Step 1/4: Analyzing crop image with Nova 2 Pro...")
                diagnosis = self.vision_agent.analyze_crop_image(
                    image_path=image_path,
                    additional_context=farmer_context or query,
                )
                result.diagnosis = diagnosis
                result.diagnosis_summary = self.vision_agent.format_diagnosis_summary(diagnosis)
                result.crop_name = diagnosis.get("crop", "")
                result.disease_name = diagnosis.get("primary_diagnosis", "")
                result.urgency = diagnosis.get("urgency", "MODERATE")
                result.agents_used.append("VisionAgent (Nova 2 Pro)")
                log(f"   ✅ Diagnosed: {result.disease_name} | Urgency: {result.urgency}")
            else:
                # Text-only query: extract disease/crop from query
                log("\n📝 Step 1/4: Processing text query (no image provided)...")
                result.disease_name = query
                result.diagnosis_summary = f"Farmer reports: {query}"
                result.urgency = "MODERATE"
                log("   ✅ Query processed")

            # ── Step 2: Research Treatment ────────────────────────────────────
            log("\n📚 Step 2/4: Researching treatment protocols with Nova 2 Pro...")
            result.treatment_info = self.research_agent.get_treatment_protocol(
                disease_name=result.disease_name or query,
                crop_name=result.crop_name,
                urgency=result.urgency,
                farmer_location=location,
            )
            result.agents_used.append("ResearchAgent (Nova 2 Pro + Web Grounding)")
            log("   ✅ Treatment protocols retrieved")

            # ── Step 3: Weather Check ─────────────────────────────────────────
            log("\n🌤️  Step 3/4: Checking weather with Nova 2 Lite...")
            result.weather_info = self.weather_agent.get_spray_recommendation(
                location=location,
                treatment_type="fungicide" if "blight" in result.disease_name.lower() 
                               or "mold" in result.disease_name.lower() 
                               else "pesticide",
            )
            result.agents_used.append("WeatherAgent (Nova 2 Lite + Open-Meteo)")
            log("   ✅ Weather forecast and spray timing ready")

            # ── Step 4: Generate Final Advisory ──────────────────────────────
            log("\n💬 Step 4/4: Generating farmer advice with Nova 2 Lite...")
            result.final_advice = self.advisory_agent.generate_final_advice(
                diagnosis_summary=result.diagnosis_summary,
                treatment_info=result.treatment_info,
                weather_info=result.weather_info,
                farmer_language=language,
                farmer_location=location,
                crop_name=result.crop_name,
            )
            result.agents_used.append("AdvisoryAgent (Nova 2 Lite)")
            log("   ✅ Farmer advice generated")

            # ── Optional: Voice Script ────────────────────────────────────────
            if language.lower() != "english":
                result.voice_script = self.advisory_agent.generate_voice_script(
                    text_advice=result.final_advice,
                    language=language,
                )
                result.agents_used.append("AdvisoryAgent Voice Script (Nova 2 Lite)")

        except Exception as e:
            result.error = str(e)
            log(f"\n❌ Error in KAI pipeline: {e}")

        result.processing_time_seconds = round(time.time() - start_time, 2)
        log(f"\n⏱️  Total processing time: {result.processing_time_seconds}s")
        log(f"🤖 Agents used: {', '.join(result.agents_used)}")

        return result

    def quick_text_query(self, query: str, location: str = "India", language: str = "english") -> str:
        """
        Lightweight text-only query (no image) — faster response.
        Good for general farming questions.
        """
        result = self.analyze(
            query=query,
            location=location,
            language=language,
        )
        return result.final_advice


# ── CLI Demo ──────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    kai = KAIOrchestrator()
    
    print("\n" + "="*60)
    print("🌾 KAI Demo — Text Query")
    print("="*60)
    
    advice = kai.quick_text_query(
        query="My tomato leaves have yellow spots with brown edges, plants look weak",
        location="Nashik, Maharashtra",
        language="english",
    )
    print("\n📋 KAI Advice:")
    print(advice)
