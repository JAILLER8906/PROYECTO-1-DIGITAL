from machine import Pin, PWM
import time
import random

# ---------------- CONFIGURACIÓN ---------------- #

PINES = {
    'leds': [33, 13, 14],   # LED verde ahora en 33
    'buzzer': 18,
    'j1': [25, 26, 27, 32],
    'j2': [19, 21, 22, 23],
    'inicio': 16,
    'fin': 5,
    'modo_simon': 17
}

# Inicializar LEDs correctamente
LEDS = [Pin(p, Pin.OUT) for p in PINES['leds']]

# ---------------- BUZZER ---------------- #

buzzer = PWM(Pin(PINES['buzzer']))
buzzer.freq(2000)
buzzer.duty(0)

# ---------------- BOTONES ---------------- #

BOTON_INICIO = Pin(PINES['inicio'], Pin.IN, Pin.PULL_DOWN)
BOTON_FIN = Pin(PINES['fin'], Pin.IN, Pin.PULL_DOWN)
BOTON_MODO = Pin(PINES['modo_simon'], Pin.IN, Pin.PULL_DOWN)

BOTONES_J1 = [Pin(p, Pin.IN, Pin.PULL_DOWN) for p in PINES['j1']]
BOTONES_J2 = [Pin(p, Pin.IN, Pin.PULL_DOWN) for p in PINES['j2']]

# ---------------- VARIABLES ---------------- #

puntaje_j1 = 0
puntaje_j2 = 0
modo_juego = 1
bandera_simon = False

# ---------------- INTERRUPCIÓN SIMÓN ---------------- #

def activar_simon(pin):
    global bandera_simon
    bandera_simon = True

BOTON_MODO.irq(trigger=Pin.IRQ_RISING, handler=activar_simon)

# ---------------- ANTI-REBOTE ---------------- #

def esperar_boton(lista_botones):
    while True:
        for i in range(4):
            if lista_botones[i].value():
                time.sleep(0.05) #50 ms para estabilizacion señal#
                if lista_botones[i].value():
                    while lista_botones[i].value():
                        pass
                    return i

# ---------------- MODO SIMÓN ---------------- #

def modo_simon():
    global bandera_simon

    print("\n MODO SIMÓN DICE ")

    secuencia = []
    ronda = 0

    while True:

        if BOTON_FIN.value():
            bandera_simon = False
            print("Simón finalizado manualmente")
            return

        ronda += 1
        print("Ronda:", ronda)

        nuevo = random.randint(0, 3)
        secuencia.append(nuevo)

        # Mostrar secuencia
        for elemento in secuencia:

            if elemento < 3:
                LEDS[elemento].value(1)
                time.sleep(0.5)
                LEDS[elemento].value(0)
            else:
                buzzer.duty(512)
                time.sleep(0.5)
                buzzer.duty(0)

            time.sleep(0.3)

        # Validar secuencia
        for esperado in secuencia:

            presionado = esperar_boton(BOTONES_J1)

            if presionado != esperado:
                print("Perdiste en ronda", ronda)
                print("Puntaje logrado:", ronda - 1)
                bandera_simon = False
                return

        print("Correcto")
        time.sleep(0.8)

# ---------------- MENÚ ---------------- #

print("Presione INICIO para comenzar")

while not BOTON_INICIO.value():
    pass

print("Seleccione modo:")
print("Botón 1 (J1) → 1 jugador")
print("Botón 2 (J1) → 2 jugadores")

while True:
    if BOTONES_J1[0].value():
        modo_juego = 1
        break
    if BOTONES_J1[1].value():
        modo_juego = 2
        break

print("Modo seleccionado:", modo_juego)
time.sleep(1)

# ---------------- JUEGO NORMAL ---------------- #

while True:

    if bandera_simon:
        bandera_simon = False
        modo_simon()
        print("Regresando al modo normal...\n")
        time.sleep(1)

    if BOTON_FIN.value():
        break

    time.sleep(random.uniform(1, 5))

    estimulo = random.randint(0, 3)
    ganador = None
    inicio_tiempo = time.ticks_ms()

    error_j1 = False
    error_j2 = False

    # Activar estímulo
    if estimulo < 3:
        LEDS[estimulo].value(1)
    else:
        buzzer.duty(512)

    # Esperar respuesta
    while ganador is None:

        if BOTON_FIN.value():
            ganador = "FIN"
            break

        # Jugador 1
        for i in range(4):
            if BOTONES_J1[i].value():
                time.sleep(0.05)
                if BOTONES_J1[i].value():
                    while BOTONES_J1[i].value():
                        pass
                    if i == estimulo:
                        ganador = "Jugador 1"
                        puntaje_j1 += 1
                    else:
                        if not error_j1:
                            puntaje_j1 -= 1
                            error_j1 = True

        # Jugador 2
        if modo_juego == 2:
            for i in range(4):
                if BOTONES_J2[i].value():
                    time.sleep(0.05)
                    if BOTONES_J2[i].value():
                        while BOTONES_J2[i].value():
                            pass
                        if i == estimulo:
                            ganador = "Jugador 2"
                            puntaje_j2 += 1
                        else:
                            if not error_j2:
                                puntaje_j2 -= 1
                                error_j2 = True

    # Apagar estímulo
    if estimulo < 3:
        LEDS[estimulo].value(0)
    else:
        buzzer.duty(0)

    if ganador == "FIN":
        break

    fin_tiempo = time.ticks_ms()
    tiempo_reaccion = time.ticks_diff(fin_tiempo, inicio_tiempo)

    print("-------------------------")
    print("Estímulo:", estimulo + 1)
    print("Ganador ronda:", ganador)
    print("Tiempo reacción:", tiempo_reaccion, "ms")
    print("Puntaje J1:", puntaje_j1)

    if modo_juego == 2:
        print("Puntaje J2:", puntaje_j2)

    print("-------------------------")
    time.sleep(1)

# ---------------- FINAL ---------------- #

print("\n JUEGO FINALIZADO ")
print("Puntaje Final J1:", puntaje_j1)

if modo_juego == 2:
    print("Puntaje Final J2:", puntaje_j2)