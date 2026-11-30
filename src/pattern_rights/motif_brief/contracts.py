from dataclasses import dataclass
from datetime import date, datetime
from math import isfinite


@dataclass(frozen=True)
class PatternBrief:
    work_id: str
    as_of: datetime
    print_from: date
    print_until: date
    regions: tuple[str, ...]
    channels: tuple[str, ...]
    maximum_delta: int
    budget: float

    @classmethod
    def parse(cls, row):
        if not isinstance(row, dict):
            raise ValueError("业务单据必须为 JSON 对象")
        return cls(
            validate_work_id(row.get("work_id")),
            validate_as_of(row.get("as_of")),
            validate_print_from(row.get("print_from")),
            validate_print_until(row.get("print_until")),
            validate_regions(row.get("regions")),
            validate_channels(row.get("channels")),
            validate_maximum_delta(row.get("maximum_delta")),
            validate_budget(row.get("budget")),
        )


def validate_work_id(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("开发订单号缺失或取值无效")
    return value.strip()


def validate_as_of(value):
    try:
        value = datetime.fromisoformat(value)
    except (TypeError, ValueError) as error:
        raise ValueError("查询冻结时点不是有效日期格式") from error
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("查询冻结时点缺失或取值无效")
    return value


def validate_print_from(value):
    try:
        value = date.fromisoformat(value)
    except (TypeError, ValueError) as error:
        raise ValueError("开始投产日期不是有效日期格式") from error
    if not isinstance(value, date):
        raise ValueError("开始投产日期缺失或取值无效")
    return value


def validate_print_until(value):
    try:
        value = date.fromisoformat(value)
    except (TypeError, ValueError) as error:
        raise ValueError("最后销售日期的次日不是有效日期格式") from error
    if not isinstance(value, date):
        raise ValueError("最后销售日期的次日缺失或取值无效")
    return value


def validate_regions(value):
    if not isinstance(value, list) or any(not isinstance(term, str) or not term.strip() for term in value):
        raise ValueError("销售区域缺失或取值无效")
    return tuple(dict.fromkeys(tag.strip() for tag in value))


def validate_channels(value):
    if not isinstance(value, list) or any(not isinstance(term, str) or not term.strip() for term in value):
        raise ValueError("销售渠道缺失或取值无效")
    return tuple(dict.fromkeys(tag.strip() for tag in value))


def validate_maximum_delta(value):
    if type(value) is not int or value <= 0:
        raise ValueError("色差容限缺失或取值无效")
    return value


def validate_budget(value):
    if type(value) not in (int, float) or not isfinite(value) or value < 0:
        raise ValueError("每米成本限制缺失或取值无效")
    return float(value)
