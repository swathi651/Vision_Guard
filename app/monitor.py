
import cv2
import time
import streamlit as st

from app.detector import detect_objects
from app.alerts import log_detection


def process_video(video_path):

    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        st.error("Unable to open video.")
        return

    display = st.empty()
    progress = st.progress(0)

    total_frames = int(
        cap.get(cv2.CAP_PROP_FRAME_COUNT)
    )

    frame_count = 0
    previous_alert = 0

    try:

        while cap.isOpened():

            success, frame = cap.read()

            if not success:
                break

            frame_count += 1

            # Detect people
            annotated_frame, detections = detect_objects(
                frame,
                confidence=0.45
            )

            if detections:

                current_time = time.time()

                # Save an event once every 10 seconds
                if current_time - previous_alert >= 10:

                    log_detection(
                        "Person Detected",
                        f"{len(detections)} person(s) found"
                    )

                    previous_alert = current_time

            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(
                annotated_frame,
                cv2.COLOR_BGR2RGB
            )

            display.image(
                rgb_frame,
                channels="RGB",
                use_container_width=True
            )

            if total_frames > 0:
                progress.progress(
                    min(frame_count / total_frames, 1.0)
                )

    finally:
        cap.release()

    progress.progress(1.0)

    st.success("Video analysis completed!")
    st.write("Frames processed:", frame_count)
