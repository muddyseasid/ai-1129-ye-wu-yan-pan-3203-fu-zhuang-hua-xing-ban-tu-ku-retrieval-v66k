from .register import evaluate


def run(case: dict, prior: dict) -> dict:
    if "motif_brief" not in prior:
        raise ValueError("缺少前置结果 motif_brief")
    return evaluate(case, prior["motif_brief"])
