from dataclasses import dataclass
from datetime import date, datetime
from math import isfinite


@dataclass(frozen=True)
class UsageLicense:
    key: str
    pattern: str
    revision: int
    signed: datetime
    from_date: date
    until_date: date
    regions: tuple[str, ...]
    channels: tuple[str, ...]
    royalties: float

    @classmethod
    def parse(cls, row):
        if not isinstance(row, dict):
            raise ValueError("业务单据必须为 JSON 对象")
        return cls(
            validate_key(row.get("key")),
            validate_pattern(row.get("pattern")),
            validate_revision(row.get("revision")),
            validate_signed(row.get("signed")),
            validate_from_date(row.get("from_date")),
            validate_until_date(row.get("until_date")),
            validate_regions(row.get("regions")),
            validate_channels(row.get("channels")),
            validate_royalties(row.get("royalties")),
        )


def validate_key(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("授权记录号缺失或取值无效")
    return value.strip()


def validate_pattern(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("授权花型编号缺失或取值无效")
    return value.strip()


def validate_revision(value):
    if type(value) is not int or value <= 0:
        raise ValueError("授权图样版次缺失或取值无效")
    return value


def validate_signed(value):
    try:
        value = datetime.fromisoformat(value)
    except (TypeError, ValueError) as error:
        raise ValueError("授权签章时点不是有效日期格式") from error
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("授权签章时点缺失或取值无效")
    return value


def validate_from_date(value):
    try:
        value = date.fromisoformat(value)
    except (TypeError, ValueError) as error:
        raise ValueError("许可起日不是有效日期格式") from error
    if not isinstance(value, date):
        raise ValueError("许可起日缺失或取值无效")
    return value


def validate_until_date(value):
    try:
        value = date.fromisoformat(value)
    except (TypeError, ValueError) as error:
        raise ValueError("许可终日的次日不是有效日期格式") from error
    if not isinstance(value, date):
        raise ValueError("许可终日的次日缺失或取值无效")
    return value


def validate_regions(value):
    if not isinstance(value, list) or any(not isinstance(term, str) or not term.strip() for term in value):
        raise ValueError("授权地区缺失或取值无效")
    return tuple(dict.fromkeys(tag.strip() for tag in value))


def validate_channels(value):
    if not isinstance(value, list) or any(not isinstance(term, str) or not term.strip() for term in value):
        raise ValueError("授权渠道缺失或取值无效")
    return tuple(dict.fromkeys(tag.strip() for tag in value))


def validate_royalties(value):
    if type(value) not in (int, float) or not isfinite(value) or value < 0:
        raise ValueError("每米授权附费缺失或取值无效")
    return float(value)
