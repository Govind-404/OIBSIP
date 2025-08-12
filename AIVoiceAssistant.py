import speech_recognition as sr
import pyttsx3
import datetime
import pywhatkit
import sys

# Initialize the recognizer and the text-to-speech engine
listener = sr.Recognizer()
engine = pyttsx3.init()

# Set voice (optional)
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id) 

def talk(text):
    engine.say(text)
    engine.runAndWait()

def get_command():
    try:
        with sr.Microphone() as source:
            print("Listening...")
            audio = listener.listen(source)
            command = listener.recognize_google(audio)
            command = command.lower()
            print("You said:", command)
    except sr.UnknownValueError:
        command = ""
    except sr.RequestError:
        command = ""
    return command

def run_assistant():
    command = get_command()

    # Exit conditions
    if command in ["exit", "stop", "stop program", "stop the program", "quit", "shutdown"]:
        talk("Goodbye! Shutting down.")
        sys.exit()

    if "hello" in command:
        talk("Hello there! How can I help you?")
    elif "time" in command:
        current_time = datetime.datetime.now().strftime('%I:%M %p')
        talk("The current time is " + current_time)
        print("The current time is " + current_time)
    elif "date" in command:
        current_date = datetime.datetime.now().strftime('%B %d, %Y')
        talk("Today's date is " + current_date)
        print("Today's date is " + current_date)
    elif "search" in command:
        query = command.replace("search", "").strip()
        talk("Searching for " + query)
        pywhatkit.search(query)
    elif command:
        talk("Sorry, I didn’t understand that. Please try again.")

# Keep assistant running
while True:
    run_assistant()
