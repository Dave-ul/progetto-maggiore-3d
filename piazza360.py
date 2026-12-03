import paho.mqtt.publish as publish
from gpiozero import Button
import time
from pydub import AudioSegment
from pydub.playback import play
import pygame
import RPi.GPIO as GPIO

broker = "broker.hivemq.com"
topic = "majorana/sistemi/piazza3d/postazione"
mp3folder = "/home/pi/Documents/Piazza maggiaur/"

GPIO.setmode(GPIO.BCM)
 
#set GPIO Pins
GPIO_TRIGGER = 18
GPIO_ECHO = 24
LED = 23

#set GPIO direction (IN / OUT)
GPIO.setup(GPIO_TRIGGER, GPIO.OUT)
GPIO.setup(GPIO_ECHO, GPIO.IN)
GPIO.setup(LED, GPIO.OUT)

#settaggio pulsanti
banchi = Button(2, pull_up=True)
petrolio = Button(3, pull_up=True)
accursio = Button(4, pull_up=True)
maggiore = Button(17, pull_up=True)
podesta = Button(27, pull_up=True)
notari = Button(25, pull_up=True)

#stato presente e futuro pulsanti
lastStatus_1 = 1
Status_1 = 1
lastStatus_2 = 0
Status_2 = 0
lastStatus_3 = 0
Status_3 = 0
lastStatus_4 = 0
Status_4 = 0
lastStatus_5 = 0
Status_5 = 0
lastStatus_6 = 0
Status_6 = 0

  
def distance():
    # set Trigger to HIGH
    GPIO.output(GPIO_TRIGGER, True)
 
    # set Trigger after 0.01ms to LOW
    time.sleep(0.00001)
    GPIO.output(GPIO_TRIGGER, False)
 
    StartTime = time.time()
    StopTime = time.time()
 
    # save StartTime
    while GPIO.input(GPIO_ECHO) == 0:
        StartTime = time.time()
 
    # save time of arrival
    while GPIO.input(GPIO_ECHO) == 1:
        StopTime = time.time()
 
    # time difference between start and arrival
    TimeElapsed = StopTime - StartTime
    # multiply with the sonic speed (34300 cm/s)
    # and divide by 2, because there and back
    distance = (TimeElapsed * 34300) / 2
 
    return distance

def play(file2play, folder):
    pygame.mixer.init()
    pygame.mixer.music.load(folder+file2play)
    pygame.mixer.music.play()
play("podesta.mp3", mp3folder) 
while True:
    dist = distance()
    if dist > 0 and dist < 50:
        GPIO.output(LED, True)
        s = "ON"
                
    else:
        GPIO.output(LED, False)
        s = "OFF"
    print ("Measured Distance = %.1f cm" % dist)
    publish.single(topic,s,hostname=broker)
    
    Status_1 = banchi.value
    Status_2 = petrolio.value
    Status_3 = accursio.value
    Status_4 = maggiore.value
    Status_5 = podesta.value
    Status_6 = notari.value
    print(f"status pulsante={notari.value}")
    
    if Status_1 != lastStatus_1:
        if Status_1 == 1:
            play("banchi.mp3", mp3folder)
        print(f"status1 ={Status_1}")
        lastStatus_1 = Status_1
        
    if Status_2 != lastStatus_2:
        if Status_2 == 0:
            play("petrolio.mp3", mp3folder)
        print(f"status2 ={Status_2}")
        lastStatus_2 = Status_2
        
    if Status_3 != lastStatus_3:
        if Status_3 == 0:            
            play("accursio.mp3", mp3folder)            
        print(f"status3 ={Status_3}")
        lastStatus_3 = Status_3
        
    if Status_4 != lastStatus_4:
        if Status_4 == 0:
            play("maggiore.mp3", mp3folder) 
        print(f"status3 ={Status_3}")
        lastStatus_4 = Status_4
        
    if Status_5 != lastStatus_5:
        if Status_5 == 0:
            play("podesta.mp3", mp3folder) 
        print(f"status3 ={Status_3}")
        lastStatus_5 = Status_5
        
    if Status_6 != lastStatus_6:
        if Status_6 == 0:
            play("notari.mp3", mp3folder) 
        print(f"status3 ={Status_3}")
        lastStatus_6 = Status_6
    
