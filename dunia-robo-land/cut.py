import sys
from rembg import remove, new_session
from PIL import Image
s = new_session("isnet-general-use")
names = {1:"lumo",2:"zetta",3:"bimo",4:"tiko"}
for i,n in names.items():
    im = Image.open(f"../images/{i}.webp").convert("RGB")
    out = remove(im, session=s, post_process_mask=True)
    bb = out.getbbox(); out = out.crop(bb)
    out.save(f"assets/chars/{n}.png"); print(n, out.size)
