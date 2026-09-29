import pyttsx3
import speech_recognition as sr
import time


# ============================================================
# SAFEGUARD AI
# VOICE VERIFICATION MODULE
#
# Rider response window: 2 SECONDS
# Questions: 3
# ============================================================


class SafeGuardVoice:

    def __init__(self):

        # ====================================================
        # SPEECH RECOGNITION
        # ====================================================

        self.recognizer = sr.Recognizer()

        self.recognizer.energy_threshold = 200

        self.recognizer.dynamic_energy_threshold = True

        # Faster response detection
        self.recognizer.pause_threshold = 0.4

        self.recognizer.phrase_threshold = 0.1

        self.recognizer.non_speaking_duration = 0.3


        # ====================================================
        # MICROPHONE
        # ====================================================

        self.microphone = sr.Microphone()


        print()
        print("=" * 60)
        print("       SAFEGUARD AI - VOICE SYSTEM")
        print("=" * 60)

        print()
        print("🎤 Calibrating microphone...")
        print("Please remain silent for 2 seconds.")


        with self.microphone as source:

            self.recognizer.adjust_for_ambient_noise(
                source,
                duration=2
            )


        print("✓ Microphone ready.")


    # ========================================================
    # SPEAKER
    # ========================================================

    def speak(self, message):

        print()
        print("🔊 SAFEGUARD:")
        print(message)


        try:

            engine = pyttsx3.init()


            engine.setProperty(
                "rate",
                145
            )


            engine.setProperty(
                "volume",
                1.0
            )


            engine.say(message)

            engine.runAndWait()

            engine.stop()


            # Small pause before microphone opens
            time.sleep(0.3)


        except Exception as error:

            print()
            print("❌ Speaker error:")
            print(error)


    # ========================================================
    # MICROPHONE LISTENING
    # ========================================================

    def listen(self):

        print()
        print("🎤 LISTENING...")
        print("⏱ Rider has 2 seconds to respond.")


        try:

            # Small delay so speaker completely finishes
            time.sleep(0.2)


            with self.microphone as source:

                # =================================================
                # IMPORTANT
                #
                # timeout = maximum time waiting for speech
                #
                # phrase_time_limit = maximum speech duration
                #
                # BOTH ARE 2 SECONDS.
                # =================================================

                audio = self.recognizer.listen(
                    source,
                    timeout=2,
                    phrase_time_limit=2
                )


            print("✓ Audio captured.")

            print("🧠 Converting speech to text...")


            text = self.recognizer.recognize_google(
                audio,
                language="en-IN"
            )


            text = text.lower().strip()


            print()
            print("👤 RIDER SAID:")
            print(text)


            return text


        # ====================================================
        # NO SPEECH WITHIN 2 SECONDS
        # ====================================================

        except sr.WaitTimeoutError:

            print()
            print("⏱ 2 seconds expired.")
            print("⚠ No response detected.")

            return ""


        # ====================================================
        # SPEECH CAPTURED BUT NOT UNDERSTOOD
        # ====================================================

        except sr.UnknownValueError:

            print()
            print("⚠ Speech was captured")
            print("⚠ but could not be understood.")

            return ""


        # ====================================================
        # INTERNET / GOOGLE RECOGNITION ERROR
        # ====================================================

        except sr.RequestError as error:

            print()
            print("❌ Speech recognition service error:")
            print(error)

            return ""


        # ====================================================
        # OTHER MICROPHONE ERROR
        # ====================================================

        except Exception as error:

            print()
            print("❌ Microphone error:")
            print(error)

            return ""


    # ========================================================
    # CHECK RIDER RESPONSE
    # ========================================================

    def is_ok_response(self, text):

        positive_words = [

            "yes",
            "yeah",
            "yep",
            "yup",

            "okay",
            "ok",

            "fine",
            "good",

            "safe",

            "i am okay",
            "i'm okay",

            "i am fine",
            "i'm fine",

            "i am good",
            "i'm good",

            "yes i am okay",
            "yes i'm okay",

            "yes i am fine",
            "yes i'm fine",

            "no problem"

        ]


        text = text.lower().strip()


        for word in positive_words:

            if word in text:

                return True


        return False


    # ========================================================
    # EMERGENCY VERIFICATION
    # ========================================================

    def verify_rider(self):


        questions = [

            "Are you okay? Can you hear me?",

            "Can you respond to me? Please say yes if you are okay.",

            "Do you need emergency assistance?"

        ]


        # ====================================================
        # THREE QUESTIONS
        # ====================================================

        for number, question in enumerate(
            questions,
            start=1
        ):


            print()
            print("=" * 55)

            print(
                f"VOICE QUESTION {number}/3"
            )

            print(
                "RESPONSE WINDOW: 2 SECONDS"
            )

            print("=" * 55)


            # ------------------------------------------------
            # SPEAK QUESTION
            # ------------------------------------------------

            self.speak(
                question
            )


            # ------------------------------------------------
            # LISTEN
            # ------------------------------------------------

            response = self.listen()


            # =================================================
            # VALID RESPONSE
            # =================================================

            if response:


                if self.is_ok_response(
                    response
                ):


                    print()
                    print("=" * 55)
                    print("🟢 RIDER CONFIRMED SAFE")
                    print("=" * 55)


                    self.speak(
                        "Thank you. Emergency assistance has been cancelled."
                    )


                    return "SAFE"


                else:

                    print()
                    print(
                        "⚠ Response received, "
                        "but it was not recognized "
                        "as a safe response."
                    )


            # =================================================
            # NO RESPONSE
            # =================================================

            else:

                print()
                print(
                    "⚠ No understandable response."
                )


            # =================================================
            # NEXT QUESTION
            # =================================================

            if number < 3:

                print()
                print(
                    "Moving to next emergency question..."
                )

                time.sleep(0.5)


        # ====================================================
        # ALL QUESTIONS FAILED
        # ====================================================

        print()
        print("=" * 60)
        print("🚨 NO SATISFACTORY RESPONSE")
        print("🚨 EMERGENCY CONFIRMED")
        print("=" * 60)


        self.speak(
            "No satisfactory response received. "
            "Emergency assistance will now be requested."
        )


        return "EMERGENCY"


# ============================================================
# DIRECT TEST
# ============================================================

if __name__ == "__main__":

    print()
    print("=" * 60)
    print("     SAFEGUARD AI - VOICE MODULE TEST")
    print("=" * 60)


    try:

        voice = SafeGuardVoice()


        result = voice.verify_rider()


        print()
        print("=" * 60)
        print("FINAL RESULT:", result)
        print("=" * 60)


    except Exception as error:

        print()
        print("❌ VOICE SYSTEM FAILED")
        print(error)