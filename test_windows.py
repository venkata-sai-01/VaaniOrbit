"""Windows import and offline optical recognition smoke test on generated pixels."""
from PIL import Image,ImageDraw,ImageFont
import sys
if sys.platform!='win32':raise SystemExit('Run on Windows')
import win32api,win32gui,pyautogui,live
from flight import rapid_words
image=Image.new('RGB',(600,240),'white')
draw=ImageDraw.Draw(image)
draw.text((120,90),'Practice',font=ImageFont.truetype('arial.ttf',44),fill='black')
labels=rapid_words(image)
assert any(word.casefold()=='practice' for word,x,y in labels),labels
print('Windows native dependencies and offline OCR passed',labels)
