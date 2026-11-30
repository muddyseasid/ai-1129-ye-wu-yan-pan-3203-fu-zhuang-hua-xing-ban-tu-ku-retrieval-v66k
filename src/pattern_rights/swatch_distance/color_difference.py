from functools import lru_cache
from math import dist

from .contracts import SwatchChoice


def lab(rgb):
    if len(rgb)!=3 or any(type(value) is not int or not 0<=value<=255 for value in rgb):
        raise ValueError("色族 RGB 三通道无效")
    srgb=[value/255 for value in rgb]
    red,green,blue=[value/12.92 if value<=.04045 else ((value+.055)/1.055)**2.4 for value in srgb]
    x=(.4124564*red+.3575761*green+.1804375*blue)/.95047
    y=.2126729*red+.7151522*green+.0721750*blue
    z=(.0193339*red+.1191920*green+.9503041*blue)/1.08883
    delta=6/29
    sx,sy,sz=[component**(1/3) if component > delta**3 else component / (3*delta**2) + 4/29 for component in (x,y,z)]
    return (116*sy-16,500*(sx-sy),200*(sy-sz))


def pair(request,palette):
    if len(request)>8 or len(palette)>8:
        raise ValueError("印花每次色卡配对不超过 8 色")
    one,two=list(map(lab,request)),list(map(lab,palette))
    if not one:
        return None,[]
    if len(one)>len(two):
        return None,[]
    distances=[[dist(left,right) for right in two] for left in one]

    @lru_cache(maxsize=None)
    def search(at,chosen):
        if at==len(one):
            return 0,()
        return min((value+remaining, (index,*sequence))
                   for index,value in enumerate(distances[at]) if not chosen & (1<<index)
                   for remaining,sequence in [search(at+1,chosen|(1<<index))])
    cost,assignment=search(0,0)
    return cost/len(one),[round(distances[index][alt],6) for index,alt in enumerate(assignment)]


def evaluate(case,request,authorized):
    results=[]; rejected=[]
    for row in authorized["licensed"]:
        swatches=SwatchChoice.parse(row)
        distance, components=pair(request["palette"],swatches.rgb)
        if (distance is None and request["palette"]) or (components and max(components)>request["maximum_delta"]):
            rejected.append({"id":swatches.id,"status":"PALETTE_MISMATCH","individual_delta_e":components})
            continue
        results.append(row | {"mean_delta_e":round(distance,6) if distance is not None else None,"individual_delta_e":components})
    return {"matches":results,"rejects":rejected}
