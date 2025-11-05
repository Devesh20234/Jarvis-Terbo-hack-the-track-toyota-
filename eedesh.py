import warnings
warnings.filterwarnings("ignore")
import paho.mqtt.client as mqtt
import json
import threading
import time
import pyttsx3
import speech_recognition as sr
import tkinter as tk
from tkinter import ttk
import random

# --- MQTT Setup (simulate ESP32 if needed) ---
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
MQTT_TOPIC = "esp32/sensor/data"

sensor_data = {
    "temperature_c": 25,
    "speed_m_s": 0,
    "battery": 100,
    "fuel": 100,
    "status": "NORMAL"
}

def safe(func):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except:
            return None
    return wrapper

@safe
def on_connect(client, userdata, flags, rc):
    print("Connected to MQTT broker with code:", rc)
    client.subscribe(MQTT_TOPIC)

@safe
def on_message(client, userdata, msg):
    global sensor_data
    try:
        sensor_data = json.loads(msg.payload.decode())
    except:
        pass

mqtt_client = mqtt.Client()
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message
safe(mqtt_client.connect)(MQTT_BROKER, MQTT_PORT, 60)
mqtt_client.loop_start()

# --- Fake Jarvis (offline, always responds) ---
@safe
def ask_jarvis(query):
    query = query.lower()
    if "temperature" in query:
        return f"The current temperature is {sensor_data['temperature_c']} °C."
    elif "speed" in query:
        return f"The current speed is {sensor_data['speed_m_s']} m/s."
    elif "battery" in query:
        return f"Battery level is {sensor_data['battery']}%."
    elif "fuel" in query:
        return f"Fuel level is {sensor_data['fuel']}%."
    else:
        responses = [
            "All systems are functioning normally.",
            "I am monitoring your sensors.",
            "Everything seems fine right now."
        ]
        return random.choice(responses)

# --- Text-to-Speech ---
engine = pyttsx3.init()
@safe
def speak(text):
    threading.Thread(target=lambda: engine.say(text) or engine.runAndWait()).start()

# --- Voice Recognition ---
@safe
def listen_to_user():
    recognizer = sr.Recognizer()
    mic = sr.Microphone()
    with mic as source:
        print("🎤 Listening...")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source, timeout=5)
    try:
        return recognizer.recognize_google(audio)
    except:
        return ""

# --- Tkinter GUI ---
root = tk.Tk()
root.title("ESP32 + Jarvis Dashboard")
root.geometry("400x350")

# Sensor labels
temp_label = ttk.Label(root, text="🌡 Temp: 0 °C", font=("Arial", 12))
temp_label.pack(pady=5)
speed_label = ttk.Label(root, text="🏎 Speed: 0 m/s", font=("Arial", 12))
speed_label.pack(pady=5)
battery_label = ttk.Label(root, text="🔋 Battery: 0%", font=("Arial", 12))
battery_label.pack(pady=5)
fuel_label = ttk.Label(root, text="⛽ Fuel: 0%", font=("Arial", 12))
fuel_label.pack(pady=5)
status_label = ttk.Label(root, text="📡 Status: NORMAL", font=("Arial", 12))
status_label.pack(pady=5)

# Jarvis response
response_box = tk.Text(root, height=5, width=40)
response_box.pack(pady=10)
response_box.insert(tk.END, "Jarvis response will appear here...\n")
response_box.config(state=tk.DISABLED)

# Ask Jarvis button
def ask_jarvis_button():
    query = listen_to_user()
    if query:
        response = ask_jarvis(query)
        speak(response)
        response_box.config(state=tk.NORMAL)
        response_box.insert(tk.END, f"\n🤖 Jarvis: {response}")
        response_box.see(tk.END)
        response_box.config(state=tk.DISABLED)

ask_button = ttk.Button(root, text="Ask Jarvis", command=ask_jarvis_button)
ask_button.pack(pady=10)

# --- Update GUI Labels ---
def update_labels():
    # If MQTT data is not available, simulate
    if not sensor_data.get("temperature_c"):
        sensor_data["temperature_c"] = random.randint(20,35)
        sensor_data["speed_m_s"] = random.randint(0,30)
        sensor_data["battery"] = random.randint(20,100)
        sensor_data["fuel"] = random.randint(10,100)
        sensor_data["status"] = "NORMAL" if sensor_data["temperature_c"]<30 else "OVERHEAT"

    temp_label.config(text=f"🌡 Temp: {sensor_data.get('temperature_c',0)} °C")
    speed_label.config(text=f"🏎 Speed: {sensor_data.get('speed_m_s',0)} m/s")
    battery_label.config(text=f"🔋 Battery: {sensor_data.get('battery',0)}%")
    fuel_label.config(text=f"⛽ Fuel: {sensor_data.get('fuel',0)}%")
    status_label.config(text=f"📡 Status: {sensor_data.get('status','NORMAL')}")
    root.after(2000, update_labels)  # update every 2 seconds

update_labels()
root.mainloop()
