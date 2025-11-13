import cv2
import mediapipe as mp
import numpy as np
from .angle_utils import calculate_angle, AngleSmoother
from .pose_feedback import check_pose

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

def ai_gym_trainer(exercise="curl"):
    print(f"🎯 Starting AI Gym Trainer — Exercise: {exercise.capitalize()}")
    cap = cv2.VideoCapture(0)
    counter, stage = 0, None

    # Angle smoothers
    smoothers = {k: AngleSmoother() for k in ["shoulder", "elbow", "hip", "knee"]}

    with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                print("⚠️ Webcam not detected.")
                break

            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = pose.process(image)
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

            feedback_text, color = "", (0, 255, 0)

            try:
                lm = results.pose_landmarks.landmark
                shoulder = [lm[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x, lm[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]
                elbow = [lm[mp_pose.PoseLandmark.LEFT_ELBOW.value].x, lm[mp_pose.PoseLandmark.LEFT_ELBOW.value].y]
                wrist = [lm[mp_pose.PoseLandmark.LEFT_WRIST.value].x, lm[mp_pose.PoseLandmark.LEFT_WRIST.value].y]
                hip = [lm[mp_pose.PoseLandmark.LEFT_HIP.value].x, lm[mp_pose.PoseLandmark.LEFT_HIP.value].y]
                knee = [lm[mp_pose.PoseLandmark.LEFT_KNEE.value].x, lm[mp_pose.PoseLandmark.LEFT_KNEE.value].y]
                ankle = [lm[mp_pose.PoseLandmark.LEFT_ANKLE.value].x, lm[mp_pose.PoseLandmark.LEFT_ANKLE.value].y]

                # Calculate angles
                shoulder_angle = smoothers["shoulder"].smooth(calculate_angle(hip, shoulder, elbow))
                elbow_angle = smoothers["elbow"].smooth(calculate_angle(shoulder, elbow, wrist))
                hip_angle = smoothers["hip"].smooth(calculate_angle(shoulder, hip, knee))
                knee_angle = smoothers["knee"].smooth(calculate_angle(hip, knee, ankle))

                angles = {
                    "shoulder_angle": shoulder_angle,
                    "elbow_angle": elbow_angle,
                    "hip_angle": hip_angle,
                    "knee_angle": knee_angle
                }

                # Rep counting
                angle = elbow_angle if exercise == "curl" else hip_angle if exercise == "pushup" else knee_angle
                if exercise == "curl" and angle > 160:
                    stage = "down"
                if exercise == "curl" and angle < 30 and stage == "down":
                    stage, counter = "up", counter + 1

                if exercise == "pushup" and angle > 160:
                    stage = "up"
                if exercise == "pushup" and angle < 90 and stage == "up":
                    stage, counter = "down", counter + 1

                if exercise == "squat" and angle > 160:
                    stage = "up"
                if exercise == "squat" and angle < 90 and stage == "up":
                    stage, counter = "down", counter + 1

                # Feedback
                feedback_text, color = check_pose(exercise, angles)

                # Display information
                cv2.rectangle(image, (0, 0), (300, 120), (245, 117, 16), -1)
                cv2.putText(image, f"REPS: {counter}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
                cv2.putText(image, f"STAGE: {stage if stage else '-'}", (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
                cv2.putText(image, feedback_text, (10, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            except Exception:
                pass

            mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)
            cv2.imshow('AI Gym Trainer', image)
            if cv2.waitKey(10) & 0xFF == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()
    print(f"💪 Workout Complete! Total {exercise.capitalize()} reps: {counter}")
