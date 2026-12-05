# 职业资料库验证报告

2026-12-04 在本地 Windows 工作区完成。实际环境为 Python 3.14.7、TeX Live 2026 / pdfTeX 1.40.29、latexmk 4.90 和 Node 22.17.0。Python 包按仓库锁定版本安装，`pip check` 通过。网站契约测试使用网站锁定的 Zod 4.6.7 和 esbuild 0.28.2。

| 验收项 | 实际结果 |
| --- | --- |
| 改一次事实，重新生成多个渠道 | 在标记为 example 的临时副本只改一个项目指标，普通 PDF、静态 PDF、LinkedIn 草稿和两份网站 JSON 都出现新值。测试结束后核对真实资料文件字节保持一致。 |
| 四份日常简历 | 普通版独占根目录，静态、Architect、Engineering Leadership 位于 `manual/`。四份 PDF 均为一页，有可提取文字。逐页渲染检查了表头、项目符号、各段日期和末尾证书。 |
| 选材 | Architect 版依次展示迁移代理、评估体系、邮件代理。Engineering Leadership 版先展示跨团队技术方向和生产交付，Experience 排在 Technical Skills 前。方向标签与实际任职头衔分别显示。可选岗位和 JD 仍使用同一选择器。 |
| 历史版式基线 | 此前也验证过五套目标预设、评估 JD 调序、单页阅读版和两页完整阅读版。它们可以通过高级参数单独生成，日常构建只交付四份。 |
| PDF 文字和链接 | 普通与两份定向 PDF 各有 6 个指向预期地址的链接，静态版为 0。历史 LaTeX 命令也实际编译成一页，所有辅助文件写入 `build/latexmk/`。 |
| ATS 格式 | 普通与静态版各核对 19 项文本字段，两份定向版本各 20 项。四页分别用 Poppler 渲染检查。错误邮箱、日期、错序职称和出现在正文中的伪栏目均被拒绝。实际 TeX 溢页样本报告版本、溢出行数和可精简的具体贡献，并保留前一次 PDF。 |
| 岗位与改稿 | `RAG`、全称和不同连字符均匹配两个有证据的项目。单独认可 Architect 措辞只影响该版本。校验拦截新增数字、丢失指标占位符、把目标或估算写成实绩、凭空加入直属下属和在摘要中重复生成奖项。自由文本语义仍需机主审核。 |
| AI 与用量 | 本机通过 Codex CLI 实际调用 `gpt-6.1-terra`，返回 Architect 与 Engineering Leadership 各一条建议。首次输入含 24 条公开记录，未包含邮箱、网址和私有资料。合成变更测试覆盖一个指标一次审阅多个版本、仅改技术版只发送该版本、相同请求零调用、模型中断重试、过期答复和审阅中撤销授权。 |
| 与迁移前基线逐项核对 | 将原 PDF 与重建的通用 PDF 各自提取为顺序词元，保留字母、数字、百分号和加号，忽略换行、大小写及排版标点。普通版 499 个词元、静态版 497 个词元，两组均逐个相同。 |
| LinkedIn | 已导入本人提供的 About 和 Experience，生成本地逐字段对照和独立 Markdown 草稿。官方 ZIP 解析另用带 BOM 的合成英文 CSV 测试，包括去重、忽略非职业栏目、未知栏目缺失以及冲突保留。 |
| 现有网站 | 在网站默认分支 `master@7448aaa` 的隔离副本应用接入补丁，实际运行 `npm run prebuild`，通过 HTTP 获取新 JSON 并运行网站的 Zod schema。模拟无效响应时旧输入逐字节保留。实际 `publicResume()` 读出 4 段任职、1 条教育和 4 组技能。两项无签发日期的证书在通用 JSON 中保留。 |
| 隐私 | 合成测试分别覆盖私有来源、待确认、冲突、无渠道许可、被隐藏的父角色、证据定位和原始 JD。用本机导入独有的词项复查四份 PDF 的文字、链接、元数据、可复制文案、网站数据和 Git 可见文件。私有知识库、手动上传目录与本地构建物均被 Git 忽略。 |
| 构建可重复 | 比对整理前的知识库和允许清单，全部公开事实及授权相同。将 Git 可见源码复制到没有 private、build 或现有产物的目录后，四份 PDF、LinkedIn 草稿、两份 JSON 和选材报告均逐字节重现。核对入口只在私有材料确实存在时显示本机链接。 |
| 失败与恢复 | 非法 schema、错引用、错日期、指标占位符和重复键被拒绝。交付中途遇到不能替换的文件时回滚此前已更新的文件。 |
| GitHub Actions | actionlint 1.7.12 通过。独立本机 bare Git 仓库运行实际发布脚本，覆盖首次发布、重复无变化、从旧静态 PDF 分支迁移、拒绝过期版本、仅 JSON 变化时更新。main 指针保持原值，产物分支只有普通 PDF 与严格网站 JSON，手动材料未进入该分支。 |

## 复验命令

在仓库根目录、安装了依赖的 Python 环境执行以下命令。完整范围需要 Git、Bash、pdfLaTeX 和 latexmk。

```sh
python career.py validate
python -m unittest discover -s careerkit/tests -v
python career.py build
node careerkit/tools/check-site.mjs /path/to/My-Website build/website/content/resume.json
```

22 个自动化测试全部通过，含实际 PDF 编译、手动交付材料的隐私边界、增量审阅与隔离 Git 发布测试。Windows 上 Git Bash 需要能创建本地 MSYS 进程对象。核对私有补充时运行 `python career.py validate --private`，新克隆只需运行公开校验。

本次默认普通 PDF 的 SHA-256 是 `1c5eee84c481677aeba609f90b39c78131c12cc255ba74cbb0190aa9bb730f3e`，静态版是 `169e9b066b1bf5e96d580a7754428cf674d51580ce9543bd00cf4cfb93768567`。这些摘要对应上述本机工具链和 2026-12-04 资料。其他发行版的 TeX、字体或宏包可能产生不同二进制。

远端分支的运行记录见 [GitHub Actions](https://github.com/Freedom-Jack/career-kit/actions/workflows/build-latex-pdf.yml?query=branch%3Acodex%2Fcareer-ssot)。本机 ATS 验收覆盖 PDF 提取与文本顺序。招聘方系统的实际解析、岗位筛选和面试转化率需独立验证。网站、LinkedIn 和面向访客的 PDF 有各自的发布步骤。
