import json
from os import environ
from pathlib import Path
from subprocess import run
from sys import executable

from fastapi.testclient import TestClient

from pattern_rights.api import app
from pattern_rights.schedule_pipeline import schedule_cases, schedule_execute, schedule_replay

client = TestClient(app)


def test_schedule_replay_matches_live_batch_request():
    for case_key in ('normal', 'edge', 'empty'):
        response = client.get('/api/schedule/replay/' + case_key)
        assert response.status_code == 200
        report = response.json()
        assert report == client.post('/api/schedule/run', json=schedule_cases()[case_key]).json()
        assert report['run_id'] == schedule_replay(case_key)['run_id']
        # 本批订单要么排上、要么暂缓；已发布冻结单来自历史台账，不计入订单数
        assert len(report['arranged']) + len(report['held']) == report['summary']['order_count']
        # 每张单都能查到安排或暂缓理由
        assert all('status' in row for row in report['arranged'] + report['held'] + report['frozen'])
        assert all('reason' in row for row in report['held'])


def test_schedule_cases_lists_batches():
    rows = client.get('/api/schedule/cases').json()
    assert {row['key'] for row in rows} == {'normal', 'edge', 'empty'}
    assert all(row['orders'] >= 1 for row in rows)


def test_schedule_unknown_case_and_bad_batch_are_rejected():
    assert client.get('/api/schedule/replay/missing').status_code == 404
    bad = {'name': '缺字段批次', 'orders': []}
    assert client.post('/api/schedule/run', json=bad).status_code == 422


def test_schedule_cli_parity():
    process = run([executable, '-m', 'pattern_rights.cli', 'schedule', 'normal'], check=True,
                  capture_output=True, text=True,
                  env=environ | {'PYTHONPATH': str(Path(__file__).resolve().parents[1] / 'src')})
    assert json.loads(process.stdout) == client.get('/api/schedule/replay/normal').json()


def test_schedule_docs_and_openapi_expose_new_routes():
    docs = client.get('/docs').text
    assert '/api/schedule/replay/normal' in docs and '/api/schedule/run' in docs
    paths = client.get('/openapi.json').json()['paths']
    assert '/api/schedule/replay/{case_key}' in paths and '/api/schedule/run' in paths


def test_ledger_never_exceeds_quota_across_all_fixtures():
    for case_key in schedule_cases():
        report = schedule_replay(case_key)
        for key, row in report['ledger'].items():
            assert row['used_meters'] <= row['quota_meters'] + 1e-9
            assert row['remaining_meters'] >= -1e-9
    # 现场请求与回放共用同一确定性入口
    assert schedule_execute(schedule_cases()['edge'])['run_id'] == schedule_replay('edge')['run_id']
