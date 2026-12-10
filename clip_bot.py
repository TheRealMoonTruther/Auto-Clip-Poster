#-------------#
#   IMPORTS   #
#-------------#

#System Imports
import time
import os
from os import walk
import re
import subprocess
import socket
import random
import requests
import json
import urllib
import glob, os
import shutil
import urllib.request
from bs4 import BeautifulSoup
from urllib.request import urlopen
import cv2
from pathlib import Path
import numpy as np

#selenium Imports
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import NoSuchElementException, TimeoutException, InvalidSessionIdException, WebDriverException
from selenium_recaptcha_solver import RecaptchaSolver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains

#Other Imports
import pyscreenrec
from random_username.generate import generate_username
from fake_useragent import UserAgent
import undetected_chromedriver as uc
from PIL import Image
from PIL import ImageDraw
from PIL import ImageFont
from moviepy import VideoFileClip, AudioFileClip, ImageClip, CompositeVideoClip, video, concatenate_videoclips, clips_array, TextClip
from moviepy.video.fx.Loop import Loop
from faster_whisper import WhisperModel
from autosubs import generate, transcribe, load
import pickle

class ClipBot:

    #--------------------------#
    #   VIDEO CREATION TOOLS   #
    #--------------------------#
    
    def bring_front(driver):
        position = driver.get_window_position()
        driver.minimize_window()
        driver.set_window_position(position['x'], position['y'])

    def add_subtitles(driver, video_path, downloads_path, output_path):

        driver.execute_script("window.location.href = arguments[0];", "https://wavespeed.ai/free-tools/subtitle-generator")
        time.sleep(5)
        
        k = 0
        j = 0
        i = 0
        mp4_count = 0
        while mp4_count <= 1:
        
            ClipBot.bring_front(driver)
        
            #Upload Video
            try:
                file_input = WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.XPATH, "//input[@type='file']")))
                file_input.send_keys(video_path)
                time.sleep(5)
                print("\nVideo Uploaded to Subtile Website")
            except:
                pass
            
            #Generate Subtitles
            try:
                elem = driver.find_element(By.CSS_SELECTOR, "button.vectorizer_primary__xuzsY:nth-child(8)")
                actions = ActionChains(driver)
                actions.move_to_element(elem).perform()
                elem.click()
                print("\nGenerate Subtitles Button Clicked")
                time.sleep(100)
                j = 1
            except:
                pass

            
            #Download Video With Subtitles
            if j == 1:
                try:
                    driver.find_element(By.CSS_SELECTOR, ".vectorizer_actions__CaLSr > button:nth-child(2)").click()
                    print("\nDownload Video With Subtitles Button Clicked")
                    time.sleep(60)
                except:
                    pass
                
            i += 1
            if i > 5:
                driver.refresh()
                
            #Get Number of .mp4 Files
            folder = Path(downloads_path)
            mp4_count = len(list(folder.glob("*.mp4")))
            print("\nAmount of Videos: " + str(mp4_count))
                
        #Delete Original Video
        if os.path.exists(video_path): os.remove(video_path)

        #Get New Video Path 
        os.chdir(downloads_path)
        for file in glob.glob("*.mp4"):
            video_path = file
            print(file)

        return video_path

    def get_twitch_clip(driver, fdriver, downloads_path, url, output_path):
        
        video_path = ""
        while video_path == "":
            
            #Got To Website
            driver.execute_script("window.location.href = arguments[0];", url)
            
            #Delete all .mp4 files from downloads
            test = os.listdir(downloads_path)
            for item in test:
                if item.endswith(".mp4"):
                    os.remove(os.path.join(downloads_path, item))
            
            ClipBot.bring_front(driver)
            
            while driver.current_url == url:

                ClipBot.bring_front(driver)

                #Find All Links
                links = []
                while not links:
                    driver.refresh()
                    time.sleep(5)
                    try:
                        div = driver.find_element(By.XPATH, "/html/body/div/div[1]/div[1]/div/main/div[1]/div/div/div/div/section/section/div[2]/div[1]/div[2]")
                        links = div.find_elements(By.TAG_NAME, "a")
                        time.sleep(5)
                        print("\nFound All Links")
                    except:
                        pass
                    
                #Make Sure Only Clip Links
                links2 = []
                for link in links:
                    if "clip" in link.get_attribute('href'):
                        links2.append(link.get_attribute('href'))
                
                #Make Sure Video Does Not Repeat
                i = 0
                with open(r'C:\Users\dinis\OneDrive\Ambiente de Trabalho\Clipping\vars.txt') as links_file:
                    for link in links2:
                        for line in links_file:
                            if line == link:
                                links2.pop(i)
                                print("\nLink Removed")
                        i += 1
                
                #Click Random Link
                l = ""
                try:
                    l = random.choice(links2)
                    driver.get(l)
                    print("\nClicked Link: " + l)
                    time.sleep(2)
                except:
                    pass
            
                #Record Video So It DOsen't Repeat
                with open(r'C:\Users\dinis\OneDrive\Ambiente de Trabalho\Clipping\vars.txt', 'w') as f:
                    f.write(l + "\n")
            
            i = 0
            while video_path == "" and i < 6:
                
                ClipBot.bring_front(driver)
                time.sleep(10   )
                
                #Click Share Button
                try:
                    driver.find_element(By.XPATH, "/html/body/div/div[1]/div[1]/div/main/div[1]/div/div[1]/div/div[2]/div/section/div/div/div[1]/div[1]/div[2]/div/div/div[2]/div/div[1]/button").click()
                    print("\nShare Button Clicked")
                    time.sleep(5)
                except:
                    pass
                    
                #Click Download Porttrait Button
                try:
                    download = driver.find_element(By.CSS_SELECTOR, "div.eDiLRr:nth-child(7) > a:nth-child(1)").get_attribute('href')
                    driver.execute_script("window.location.href = arguments[0];", download)
                    time.sleep(5)
                except:
                    pass


                #Get Video File, Make Sure There's Only One
                folder = Path(downloads_path)
                mp4_files = list(folder.glob("*.mp4"))
                if mp4_files:
                    video_path = random.choice(mp4_files)
                    for file in mp4_files:
                        if file != video_path:
                            file.unlink()
                            print(f"Deleted: {file.name}")
                else:
                    print("No MP4 files found.")

                i += 1

        #Add Subtitles
        try:
            command = ["auto-subs", "transcribe", str(video_path), "--model", "small", "--burn"]
            subprocess.run(command, check=True)
        except:
            pass
            
        #Get Correct Video File
        word = "_burned"
        output_path = next(
            (f for f in glob.glob(os.path.join(downloads_path, "*.mp4"))
             if word.lower() in os.path.basename(f).lower()),
            None
        )
       
        #Upload
        ClipBot.upload_video(fdriver, "test", output_path)
        
        #Delete Video
        if os.path.exists(video_path): os.remove(video_path)
        if os.path.exists(output_path): os.remove(output_path)

    #--------------------------#
    #   YOUTUBE UPLOAD TOOLS   #
    #--------------------------#
    
    def upload_video(driver, title, path):
        
        k = 0
        i = 0
        while i == 0 and k < 10:
            print("\nUPLOAD: Start")
            
            #Open Youtube Page
            driver.execute_script("window.location.href = arguments[0];", "https://www.youtube.com/upload")
            print("\nUPLOAD: Entered Youtbe Page")
            
            #---UPLOAD VIDEO---#
            path = Path(path).resolve()

            # Check whether the video exists
            if not path.is_file():
                raise FileNotFoundError(f"Video not found: {path}")

            # Find file input
            try:
                file_input = WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.XPATH, "//input[@type='file']")))
                file_input.send_keys(str(path))
                print("\nUPLOAD: Video Uploaded")
            except:
                pass
           
            time.sleep(5)

            # #Add Title
            # try:
                # element = WebDriverWait(driver, 50).until(EC.element_to_be_clickable((By.ID, "textbox")))
                # element.click()
                # element.send_keys(Keys.CONTROL + "a")
                # element.send_keys(Keys.BACKSPACE)
                # element.send_keys(title)
                # print("\nUPLOAD: Title Added")
            # except:
                # pass
        
            try: #Not Made For Kids Button
                driver.find_element(By.CSS_SELECTOR , "tp-yt-paper-radio-button.ytkc-made-for-kids-select:nth-child(2) > div:nth-child(1)").click()
                print("\nUPLOAD: Not Made for Kids Button Clicked")
                #driver.implicitly_wait(5)
            except:
                pass    
            
            #Next Button
            try:
                #WebDriverWait(driver, 2).until(expected_conditions.element_to_be_clickable((By.XPATH, "//*[@id='next-button']/ytcp-button-shape/button"))).click()
                WebDriverWait(driver, 2).until(expected_conditions.element_to_be_clickable((By.CSS_SELECTOR, "#next-button > div:nth-child(2) > ytcp-button-shape:nth-child(1) > button:nth-child(1)"))).click()
                print("\nUPLOAD: Next Button Clicked 1")
                #WebDriverWait(driver, 2).until(expected_conditions.element_to_be_clickable((By.XPATH, "//*[@id='next-button']/ytcp-button-shape/button"))).click()
                WebDriverWait(driver, 2).until(expected_conditions.element_to_be_clickable((By.CSS_SELECTOR, "#next-button > div:nth-child(2) > ytcp-button-shape:nth-child(1) > button:nth-child(1)"))).click()
                print("\nUPLOAD: Next Button Clicked 2")
                #WebDriverWait(driver, 2).until(expected_conditions.element_to_be_clickable((By.XPATH, "//*[@id='next-button']/ytcp-button-shape/button"))).click()
                WebDriverWait(driver, 2).until(expected_conditions.element_to_be_clickable((By.CSS_SELECTOR, "#next-button > div:nth-child(2) > ytcp-button-shape:nth-child(1) > button:nth-child(1)"))).click()
                print("\nUPLOAD: Next Button Clicked 3")   
                time.sleep(5)
            except:
                pass
            
            try:
                WebDriverWait(driver, 2).until(expected_conditions.element_to_be_clickable((By.XPATH, "/html/body/ytcp-uploads-dialog/tp-yt-paper-dialog/div/ytcp-animatable[2]/div/div[2]/ytcp-button[3]/ytcp-button-shape/button"))).click()
            except:
                pass
            
            #Publish Button
            try:
                #WebDriverWait(driver, 2).until(expected_conditions.element_to_be_clickable((By.XPATH, "//*[@id='next-button']/ytcp-button-shape/button"))).click()
                WebDriverWait(driver, 2).until(expected_conditions.element_to_be_clickable((By.CSS_SELECTOR, "#done-button > div:nth-child(2) > ytcp-button-shape:nth-child(1) > button:nth-child(1)"))).click()
                print("\nUPLOAD: Publish Button Clicked")
                i = 1
            except:
                pass
                time.sleep(1)
            try: #Publish Anyway
                #WebDriverWait(driver, 2).until(expected_conditions.element_to_be_clickable((By.XPATH, "/html/body/ytcp-prechecks-warning-dialog/ytcp-dialog/tp-yt-paper-dialog/div[3]/div/ytcp-button[1]/ytcp-button-shape/button"))).click()
                WebDriverWait(driver, 2).until(expected_conditions.element_to_be_clickable((By.CSS_SELECTOR, "#secondary-action-button > div:nth-child(2) > ytcp-button-shape:nth-child(1) > button:nth-child(1)"))).click()
                print("\nUPLOAD: Publish Anyway Button Clicked")
            except:
                pass
                
            #Wait for Video to load
            time.sleep(60)

            #Click Close Window Button
            try:
                WebDriverWait(driver, 10).until(expected_conditions.element_to_be_clickable((By.XPATH, "/html/body/ytcp-uploads-still-processing-dialog/ytcp-dialog/tp-yt-paper-dialog/div[3]/ytcp-button/ytcp-button-shape/button"))).click()
                print("\nUPLOAD: Close Window Button Clicked")
                time.sleep(3)
            except:
                pass
                
            k += 1