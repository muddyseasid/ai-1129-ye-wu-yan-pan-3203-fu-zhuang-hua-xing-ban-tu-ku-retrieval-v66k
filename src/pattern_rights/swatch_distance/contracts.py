from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class SwatchChoice:
    id: str
    title: str
    rgb: list
    revision: int
    recall: float
    upper_price: float
    family: str
    redrawing: bool

    @classmethod
    def parse(cls, row):
        if not isinstance(row, dict):
            raise ValueError("业务单据必须为 JSON 对象")
        return cls(
            validate_id(row.get("id")),
            validate_title(row.get("title")),
            validate_rgb(row.get("rgb")),
            validate_revision(row.get("revision")),
            validate_recall(row.get("recall")),
            validate_upper_price(row.get("upper_price")),
            validate_family(row.get("family")),
            validate_redrawing(row.get("redrawing")),
        )


def validate_id(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("采办候选花型号缺失或取值无效")
    return value.strip()


def validate_title(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("候选名称缺失或取值无效")
    return value.strip()


def validate_rgb(value):
    if not isinstance(value, list):
        raise ValueError("色票数组缺失或取值无效")
    return list(value)


def validate_revision(value):
    if type(value) is not int or value <= 0:
        raise ValueError("已授权版次缺失或取值无效")
    return value


def validate_recall(value):
    if type(value) not in (int, float) or not isfinite(value) or value < 0:
        raise ValueError("纹样召回分缺失或取值无效")
    return float(value)


def validate_upper_price(value):
    if type(value) not in (int, float) or not isfinite(value) or value < 0:
        raise ValueError("最高手续后单价缺失或取值无效")
    return float(value)


def validate_family(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("花型设计谱系缺失或取值无效")
    return value.strip()


def validate_redrawing(value):
    if type(value) is not bool:
        raise ValueError("是否需要改版缺失或取值无效")
    return value
