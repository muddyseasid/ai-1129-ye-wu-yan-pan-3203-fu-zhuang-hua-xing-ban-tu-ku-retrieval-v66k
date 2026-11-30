from hashlib import sha256
from json import dumps, loads
from pathlib import Path
from typing import Any

from .proofing_schedule.service import run as schedule_run

SCHEDULE_DATA = Path(__file__).resolve().parents[2] / 'sample_data' / 'schedules.json'


def schedule_cases() -> dict[str, dict[str, Any]]:
    return loads(SCHEDULE_DATA.read_text(encoding='utf-8'))


def run_id_of(batch: dict) -> str:
    encoded = dumps(batch, sort_keys=True, ensure_ascii=False, allow_nan=False)
    return sha256(encoded.encode()).hexdigest()[:16]


def schedule_execute(batch: dict) -> dict:
    outcome = schedule_run(batch)
    return {
        'run_id': run_id_of(batch),
        'case': batch.get('name', '现场排程批次'),
        'season': outcome.get('season'),
        'as_of': outcome['as_of'],
        'summary': outcome['summary'],
        'arranged': outcome['arranged'],
        'held': outcome['held'],
        'frozen': outcome['frozen'],
        'ledger': outcome['ledger'],
        'ledger_warnings': outcome['ledger_warnings'],
    }


def schedule_replay(case_key: str) -> dict:
    samples = schedule_cases()
    if case_key not in samples:
        raise KeyError(case_key)
    return schedule_execute(samples[case_key])
