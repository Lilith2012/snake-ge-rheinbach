#!/usr/bin/env python3
"""
Snake - Gesamtschule Rheinbach Edition
Ein Spiel von Lilith
"""

import pygame
import random
import sys
import os

# --- Pygame starten ---
pygame.init()
pygame.mixer.init()

# --- Fenster-Einstellungen ---
BREITE = 800
HOEHE = 640
ZELLENGROESSE = 20
SPIELFELD_Y_START = 80  # Platz oben fuer Header mit Logo

# Spielfeld-Groesse in Zellen
SPALTEN = BREITE // ZELLENGROESSE
ZEILEN = (HOEHE - SPIELFELD_Y_START) // ZELLENGROESSE

# --- Farben (Gesamtschule Rheinbach Branding) ---
BLAU = (0, 103, 153)        # #006799 - Schulfarbe
HELLBLAU = (30, 115, 190)   # #1e73be
WEINROT = (192, 58, 76)     # #c03a4c
WEISS = (255, 255, 255)
SCHWARZ = (0, 0, 0)
DUNKELGRAU = (30, 30, 40)
GRAU = (60, 60, 80)
GRUEN = (0, 200, 80)
HELLGRUEN = (0, 255, 100)
ROT = (255, 50, 50)
GOLD = (255, 215, 0)

# --- Fenster erstellen ---
fenster = pygame.display.set_mode((BREITE, HOEHE))
pygame.display.set_caption("Snake - Gesamtschule Rheinbach Edition")

# --- Logo laden ---
logo = None
logo_pfad = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schullogo.jpg")
try:
    logo_original = pygame.image.load(logo_pfad)
    # Logo auf passende Groesse skalieren (Hoehe = 60px)
    logo_hoehe = 60
    faktor = logo_hoehe / logo_original.get_height()
    logo_breite = int(logo_original.get_width() * faktor)
    logo = pygame.transform.smoothscale(logo_original, (logo_breite, logo_hoehe))
except Exception:
    logo = None

# --- Schriften ---
schrift_gross = pygame.font.SysFont("Arial", 36, bold=True)
schrift_mittel = pygame.font.SysFont("Arial", 24, bold=True)
schrift_klein = pygame.font.SysFont("Arial", 18)
schrift_mini = pygame.font.SysFont("Arial", 14)

# --- Uhr ---
uhr = pygame.time.Clock()

# --- Richtungen ---
OBEN = (0, -1)
UNTEN = (0, 1)
LINKS = (-1, 0)
RECHTS = (1, 0)


def header_zeichnen(punkte, highscore):
    """Zeichnet den Header mit Logo, Schulname und Punktestand."""
    # Header-Hintergrund
    pygame.draw.rect(fenster, BLAU, (0, 0, BREITE, SPIELFELD_Y_START))
    pygame.draw.line(fenster, HELLBLAU, (0, SPIELFELD_Y_START - 1),
                     (BREITE, SPIELFELD_Y_START - 1), 2)

    # Logo links
    x_offset = 10
    if logo:
        fenster.blit(logo, (x_offset, (SPIELFELD_Y_START - logo.get_height()) // 2))
        x_offset = logo.get_width() + 15

    # Punkte rechts
    punkte_text = schrift_mittel.render(f"Punkte: {punkte}", True, WEISS)
    fenster.blit(punkte_text, (BREITE - punkte_text.get_width() - 15, 15))

    highscore_text = schrift_klein.render(f"Highscore: {highscore}", True, GOLD)
    fenster.blit(highscore_text, (BREITE - highscore_text.get_width() - 15, 48))


def spielfeld_zeichnen():
    """Zeichnet das Spielfeld-Gitter."""
    fenster.fill(DUNKELGRAU, (0, SPIELFELD_Y_START, BREITE, HOEHE - SPIELFELD_Y_START))

    # Dezentes Gitter
    for x in range(0, BREITE, ZELLENGROESSE):
        pygame.draw.line(fenster, (40, 40, 55), (x, SPIELFELD_Y_START), (x, HOEHE))
    for y in range(SPIELFELD_Y_START, HOEHE, ZELLENGROESSE):
        pygame.draw.line(fenster, (40, 40, 55), (0, y), (BREITE, y))


def schlange_zeichnen(schlange):
    """Zeichnet die Schlange."""
    for i, (x, y) in enumerate(schlange):
        rect = pygame.Rect(
            x * ZELLENGROESSE,
            y * ZELLENGROESSE + SPIELFELD_Y_START,
            ZELLENGROESSE,
            ZELLENGROESSE
        )
        if i == 0:
            # Kopf in Weinrot
            pygame.draw.rect(fenster, WEINROT, rect)
            pygame.draw.rect(fenster, WEISS, rect, 1)
            # Augen
            auge_groesse = 4
            mitte_x = rect.centerx
            mitte_y = rect.centery
            pygame.draw.circle(fenster, WEISS, (mitte_x - 4, mitte_y - 2), auge_groesse)
            pygame.draw.circle(fenster, WEISS, (mitte_x + 4, mitte_y - 2), auge_groesse)
            pygame.draw.circle(fenster, SCHWARZ, (mitte_x - 4, mitte_y - 2), 2)
            pygame.draw.circle(fenster, SCHWARZ, (mitte_x + 4, mitte_y - 2), 2)
        else:
            # Koerper in Blau-Toenen
            helligkeit = max(0.4, 1.0 - (i / len(schlange)) * 0.6)
            farbe = (
                int(0 * helligkeit),
                int(103 * helligkeit + 50),
                int(153 * helligkeit + 30)
            )
            pygame.draw.rect(fenster, farbe, rect)
            pygame.draw.rect(fenster, BLAU, rect, 1)


def essen_zeichnen(position, spezial=False):
    """Zeichnet das Essen."""
    x, y = position
    zentrum = (
        x * ZELLENGROESSE + ZELLENGROESSE // 2,
        y * ZELLENGROESSE + SPIELFELD_Y_START + ZELLENGROESSE // 2
    )

    if spezial:
        # Spezial-Essen: goldener Stern
        pygame.draw.circle(fenster, GOLD, zentrum, ZELLENGROESSE // 2)
        pygame.draw.circle(fenster, WEISS, zentrum, ZELLENGROESSE // 4)
    else:
        # Normales Essen: roter Apfel
        pygame.draw.circle(fenster, ROT, zentrum, ZELLENGROESSE // 2 - 1)
        pygame.draw.circle(fenster, (255, 100, 100), zentrum, ZELLENGROESSE // 4)
        # Kleines Blatt
        blatt = (zentrum[0] + 2, zentrum[1] - ZELLENGROESSE // 2 + 2)
        pygame.draw.ellipse(fenster, GRUEN, (blatt[0], blatt[1], 6, 4))


def neues_essen(schlange):
    """Erzeugt eine neue zufaellige Position fuer Essen."""
    while True:
        pos = (random.randint(0, SPALTEN - 1), random.randint(0, ZEILEN - 1))
        if pos not in schlange:
            return pos


def game_over_bildschirm(punkte, highscore):
    """Zeigt den Game-Over-Bildschirm."""
    # Halbtransparenter Overlay
    overlay = pygame.Surface((BREITE, HOEHE))
    overlay.set_alpha(180)
    overlay.fill(SCHWARZ)
    fenster.blit(overlay, (0, 0))

    # Game Over Text
    go_text = schrift_gross.render("GAME OVER", True, WEINROT)
    fenster.blit(go_text, (BREITE // 2 - go_text.get_width() // 2, HOEHE // 3 - 30))

    # Punkte
    p_text = schrift_mittel.render(f"Punkte: {punkte}", True, WEISS)
    fenster.blit(p_text, (BREITE // 2 - p_text.get_width() // 2, HOEHE // 3 + 30))

    if punkte >= highscore and punkte > 0:
        hs_text = schrift_mittel.render("Neuer Highscore!", True, GOLD)
        fenster.blit(hs_text, (BREITE // 2 - hs_text.get_width() // 2, HOEHE // 3 + 65))

    # Neustart-Hinweis
    r_text = schrift_klein.render("LEERTASTE = Nochmal  |  ESC = Beenden", True, HELLBLAU)
    fenster.blit(r_text, (BREITE // 2 - r_text.get_width() // 2, HOEHE // 3 + 110))

    pygame.display.flip()


def startbildschirm():
    """Zeigt den Startbildschirm."""
    fenster.fill(DUNKELGRAU)

    # Logo gross in der Mitte
    if logo:
        gross_faktor = 1.5
        gross_logo = pygame.transform.smoothscale(
            logo,
            (int(logo.get_width() * gross_faktor), int(logo.get_height() * gross_faktor))
        )
        fenster.blit(gross_logo, (BREITE // 2 - gross_logo.get_width() // 2, 60))

    # Titel
    titel = schrift_gross.render("SNAKE", True, WEINROT)
    fenster.blit(titel, (BREITE // 2 - titel.get_width() // 2, 180))

    untertitel = schrift_mittel.render("Gesamtschule Rheinbach Edition", True, HELLBLAU)
    fenster.blit(untertitel, (BREITE // 2 - untertitel.get_width() // 2, 225))

    # Von Lilith
    von_text = schrift_klein.render("Ein Spiel von Lilith", True, WEISS)
    fenster.blit(von_text, (BREITE // 2 - von_text.get_width() // 2, 280))

    # Steuerung
    y_start = 340
    steuerung_titel = schrift_mittel.render("Steuerung:", True, GOLD)
    fenster.blit(steuerung_titel, (BREITE // 2 - steuerung_titel.get_width() // 2, y_start))

    steuerungen = [
        "Pfeiltasten oder WASD = Schlange steuern",
        "P = Pause",
        "ESC = Beenden",
    ]
    for i, text in enumerate(steuerungen):
        s_text = schrift_klein.render(text, True, WEISS)
        fenster.blit(s_text, (BREITE // 2 - s_text.get_width() // 2, y_start + 40 + i * 28))

    # Start-Hinweis
    start_text = schrift_mittel.render("LEERTASTE zum Starten!", True, GRUEN)
    fenster.blit(start_text, (BREITE // 2 - start_text.get_width() // 2, 510))

    pygame.display.flip()

    # Auf Tastendruck warten
    warten = True
    while warten:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_SPACE:
                    warten = False


def pause_bildschirm():
    """Zeigt die Pause-Anzeige."""
    overlay = pygame.Surface((BREITE, HOEHE))
    overlay.set_alpha(150)
    overlay.fill(SCHWARZ)
    fenster.blit(overlay, (0, 0))

    pause_text = schrift_gross.render("PAUSE", True, HELLBLAU)
    fenster.blit(pause_text, (BREITE // 2 - pause_text.get_width() // 2, HOEHE // 2 - 40))

    weiter_text = schrift_klein.render("P druecken zum Weiterspielen", True, WEISS)
    fenster.blit(weiter_text, (BREITE // 2 - weiter_text.get_width() // 2, HOEHE // 2 + 20))

    pygame.display.flip()


def hauptspiel():
    """Die Hauptspielschleife."""
    highscore = 0

    while True:
        startbildschirm()

        # Schlange initialisieren (Mitte des Spielfelds)
        start_x = SPALTEN // 2
        start_y = ZEILEN // 2
        schlange = [(start_x, start_y)]
        richtung = RECHTS
        eingabe_puffer = []  # Puffer fuer Tasteneingaben

        # Essen platzieren
        essen = neues_essen(schlange)
        spezial_essen = None
        spezial_timer = 0

        punkte = 0
        geschwindigkeit = 8  # Startgeschwindigkeit (FPS)
        laeuft = True
        pause = False

        while laeuft:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN:
                    # Pause
                    if event.key == pygame.K_p:
                        pause = not pause
                        if pause:
                            pause_bildschirm()
                        continue

                    # Beenden
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()

                    # Richtung in Puffer speichern (max 3 Eingaben)
                    if not pause and len(eingabe_puffer) < 3:
                        if event.key in (pygame.K_UP, pygame.K_w):
                            eingabe_puffer.append(OBEN)
                        elif event.key in (pygame.K_DOWN, pygame.K_s):
                            eingabe_puffer.append(UNTEN)
                        elif event.key in (pygame.K_LEFT, pygame.K_a):
                            eingabe_puffer.append(LINKS)
                        elif event.key in (pygame.K_RIGHT, pygame.K_d):
                            eingabe_puffer.append(RECHTS)

            if pause:
                uhr.tick(15)
                continue

            # Naechste gueltige Richtung aus dem Puffer holen
            while eingabe_puffer:
                gewuenschte = eingabe_puffer.pop(0)
                # Pruefen: nicht rueckwaerts (gegenteil der aktuellen Richtung)
                if (gewuenschte[0] + richtung[0] != 0 or
                        gewuenschte[1] + richtung[1] != 0):
                    richtung = gewuenschte
                    break

            # Neue Kopfposition berechnen
            kopf_x = schlange[0][0] + richtung[0]
            kopf_y = schlange[0][1] + richtung[1]

            # Wandkollision pruefen
            if kopf_x < 0 or kopf_x >= SPALTEN or kopf_y < 0 or kopf_y >= ZEILEN:
                laeuft = False
                break

            # Selbstkollision pruefen
            if (kopf_x, kopf_y) in schlange:
                laeuft = False
                break

            # Schlange bewegen
            schlange.insert(0, (kopf_x, kopf_y))

            # Essen pruefen
            gegessen = False
            if (kopf_x, kopf_y) == essen:
                punkte += 10
                essen = neues_essen(schlange)
                gegessen = True
                # Geschwindigkeit erhoehen
                geschwindigkeit = min(20, 8 + punkte // 30)

                # Chance auf Spezial-Essen
                if random.random() < 0.3 and spezial_essen is None:
                    spezial_essen = neues_essen(schlange)
                    spezial_timer = 100  # Frames bis es verschwindet

            if spezial_essen and (kopf_x, kopf_y) == spezial_essen:
                punkte += 50
                spezial_essen = None
                gegessen = True

            if not gegessen:
                schlange.pop()  # Schwanz entfernen wenn nichts gegessen

            # Spezial-Essen Timer
            if spezial_essen:
                spezial_timer -= 1
                if spezial_timer <= 0:
                    spezial_essen = None

            # --- Zeichnen ---
            spielfeld_zeichnen()
            essen_zeichnen(essen)
            if spezial_essen:
                essen_zeichnen(spezial_essen, spezial=True)
            schlange_zeichnen(schlange)
            header_zeichnen(punkte, highscore)

            pygame.display.flip()
            uhr.tick(geschwindigkeit)

        # Game Over
        if punkte > highscore:
            highscore = punkte

        game_over_bildschirm(punkte, highscore)

        # Auf Neustart oder Beenden warten
        warten = True
        while warten:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        warten = False
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()


# --- Spiel starten ---
if __name__ == "__main__":
    hauptspiel()
