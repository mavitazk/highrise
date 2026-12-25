import sys;from PIL import Image
S="C:/Users/you/AppData/Local/Temp/claude/s/030324583095/scratchpad/";w=int(sys.argv[2]);R=[r.split(',') for r in sys.argv[3:]];O=[]
for r in R:
    I=[Image.open(S+p).convert('RGB') for p in r];I=[i.resize((w,round(i.height*w/i.width))) for i in I];o=Image.new('RGB',(w*len(I),max(i.height for i in I)),'white');[o.paste(i,(w*k,0)) for k,i in enumerate(I)];O.append(o)
M=Image.new('RGB',(max(o.width for o in O),sum(o.height for o in O)),'white');y=0
for o in O:M.paste(o,(0,y));y+=o.height
M.save(S+sys.argv[1],quality=90)
