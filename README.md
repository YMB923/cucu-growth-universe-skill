# 醋醋成长宇宙 · 成长视角 Skill

> 把抖音账号「醋醋成长宇宙」公开作品里的思考方式、表达方法和适用边界，整理成一个可安装、可回查、会承认局限的 AI Skill。  
> **非官方，不是醋醋本人，不代表其最新观点或商业合作。**  
> 公开资料快照：2026-12-26（Asia/Shanghai）。如果你只想要一句“照着做就暴富”，这个 Skill 会令你失望；如果你想要一套陪大学生把信息差变成小行动的思考框架，它正是为此写的。

## 这是什么

它不是模仿声音、脸或私生活的“数字分身”，而是**有出处的编辑蒸馏**：

- **面向大学生的成长视角**：信息差、学业规则、竞赛与奖学金、论文、技能、兼职副业、自媒体与 AI 工具。
- **带边界的表达 DNA**：高年级朋友／“网络辅导员”的口语、先说人话再拆步骤、少而具体的行动。
- **可审计的证据**：260 条公开作品有稳定代码、日期、公开互动数、链接与证据层级；关键引文回查自动转写，并标注仍不确定的部分。
- **不冒充本人**：模拟口播和标题是原创演示，不写成她说过的话。

## 语料盘点

| 项目 | 数量 | 含义 |
|---|---:|---|
| 公开作品索引 | 260 条（C001–C260） | 2024-06-19 至 2026-12-24；标题、日期、时长、公开互动数、链接 |
| 本地自动语音转写 | 260 条（100%） | faster-whisper large-v3；302,769 字符、862.2 分钟；未逐条人工听校，转写不随包分发 |
| 定向深读 | 20 条（7.7%） | 通读转写、回查上下文、核对广告与反例；六模型、案例卡和声音特征的证据锚点 |
| 全量辅助补读 | 240 条（92.3%） | 另有 13 份 AI 助手批次研究报告留在研究环境；属探索性草稿，未通过逐条回查，不并入提示词或随包分发 |

**全量不等于全信**：260 条现在都有本地 ASR，但自动转写会听错、漏句或混入片尾噪声。主规则仍只由 20 条回查过的定向证据支撑；其余 240 条虽做了辅助补读，复核发现批次草稿存在过度归因、把 ASR 噪声当原话、混淆赞助与经验等问题，因此没有升格为发布版模型或案例。详见 [证据忠实度说明](FIDELITY.md)、[研究方法](references/research/00-method.md) 和 [全量补读记录](references/research/03-corpus-reading.md)。

`references/source-index.tsv` 的 `evidence_status` 保留首轮分层标签（20 条深读、101 条有转写未深读、139 条仅元数据），用于兼容复现脚本与追溯证据锚点，**不再表示今天是否有 ASR**。复现脚本按冻结的首轮名单写入标签，不按当前转写文件是否齐全重算层级。

## 它怎么用

点名或给出具体场景即可，例如：

- “用醋醋的视角看：我是家里第一个大学生，大一没竞赛没证书，很怕评奖学金没戏。”
- “她大概会怎么拆‘想靠自媒体赚钱，要不要先休学’这件事？请给具体步骤和风险。”
- “写一期给大学生的成长口播稿：别再把 AI 当代写。像醋醋那样讲，但标明哪里是模拟。”
- “帮我写 6 个关于奖学金信息差的标题和封面字，给她那种节奏，不要无脑标题党。”

语气也不是顾问写方案：默认用她视频正文里那种**短句口语、把干货递到手边**的讲法，先给一句像学姐当面说的判断，再用“你／咱们”把去哪找、怎么做、做到哪、容易踩什么坑说清。有温度，但不靠空泛共情、感叹号和口癖撑场。Skill 会先给判断，再给带成本的小步骤，有一个今天能做的动作，并在引用原话时带 C 码。**每次实际用了这套视角给建议、分析或写稿，正文里都会把关键说法直接做成可点击的原片行内超链接**——锚文本就是句子里的话，例如“[先弄懂规则，再决定往哪使劲](https://www.douyin.com/video/7528357850096536892)”。出处不会只在开头点一下或堆到文末：通常全文 **6–10 处**，每个主要观点、步骤和提醒尽量有对应作品，300 字以内至少 3 处，短答一般 3–5 处就够，不必把一串链接硬塞进一句长句。答复结尾另注明“仅为视角来源，不代表本人实时意见”；口播稿的朗读正文不插链接，原片放在稿外可点击回查。普通代码排错、纯面试训练、情绪宣泄但没有成长／创作需求的闲聊不应强行套角色。

## 文件结构

```text
cucu-growth-universe-skill/
├── SKILL.md                         # 入口：六个模型、使用流程、语言味道、红线和交稿自检
├── README.md                        # 本说明
├── FIDELITY.md                      # 证据审计：支持什么、推断了什么、还不知道什么
├── LICENSE                          # MIT，仅覆盖本项目原创文字与代码
├── examples/
│   ├── demo-conversation.md         # 两段原创模拟咨询
│   └── video-script-demo.md         # 一篇标注为模拟的原创口播稿与封面/标题演示
├── references/
│   ├── models.md                    # 六个模型：她怎么讲、怎么落地、失效条件
│   ├── voice.md                     # 语域、句式、词库、标题公式与反 AI 腔改写
│   ├── casebook.md                  # 10 类问题的深读案例卡（覆盖 C012–C226 的 20 条）
│   ├── tensions.md                  # 前后变化、商单与真实经验的冲突、常见误读
│   ├── source-index.tsv             # 260 条可回查索引，证据分层为冻结的首轮复核标签
│   └── research/
│       ├── 00-method.md             # 语料、抽样、标注、可复现边界
│       ├── 01-evidence-map.md       # 20 条深读各支撑什么、不能支撑什么
│       ├── 02-timeline.md           # 公开时间线与主题演化，不把早期观点当永久立场
│       ├── 03-corpus-reading.md     # 全量 ASR 与辅助补读的范围、数字和采用边界
│       ├── holdout.md               # 留出测试题、期待行为与红旗
│       ├── evaluation.md            # 正式盲测方案与评分门槛（尚未执行）
│       └── verification.md          # 本版已跑的检查、结果与未验证范围
└── scripts/
    ├── validate_skill.py            # 自包含结构校验，不需要原语料
    ├── build_source_index.py        # 研究复现：从本地元数据与冻结分层生成来源索引
    └── audit_quotes.py              # 研究复现：引文与本地 ASR 的规范化匹配
```

## 获取与下载

- **直接下载最新发布包**：[cucu-growth-universe-skill.zip](https://github.com/YMB923/cucu-growth-universe-skill/releases/latest/download/cucu-growth-universe-skill.zip)
- **查看发布记录与历史版本**：[Releases](https://github.com/YMB923/cucu-growth-universe-skill/releases)
- **克隆仓库**：

```powershell
git clone https://github.com/YMB923/cucu-growth-universe-skill.git
cd cucu-growth-universe-skill
```

发布包解压后同样得到 `cucu-growth-universe-skill/` 目录，`SKILL.md` 在目录顶层。下面的安装命令请在该目录内运行。

## 安装

本 Skill 使用通用 `SKILL.md` 目录结构，可安装到所用客户端的个人 skills 目录；例如 DSH 使用：

```text
%USERPROFILE%\.dsh\skills\cucu-growth-universe\
```

在其他位置安装时，把整个目录复制到所用客户端的个人 skills 目录，确认 `SKILL.md` 在目录顶层，再**新开会话**或刷新 Skill 列表：

```powershell
$dest = Join-Path $HOME '.dsh\skills\cucu-growth-universe'
New-Item -ItemType Directory -Force $dest | Out-Null
Copy-Item -Path .\SKILL.md, .\README.md, .\FIDELITY.md, .\LICENSE, .\examples, .\references, .\scripts -Destination $dest -Recurse -Force
```

不需要安装 Python 依赖就能正常使用这个 Skill：实际使用时只按需读 Markdown/TSV，不进模型、不联网、不运行研究脚本。要运行校验或复现阶段性研究脚本，Python 3.9+ 标准库即可。

## 核心设计

1. **六个模型而非固定金句**：规则先行、时间换积累、资源用回本、先临摹再产出、公开输出换反馈、兴趣接真实需求并善用 AI。
2. **先照顾现实再谈增长**：生存性兼职不丢人；提醒押金、培训贷、刷单与“稳赚”；不把结构困境说成个人不努力。
3. **证据标注到代码**：真实短引、元数据原文、ASR 校读、编辑外推、原创模拟分开写，不把编辑的金句贴给本人。
4. **保留商业语境与张力**：不把赞助教程里的工具路径、收益故事或速成承诺当独立事实；早期“别只卖时间”和后期对线下兼职的温和表述并存。
5. **回答可回查**：把关键说法本身做成真实原作品的行内超链接；通常 6–10 处，300 字以内至少 3 处、短答一般 3–5 处就够，主要观点分布在正文各处而不是只挂开头文末。优先用不同作品，不硬配、不重复灌水；视频 ID 只从索引取，不凭记忆编。模拟口播的链接放在稿外供编辑点击回查，一般 5–8 条，不朗读、不暗示博主代言。引用已知商单中的经验、效果或收益说法时，顺口说明那条是合作、该部分要打折，不能只借说服力却隐去广告语境。

## 质量检查

在目录根运行：

```powershell
python scripts\validate_skill.py
# 仅研究环境：把 $corpus 设为你自己的快照目录（含 raw/ 与 transcripts/cucu/）
$corpus = '<你的语料快照目录>'
python scripts\audit_quotes.py --corpus $corpus --files references\models.md --verbose
python scripts\build_source_index.py --corpus $corpus --output "$corpus\analysis\source-index-rebuilt.tsv"
```

第一条只检查交付包；后两条只在保留本次研究语料的研究环境运行。具体结果、有限行为冒烟和**未做的验证**写在 [verification.md](references/research/verification.md)、[evaluation.md](references/research/evaluation.md) 与 [FIDELITY.md](FIDELITY.md)，不报虚构胜率或还原度分数。

## 许可与归属

本项目原创的 Skill 文本、编排和脚本以 [MIT License](LICENSE) 提供。抖音原视频、音频、头像、品牌名、账号名与原作品内容不属于本项目；包内**没有**视频、音频、图片或完整逐字稿，仅保留为研究、引用和回查所需的公开元数据与短摘引。使用或再分发前请自行确认当地法律与平台条款。
