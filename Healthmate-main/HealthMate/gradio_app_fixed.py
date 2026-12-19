from dotenv import load_dotenv
load_dotenv()

import os
import gradio as gr
import logging

from brain_of_the_doctor import encode_image, analyze_image_with_query
from voice_of_the_patient import transcribe_with_groq
from voice_of_the_doctor import text_to_speech_with_elevenlabs
from doctor_recommendation_model import recommend_doctors_by_location
from location_service import location_service
from skin_image_classifier import is_skin_image
from multimodal_matching import compute_clip_similarity

system_prompt = """You have to act as a professional doctor, i know you are not but this is for learning purpose.
What's in this image?. Do you find anything wrong with it medically?
If you make a differential, suggest some remedies for them. Donot add any numbers or special characters in
your response. Your response should be in one long paragraph. Also always answer as if you are answering to a real person.
Donot say 'In the image I see' but say 'With what I see, I think you have ....'
Dont respond as an AI model in markdown, your answer should mimic that of an actual doctor not an AI bot,
Keep your answer concise (max 2 sentences). No preamble, start your answer right away please. """

def format_doctor_recommendations(doctors_list):
    if not doctors_list:
        return "No doctors found nearby for your condition."
    formatted = "🏥 Nearby Doctor Recommendations:\n\n"
    for i, doctor in enumerate(doctors_list, 1):
        formatted += f"{i}. **{doctor['name']}**\n"
        formatted += f" Specialty: {doctor['specialty']}\n"
        formatted += f" Location: {doctor['city']}\n"
        formatted += f" Distance: {doctor['distance_km']} km\n"
        formatted += f" Contact: {doctor['contact']}\n\n"
    return formatted.strip()

def process_inputs(audio_filepath, image_filepath, max_distance_km=50, use_location=True, user_latitude=None, user_longitude=None):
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

    # --- Mutual relevance and image checks ---
    image_valid = False
    relevance_valid = False
    similarity_score = 0.0

    if image_filepath:
        image_valid = is_skin_image(image_filepath, threshold=0.5)
        try:
            similarity_score = compute_clip_similarity(speech_to_text_output, image_filepath)
            relevance_valid = similarity_score > 0.25
        except Exception:
            relevance_valid = False
    else:
        image_valid = False
        relevance_valid = False

    if not (image_valid and relevance_valid):
        fail_reason = []
        if not relevance_valid: fail_reason.append("Voice and image are not mutually relevant.")
        if not image_valid: fail_reason.append("Image does not show a skin disease.")
        return (
            speech_to_text_output,
            "Not-related to any medical condition: " + " ".join(fail_reason),
            "",
            None,
            "Voice and image must be mutually relevant, and image must show a skin disease."
        )

    # --- LOCATION HANDLING ---
    patient_location = None
    location_status = ""
    location_error = False

    # updated block: robust checking and conversion for inputs
    if use_location and user_latitude is not None and user_longitude is not None and str(user_latitude).strip() != "" and str(user_longitude).strip() != "":
        try:
            lat = float(user_latitude)
            lng = float(user_longitude)
            patient_location = (lat, lng)
            location_status = f"Location: {patient_location} (manual input)"
        except Exception as e:
            patient_location = location_service.get_user_location()
            location_status = f"Invalid user coordinates, using detected: {patient_location if patient_location else 'default (Bangalore)'}"
            location_error = True
    else:
        patient_location = location_service.get_user_location()
        location_status = f"Location: {patient_location if patient_location else 'Using default (Bangalore)'}"

    # Doctor recommendation logic
    if use_location:
        recommendations = recommend_doctors_by_location(
            disease_text=speech_to_text_output,
            max_distance_km=max_distance_km,
            top_n=3,
            user_location=patient_location
        )
        formatted_recommendations = format_doctor_recommendations(recommendations)
    else:
        formatted_recommendations = "Location-based recommendations disabled"

    doctor_response = analyze_image_with_query(
        query=system_prompt + speech_to_text_output,
        encoded_image=encode_image(image_filepath),
        model="meta-llama/llama-4-scout-17b-16e-instruct"
    )

    # Audio output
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

with gr.Blocks() as iface:
    gr.Markdown("# HealthMate - Location-Based Doctor Finder\nDescribe your symptoms and get nearby doctor recommendations based on your location.")
    gr.Audio(sources=["microphone"], type="filepath", label="Audio Input")
    gr.Image(type="filepath", label="Patient Image")
    gr.Slider(minimum=5, maximum=100, value=50, step=5, label="Maximum Distance (km)")
    gr.Checkbox(value=True, label="Use Location for Recommendations")
    gr.Number(label="User Latitude")   # <--- ADDED: gr.Number enforces numeric input
    gr.Number(label="User Longitude")  # <--- ADDED: gr.Number enforces numeric input

    gr.Textbox(label="Speech to Text")
    gr.Textbox(label="Doctor's Response")
    gr.Textbox(label="Doctor Recommendations", lines=10)
    gr.Audio(label="Voice Response", type="filepath")
    gr.Textbox(label="Location Status")

    gr.Button(value="Submit")

iface.launch(debug=True)
