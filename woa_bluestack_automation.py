import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
import uiautomator2 as u2
import time
from datetime import datetime
from PIL import Image, ImageFilter, ImageOps
import pytesseract
import cv2
import numpy as np

class AutomationGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("World Of Airport Automation")
        self.root.geometry("1024x768")
        
        self.is_running = False
        self.is_paused = False
        self.automation_thread = None
        self.d = None
        self.real_width = 1920
        self.real_height = 1080
        
        self.setup_ui()
        
    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        config_frame = ttk.LabelFrame(main_frame, text="Configuration", padding="5")
        config_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Connection settings
        ttk.Label(config_frame, text="Connection:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.connection_var = tk.StringVar(value="127.0.0.1:5555")
        connection_entry = ttk.Entry(config_frame, textvariable=self.connection_var, width=20)
        connection_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 20))
        
        # Screen resolution
        ttk.Label(config_frame, text="Width:").grid(row=0, column=2, sticky=tk.W, padx=(0, 5))
        self.width_var = tk.StringVar(value="1920")
        width_entry = ttk.Entry(config_frame, textvariable=self.width_var, width=8)
        width_entry.grid(row=0, column=3, sticky=(tk.W, tk.E), padx=(0, 10))
        
        ttk.Label(config_frame, text="Height:").grid(row=0, column=4, sticky=tk.W, padx=(0, 5))
        self.height_var = tk.StringVar(value="1080")
        height_entry = ttk.Entry(config_frame, textvariable=self.height_var, width=8)
        height_entry.grid(row=0, column=5, sticky=(tk.W, tk.E))
        
        # Configure grid weights
        config_frame.columnconfigure(1, weight=1)
        
        # Control buttons frame
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Merged buttons
        self.start_stop_button = ttk.Button(control_frame, text="Start", command=self.toggle_automation)
        self.start_stop_button.grid(row=0, column=0, padx=(0, 5))
        
        self.pause_continue_button = ttk.Button(control_frame, text="Pause", command=self.toggle_pause, state="disabled")
        self.pause_continue_button.grid(row=0, column=1, padx=(0, 5))
        
        # Status label
        self.status_var = tk.StringVar(value="Ready")
        status_label = ttk.Label(control_frame, textvariable=self.status_var, foreground="green")
        status_label.grid(row=0, column=2, padx=(20, 0))
        
        # Log frame
        log_frame = ttk.LabelFrame(main_frame, text="Log", padding="5")
        log_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # Log text area
        self.log_text = scrolledtext.ScrolledText(log_frame, width=80, height=20, wrap=tk.WORD)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Clear log button
        clear_button = ttk.Button(log_frame, text="Clear Log", command=self.clear_log)
        clear_button.grid(row=1, column=0, sticky=tk.W, pady=(5, 0))
        
        # Configure grid weights for resizing
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
    def log(self, msg):
        """Add message to log with timestamp"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_msg = f"[{timestamp}] {msg}\n"
        
        # Update UI in main thread
        self.root.after(0, self._update_log, log_msg)
        
    def _update_log(self, msg):
        """Update log in main thread"""
        self.log_text.insert(tk.END, msg)
        self.log_text.see(tk.END)
        
    def clear_log(self):
        """Clear the log text area"""
        self.log_text.delete(1.0, tk.END)
        
    def toggle_automation(self):
        """Toggle between start and stop automation"""
        if not self.is_running:
            self.start_automation()
        else:
            self.stop_automation()
            
    def toggle_pause(self):
        """Toggle between pause and continue automation"""
        if not self.is_paused:
            self.pause_automation()
        else:
            self.continue_automation()
        
    def start_automation(self):
        """Start the automation"""
        try:
            # Update resolution settings
            self.real_width = int(self.width_var.get())
            self.real_height = int(self.height_var.get())
            
            # Connect to device
            connection = self.connection_var.get()
            self.d = u2.connect(connection)
            
            self.log(f"Connected to {connection}")
            self.log(f"Resolution set to {self.real_width}x{self.real_height}")
            
            # Update button states
            self.start_stop_button.config(text="Stop")
            self.pause_continue_button.config(state="normal")
            self.status_var.set("Running")
            
            # Start automation in separate thread
            self.is_running = True
            self.is_paused = False
            self.automation_thread = threading.Thread(target=self.automation_loop, daemon=True)
            self.automation_thread.start()
            
        except Exception as e:
            self.log(f"Error starting automation: {str(e)}")
            self.status_var.set("Error")
            
    def pause_automation(self):
        """Pause the automation"""
        self.is_paused = True
        self.pause_continue_button.config(text="Continue")
        self.status_var.set("Paused")
        self.log("Automation paused")
        
    def continue_automation(self):
        """Continue the automation"""
        self.is_paused = False
        self.pause_continue_button.config(text="Pause")
        self.status_var.set("Running")
        self.log("Automation continued")
        
    def stop_automation(self):
        """Stop the automation"""
        self.is_running = False
        self.is_paused = False
        
        # Update button states
        self.start_stop_button.config(text="Start")
        self.pause_continue_button.config(text="Pause", state="disabled")
        self.status_var.set("Stopped")
        self.log("Automation stopped")
        
    def get_text_from_screenshot(self, region):
        """Extract text from screenshot region"""
        img = self.d.screenshot(format='pillow')
        cropped = img.crop(region)
        cropped = cropped.convert("L")
        cropped = ImageOps.autocontrast(cropped)
        cropped = ImageOps.invert(cropped)
        w, h = cropped.size
        cropped = cropped.resize((w * 3, h * 3))
        cropped = cropped.filter(ImageFilter.SHARPEN)
        # cropped.save("debug_cropped.png")
        text = pytesseract.image_to_string(cropped)
        return text.strip()

    def find_icon(self, region, icon_path, threshold=0.85):
        """Find icon in specified region"""
        img_pil = self.d.screenshot(format='pillow')
        img_pil = img_pil.crop(region)
        screen = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)
        
        template = cv2.imread(icon_path, cv2.IMREAD_COLOR)
        w, h = template.shape[1], template.shape[0]
        
        result = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
        
        if max_val >= threshold:
            x, y = max_loc[0] + region[0], max_loc[1] + region[1]
            return (x, y, w, h, max_val)
        
        return None
    
    IS_ENOUGH_CREW = True
    CURRENT_CREW_TOTAL = "0/0"
    def automation_loop(self):
        """Main automation loop"""
        try:
            while self.is_running:
                # Check if paused
                while self.is_paused and self.is_running:
                    time.sleep(0.1)
                
                if not self.is_running:
                    break
                

                to_do_list_region = (1847/1920*self.real_width, 529/1080*self.real_height, 
                                     1896/1920*self.real_width, 554/1080*self.real_height)
                to_do_list_text = self.get_text_from_screenshot(to_do_list_region).lower().replace("\n", " ").strip()
                print(f"To-do list text: '{to_do_list_text}'")
                if "0/0" in to_do_list_text or "0 / 0" in to_do_list_text:
                    time.sleep(0.2)
                    continue

                time.sleep(0.2)

                landing_icon = self.find_icon(
                    (1590/1920*self.real_width, 48/1080*self.real_height, 
                     1647/1920*self.real_width, 1076/1080*self.real_height), 
                    "icons/landing.png"
                )
                takeoff_icon = self.find_icon(
                    (1590/1920*self.real_width, 48/1080*self.real_height, 
                     1647/1920*self.real_width, 1076/1080*self.real_height), 
                    "icons/takeoff.png"
                )
                
                in_land_icon = self.find_icon(
                    (1590/1920*self.real_width, 48/1080*self.real_height, 
                     1647/1920*self.real_width, 1076/1080*self.real_height),
                    "icons/in_land.png"
                )

                if in_land_icon:
                    # self.log("Choose in land plane")
                    self.d.click(in_land_icon[0] / self.real_width, in_land_icon[1] / self.real_height)
                    time.sleep(0.2)
                elif takeoff_icon:
                    # self.log("Choose takeoff plane")
                    self.d.click(takeoff_icon[0] / self.real_width, takeoff_icon[1] / self.real_height)
                    time.sleep(0.2)
                elif landing_icon:
                    # self.log("Choose landing plane")
                    self.d.click(landing_icon[0] / self.real_width, landing_icon[1] / self.real_height)
                    time.sleep(0.2)
                else:
                    crew_total_region = (695/1920*self.real_width, 110/1080*self.real_height, 765/1920*self.real_width, 137/1080*self.real_height)
                    crew_total_text = self.get_text_from_screenshot(crew_total_region).replace("\n", " ").strip()
                    print(f"Current crew total: {crew_total_text}")
                    print(f"Previous crew total: {self.CURRENT_CREW_TOTAL}")
                    if crew_total_text == self.CURRENT_CREW_TOTAL:
                        self.log("Crew total unchanged → assuming not enough crew")
                        continue
                    # self.log("Choose in land plane")
                    self.d.click(0.88, 0.06)
                    time.sleep(0.2)

                action_button_region = (
                    79/1920*self.real_width, 956/1080*self.real_height, 
                    376/1920*self.real_width, 1005/1080*self.real_height
                )
                action_button_text_org = self.get_text_from_screenshot(action_button_region)
                action_button_text = action_button_text_org.lower().replace("\n", " ").strip()
                # self.log(f"Detected action button text: '{action_button_text}'")
                flight_code_region = (
                    37/1920*self.real_width, 430/1080*self.real_height, 
                    150/1920*self.real_width, 463/1080*self.real_height
                )
                flight_code_text = self.get_text_from_screenshot(flight_code_region)
                air_light_info_region = (255/1920*self.real_width, 426/1080*self.real_height, 
                                             414/1920*self.real_width, 496/1080*self.real_height)
                air_light_info_text = self.get_text_from_screenshot(air_light_info_region).replace("\n", " ").strip()
                airplane_code_region = (157/1920*self.real_width, 429/1080*self.real_height, 
                                        246/1920*self.real_width, 468/1080*self.real_height)
                airplane_code_text = self.get_text_from_screenshot(airplane_code_region).replace("\n", " ").strip()
                time.sleep(0.2)
                
                if "claim rewards" in action_button_text:
                    flight_code_region = (
                        40/1920*self.real_width, 509/1080*self.real_height, 
                        144/1920*self.real_width, 543/1080*self.real_height
                    )
                    flight_code_text = self.get_text_from_screenshot(flight_code_region).replace("\n", " ").strip()
                    air_light_info_region = (255/1920*self.real_width, 510/1080*self.real_height, 
                                             408/1920*self.real_width, 573/1080*self.real_height)
                    air_light_info_text = self.get_text_from_screenshot(air_light_info_region).replace("\n", " ").strip()
                    airplane_code_region = (157/1920*self.real_width, 508/1080*self.real_height, 
                                        249/1920*self.real_width, 545/1080*self.real_height)
                    airplane_code_text = self.get_text_from_screenshot(airplane_code_region).replace("\n", " ").strip()

                    self.log(f"{flight_code_text:<8} | {airplane_code_text:<6} | {air_light_info_text:<25} - Claiming rewards and pushback/taxi")
                    self.d.click(0.115, 0.905)
                    time.sleep(1.5)
                    self.d.click(0.417, 0.631)
                    time.sleep(1.5)
                    self.d.click(0.115, 0.905)
                    time.sleep(0.3)
                    continue
                
                elif "assign crew" in action_button_text:
                    flight_code_region = (
                        40/1920*self.real_width, 328/1080*self.real_height, 
                        138/1920*self.real_width, 360/1080*self.real_height
                    )
                    flight_code_text = self.get_text_from_screenshot(flight_code_region)
                    
                    air_light_info_region = (255/1920*self.real_width, 325/1080*self.real_height, 
                                             408/1920*self.real_width, 391/1080*self.real_height)
                    air_light_info_text = self.get_text_from_screenshot(air_light_info_region).replace("\n", " ").strip()
                    airplane_code_region = (157/1920*self.real_width, 325/1080*self.real_height, 
                                        249/1920*self.real_width, 361/1080*self.real_height)
                    airplane_code_text = self.get_text_from_screenshot(airplane_code_region).replace("\n", " ").strip()
                    crew_total_region = (695/1920*self.real_width, 110/1080*self.real_height, 765/1920*self.real_width, 137/1080*self.real_height)
                    crew_total_text = self.get_text_from_screenshot(crew_total_region).replace("\n", " ").strip()

                    self.log(f"{flight_code_text:<8} | {airplane_code_text:<6} | {air_light_info_text:<25} - Assigning crew")
                    self.d.swipe(0.3, 0.64, 0.8, 0.46)
                    region = (
                        496/1920*self.real_width, 571/1080*self.real_height, 
                        615/1920*self.real_width, 610/1080*self.real_height
                    )
                    enough_crew_text = self.get_text_from_screenshot(region).lower().replace("\n", " ").strip()
                    # self.log(f"Detected crew status text: '{enough_crew_text}'")


                    if "not enough" in enough_crew_text:
                        self.log("Not enough crew → waiting")
                        self.IS_ENOUGH_CREW = False
                        self.CURRENT_CREW_TOTAL = crew_total_text
                        continue
                    else:
                        self.d.click(0.49, 0.72)  # ramp agent
                        self.d.click(0.11, 0.91)  # start handling crew
                        time.sleep(2)

                elif "pushback" in action_button_text:
                    self.log(f"{flight_code_text:<8} | {airplane_code_text:<6} | {air_light_info_text:<25} - Push back")
                    self.d.click(0.115, 0.905)
                elif "line up" in action_button_text:
                    self.log(f"{flight_code_text:<8} | {airplane_code_text:<6} | {air_light_info_text:<25} - Line up")
                    self.d.click(0.115, 0.905)
                elif "clear to land" in action_button_text:
                    self.log(f"{flight_code_text:<8} | {airplane_code_text:<6} | {air_light_info_text:<25} - Clear to land")
                    self.d.click(0.115, 0.905)
                elif "take off" in action_button_text:
                    self.log(f"{flight_code_text:<8} | {airplane_code_text:<6} | {air_light_info_text:<25} - Take off")
                    self.d.click(0.115, 0.905)
                elif "taxi to runway" in action_button_text:    
                    self.log(f"{flight_code_text:<8} | {airplane_code_text:<6} | {air_light_info_text:<25} - Taxi to runway")
                    self.d.click(0.115, 0.905)
                elif "cross rwy" in action_button_text:
                    self.log(f"{flight_code_text:<8} | {airplane_code_text:<6} | {air_light_info_text:<25} - Cross runway")
                    self.d.click(0.115, 0.905)
                elif "start deicing" in action_button_text:
                    self.log(f"{flight_code_text:<8} | {airplane_code_text:<6} | {air_light_info_text:<25} - Start deicing")
                    self.d.click(0.115, 0.905)
                elif "finish" in action_button_text:
                    self.log(f"{flight_code_text:<8} | {airplane_code_text:<6} | {air_light_info_text:<25} - Finish handling")
                    self.d.click(0.18, 0.83)
                    time.sleep(0.2)
                    self.d.click(0.115, 0.905)
                else:
                    # self.log(f"Unknown action button text: '{action_button_text}'")
                    time.sleep(0.1)
                    continue

                time.sleep(0.1)
                
        except Exception as e:
            self.log(f"Error in automation loop: {str(e)}")
            self.root.after(0, self.stop_automation)
            self.root.after(0, self.start_automation)

def main():
    root = tk.Tk()
    app = AutomationGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()