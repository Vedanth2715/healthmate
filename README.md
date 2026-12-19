# HealthMate

HealthMate is a Python/Gradio prototype for describing symptoms by voice and receiving a nearby doctor recommendation based on a built-in Karnataka doctor dataset.

> **Medical disclaimer:** HealthMate is a learning and demonstration tool, not a medical diagnosis or emergency service. Consult a qualified healthcare professional for medical advice.

## Features

- Records or accepts an audio symptom description
- Transcribes speech with Groq Whisper
- Maps common symptom keywords to medical specialties
- Calculates distances with coordinates and recommends nearby doctors
- Generates an explanatory doctor response with a Groq multimodal model
- Produces a spoken response with ElevenLabs, with gTTS fallback

## Project layout

```text
Healthmate-main/
├── Pipfile                 # Python dependencies
├── location_service.py     # Location detection and haversine distance
├── test_location_system.py # Recommendation and location smoke test
├── voice_of_the_doctor.py  # Text-to-speech helpers
└── HealthMate/
    ├── gradio_app.py       # Main Gradio application
    ├── brain_of_the_doctor.py
    ├── doctor_recommendation_model.py
    ├── karnataka_doctors.json
    └── doctor_data_generator.py
```

## Requirements

- Python 3.11
- `pipenv`
- A Groq API key
- Optional: an ElevenLabs API key
- Optional: a MapMyIndia API key for live nearby-hospital lookup

## Setup

```bash
cd Healthmate-main
pipenv install
cp .env.example .env
```

Add your keys to `.env`:

```dotenv
GROQ_API_KEY=your_groq_api_key
ELEVENLABS_API_KEY=your_elevenlabs_api_key
MAPMYINDIA_API_KEY=your_mapmyindia_api_key
```

## Run

```bash
cd Healthmate-main
pipenv run python HealthMate/gradio_app.py
```

Open the local URL printed by Gradio.

## Test recommendation logic

```bash
cd Healthmate-main
pipenv run python test_location_system.py
```

The test uses Mangalore coordinates and does not require an API key.