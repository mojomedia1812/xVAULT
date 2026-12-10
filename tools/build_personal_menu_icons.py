"""Original flat Estuary-style menu glyphs; Pillow is a build-only dependency.

No Kodi artwork is copied. The 256px transparent PNGs are drawn at 4x resolution
for smooth small-list rendering. Large artwork remains independent.
"""
import argparse
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SCALE = 4
WHITE = (255, 255, 255, 255)


class Glyph:
    def __init__(self):
        self.image = Image.new('RGBA', (256*SCALE, 256*SCALE))
        self.draw = ImageDraw.Draw(self.image)

    def box(self, coordinates):
        return tuple(round(n*SCALE) for n in coordinates)

    def line(self, points, width=10):
        self.draw.line([self.box(p) for p in points], fill=WHITE, width=width*SCALE, joint='curve')
        for x,y in points:
            self.draw.ellipse(self.box((x-width/2,y-width/2,x+width/2,y+width/2)), fill=WHITE)

    def rect(self, coordinates, radius=8, width=10):
        self.draw.rounded_rectangle(self.box(coordinates), radius=radius*SCALE, outline=WHITE, width=width*SCALE)

    def polygon(self, points):
        self.draw.polygon([self.box(p) for p in points], fill=WHITE)

    def arc(self, center, radius, start, end, width=10):
        points=[(center[0]+radius*math.cos(math.radians(t)), center[1]+radius*math.sin(math.radians(t)))
                for t in range(start,end+1,2)]
        self.line(points,width)

    def ellipse(self, coordinates):
        self.draw.ellipse(self.box(coordinates), fill=WHITE)

    def save(self, path):
        self.image.resize((256,256),Image.Resampling.LANCZOS).save(path,optimize=True)


def build(output):
    output.mkdir(parents=True,exist_ok=True)
    g=Glyph()
    g.rect((43,62,213,194),9)
    for x in (61,87,113,139,165,191):
        g.ellipse((x-4,70,x+4,78));g.ellipse((x-4,178,x+4,186))
    g.polygon([(108,96),(108,160),(157,128)])
    g.save(output/'continue.png')

    g=Glyph()
    g.line([(56,153),(56,55),(180,55)],10)
    g.rect((76,79,207,197),10)
    g.polygon([(115,111),(115,165),(153,138)])
    g.line([(168,113),(168,163)],9)
    g.save(output/'next-episodes.png')

    g=Glyph()
    g.arc((128,128),77,-90,270,10)
    g.arc((128,128),49,-70,220,9)
    g.line([(128,128),(183,73)],10)
    g.ellipse((91,111,105,125))
    g.ellipse((119,119,137,137))
    g.save(output/'series-radar.png')

    for name in ('radio-favorites','radio-recent'):
        g=Glyph()
        g.line([(65,91),(111,46)],10)
        g.rect((46,88,210,207),10)
        g.line([(72,115),(184,115)],9)
        if name=='radio-favorites':
            g.ellipse((100,139,130,169));g.ellipse((126,139,156,169))
            g.polygon([(101,157),(155,157),(128,189)])
        else:
            g.arc((128,165),27,-90,270,8)
            g.line([(128,148),(128,165),(141,172)],7)
        g.save(output/(name+'.png'))


def preview(output, destination):
    labels=['Filme fortsetzen','Serien fortsetzen','Serien-Radar','Meine Radiofavoriten','Zuletzt gehörte Sender']
    names=['continue','next-episodes','series-radar','radio-favorites','radio-recent']
    canvas=Image.new('RGB',(1400,520),'#172e3e');draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',22)
    small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
    draw.text((34,20),'Mein xVAULT · Listen-Icons',font=font,fill='white')
    for index,(name,label) in enumerate(zip(names,labels)):
        icon=Image.open(output/(name+'.png'))
        icon=icon.resize((174,174),Image.Resampling.LANCZOS)
        canvas.paste(icon,(index*280+53,72),icon)
        draw.text((index*280+140,270),label,font=small,fill='white',anchor='mm')
        tiny=Image.open(output/(name+'.png')).resize((40,40),Image.Resampling.LANCZOS)
        canvas.paste(tiny,(34,322+index*34),tiny)
        draw.text((85,342+index*34),label,font=small,fill='white',anchor='lm')
    destination.parent.mkdir(parents=True,exist_ok=True)
    canvas.save(destination)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview',type=Path)
    args=parser.parse_args()
    output=ROOT/'resources/media/personal'
    build(output)
    if args.preview:preview(output,args.preview)
