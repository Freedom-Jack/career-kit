# Career Repository

README 面向访客，主入口只放普通版 PDF 的稳定 GitHub 链接。根目录的 `career.json` 保存公开事实和逐渠道允许清单，`careerkit/` 存放实现、模板、测试与维护文档。

- 先检查 `git status`、原始出处、记录状态与渠道允许清单。保留用户尚未提交的改动。履历、日期、职责和指标必须可回查。保留“预计”“目标”“约”等限定词。
- 对新原件运行 `import-linkedin` 或 `import-resume`，把待确认事实放入被忽略的 `private/`。简历优先使用已审阅资料，网站只用于兼容性。新增真实记录沿用稳定 ID，测试资料使用独立临时目录及 `dataset: example`。
- 更新一次事实，量化值复用同一指标占位符。新增记录时在同一份 JSON 的 `allowlist` 中明确可用渠道。技术版优先亲手设计与实现；管理版强调带队交付与可核实的业务结果。真实职称原样保留。[迁移指南](careerkit/docs/migration.md)
- 运行 `python career.py validate`、`python -m unittest discover -s careerkit/tests -v` 和 `python career.py build`。有私有补充时再运行 `validate --private`。检查四份 PDF 的页数、文字、嵌入链接和视觉布局。网站契约更新时运行[集成检查](careerkit/tools/check-site.mjs)。
- 经机主确认的发布只向 `resume-pdf` 写普通 PDF 和网站专用 `website/resume.json`。`manual/` 用于本机手动上传或复制，私有原件及自由编辑的审核笔记保存在 `private/`。推送公开仓库、更改线上网站和 LinkedIn 发布均需机主确认。

日常更新先构建四份成品。模型已在本机配置时，构建会合并审阅有改动的公开文案。其他助手可运行 `python career.py review --prepare`，读取 `build/ats/request.json`，按响应 schema 给出至多三条建议。优先处理技术与管理两个方向，只发送包中允许的字段。将答复导入本机报告，等机主选定具体措辞后再修改 `career.json`。目标值、估算值和真实头衔均须保留。普通版与静态版共用一次审阅。

## Git attribution

Omit automatic AI co-author trailers, attribution footers, and session links from commit messages and pull request titles or descriptions. Preserve existing authorship and human co-author credits.
