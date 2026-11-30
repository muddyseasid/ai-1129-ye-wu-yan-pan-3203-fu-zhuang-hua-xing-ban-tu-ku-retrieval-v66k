from re import findall, fullmatch
from unicodedata import normalize

from .contracts import PatternBrief


def parse_swatch(value):
    if not isinstance(value,str) or not fullmatch(r"#[0-9a-fA-F]{6}",value):
        raise ValueError("颜色须为六位 sRGB 十六进制")
    return [int(value[index:index+2],16) for index in (1,3,5)]


def evaluate(case):
    request=PatternBrief.parse(case["brief"])
    if request.print_from >= request.print_until:
        raise ValueError("投产至销售的区间无有效日期")
    if request.print_from < request.as_of.date():
        raise ValueError("投产日期不能早于采办日")
    if not request.regions or not request.channels:
        raise ValueError("区域及销售渠道均须明确")
    query=case["query"]
    if not isinstance(query,str) or len(query)>400:
        raise ValueError("花型检索词不合法")
    tokens=findall(r"[a-z0-9-]+|[\u3400-\u9fff]+",normalize("NFKC",query).casefold())
    return {"id":request.work_id,"as_of":request.as_of.isoformat(),"print_from":request.print_from.isoformat(),
            "print_until":request.print_until.isoformat(),"regions":list(request.regions),"channels":list(request.channels),
            "palette":[parse_swatch(sample) for sample in case["brief"]["swatches"]], "terms":list(dict.fromkeys(tokens)),
            "maximum_delta":request.maximum_delta,"budget_yuan_per_meter":request.budget}
