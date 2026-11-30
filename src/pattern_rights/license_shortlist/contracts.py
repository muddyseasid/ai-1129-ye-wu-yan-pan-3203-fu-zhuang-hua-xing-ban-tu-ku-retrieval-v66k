from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class RankablePattern:
    id: str
    title: str
    family: str
    revision: int
    recall: float
    upper_price: float
    redrawing: bool
    cover: list

    @classmethod
    def parse(cls, row):
        if not isinstance(row, dict):
            raise ValueError("业务单据必须为 JSON 对象")
        return cls(
            validate_id(row.get("id")),
            validate_title(row.get("title")),
            validate_family(row.get("family")),
            validate_revision(row.get("revision")),
            validate_recall(row.get("recall")),
            validate_upper_price(row.get("upper_price")),
            validate_redrawing(row.get("redrawing")),
            validate_cover(row.get("cover")),
        )


def validate_id(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("候选花型号缺失或取值无效")
    return value.strip()


def validate_title(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("候选花型名称缺失或取值无效")
    return value.strip()


def validate_family(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("原始设计谱系缺失或取值无效")
    return value.strip()


def validate_revision(value):
    if type(value) is not int or value <= 0:
        raise ValueError("许可版次上限缺失或取值无效")
    return value


def validate_recall(value):
    if type(value) not in (int, float) or not isfinite(value) or value < 0:
        raise ValueError("纹样召回分缺失或取值无效")
    return float(value)


def validate_upper_price(value):
    if type(value) not in (int, float) or not isfinite(value) or value < 0:
        raise ValueError("每米最大总价缺失或取值无效")
    return float(value)


def validate_redrawing(value):
    if type(value) is not bool:
        raise ValueError("是否需要二次制版缺失或取值无效")
    return value


def validate_cover(value):
    if not isinstance(value, list):
        raise ValueError("所有市场覆盖证明缺失或取值无效")
    return list(value)
