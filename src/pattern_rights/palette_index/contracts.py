from dataclasses import dataclass


@dataclass(frozen=True)
class MotifIndexKey:
    id: str
    title: str
    design_family: str
    description: str
    swatches: tuple[str, ...]
    redrawing: bool
    keywords: tuple[str, ...]
    origin: str

    @classmethod
    def parse(cls, row):
        if not isinstance(row, dict):
            raise ValueError("业务单据必须为 JSON 对象")
        return cls(
            validate_id(row.get("id")),
            validate_title(row.get("title")),
            validate_design_family(row.get("design_family")),
            validate_description(row.get("description")),
            validate_swatches(row.get("swatches")),
            validate_redrawing(row.get("redrawing")),
            validate_keywords(row.get("keywords")),
            validate_origin(row.get("origin")),
        )


def validate_id(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("花型编号缺失或取值无效")
    return value.strip()


def validate_title(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("花型标题缺失或取值无效")
    return value.strip()


def validate_design_family(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("设计谱系缺失或取值无效")
    return value.strip()


def validate_description(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("纹样说明缺失或取值无效")
    return value.strip()


def validate_swatches(value):
    if not isinstance(value, list) or any(not isinstance(term, str) or not term.strip() for term in value):
        raise ValueError("色卡缺失或取值无效")
    return tuple(dict.fromkeys(tag.strip() for tag in value))


def validate_redrawing(value):
    if type(value) is not bool:
        raise ValueError("是否需要改版缺失或取值无效")
    return value


def validate_keywords(value):
    if not isinstance(value, list) or any(not isinstance(term, str) or not term.strip() for term in value):
        raise ValueError("自由检索词缺失或取值无效")
    return tuple(dict.fromkeys(tag.strip() for tag in value))


def validate_origin(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("稿件来源缺失或取值无效")
    return value.strip()
