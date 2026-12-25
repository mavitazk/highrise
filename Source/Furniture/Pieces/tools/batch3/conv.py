import sys,glob,os;from PIL import Image,ImageOps
import pillow_heif;pillow_heif.register_heif_opener()
H='C:/Users/you/Documents/ChatGPT/Highrise/'
for a in sys.argv[1:]:
    k,p=a.split('=');q=glob.glob(H+p);i=ImageOps.exif_transpose(Image.open(q[0]));
    if i.mode in('RGBA','LA','P'):i=i.convert('RGBA');b=Image.new('RGBA',i.size,'white');b.alpha_composite(i);i=b
    i=i.convert('RGB');i.save(f'ref/{k}.png',compress_level=1);print(k,os.path.basename(q[0]),i.size)
