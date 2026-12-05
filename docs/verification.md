# MVP 验证报告

2026-12-04 在本地 Windows 工作区完成。实际环境为 Python 3.14.7、TeX Live 2026 / pdfTeX 1.40.29、latexmk 4.90 和 Node 22.17.0。Python 包按仓库锁定版本安装，`pip check` 通过。网站契约测试使用网站锁定的 Zod 4.6.7 和 esbuild 0.28.2。

| 验收项 | 实际结果 |
| --- | --- |
| 改一次事实，重新生成多个渠道 | 在标记为 example 的临时副本只改一个项目指标，普通 PDF、静态 PDF、LinkedIn 草稿和两份网站 JSON 都出现新值。测试结束后核对真实资料文件字节保持一致。 |
| 岗位与 JD | 五个预设都生成一页 PDF。Staff 优先评估系统，Architect 优先迁移架构，Director 优先跨团队技术领导力。示例评估 JD 将 Director 版首条换为评估系统。实际职称、事实与指标沿用其出处。 |
| 篇幅与版式 | ATS 通用版和简洁阅读版均为一页。完整阅读版为两页，第二页从完整任职段开始。已用 Poppler 渲染检查文字边界、教育及证书行和分页。 |
| PDF 文字和链接 | pypdf 在每页提取到文本。每个已生成的普通 PDF 均有 6 个指向预期地址的链接，静态 PDF 均为 0。原有两个根目录 LaTeX 入口也实际编译成一页。 |
| 与迁移前基线逐项核对 | 将原 PDF 与重建的通用 PDF 各自提取为顺序词元，保留字母、数字、百分号和加号，忽略换行、大小写及排版标点。普通版 499 个词元、静态版 497 个词元，两组均逐个相同。 |
| LinkedIn | 已导入本人提供的 About 和 Experience，生成本地逐字段对照和独立 Markdown 草稿。官方 ZIP 解析另用带 BOM 的合成英文 CSV 测试，包括去重、忽略非职业栏目、未知栏目缺失以及冲突保留。 |
| 现有网站 | 所有便携 JSON 通过固定上游 schema。实际网站的 Zod schema 和原有 `publicResume()` 在隔离副本中读入新文件，返回 4 段任职、1 条教育和 4 组技能。两份证书在通用 JSON 中保留；缺少签发日期使它们暂缓进入网站专用输入。 |
| 隐私 | 合成测试分别覆盖私有来源、待确认、冲突、无渠道许可、被隐藏的父角色、证据定位和原始 JD。检查 PDF 文本、链接、元数据及其他产物；另用本机导入独有的词项复查全部 8 组输出和 Git 可见文件。私有知识库和构建目录均被 Git 忽略。 |
| 构建可重复 | 相同输入在两个独立目录产生逐文件相同的 SHA-256。另将 Git 可见源码复制到没有 private、build 或现有产物的目录，使用同一工具链从零生成，默认包内 9 个文件全部逐字节相同。 |
| 失败与恢复 | 非法 schema、错引用、错日期、指标占位符和重复键被拒绝。失败后上一份成功输出仍可读取，生成器拒绝替换非产物目录。 |
| GitHub Actions | actionlint 1.7.12 通过。用独立的本机 bare Git 仓库运行实际发布脚本，验证首次建分支、相同内容重复发布、拒绝过期源版本、更新已有 PDF。main 指针没有移动，产物分支只有两个 PDF，没有创建标签。 |

## 复验命令

在仓库根目录、安装了依赖的 Python 环境执行以下命令。完整范围需要 Git、Bash、pdfLaTeX 和 latexmk。

```sh
python career.py validate
python -m unittest discover -s tests -v
python career.py build
python career.py build --profile staff
python career.py build --profile principal
python career.py build --profile architect
python career.py build --profile director
python career.py build --profile director --jd tests/fixtures/example-jd.txt
python career.py build --template reader
python career.py build --length full --template reader
node tools/check-site.mjs /path/to/My-Website build/career/general-one-page-ats/website/content/resume.json
```

10 个自动化测试全部通过，含实际 PDF 编译与隔离 Git 发布测试。Windows 上 Git Bash 需要能创建本地 MSYS 进程对象。核对私有补充时运行 `python career.py validate --private`，新克隆只需运行公开校验。

本次默认普通 PDF 的 SHA-256 是 `1c5eee84c481677aeba609f90b39c78131c12cc255ba74cbb0190aa9bb730f3e`，静态版是 `169e9b066b1bf5e96d580a7754428cf674d51580ce9543bd00cf4cfb93768567`。这些摘要对应上述本机工具链和 2026-12-04 资料。其他发行版的 TeX、字体或宏包可能产生不同二进制。

验收覆盖本地生成和网站数据层，未在个人账号实际运行新工作流、部署网站、发布 LinkedIn 或向 ATS 厂商提交简历。公开 PDF 入口继续指向之前已发布的版本。
