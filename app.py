import json
import os
from datetime import datetime, timedelta

from flask import Flask, flash, redirect, render_template, request, send_file, url_for
from pydantic import ValidationError

from config import Config
from extensions import db
from models import DiagramRecord, ReviewRecord
from services.er_normalizer import normalize_er_data
from services.er_validator import validate_er_data, validate_review_data
from services.prompt_builder import build_python_prompt, build_sql_prompt
from services.qwen_service import QwenServiceError, parse_code_to_er_json, review_code_with_qwen
from utils.file_utils import ensure_directories, generate_result_paths
from utils.json_utils import dumps_pretty


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    ensure_directories(app.root_path)

    @app.template_filter("bj_time")
    def format_bj_time(value: datetime | None) -> str:
        if value is None:
            return "-"
        return (value + timedelta(hours=8)).strftime("%Y-%m-%d %H:%M:%S")

    with app.app_context():
        db.create_all()

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/generate", methods=["POST"])
    def generate():
        action_type = request.form.get("action_type", "generate").strip()
        input_type = request.form.get("input_type", "sql").strip()
        input_code = request.form.get("input_code", "").strip()

        if action_type != "generate":
            flash("请选择有效的操作类型。", "warning")
            return redirect(url_for("index"))

        if input_type not in {"sql", "python"}:
            flash("请选择有效的输入类型。", "warning")
            return redirect(url_for("index"))

        if not input_code:
            flash("请输入 SQL 建表语句或 Python ORM 代码。", "warning")
            return redirect(url_for("index"))

        try:
            if input_type == "python":
                prompt = build_python_prompt(input_code)
            else:
                prompt = build_sql_prompt(input_code)

            raw_er_data = parse_code_to_er_json(prompt)
            normalized_data = normalize_er_data(raw_er_data)
            er_model = validate_er_data(normalized_data)
            er_data = er_model.model_dump()
        except QwenServiceError as exc:
            flash(f"模型服务调用失败：{exc}", "danger")
            return redirect(url_for("index"))
        except json.JSONDecodeError:
            flash("Qwen 返回内容不是合法 JSON，请重试或检查输入内容。", "danger")
            return redirect(url_for("index"))
        except ValidationError as exc:
            flash(f"ER JSON 校验失败：{exc.errors()[0]['msg']}", "danger")
            return redirect(url_for("index"))
        except ValueError as exc:
            flash(f"ER JSON 解析失败：{exc}", "danger")
            return redirect(url_for("index"))

        try:
            from services.er_drawer import render_er_diagram

            image_path, json_path = generate_result_paths(app.root_path)
            render_er_diagram(er_data, image_path)

            with open(json_path, "w", encoding="utf-8") as file:
                file.write(dumps_pretty(er_data))
        except Exception as exc:
            flash(f"绘图或文件保存失败：{exc}", "danger")
            return redirect(url_for("index"))

        try:
            record = DiagramRecord(
                input_type=input_type,
                input_code=input_code,
                er_json=dumps_pretty(er_data),
                image_path=image_path if os.getenv("VERCEL") else os.path.relpath(image_path, app.root_path).replace("\\", "/"),
                created_at=datetime.utcnow(),
            )
            db.session.add(record)
            db.session.commit()
        except Exception as exc:
            db.session.rollback()
            flash(f"保存数据库失败：{exc}", "danger")
            return redirect(url_for("index"))

        return redirect(url_for("result", record_id=record.id))

    @app.route("/er-history")
    def er_history():
        records = DiagramRecord.query.order_by(DiagramRecord.created_at.desc()).all()
        return render_template("history.html", records=records)

    @app.route("/history")
    def history():
        return redirect(url_for("er_history"))

    @app.route("/review", methods=["POST"])
    def review():
        action_type = request.form.get("action_type", "review").strip()
        input_type = request.form.get("input_type", "sql").strip()
        input_code = request.form.get("input_code", "").strip()

        if action_type != "review":
            flash("请选择有效的操作类型。", "warning")
            return redirect(url_for("index"))

        if input_type not in {"sql", "python"}:
            flash("请选择有效的输入类型。", "warning")
            return redirect(url_for("index"))

        if not input_code:
            flash("请输入需要审查的 SQL 或 Python ORM 代码。", "warning")
            return redirect(url_for("index"))

        try:
            raw_review_data = review_code_with_qwen(input_type, input_code)
            review_model = validate_review_data(raw_review_data)
            review_data = review_model.model_dump()
        except QwenServiceError as exc:
            flash(f"模型服务调用失败：{exc}", "danger")
            return redirect(url_for("index"))
        except json.JSONDecodeError:
            flash("模型返回内容不是合法 JSON，请重试。", "danger")
            return redirect(url_for("index"))
        except ValidationError as exc:
            first_error = exc.errors()[0]["msg"] if exc.errors() else "字段不完整"
            flash(f"审查结果校验失败：{first_error}", "danger")
            return redirect(url_for("index"))
        except ValueError as exc:
            flash(str(exc), "danger")
            return redirect(url_for("index"))

        try:
            record = ReviewRecord(
                input_type=input_type,
                input_code=input_code,
                review_json=dumps_pretty(review_data),
                corrected_code=review_data.get("corrected_code", ""),
                created_at=datetime.utcnow(),
            )
            db.session.add(record)
            db.session.commit()
        except Exception as exc:
            db.session.rollback()
            flash(f"保存审查记录失败：{exc}", "danger")
            return redirect(url_for("index"))

        return redirect(url_for("review_result", record_id=record.id))

    @app.route("/review/<int:record_id>")
    def review_result(record_id: int):
        record = db.get_or_404(ReviewRecord, record_id)
        review_data = json.loads(record.review_json)
        return render_template(
            "review_result.html",
            record=record,
            review_data=review_data,
            review_json=dumps_pretty(review_data),
        )

    @app.route("/review-history")
    def review_history():
        records = ReviewRecord.query.order_by(ReviewRecord.created_at.desc()).all()
        return render_template("review_history.html", records=records)

    @app.route("/license")
    def license_info():
        return render_template("license.html")

    @app.route("/result/<int:record_id>")
    def result(record_id: int):
        record = db.get_or_404(DiagramRecord, record_id)
        er_data = json.loads(record.er_json)
        return render_template(
            "result.html",
            record=record,
            er_data=er_data,
            er_json=dumps_pretty(er_data),
        )

    @app.route("/result-image/<int:record_id>")
    def result_image(record_id: int):
        record = db.get_or_404(DiagramRecord, record_id)
        image_path = record.image_path if os.path.isabs(record.image_path) else os.path.join(app.root_path, record.image_path)
        if not os.path.exists(image_path):
            flash("图片文件不存在，可能已被删除。", "warning")
            return redirect(url_for("result", record_id=record.id))
        return send_file(image_path, mimetype="image/png")

    @app.route("/download/<int:record_id>")
    def download(record_id: int):
        record = db.get_or_404(DiagramRecord, record_id)
        image_path = record.image_path if os.path.isabs(record.image_path) else os.path.join(app.root_path, record.image_path)
        if not os.path.exists(image_path):
            flash("图片文件不存在，可能已被删除。", "warning")
            return redirect(url_for("result", record_id=record.id))
        return send_file(image_path, as_attachment=True, download_name=f"er_diagram_{record.id}.png")

    return app


app = create_app()


if __name__ == "__main__":
    port = int(os.getenv("PORT", "7860"))
    app.run(host="0.0.0.0", port=port, debug=os.getenv("FLASK_DEBUG") == "1")
