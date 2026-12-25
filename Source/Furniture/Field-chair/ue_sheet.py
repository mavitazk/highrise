# rows of pictures from Unreal: ue_sheet.py out.jpg width a.png,b.png ...  (paths from the Highrise folder)
import sys
from PIL import Image
R="C:/Users/you/Documents/ChatGPT/Highrise/";w=int(sys.argv[2]);O=[]
for r in sys.argv[3:]:
    I=[Image.open(R+p).convert('RGB') for p in r.split(',')];I=[i.resize((w,round(i.height*w/i.width)),Image.LANCZOS) for i in I];o=Image.new('RGB',(w*len(I),max(i.height for i in I)))
    for k,i in enumerate(I):o.paste(i,(w*k,0))
    O.append(o)
M=Image.new('RGB',(max(o.width for o in O),sum(o.height for o in O)));y=0
for o in O:M.paste(o,(0,y));y+=o.height
M.save(R+'Docs/Sheets/Furniture/Field-chair/'+sys.argv[1],quality=90)
