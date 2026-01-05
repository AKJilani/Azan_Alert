import pandas as pd
import time
import os
import subprocess
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXCEL_FILE = os.path.join(BASE_DIR, "namaz_time.xlsx")
AUDIO_DIR = os.path.join(BASE_DIR, "audio")

played_events = set()

def play_audio(audio_path):
    # Windows default player
    process = subprocess.Popen(
        ['cmd', '/c', 'start', '', audio_path],
        shell=True
    )
    return process

while True:
    try:
        df = pd.read_excel(EXCEL_FILE)

        now = datetime.now().replace(second=0, microsecond=0)

        for _, row in df.iterrows():
            event = str(row['Event']).strip()
            event_time = row['Time']
            minutes_before = int(row['Minutes_Before'])

            if event in played_events:
                continue

            # Excel time -> today datetime (NO conversion headache)
            event_datetime = datetime.combine(
                now.date(),
                pd.to_datetime(event_time).time()
            )

            alert_time = event_datetime - timedelta(minutes=minutes_before)

            if now == alert_time:
                if event.lower() == "iftar":
                    audio_file = os.path.join(AUDIO_DIR, "audit_iftar.mp3")
                else:
                    audio_file = os.path.join(AUDIO_DIR, "audit_namaz.mp3")

                if os.path.exists(audio_file):
                    play_audio(audio_file)
                    played_events.add(event)

                    # wait 30 minutes then close player
                    time.sleep(30 * 60)
                    os.system("taskkill /im wmplayer.exe /f")
                    os.system("taskkill /im GrooveMusic.exe /f")

        time.sleep(5)

    except Exception as e:
        print("Error:", e)
        time.sleep(5)
