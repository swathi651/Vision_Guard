
import os
import cv2
import tempfile
import pandas as pd
import streamlit as st

from app.auth import (
    init_db,
    register_user,
    authenticate_user,
    get_user_email
)

from app.detector import detect_objects

from app.alerts import (
    log_detection,
    LOG_FILE,
    send_security_email
)


# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Vision Guard",
    page_icon="🛡️",
    layout="wide"
)

# Initialize database
init_db()


# --------------------------------
# SESSION STATE
# --------------------------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""


# --------------------------------
# APPLICATION TITLE
# --------------------------------

st.title("🛡️ Vision Guard")
st.caption("AI-Based Intelligent Security Monitoring System")


# ================================================
# LOGIN AND REGISTRATION
# ================================================

if not st.session_state.logged_in:

    login_tab, register_tab = st.tabs(
        ["Login", "Register"]
    )

    # --------------------------------
    # LOGIN
    # --------------------------------

    with login_tab:

        st.subheader("User Login")

        username = st.text_input(
            "Username",
            key="login_username"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login", use_container_width=True):

            if authenticate_user(username, password):

                st.session_state.logged_in = True
                st.session_state.username = username.strip()

                st.success("Login successful!")

                st.rerun()

            else:
                st.error("Invalid username or password.")

    # --------------------------------
    # REGISTRATION
    # --------------------------------

    with register_tab:

        st.subheader("Create New Account")

        new_username = st.text_input(
            "Username",
            key="register_username"
        )

        new_email = st.text_input(
            "Email Address",
            key="register_email"
        )

        new_password = st.text_input(
            "Password",
            type="password",
            key="register_password"
        )

        if st.button("Register", use_container_width=True):

            success, message = register_user(
                new_username,
                new_email,
                new_password
            )

            if success:
                st.success(message)
                st.info("You can now log in using your username and password.")

            else:
                st.error(message)


# ================================================
# LOGGED-IN USER DASHBOARD
# ================================================

else:

    username = st.session_state.username

    st.sidebar.title("🛡️ Vision Guard")

    st.sidebar.success(f"Welcome, {username}!")

    menu = st.sidebar.selectbox(
        "Navigation",
        [
            "Home",
            "Upload Video",
            "Detection History"
        ]
    )

    if st.sidebar.button("Logout", use_container_width=True):

        st.session_state.logged_in = False
        st.session_state.username = ""

        st.rerun()


    # ============================================
    # HOME PAGE
    # ============================================

    if menu == "Home":

        st.header("Security Dashboard")

        st.write(
            "Welcome to Vision Guard. "
            "Upload CCTV footage to detect people "
            "and potentially prohibited objects."
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("AI Models", "2")
        col2.metric("Detection Classes", "Person, Knife, Handgun")
        col3.metric("Email Alerts", "Enabled")

        st.divider()

        st.subheader("System Features")

        st.markdown("""
        - 👤 Person Detection
        - 🔪 Knife Detection
        - 🔫 Handgun Detection
        - 📹 CCTV Video Analysis
        - 📊 Detection History
        - 📧 Automatic Email Notifications
        """)

        st.info(
            "Select Upload Video from the sidebar "
            "to start security monitoring."
        )


    # ============================================
    # VIDEO ANALYSIS
    # ============================================

    elif menu == "Upload Video":

        st.header("CCTV Video Monitoring")

        uploaded_file = st.file_uploader(
            "Upload CCTV Video",
            type=["mp4", "avi", "mov", "mkv"]
        )

        if uploaded_file is not None:

            st.video(uploaded_file)

            if st.button(
                "Start Detection",
                use_container_width=True
            ):

                temp_path = None

                try:

                    # Save uploaded video temporarily
                    with tempfile.NamedTemporaryFile(
                        delete=False,
                        suffix=".mp4"
                    ) as temp_file:

                        temp_file.write(uploaded_file.getvalue())
                        temp_path = temp_file.name

                    cap = cv2.VideoCapture(temp_path)

                    if not cap.isOpened():

                        st.error("Unable to open the uploaded video.")

                    else:

                        st.subheader("Detection in Progress")

                        frame_placeholder = st.empty()
                        progress_bar = st.progress(0)

                        total_frames = int(
                            cap.get(cv2.CAP_PROP_FRAME_COUNT)
                        )

                        if total_frames <= 0:
                            total_frames = 1

                        person_count = 0
                        knife_count = 0
                        handgun_count = 0

                        detection_records = []

                        detected_types = set()

                        frame_number = 0

                        # Process video frames
                        while True:

                            success, frame = cap.read()

                            if not success:
                                break

                            frame_number += 1

                            annotated_frame, detections = detect_objects(
                                frame,
                                confidence=0.45
                            )

                            # Process detection results
                            for item in detections:

                                label = item["label"].lower()

                                confidence = item["confidence"]

                                if label == "person":

                                    person_count += 1

                                elif label == "knife":

                                    knife_count += 1
                                    detected_types.add("Knife")

                                elif label in ["handgun", "gun"]:

                                    handgun_count += 1
                                    detected_types.add("Handgun")

                                detection_records.append({
                                    "Frame": frame_number,
                                    "Object": label.title(),
                                    "Confidence": round(
                                        confidence, 2
                                    )
                                })

                            # Display annotated frame
                            rgb_frame = cv2.cvtColor(
                                annotated_frame,
                                cv2.COLOR_BGR2RGB
                            )

                            frame_placeholder.image(
                                rgb_frame,
                                channels="RGB",
                                use_container_width=True
                            )

                            progress_bar.progress(
                                min(
                                    frame_number / total_frames,
                                    1.0
                                )
                            )

                        cap.release()

                        progress_bar.progress(1.0)

                        st.success("Video analysis completed!")

                        # --------------------------------
                        # DETECTION SUMMARY
                        # --------------------------------

                        st.subheader("Detection Summary")

                        col1, col2, col3 = st.columns(3)

                        col1.metric(
                            "Person Detections",
                            person_count
                        )

                        col2.metric(
                            "Knife Detections",
                            knife_count
                        )

                        col3.metric(
                            "Handgun Detections",
                            handgun_count
                        )

                        # --------------------------------
                        # DETECTED OBJECT DETAILS
                        # --------------------------------

                        st.subheader("Detected Objects Details")

                        if detection_records:

                            detection_df = pd.DataFrame(
                                detection_records
                            )

                            st.dataframe(
                                detection_df,
                                use_container_width=True
                            )

                        else:

                            st.warning(
                                "No objects were detected."
                            )

                        # --------------------------------
                        # SAVE DETECTION HISTORY
                        # --------------------------------

                        if person_count > 0:

                            log_detection(
                                "Person Detected",
                                f"Person detections: {person_count}"
                            )

                        if knife_count > 0:

                            log_detection(
                                "Knife Detected",
                                f"Knife detections: {knife_count}"
                            )

                        if handgun_count > 0:

                            log_detection(
                                "Handgun Detected",
                                f"Handgun detections: {handgun_count}"
                            )

                        # --------------------------------
                        # SEND EMAIL ALERTS
                        # --------------------------------

                        st.divider()

                        st.subheader("Email Security Alerts")

                        if detected_types:

                            user_email = get_user_email(username)

                            if user_email:

                                for object_name in sorted(detected_types):

                                    success, message = send_security_email(
                                        user_email,
                                        object_name
                                    )

                                    if success:

                                        st.success(
                                            f"{object_name} alert email sent."
                                        )

                                    else:

                                        st.error(message)

                            else:

                                st.warning(
                                    "Your registered email address "
                                    "was not found."
                                )

                        else:

                            st.info(
                                "No prohibited objects detected. "
                                "No security email was sent."
                            )

                except Exception as error:

                    st.error(
                        f"Video processing error: {error}"
                    )

                finally:

                    if temp_path and os.path.exists(temp_path):

                        os.remove(temp_path)


    # ============================================
    # DETECTION HISTORY
    # ============================================

    elif menu == "Detection History":

        st.header("Detection History")

        if os.path.exists(LOG_FILE):

            try:

                history_df = pd.read_csv(LOG_FILE)

                if not history_df.empty:

                    st.dataframe(
                        history_df,
                        use_container_width=True
                    )

                    st.download_button(
                        "Download Detection History",
                        data=history_df.to_csv(
                            index=False
                        ),
                        file_name="vision_guard_history.csv",
                        mime="text/csv"
                    )

                else:

                    st.info("No detection history available.")

            except Exception as error:

                st.error(
                    f"Unable to read detection history: {error}"
                )

        else:

            st.info("No detection history available yet.")
