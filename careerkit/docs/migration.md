# 首次导入与日常维护

## 日常使用

用任意文本编辑器打开根目录的 [career.json](../../career.json)。要改某个项目的成果，搜索项目名，修改相应 `metrics` 下的 `display` 并更新 `asOf`。文字描述在 `statement`，原有的指标占位符继续引用同一份值。新增记录时在本文件的 `allowlist` 写明可用渠道。也可以把新事实和出处交给 AI 助手，让它完成同样的编辑。

首次安装需要 Python 3.12+、pdfLaTeX、latexmk 和 Latin Modern 字体。在仓库根目录运行 `python -m venv .venv` 并激活它，然后执行 `python -m pip install -r careerkit/requirements.txt`。Linux/macOS 虚拟环境可用 `source .venv/bin/activate` 激活，Windows 可直接调用 `.\.venv\Scripts\python.exe`。Ubuntu 的 TeX 软件包列在[工作流](../../.github/workflows/build-latex-pdf.yml)。

```sh
python career.py build
```

| 找什么 | 本地位置 |
| --- | --- |
| 普通版 | `QijinXu_Resume.pdf`。可在网站放 [GitHub 预览链接](https://github.com/Freedom-Jack/career-kit/blob/resume-pdf/QijinXu_Resume.pdf) |
| 静态版 | `manual/QijinXu_Resume_Static.pdf`。没有嵌入链接 |
| 动手技术版 | `manual/QijinXu_Resume_Architect.pdf`。优先迁移代理、评估体系和系统实现 |
| 管理方向版 | `manual/QijinXu_Resume_Engineering_Leadership.pdf`。突出跨团队决策、交付和业务结果 |
| 简历审阅 | `manual/简历审阅.md` 展示原句、建议、理由和事实出处，供机主确认 |
| LinkedIn | `manual/LinkedIn/draft.md` 供手动复制。`review.md` 打开私有核对笔记和原始差异 |
| 网站 | `build/website/content/resume.json` 符合现有网站的输入契约。便携 JSON Resume 在 `build/website/resume.json` |

只有手动勾选 GitHub Actions 的 `publish`，普通 PDF 和网站 JSON 才会更新到 `resume-pdf`。手动上传材料始终留在本机。源码分支不会收到 PDF 构建提交，其他人推进同一源码分支时才需要同步。

## 简历审阅

日常运行 `python career.py build`。四份 PDF 须为一页，且可按版式顺序回读姓名、邮箱、职称、日期和栏目。超页时保留上次成功的 PDF，提示具体版本、多出的行数和可优先精简的经历。机器检查结果在 `build/review.json` 的 `pdfChecks`。

首次启用 AI 时，在装有已登录 Codex CLI 的本机运行一次以下命令。模型名称可换成该账户可用的名称。选择保存在本机，之后每次构建都会合并审阅发生变化的公开文案。GitHub Actions 全程离线审阅文案，仅使用本地规则。

```sh
python career.py review --model gpt-6.1-terra
```

普通版和静态版共享一次文案审阅。一个指标影响多个方向时也只发一次请求。成功结果按公开条目和使用它的版本缓存。相同内容重复构建的模型调用为零。断网或响应无效时，本机保留待审请求，同一输入的自动构建会跳过重试。恢复后可运行 `python career.py review`。清理 `build/ats/` 会同时清除本机模型选择和缓存。[Codex 非交互模式](https://developers.openai.com/codex/noninteractive/)

也可以用当前 AI 对话或其他工具完成同一流程。运行 `python career.py review --prepare`，把 `build/ats/request.json` 中的本次变更与[响应格式](../schemas/review-response.schema.json)交给助手，将返回的 JSON 存到本地后运行 `python career.py review --import-result build/ats/answer.json`。答复需带相同的 `requestId`，可以返回零条建议。只有本地 Markdown 审阅报告会显示候选改稿。

打开 `manual/简历审阅.md` 查看结果。采纳某个版本的建议时，在同一个 `career.json` 将报告提供的占位符原文写入对应贡献的 `profileWording.architect`、`profileWording.director` 或 `profileWording.general`。共享摘要在 `identity.summary`。奖项会由模板追加。新增事实、调整数值或更新所有渠道时，仍然直接改 `statement` 或 `metrics`。重新构建后检查版式。

若要判断实际投递效果，可在 `private/` 中按方向和使用的源码提交记下相近岗位的投递数、首轮面试数与日期。同一岗位可能受其他因素影响，报告只列可核对的提取问题与改稿。

## 网站数据

网站已有的页面读取 `content/resume.json`。新版工作流首次获准发布后，网站可在每次构建时从固定地址取回经过公开审核的数据。网站使用 Node 24。将[同步脚本](../tools/sync-site.mjs)放到网站仓库的 `tools/sync-site.mjs`，把 `"prebuild": "node tools/sync-site.mjs"` 加入该网站 `package.json` 的 `scripts`。以后运行 `npm run build` 即会刷新数据，先用网站自身的 Zod schema 验证，再替换输入文件。下载或校验失败会停止这次构建，保留上一份输入。这一步属于网站项目的一次性接入。

默认数据地址是 `https://raw.githubusercontent.com/Freedom-Jack/career-kit/resume-pdf/website/resume.json`。本地集成检查可用 `CAREER_RESUME_URL` 指向测试服务器。

本次工作区已准备好网站侧的 `build/website/connect-website.patch`。它包含上述脚本和 prebuild 配置，已对网站默认分支 `master` 的版本 `7448aaa` 实测。确认接入时可在该网站的工作副本应用这个补丁，之后页面会在每次网站构建时取用最近批准的版本。

## 已导入的来源

| 来源 | 本次用途 | 保留位置 |
| --- | --- | --- |
| 当前 PDF 和对应 TeX 版本 | 提取文本，按雇主和任职月份拆成 4 段经历、10 项贡献，保留原来的指标、奖项、教育与证书 | 公开记录通过 source 指向固定 Git 版本。本机另留原始 PDF 与按页提取的文本。[迁移版本](https://github.com/Freedom-Jack/career-kit/blob/41d5c03391ebf36e0d5f962ac494a844694f3054/resume_ats.tex) |
| 压缩经验描述之前的版本 | 保存更长的项目措辞，便于今后选材 | 本机原始 TeX 和固定 Git 历史。[历史版本](https://github.com/Freedom-Jack/career-kit/blob/ee165a8/resume_ats.tex) |
| 本人提供的 LinkedIn 栏目 | 按雇主、起始月份匹配任职，保留原文和待审差异 | 本机 `private/knowledge/` 的快照、比较报告与审阅笔记；新增候选事实在 `private/records.json` |
| 个人网站的 résumé 页及其 schema | 核对栏目、日期格式、公开字段和输入文件路径 | 网站消费端适配与兼容性测试。[网站页面](https://qijinxu.com/resume/) |

## 复现或补充导入

以下命令在仓库根目录运行。原始归档可以留在机主指定的本地位置。将官方 ZIP 换成已解压目录也可以。

```sh
python career.py import-resume private/inbox/previous-resume.pdf
python career.py import-linkedin private/inbox/linkedin-paste.json
python career.py import-linkedin private/inbox/Basic_LinkedInDataExport.zip
python career.py validate --private
```

- 粘贴格式为 JSON 对象。可给出 `summary`、`headline` 和 `positions` 等已取得的职业栏目。每段任职包含 `company`、`title`，可附 `start`、`end`、`employmentType`、`location`、`description`。缺少某个栏目时整个字段省略，当前任职的已知开放结束日期可写为空字符串。
- 官方英文 CSV 导入识别 Profile、Positions、Skills、Projects、Education、Honors 和 Certifications，支持 UTF-8 BOM 和嵌套目录。只读选定栏目，跳过联系人、照片及无关个人字段。若导出语言、列名或格式有变，先与原件对照，必要时使用手动 JSON。
- PDF/TeX 按源文件摘要归档。LinkedIn 按归一化内容摘要保存，整行重复会合并。重导同一快照会用当前知识库重算 `comparison.json`。摘要与 `sourceRow` 支持回查，原文作为历史证据保留。
- 比对先用雇主和起始月份，再尝试同一雇主下的相同职位。存在多种解释、头衔或日期有差异、新经历、没有提供的栏目都分别标记。教育、项目、技能、奖项和证书按名称匹配，同名奖项参考年份，并比较已提供的字段。自然语言差异留给本人审核。
- 保存新私有事实时在 `private/records.json` 下声明 `scope: private` 的来源和记录。记录可引用公开角色 ID；同一 ID 不允许覆盖。待确认资料设为 `pending`，相互矛盾的主张可设为 `conflict`。保留原始指标口径，预测和目标使用 `estimate`、`target`。
- 机主逐条确认公开范围后，提炼可公开的事实、措辞和出处，在 `career.json` 中维护它，按需加入同一文件的 `allowlist`。私有证据与旧快照继续留在本机。已晋升的私有候选可以改为 `retired`，并在私有笔记中指向新的公开 ID。本机私有目录由机主备份，Git 忽略规则不提供加密。

## 高级选材与审阅

1. `python career.py validate` 检查公开资料，有本地补充时再运行 `validate --private`。仅刷新文案与网站数据可运行 `python career.py build --text-only`。
2. 日常选材报告在 `build/review.json`。特定岗位或 JD 可用 `python career.py build --profile director --jd private/job.txt` 生成单独的 `build/career/` 审阅包。技术与管理预设在 `careerkit/views/profiles.json`，岗位名称是选材方向。
3. 旧版 LaTeX 命令 `latexmk -pdf resume_ats.tex resume_ats_static.tex` 仍在仓库根目录可用，其辅助文件和 PDF 写到 `build/latexmk/`。普通维护只需日常构建命令。
