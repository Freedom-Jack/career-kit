# Career Repository

公开简历优先展示。保留 README 开头的普通 PDF 和静态 PDF 入口。公开职业事实维护在 `data/career.json`，模板、生成的 TeX/PDF、LinkedIn 文案与网站数据均由构建命令产生。

- 先检查 `git status`、原始出处、记录状态与渠道允许清单。保留用户尚未提交的改动。履历、日期、职责和指标必须可回查。保留“预计”“目标”“约”等限定词。
- 对新原件运行 `import-linkedin` 或 `import-resume`，把待确认事实放入被忽略的 `private/`。简历优先使用已审阅资料，网站只用于兼容性。新增真实记录沿用稳定 ID，测试资料使用独立临时目录及 `dataset: example`。
- 更新一次事实，按需调整选材或渠道表述。量化值复用同一指标占位符。每次人工判断新内容的公开范围，逐渠道更新 `views/allowlist.json`。公开 Git 历史与原始证据之间的边界见 [迁移指南](docs/migration.md)。
- 运行 `python career.py validate`、`python -m unittest discover -s tests -v` 和 `python career.py build`。有私有补充时再运行 `validate --private`。检查 PDF 的页数、文字、嵌入链接和视觉布局；网站契约更新时用实际网站代码运行 [集成检查](tools/check-site.mjs)。
- 发布个人资料、推送到公开仓库或更改线上网站需要机主当次确认。LinkedIn 只生成手动审阅稿。保留 PDF 专用分支与稳定文件名。

## Git attribution

Omit automatic AI co-author trailers, attribution footers, and session links from commit messages and pull request titles or descriptions. Preserve existing authorship and human co-author credits.
