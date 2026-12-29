"""Estimate candidate canopy centres from PNOA colour patches. No imagery in mesh."""
from pathlib import Path
import math,json,subprocess
from random import Random
base=Path(__file__).parent
rgb=subprocess.check_output(['magick',str(base/'ocean_ref.jpg'),'-resize','689x999!','-depth','8','rgb:-'])
a=math.radians(40.56)
def sample(x,y):
    i=int((((x*math.cos(a)+y*math.sin(a))/86072-.3538811)+.3500)/.008*689)
    j=int((39.457-(39.4566823+(y*math.cos(a)-x*math.sin(a))/111024))/.009*999)
    if i<0 or j<0 or i>=689 or j>=999:return 0
    k=(j*689+i)*3
    r,g,b=rgb[k:k+3]
    return int(33<g<153 and g-r>3 and g-b>3 and 2*g-r-b>13)
field=[[sample(x,y) for x in range(469,978)] for y in range(-120,299)]
rng=Random(235)
scores=[]
for y in range(5,len(field)-5):
    for x in range(5,len(field[0])-5):
        if not field[y][x]:continue
        score=sum(sum(row[x-2:x+3]) for row in field[y-2:y+3])
        if score>=11:scores.append((score+rng.random(),x+469,y-120))
out=[]
for score,x,y in sorted(scores,reverse=True):
    r=round(min(4,(score/25)**.5*3.1),2)
    if all((x-u)**2+(y-v)**2>(r+w)**2*.81 for u,v,w in out):out.append([x,y,r])
(base/'ocean_canopy.json').write_text(json.dumps(out))
print(len(out),'potential crowns')
