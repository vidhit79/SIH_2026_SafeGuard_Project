import time
import pywhatkit as kit


def send_safeguard_emergency(emergency_data):
  """Sends SafeGuard AI emergency alert via WhatsApp Web automatically

  without paid SMS gateways.
  """
  try:
    target = emergency_data.get("sms_recipient")
    target_number = (
        target if target and target != "Not available" else "+917757875121"
    )
    message_body = emergency_data.get("sms_message") or "EMERGENCY ALERT"

    print("\n--- SAFEGUARD WHATSAPP BRIDGE ACTIVATED ---")
    print(f"Target: {target_number}")

    # Sends message instantly using WhatsApp Web automation
    # Note: Requires your laptop browser to be logged into WhatsApp Web once.
    kit.sendwhatmsg_instantly(
        phone_no=target_number,
        message=message_body,
        wait_time=15,  # Gives time for browser tab to load
        tab_close=True,
    )

    print("WhatsApp emergency message dispatched successfully!")
    return True

  except Exception as error:
    print(f"WhatsApp Bridge Error: {error}")
    return False