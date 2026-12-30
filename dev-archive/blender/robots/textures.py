"""The game's .dds pictures as .png for a GLB: colour, bump (green turned over: the game's points down, glTF's up),
glow, and a rough/metal picture made from the game's shine picture (ours, an approximation)."""
from PIL import Image, ImageOps
import numpy as np
import os
ROOT=os.environ.get("HR_ENEMIES","D:/Hard Reset GLB/enemies")
S=ROOT+"/raw/data/characters/birds_bigger/textures/"; O=ROOT+"/textures/"; os.makedirs(O,exist_ok=True)
for p in ("body","legs"):
    Image.open(S+f"birds_{p}_d.dds").convert("RGB").save(O+f"birds_{p}_colour.png")
    r,g,b=Image.open(S+f"birds_{p}_n.dds").convert("RGB").split()
    Image.merge("RGB",(r,ImageOps.invert(g),b)).save(O+f"birds_{p}_normal.png")
    e=np.array(Image.open(S+f"birds_{p}_e.dds")); print(p,"glow rgb max",e[...,:3].max((0,1)),"alpha max",e[...,3].max(),"rgb>8 share",(e[...,:3].max(-1)>8).mean(),"alpha>8",(e[...,3]>8).mean())
    Image.fromarray(e[...,:3]).save(O+f"birds_{p}_glow.png"); Image.fromarray(e[...,3]).save(O+f"birds_{p}_glow_mask.png")
    s=np.array(Image.open(S+f"birds_{p}_s.dds").convert("L")).astype(float)
    orm=np.stack([np.full_like(s,255),np.clip(200-s*1.2,70,255),np.full_like(s,128)],-1).astype(np.uint8)
    Image.fromarray(orm).save(O+f"birds_{p}_roughmetal.png")
