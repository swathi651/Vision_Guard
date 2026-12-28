
from ultralytics import YOLO

# Load both trained models
person_model = YOLO("models/yolov8n.pt")
weapon_model = YOLO("models/weapon.pt")


def detect_objects(frame, confidence=0.45):

    detections = []

    # 1. Detect people
    person_results = person_model.predict(
        frame,
        conf=confidence,
        verbose=False
    )

    for result in person_results:
        for box in result.boxes:
            class_id = int(box.cls[0])

            if class_id == 0:
                score = float(box.conf[0])
                x1, y1, x2, y2 = map(
                    int, box.xyxy[0].tolist()
                )

                detections.append({
                    "label": "person",
                    "confidence": score,
                    "box": (x1, y1, x2, y2)
                })

                import cv2
                cv2.rectangle(
                    frame, (x1, y1), (x2, y2),
                    (0, 255, 0), 2
                )
                cv2.putText(
                    frame, f"Person {score:.2f}",
                    (x1, max(20, y1 - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6, (0, 255, 0), 2
                )

    # 2. Detect prohibited objects
    weapon_results = weapon_model.predict(
        frame,
        conf=confidence,
        verbose=False
    )

    for result in weapon_results:
        for box in result.boxes:
            class_id = int(box.cls[0])
            label = weapon_model.names[class_id]
            score = float(box.conf[0])

            x1, y1, x2, y2 = map(
                int, box.xyxy[0].tolist()
            )

            detections.append({
                "label": label.lower(),
                "confidence": score,
                "box": (x1, y1, x2, y2)
            })

            import cv2
            cv2.rectangle(
                frame, (x1, y1), (x2, y2),
                (0, 0, 255), 2
            )
            cv2.putText(
                frame, f"{label} {score:.2f}",
                (x1, max(20, y1 - 10)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (0, 0, 255), 2
            )

    return frame, detections
