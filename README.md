# 🌾 KAI — Kisan AI
### *Har Kisan Ka AI Saathi* (Every Farmer's AI Companion)

KAI is a multi-agent agentic AI system built on **Amazon Nova** that acts as a personal agronomist for Indian smallholder farmers. Farmers can upload a photo of their crop or speak in their regional language — KAI diagnoses diseases, recommends treatments, checks local weather, and responds in simple language.

---

## 🏗️ Architecture

```
Farmer Input (crop photo OR voice)
        │
        ▼
┌─────────────────────────────────────────────────────┐
│         KAI Orchestrator (Nova 2 Pro)                │
│         Strands Agents — "Agents as Tools" pattern   │
└──────┬──────────┬──────────┬────────────────────────┘
       │          │          │
       ▼          ▼          ▼
  Vision      Research    Weather
  Agent       Agent       Agent
(Nova 2 Pro) (Nova 2 Pro) (Open-Meteo)
 crop disease  treatment    local forecast
 detection     protocols    + spray timing
       │          │          │
       └──────────┴──────────┘
                  │
                  ▼
        Advisory Agent (Nova 2 Lite)
        Generates simple, localized advice
                  │
                  ▼
        Nova 2 Sonic (Voice Output)
        Speaks advice in farmer's language
```

## 🚀 Nova Models Used

| Model | Role |
|---|---|
| `amazon.nova-pro-v1:0` | Orchestrator + Vision (crop disease analysis) |
| `amazon.nova-pro-v1:0` | Research Agent (treatment protocols via web search) |
| `amazon.nova-lite-v1:0` | Advisory Agent (fast, cheap localized response generation) |
| `amazon.nova-sonic-v2:0` | Voice I/O — speak in Hindi/regional languages |
| `amazon.nova-multimodal-embedding-v1:0` | Semantic search over crop disease knowledge base |

---

## 📁 Project Structure

```
kai/
├── README.md
├── requirements.txt
├── .env.example
├── config/
│   └── settings.py          # All config, model IDs, AWS settings
├── agents/
│   ├── orchestrator.py      # KAI Orchestrator — Nova 2 Pro, Strands Agent
│   ├── vision_agent.py      # Crop disease detection from images
│   ├── research_agent.py    # Treatment protocol lookup via web grounding
│   ├── weather_agent.py     # Local weather + spray timing advisor
│   └── advisory_agent.py   # Final localized advice generator (Nova 2 Lite)
├── tools/
│   ├── image_tools.py       # Image encoding utilities for Nova vision
│   ├── weather_tools.py     # Open-Meteo API integration
│   └── kb_tools.py          # Knowledge base search (Nova Multimodal Embeddings)
├── knowledge_base/
│   └── crop_diseases.json   # Seed KB: diseases, symptoms, treatments for Indian crops
├── ui/
│   └── app.py               # Streamlit frontend
└── data/
    └── sample_images/       # Demo images for hackathon presentation
```

---

## ⚡ Quick Start

```bash
# 1. Clone and install
git clone <repo>
cd kai
pip install -r requirements.txt

# 2. Configure AWS credentials
cp .env.example .env
# Edit .env with your AWS credentials and region

# 3. Run the Streamlit UI
streamlit run ui/app.py

# 4. Or run the agent directly
python -c "
from agents.orchestrator import KAIOrchestrator
kai = KAIOrchestrator()
result = kai.analyze(
    image_path='data/sample_images/tomato_blight.jpg',
    location='Nashik, Maharashtra',
    query='What is wrong with my tomato plant?'
)
print(result)
"
```

---

## 🌍 Supported Languages
Hindi, English (extensible to Marathi, Telugu, Tamil, Kannada via Nova Sonic)

## 🌾 Supported Crops (Demo)
Tomato, Wheat, Rice, Cotton, Sugarcane, Soybean, Onion

---

## 🏆 Hackathon: Amazon Nova Hackathon 2025
**Category:** Agentic AI  
**Team:** KAI
