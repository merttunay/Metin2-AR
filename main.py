
import cv2
import mediapipe as mp
import numpy as np
import time
import socket
import json
import struct

from pathlib import Path


# ==============================
# GODOT BAGLANTISI
# ==============================

udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
godot_adres = ("127.0.0.1", 5005)

video_socket = None


def video_gonder(goruntu):

    global video_socket

    try:

        if video_socket is None:
            video_socket = socket.create_connection(
                ("127.0.0.1", 5006),
                timeout=0.5
            )

        basarili, jpg = cv2.imencode(
            ".jpg",
            goruntu,
            [cv2.IMWRITE_JPEG_QUALITY, 80]
        )

        if basarili:

            video_verisi = jpg.tobytes()

            video_socket.sendall(
                struct.pack("<I", len(video_verisi))
                + video_verisi
            )

    except OSError:

        if video_socket is not None:
            video_socket.close()

        video_socket = None


# ==============================
# MEDIAPIPE EL TAKIBI
# ==============================

model_yolu = (
    Path(__file__).parent
    / "models"
    / "hand_landmarker.task"
)

ayarlar = mp.tasks.vision.HandLandmarkerOptions(

    base_options=mp.tasks.BaseOptions(
        model_asset_path=str(model_yolu)
    ),

    running_mode=mp.tasks.vision.RunningMode.VIDEO,

    num_hands=1,

    min_hand_detection_confidence=0.5,
    min_hand_presence_confidence=0.5,
    min_tracking_confidence=0.5

)

el_takip = (
    mp.tasks.vision.HandLandmarker
    .create_from_options(ayarlar)
)


# ==============================
# EL ISKELETI
# ==============================

baglantilar = [

    (0, 1), (1, 2), (2, 3), (3, 4),

    (0, 5), (5, 6), (6, 7), (7, 8),

    (5, 9), (9, 10), (10, 11), (11, 12),

    (9, 13), (13, 14), (14, 15), (15, 16),

    (13, 17), (17, 18), (18, 19), (19, 20),

    (0, 17)

]


# ==============================
# KAMERA
# ==============================

kamera = cv2.VideoCapture(0)

kamera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
kamera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

if not kamera.isOpened():

    el_takip.close()
    udp.close()
    kamera.release()

    raise RuntimeError("Kamera acilamadi!")


debug = True

onceki_zaman = time.monotonic()


# ==============================
# ANA DONGU
# ==============================

try:

    while True:

        basarili, goruntu = kamera.read()

        if not basarili:
            break

        goruntu = cv2.flip(goruntu, 1)

        yukseklik, genislik = goruntu.shape[:2]


        # Kamera goruntusunu Godot'a gonder

        video_gonder(goruntu)


        # Goruntu isleme

        kucuk_goruntu = cv2.resize(
            goruntu, (640, 360)
        )

        rgb = cv2.cvtColor(
            kucuk_goruntu,
            cv2.COLOR_BGR2RGB
        )

        mp_goruntu = mp.Image(

            image_format=mp.ImageFormat.SRGB,

            data=rgb

        )

        zaman = time.monotonic_ns() // 1_000_000

        sonuc = el_takip.detect_for_video(
            mp_goruntu,
            zaman
        )


        # ==============================
        # EL KOORDINATLARI
        # ==============================

        veri = {
            "aktif": False
        }

        for el in sonuc.hand_landmarks:

            noktalar = []

            for nokta in el:

                x = int(nokta.x * genislik)
                y = int(nokta.y * yukseklik)

                noktalar.append((x, y))


            # Avuc ici merkezi

            avuc_noktalari = [

                noktalar[5],
                noktalar[9],
                noktalar[13],
                noktalar[17],
                noktalar[6],
                noktalar[10],
                noktalar[14],
                noktalar[18]

            ]

            merkez = np.mean(
                avuc_noktalari,
                axis=0
            ).astype(int)

            merkez = tuple(map(int, merkez))


            # ==============================
            # DINAMIK EL BOYUTU
            # ==============================

            el_genisligi = np.linalg.norm(

                np.array(noktalar[5]) -
                np.array(noktalar[17])

            )

            el_uzunlugu = np.linalg.norm(

                np.array(noktalar[0]) -
                np.array(noktalar[9])

            )

            el_boyutu = (
                el_genisligi + el_uzunlugu
            ) / 2


            # Godot'a gonderilecek veriler

            veri = {

                "aktif": True,

                "x": float(
                    merkez[0] / genislik
                ),

                "y": float(
                    merkez[1] / yukseklik
                ),

                "boyut": float(
                    el_boyutu / yukseklik
                )

            }


            # ==============================
            # DEBUG MODU
            # ==============================

            if debug:

                for a, b in baglantilar:

                    cv2.line(

                        goruntu,

                        noktalar[a],
                        noktalar[b],

                        (0, 255, 0),
                        2

                    )

                for i, nokta in enumerate(noktalar):

                    cv2.circle(

                        goruntu,
                        nokta,
                        5,
                        (0, 255, 255),
                        -1

                    )

                    cv2.putText(

                        goruntu,
                        str(i),
                        nokta,

                        cv2.FONT_HERSHEY_SIMPLEX,

                        0.4,
                        (255, 255, 255),
                        1

                    )


                # Avuc ici merkezi

                cv2.circle(

                    goruntu,
                    merkez,
                    9,
                    (0, 0, 255),
                    -1

                )

                cv2.putText(

                    goruntu,
                    "Avuc ici",
                    merkez,

                    cv2.FONT_HERSHEY_SIMPLEX,

                    0.6,
                    (0, 0, 255),
                    2

                )


        # El verisini Godot'a gonder

        udp.sendto(

            json.dumps(veri).encode("utf-8"),

            godot_adres

        )


        # ==============================
        # FPS
        # ==============================

        simdiki_zaman = time.monotonic()

        fps = 1 / max(

            simdiki_zaman - onceki_zaman,

            0.000001

        )

        onceki_zaman = simdiki_zaman

        cv2.putText(

            goruntu,
            f"FPS: {int(fps)}",
            (20, 35),

            cv2.FONT_HERSHEY_SIMPLEX,

            0.8,
            (0, 255, 0),
            2

        )


        cv2.imshow("Metin2 AR - Debug", goruntu)


        # Klavye kontrolleri

        tus = cv2.waitKey(1) & 0xFF

        if tus == ord("q"):
            break

        if tus == ord("d"):
            debug = not debug


finally:

    if video_socket is not None:
        video_socket.close()

    udp.close()
    el_takip.close()
    kamera.release()

    cv2.destroyAllWindows()
