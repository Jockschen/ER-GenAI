const sqlExample = `CREATE TABLE user (
    id INT PRIMARY KEY,
    username VARCHAR(50),
    password VARCHAR(100),
    role VARCHAR(20)
);

CREATE TABLE book (
    id INT PRIMARY KEY,
    title VARCHAR(100),
    author VARCHAR(50),
    category VARCHAR(50),
    stock INT
);

CREATE TABLE borrow_record (
    id INT PRIMARY KEY,
    user_id INT,
    book_id INT,
    borrow_time DATETIME,
    return_time DATETIME,
    status VARCHAR(20),
    FOREIGN KEY (user_id) REFERENCES user(id),
    FOREIGN KEY (book_id) REFERENCES book(id)
);`;

const pythonExample = `class User(db.Model):
    __tablename__ = "user"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50))
    password = db.Column(db.String(100))
    role = db.Column(db.String(20))

class Book(db.Model):
    __tablename__ = "book"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    author = db.Column(db.String(50))
    category = db.Column(db.String(50))
    stock = db.Column(db.Integer)

class BorrowRecord(db.Model):
    __tablename__ = "borrow_record"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    book_id = db.Column(db.Integer, db.ForeignKey("book.id"))
    borrow_time = db.Column(db.DateTime)
    return_time = db.Column(db.DateTime)
    status = db.Column(db.String(20))`;

const placeholders = {
    sql: "请在此输入 SQL 建表语句",
    python: "请在此输入 Python ORM 模型代码",
};

function setExample(type, code) {
    const inputType = document.getElementById("inputType");
    const inputCode = document.getElementById("inputCode");
    if (inputType && inputCode) {
        inputType.value = type;
        inputCode.value = code;
        updatePlaceholder();
        inputCode.focus();
    }
}

function updatePlaceholder() {
    const inputType = document.getElementById("inputType");
    const inputCode = document.getElementById("inputCode");
    if (inputType && inputCode) {
        inputCode.placeholder = placeholders[inputType.value] || placeholders.sql;
    }
}

function updateActionMode() {
    const form = document.getElementById("mainForm");
    const actionType = document.getElementById("actionType");
    const submitButton = document.getElementById("submitButton");
    if (!form || !actionType || !submitButton) {
        return;
    }

    if (actionType.value === "review") {
        form.action = "/review";
        submitButton.textContent = "审查";
    } else {
        form.action = "/generate";
        submitButton.textContent = "生成";
    }
}

function setLoadingState() {
    const actionType = document.getElementById("actionType");
    const submitButton = document.getElementById("submitButton");
    if (!actionType || !submitButton) {
        return;
    }

    submitButton.disabled = true;
    submitButton.textContent = actionType.value === "review" ? "审查中..." : "生成中...";
}

function copyTextFallback(text) {
    const textarea = document.createElement("textarea");
    textarea.value = text;
    textarea.setAttribute("readonly", "");
    textarea.style.position = "fixed";
    textarea.style.left = "-9999px";
    document.body.appendChild(textarea);
    textarea.select();
    document.execCommand("copy");
    document.body.removeChild(textarea);
}

async function copyCode(button) {
    const targetId = button.dataset.copyTarget;
    const target = targetId ? document.getElementById(targetId) : null;
    if (!target) {
        return;
    }

    const originalText = button.textContent;
    const code = target.textContent || "";

    try {
        if (navigator.clipboard && window.isSecureContext) {
            await navigator.clipboard.writeText(code);
        } else {
            copyTextFallback(code);
        }
        button.textContent = "已复制";
        button.classList.add("copied");
        window.setTimeout(() => {
            button.textContent = originalText || "复制";
            button.classList.remove("copied");
        }, 1200);
    } catch (error) {
        button.textContent = "复制失败";
        window.setTimeout(() => {
            button.textContent = originalText || "复制";
        }, 1200);
    }
}

function initBackToTop() {
    const button = document.getElementById("backToTop");
    if (!button) {
        return;
    }

    const toggleButton = () => {
        button.classList.toggle("is-visible", window.scrollY > 360);
    };

    button.addEventListener("click", () => {
        window.scrollTo({ top: 0, behavior: "smooth" });
    });
    window.addEventListener("scroll", toggleButton, { passive: true });
    toggleButton();
}

document.addEventListener("DOMContentLoaded", () => {
    const inputType = document.getElementById("inputType");
    const actionType = document.getElementById("actionType");
    const form = document.getElementById("mainForm");

    document.getElementById("loadSqlExample")?.addEventListener("click", () => setExample("sql", sqlExample));
    document.getElementById("loadPythonExample")?.addEventListener("click", () => setExample("python", pythonExample));
    document.querySelectorAll(".copy-code-btn").forEach((button) => {
        button.addEventListener("click", () => copyCode(button));
    });
    inputType?.addEventListener("change", updatePlaceholder);
    actionType?.addEventListener("change", updateActionMode);
    form?.addEventListener("submit", setLoadingState);

    updatePlaceholder();
    updateActionMode();
    initBackToTop();
});