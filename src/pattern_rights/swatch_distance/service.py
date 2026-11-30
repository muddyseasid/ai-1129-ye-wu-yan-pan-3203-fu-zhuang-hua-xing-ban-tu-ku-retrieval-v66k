from .color_difference import evaluate


def run(case: dict, prior: dict) -> dict:
    if "motif_brief" not in prior:
        raise ValueError("缺少前置结果 motif_brief")
    if "territory_rights" not in prior:
        raise ValueError("缺少前置结果 territory_rights")
    return evaluate(case, prior["motif_brief"], prior["territory_rights"])
