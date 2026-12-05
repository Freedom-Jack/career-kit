# 研究与方案选择

调研时间为 2026-12-04。选择标准是能否保住已有的一页 PDF、能否接入现有网站，以及几年后能否用普通编辑器继续维护。项目状态取自当日上游资料。

| 方案 | 数据、排版和筛选 | Git、网站与 Agent | 本项目的取舍 |
| --- | --- | --- | --- |
| JSON Resume | 开放的 JSON Schema，涵盖任职、项目、技能、证书等，生态有 HTML 主题，具体 PDF 分页取决于渲染器。 | 纯文本容易比较，适合网站与工具交换。当前规范为 1.11.0，旧仓库已迁入官方 monorepo。 | 采用为公开交换格式。留在本地的证据、冲突、授权与岗位选材有单独的数据模型。 [规范](https://jsonresume.org/schema) · [迁移公告](https://github.com/jsonresume/resume-schema) |
| RenderCV | YAML、JSON Schema、独立设计配置和 Typst 主题，有严格校验与 PDF 渲染。 | 可在 Git 中审阅，官方还提供 Agent skill。可从职业库增加一个适配器。 | v2.8 是本次核对的发布版本。它适合日后更换排版引擎，本期迁移会增加重新验收现有单页、字体和链接的成本。 [官方文档](https://docs.rendercv.com/) · [v2.8](https://github.com/rendercv/rendercv/releases/tag/v2.8) |
| Reactive Resume | 可视化编辑器、结构化简历、模板与导出，v6 提供浏览器内 PDF 排版。 | 可以自托管、导入导出 JSON。以应用为编辑中心会多出一次同步和应用升级。 | 适合交互式设计。当前需要的是一个本地命令和已有网站接口。v6.1.2 于 2026-11-30 发布。 [项目文档](https://docs.rxresu.me/) · [v6.1.2](https://github.com/reactive-resume/reactive-resume/releases/tag/v6.1.2) |
| YAMLResume | YAML 与 schema、CLI、模板、PDF，提供 LaTeX 和 Typst 渲染选择。 | 数据便于 Git 与 Agent 编辑，另有渲染工具链及容器。 | v0.20.0 是调研时的发布版本。适合新建 YAML 简历，本库已有 TeX 版式，采用它仍需编写 LinkedIn 核对和网站适配。 [官方文档](https://yamlresume.dev/docs) · [上游版本](https://github.com/yamlresume/yamlresume/releases) |

采用现有 pdfLaTeX 模板、Python 的 jsonschema 和 pypdf，并把 JSON Resume 作为输出协议。第一期自行实现的部分集中在带出处的记录、人工审核、按渠道筛选以及三个小型输出适配。平时构建无需网络、模型、数据库、Node 服务或账号凭证。

## 可复查的兼容性决定

- 便携 JSON 根据固定版本 v1.2.1 的 Draft 7 schema 离线校验，使用网站也能理解的 v1 字段。项目保留上游 schema 和 MIT 许可，SHA-256 为 `8911e912ee487954b10cb59da39265c7e62ef7cba5973706d125448adc853969`。更新上游版本时一起重跑契约测试。[固定版本](https://github.com/jsonresume/resume-schema/tree/v1.2.1) · [当前维护位置](https://github.com/jsonresume/jsonresume.org/tree/0bfe362e87bf2109b6b75360b77db93d396fe595/packages/schema)
- 网站的页面、公开 JSON 和结构化数据共用它自己的 `content/resume.json`。它采用严格 Zod 对象，教育需要 `degree`，证书需要日期，职业经历需要至少一条贡献。因此输出两个 JSON，分别面对现有网站和通用消费者。本人指定的 AI 网站文案没有参与资料迁移。[网站 schema](https://github.com/Freedom-Jack/My-Website/blob/7448aaa0f5b12ba035212145e792e12377b7241f/src/features/resume/schema.ts) · [网站读取和导出逻辑](https://github.com/Freedom-Jack/My-Website/blob/7448aaa0f5b12ba035212145e792e12377b7241f/src/features/resume/resume.ts)
- LinkedIn 的授权来源是本人粘贴的职业栏目或本人下载的官方归档。工具只做本地解析、比对和草稿生成。首轮使用了本人提供的 About 与 Experience 原文。[LinkedIn 官方导出说明](https://www.linkedin.com/help/linkedin/answer/a1339364/downloading-your-account-data)
