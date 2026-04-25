JSON_SCHEMA_TEXT = """
{
  "entities": [
    {
      "name": "用户",
      "table_name": "user",
      "attributes": [
        {"name": "用户编号", "type": "INT", "key": "PK"},
        {"name": "用户名", "type": "VARCHAR", "key": ""}
      ]
    }
  ],
  "relations": [
    {
      "from_entity": "用户",
      "to_entity": "借阅记录",
      "relation_name": "产生",
      "cardinality_from": "1",
      "cardinality_to": "N"
    }
  ]
}
""".strip()

REVIEW_SCHEMA_TEXT = """
{
  "is_valid": false,
  "summary": "代码存在部分问题，主要集中在外键定义和主键缺失。",
  "issues": [
    {
      "line": 3,
      "level": "error",
      "type": "主键缺失",
      "message": "user 表未设置主键字段。",
      "suggestion": "建议添加 id INT PRIMARY KEY。"
    }
  ],
  "corrected_code": "修正后的完整代码",
  "notes": [
    "修正结果仅供参考，最终应由用户自行确认。"
  ]
}
""".strip()


def _build_common_prompt(source_type: str, code: str) -> str:
    return f"""
你是一个数据库建模助手。请把下面的{source_type}解析为统一 ER JSON。

严格要求：
1. 只返回合法 JSON，不要 Markdown，不要代码块，不要解释文字。
2. JSON 顶层必须包含 entities 和 relations。
3. entities 表示实体，attributes 表示属性，relations 表示实体关系。
4. 主键 key 使用 PK，外键 key 使用 FK，普通字段 key 使用空字符串。
5. cardinality_from 和 cardinality_to 只能使用 "1"、"N"、"M"。
6. 如果可以根据外键识别关系，请生成实体之间的关系。
7. 实体 name 尽量使用中文业务名，table_name 保留原始表名。

目标 JSON 格式：
{JSON_SCHEMA_TEXT}

待解析内容：
{code}
""".strip()


def _build_review_prompt(source_type: str, review_scope: str, code: str) -> str:
    return f"""
你是一个严谨的数据库代码审查助手。请审查下面的{source_type}，并返回代码质量审查结果。

审查范围：
{review_scope}

严格要求：
1. 只返回合法 JSON，不要 Markdown，不要代码块，不要解释文字。
2. 不要执行输入代码，也不要输出任何执行结果。
3. JSON 顶层必须包含 is_valid、summary、issues、corrected_code、notes。
4. is_valid 必须是布尔值。
5. issues 必须是数组；如果没有问题，返回空数组。
6. issue.line 如果无法判断，使用 null。
7. issue.level 只能是 "error"、"warning"、"info"。
8. corrected_code 必须是完整修正代码，不要省略，不要使用“同上”等占位文本。
9. corrected_code 可以为空字符串，但字段必须存在。
10. summary 使用简短中文总结。

目标 JSON 格式：
{REVIEW_SCHEMA_TEXT}

待审查内容：
{code}
""".strip()


def build_sql_prompt(sql_code: str) -> str:
    return _build_common_prompt("SQL 建表语句", sql_code)


def build_python_prompt(python_code: str) -> str:
    return _build_common_prompt("Python ORM 模型代码", python_code)


def build_sql_review_prompt(sql_code: str) -> str:
    review_scope = """
1. CREATE TABLE 语法是否完整。
2. 字段定义是否合理。
3. 主键是否缺失。
4. 外键 REFERENCES 是否正确。
5. 表名、字段名是否一致。
6. 是否适合生成 ER 图。
""".strip()
    return _build_review_prompt("SQL 建表语句", review_scope, sql_code)


def build_python_review_prompt(python_code: str) -> str:
    review_scope = """
1. 是否符合 Flask-SQLAlchemy / SQLAlchemy 模型写法。
2. 是否包含 __tablename__。
3. 是否包含主键。
4. db.Column 写法是否合理。
5. db.ForeignKey 写法是否正确。
6. 表关系是否能被 ER 图解析模块识别。
""".strip()
    return _build_review_prompt("SQLAlchemy / Flask-SQLAlchemy ORM 模型代码", review_scope, python_code)
