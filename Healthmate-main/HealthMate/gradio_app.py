from dotenv import load_dotenv
load_dotenv()

#UI with Gradio
import os
import sys
from pathlib import Path
import gradio as gr

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from brain_of_the_doctor import encode_image, analyze_image_with_query
from voice_of_the_patient import record_audio, transcribe_with_groq
from voice_of_the_doctor import text_to_speech_with_gtts, text_to_speech_with_elevenlabs
from doctor_recommendation_model import recommend_doctors_by_location, get_nearby_doctors
from location_service import location_service

load_dotenv()

system_prompt="""You have to act as a professional doctor, i know you are not but this is for learning purpose.
            What's in this image?. Do you find anything wrong with it medically?
            If you make a differential, suggest some remedies for them. Donot add any numbers or special characters in
            your response. Your response should be in one long paragraph. Also always answer as if you are answering to a real person.

            Donot say 'In the image I see' but say 'With what I see, I think you have ....'
            Dont respond as an AI model in markdown, your answer should mimic that of an actual doctor not an AI bot,
            Keep your answer concise (max 2 sentences). No preamble, start your answer right away please. """

def format_doctor_recommendations(doctors_list):
    """Format doctor recommendations for display."""
    if not doctors_list:
        return "No doctors found nearby for your condition."

    formatted = "Nearby Doctor Recommendations:\n\n"
    for i, doctor in enumerate(doctors_list, 1):
        formatted += f"{i}. **{doctor['name']}**\n"
        formatted += f"   Specialty: {doctor['specialty']}\n"
        formatted += f"   Location: {doctor['city']}\n"
        formatted += f"   Distance: {doctor['distance_km']} km\n"
        formatted += f"   Contact: {doctor['contact']}\n\n"

    return formatted.strip()

def process_inputs(audio_filepath, image_filepath, max_distance_km=50, use_location=True):
    import logging
    logging.basicConfig(level=logging.DEBUG)
    logging.debug(f"Received audio_filepath: {audio_filepath}")

    if not audio_filepath:
        return "No audio input provided", "", "", None, "No location data available"

    try:
        speech_to_text_output = transcribe_with_groq(
            GROQ_API_KEY=os.environ.get("GROQ_API_KEY"),
            audio_filepath=audio_filepath,
            stt_model="whisper-large-v3"
        )
    except Exception as e:
        logging.error(f"Error during transcription: {e}")
        return f"Error during transcription: {e}", "", "", None, "Location unavailable"

    # Handle the image input
    if image_filepath:
        doctor_response = analyze_image_with_query(
            query=system_prompt + speech_to_text_output,
            encoded_image=encode_image(image_filepath),
            model="meta-llama/llama-4-scout-17b-16e-instruct"
        )
    else:
        doctor_response = "No image provided for me to analyze"

    # Get location information
    location_info = location_service.get_location_info()
    location_status = f"Location: {location_info['coordinates'] if location_info['coordinates'] else 'Using default (Bangalore)'}"

    # Get location-based doctor recommendations
    if use_location:
        recommendations = recommend_doctors_by_location(
            disease_text=speech_to_text_output,
            max_distance_km=max_distance_km,
            top_n=3
        )
        formatted_recommendations = format_doctor_recommendations(recommendations)
    else:
        formatted_recommendations = "Location-based recommendations disabled"

    # Generate voice response
    voice_of_doctor = text_to_speech_with_elevenlabs(
        input_text=doctor_response,
        output_filepath="final.mp3"
    )

    return (
        speech_to_text_output,
        doctor_response,
        formatted_recommendations,
        "final.mp3",
        location_status
    )

# Create the enhanced interface
iface = gr.Interface(
    fn=process_inputs,
    inputs=[
        gr.Audio(sources=["microphone"], type="filepath"),
        gr.Image(type="filepath"),
        gr.Slider(minimum=5, maximum=100, value=50, step=5, label="Maximum Distance (km)"),
        gr.Checkbox(value=True, label="Use Location for Recommendations")
    ],
    outputs=[
        gr.Textbox(label="Speech to Text"),
        gr.Textbox(label="Doctor's Response"),
        gr.Textbox(label="Doctor Recommendations", lines=10),
        gr.Audio(label="Voice Response", type="filepath"),
        gr.Textbox(label="Location Status")
    ],
    title="HealthMate - Location-Based Doctor Finder",
    description="Describe your symptoms and get nearby doctor recommendations based on your location",
    theme=gr.themes.Soft()
)

# Launch the application
if __name__ == "__main__":
    iface.launch(debug=True)
