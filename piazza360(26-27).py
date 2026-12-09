import time

import paho.mqtt.publish as publish
import pygame
import RPi.GPIO as GPIO
from gpiozero import Button

broker = "broker.hivemq.com"
topic = "majorana/sistemi/piazza3d/postazione"
MP3_FOLDER = "/home/pi/Documents/Piazza maggiaur/"
SUONO_AVVIO = "podesta.mp3"

# Sensore a ultrasuoni (numeri GPIO in modalità BCM)
GPIO_TRIGGER = 8  # GPIO 8 - pin 24
GPIO_ECHO = 7     # GPIO 7 - pin 26

DISTANZA_PRESENZA_CM = 50     # sotto questa distanza c'è qualcuno
VELOCITA_SUONO_CM_S = 34300
DURATA_TRIGGER_S = 0.00001    # impulso di 10 microsecondi
TIMEOUT_ECO_S = 0.04          # l'HC-SR04 tiene l'eco alta al massimo ~38 ms
PAUSA_CICLO_S = 0.06          # tra due misure servono almeno 60 ms

# Con pull_up=True gpiozero dà 1 quando il pulsante è premuto
PREMUTO = 1

# nome: (numero GPIO, file audio)
PULSANTI = {
    "banchi": (27, "banchi.mp3"),        # GPIO 27 - pin 13
    "petronio": (15, "petrolio.mp3"),    # GPIO 15 - pin 10
    "accursio": (10, "accursio.mp3"),    # GPIO 10 - pin 19
    "maggiore": (25, "maggiore.mp3"),    # GPIO 25 - pin 22
    "maggiore 2": (17, "maggiore.mp3"),  # GPIO 17 - pin 11
    "podesta": (24, "podesta.mp3"),      # GPIO 24 - pin 18
    "notari": (14, "notari.mp3"),        # GPIO 14 - pin 8
}


def distance():
    """Distanza in cm, oppure None se il sensore non risponde."""
    # impulso di trigger
    GPIO.output(GPIO_TRIGGER, True)
    time.sleep(DURATA_TRIGGER_S)
    GPIO.output(GPIO_TRIGGER, False)

    # aspetta che l'eco salga, senza bloccarsi per sempre
    StartTime = time.perf_counter()
    limite = StartTime + TIMEOUT_ECO_S
    while GPIO.input(GPIO_ECHO) == 0:
        StartTime = time.perf_counter()
        if StartTime > limite:
            return None

    # misura quanto resta alta l'eco
    StopTime = StartTime
    limite = StartTime + TIMEOUT_ECO_S
    while GPIO.input(GPIO_ECHO) == 1:
        StopTime = time.perf_counter()
        if StopTime > limite:
            return None

    # andata e ritorno, quindi si divide per 2
    return (StopTime - StartTime) * VELOCITA_SUONO_CM_S / 2


def play(file2play):
    try:
        pygame.mixer.music.load(MP3_FOLDER + file2play)
        pygame.mixer.music.play()
    except pygame.error as errore:
        print(f"Impossibile riprodurre {file2play}: {errore}")


def pubblica(stato):
    try:
        publish.single(topic, stato, hostname=broker)
    except OSError as errore:
        print(f"Broker MQTT non raggiungibile: {errore}")


def leggi_presenza():
    dist = distance()
    if dist is None:
        print("Sensore: nessuna eco")
        return "OFF"
    print("Measured Distance = %.1f cm" % dist)
    if 0 < dist < DISTANZA_PRESENZA_CM:
        return "ON"
    return "OFF"


def aggiorna_presenza(stato, stato_precedente):
    """Pubblica su MQTT solo quando la presenza cambia."""
    if stato != stato_precedente:
        pubblica(stato)
    return stato


def crea_pulsanti():
    return {nome: (Button(pin, pull_up=True), file_audio)
            for nome, (pin, file_audio) in PULSANTI.items()}


def leggi_stati(pulsanti):
    return {nome: pulsante.value for nome, (pulsante, _) in pulsanti.items()}


def controlla_pulsanti(pulsanti, stati_precedenti):
    for nome, (pulsante, file_audio) in pulsanti.items():
        stato = pulsante.value
        if stato != stati_precedenti[nome]:
            print(f"status {nome} = {stato}")
            if stato == PREMUTO:
                play(file_audio)
            stati_precedenti[nome] = stato


def main():
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(GPIO_TRIGGER, GPIO.OUT, initial=GPIO.LOW)
    GPIO.setup(GPIO_ECHO, GPIO.IN)
    pygame.mixer.init()

    pulsanti = crea_pulsanti()
    stati = leggi_stati(pulsanti)
    presenza = None
    play(SUONO_AVVIO)

    try:
        while True:
            presenza = aggiorna_presenza(leggi_presenza(), presenza)
            controlla_pulsanti(pulsanti, stati)
            time.sleep(PAUSA_CICLO_S)
    except KeyboardInterrupt:
        print("Programma fermato")
    finally:
        GPIO.cleanup([GPIO_TRIGGER, GPIO_ECHO])


if __name__ == "__main__":
    main()
