import random
import time

battery =  100
webshooter_battery = 100
webshooter_fluid = 100
temperature = 28
left_arm = 0
right_arm = 0
left_direction = 1
right_direction = 1
mode = str(input("Enter mode (idle/walk/run/dash): "))

while True:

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

    webshooter_battery -= 0.1   #0.1
    if webshooter_battery < 0:
            webshooter_battery = 0
            print("Warning: Charge Your Webshooters!!")

    webshooter_fluid -= 0.5    #0.5
    if webshooter_fluid < 0:
         webshooter_fluid = 0
         print("Warning: Refill Your Webshooters!!")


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

    time.sleep(1)