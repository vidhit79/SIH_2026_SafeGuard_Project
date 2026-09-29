from communication.sms_sender import send_emergency_sms


result = send_emergency_sms(

    evidence_url="https://example.com",

    latitude=17.685810,

    longitude=75.913919,

    hospital_name="Sai Hospital",

    hospital_distance=0.30,

    severity_level="CRITICAL"

)


print()
print("=" * 60)


if result["success"]:

    print("SMS TEST SUCCESS")

else:

    print("SMS TEST FAILED")

    print(
        result.get("error")
    )


print("=" * 60)