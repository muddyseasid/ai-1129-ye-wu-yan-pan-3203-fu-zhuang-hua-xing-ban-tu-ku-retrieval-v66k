from .docket import evaluate


def run(case: dict, prior: dict) -> dict:
    if "motif_brief" not in prior:
        raise ValueError("缺少前置结果 motif_brief")
    if "pattern_versions" not in prior:
        raise ValueError("缺少前置结果 pattern_versions")
    if "palette_index" not in prior:
        raise ValueError("缺少前置结果 palette_index")
    if "territory_rights" not in prior:
        raise ValueError("缺少前置结果 territory_rights")
    if "swatch_distance" not in prior:
        raise ValueError("缺少前置结果 swatch_distance")
    return evaluate(case, prior["motif_brief"], prior["pattern_versions"], prior["palette_index"], prior["territory_rights"], prior["swatch_distance"])
