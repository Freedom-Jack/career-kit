# 研究与方案选择

调研于 2026-12-04。项目沿用已有的 pdfLaTeX 版式，用 JSON Resume 对外交换数据。选择时考虑了单页 PDF 的可读性、现有网站的输入格式，以及能否长期用普通编辑器和 Git 维护带出处的事实。下面列出当时核对的版本。

| 方案 | 数据、排版和筛选 | Git、网站与 Agent | 本项目的取舍 |
| --- | --- | --- | --- |
| JSON Resume | 开放的 JSON Schema，涵盖任职、项目、技能、证书等，生态有 HTML 主题，具体 PDF 分页取决于渲染器。 | 纯文本容易比较，适合网站与工具交换。调研时官方参考文档列出的版本是 1.11.0，规范已迁入官方 monorepo。 | 采用为公开交换格式。职业资料库另行保存出处、冲突、授权与岗位选材规则。[规范](https://jsonresume.org/schema) · [迁移公告](https://github.com/jsonresume/resume-schema) |
| RenderCV | YAML、JSON Schema、独立设计配置和 Typst 主题，有严格校验与 PDF 渲染。 | 可在 Git 中审阅，官方还提供 Agent skill。可从职业库增加一个适配器。 | v2.8 是本次核对的发布版本。它适合日后更换排版引擎，本期迁移会增加重新验收现有单页、字体和链接的成本。 [官方文档](https://docs.rendercv.com/) · [v2.8](https://github.com/rendercv/rendercv/releases/tag/v2.8) |
| Reactive Resume | 可视化编辑器、结构化简历、模板与导出，v6 提供浏览器内 PDF 排版。 | 可以自托管、导入导出 JSON。以应用为编辑中心会多出一次同步和应用升级。 | 适合交互式设计。当前需要的是一个本地命令和已有网站接口。v6.1.2 于 2026-11-30 发布。 [项目文档](https://docs.rxresu.me/) · [v6.1.2](https://github.com/reactive-resume/reactive-resume/releases/tag/v6.1.2) |
| YAMLResume | YAML 与 schema、CLI、模板、PDF，提供 LaTeX 和 Typst 渲染选择。 | 数据便于 Git 与 Agent 编辑，另有渲染工具链及容器。 | v0.20.0 是调研时核对的版本。适合新建 YAML 简历，本库已有 TeX 版式，采用它仍需编写 LinkedIn 核对和网站适配。[官方文档](https://yamlresume.dev/docs) · [v0.20.0](https://github.com/yamlresume/yamlresume/releases/tag/v0.20.0) |

Python 的 jsonschema 负责数据校验，pypdf 检查生成的 PDF。这个仓库自己维护出处、冲突、渠道授权和表述选择。依赖装好后，PDF、LinkedIn 草稿和网站 JSON 都可以在本机离线生成。启用 AI 审阅的机器会在有待审变更时调用所选模型。[实际数据流](architecture.md)

## 可复查的兼容性决定

- 便携 JSON 根据固定版本 v1.2.1 的 Draft 7 schema 离线校验。仓库内规范文件的 SHA-256 为 `8911e912ee487954b10cb59da39265c7e62ef7cba5973706d125448adc853969`。升级时同时重跑导出与网站契约测试。[仓库内的 schema](../schemas/upstream/jsonresume-v1.2.1.json) · [MIT 许可](../schemas/upstream/LICENSE-jsonresume.md) · [上游固定版本](https://github.com/jsonresume/resume-schema/tree/v1.2.1) · [维护位置](https://github.com/jsonresume/jsonresume.org/tree/0bfe362e87bf2109b6b75360b77db93d396fe595/packages/schema)
- 网站的页面、公开 JSON 和结构化数据共用它自己的 `content/resume.json`。它采用严格 Zod 对象，教育需要 `degree`，证书需要日期，职业经历需要至少一条贡献。因此输出两个 JSON，分别面对现有网站和通用消费者。本人指定的 AI 网站文案没有参与资料迁移。[网站 schema](https://github.com/Freedom-Jack/My-Website/blob/7448aaa0f5b12ba035212145e792e12377b7241f/src/features/resume/schema.ts) · [网站读取和导出逻辑](https://github.com/Freedom-Jack/My-Website/blob/7448aaa0f5b12ba035212145e792e12377b7241f/src/features/resume/resume.ts)
- LinkedIn 的授权来源是本人粘贴的职业栏目或本人下载的官方归档。工具只做本地解析、比对和草稿生成。首轮使用了本人提供的 About 与 Experience 原文。[LinkedIn 官方导出说明](https://www.linkedin.com/help/linkedin/answer/a1339364/downloading-your-account-data)

## 常用简历的审阅依据

- Architect 参考企业 AI 岗位中可用已有经历举证的部分，包括架构决策、评估及生产落地。Engineering Leadership 参考跨团队决策、客户需求与业务交付。岗位要求用于选择写作重点，职责与成果仍以职业资料库的证据为准。[Anthropic 的 Applied AI Engineer](https://job-boards.greenhouse.io/anthropic/jobs/5057647008) · [Decagon 的 Engineering Manager, Agent Product](https://jobs.ashbyhq.com/decagon/2f64e63b-e825-4fdc-89be-978ae22e4ad4)
- 文本读取问题可以直接用 PDF 复现，因此交给程序按字段检查。措辞是否切合岗位由可选的 AI 与机主审阅。实际投递成效要结合相近岗位的首轮面试反馈来判断。[Greenhouse 的解析说明](https://support.greenhouse.io/hc/en-us/articles/200989175-Unsuccessful-resume-parse) · [项目验证记录](verification.md)
