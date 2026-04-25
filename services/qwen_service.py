import json
import re
from typing import Any

from openai import OpenAI, OpenAIError

from config import Config
from services.prompt_builder import build_python_review_prompt, build_sql_review_prompt


class QwenServiceError(Exception):
    """Raised when the Qwen compatible service cannot return usable content."""


def _get_qwen_key() -> str:
    return Config.QWEN_KEY


def _get_client() -> OpenAI:
    return OpenAI(
        api_key=_get_qwen_key(),
        base_url=Config.QWEN_BASE_URL,
    )


def _extract_json_object(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?", "", cleaned).strip()
    cleaned = re.sub(r"```$", "", cleaned).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start == -1 or end == -1 or start >= end:
            raise
        return json.loads(cleaned[start : end + 1])


def _mock_er_json() -> dict[str, Any]:
    """Fallback data keeps the project demonstrable without a configured model key."""

    return {
        "entities": [
            {
                "name": "用户",
                "table_name": "user",
                "attributes": [
                    {"name": "用户编号", "type": "INT", "key": "PK"},
                    {"name": "用户名", "type": "VARCHAR(50)", "key": ""},
                    {"name": "密码", "type": "VARCHAR(100)", "key": ""},
                    {"name": "角色", "type": "VARCHAR(20)", "key": ""},
                ],
            },
            {
                "name": "图书",
                "table_name": "book",
                "attributes": [
                    {"name": "图书编号", "type": "INT", "key": "PK"},
                    {"name": "书名", "type": "VARCHAR(100)", "key": ""},
                    {"name": "作者", "type": "VARCHAR(50)", "key": ""},
                    {"name": "分类", "type": "VARCHAR(50)", "key": ""},
                    {"name": "库存", "type": "INT", "key": ""},
                ],
            },
            {
                "name": "借阅记录",
                "table_name": "borrow_record",
                "attributes": [
                    {"name": "记录编号", "type": "INT", "key": "PK"},
                    {"name": "用户编号", "type": "INT", "key": "FK"},
                    {"name": "图书编号", "type": "INT", "key": "FK"},
                    {"name": "借阅时间", "type": "DATETIME", "key": ""},
                    {"name": "归还时间", "type": "DATETIME", "key": ""},
                    {"name": "状态", "type": "VARCHAR(20)", "key": ""},
                ],
            },
        ],
        "relations": [
            {
                "from_entity": "用户",
                "to_entity": "借阅记录",
                "relation_name": "产生",
                "cardinality_from": "1",
                "cardinality_to": "N",
            },
            {
                "from_entity": "图书",
                "to_entity": "借阅记录",
                "relation_name": "对应",
                "cardinality_from": "1",
                "cardinality_to": "N",
            },
        ],
    }


def _mock_review_json(input_type: str, code: str) -> dict[str, Any]:
    code_label = "Python ORM 代码" if input_type == "python" else "SQL 建表语句"
    return {
        "is_valid": True,
        "summary": f"当前未配置模型访问密钥，系统返回 {code_label} 的示例审查结果。",
        "issues": [],
        "corrected_code": code,
        "notes": ["这是本地演示结果，配置模型访问密钥后可获得真实审查建议。"],
    }


def _create_chat_completion(prompt: str) -> dict[str, Any]:
    model = Config.QWEN_MODEL
    response = _get_client().chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "你只输出严格 JSON。"},
            {"role": "user", "content": prompt},
        ],
        temperature=0.1,
    )
    content = response.choices[0].message.content
    if not content:
        raise QwenServiceError("模型返回内容为空。")
    return _extract_json_object(content)


def parse_code_to_er_json(prompt: str) -> dict[str, Any]:
    qwen_key = _get_qwen_key()

    if not qwen_key or qwen_key == "your_api_key_here":
        return _mock_er_json()

    try:
        return _create_chat_completion(prompt)
    except json.JSONDecodeError as exc:
        raise exc
    except OpenAIError as exc:
        raise QwenServiceError(str(exc)) from exc
    except Exception as exc:
        raise QwenServiceError(str(exc)) from exc


def review_code_with_qwen(input_type: str, code: str) -> dict[str, Any]:
    if input_type == "python":
        prompt = build_python_review_prompt(code)
    elif input_type == "sql":
        prompt = build_sql_review_prompt(code)
    else:
        raise ValueError("不支持的输入类型。")

    qwen_key = _get_qwen_key()
    if not qwen_key or qwen_key == "your_api_key_here":
        return _mock_review_json(input_type, code)

    try:
        return _create_chat_completion(prompt)
    except json.JSONDecodeError as exc:
        raise exc
    except OpenAIError as exc:
        raise QwenServiceError(str(exc)) from exc
    except Exception as exc:
        raise QwenServiceError(str(exc)) from exc
