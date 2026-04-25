from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator


Cardinality = Literal["1", "N", "M"]
ReviewLevel = Literal["error", "warning", "info"]


class AttributeModel(BaseModel):
    name: str
    type: str
    key: str = ""


class EntityModel(BaseModel):
    name: str
    table_name: str
    attributes: list[AttributeModel]

    @field_validator("name", "table_name")
    @classmethod
    def required_text(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("实体必须包含 name 和 table_name。")
        return value.strip()

    @field_validator("attributes")
    @classmethod
    def attributes_not_empty(cls, value: list[AttributeModel]) -> list[AttributeModel]:
        if not value:
            raise ValueError("实体 attributes 不能为空。")
        return value


class RelationModel(BaseModel):
    from_entity: str
    to_entity: str
    relation_name: str = "关联"
    cardinality_from: Cardinality
    cardinality_to: Cardinality


class ERDiagramModel(BaseModel):
    entities: list[EntityModel] = Field(min_length=1)
    relations: list[RelationModel] = Field(default_factory=list)

    @model_validator(mode="after")
    def relation_entities_must_exist(self):
        entity_names = {entity.name for entity in self.entities}
        for relation in self.relations:
            if relation.from_entity not in entity_names:
                raise ValueError(f"关系 from_entity 不存在：{relation.from_entity}")
            if relation.to_entity not in entity_names:
                raise ValueError(f"关系 to_entity 不存在：{relation.to_entity}")
        return self


class ReviewIssueModel(BaseModel):
    line: int | None = None
    level: ReviewLevel
    type: str
    message: str
    suggestion: str


class ReviewResultModel(BaseModel):
    is_valid: bool
    summary: str
    issues: list[ReviewIssueModel] = Field(default_factory=list)
    corrected_code: str = ""
    notes: list[str] = Field(default_factory=list)

    @field_validator("summary")
    @classmethod
    def summary_required(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("审查总结不能为空。")
        return value.strip()


def validate_er_data(er_data: dict) -> ERDiagramModel:
    return ERDiagramModel.model_validate(er_data)


def validate_review_data(review_data: dict) -> ReviewResultModel:
    return ReviewResultModel.model_validate(review_data)
