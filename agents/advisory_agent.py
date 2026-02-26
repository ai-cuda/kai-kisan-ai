"""
KAI Advisory Agent — Final localized response in farmer's language
Uses Nova 2 Lite for speed and cost efficiency
"""
import boto3
from strands import Agent
from strands.models import BedrockModel
from config.settings import AWS_REGION, NOVA_LITE_MODEL_ID, ADVISORY_TEMPERATURE


ADVISORY_SYSTEM_PROMPT = """You are KAI — Kisan AI, a friendly and trusted agricultural advisor 
for Indian farmers. You speak like a knowledgeable local agronomist, not a scientist.

Your communication style:
- Simple, clear language that any farmer can understand
- Warm and respectful tone ("Aaap ki fasal..." in Hindi context)
- Practical advice with specific quantities and timing
- Always give a clear 3-step action plan
- Acknowledge the farmer's concern with empathy
- End with encouragement

When generating final advice:
1. Start with the diagnosis in simple terms
2. Give the 3 most important actions to take (numbered)
3. Add weather context if provided
4. Mention cost estimate if available
5. Add government helpline if serious: Kisan Call Center 1800-180-1551 (free, 24x7)
6. Close with an encouraging note

If responding in Hindi, use simple everyday Hindi (not formal/literary Hindi).
Keep responses concise — farmers are busy people."""


class AdvisoryAgent:
    """
    Synthesizes all agent outputs into a clear, localized final recommendation.
    Uses Nova 2 Lite for cost-efficient final response generation.
    """

    def __init__(self):
        self.model = BedrockModel(
            model_id=NOVA_LITE_MODEL_ID,
            region_name=AWS_REGION,
            temperature=ADVISORY_TEMPERATURE,
            streaming=True,  # Stream for responsive UI
        )
        self.agent = Agent(
            model=self.model,
            system_prompt=ADVISORY_SYSTEM_PROMPT,
        )

    def generate_final_advice(
        self,
        diagnosis_summary: str,
        treatment_info: str,
        weather_info: str,
        farmer_language: str = "english",
        farmer_location: str = "India",
        crop_name: str = "",
    ) -> str:
        """
        Generate final, farmer-friendly advice by synthesizing all agent outputs.
        
        Args:
            diagnosis_summary: Output from VisionAgent
            treatment_info: Output from ResearchAgent
            weather_info: Output from WeatherAgent
            farmer_language: Language preference (english, hindi, marathi, etc.)
            farmer_location: Farmer's location for local context
            crop_name: Name of the crop
        
        Returns:
            Clear, localized advice for the farmer
        """
        lang_instruction = ""
        if farmer_language.lower() == "hindi":
            lang_instruction = "Respond in simple Hindi (Devanagari script). Use 'aap' for respect."
        elif farmer_language.lower() != "english":
            lang_instruction = f"Respond in simple {farmer_language}."
        else:
            lang_instruction = "Respond in simple English."

        prompt = f"""
A farmer in {farmer_location} needs help with their {crop_name or 'crop'}.

DIAGNOSIS FROM VISION ANALYSIS:
{diagnosis_summary}

TREATMENT RECOMMENDATIONS:
{treatment_info}

WEATHER INFORMATION:
{weather_info}

{lang_instruction}

Generate a clear, practical advisory for this farmer following the KAI style:
1. Greet them warmly and acknowledge their concern
2. Explain the problem in simple terms (2-3 sentences max)
3. Give exactly 3 numbered action steps (specific, actionable, with quantities)
4. Note the best day/time to spray based on weather
5. Mention cost if available
6. Add the Kisan helpline if the situation is serious (HIGH or CRITICAL urgency)
7. End with an encouraging note

Keep the total response under 300 words.
"""
        response = self.agent(prompt)
        return str(response)

    def generate_voice_script(self, text_advice: str, language: str = "hindi") -> str:
        """
        Convert text advice to a voice-optimized script for Nova Sonic.
        Removes markdown, shortens, makes it conversational for speech.
        """
        prompt = f"""
Convert this written advice into a natural spoken script for a voice assistant.
Language: {language}

Rules for voice script:
- Remove all markdown (**, ##, bullet points)
- Use natural spoken language, not written language  
- Add natural pauses with commas
- Keep it under 150 words (about 60 seconds of speech)
- Sound warm and personal, like a trusted friend

Original advice:
{text_advice}

Output ONLY the voice script, nothing else.
"""
        response = self.agent(prompt)
        return str(response)
