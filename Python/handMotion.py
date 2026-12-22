import cv2
import mediapipe as mp

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=2, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

tip_ids = [4, 8, 12, 16, 20]
cap = cv2.VideoCapture(0)

while True:
    success, img = cap.read()
    if not success:
        break

    img = cv2.flip(img, 1)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    hands_total = 0

    if results.multi_hand_landmarks:
        for hand_landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
            mp_draw.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            lm_list = []
            for id, lm in enumerate(hand_landmarks.landmark):
                h, w, c = img.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                lm_list.append([id, cx, cy])

            if len(lm_list) != 0:
                jari = []
                label_tangan = handedness.classification[0].label  # "Left" atau "Right"

                # 1. Cek Jempol (geraknya menyamping / sumbu X)
                if label_tangan == "Right":
                    if lm_list[tip_ids[0]][1] < lm_list[tip_ids[0] - 1][1]:
                        jari.append(1)
                    else:
                        jari.append(0)
                else:
                    if lm_list[tip_ids[0]][1] > lm_list[tip_ids[0] - 1][1]:
                        jari.append(1)
                    else:
                        jari.append(0)

                # 2. Cek 4 jari lainnya (geraknya naik-turun / sumbu Y)
                for id in range(1, 5):
                    if lm_list[tip_ids[id]][2] < lm_list[tip_ids[id] - 2][2]:
                        jari.append(1)
                    else:
                        jari.append(0)

                # Pakai += supaya 2 tangan bisa dijumlahkan (0 sampai 10)
                hands_total += jari.count(1)

    # Kotak dan angka disamakan posisinya (di pojok kiri atas)
    cv2.rectangle(img, (20, 20), (170, 170), (0, 255, 0), cv2.FILLED)
    cv2.putText(img, str(hands_total), (55, 135), cv2.FONT_HERSHEY_SIMPLEX, 4, (56, 189, 248), 10)

    cv2.imshow("Hands Motion", img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
