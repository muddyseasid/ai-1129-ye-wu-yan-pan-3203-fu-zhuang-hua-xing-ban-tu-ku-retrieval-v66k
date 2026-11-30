from datetime import date

from ..pipeline import execute
from .contracts import DispatchedOrder, ProofingOrder
from .ledger import LicensePool

SCHEDULED = 'SCHEDULED'
HELD = 'HELD'
FROZEN = 'DISPATCHED_FROZEN'


def order_case(batch, order):
    """把同季批次中的一张单还原成检索流水线可消费的单据形状。"""
    return {
        'name': order.work_id,
        'query': order.query,
        'aliases': batch.get('aliases', {}),
        'brief': order.brief,
        'patterns': batch['patterns'],
        'licenses': batch['licenses'],
    }


def option_licenses(candidate):
    """一张候选版次在所有销售组合上引用的授权号（同单内去重，只扣一次额度）。"""
    return list(dict.fromkeys(cover['right'] for cover in candidate['cover']))


def build_options(batch, order):
    """复用六阶段检索：只有覆盖整段销售期且过色差/成本的版次才会成为可排选项。"""
    report = execute(order_case(batch, order))
    options = []
    for candidate in report['results']:
        options.append({
            'pattern': candidate['id'],
            'revision': candidate['revision'],
            'title': candidate['title'],
            'family': candidate['family'],
            'score': candidate['score'],
            'licenses': option_licenses(candidate),
            'cover': candidate['cover'],
            'upper_price': candidate['upper_price'],
        })
    return options, report


def protection_map(option_table, pool, start):
    """前瞻：某授权是某张后续单的唯一可用授权时，标记为受保护（先接单不得挤占）。"""
    protected = set()
    witnesses = {}
    for idx in range(start + 1, len(option_table)):
        feasible = [opt for opt in option_table[idx]['options']
                    if pool.can_book(opt['licenses'], option_table[idx]['order'].volume_meters)]
        sole = set()
        for opt in feasible:
            if len(feasible) == 1:
                sole.update(opt['licenses'])
        for key in sole:
            protected.add(key)
            witnesses.setdefault(key, option_table[idx]['order'].work_id)
    return protected, witnesses


def evaluate(batch):
    as_of = date.fromisoformat(batch['as_of'][:10])
    orders = [ProofingOrder.parse(row) for row in batch['orders']]
    if len({order.work_id for order in orders}) != len(orders):
        raise ValueError('同季批次内订单号重复')

    pool = LicensePool(batch['licenses'], as_of)
    frozen, frozen_issues = [], []
    for index, raw in enumerate(batch.get('dispatched', [])):
        try:
            record = DispatchedOrder.parse(raw)
        except ValueError as problem:
            frozen_issues.append({'row': index, 'status': 'BAD_DISPATCH_RECORD', 'detail': str(problem)})
            continue
        # 已发布给布厂的单保留原版与授权占用，授权即便失效也不回收
        if record.license in pool.quota:
            pool.book([record.license], record.volume_meters)
        else:
            # 失效授权上的历史占用仍登记在案，但不进入当前可分配池
            pool.used[record.license] += record.volume_meters
        frozen.append({'work_id': record.work_id, 'pattern': record.pattern, 'revision': record.revision,
                       'license': record.license, 'volume_meters': record.volume_meters,
                       'dispatched_at': record.dispatched_at.isoformat(), 'status': FROZEN})

    # 紧迫度优先：打样截止日升序，同日按订单号稳定排序
    sequence = sorted(orders, key=lambda order: (order.proof_deadline, order.work_id))
    option_table = []
    placements = []
    for order in sequence:
        options, report = build_options(batch, order)
        option_table.append({'order': order, 'options': options, 'report': report})

    for pos, entry in enumerate(option_table):
        order = entry['order']
        volume = order.volume_meters
        options = entry['options']
        if not options:
            placements.append(hold(order, 'NO_USABLE_VERSION',
                                   detail='没有覆盖整段销售期并通过色差与成本裁决的版次',
                                   report=entry['report']))
            continue

        protected, witnesses = protection_map(option_table, pool, pos)
        ranked = sorted(options, key=lambda opt: (-opt['score'], opt['pattern']))
        feasible = [opt for opt in ranked if pool.can_book(opt['licenses'], volume)]
        if not feasible:
            placements.append(hold(order, 'QUOTA_EXHAUSTED',
                                   detail='可用版次的授权共享额度均不足以承接本单用量',
                                   options=ranked, report=entry['report']))
            continue

        open_options = [opt for opt in feasible if not any(key in protected for key in opt['licenses'])]
        if open_options:
            chosen = open_options[0]
            pool.book(chosen['licenses'], volume)
            placements.append(place(order, chosen, volume, pool, entry['report']))
            continue

        # 所有可行版次都压在受保护授权上：紧迫单自身也无替代时才允许占用唯一通道
        if len(feasible) == 1:
            chosen = feasible[0]
            pool.book(chosen['licenses'], volume)
            placements.append(place(order, chosen, volume, pool, entry['report'],
                                    override={'protected_licenses': sorted(protected),
                                              'witness': witnesses.get(chosen['licenses'][0])}))
        else:
            blocked = sorted({key for opt in feasible for key in opt['licenses'] if key in protected})
            placements.append(hold(order, 'QUOTA_PROTECTED',
                                   detail='可行授权是后续单的唯一可用授权，暂缓以待重排',
                                   options=ranked, blocked=blocked,
                                   witnesses={key: witnesses[key] for key in blocked if key in witnesses},
                                   report=entry['report']))

    arranged = [item for item in placements if item['status'] == SCHEDULED]
    held = [item for item in placements if item['status'] == HELD]
    return {
        'season': batch.get('season'),
        'as_of': batch['as_of'],
        'arranged': arranged,
        'held': held,
        'frozen': frozen,
        'ledger': pool.snapshot(),
        'ledger_warnings': [*pool.bad_licenses, *frozen_issues],
        'summary': {
            'order_count': len(orders),
            'arranged_count': len(arranged),
            'held_count': len(held),
            'frozen_count': len(frozen),
            'status': 'ALL_SCHEDULED' if not held else 'HOLDING_FOR_RERUN',
        },
    }


def place(order, chosen, volume, pool, report, override=None):
    item = {
        'work_id': order.work_id,
        'status': SCHEDULED,
        'proof_deadline': order.proof_deadline.isoformat(),
        'volume_meters': volume,
        'pattern': chosen['pattern'],
        'revision': chosen['revision'],
        'title': chosen['title'],
        'licenses': chosen['licenses'],
        'cover': chosen['cover'],
        'upper_price': chosen['upper_price'],
        'score': chosen['score'],
        'remaining_after_book': {key: pool.available(key) for key in chosen['licenses']},
        'evidence_run_id': report['run_id'],
    }
    if override:
        item['urgent_override'] = override
    return item


def hold(order, reason, detail=None, options=None, blocked=None, witnesses=None, report=None):
    item = {
        'work_id': order.work_id,
        'status': HELD,
        'proof_deadline': order.proof_deadline.isoformat(),
        'volume_meters': order.volume_meters,
        'reason': reason,
    }
    if detail:
        item['detail'] = detail
    if options is not None:
        item['considered'] = [
            {'pattern': opt['pattern'], 'revision': opt['revision'], 'licenses': opt['licenses'],
             'score': opt['score']} for opt in options
        ]
    if blocked is not None:
        item['blocked_licenses'] = blocked
    if witnesses:
        item['protection_witnesses'] = witnesses
    if report is not None:
        item['evidence_run_id'] = report['run_id']
    return item
