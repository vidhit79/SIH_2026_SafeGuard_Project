from impact_analysis import ImpactAnalyzer


# ============================================================
# SAFEGUARD AI
# IMPACT ANALYSIS TEST
# ============================================================


print("=" * 65)
print("        SAFEGUARD AI - IMPACT ANALYSIS")
print("=" * 65)


# Create analyzer
analyzer = ImpactAnalyzer()


# ============================================================
# SIMULATED SENSOR DATA
# ============================================================

print()
print("SIMULATED SENSOR DATA")
print("-" * 65)

ax = 8.7
ay = 4.1
az = 6.2

angular_velocity = 286

impact_duration = 84

posture = "LYING"

movement = "NO MOVEMENT"

voice_response = "NO RESPONSE"


print(f"Acceleration X      : {ax} g")
print(f"Acceleration Y      : {ay} g")
print(f"Acceleration Z      : {az} g")

print(f"Angular velocity    : {angular_velocity} °/s")

print(f"Impact duration     : {impact_duration} ms")

print(f"Posture             : {posture}")

print(f"Movement            : {movement}")

print(f"Voice response      : {voice_response}")


# ============================================================
# ANALYSIS
# ============================================================

result = analyzer.analyze(

    ax=ax,
    ay=ay,
    az=az,

    angular_velocity=angular_velocity,

    impact_duration_ms=impact_duration,

    posture=posture,

    movement=movement,

    voice_response=voice_response
)


# ============================================================
# DISPLAY RESULTS
# ============================================================

print()
print("=" * 65)
print("              IMPACT ANALYSIS RESULT")
print("=" * 65)


print()
print(
    f"Peak acceleration : "
    f"{result['peak_acceleration_g']} g"
)


print(
    f"Estimated force   : "
    f"{result['estimated_force_kn']} kN"
)


print(
    f"Impact level      : "
    f"{result['impact_level']}"
)


print(
    f"Angular velocity  : "
    f"{result['angular_velocity']} °/s"
)


print(
    f"Angular level     : "
    f"{result['angular_level']}"
)


print(
    f"Impact duration   : "
    f"{result['impact_duration_ms']} ms"
)


print()
print("=" * 65)
print("             INCIDENT ASSESSMENT")
print("=" * 65)


severity = result["severity"]


print()
print(
    f"Incident Severity : "
    f"{severity['severity']}%"
)


print(
    f"Severity Level    : "
    f"{severity['classification']}"
)


print()
print("SEVERITY COMPONENTS")
print("-" * 65)


print(
    f"Impact component  : "
    f"{severity['impact_score']}/40"
)


print(
    f"Angular component : "
    f"{severity['angular_score']}/20"
)


print(
    f"Duration          : "
    f"{severity['duration_score']}/10"
)


print(
    f"Posture           : "
    f"{severity['posture_score']}/15"
)


print(
    f"Movement          : "
    f"{severity['movement_score']}/10"
)


print(
    f"Voice             : "
    f"{severity['voice_score']}/5"
)


print()
print("=" * 65)
print("Analysis completed.")
print("=" * 65)