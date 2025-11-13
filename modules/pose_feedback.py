def check_pose(exercise, angles):
    feedback = ""
    color = (0, 255, 0)  # Green default

    if exercise == "curl":
        shoulder, elbow = angles["shoulder_angle"], angles["elbow_angle"]
        if 55 <= shoulder <= 110:
            if elbow > 160:
                feedback = "Lower slowly and fully extend arms."
            elif elbow < 30:
                feedback = "Great! Full curl."
            else:
                feedback = "Controlled motion."
        elif shoulder < 55:
            feedback = "Straighten your back — leaning forward!"
            color = (0, 0, 255)
        elif shoulder > 120:
            feedback = "Avoid leaning backward!"
            color = (0, 0, 255)

    elif exercise == "pushup":
        hip, shoulder = angles["hip_angle"], angles["shoulder_angle"]
        if hip < 145:
            feedback = "Keep your back straight!"
            color = (0, 0, 255)
        elif shoulder < 80:
            feedback = "Go lower for full pushup!"
            color = (0, 255, 255)
        else:
            feedback = "Nice form! Keep core tight."

    elif exercise == "squat":
        hip, knee = angles["hip_angle"], angles["knee_angle"]
        if hip > 170:
            feedback = "Stand tall and tighten your core."
        elif knee > 120:
            feedback = "Go deeper into the squat!"
            color = (0, 255, 255)
        elif knee < 70:
            feedback = "Perfect squat depth!"
        else:
            feedback = "Keep knees aligned with toes."

    return feedback, color
