import random
import time
import threading
import csv
import uuid
import asyncio
import json
import websockets

from datetime import datetime


# ============================================================
# IRON SPIDER VARIABLES
# ============================================================

battery = 100.0
webshooter_battery = 100.0
webshooter_fluid = 100.0

temperature = 28.0

left_arm = 0.0
right_arm = 0.0

left_direction = 1
right_direction = 1

mode = "idle"
running = True

data_log = []

session_id = str(uuid.uuid4())


# ============================================================
# CONNECTED BROWSERS
# ============================================================

clients = set()


# ============================================================
# WEB SHOOTER
# ============================================================

def shoot_web():

    global webshooter_battery
    global webshooter_fluid

    if webshooter_battery <= 0:
        print("Web-shooter battery empty!")
        return

    if webshooter_fluid <= 0:
        print("Web fluid empty!")
        return

    webshooter_battery -= 0.1
    webshooter_fluid -= 0.5

    print("🕷️ Web deployed!")


# ============================================================
# USER COMMANDS
# ============================================================

def get_command():

    global mode
    global running

    while running:

        command = input("> ").lower().strip()

        if command in ["idle", "walk", "run", "dash"]:

            mode = command

            print("Mode changed to:", mode)

        elif command == "web":

            shoot_web()

        elif command == "exit":

            running = False

            break

        else:

            print("Unknown command!")


# ============================================================
# UPDATE SUIT
# ============================================================

def check_suit_health():

    if battery <= 10:
        return "CRITICAL"

    elif temperature >= 75:
        return "CRITICAL"

    elif battery <= 25:
        return "WARNING"

    elif temperature >= 40:
        return "WARNING"

    else:
        return "NORMAL"

def check_health_change():

    global health_status

    new_health = check_suit_health()

    if new_health != health_status:

        print(
            f"⚠️ SUIT HEALTH CHANGED: "
            f"{health_status} → {new_health}"
        )

        health_status = new_health

def update_suit():

    global battery
    global temperature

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

        speed = 0
        power_consumption = 0
        heat = 0

    battery -= power_consumption
    temperature += heat

    if battery < 0:
        battery = 0

    return speed    


# ============================================================
# MOVE ARMS
# ============================================================

def move_arms():

    global left_arm
    global right_arm
    global left_direction
    global right_direction

    left_arm += 5 * left_direction

    if left_arm >= 180:
        left_direction = -1

    if left_arm <= 0:
        left_direction = 1

    right_arm += 5 * right_direction

    if right_arm >= 180:
        right_direction = -1

    if right_arm <= 0:
        right_direction = 1


# ============================================================
# TELEMETRY
# ============================================================

def create_telemetry(speed):

    return {
            "session_id": session_id,

            "timestamp": datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ),

            "mode": mode,

            "health": check_suit_health(),

            "speed": round(speed, 2),

            "battery": round(battery, 2),

            "temperature": round(temperature, 2),

            "left_arm": round(left_arm, 2),

            "right_arm": round(right_arm, 2),

            "webshooter_battery": round(
                webshooter_battery,
                2
            ),

            "webshooter_fluid": round(
                webshooter_fluid,
                2
            )
        }


# ============================================================
# SAVE DATA
# ============================================================

def record_data(speed):

    data = create_telemetry(speed)

    data_log.append(data)


# ============================================================
# DISPLAY
# ============================================================

def display_status(speed):

    print("\n====== IRON SPIDER STATUS ======")

    print("Mode:", mode)

    print("Health:", check_suit_health())

    print(
        "Speed:",
        round(speed, 2),
        "km/h"
    )

    print(
        "Battery:",
        round(battery, 2),
        "%"
    )

    print(
        "Temperature:",
        round(temperature, 2),
        "°C"
    )

    print(
        "Left Arm:",
        round(left_arm, 2),
        "°"
    )

    print(
        "Right Arm:",
        round(right_arm, 2),
        "°"
    )

    print(
        "Webshooter Battery:",
        round(webshooter_battery, 2),
        "%"
    )

    print(
        "Webshooter Fluid:",
        round(webshooter_fluid, 2),
        "%"
    )

    print("===============================\n")


# ============================================================
# WEBSOCKET CLIENT
# ============================================================

async def websocket_handler(websocket):

    clients.add(websocket)

    print("🕷️ VIRTUAL SUIT CONNECTED")

    try:

        # Send current state immediately
        initial_data = create_telemetry(0)

        await websocket.send(
            json.dumps(initial_data)
        )

        # Keep connection alive
        while running:

            await asyncio.sleep(1)

    except websockets.ConnectionClosed:

        pass

    finally:

        clients.discard(websocket)

        print("Virtual suit disconnected.")


# ============================================================
# SEND TELEMETRY
# ============================================================

async def send_telemetry(speed):

    if not clients:
        return

    data = create_telemetry(speed)

    message = json.dumps(data)

    dead_clients = set()

    for client in clients:

        try:

            await client.send(message)

        except:

            dead_clients.add(client)

    for client in dead_clients:

        clients.discard(client)


# ============================================================
# ASYNCIO SERVER
# ============================================================

async def websocket_server():

    server = await websockets.serve(
        websocket_handler,
        "localhost",
        8765
    )

    print("")
    print("====================================")
    print("   IRON SPIDER DIGITAL TWIN")
    print("====================================")
    print("WebSocket server:")
    print("ws://localhost:8765")
    print("Waiting for virtual suit...")
    print("")

    return server


# ============================================================
# MAIN ASYNC PROGRAM
# ============================================================

async def main():

    global running

    # Start WebSocket server
    server = await websocket_server()

    # Start command input
    input_thread = threading.Thread(
        target=get_command,
        daemon=True
    )

    input_thread.start()

    # Main simulator
    while running:

        speed = update_suit()

        move_arms()

        record_data(speed)

        display_status(speed)

        await send_telemetry(speed)

        await asyncio.sleep(1)


    # Stop server
    server.close()

    await server.wait_closed()


# ============================================================
# START
# ============================================================

try:

    asyncio.run(main())

finally:

    # Save CSV
    if data_log:

        with open(
            "iron_spider_data.csv",
            "w",
            newline=""
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=data_log[0].keys()
            )

            writer.writeheader()

            writer.writerows(data_log)

    print("Iron Spider system shut down.")