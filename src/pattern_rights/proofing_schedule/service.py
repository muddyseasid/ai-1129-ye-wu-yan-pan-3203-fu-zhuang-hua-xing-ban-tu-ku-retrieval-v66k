from .planner import evaluate


def run(batch: dict) -> dict:
    for field in ('as_of', 'patterns', 'licenses', 'orders'):
        if field not in batch:
            raise ValueError(f'同季排程批次缺少字段：{field}')
    return evaluate(batch)
