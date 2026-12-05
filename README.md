# Qijin Xu · Résumé

**[View résumé (PDF)](https://github.com/Freedom-Jack/career-kit/blob/resume-pdf/QijinXu_Resume.pdf)** · [Static PDF without embedded links](https://github.com/Freedom-Jack/career-kit/blob/resume-pdf/QijinXu_Resume_Static.pdf) · [View online](https://qijinxu.com/resume/)

## 维护一份职业资料

公开事实、指标和来源维护在 [data/career.json](data/career.json)。一次构建生成普通及静态 PDF、LinkedIn 审阅稿、标准 JSON Resume，以及现有网站可直接读取的 JSON。哪些记录可进入哪个渠道由 [允许清单](views/allowlist.json) 控制。本机私有记录的维护方式见 [导入与核对](docs/migration.md)。

### 本地生成

需要 Python 3.12 或更新版本。完整 PDF 需要 pdfLaTeX、latexmk、Latin Modern 字体和常用 LaTeX 宏包。已有 Python 环境可直接安装依赖。当前 Windows 工作区可以直接执行以下命令。

```powershell
.\.venv\Scripts\python.exe career.py validate
.\.venv\Scripts\python.exe career.py build
```

首次安装可运行 `python -m venv .venv`，激活虚拟环境后运行 `python -m pip install -r requirements.txt`。Linux/macOS 可用 `source .venv/bin/activate`，PowerShell 可用 `.\.venv\Scripts\Activate.ps1`。Ubuntu 的 TeX 软件包列表见 [构建工作流](.github/workflows/build-latex-pdf.yml)。如果只需要文本和网站数据，运行 `python career.py build --text-only`。每次构建会完整替换对应输出目录。

默认输出目录为 `build/career/general-one-page-ats/`。

| 打开什么 | 用途 |
| --- | --- |
| `resume.pdf` / `resume-static.pdf` | 一页英文简历。静态版没有嵌入链接，正文可提取 |
| `resume.tex` / `resume-static.tex` | 当次选材生成的 LaTeX |
| `linkedin.md` | 可逐节审阅并手动粘贴的 LinkedIn 草稿 |
| `website/content/resume.json` | 已有网站 `content/resume.json` 的候选输入 |
| `website/resume.json` | 通用 JSON Resume，包含已批准的项目及证书 |
| `review.json` | 本次选了哪些记录、JD 命中了哪些主题、网站缺哪些字段 |

### 岗位、篇幅与单独预览

```sh
python career.py build --profile architect
python career.py build --profile director --jd tests/fixtures/example-jd.txt
python career.py build --profile principal --length full --template reader
python career.py linkedin
python -m unittest discover -s tests -v
```

预设方向有 `general`、`staff`、`principal`、`architect` 和 `director`。示例 JD 仅用来演示主题筛选。自己的 JD 可以放在 `private/`。默认一页版按岗位选择条目，`full` 收录全部授权条目。所有版本保留真实任职头衔。已有的 `latexmk -pdf resume_ats.tex resume_ats_static.tex` 入口也会先从职业资料生成内容。

### 发布与 Git

推送源代码到 `main` 会验证数据和 PDF。审阅完成后，从 GitHub Actions 手动运行 **Build career résumé**、选 `main` 并勾选 `publish`，才会更新本页顶部的两个 PDF。发布只写 `resume-pdf` 分支，不创建 Release。生成的 PDF 不会在 `main` 制造机器人提交，因此日常推送无需为了 PDF 先 pull。若其他人或设备推进了同一源分支，仍需按普通 Git 流程同步。LinkedIn 和个人网站分别由本人审核发布。

[架构与数据模型](docs/architecture.md) · [数据 Schema](schemas/career.schema.json) · [开源方案比较](docs/research.md) · [迁移与维护流程](docs/migration.md) · [验证报告](docs/verification.md) · [Agent 指南](AGENTS.md)
