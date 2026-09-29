# ====================================================
# LOW MOVEMENT / NO MOVEMENT TIMER
# ====================================================

if movement_status in ["LOW MOVEMENT", "NO MOVEMENT"]:

    if low_movement_start is None:
        low_movement_start = time.time()

    low_movement_duration = (
        time.time() - low_movement_start
    )

else:

    # Person is moving normally
    low_movement_start = None
    low_movement_duration = 0


# ====================================================
# SUSPICION DECISION
# ====================================================

if low_movement_duration >= LOW_MOVEMENT_CONFIRMATION_TIME:

    state = "POSSIBLE ACCIDENT"

else:

    state = "MONITORING"