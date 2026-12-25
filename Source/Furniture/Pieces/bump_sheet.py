import sys;from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',30);W=Image.new('RGB',(3*708+8,60+828+621),'white');d=ImageDraw.Draw(W)
for k,(t,n) in enumerate((('Your photo','p8735'),('New chair, soft light','loop_8735'),('New chair, low sun','looplow_8735'))):
    i=Image.open(sys.argv[1]+f'/{n}.png').convert('RGB');w,h=i.size;c=lambda b:i.crop([int(b[0]*w),int(b[1]*h),int(b[2]*w),int(b[3]*h)]);x=8+k*708;d.text((x+4,10),t,font=f,fill='black')
    W.paste(c((0,.12,1,1)).resize((700,820),Image.LANCZOS),(x,60));W.paste(c((.55,.30,.90,.53)).resize((700,613),Image.LANCZOS),(x,888))
W.save('C:/Users/you/Documents/ChatGPT/Highrise/Docs/Sheets/Furniture/chair-bump.jpg',quality=93)
