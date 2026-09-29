import math


# ============================================================
# SAFEGUARD AI
# PHASE 8C - IMPACT ANALYSIS ENGINE
# ============================================================


class ImpactAnalyzer:

    def __init__(self):

        # Assumed vehicle mass for prototype simulation
        self.vehicle_mass_kg = 120.0


    # ========================================================
    # RESULTANT ACCELERATION
    # ========================================================

    def resultant_acceleration(
        self,
        ax,
        ay,
        az
    ):

        return math.sqrt(
            ax ** 2 +
            ay ** 2 +
            az ** 2
        )


    # ========================================================
    # FORCE ESTIMATION
    # ========================================================

    def estimate_force(
        self,
        acceleration_g
    ):

        # Convert g to m/s²
        acceleration_ms2 = (
            acceleration_g * 9.81
        )

        force = (
            self.vehicle_mass_kg
            *
            acceleration_ms2
        )

        return force


    # ========================================================
    # IMPACT LEVEL
    # ========================================================

    def impact_level(
        self,
        acceleration_g
    ):

        if acceleration_g < 3:

            return "LOW"

        elif acceleration_g < 6:

            return "MODERATE"

        elif acceleration_g < 10:

            return "HIGH"

        else:

            return "SEVERE"


    # ========================================================
    # ANGULAR DISTURBANCE
    # ========================================================

    def angular_level(
        self,
        angular_velocity
    ):

        if angular_velocity < 80:

            return "LOW"

        elif angular_velocity < 160:

            return "MODERATE"

        elif angular_velocity < 250:

            return "HIGH"

        else:

            return "SEVERE"


    # ========================================================
    # INCIDENT SEVERITY
    # ========================================================

    def calculate_severity(
        self,
        peak_acceleration_g,
        angular_velocity,
        impact_duration_ms,
        posture,
        movement,
        voice_response
    ):

        # ----------------------------------------------------
        # Impact component — maximum 40 points
        # ----------------------------------------------------

        impact_score = min(
            peak_acceleration_g / 15.0 * 40.0,
            40.0
        )


        # ----------------------------------------------------
        # Angular component — maximum 20 points
        # ----------------------------------------------------

        angular_score = min(
            angular_velocity / 300.0 * 20.0,
            20.0
        )


        # ----------------------------------------------------
        # Duration component — maximum 10 points
        # ----------------------------------------------------

        if impact_duration_ms >= 100:

            duration_score = 10

        elif impact_duration_ms >= 50:

            duration_score = 7

        elif impact_duration_ms >= 25:

            duration_score = 4

        else:

            duration_score = 2


        # ----------------------------------------------------
        # Posture component — maximum 15 points
        # ----------------------------------------------------

        if posture == "LYING":

            posture_score = 15

        elif posture == "SITTING":

            posture_score = 8

        elif posture == "STANDING":

            posture_score = 2

        else:

            posture_score = 5


        # ----------------------------------------------------
        # Movement component — maximum 10 points
        # ----------------------------------------------------

        if movement == "NO MOVEMENT":

            movement_score = 10

        elif movement == "LOW MOVEMENT":

            movement_score = 6

        else:

            movement_score = 0


        # ----------------------------------------------------
        # Voice component — maximum 5 points
        # ----------------------------------------------------

        if voice_response == "NO RESPONSE":

            voice_score = 5

        elif voice_response == "EMERGENCY":

            voice_score = 5

        else:

            voice_score = 0


        # ----------------------------------------------------
        # Final score
        # ----------------------------------------------------

        total = (
            impact_score
            +
            angular_score
            +
            duration_score
            +
            posture_score
            +
            movement_score
            +
            voice_score
        )


        severity = round(
            min(total, 100),
            1
        )


        # ----------------------------------------------------
        # Classification
        # ----------------------------------------------------

        if severity < 25:

            classification = "LOW"

        elif severity < 50:

            classification = "MODERATE"

        elif severity < 75:

            classification = "HIGH"

        else:

            classification = "CRITICAL"


        return {
            "severity": severity,
            "classification": classification,
            "impact_score": round(
                impact_score,
                1
            ),
            "angular_score": round(
                angular_score,
                1
            ),
            "duration_score": duration_score,
            "posture_score": posture_score,
            "movement_score": movement_score,
            "voice_score": voice_score
        }


    # ========================================================
    # COMPLETE ANALYSIS
    # ========================================================

    def analyze(
        self,
        ax,
        ay,
        az,
        angular_velocity,
        impact_duration_ms,
        posture,
        movement,
        voice_response
    ):

        # Calculate resultant acceleration
        peak_acceleration = (
            self.resultant_acceleration(
                ax,
                ay,
                az
            )
        )


        # Estimate force
        force = self.estimate_force(
            peak_acceleration
        )


        # Impact classification
        impact = self.impact_level(
            peak_acceleration
        )


        # Angular classification
        angular = self.angular_level(
            angular_velocity
        )


        # Severity
        severity = self.calculate_severity(
            peak_acceleration,
            angular_velocity,
            impact_duration_ms,
            posture,
            movement,
            voice_response
        )


        return {

            "ax": ax,
            "ay": ay,
            "az": az,

            "peak_acceleration_g":
                round(
                    peak_acceleration,
                    2
                ),

            "estimated_force_n":
                round(
                    force,
                    0
                ),

            "estimated_force_kn":
                round(
                    force / 1000,
                    2
                ),

            "impact_level":
                impact,

            "angular_velocity":
                angular_velocity,

            "angular_level":
                angular,

            "impact_duration_ms":
                impact_duration_ms,

            "severity":
                severity

        }