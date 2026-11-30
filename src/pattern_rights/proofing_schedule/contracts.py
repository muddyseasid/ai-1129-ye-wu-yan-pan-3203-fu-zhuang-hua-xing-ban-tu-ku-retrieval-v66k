from dataclasses import dataclass
from datetime import date, datetime
from math import isfinite

from ..territory_rights.contracts import UsageLicense


@dataclass(frozen=True)
class QuotaLicense(UsageLicense):
    quota_meters: float

    @classmethod
    def parse(cls, row):
        base = UsageLicense.parse(row)
        return cls(
            base.key,
            base.pattern,
            base.revision,
            base.signed,
            base.from_date,
            base.until_date,
            base.regions,
            base.channels,
            base.royalties,
            validate_quota(row.get('quota_meters')),
        )


@dataclass(frozen=True)
class ProofingOrder:
    work_id: str
    query: str
    proof_deadline: date
    volume_meters: float
    brief: dict

    @classmethod
    def parse(cls, row):
        if not isinstance(row, dict):
            raise ValueError('打样单据必须为 JSON 对象')
        return cls(
            validate_work_id(row.get('work_id')),
            validate_query(row.get('query')),
            validate_deadline(row.get('proof_deadline')),
            validate_volume(row.get('volume_meters')),
            validate_brief(row.get('brief')),
        )


@dataclass(frozen=True)
class DispatchedOrder:
    work_id: str
    pattern: str
    revision: int
    license: str
    volume_meters: float
    dispatched_at: datetime

    @classmethod
    def parse(cls, row):
        if not isinstance(row, dict):
            raise ValueError('已发布台账记录必须为 JSON 对象')
        return cls(
            validate_work_id(row.get('work_id')),
            validate_work_id(row.get('pattern')),
            validate_revision(row.get('revision')),
            validate_work_id(row.get('license')),
            validate_volume(row.get('volume_meters')),
            validate_dispatched_at(row.get('dispatched_at')),
        )


def validate_work_id(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('订单编号缺失或取值无效')
    return value.strip()


def validate_query(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 500:
        raise ValueError('花型检索词缺失或取值无效')
    return value.strip()


def validate_deadline(value):
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError) as error:
        raise ValueError('打样截止日不是有效日期格式') from error


def validate_volume(value):
    if type(value) not in (int, float) or not isfinite(value) or value <= 0:
        raise ValueError('订单用量（米）缺失或取值无效')
    return float(value)


def validate_brief(value):
    if not isinstance(value, dict):
        raise ValueError('订单采办单 brief 缺失或取值无效')
    return value


def validate_revision(value):
    if type(value) is not int or value <= 0:
        raise ValueError('已发布版次缺失或取值无效')
    return value


def validate_dispatched_at(value):
    try:
        value = datetime.fromisoformat(value)
    except (TypeError, ValueError) as error:
        raise ValueError('发布布厂时点不是有效日期格式') from error
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError('发布布厂时点缺失时区')
    return value


def validate_quota(value):
    if type(value) not in (int, float) or not isfinite(value) or value <= 0:
        raise ValueError('授权共享额度（米）缺失或取值无效')
    return float(value)
