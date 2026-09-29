import os
import subprocess
import time  # 1. Add this import at the very top

def get_active_adb_device():
    result = subprocess.run(['adb', 'devices'], capture_output=True, text=True)
    lines = result.stdout.strip().split('\n')[1:]
    for line in lines:
        if '\tdevice' in line:
            return line.split('\t')[0]
    return None

def send_free_sms_wireless(phone_number, message):
    device_target = get_active_adb_device()
    
    if not device_target:
        print("Error: No active ADB device found!")
        return False
        
    print("Opening SMS app...")
    cmd = f'adb -s {device_target} shell am start -a android.intent.action.SENDTO -d sms:{phone_number} --es sms_body "{message}" --ez exit_on_sent true'
    os.system(cmd)
    
    # 2. Add a pause to let the phone screen load the app
    time.sleep(2)
    
    print("Attempting to press send...")
    # 3. Modify these based on your specific SMS app
    # Try 61 (Tab) instead of 22 (Right) if you are using Google Messages
    os.system(f'adb -s {device_target} shell input keyevent 45') 
    os.system(f'adb -s {device_target} shell input keyevent 80') 
    
    print("Command dispatched!")
    return True

send_free_sms_wireless("+917757875121", "AI Alert: Emergency detected at home!")