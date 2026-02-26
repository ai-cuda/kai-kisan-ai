"""
KAI Research Agent — Treatment protocol lookup via web grounding + KB search
Uses Nova 2 Pro with Strands Agents + web_search tool
"""
from strands import Agent, tool
from strands.models import BedrockModel
from strands_tools import http_request
from config.settings import AWS_REGION, NOVA_PRO_MODEL_ID, ORCHESTRATOR_TEMPERATURE
from tools.image_tools import search_crop_knowledge_base


RESEARCH_SYSTEM_PROMPT = """You are KAI's crop treatment research specialist. 
You have deep knowledge of Indian agriculture, including:
- Pesticides and fungicides approved in India (CIB&RC approved)
- Organic/natural treatment alternatives (important for small farmers)
- Dosage and application methods suitable for small farms (< 2 acres)
- Cost-effective solutions available at local agri-stores (krishi kendra)
- Government scheme awareness (PM-Kisan, crop insurance)

When researching treatments:
1. Prioritize solutions available in rural India
2. Always include an organic/natural alternative
3. Mention approximate cost per acre where possible
4. Flag if expert/agricultural extension officer consultation is needed
5. Mention any government helplines (Kisan Call Center: 1800-180-1551)

Provide practical, field-ready advice for Indian smallholder farmers."""


class ResearchAgent:
    """
    Researches treatment protocols for detected crop diseases.
    Uses Nova 2 Pro with web grounding via Strands Agents.
    """

    def __init__(self):
        self.model = BedrockModel(
            model_id=NOVA_PRO_MODEL_ID,
            region_name=AWS_REGION,
            temperature=ORCHESTRATOR_TEMPERATURE,
            streaming=False,
        )
        self.agent = Agent(
            model=self.model,
            system_prompt=RESEARCH_SYSTEM_PROMPT,
            tools=[search_crop_knowledge_base, http_request],
        )

    def get_treatment_protocol(
        self,
        disease_name: str,
        crop_name: str,
        urgency: str = "MODERATE",
        farmer_location: str = "India",
    ) -> str:
        """
        Research and return treatment protocol for a diagnosed disease.
        
        Args:
            disease_name: Name of the diagnosed disease/pest
            crop_name: Name of the crop
            urgency: Urgency level from vision agent
            farmer_location: Indian state/city for local availability
        
        Returns:
            Structured treatment recommendations as string
        """
        query = f"""
Research treatment protocols for:
- Disease/Problem: {disease_name}
- Crop: {crop_name}
- Urgency: {urgency}
- Farmer Location: {farmer_location}

Steps:
1. First search the crop knowledge base for '{disease_name} {crop_name}'
2. Provide chemical treatment options (CIB&RC approved, available in India)
3. Provide organic/natural treatment alternatives
4. Give application instructions (dosage, frequency, timing)
5. Mention estimated cost per acre in Indian Rupees
6. Note any precautions (protective gear, re-entry intervals, pre-harvest intervals)
7. Suggest when to call Kisan Call Center (1800-180-1551) or local Krishi Vigyan Kendra

Format your response clearly with sections:
## Chemical Treatment
## Organic Alternative  
## Application Instructions
## Cost Estimate
## When to Seek Expert Help
"""
        response = self.agent(query)
        return str(response)

    def get_preventive_measures(self, crop_name: str, season: str = "Kharif") -> str:
        """Get preventive measures for a crop in a given season."""
        query = f"""
What are the top preventive measures for {crop_name} during {season} season in India?
Focus on:
1. Seed treatment before sowing
2. Field sanitation practices
3. Resistant variety recommendations available in India
4. Integrated Pest Management (IPM) approach
5. Monitoring schedule

Keep advice practical for a small farmer with 1-2 acres.
"""
        response = self.agent(query)
        return str(response)
