from copy import deepcopy

import pytest

from pattern_rights.schedule_pipeline import schedule_execute, schedule_replay, run_id_of

from schedule_fixtures import find, scenario


def test_normal_batch_arranges_every_order_within_shared_quota():
    outcome = schedule_replay('normal')
    assert outcome['summary'] == {'order_count': 3, 'arranged_count': 3, 'held_count': 0,
                                  'frozen_count': 0, 'status': 'ALL_SCHEDULED'}
    # 截止日升序：越临近打样截止的单越先排
    deadlines = [row['proof_deadline'] for row in outcome['arranged']]
    assert deadlines == sorted(deadlines)
    # 每个市场共用同一授权，台账合计用量绝不超额
    for key, row in outcome['ledger'].items():
        assert row['used_meters'] <= row['quota_meters'] + 1e-9
        assert abs(row['used_meters'] + row['remaining_meters'] - row['quota_meters']) < 1e-9
    # SO-103 两个市场都落在 L211，同单只扣一次额度（900 而非 1800）
    so103 = find(outcome, 'SO-103')
    assert so103['licenses'] == ['L211']
    assert outcome['ledger']['L211']['used_meters'] == 900.0


def test_version_without_full_window_license_is_never_offered():
    sample = scenario('normal')
    # 把 L211 终日前移，使其无法覆盖 SO-103 的整段销售期
    sample['licenses'][1]['until_date'] = '2027-01-01'
    outcome = schedule_execute(sample)
    so103 = find(outcome, 'SO-103')
    # SO-103 还可走 L259（W-22），但任何排上的版次都不得引用被截短的 L211
    if so103['status'] == 'SCHEDULED':
        assert 'L211' not in so103['licenses']
    for row in outcome['arranged']:
        assert 'L211' not in row['licenses']


def test_urgent_order_with_no_alternative_consumes_protected_license():
    outcome = schedule_replay('edge')
    urgent = find(outcome, 'SO-201')
    later = find(outcome, 'SO-202')
    assert urgent['status'] == 'SCHEDULED'
    assert urgent['licenses'] == ['L208']
    # 系统记录了它挤占的是哪张后续单的唯一授权
    assert urgent['urgent_override']['witness'] == 'SO-202'
    # 后续单等不起但额度已被紧迫单耗尽，明确暂缓并保留原因
    assert later['status'] == 'HELD' and later['reason'] == 'QUOTA_EXHAUSTED'
    assert outcome['ledger']['L208']['remaining_meters'] == 100.0


def test_urgent_order_with_alternatives_yields_protected_license():
    sample = scenario('edge')
    # 两张门店单都同时拿到 W-17/L208 与 W-21/L211 两个可排选项
    sample['licenses'][1]['channels'] = ['门店', '直营电商']
    sample['licenses'][0]['quota_meters'] = 600.0   # L208 放得下任一单
    sample['licenses'][1]['quota_meters'] = 300.0   # L211 只放得下紧迫单的 300，放不下后续单 600
    sample['orders'][0]['volume_meters'] = 300.0    # 紧迫 SO-201：两个授权都放得下
    sample['orders'][1]['volume_meters'] = 600.0    # SO-202：只剩 L208 一条通道
    outcome = schedule_execute(sample)
    urgent, later = find(outcome, 'SO-201'), find(outcome, 'SO-202')
    # 紧迫单让出受保护的 L208，改走自己的替代授权 L211
    assert urgent['status'] == 'SCHEDULED'
    assert 'L208' not in urgent['licenses'] and 'L211' in urgent['licenses']
    # 后续单的唯一授权被保留下来承接它
    assert later['status'] == 'SCHEDULED' and later['licenses'] == ['L208']
    assert outcome['ledger']['L208']['used_meters'] == 600.0


def test_quota_exhausted_holds_with_reasons_and_considered_options():
    sample = scenario('normal')
    # SO-101 可行版次为 W-17/L208(1000) 与 W-21/L211(1200)，2000 米超出两者额度
    sample['orders'][0]['volume_meters'] = 2000.0
    outcome = schedule_execute(sample)
    held = [row for row in outcome['held'] if row['work_id'] == 'SO-101']
    assert held and held[0]['reason'] == 'QUOTA_EXHAUSTED'
    assert held[0]['considered'] and len(held[0]['considered']) >= 2
    # 被暂缓的单不占用任何额度
    assert outcome['ledger']['L208']['used_meters'] == 0.0


def test_expired_license_is_recomputed_but_dispatched_order_is_frozen():
    outcome = schedule_replay('empty')
    # 已发布给布厂的单保留原版与授权占用
    frozen = find(outcome, 'SO-300')
    assert frozen['status'] == 'DISPATCHED_FROZEN'
    assert frozen['license'] == 'L208' and frozen['volume_meters'] == 300.0
    # 失效授权登记告警，且不再进入可分配池
    assert any(w['status'] == 'LICENSE_EXPIRED' and w['key'] == 'L208'
               for w in outcome['ledger_warnings'])
    assert 'L208' not in outcome['ledger']
    # 未发的单因授权失效、无覆盖整段销售期的版次而暂缓
    for work_id in ('SO-301', 'SO-302'):
        held = find(outcome, work_id)
        assert held['status'] == 'HELD' and held['reason'] == 'NO_USABLE_VERSION'


def test_rerun_same_batch_is_idempotent_and_does_not_double_book():
    first = schedule_replay('normal')
    second = schedule_replay('normal')
    assert first['run_id'] == second['run_id']
    assert first['arranged'] == second['arranged']
    assert first['ledger'] == second['ledger']
    # 用同一批次再跑一次现场请求，额度不会翻倍
    sample = scenario('normal')
    again = schedule_execute(deepcopy(sample))
    assert again['run_id'] == run_id_of(sample)
    for key, row in again['ledger'].items():
        assert row['used_meters'] <= row['quota_meters'] + 1e-9


def test_frozen_dispatched_occupancy_is_respected_on_rerun():
    sample = scenario('normal')
    sample['dispatched'] = [{
        'work_id': 'SO-900', 'pattern': 'W-17', 'revision': 2, 'license': 'L208',
        'volume_meters': 800.0, 'dispatched_at': '2026-11-26T09:00:00+08:00',
    }]
    outcome = schedule_execute(sample)
    # 历史占用 800 入账，SO-101 需要 700，L208 仅剩 200，应改走 L211 或暂缓
    assert outcome['ledger']['L208']['used_meters'] == 800.0 + next(
        (a['volume_meters'] for a in outcome['arranged'] if 'L208' in a['licenses']), 0.0)
    assert any(f['work_id'] == 'SO-900' and f['status'] == 'DISPATCHED_FROZEN'
               for f in outcome['frozen'])


def test_fractional_volumes_keep_full_ledger_precision():
    sample = scenario('normal')
    for order in sample['orders']:
        order['volume_meters'] = 0.1
    outcome = schedule_execute(sample)
    # 小数量级用量不得被台账四舍五入成 0；L259 承接 SO-102 与 SO-103 共 0.2 米
    assert outcome['ledger']['L259']['used_meters'] == pytest.approx(0.2)
    assert outcome['ledger']['L259']['remaining_meters'] == pytest.approx(599.8)
    for row in outcome['ledger'].values():
        assert row['used_meters'] == pytest.approx(row['quota_meters'] - row['remaining_meters'])


def test_duplicate_work_id_is_rejected():
    sample = scenario('normal')
    sample['orders'][1]['work_id'] = sample['orders'][0]['work_id']
    try:
        schedule_execute(sample)
    except ValueError as error:
        assert '重复' in str(error)
    else:
        raise AssertionError('重复订单号必须被拒绝')


def test_malformed_license_and_dispatch_records_are_quarantined():
    sample = scenario('normal')
    sample['licenses'].append({'key': '裂页授权'})
    sample['dispatched'] = [{'work_id': 'BAD'}]
    outcome = schedule_execute(sample)
    statuses = {w['status'] for w in outcome['ledger_warnings']}
    assert 'BAD_LICENSE' in statuses and 'BAD_DISPATCH_RECORD' in statuses
    # 坏数据不影响其余订单正常排程
    assert outcome['summary']['arranged_count'] == 3


def test_every_held_order_explains_itself_and_every_scheduled_order_keeps_evidence():
    outcome = schedule_replay('edge')
    for row in outcome['held']:
        assert row['reason'] and row['detail'] and 'evidence_run_id' in row
    for row in outcome['arranged']:
        assert {'pattern', 'revision', 'licenses', 'cover', 'evidence_run_id'} <= set(row)
        assert row['proof_deadline'] <= '2026-12-31'
