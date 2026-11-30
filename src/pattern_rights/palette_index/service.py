from .postings import evaluate


def run(case: dict, prior: dict) -> dict:
    if "motif_brief" not in prior:
        raise ValueError("缺少前置结果 motif_brief")
    if "pattern_versions" not in prior:
        raise ValueError("缺少前置结果 pattern_versions")
    return evaluate(case, prior["motif_brief"], prior["pattern_versions"])
