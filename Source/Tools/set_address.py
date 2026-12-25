"""After moving or renaming the Highrise folder: python Source/Tools/set_address.py. Writes the new address into every script under Source. Scripts in Archive are not updated."""
import os,re
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')).replace('\\','/');OLD='C:/Users/you/Documents/ChatGPT/Highrise';n=0
for d,ds,fs in os.walk(R+'/Source'):
    ds[:]=[x for x in ds if x not in('python-libs','__pycache__')]
    for f in fs:
        if f.endswith(('.py','.sh','.ps1','.json')):
            p=os.path.join(d,f);b=open(p,'rb').read();c=b.replace(OLD.encode(),R.encode()).replace(('/'+OLD[0].lower()+OLD[2:]).encode(),('/'+R[0].lower()+R[2:]).encode())
            if c!=b:open(p,'wb').write(c);n+=1
print('address',R,'files changed',n)
