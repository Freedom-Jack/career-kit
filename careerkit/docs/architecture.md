# 职业资料库架构

`career.json` 保存公开职业事实、出处、表述和各渠道的发布许可。普通简历、定向简历、LinkedIn 和网站各自选择需要的内容。编辑事实一次，使用该事实的输出会在下次构建时更新。[职业资料库](../../career.json) · [数据 schema](../schemas/career.schema.json)

```mermaid
flowchart LR
  I["本机原件与导入快照"] -->|人工核对并批准| K["career.json"]
  K --> P["按来源、状态和渠道筛选"]
  P --> S["简历选材与措辞"]
  S --> T["四份本地 PDF"]
  T --> F["页数、文字顺序和链接检查"]
  S --> A["公开文案变更包"]
  A --> R["可选 AI 审阅"]
  R -->|机主采纳具体措辞| K
  P --> L["LinkedIn 草稿，手动复制"]
  P --> W["网站 JSON 与通用 JSON Resume"]
```

| 层 | 职责 |
| --- | --- |
| 原始记录 | `private/` 保留本机原件、导入快照、冲突和更长的历史记录。公开渲染器的输入来自经过核对的事实。 |
| 职业事实 | `career.json` 中每条贡献通过稳定 ID 关联任职、来源和指标。来源记为公开且状态为 `documented` 的记录，还须获准用于目标渠道。 |
| 选择与表述 | 同一文件的 `allowlist` 控制渠道，`wording` 和 `profileWording` 保存已认可的表述。`careerkit/views/profiles.json` 控制选材、显示标题和栏目顺序。 |
| 渲染与交付 | 本地根目录放普通 PDF，`manual/` 放手动上传材料和审阅稿，`build/` 存放网站数据、机器报告和审阅缓存。 |

## 数据与隐私

- `sources` 记录出处、范围和版本。记录通过 `source` 引用它，可附 `locator` 以便回查。指标在 `metrics` 中保存显示值以及 `reported`、`target` 或 `estimate` 口径，描述通过占位符引用同一份值。
- `roles` 保留实际雇主、职称和任期。`claims` 归属于任职，奖项归属于贡献。隐藏某次任职会同时隐藏其贡献和相关奖项。摘要中的获奖次数从获准的奖项生成。没有记录的证书日期可以留空。
- Git 历史里只放可公开的资料。渠道允许清单决定“哪些公开资料出现在该输出”。内部客户信息、原始导出和待确认的经历保存在本机 `private/`。公开构建只读取主资料库。出现冲突时可以在原始快照中保留不同说法，再由机主确认。[导入与来源](migration.md#已导入的来源)

## 怎么选材

按任职时间倒序展示，再为每段任职选择贡献。如果提供 JD，先按命中的已有主题数量排序，然后比较岗位主题匹配数和优先级，最后保留录入顺序。常用缩写和全称都能匹配，例如 `RAG` 和 `retrieval-augmented generation`。一页版按方向限制每段任职的条数，`full` 保留该方向可用的全部贡献。[岗位配置](../views/profiles.json)

贡献的基础表述取自 `statement`。如果某个渠道有 `wording.resume`、`wording.linkedin` 或 `wording.website`，该渠道采用自己的表述。简历还可使用更具体的 `profileWording.<方向>`。普通、静态两版共用 `general`。Architect 突出实现与生产验证，Engineering Leadership 突出协作、取舍与交付。定向标题只用于展示，任职栏始终保留实际职称。

## ATS 检查与 AI 审阅

每次生成 PDF 后，pypdf 回读页数、可提取文字和链接，逐项比对姓名、邮箱、职称、任期及栏目顺序。静态版要求嵌入链接数为零。出现第二页时，报告指出版本、溢出行数和当前最长的经历条目，供机主精简。招聘系统有各自的解析与匹配规则。[Greenhouse 对解析问题的说明](https://support.greenhouse.io/hc/en-us/articles/200989175-Unsuccessful-resume-parse)

文案审阅从已获准的简历数据生成 `build/ats/request.json`。每条事实按实际使用的方向比较，只有发生变化或需要精简的条目进入请求。普通版与静态版共用一次审阅。配置了模型的本机可一次处理所有受影响的版本，GitHub Actions 只运行确定性检查。

响应须通过 schema 校验并匹配当前的 `requestId`。程序检查指标占位符、目标或估算的限定语和可识别的事实变化，报告同时给出原句、建议和出处。措辞由机主确认后写回 `career.json`。同样的输入复用审阅结果。验证不通过的响应留待重试。[使用与采纳建议](migration.md#简历审阅) · [响应 schema](../schemas/review-response.schema.json)

## 构建与网站交接

沿用现有 pdfLaTeX 模板以保留已验收的一页版式。构建在临时目录生成交付文件，通过校验后替换上次成功的成品。PDF 的编译日期来自 `asOf`。跨机器要复现相同字节，还需要相同版本的 TeX、字体和宏包。[开源方案比较](research.md) · [验证记录](verification.md)

网站得到的是符合其严格 Zod schema 的 JSON。需要通用格式的工具可以使用按固定 JSON Resume schema 校验的另一份输出。网站要求有签发日期的证书，本库会把缺少日期的条目保留在通用 JSON，并记入本机的 `websiteGaps`。[网站接入](migration.md#网站数据)

GitHub 校验源码。机主从 `main` 发起发布后，`resume-pdf` 接收普通 PDF 与网站 JSON。LinkedIn 草稿和定向简历供机主手动使用。以后可在同一套筛选规则上增加 bio、面试准备或晋升材料的输出。[发布流程](migration.md#发布到-github)
