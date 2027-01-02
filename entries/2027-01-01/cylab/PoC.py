import sys;import time; 
import subprocess

proc = subprocess.Popen(
	["nc", "xebec.cylabacademy.net", "37340"],
	stdin=subprocess.PIPE,
)
print("CONNECTED")

#response=proc.stdout.read()
#print(response)
time.sleep(3)
proc.stdin.write(b'12345678901234567890123456789012345678\xe6\x91\x04\x08'); 
print("wrote to stdin")
proc.stdin.flush()
print("flushed stdin")

proc.wait()
#response = proc.stdout.read()
#print("got response")
#print(response)
