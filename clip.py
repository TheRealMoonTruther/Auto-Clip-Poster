import sys
sys.path.insert(1, r'C:\Users\dinis\OneDrive\Ambiente de Trabalho\Clipping')
from clip_bot import ClipBot
import os
import stackapi
from PIL import Image
from PIL import ImageDraw
from PIL import ImageFont
import random
import time
import re
import subprocess
from moviepy import VideoFileClip, AudioFileClip, ImageClip, CompositeVideoClip, video, concatenate_videoclips, clips_array, TextClip
from selenium import webdriver

#Webdriver
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service
import undetected_chromedriver as uc
from auto_download_undetected_chromedriver import download_undetected_chromedriver

downloads_path = r"C:\Users\dinis\Downloads"
output_path = r"C:\Users\dinis\OneDrive\Ambiente de Trabalho\Clipping\video.mp4"
url = "https://www.twitch.tv/directory/category/grand-theft-auto-vi/clips?range=7d"
chromedriver_folder_path = r"C:\Users\dinis\OneDrive\Ambiente de Trabalho\chromedriver"
profile = r"C:\Users\dinis\AppData\Roaming\Mozilla\Firefox\Profiles\pel2nykw.default-release"

def start_driver_firefox():

    firefox_path = r"C:\Program Files\Mozilla Firefox\firefox.exe"

    # Close existing Firefox and geckodriver
    os.system("taskkill /F /IM firefox.exe >nul 2>&1")
    os.system("taskkill /F /IM geckodriver.exe >nul 2>&1")

    options = Options()
    options.binary_location = firefox_path

    #Profiles
    options.add_argument('-profile')
    options.add_argument(profile)

    options.set_preference("network.proxy.type", 0)
    options.set_preference("browser.sessionstore.resume_from_crash", False)
    options.set_preference("browser.startup.page", 0)
    options.add_argument("--headless")

    service = Service(log_output=os.path.abspath("geckodriver.log"), service_args=["--log", "debug"])

    try:
        driver = webdriver.Firefox(service=service, options=options)
        driver.set_page_load_timeout(60)
        print("Firefox started successfully!")
        return driver
    except Exception as e:
        print("Firefox startup failed:")
        print(repr(e))
        print("\nCheck geckodriver.log for details.")
        raise

def start_driver():

    options = uc.ChromeOptions()
    options.add_argument("--no-first-run")
    options.add_argument("--no-default-browser-check")

    driver = uc.Chrome(
        options=options,
        version_main=158,
        browser_executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        use_subprocess=True
    )

    driver.set_window_size(1000, 1800)

    return driver


fdriver = start_driver_firefox()
driver = start_driver()

i = 0
while True:
    ClipBot.get_twitch_clip(driver, fdriver, downloads_path, url, output_path)
    i += 1