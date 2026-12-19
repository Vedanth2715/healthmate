# if you dont use pipenv uncomment the following:
from dotenv import load_dotenv
load_dotenv()


import os
from gtts import gTTS




import elevenlabs
from elevenlabs.client import ElevenLabs 

ELEVENLABS_API_KEY=os.environ.get("ELEVENLABS_API_KEY")



import subprocess
import platform

def text_to_speech_with_gtts(input_text, output_filepath):
    language="en"

    audioobj= gTTS(
        text=input_text,
        lang=language,
        slow=False
    )
    audioobj.save(output_filepath)
    os_name = platform.system()
    try:
        if os_name == "Darwin":  # macOS
            subprocess.run(['afplay', output_filepath])
        elif os_name == "Windows":  # Windows
            # Use ffplay if available for mp3 playback, else fallback to powershell
            try:
                subprocess.run(['ffplay', '-nodisp', '-autoexit', output_filepath], check=True)
            except Exception:
                subprocess.run(['powershell', '-c', f'(New-Object Media.SoundPlayer "{output_filepath}").PlaySync();'])
        elif os_name == "Linux":  # Linux
            subprocess.run(['aplay', output_filepath])  # Alternative: use 'mpg123' or 'ffplay'
        else:
            raise OSError("Unsupported operating system")
    except Exception as e:
        print(f"An error occurred while trying to play the audio: {e}")


input_text="Heloo"
#ext_to_speech_with_gtts(input_text=input_text, output_filepath="gtts_testing_autoplay.mp3")


def text_to_speech_with_elevenlabs(input_text, output_filepath):
    client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
    try:
        audio = client.text_to_speech.convert(
            voice_id="pNInz6obpgDQGcFmaJgB",  # Aria voice ID
            optimize_streaming_latency="0",
            output_format="mp3_22050_32",
            text=input_text,
            model_id="eleven_turbo_v2",
            voice_settings={
                "stability": 0.1,
                "similarity_boost": 0.3,
                "style": 0.2,
            }
        )
        
        # Save the audio
        with open(output_filepath, "wb") as f:
            for chunk in audio:
                f.write(chunk)
                
        os_name = platform.system()
        try:
            if os_name == "Darwin":  # macOS
                subprocess.run(['afplay', output_filepath])
            elif os_name == "Windows":  # Windows
                subprocess.run(['powershell', '-c', f'(New-Object Media.SoundPlayer "{output_filepath}").PlaySync();'])
            elif os_name == "Linux":  # Linux
                subprocess.run(['aplay', output_filepath])  # Alternative: use 'mpg123' or 'ffplay'
            else:
                raise OSError("Unsupported operating system")
        except Exception as e:
            print(f"An error occurred while trying to play the audio: {e}")
            
    except Exception as e:
        print(f"Error with ElevenLabs API: {e}")
        # Fallback to gTTS if ElevenLabs fails
        text_to_speech_with_gtts(input_text, output_filepath)

# Test code removed to prevent execution on import
