from .contracts import RankablePattern


def score(row, budget, delta_limit):
    ready=RankablePattern.parse(row)
    visual=row["mean_delta_e"]
    contrast=max(0,1-visual/delta_limit) if visual is not None else .5
    saving=max(0,1-ready.upper_price/budget) if budget else 0
    utility=.55*contrast+.25*min(1,ready.recall*5.5)+.15*saving+.05*(not ready.redrawing)
    return row | {"score":round(utility,8),"color_component":round(contrast,8),
                  "next_step":"向布厂索取色布和授权复印件"}


def evaluate(case,brief,archive,recall,limits,matching):
    order=sorted([score(row,brief["budget_yuan_per_meter"],brief["maximum_delta"]) for row in matching["matches"]],
                 key=lambda row:(-row["score"],row["upper_price"],row["id"]))
    candidates=[]
    repeats=[]
    families=set()
    for row in order:
        if row["family"] in families:
            repeats.append({"id":row["id"],"status":"DUPLICATE_DESIGN_FAMILY","family":row["family"]})
        else:
            families.add(row["family"])
            candidates.append(row)
    recalls=len(recall["candidates"])
    denied_designs = sum("id" in issue for issue in limits["rejects"])
    if recalls != denied_designs+len(matching["rejects"])+len(order):
        raise ValueError("授权和色卡裁决账不一致")
    return {"results":candidates,"rejects":[*archive["rejects"],*limits["rejects"],*matching["rejects"],*repeats],
            "summary":{"market_scope":limits["scope_count"],"recall_count":recalls,"diverse_designs":len(candidates),
                       "status":"REVIEW_FOR_SAMPLING" if candidates else "REQUEST_NEW_DESIGN"}}
