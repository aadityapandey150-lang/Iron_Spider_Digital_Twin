import random
import time
import threading
import csv
from datetime import datetime

battery =  100
webshooter_battery = 100
webshooter_fluid = 100
temperature = 28
left_arm = 0
right_arm = 0
left_direction = 1
right_direction = 1
mode = "idle"
running = True
data_log = []


def shoot_web():
    global webshooter_battery, webshooter_fluid

    if webshooter_battery <= 0:
        print("Web-shooter battery empty!")

    elif webshooter_fluid <= 0:
        print("Web fluid empty!")

    else:
        webshooter_battery -= 0.1
        webshooter_fluid -= 0.5
        print("🕷️ Web deployed!")


def get_command():
    global mode, running

    while running:

        command = input("> ").lower()

        if command in ["idle", "walk", "run", "dash"]:
            mode = command

        elif command == "web":
            shoot_web()

        elif command == "exit":
            running = False
            break

        else:
            print("Unknown command!")


input_thread = threading.Thread(target=get_command)
input_thread.start()


while running:

    if mode == "idle":
        speed = 0
        power_consumption = 0.02
        heat = 0.01
    elif mode == "walk":
        speed = random.uniform(0, 7)
        power_consumption = 0.05
        heat = 0.1

    elif mode == "run":
        speed = random.uniform(8, 20)
        power_consumption = 0.1
        heat = 0.3

    elif mode == "dash":
        speed = random.uniform(21, 50)
        power_consumption = 1
        heat = 0.5

    else:
        print("Invalid mode!")
        break  

    battery -= power_consumption
    temperature += heat

    if battery < 0:
        battery = 0
        print("Warning: Charge Your Battery!!")
    
    if temperature >= 75:
         print("Critical Warning: Cooldown Your Suit!!!")
    elif temperature >= 40:
         print("Warning: Suit is overheating!!")

    left_arm += 5*left_direction
    if left_arm >= 180:
        left_direction = -1

    if left_arm <= 0:
        left_direction = 1
        
    right_arm += 5*right_direction
    if right_arm >= 180:
        right_direction = -1
    
    if right_arm <= 0:
        right_direction = 1


    print("====== IRON SPIDER STATUS ======")

    print("Your Mode is:", mode)
    print("Speed:", round(speed, 2), "km/h")
    print("Battery:", round(battery, 2), "%")
    print("Temperature:", round(temperature, 2), "°C")

    print("Left Arm:", round(left_arm, 2), "°")
    print("Right Arm:", round(right_arm, 2), "°")

    print("Webshooter Battery:", round(webshooter_battery, 2), "%")
    print("Webshooter Fluid:", round(webshooter_fluid, 2), "%")

    print("===============================")

    data = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "mode": mode,
        "speed": speed,
        "battery": battery,
        "temperature": temperature,
        "left_arm": left_arm,
        "right_arm": right_arm,
        "webshooter_battery": webshooter_battery,
        "webshooter_fluid": webshooter_fluid
    }

    data_log.append(data)  

    time.sleep(1)

if data_log:
    with open("iron_spider_data.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=data_log[0].keys())
        writer.writeheader()
        writer.writerows(data_log) 
