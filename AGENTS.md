# Career Repository

README 面向来查看简历的访客。首屏保留普通版 PDF 的稳定链接，维护说明放在折叠区。公开职业事实和各渠道的发布许可都在根目录的 [career.json](career.json)。

## 更新职业资料

- 先查看 `git status`、原始出处和记录状态。保留现有改动、稳定 ID、真实职称、任期与指标口径。目标值、估算值和团队协作范围要保留原意。
- 新的 PDF、TeX、LinkedIn 导出或机主粘贴的原文先导入本机 `private/`。冲突和待确认内容保留出处。网站只提供版式和数据契约。测试样本使用临时目录及 `dataset: example`。[导入流程](careerkit/docs/migration.md#复现或补充导入)
- 事实变化改 `statement` 或 `metrics`，新增记录在同一文件的 `allowlist` 中明确渠道。机主认可的定向措辞存入 `profileWording`。普通版和静态版共用 `general`。`architect` 强调亲手设计和实现，`director` 生成 Engineering Leadership 版。[数据模型与选材](careerkit/docs/architecture.md#怎么选材)

## 构建与审阅

在仓库根目录的 Python 虚拟环境中运行。首次安装和 Windows 命令见[维护指南](careerkit/docs/migration.md#首次安装)。

```sh
python career.py validate
python -m unittest discover -s careerkit/tests -v
python career.py build
```

- 检查四份 PDF 的页数、可提取文字、栏目顺序与链接。调整模板后逐页看渲染结果。存在 `private/records.json` 时可加做 `validate --private`。涉及网站字段时，使用网站自身的 schema 和读取函数复验。[验证命令](careerkit/docs/verification.md#复验命令)
- 已配置模型时，日常构建会合并审阅有变化的公开文案。使用当前对话协助时，先运行 `python career.py review --prepare`，只用 `build/ats/request.json` 中的变更，按响应格式返回最多三条建议，再用 `review --import-result` 导入。机主确认具体建议后才修改职业资料。[审阅与采纳](careerkit/docs/migration.md#简历审阅) · [响应 schema](careerkit/schemas/review-response.schema.json)

## 发布

按机主授权的目标推送源码、更新网站或发布 LinkedIn。源码分支忽略 `manual/`、`build/`、`private/` 和根目录生成的 PDF。从 `main` 手动发布时，`resume-pdf` 接收普通 PDF 和 `website/resume.json`。[GitHub 发布流程](careerkit/docs/migration.md#发布到-github)

## Git attribution

Omit automatic AI co-author trailers, attribution footers, and session links from commit messages and pull request titles or descriptions. Preserve existing authorship and human co-author credits.
