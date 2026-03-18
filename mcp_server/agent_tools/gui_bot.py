import pyautogui
import time
import sys
import os

# Ensure we have a display
if "DISPLAY" not in os.environ:
    os.environ["DISPLAY"] = ":0"

def talk_to_agent(workflow="/universal-analysis"):
    """
    Automates the GUI to trigger a workflow in the AI chat interface.
    Assumes the chat interface is reachable via specific shortcuts and focus.
    """
    print(f"Triggering workflow: {workflow}")
    
    # 1. Switch to the window/workspace (Super+2)
    # On many systems, Win+2 focuses the 2nd app on the dock or workspace 2
    pyautogui.hotkey('winleft', '2')
    time.sleep(2) # Wait for UI transition
    
    # 2. Focus the chat input
    # This is tricky without knowing the exact app. 
    # Usually, if it was already open, it might be focused.
    # We can try hitting 'Escape' to clear any menus, then '/' to focus.
    pyautogui.press('esc')
    time.sleep(0.5)
    
    # 3. Type the workflow command
    pyautogui.write(workflow, interval=0.1)
    time.sleep(0.5)
    pyautogui.press('enter')
    
    print("Workflow command sent.")

if __name__ == "__main__":
    # Check if we should run now or just calibrate
    wf = sys.argv[1] if len(sys.argv) > 1 else "/universal-analysis"
    talk_to_agent(wf)
