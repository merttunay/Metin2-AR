
import cv2
import mediapipe as mp
import numpy as np
import time
from pathlib import Path
import socket
import json

# Godot baglantisi
udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

godot_adres = ("127.0.0.1", 5005)

# El takip modeli
model_yolu = Path(__file__).parent / "models/hand_landmarker.task"

ayarlar = mp.tasks.vision.HandLandmarkerOptions(
    base_options=mp.tasks.BaseOptions(
        model_asset_path=str(model_yolu)
    ),
    running_mode=mp.tasks.vision.RunningMode.VIDEO,
    num_hands=2,
    min_hand_detection_confidence=0.5,
    min_hand_presence_confidence=0.5,
    min_tracking_confidence=0.5
)

el_takip = mp.tasks.vision.HandLandmarker.create_from_options(ayarlar)

# El noktalarinin baglantilari
baglantilar = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17)
]

# Kamera
kamera = cv2.VideoCapture(0)
kamera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
kamera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)


if not kamera.isOpened():
    el_takip.close()
    raise RuntimeError("Kamera acilamadi!")

debug = True
onceki_zaman = time.monotonic()

try:
    while True:
        basarili, goruntu = kamera.read()

        if not basarili:
            break

        goruntu = cv2.flip(goruntu, 1)
        yukseklik, genislik = goruntu.shape[:2]

        # MediaPipe icin RGB donusumu
        rgb = cv2.cvtColor(goruntu, cv2.COLOR_BGR2RGB)

        mp_goruntu = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        zaman = time.monotonic_ns() // 1_000_000

        sonuc = el_takip.detect_for_video(
            mp_goruntu, zaman
        )

        # Algilanan eller
        for el in sonuc.hand_landmarks:

            noktalar = []

            for nokta in el:
                x = int(nokta.x * genislik)
                y = int(nokta.y * yukseklik)

                noktalar.append((x, y))

            # Avuc ici merkezi
            avuc_noktalari = [
                noktalar[0],
                noktalar[5],
                noktalar[9],
                noktalar[13],
                noktalar[17]
            ]

            merkez = np.mean(
                avuc_noktalari, axis=0
            ).astype(int)

            merkez = tuple(merkez)
                        # Godot'a el koordinatlarini gonder
            veri = {
                "x": float(merkez[0] / genislik),
                "y": float(merkez[1] / yukseklik)
            }

            udp.sendto(
                json.dumps(veri).encode("utf-8"),
                godot_adres
            )

            if debug:

                # El iskeleti
                for a, b in baglantilar:
                    cv2.line(
                        goruntu,
                        noktalar[a],
                        noktalar[b],
                        (0, 255, 0),
                        2
                    )

                # 21 el noktasi
                for i, nokta in enumerate(noktalar):
                    cv2.circle(
                        goruntu, nokta, 5,
                        (0, 255, 255), -1
                    )

                    cv2.putText(
                        goruntu, str(i), nokta,
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.4, (255, 255, 255), 1
                    )

                # Avuc ici merkezi
                cv2.circle(
                    goruntu, merkez, 9,
                    (0, 0, 255), -1
                )

                cv2.putText(
                    goruntu, "Avuc ici", merkez,
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6, (0, 0, 255), 2
                )

        # FPS hesaplama
        simdiki_zaman = time.monotonic()

        fps = 1 / max(
            simdiki_zaman - onceki_zaman, 0.000001
        )

        onceki_zaman = simdiki_zaman

        cv2.putText(
            goruntu, f"FPS: {int(fps)}",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8, (0, 255, 0), 2
        )

        cv2.imshow("Metin2 AR", goruntu)

        tus = cv2.waitKey(1) & 0xFF

        if tus == ord("q"):
            break

        if tus == ord("d"):
            debug = not debug

finally:
    el_takip.close()
    kamera.release()
    cv2.destroyAllWindows()
