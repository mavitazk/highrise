from PIL import Image,ImageDraw,ImageFont,ImageOps
S='C:/Users/you/AppData/Local/Temp/claude/s/044162597967/scratchpad/';F=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',26);H='C:/Users/you/Documents/ChatGPT/Highrise/Source/Tools/pictures/'
B=dict(bedm=('Bedroom',(500,180,760,440)),offm=('Office',(450,150,740,440)),entm=('Entry',(400,110,700,410)),bathm=('Bathroom',(200,100,650,550)))
R=[('rain, before','mir1/m0rain'),('rain, now','mir8/r'),('clear, before','mir1/m0'),('clear, now','mir8/a')];w=480
o=Image.new('RGB',(4*(w+8),4*(w+44)),'white');d=ImageDraw.Draw(o)
for j,(l,p) in enumerate(R):
    for i,(k,(n,b)) in enumerate(B.items()):o.paste(Image.open(S+f'{p}-{k}00000.png').convert('RGB').crop(b).resize((w,w),1),(i*(w+8),j*(w+44)+40));d.text((i*(w+8)+6,j*(w+44)+2),n+', '+l,'black',F)
o.save(H+'mirrors-before-now.jpg',quality=90)
w,h=800,412;o=Image.new('RGB',(3*(w+8),2*(h+44)),'white');d=ImageDraw.Draw(o)
for j,(n,ph,k) in enumerate((('Bedroom','ref/q8677.png','bed'),('Office','ref/p8702.png','off'))):
    for i,(l,f) in enumerate((('your photo, 10:16',ph),('before',f'soft0/s10-{k}00000.png'),('now',f'soft1/s10-{k}00000.png'))):
        x=ImageOps.fit(Image.open(S+f).convert('RGB'),(w,h));o.paste(x,(i*(w+8),j*(h+44)+40));d.text((i*(w+8)+6,j*(h+44)+2),n+', '+l,'black',F)
o.save(H+'light-before-now.jpg',quality=90)
