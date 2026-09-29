import cv2
import numpy as np

# 1. Initialize Webcam & Guard Connection
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Error: Could not open camera device.")
    exit()

width, height = 640, 480
cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

center_x, center_y = width / 2.0, height / 2.0

# Tracking parameters
feature_params = dict(maxCorners=200, qualityLevel=0.3, minDistance=10, blockSize=7)
lk_params = dict(winSize=(21, 21), maxLevel=3,
                criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 30, 0.01))

# Camera State on 2D Top-Down Map
pos_x = 300.0  # Start at map center X
pos_y = 300.0  # Start at map center Y
heading_angle = 0.0  # Radians (0 = pointing Straight Up)

# Map Canvas (600x600)
traj_canvas = np.zeros((600, 600, 3), dtype=np.uint8)

# Read initial frame safely
ret, prev_frame = cap.read()
if not ret or prev_frame is None:
    print("Error: Failed to capture initial frame.")
    cap.release()
    exit()

prev_gray = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)
prev_pts = cv2.goodFeaturesToTrack(prev_gray, mask=None, **feature_params)

while cap.isOpened():
    ret, curr_frame = cap.read()
    if not ret or curr_frame is None:
        break

    curr_gray = cv2.cvtColor(curr_frame, cv2.COLOR_BGR2GRAY)

    # Re-sample features if tracking points drop
    if prev_pts is None or len(prev_pts) < 50:
        prev_pts = cv2.goodFeaturesToTrack(prev_gray, mask=None, **feature_params)

    if prev_pts is not None and len(prev_pts) > 0:
        curr_pts, status, _ = cv2.calcOpticalFlowPyrLK(prev_gray, curr_gray, prev_pts, None, **lk_params)

        if curr_pts is not None and status is not None:
            # Mask status safely into 1D boolean array
            status_mask = status.ravel() == 1
            good_prev = prev_pts[status_mask].reshape(-1, 2)
            good_curr = curr_pts[status_mask].reshape(-1, 2)

            if len(good_prev) > 10:
                # 1. CALCULATE ROTATION (Yaw / Turning Angle)
                dx = good_curr[:, 0] - good_prev[:, 0]
                mean_dx = np.mean(dx)
                
                # Small horizontal shift updates heading angle
                if abs(mean_dx) > 0.5:
                    heading_angle -= mean_dx * 0.005  # Turning Sensitivity

                # 2. CALCULATE FORWARD / BACKWARD EXPANSION (Distance)
                r_prev = np.sqrt((good_prev[:, 0] - center_x)**2 + (good_prev[:, 1] - center_y)**2)
                r_curr = np.sqrt((good_curr[:, 0] - center_x)**2 + (good_curr[:, 1] - center_y)**2)

                # Filter out points too close to image center
                valid_mask = r_prev > 20
                if np.sum(valid_mask) > 5:
                    expansion_ratio = np.mean(r_curr[valid_mask] / r_prev[valid_mask])

                    step_distance = 0.0
                    if expansion_ratio > 1.015:    # Features expanding = FORWARD
                        step_distance = (expansion_ratio - 1.0) * 120.0
                    elif expansion_ratio < 0.985:  # Features shrinking = BACKWARD
                        step_distance = (expansion_ratio - 1.0) * 120.0

                    # 3. UPDATE POSITION ON 2D MAP USING HEADING ANGLE
                    pos_x += step_distance * np.sin(heading_angle)
                    pos_y -= step_distance * np.cos(heading_angle)

            # Draw tracked points on webcam feed
            for pt in good_curr:
                x, y = pt.ravel()
                cv2.circle(curr_frame, (int(x), int(y)), 3, (0, 255, 0), -1)

            prev_pts = good_curr.reshape(-1, 1, 2)

    prev_gray = curr_gray.copy()

    # 4. Clamp drawing bounds to prevent map boundary crashes
    draw_x = int(np.clip(pos_x, 5, 594))
    draw_y = int(np.clip(pos_y, 5, 594))
    
    # Plot red position dot
    cv2.circle(traj_canvas, (draw_x, draw_y), 3, (0, 0, 255), -1)
    
    # Draw Direction Arrow (Line showing camera heading)
    dir_x = int(draw_x + 15 * np.sin(heading_angle))
    dir_y = int(draw_y - 15 * np.cos(heading_angle))
    
    # Refresh map canvas frame overlay
    display_map = traj_canvas.copy()
    cv2.line(display_map, (draw_x, draw_y), (dir_x, dir_y), (0, 255, 255), 2) # Yellow Heading Arrow
    cv2.circle(display_map, (draw_x, draw_y), 5, (0, 0, 255), -1)

    # Status text
    cv2.putText(curr_frame, f"Map Pos: ({draw_x}, {draw_y}) | Angle: {np.degrees(heading_angle):.1f} deg", 
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)

    # Display Windows
    cv2.imshow("Webcam - Feature Tracking", curr_frame)
    cv2.imshow("2D Map - Pos & Heading (No GPS)", display_map)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()