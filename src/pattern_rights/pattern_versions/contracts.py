from dataclasses import dataclass
from datetime import datetime
from math import isfinite


@dataclass(frozen=True)
class MotifRevision:
    id: str
    title: str
    revision: int
    listed: datetime
    approved: datetime
    retired: bool
    tags: tuple[str, ...]
    swatches: tuple[str, ...]
    price: float

    @classmethod
    def parse(cls, row):
        if not isinstance(row, dict):
            raise ValueError("业务单据必须为 JSON 对象")
        return cls(
            validate_id(row.get("id")),
            validate_title(row.get("title")),
            validate_revision(row.get("revision")),
            validate_listed(row.get("listed")),
            validate_approved(row.get("approved")),
            validate_retired(row.get("retired")),
            validate_tags(row.get("tags")),
            validate_swatches(row.get("swatches")),
            validate_price(row.get("price")),
        )


def validate_id(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("花型主键缺失或取值无效")
    return value.strip()


def validate_title(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("花型说明名缺失或取值无效")
    return value.strip()


def validate_revision(value):
    if type(value) is not int or value <= 0:
        raise ValueError("图样版次缺失或取值无效")
    return value


def validate_listed(value):
    try:
        value = datetime.fromisoformat(value)
    except (TypeError, ValueError) as error:
        raise ValueError("录入时间不是有效日期格式") from error
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("录入时间缺失或取值无效")
    return value


def validate_approved(value):
    try:
        value = datetime.fromisoformat(value)
    except (TypeError, ValueError) as error:
        raise ValueError("设计核准时间不是有效日期格式") from error
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("设计核准时间缺失或取值无效")
    return value


def validate_retired(value):
    if type(value) is not bool:
        raise ValueError("花型是否下架缺失或取值无效")
    return value


def validate_tags(value):
    if not isinstance(value, list) or any(not isinstance(term, str) or not term.strip() for term in value):
        raise ValueError("主题标签缺失或取值无效")
    return tuple(dict.fromkeys(tag.strip() for tag in value))


def validate_swatches(value):
    if not isinstance(value, list) or any(not isinstance(term, str) or not term.strip() for term in value):
        raise ValueError("实测色卡缺失或取值无效")
    return tuple(dict.fromkeys(tag.strip() for tag in value))


def validate_price(value):
    if type(value) not in (int, float) or not isfinite(value) or value < 0:
        raise ValueError("每米底价缺失或取值无效")
    return float(value)
