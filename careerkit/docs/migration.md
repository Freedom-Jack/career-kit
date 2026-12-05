# 职业资料库维护指南

## 首次安装

在仓库根目录操作。生成 PDF 需要 Python 3.12 或更高版本、`latexmk`、pdfLaTeX 和 Latin Modern 字体。Windows 可以安装 TeX Live。Ubuntu 的软件包及安装命令已列在工作流中。[TeX Live 安装手册](https://tug.org/texlive/doc/texlive-en/texlive-en.pdf#page=10) · [Ubuntu 构建工作流](../../.github/workflows/build-latex-pdf.yml)

Windows PowerShell 可直接使用虚拟环境里的解释器。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r careerkit/requirements.txt
.\.venv\Scripts\python.exe career.py build
```

macOS 或 Linux 可运行 `python3 -m venv .venv`、`source .venv/bin/activate` 和 `python -m pip install -r careerkit/requirements.txt`。下文的 `python` 指这个虚拟环境中的解释器。在 Windows 上也可以一直用上面的完整路径。

## 日常使用

1. 在 `career.json` 找到相关记录，更新事实、出处和 `asOf`。例如，迁移项目使用 `claims.migration-agent.metrics.effort` 保存目标，句子引用 `{effort}`。有新依据时更新指标，并保留与证据一致的“目标”“约”等限定。新增事实要在同一文件的 `allowlist` 明确允许的渠道。[编辑职业资料](../../career.json)
2. 运行 `python career.py build`。它会校验资料、生成四份 PDF，再检查页数、文字读取顺序和链接。报超页时，提示会给出版本、溢出页上的文字行数和可先精简的经历。上次通过检查的 PDF 保留在原处。
3. 查看受影响的成品。启用了 AI 就打开本地审阅稿，采纳的措辞写回职业资料，再构建一次。提交到 Git 的是你确认的源数据。

| 用途 | 本地成品 |
| --- | --- |
| 普通版，网站和访客使用 | `QijinXu_Resume.pdf` |
| 静态版，与普通版共用文案，嵌入链接数为零 | `manual/QijinXu_Resume_Static.pdf` |
| Architect，突出亲手设计、实现和生产验证 | `manual/QijinXu_Resume_Architect.pdf` |
| Engineering Leadership，突出跨团队决策、交付与业务结果 | `manual/QijinXu_Resume_Engineering_Leadership.pdf` |
| 手动更新 LinkedIn | `manual/LinkedIn/draft.md` 供复制，`manual/LinkedIn/review.md` 可打开本机导入差异 |
| 查看简历改稿建议 | `manual/简历审阅.md` |
| 给网站或其他工具读 | `build/website/content/resume.json` 适配现有网站。`build/website/resume.json` 是通用 JSON Resume |

`build/review.json` 保存选材结果、网站字段缺口和本次 PDF 检查。只想更新文字和 JSON 时，运行 `python career.py build --text-only` 即可跳过 PDF 生成与验证。

## 简历审阅

第一次启用自动审阅时，在已登录 Codex CLI 的本机选择一个可用模型。下面是本项目实测的 Terra 配置。成功后模型选择和缓存保存在本机的 `build/ats/state.json`。[Codex 非交互模式](https://developers.openai.com/codex/noninteractive/)

```sh
python career.py review --model gpt-6.1-terra
```

之后仍然只运行日常构建命令。有变化的公开文案与事实依据会合并为一次请求，普通版与静态版共享文案。相同输入会复用结果，额外模型调用为零。只改资料日期 `asOf` 会复用审阅，修改审阅提示或响应格式会重新计算待审范围。候选改稿最多三条。GitHub Actions 执行格式和数据检查，模型审阅在本机发起。

模型调用失败时，PDF 仍可正常生成，本机保留待审请求。同一请求的自动构建会跳过重试。已配置模型的机器可以运行 `python career.py review` 重试。首次设置模型若失败，重跑带 `--model` 的命令。

**使用已有的 AI 对话。** 运行 `python career.py review --prepare`，把 `build/ats/request.json` 中的本次变更和响应格式交给助手。把答复存为本地文件后，运行 `python career.py review --import-result build/ats/answer.json`。答复要带当前的 `requestId`，可以返回零条建议。过期答复会被拒绝。[响应格式](../schemas/review-response.schema.json)

**采纳一条建议。** 打开 `manual/简历审阅.md`，核对原句、建议句、理由和事实出处。把保留了指标占位符的措辞复制到对应贡献中。技术版使用 `profileWording.architect`，管理版使用 `profileWording.director`，普通版与静态版共用 `profileWording.general`。共享摘要在 `identity.summary`，获奖语句由生成器追加。正式职称与实际管理范围仍以来源记录为准。

如果想跟踪投递效果，可在 `private/` 按版本和岗位方向记下相近岗位的投递数、日期和首轮面试数。

## 发布到 GitHub

访客和个人网站都可以长期使用[普通版 PDF 链接](https://github.com/Freedom-Jack/career-kit/blob/resume-pdf/QijinXu_Resume.pdf)。

| 操作 | GitHub 上的结果 |
| --- | --- |
| 推送到 `main` 或 `codex/**`，或提出 pull request | 工作流校验源码、跑测试、生成并检查四份 PDF |
| 在 `main` 手动运行工作流并勾选 `publish` | 校验通过后，将普通 PDF 和网站专用 JSON 更新到 `resume-pdf` |
| 上传定向版或更新 LinkedIn | 从本机 `manual/` 选择文件或复制文字，由机主在目标平台完成 |

要发布时，确认远端 `main` 的最新提交就是已审阅的版本。在 GitHub 的 **Actions → Build career résumé → Run workflow** 选择 `main`，勾选默认关闭的 `publish`。如果验证期间 `main` 又有新提交，需核对新版本并重新运行。首次按此流程发布时，产物分支上的历史静态 PDF 会被移除。[工作流](../../.github/workflows/build-latex-pdf.yml) · [发布脚本](../tools/publish-pdfs.sh)

生成 PDF 不会给源码分支增加提交，所以日常构建后可以正常推送。只有远端同一源码分支出现本地缺少的提交时，才需要先同步。发布也不需要创建 GitHub Release。

## 网站数据

现有网站在构建时读取自己仓库里的 `content/resume.json`。本库生成的 `build/website/content/resume.json` 与这个输入对应。首次获准发布后，网站可从固定地址 `https://raw.githubusercontent.com/Freedom-Jack/career-kit/resume-pdf/website/resume.json` 取回文件。[已验证的网站读取逻辑](https://github.com/Freedom-Jack/my-website/blob/7448aaa0f5b12ba035212145e792e12377b7241f/src/features/resume/resume.ts)

网站侧只需接入一次。机主确认修改网站后，在网站的 Node 24 环境中使用这两步。

1. 将本库的同步脚本复制为网站的 `tools/sync-site.mjs`。[同步脚本](../tools/sync-site.mjs)
2. 在网站 `package.json` 的 `scripts` 中加入 `"prebuild": "node tools/sync-site.mjs"`。若已有 `prebuild`，将同步命令接入已有步骤。下次 `npm run build` 会先用网站自身的 Zod schema 验证下载的数据，再替换输入文件。下载或验证失败会保留旧输入并停止这次构建。

用 `CAREER_RESUME_URL` 可以指定本地测试服务器上的 JSON。网站契约的独立验证命令见[验证记录](verification.md#复验命令)。

## 已导入的来源

| 来源 | 本次用途 | 保留位置 |
| --- | --- | --- |
| 当前 PDF 和对应 TeX 版本 | 提取文本，按雇主和任职月份拆成 4 段经历、10 项贡献，保留原来的指标、奖项、教育与证书 | 公开记录通过 source 指向固定 Git 版本。本机另留原始 PDF 与按页提取的文本。[迁移版本](https://github.com/Freedom-Jack/career-kit/blob/41d5c03391ebf36e0d5f962ac494a844694f3054/resume_ats.tex) |
| 压缩经验描述之前的版本 | 保存更长的项目措辞，便于今后选材 | 本机原始 TeX 和固定 Git 历史。[历史版本](https://github.com/Freedom-Jack/career-kit/blob/ee165a8/resume_ats.tex) |
| 本人提供的 LinkedIn 栏目 | 按雇主、起始月份匹配任职，保留原文和待审差异 | 本机 `private/knowledge/` 的快照、比较报告与审阅笔记。新增候选事实在 `private/records.json` |
| 个人网站的 résumé 页及其 schema | 核对栏目、日期格式、公开字段和输入文件路径 | 网站消费端适配与兼容性测试。[网站页面](https://qijinxu.com/resume/) |

## 复现或补充导入

以下路径是示例，请换成本机已有的 PDF、TeX、粘贴 JSON 或官方归档。LinkedIn 的两个命令对应不同输入，按手上的材料选一个。官方 ZIP 也可以换成已解压目录。

```sh
python career.py import-resume private/inbox/previous-resume.pdf
python career.py import-linkedin private/inbox/linkedin-paste.json
python career.py import-linkedin private/inbox/Basic_LinkedInDataExport.zip
```

导入会生成本机快照和核对材料。若另行整理了 `private/records.json`，运行 `python career.py validate --private` 连同这份补充一起校验。

- 粘贴格式为 JSON 对象。可给出 `summary`、`headline` 和 `positions` 等已取得的职业栏目。每段任职包含 `company`、`title`，可附 `start`、`end`、`employmentType`、`location`、`description`。缺少某个栏目时整个字段省略，当前任职的已知开放结束日期可写为空字符串。
- 官方英文 CSV 导入识别 Profile、Positions、Skills、Projects、Education、Honors 和 Certifications，支持 UTF-8 BOM 和嵌套目录。只读选定栏目，跳过联系人、照片及无关个人字段。若导出语言、列名或格式有变，先与原件对照，必要时使用手动 JSON。
- PDF/TeX 按源文件摘要归档。LinkedIn 按归一化内容摘要保存，整行重复会合并。重导同一快照会用当前知识库重算 `comparison.json`。摘要与 `sourceRow` 支持回查，原文作为历史证据保留。
- 比对先用雇主和起始月份，再尝试同一雇主下的相同职位。存在多种解释、头衔或日期有差异、新经历、没有提供的栏目都分别标记。教育、项目、技能、奖项和证书按名称匹配，同名奖项参考年份，并比较已提供的字段。自然语言差异留给本人审核。
- 保存新私有事实时在 `private/records.json` 下声明 `scope: private` 的来源和记录。记录可引用公开角色 ID，新记录需使用独立 ID。待确认资料设为 `pending`，相互矛盾的主张可设为 `conflict`。保留原始指标口径，估算与目标分别使用 `estimate`、`target`。
- 机主逐条确认公开范围后，提炼可公开的事实、措辞和出处，在 `career.json` 中维护它，按需加入同一文件的 `allowlist`。私有证据与旧快照继续留在本机。已晋升的私有候选可以改为 `retired`，并在私有笔记中指向新的公开 ID。本机私有目录由机主备份，Git 忽略规则不提供加密。

## 高级选材与审阅

日常的四份成品使用固定方向。遇到特定岗位时，可以用本地 JD 另建一个审阅目录。例如，下面的命令使用仓库自带的测试 JD，可直接试运行。实际投递时换成你保存在本机的文本文件。

```sh
python career.py build --profile architect --jd careerkit/tests/fixtures/example-jd.txt
```

输出在 `build/career/`。可选方向有 `general`、`architect`、`director`、`staff`、`principal`。其中 `director` 是管理方向的选材标识。自定义构建还支持 `--length full` 和 `--template reader`。岗位和 JD 决定已获准经历的顺序与取舍，真实职称沿用职业资料库。[选材配置](../views/profiles.json)

旧 LaTeX 入口 `latexmk -pdf resume_ats.tex resume_ats_static.tex` 仍可在仓库根目录使用，结果写入 `build/latexmk/`。
