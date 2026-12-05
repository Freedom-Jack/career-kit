# 首次导入与日常维护

## 已导入的来源

| 来源 | 本次用途 | 保留位置 |
| --- | --- | --- |
| 当前 PDF 和对应 TeX 版本 | 提取文本，按雇主和任职月份拆成 4 段经历、10 项贡献，保留原来的指标、奖项、教育与证书 | 公开记录通过 source 指向固定 Git 版本。本机另留原始 PDF 与按页提取的文本。[迁移版本](https://github.com/Freedom-Jack/career-kit/blob/41d5c03391ebf36e0d5f962ac494a844694f3054/resume_ats.tex) |
| 压缩经验描述之前的版本 | 保存更长的项目措辞，便于今后选材 | 本机原始 TeX 和固定 Git 历史。[历史版本](https://github.com/Freedom-Jack/career-kit/blob/ee165a8/resume_ats.tex) |
| 本人提供的 LinkedIn 栏目 | 按雇主、起始月份匹配任职，保留原文和待审差异 | 本机 `private/knowledge/` 的快照、比较报告与审阅笔记；新增候选事实在 `private/records.json` |
| 个人网站的 résumé 页及其 schema | 核对栏目、日期格式、公开字段和输入文件路径 | 网站消费端适配与兼容性测试。[网站页面](https://qijinxu.com/resume/) |

## 复现或补充导入

以下命令在仓库根目录运行。原始归档可以留在机主指定的本地位置。将官方 ZIP 换成已解压目录也可以。

```sh
python career.py import-resume private/inbox/previous-resume.pdf
python career.py import-linkedin private/inbox/linkedin-paste.json
python career.py import-linkedin private/inbox/Basic_LinkedInDataExport.zip
python career.py validate --private
```

- 粘贴格式为 JSON 对象。可给出 `summary`、`headline` 和 `positions` 等已取得的职业栏目。每段任职包含 `company`、`title`，可附 `start`、`end`、`employmentType`、`location`、`description`。缺少某个栏目时整个字段省略，当前任职的已知开放结束日期可写为空字符串。
- 官方英文 CSV 导入识别 Profile、Positions、Skills、Projects、Education、Honors 和 Certifications，支持 UTF-8 BOM 和嵌套目录。只读选定栏目，跳过联系人、照片及无关个人字段。若导出语言、列名或格式有变，先与原件对照，必要时使用手动 JSON。
- PDF/TeX 按源文件摘要归档。LinkedIn 按归一化内容摘要保存，整行重复会合并。重导同一快照会用当前知识库重算 `comparison.json`。摘要与 `sourceRow` 支持回查，原文作为历史证据保留。
- 比对先用雇主和起始月份，再尝试同一雇主下的相同职位。存在多种解释、头衔或日期有差异、新经历、没有提供的栏目都分别标记。教育、项目、技能、奖项和证书按名称匹配，同名奖项参考年份，并比较已提供的字段。自然语言差异留给本人审核。
- 保存新私有事实时在 `private/records.json` 下声明 `scope: private` 的来源和记录。记录可引用公开角色 ID；同一 ID 不允许覆盖。待确认资料设为 `pending`，相互矛盾的主张可设为 `conflict`。保留原始指标口径，预测和目标使用 `estimate`、`target`。
- 机主逐条确认公开范围后，提炼可公开的事实、措辞和出处，在 `data/career.json` 中维护它，按需加入 `views/allowlist.json`。私有证据与旧快照继续留在本机。已晋升的私有候选可以改为 `retired`，并在私有笔记中指向新的公开 ID。本机私有目录由机主备份，Git 忽略规则不提供加密。

## 更新一次并审阅三种输出

1. 在相应记录里改值，同步 `asOf` 到实际修订日。指标改 `metrics.<key>.display`，三个渠道会复用同一值。只有需要不同表达时才写 `wording`，用占位符引用指标。选材变更在 `views/profiles.json` 处理。
2. 运行 `python career.py validate` 和 `python career.py build`。若有新的私有记录，再运行 `validate --private`。生成器仅使用已记录、来源可公开、获得相应渠道许可的条目。
3. 打开普通与静态 PDF，查看 `linkedin.md`、`website/content/resume.json` 和 `review.json`。按需要用本地 JD 或其他岗位重新生成。超出一页会使一页构建失败，上一份成功输出会保留。
4. 确认发布后，在 LinkedIn 手工粘贴核准段落。网站交接文件对应已有仓库的 `content/resume.json`，在网站副本中验证后按网站自己的发布流程交付。PDF 有独立的 GitHub Actions 手动发布开关。三种交付互不触发。
