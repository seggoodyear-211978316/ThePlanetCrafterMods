#!/usr/bin/env python3
"""
Claude's working helper from the Planet Crafter save sessions (shared copy).
Nothing hidden: this is the small module I imported in most of my checks.

  load(path)          -> list of positioned objects (adds _p = (x,y,z) and _ln = line number)
  overlap(a, b, tol)  -> True if the rough 'real-size' boxes of two pieces intersect
  HALF                -> half-extents I assumed per piece type (foundation 6x6x5, pod 8x8x6, ...)
  reg(d)              -> True if a piece is inside the Skeo deck area I used (x -1175..-1050, z 3160..3390)
  gaps(N, planet, S)  -> deck cells of reference set S that a planet is missing

Caveats: the boxes are rough (they ignore rotation and treat angles as squares), and with your
collision-bypass placement tool overlaps are often intentional. Exact same-spot duplicates and
near-twins are the checks that matter; PlanetCrafter_Checks.py does those properly.
"""
import json,collections,math,sys
names={-1140328421:'Prime',-486276833:'Humble',-440810600:'Skeo',-1016990411:'Selenea',110910045:'Toxicity',1775452509:'Magnetaris',-1291310150:'Aqualis'}
def load(f):
    t=open(f,encoding='utf-8-sig',errors='ignore').read().replace('\r\n','\n').replace('\r','\n').split('\n')
    o=[]
    for i,l in enumerate(t,1):
        s=l.strip().rstrip('|')
        if s.startswith('{') and '"gId"' in s:
            try:d=json.loads(s); d['_ln']=i
            except: continue
            if d.get('pos'): d['_p']=tuple(map(float,d['pos'].split(','))); o.append(d)
    return o
HALF={'Foundation':(3,2.5,3),'FoundationAngle':(3,2.5,3),'FoundationSlope':(3,2.5,3),
 'pod':(4,3,4),'podAngle':(4,3,4),'Pod4x':(4,3,4),'InteriorStairs1':(4,3,4),'Pod9xB':(12,3,12),'Pod9xC':(12,3,12),
 'Stairs':(3,3,3),'Ladder':(0.6,3,0.6),'Teleporter1':(1.5,1.5,1.5),'Fence':(1.5,1.5,1.5)}
def box(d):
    hx,hy,hz=HALF.get(d['gId'],(1.5,1.5,1.5)); x,y,z=d['_p']; return (x-hx,x+hx,y-hy,y+hy,z-hz,z+hz)
def overlap(a,b,tol=0.3):
    A,B=box(a),box(b)
    return all(min(A[i+1],B[i+1])-max(A[i],B[i])>tol for i in (0,2,4))
reg=lambda d:-1175<=d['_p'][0]<=-1050 and 3160<=d['_p'][2]<=3390 and -1105<=d['_p'][1]<=-1060
def gaps(N,planet,S):
    F=[d for d in N if d.get('planet')==planet and d['gId'].startswith('Foundation') and reg(d)]
    out=[]
    for m in S:
        if any(m['gId']==c['gId'] and math.dist(m['_p'],c['_p'])<0.3 for c in F): continue
        if any(abs(c['_p'][1]-m['_p'][1])<0.6 and math.hypot(c['_p'][0]-m['_p'][0],c['_p'][2]-m['_p'][2])<2.5 for c in F): continue
        out.append(m)
    return out
