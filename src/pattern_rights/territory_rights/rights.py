from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP

from .contracts import UsageLicense


def supports(license, left, right, region, channel):
    return (license.from_date <= left and license.until_date >= right
            and region in license.regions and channel in license.channels)


def evaluate(case, request, library, recall):
    cutoff=datetime.fromisoformat(request["as_of"])
    first,last=[date.fromisoformat(request[label]) for label in ("print_from","print_until")]
    portfolio={entry["id"]:entry for entry in library["current"]}
    scopes=[(region,channel) for region in request["regions"] for channel in request["channels"]]
    rights=[]
    licensed,rejected=[],[]
    for index, raw in enumerate(case["licenses"]):
        try:
            right=UsageLicense.parse(raw)
            if right.from_date >= right.until_date or not right.regions or not right.channels:
                raise ValueError("授权区间、渠道或地域为空")
        except ValueError as problem:
            rejected.append({"row":index,"status":"BAD_LICENSE","detail":str(problem)})
            continue
        if right.signed <= cutoff:
            rights.append(right)
    for fit in recall["candidates"]:
        design=portfolio[fit["id"]]
        valid=[right for right in rights if right.pattern==design["id"] and right.revision==design["revision"]]
        covers=[]
        for region,channel in scopes:
            complete=sorted([right for right in valid if supports(right,first,last,region,channel)],key=lambda row:(row.royalties,row.key))
            if complete:
                covers.append({"region":region,"channel":channel,"right":complete[0].key,"fee":complete[0].royalties})
        if len(covers)!=len(scopes):
            certified={(row["region"],row["channel"]) for row in covers}
            rejected.append({"id":design["id"],"status":"LICENSE_GAP","uncovered":[[r,c] for r,c in scopes if (r,c) not in certified]})
        else:
            total=Decimal(str(design["price"]))+max(Decimal(str(row["fee"])) for row in covers)
            cost=total.quantize(Decimal("0.01"),rounding=ROUND_HALF_UP)
            if cost>Decimal(str(request["budget_yuan_per_meter"])):
                rejected.append({"id":design["id"],"status":"OVER_COST_LIMIT","upper_price":float(cost)})
            else:
                licensed.append(fit | {"revision":design["revision"],"cover":covers,"upper_price":float(cost),
                                       "family":design["design_family"],"redrawing":design["redrawing"]})
    return {"licensed":licensed,"rejects":rejected,"scope_count":len(scopes)}
