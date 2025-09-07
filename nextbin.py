#!/home/james/bin/python
#
# Reach out to the NNDC bins website and find out when our next bin collections are due,
# then show on the DisplayHATMini
#
import time
import requests
import socket
import json
import threading
from datetime import datetime
from displayhatmini import DisplayHATMini
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("""This code requires PIL/Pillow, try:
    
1. If in venv :    pip3 install pillow 
2. If not     :    sudo apt install python3-pil
""")
import GetBins

width = DisplayHATMini.WIDTH
height = DisplayHATMini.HEIGHT
#print("DEBUG: Width=%d, Height=%d" % (width,height))
buffer = Image.new("RGB",(width,height))
draw = ImageDraw.Draw(buffer)
displayhatmini = DisplayHATMini(buffer, backlight_pwm=True)
brightness = 1.0
displayhatmini.set_backlight(brightness)
displayhatmini.set_led(0,0,0)
fnt = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",16)
fntsm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",12)

def clear(draw,w,h):
    draw.rectangle((0,0,w,h),(0,0,0))

def text(draw,text,f,position,colour):
    draw.text(position,text,font=f,fill=colour)

# GetBins instantiated and thread running
getbins = GetBins.GetBins("NR12 9JT","ST. WIHTBURH")
gbthd = threading.Thread(target=getbins.checkthread)
gbthd.daemon = True
gbthd.start()
time.sleep(0.1)

done = False
last_pushed = 0
bins = ""
ipaddr = ""
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.connect(("8.8.8.8",80))
ipaddr = "IP addres = %s" % (s.getsockname()[0])
while not done:
    add = ""
    this_push = 0
    clear(draw,width,height)
    tsnow = datetime.now()
    # txt = "%04d-%02d-%02d %02d:%02d:%02d.%06d" % (tsnow.year,tsnow.month,tsnow.day,tsnow.hour,tsnow.minute,tsnow.second,tsnow.microsecond)
    txt = "%04d-%02d-%02d %02d:%02d:%02d" % (tsnow.year,tsnow.month,tsnow.day,tsnow.hour,tsnow.minute,tsnow.second)
    text(draw,txt,fnt,(10,10),(240,250,20))
    if displayhatmini.read_button(displayhatmini.BUTTON_A):
        this_push += 1
    if displayhatmini.read_button(displayhatmini.BUTTON_B):
        this_push += 2
    if displayhatmini.read_button(displayhatmini.BUTTON_X):
        this_push += 4
    if displayhatmini.read_button(displayhatmini.BUTTON_Y):
        this_push += 8
    pushed = last_pushed ^ this_push
    # If button A is pushed tell the thread to refresh the bin info
    if (pushed == 1 and this_push != 0):
        getbins.check()
    # if button B is pushed toggle fully bright and fully dark
    elif (pushed == 2 and this_push != 0):
        if brightness != 1.0:
            brightness = 1.0
        else:
            brightness = 0.0
    # if button X is pushed, be a little brigher
    elif (pushed == 4 and this_push !=0):
        brightness += 0.1
        if brightness > 1.0:
            brightness = 1.0
    # if button Y is pushed, be a little dimmer
    elif (pushed == 8 and this_push != 0):
        brightness -= 0.1
        if brightness < 0.0:
            brightness = 0.0
    displayhatmini.set_backlight(brightness)
    text(draw,ipaddr,fnt,(10,30),(180,180,20))
    text(draw,getbins.bindates(),fnt,(20,70),(20,255,20))
    lc = "Last checked: %s" % (getbins.lastchecked())
    text(draw,lc,fntsm,(10,140),(180,180,20))
    displayhatmini.display()
    last_pushed = this_push
    # if all 4 buttons are pushed
    if last_pushed == 15:
        displayhatmini.set_led(0,0,0)
        getbins.shutdown()
        q = 0
        while not getbins.finished():
            q += 1
            time.sleep(0.05)
        # really really wait for the thread to end
        gbthd.join()
        print("Spin for %dms waiting to end" % (q * 5))
        time.sleep(0.001)
        done = True
print("Shutdown complete")