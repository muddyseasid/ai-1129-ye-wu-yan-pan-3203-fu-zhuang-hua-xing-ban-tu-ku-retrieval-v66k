from colorsys import rgb_to_hsv
from collections import Counter
from unicodedata import normalize

from .contracts import MotifIndexKey


def hue_class(rgb):
    r,g,b=(channel/255 for channel in rgb)
    hue,saturation,value=rgb_to_hsv(r,g,b)
    return 8 if saturation<.15 or value<.1 else int(hue*8)%8


def swatch_rgb(hex_color):
    if len(hex_color)!=7 or hex_color[0]!="#":
        raise ValueError("色卡长度错误")
    return tuple(int(hex_color[index:index+2],16) for index in (1,3,5))


def fused(rows):
    term_ranks={value: rank for rank,value in enumerate(sorted({row["text_hit"] for row in rows},reverse=True),1)}
    hue_ranks={value: rank for rank,value in enumerate(sorted({row["palette_hit"] for row in rows},reverse=True),1)}
    return {row["id"]:1/(10+term_ranks[row["text_hit"]])+1/(10+hue_ranks[row["palette_hit"]]) for row in rows}


def evaluate(case,request,patterns):
    aliases=case.get("aliases",{})
    asked={alt for term in request["terms"] for alt in (term,*aliases.get(term,[]))}
    palette=Counter(map(hue_class,request["palette"]))
    rows=[]
    for raw in patterns["current"]:
        entry=MotifIndexKey.parse(raw)
        vocabulary=normalize("NFKC"," ".join((entry.title,entry.description,entry.design_family,*entry.keywords))).casefold()
        matches=sorted(term for term in asked if term in vocabulary)
        colors=Counter(hue_class(swatch_rgb(swatch)) for swatch in entry.swatches)
        overlap=sum((palette & colors).values())
        if asked and not matches:
            continue
        if not asked and not overlap:
            continue
        rows.append({"id":entry.id,"title":entry.title,"text_terms":matches,"text_hit":len(matches),"palette_hit":overlap,
                     "rgb":[list(swatch_rgb(swatch)) for swatch in entry.swatches]})
    scores=fused(rows)
    return {"candidates":[item | {"recall":scores[item["id"]]} for item in rows],"expanded_terms":sorted(asked)}
