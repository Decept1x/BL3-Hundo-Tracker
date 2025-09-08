import os
import glob
import time
import json
import sys
import subprocess
try:
    from bl3save.bl3save import BL3Save
except ImportError:
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'bl3-cli-saveedit'])
try:
    from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel
    from PyQt5.QtGui import QFont, QPixmap, QIcon
    from PyQt5.QtCore import Qt, QPropertyAnimation, QTimer
except ImportError:
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'PyQt5'])

# file directory of tracker
ROOT_DIR = os.path.abspath(os.curdir)

# open settings file to get save directory
with open("settings.json", 'r') as file:
    settings = json.load(file)
save_directory = settings["save_directory"]


directory_file_list = glob.glob(f"{save_directory}\\*.sav")
directory_file_list_no_profile =  [file for file in directory_file_list if "profile.sav" not in file]
latest_file = max(directory_file_list, key=os.path.getmtime)
last_save_time = os.path.getmtime(latest_file)
save = BL3Save(latest_file)
save_update = False

# completed counts
crew_challenges = 0
locations = 0
fast_travels = 0
red_chests = 0
missions_completed = 0
eridian_writing = 0
percent_complete = 0

# tracker window
main_window = None

class TrackerWindow(QMainWindow):
    missions_completed_label = None
    missions_completed_image = None
    locations_label = None
    locations_image = None
    fast_travels_label = None
    fast_travels_image = None
    eridian_writings_label = None
    eridian_writings_image = None
    red_chests_label = None
    red_chests_image = None
    crew_challenges_label = None
    crew_challenges_image = None
    percent_complete_label = None
    percent_complete_image = None

    def __init__(self):
        global missions_completed, locations, fast_travels, eridian_writing, red_chests, crew_challenges, percent_complete
        global ROOT_DIR
        super().__init__()
        self.setWindowTitle("BL3 100% Tracker")
        self.setGeometry(0, 0, 275, 441)
        self.setStyleSheet("background-color: black")
        self.setWindowIcon(QIcon(f"{ROOT_DIR}\\Icons\\hundo_icon.png"))

        self.missions_completed_label = self.create_text_label(missions_completed, 0)
        self.missions_completed_image = self.create_image_label("quest", 0)
        self.locations_label = self.create_text_label(locations, 63)
        self.locations_image = self.create_image_label("location", 63)
        self.fast_travels_label = self.create_text_label(fast_travels, 126)
        self.fast_travels_image = self.create_image_label("fast_travel", 126)
        self.eridian_writings_label = self.create_text_label(eridian_writing, 189)
        self.eridian_writings_image = self.create_image_label("eridian_writing", 189)
        self.red_chests_label = self.create_text_label(red_chests, 252)
        self.red_chests_image = self.create_image_label("red_chest", 252)
        self.crew_challenges_label = self.create_text_label(crew_challenges, 315)
        self.crew_challenges_image = self.create_image_label("crew_challenge", 315)
        self.percent_complete_label = self.create_text_label(percent_complete, 378)
        self.percent_complete_image = self.create_image_label("galaxy", 378)

    def create_text_label(self, counter: str, y_level: int) -> QLabel:
        label = QLabel(f"{counter}", self)
        label.setAlignment(Qt.AlignVCenter)
        label.setFont(QFont("Countach", 22))
        label.setStyleSheet("color: white")
        label.setGeometry(80, y_level, 200, 60)
        return label

    def create_image_label(self, counter: str, y_level: int) -> QLabel:
        global ROOT_DIR
        label = QLabel(self)
        label.setAlignment(Qt.AlignCenter)
        label.setGeometry(0, y_level, 80, 60)
        image = QPixmap(f"{ROOT_DIR}\\Icons\\{counter}.png")
        image_scaled = image.scaled(40, 40, transformMode=Qt.SmoothTransformation)
        label.setPixmap(image_scaled)
        return label

def get_data() -> None:
        global crew_challenges, locations, fast_travels, red_chests, missions_completed, eridian_writing, percent_complete
        crew_challenges = 0
        locations = 0
        fast_travels = 0
        red_chests = 0
        missions_completed = 0
        eridian_writing = 0
        percent_complete = 0

        for challenge in save.save.challenge_data:
            challenge_path = challenge.challenge_class_path
            challenge_completed = challenge.completed_count
            if "/Game/GameData/Challenges/CrewChallenges" in challenge_path and challenge_completed == 1:
                if "Reward" in challenge_path or "Challenge_Collection_Journal_Towers" in challenge_path:
                    continue
                crew_challenges += 1
            if "/Game/GameData/Challenges/Discovery" in challenge_path and challenge_completed == 1:
                locations += 1
            if "/Game/GameData/Challenges/RedChests" in challenge_path and challenge_completed == 1:
                red_chests += 1
            if "/Game/GameData/Challenges/EridianWriting" in challenge_path and challenge_completed == 1:
                if "KeystoneActive" in challenge_path:
                    continue
                eridian_writing += 1
            if "/Game/GameData/Challenges/Missions" in challenge_path and challenge_completed == 1:
                missions_completed += 1

        for ft in save.save.active_travel_stations_for_playthrough[0].active_travel_stations:
            ftName = ft.active_travel_station_name
            if "SendOnly" not in ftName and "OneWay" not in ftName and "PatchDLC" not in ftName and "SanctuaryBridge" not in ftName:
                fast_travels += 1
                
        percent_complete = f"{(((crew_challenges / 194) +
                                (locations / 223) +
                                (fast_travels / 48) +
                                (red_chests / 57) +
                                (missions_completed / 95) +
                                (eridian_writing / 30)) / 6 * 100):.1f} %"
        crew_challenges = f"{crew_challenges} / 194"
        fast_travels = f"{fast_travels} / 48"
        eridian_writing = f"{eridian_writing} / 30"
        missions_completed = f"{missions_completed} / 95"
        locations = f"{locations} / 223"
        red_chests = f"{red_chests} / 57"

def update_labels() -> None:
    global main_window
    main_window.missions_completed_label.setText(missions_completed)
    main_window.locations_label.setText(locations)
    main_window.fast_travels_label.setText(fast_travels)
    main_window.eridian_writings_label.setText(eridian_writing)
    main_window.red_chests_label.setText(red_chests)
    main_window.crew_challenges_label.setText(crew_challenges)
    main_window.percent_complete_label.setText(percent_complete)

def check_save_update() -> None:
    global directory_file_list, save_directory, latest_file, current_save_time, last_save_time, save_update, save
    global crew_challenges, locations, fast_travels, red_chests, missions_completed, eridian_writing, percent_complete
    global main_window
    try: 
        directory_file_list = glob.glob(f"{save_directory}\\*.sav")
        directory_file_list_no_profile =  [file for file in directory_file_list if "profile.sav" not in file]
        latest_file = max(directory_file_list, key=os.path.getmtime)
        current_save_time = os.path.getmtime(latest_file)
    except:
        # Sometimes file access is denied which leads to program termination
        # If file access is denied we want the program to continue as normal
        pass
    if current_save_time > last_save_time:
        last_save_time = current_save_time
        save_update = True
        while save_update == True:
            try:
                save = BL3Save(latest_file)
                save_update = False
            except:
                # Sometimes file access is denied which leads to program termination
                # If file access is denied we want the program to continue as normal
                pass

        get_data()
        update_labels()

def main():
    global main_window
    get_data()
    app = QApplication(sys.argv)
    main_window = TrackerWindow()
    main_window.show()
    timer = QTimer()
    timer.timeout.connect(check_save_update)
    timer.start(1000)
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
