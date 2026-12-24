"""Fit diary illustration coordinates against prior actual frames with Pillow."""
from pathlib import Path
from random import Random
import json
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[2]
qa=ROOT/'android_ani_trial/evidence'
out=qa/'ui-697466-baseline-geometry'
art=Image.open(ROOT/'mod_workspace/WebUI/assets/characters/char-ani.webp').convert('RGBA')
samples=[]
rand=Random(712)
for _ in range(110):
    x,y=rand.randrange(372,722),rand.randrange(233,600)
    r,g,b,a=art.getpixel((x,y))
    if a>245:samples.append((x,y,r,g,b))

def fit(path, ranges):
    frame=Image.open(path).convert('RGB')
    pixels=frame.load()
    def score(s,x,y):
        error=0
        for xx,yy,r,g,b in samples:
            rr,gg,bb=pixels[round(xx*s+x),round(yy*s+y)]
            error+=min(185,abs(r-rr)+abs(g-gg)+abs(b-bb))
        return error/len(samples)
    a,b,c=ranges
    _,scale,dx,dy=min((score(s/1000,x,y),s/1000,x,y) for s in a for x in b for y in c)
    best=min((score(s/10000,x/10,y/10),s/10000,x/10,y/10)
        for s in range(round(scale*10000)-48,round(scale*10000)+49,6)
        for x in range(dx*10-28,dx*10+29,4) for y in range(dy*10-28,dy*10+29,4))
    return frame,best

marks={
  'image_left_iris':(549,413),'image_right_iris':(661,478),
  'left_eye_outer':(510,385),'left_eye_inner':(584,420),
  'right_eye_inner':(644,471),'right_eye_outer':(692,491),
  'left_cheek':(533,476),'right_cheek':(649,505),
  'mouth_left':(548,513),'mouth_center':(582,535),'mouth_right':(612,551),
  'chin':(565,612)
}
frames={
 'portrait':(qa/'ui-697464-20261125-094622/diary-narrow.png',390,(range(460,610,7),range(-65,16,4),range(32,99,4))),
 'landscape':(qa/'ui-697465-diary-20261125-102357/empty.png',240,(range(245,385,6),range(-55,16,4),range(8,83,4))),
}
if __name__=='__main__':
    result={}
    for name,(path,density,ranges) in frames.items():
        frame,(err,scale,dx,dy)=fit(path,ranges)
        draw=ImageDraw.Draw(frame)
        actual={}
        for key,(x,y) in marks.items():
            px,py=x*scale+dx,y*scale+dy
            actual[key]={'pixels':[round(px,1),round(py,1)],'dp_from_screen_origin':[round(px*160/density,1),round(py*160/density,1)]}
            draw.ellipse((px-4,py-4,px+4,py+4),outline='cyan',width=1)
        result[name]={'image':str(path),'density_dpi':density,'asset_scale':scale,'art_origin':[dx,dy],'mean_clipped_rgb_error':round(err,2),'landmarks':actual}
        frame.crop((0,0,480, min(650,frame.height))).save(out/(name+'-landmarks.png'))
    (out/'landmarks.json').write_text(json.dumps({'asset_geometry_960':marks,'fits':result},indent=2),encoding='utf8')
    print(json.dumps(result,indent=2))
