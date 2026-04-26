# ER-GenAI：基于大语言模型的 ER 图自动生成系统

## 项目简介

ER-GenAI 是一个基于 Flask、Qwen 模型服务和 Matplotlib 的 ER 图自动生成系统。系统支持 SQL 建表语句和 Python ORM 模型代码两种输入方式，可以生成 ER 图，也可以对代码进行审查并返回修正建议。

系统不会执行用户输入的 Python 代码，也不会执行模型返回的修正代码。模型服务只负责结构化语义解析和代码审查，ER 图绘制由项目内置的 Matplotlib 绘图模块完成。

## 核心功能

- SQL 建表语句解析
- Python ORM 模型代码解析
- Qwen 模型服务语义抽取
- Qwen 模型服务代码审查
- ER JSON 标准化
- Pydantic 数据结构校验
- Matplotlib 自动绘制纵向 Chen 风格 ER 图
- ER 图展示与下载
- 输入代码、ER JSON 和审查代码块一键复制
- 历史记录按北京时间展示
- 代码审查结果展示
- ER 图历史记录管理
- 代码审查历史记录管理
- 系统信息展示
- 网站图标与系统 Logo 支持
- Docker 容器化部署
- Vercel Serverless 部署适配
- 未配置模型访问密钥时支持内置 mock JSON 演示流程

## 代码审查功能

代码审查支持 SQL 建表语句和 Python ORM 模型代码。系统会返回：

- 是否存在明显问题
- 问题列表
- 问题行号、级别、类型、说明和修改建议
- 建议修正后的完整代码
- 简短总结和补充说明

审查结果仅作为辅助参考，最终结构应由使用者自行确认。

## 技术路线

用户输入 SQL / Python ORM 代码  
→ 选择生成 ER 图或审查代码  
→ Flask 后端接收  
→ 构造对应 Prompt  
→ Qwen 返回 ER JSON 或审查 JSON  
→ 系统校验与标准化  
→ 生成 ER 图或展示修正建议  
→ 保存历史记录

## 当前目录说明

本项目文件已经放在 GitHub 仓库一级目录，云平台应直接从仓库根目录读取 `Dockerfile`、`requirements.txt`、`app.py`、`api/index.py` 和 `vercel.json`。

部署时不要再填写二级目录 `ER-GenAI` 作为构建目录。腾讯云 CloudBase 云托管建议使用：

```text
构建目录：/
Dockerfile 路径：Dockerfile
服务端口：7860
```

`.idea/` 是本地 IDE 配置目录，已在 `.gitignore` 和 `.dockerignore` 中忽略，不属于部署必需文件。

## 项目结构

```text
ER-GenAI An LLM-Powered ER Diagram Generation System/
├── app.py                         # Flask 应用入口与路由定义
├── api/
│   └── index.py                   # Vercel Serverless 入口
├── config.py                      # 项目配置与环境变量加载
├── extensions.py                  # Flask 扩展初始化
├── models.py                      # 数据库模型
├── requirements.txt               # Python 依赖列表
├── vercel.json                    # Vercel 路由和 Python Function 配置
├── Dockerfile                     # 容器化部署文件
├── .dockerignore                  # Docker 构建忽略文件
├── README.md                      # 项目说明文档
├── .env.example                   # 环境变量示例文件
├── services/
│   ├── __init__.py
│   ├── qwen_service.py            # 模型服务调用、ER JSON 和审查 JSON 获取
│   ├── prompt_builder.py          # ER 解析与代码审查 Prompt 构造
│   ├── er_validator.py            # ER JSON 与审查 JSON 校验
│   ├── er_normalizer.py           # ER JSON 标准化
│   └── er_drawer.py               # Matplotlib ER 图绘制
├── utils/
│   ├── __init__.py
│   ├── file_utils.py              # 目录创建与结果路径生成
│   └── json_utils.py              # JSON 格式化工具
├── templates/
│   ├── base.html                  # 页面基础模板、导航栏与页脚
│   ├── index.html                 # 首页输入页面
│   ├── result.html                # 生成结果页面
│   ├── history.html               # ER 图历史页面
│   ├── review_result.html         # 代码审查结果页面
│   ├── review_history.html        # 代码审查历史页面
│   └── license.html               # 系统信息页面
├── static/
│   ├── css/
│   │   └── style.css              # 页面样式
│   ├── js/
│   │   └── main.js                # 示例代码、操作切换与提交状态脚本
│   ├── images/
│   │   ├── app_icon.png           # 系统 Logo
│   │   └── favicon.png            # 浏览器标签页图标
│   └── results/
│       ├── images/                # 生成的 ER 图图片
│       └── json/                  # 生成的 ER JSON 文件
└── instance/
    └── er_genai.db                # SQLite 数据库文件，运行后自动创建
```

## 安装依赖

建议先创建并启用虚拟环境。

Windows PowerShell：

```bash
python -m venv .venv
.venv\Scripts\activate
```

macOS / Linux：

```bash
python -m venv .venv
source .venv/bin/activate
```

使用清华 PyPI 镜像安装依赖：

```bash
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
```

如果之前已经安装过依赖，建议执行一次升级/降级同步，避免 `openai` 与 `httpx` 版本不兼容：

```bash
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple --upgrade --force-reinstall -r requirements.txt
```

## 环境变量配置

复制环境变量示例文件：

```bash
cp .env.example .env
```

Windows PowerShell 也可以使用：

```bash
copy .env.example .env
```

在 `.env` 或云平台环境变量中配置以下内容：

```env
QWEN_KEY=your_api_key_here
QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
QWEN_MODEL=qwen3.6-plus
SECRET_KEY=please_change_this_secret
PORT=7860
```

说明：

- `QWEN_KEY`：本地模型访问密钥。
- `QWEN_BASE_URL`：模型服务地址。
- `QWEN_MODEL`：调用的模型名称，可根据实际开通情况调整。
- `SECRET_KEY`：Flask 会话密钥，建议修改为更安全的随机字符串。
- `PORT`：服务监听端口，默认 `7860`。Vercel 部署时不需要手动设置 `PORT`，平台会自动接管请求。

如果没有配置 `QWEN_KEY`，或值仍为 `your_api_key_here`，系统会使用内置 mock ER JSON 和 mock 审查结果，以便本地演示和功能验证。

## 本地启动

```bash
python app.py
```

默认访问地址：

```text
http://127.0.0.1:7860
```

如果需要指定端口：

```bash
PORT=5000 python app.py
```

Windows PowerShell：

```powershell
$env:PORT=5000
python app.py
```

## Docker 部署

构建镜像：

```bash
docker build -t er-genai .
```

运行容器：

```bash
docker run -p 7860:7860 \
  -e QWEN_KEY=your_api_key_here \
  -e QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1 \
  -e QWEN_MODEL=qwen3.6-plus \
  -e SECRET_KEY=please_change_this_secret \
  er-genai
```

容器默认使用：

```bash
gunicorn -w ${WEB_CONCURRENCY:-2} -b 0.0.0.0:${PORT:-7860} app:app
```

Docker 镜像中已安装 CJK 字体并设置 `MPLBACKEND=Agg`，可避免服务器无图形界面导致 Matplotlib 报错。

## Vercel Serverless 部署

项目已包含 Vercel 所需入口和路由配置：

```text
api/index.py
vercel.json
```

部署步骤：

1. 将代码提交到 GitHub。
2. 在 Vercel 中导入该 GitHub 仓库。
3. Framework Preset 可选择 `Other`。
4. Root Directory 保持仓库根目录，不要选择二级目录。
5. Build Command 留空或使用 Vercel 默认配置。
6. 在 Environment Variables 中配置：

```text
QWEN_KEY=your_api_key_here
QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
QWEN_MODEL=qwen3.6-plus
SECRET_KEY=please_change_this_secret
```

7. 重新部署后访问 Vercel 分配的域名。

Vercel 注意事项：

- Vercel Serverless 的项目代码目录不适合运行时写入文件。
- 项目在 Vercel 环境下会自动将 SQLite 数据库、ER 图图片和 ER JSON 写入 `/tmp`。
- `/tmp` 是临时目录，函数实例重启、冷启动或被回收后，历史记录和生成图片可能丢失。
- 结果图片通过 `/result-image/<record_id>` 路由返回，而不是直接访问 `static/results`。
- Matplotlib 配置目录会自动设置到 `/tmp/matplotlib`，避免 Serverless 环境中缓存目录不可写。
- `matplotlib` 绘图模块采用延迟导入，首页访问不会提前加载重型绘图库。

如果 Vercel 出现：

```text
500: INTERNAL_SERVER_ERROR
Code: FUNCTION_INVOCATION_FAILED
```

请进入 Vercel 控制台查看：

```text
Project -> Deployments -> 最新部署 -> Functions -> Logs
```

将第一段 Python traceback 用于进一步定位。常见原因包括依赖安装失败、环境变量缺失、模型服务调用失败或 Serverless 临时文件被清理。

生产环境如需长期保存历史记录，建议使用：

- Neon / Supabase / PostgreSQL 保存记录。
- Vercel Blob / 阿里云 OSS / 腾讯云 COS / S3 保存图片和 JSON。

## 国内云平台部署说明

### 通用说明

本项目已适配容器化运行，云平台部署时请重点配置：

- 运行端口：`7860`，或使用平台注入的 `PORT` 环境变量。Vercel Serverless 不需要手动监听端口。
- 启动命令：Docker 默认启动即可；非 Docker 环境可使用 `gunicorn -b 0.0.0.0:${PORT:-7860} app:app`；Vercel 使用 `api/index.py` 作为入口。
- 环境变量：`QWEN_KEY`、`QWEN_BASE_URL`、`QWEN_MODEL`、`SECRET_KEY`。
- Matplotlib：项目使用 `Agg` 后端，适合无 GUI 的云服务器和容器环境。
- 目录创建：启动时会自动创建 `static/results/images`、`static/results/json`、`instance` 等目录。

当前项目默认使用 SQLite 和运行环境本地文件系统。Docker / 云托管环境中，实例重启、扩缩容或重新部署后，`instance/er_genai.db`、生成图片和 JSON 可能丢失。Vercel 环境中这些运行时文件会写入 `/tmp`，更不适合作为长期存储。生产环境建议改用云数据库和对象存储。

### 腾讯云 CloudBase 云托管

推荐方式：使用 Dockerfile 部署。

1. 在 CloudBase 控制台创建云托管服务。
2. 选择“代码仓库部署”或“本地上传部署”。
3. 构建方式选择 Dockerfile。
4. 服务端口填写：

```text
7860
```

5. 配置环境变量：

```text
QWEN_KEY=your_api_key_here
QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
QWEN_MODEL=qwen3.6-plus
SECRET_KEY=please_change_this_secret
PORT=7860
```

6. 部署完成后访问 CloudBase 分配的公网地址。

说明：CloudBase 云托管容器文件系统不适合长期保存历史记录。若需要持久化历史，建议接入云数据库或对象存储。

### 阿里云函数计算 FC

推荐方式：使用容器镜像部署 Web 服务。

1. 在函数计算控制台创建函数或应用。
2. 运行环境选择“容器镜像”或通过 Serverless Devs 部署容器。
3. 使用本项目 Dockerfile 构建镜像并推送到阿里云容器镜像服务 ACR。
4. 函数计算中配置监听端口：

```text
7860
```

5. 配置环境变量：

```text
QWEN_KEY=your_api_key_here
QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
QWEN_MODEL=qwen3.6-plus
SECRET_KEY=please_change_this_secret
PORT=7860
```

6. 暴露 HTTP 触发器或自定义域名后访问服务。

说明：FC 实例可能冷启动或被回收，本地 SQLite 和生成文件不保证长期保留。生产环境建议将历史记录迁移到 RDS、表格存储或对象存储 OSS。

### 魔搭 ModelScope 创空间

推荐方式：Docker SDK / 自定义镜像方式部署。

1. 创建 ModelScope 创空间。
2. 选择支持 Dockerfile 的运行方式。
3. 将项目代码提交到空间仓库。
4. 设置运行端口：

```text
7860
```

5. 配置环境变量：

```text
QWEN_KEY=your_api_key_here
QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
QWEN_MODEL=qwen3.6-plus
SECRET_KEY=please_change_this_secret
PORT=7860
```

6. 启动后通过创空间提供的访问地址打开系统。

说明：ModelScope 创空间更适合演示和体验，持久化能力取决于空间配置。历史记录和生成图片如需长期保存，建议接入外部存储。

## 路由说明

- `/`：首页
- `/generate`：生成 ER 图
- `/review`：审查代码
- `/er-history`：ER 图历史
- `/history`：兼容旧历史地址，会跳转到 `/er-history`
- `/review-history`：审查历史
- `/result/<record_id>`：ER 图结果
- `/result-image/<record_id>`：返回 ER 图图片预览
- `/review/<record_id>`：审查结果
- `/download/<record_id>`：下载 ER 图图片
- `/license`：系统信息

## 图标放置说明

系统图标文件请放在：

```text
static/images/app_icon.png
```

浏览器标签页图标请放在：

```text
static/images/favicon.png
```

如果只有一张图标，可以复制两份，分别命名为 `app_icon.png` 和 `favicon.png`。

## 使用说明

1. 在首页输入 SQL 建表语句或 Python ORM 模型代码。
2. 选择“生成 ER 图”或“审查代码”。
3. 生成 ER 图会跳转到结果页，并保存到 ER 历史。
4. 审查代码会跳转到审查结果页，并保存到审查历史。
5. 生成结果页支持复制输入代码和解析后的 ER JSON。
6. 审查结果页支持复制原始代码和建议修正代码。
7. 审查结果中的修正代码可以再次提交生成 ER 图。

系统不会执行用户输入代码，也不会执行模型返回代码。

## ER 图绘制说明

当前绘图模块使用 Matplotlib 生成纵向 Chen 风格 ER 图：

- 实体使用矩形表示。
- 属性使用椭圆表示。
- 关系使用菱形表示。
- 基数标记显示在实体与关系之间的连接线附近。
- 支持中文实体名、属性名和关系名。

如果服务器环境缺少中文字体，系统会尽量使用字段类型或表名作为 fallback，Docker 镜像中已安装常用 CJK 字体。

## 时间显示说明

数据库中记录时间默认按 UTC 保存。页面展示时会通过模板过滤器转换为北京时间 `UTC+8`，因此：

- ER 历史列表显示北京时间。
- 审查历史列表显示北京时间。
- ER 图结果页显示北京时间。
- 审查结果页显示北京时间。

## 持久化建议

本项目默认使用 SQLite 和运行环境本地文件系统，适合课程设计、演示和轻量部署。

生产环境建议：

- 使用 PostgreSQL / MySQL / Neon / Supabase 保存 `DiagramRecord` 和 `ReviewRecord`。
- 使用 OSS / COS / S3 / Vercel Blob 保存 ER 图图片和 JSON。
- 将 `DATABASE_URL` 设置为云数据库连接字符串。

Copyright © 2026 ER-GenAI. All Rights Reserved.
