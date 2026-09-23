import asyncio
import json
import random
import websockets

clients = set()

# Initial Iron Spider telemetry
telemetry = {
    "battery": 87,
    "temperature": 32,
    "speed": 24,
    "leftArm": 72,
    "rightArm": 45,
    "webBattery": 81,
    "webFluid": 76,
    "mode": "COMBAT"
}


async def send_data():
    while True:

        # Temporary simulation
        telemetry["temperature"] = random.randint(30, 38)
        telemetry["speed"] = random.randint(15, 40)
        telemetry["leftArm"] = random.randint(40, 90)
        telemetry["rightArm"] = random.randint(40, 90)

        message = json.dumps(telemetry)

        if clients:
            await asyncio.gather(
                *[
                    client.send(message)
                    for client in clients
                ]
            )

        await asyncio.sleep(2)


async def client_connected(websocket):

    clients.add(websocket)

    print("Virtual suit connected.")

    try:

        await websocket.send(
            json.dumps(telemetry)
        )

        await websocket.wait_closed()

    finally:

        clients.remove(websocket)

        print("Virtual suit disconnected.")


async def main():

    print("IRON SPIDER DIGITAL TWIN SERVER")
    print("WebSocket: ws://localhost:8765")

    async with websockets.serve(
        client_connected,
        "localhost",
        8765
    ):

        await send_data()


asyncio.run(main())