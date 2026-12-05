# 职业资料库验证记录

2026-12-04，简历构建与增量审阅实现通过了 22 项自动化测试。GitHub Actions 在 Ubuntu 24.04、Python 3.12 的干净检出中完成校验并成功生成四份 PDF。该次运行由源码推送触发，发布步骤按预期跳过。[验收提交 89d14c9](https://github.com/Freedom-Jack/career-kit/commit/89d14c97ba48a58ff9d6ecca4d65ce01a15c0146) · [对应的 CI 运行](https://github.com/Freedom-Jack/career-kit/actions/runs/47470057395) · [后续运行](https://github.com/Freedom-Jack/career-kit/actions/workflows/build-latex-pdf.yml)

## 四份 PDF

以下数字取自该版本的实际构建。检查涵盖姓名、邮箱、任职、日期和栏目顺序。两份定向版另有目标方向标题。四份成品均用 Poppler 逐页渲染，核对了表头、项目符号和页末证书。

| 版本 | 页数 | 已核对的文字字段 | 嵌入链接 |
| --- | ---: | ---: | ---: |
| 普通版 | 1 | 19 | 6 |
| 静态版 | 1 | 19 | 0 |
| Architect | 1 | 20 | 6 |
| Engineering Leadership | 1 | 20 | 6 |

同一工具链下，普通版 SHA-256 为 `1c5eee84c481677aeba609f90b39c78131c12cc255ba74cbb0190aa9bb730f3e`，静态版为 `169e9b066b1bf5e96d580a7754428cf674d51580ce9543bd00cf4cfb93768567`。与迁移前基线相比，两者提取的顺序词元分别为 499 和 497 个，逐项相同。跨机器复核二进制摘要时需对齐 TeX、字体和宏包版本。

## 功能验收

| 场景 | 验证结果 |
| --- | --- |
| 更新一处，生成多个视图 | 在标记为 `example` 的独立数据副本修改一个指标，普通版、静态版、LinkedIn 草稿和两份网站 JSON 都出现新值。真实职业资料逐字节保持一致。 |
| 选材与措辞 | Architect 优先迁移代理、评估和实现，管理版优先跨团队决策和生产交付，经历排在技能前。只给 Architect 采用一条措辞，其他视图保留各自原文。`RAG`、全称和不同连字符能命中同两个项目。五种高级预设、JD 排序、一页版与完整阅读版均有过验证。 |
| ATS 读取与溢页 | 错误邮箱、任期、错序职称和正文中的伪栏目均触发错误。用实际 TeX 内容撑出第二页时，程序报告版本、溢出的文字行数与可精简的经历，上一份成品仍可使用。 |
| AI 审阅与用量 | 实际调用 `gpt-6.1-terra`，从 24 条公开记录生成技术版和管理版各一条建议。该批输入不含邮箱、网址或私有目录。无改动再构建时实测模型调用为零，四份 PDF、网站输入、审阅稿、请求和缓存共八个文件的摘要相同。 |
| 审阅校验与恢复 | 测试覆盖单条指标变化合并多个版本、仅指定方向变更、无效响应、失败重试、过期答复以及调用期间撤销授权。校验能识别测试中的错误数字、丢失的占位符、遗漏的目标或估算限定词、无依据的直属下属描述和重复的摘要奖项。其他自由文本语义仍由机主确认。 |
| LinkedIn 与私有资料 | 本人提供的 About、任职原文和差异保存在本机。合成 ZIP 覆盖英文 CSV、BOM、嵌套目录、去重和缺失栏目。私有来源、未确认、冲突、未授权或归属隐藏任职的记录均有隔离测试。另核对了 PDF 文字、链接、元数据、网站数据和 Git 可见文件。 |
| 现有网站 | 使用网站提交 `7448aaa` 的隔离副本及其 Zod schema，实跑 `npm run prebuild` 和 `publicResume()`，读到 4 段任职、1 条教育和 4 组技能。无效输入会停止该次构建并保留旧输入。两项缺少签发日期的证书在通用 JSON 得以保留。[网站读取代码](https://github.com/Freedom-Jack/my-website/blob/7448aaa0f5b12ba035212145e792e12377b7241f/src/features/resume/resume.ts) |
| 构建与发布 | 干净的源码副本可重建四份 PDF、LinkedIn 草稿、两份 JSON 和选材报告。历史 LaTeX 入口也已实际编译。交付文件替换失败会回滚。本机 bare Git 仓库实跑发布脚本，覆盖首次发布、重复发布、旧静态 PDF 迁移、拒绝过期提交及仅 JSON 变化的情形。actionlint 1.7.12 校验通过。 |

PDF 验收衡量的是成品的文字提取与顺序。具体招聘系统的筛选结果、首轮面试转化率、LinkedIn 手动发布和网站部署都有各自的验证条件。

## 复验命令

在仓库根目录使用已安装依赖的 Python 虚拟环境。完整测试需要 Git、Bash、pdfLaTeX 和 latexmk。[首次安装](migration.md#首次安装)

```sh
python career.py validate
python -m unittest discover -s careerkit/tests -v
python career.py build
```

构建后查看 `build/review.json` 中的 `pdfChecks`，即可得到该版本四份 PDF 的页数、链接数及已核对字段数。仅在本机已有 `private/records.json` 时运行 `python career.py validate --private`。Windows 运行发布回归时，Git Bash 需要能创建本机的 MSYS 进程对象。

验证网站契约还需要一份已安装其依赖的兼容网站工作副本。将下面的目录替换为该副本的路径。这个检查只读取网站代码并传入刚生成的 JSON。

```sh
node careerkit/tools/check-site.mjs /path/to/My-Website build/website/content/resume.json
```

本地验收环境为 Windows、Python 3.14.7、TeX Live 2026（pdfTeX 1.40.29）、latexmk 4.90 和 Node 22.17.0。Python 锁定依赖的 `pip check` 通过。网站契约测试使用网站锁定的 Zod 4.6.7 和 esbuild 0.28.2。
