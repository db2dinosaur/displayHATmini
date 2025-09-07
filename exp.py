#import numpy as np
from datetime import datetime, date, timedelta
import threading, time
import Scope

now = datetime.now()
nowdate = date(now.year,now.month,now.day)
print(now)
print(nowdate)
then = (now - timedelta(days=1))
thendate = date(then.year,then.month,then.day)
print(now,then,abs((nowdate-thendate).days))
if nowdate == thendate:
    print("Woops")
else:
    print("Cool")
exit(0)

def ticktock():
    twopi = 2 * np.pi
    tick = twopi / 1000
    while True:
        for i in range(0,1000):
            print("   %f" % ((1.0 + np.sin(float(i) * tick))/2.0))
            time.sleep(0.010)

#timerThread = threading.Thread(target=ticktock)
#timerThread.daemon = True
#timerThread.start()

s = Scope.Scope(buffsize=10,initval=0,max=100,min=0)

while True:
    for i in range(0,100):
        s.value = float(i) + 0.1
        s.debug()
        time.sleep(1)

twopi = 2 * np.pi
tick = twopi / 10
icount = 0
val = []
while True:
    for i in range(0,10):
        thisv = (1.0 + np.sin(float(i) * tick))/2.0
        val.append(thisv)
        if icount >= 10:
            val.pop(0)
        print("[%d] : %f" % (icount,thisv))
        print(val)
        icount = icount + 1
        time.sleep(0.5)

