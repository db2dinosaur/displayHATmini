import GetBins
import time
import threading

getbins = GetBins.GetBins("NR12 9JT","ST. WIHTBURH")
gbthd = threading.Thread(target=getbins.checkthread)
gbthd.daemon = True
gbthd.start()
time.sleep(0.1)
w = getbins.lastchecked()
print("DEBUG",w)
v = getbins.bindates()
while v == "...checking...":
    print("DEBUG",v)
    time.sleep(0.1)
    v = getbins.bindates()
print(v)
print("Last checked =",getbins.lastchecked())
print("sleep(5)")
time.sleep(5)
print("Last checked =",getbins.lastchecked())
getbins.check()
time.sleep(0.1)
w = getbins.lastchecked()
print("DEBUG",w)
v = getbins.bindates()
while v == "...checking...":
    print("DEBUG",v)
    time.sleep(0.1)
    v = getbins.bindates()
print(v)
print("Last checked =",getbins.lastchecked())
print("Shutting down")
getbins.shutdown()
q = 0
while not getbins.finished():
    q += 1
    time.sleep(0.05)
# really really wait for the thread to end
gbthd.join()
print("Spin for %dms waiting to end" % (q * 5))
time.sleep(0.001)


exit(0)
checker = threading.Thread(target=getbins.checkthread)
checker.daemon = True
checker.start()

getbins.check()

getbins.shutdown()