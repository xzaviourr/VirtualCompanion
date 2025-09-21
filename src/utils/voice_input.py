import speech_recognition as sr
from typing import Optional

from src.utils.display import display_agent_message, display_user_message, display_error
from src.utils.utilities import get_app_config

class VoiceInput:
    def __init__(self):
        """Initialize the speech recognizer."""
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Adjust for ambient noise
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source)
        self.recognizer.pause_threshold = get_app_config("VoiceInput.PauseThreshold")

    def listen(self) -> str:
        try:
            with self.microphone as source:
                display_agent_message("Listening...")
                
                audio = self.recognizer.listen(
                    source=source, 
                    timeout=get_app_config("VoiceInput.Timeout"), 
                    phrase_time_limit=get_app_config("VoiceInput.PhraseTimeLimit"))

            text = self.recognizer.recognize_google(audio)
            display_user_message(text)
            return text
            
        except sr.WaitTimeoutError:
            display_error("Listening timed out. Please try again.")
        except sr.UnknownValueError:
            display_error("Could not understand the audio. Please try again.")
        except sr.RequestError as e:
            display_error(f"Could not request results; {str(e)}")
        except Exception as e:
            display_error(f"An error occurred: {str(e)}")