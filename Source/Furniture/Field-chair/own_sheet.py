import sys;from PIL import Image
S="C:/Users/you/AppData/Local/Temp/claude/s/030324583095/scratchpad";v=sys.argv[2:];o=Image.new('RGB',(900*len(v),2400))
for k,n in enumerate(v):
    o.paste(Image.open(f'{S}/own/IMG_{n}.jpg').convert('RGB').resize((900,1200)),(900*k,0));o.paste(Image.open(f'{S}/m_{n}_bare.png').convert('RGB').resize((900,1200)),(900*k,1200))
o.thumbnail((2000,2000));o.save(S+'/own/'+sys.argv[1],quality=90)
