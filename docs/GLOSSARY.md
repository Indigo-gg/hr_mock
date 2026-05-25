# Lumina-Scholar 术语表与概念对齐

> 本文档的目的是确保项目中使用的每一个术语和概念都有**明确、统一**的定义。
> 在开发过程中，如果对某个概念的理解有疑问，请以本文档为准。

---

## 1. 系统专有名词

### 1.1 News 模块

| 术语 | 英文 | 定义 | 上下文示例 |
|---|---|---|---|
| **DailyBrief** | Daily Brief | 每日自动生成的前沿知识简报。由 News 模块的 Cron 任务触发，经过兴趣过滤和辩论精读后推送给用户。包含论文标题、一句话摘要、Evangelist/Skeptic 的观点对比。 | "今天的 DailyBrief 包含 3 篇与你的兴趣匹配的新论文。" |
| **Interest Filter** | Interest Filter | 基于用户兴趣画像的语义筛选器。对抓取到的大量论文/资讯进行初筛，只放行与用户兴趣高度相关的内容，避免信息过载。使用向量相似度进行语义匹配而非关键词匹配。 | "这篇论文通过了 Interest Filter，与用户的 'Transformer 架构' 兴趣标签相似度达 0.87。" |
| **Debater Panel** | Debater Panel | 由两个持不同视角的 Agent（Evangelist + Skeptic）组成的辩论精读组。对通过筛选的论文进行结构化辩论，输出多角度分析结果。 | "Debater Panel 对这篇论文产生了 4 个争议点。" |
| **Evangelist** | Evangelist | 辩论精读组中的布道师角色。聚焦于论文的**创新性、潜在影响力和应用前景**，倾向于发现和强调积极面。 | "Evangelist 认为该方法在低资源场景下有突破性价值。" |
| **Skeptic** | Skeptic | 辩论精读组中的怀疑派角色。聚焦于论文的**方法局限、实验漏洞和可复现性问题**，倾向于发现和质疑潜在风险。 | "Skeptic 指出实验仅在 2 个数据集上验证，泛化能力存疑。" |

### 1.2 Socrates 模块

| 术语 | 英文 | 定义 | 上下文示例 |
|---|---|---|---|
| **Socrates Agent** | Socrates Agent | 面向用户的提问导师 Agent。其核心约束是**永远只提问、从不给出标准答案**。通过层层递进的追问引导用户自行构建对概念的理解。System Prompt 中明确禁止输出答案。 | "Socrates Agent: '你提到 Attention 是一种加权求和，能解释一下权重是如何确定的吗？'" |
| **Observer Agent** | Observer Agent | 后台静默评估者 Agent。用户不可见，持有参考答案和评估标准。实时监听 Socrates Agent 与用户的对话，对用户的每轮回答进行打分和分析，决定下一步的追问方向。 | "Observer Agent 评估：用户对 Attention 的理解覆盖了 60%，缺少对 Softmax 归一化的解释。" |
| **Topic Picker** | Topic Picker | 基于间隔重复算法的智能选题器。根据用户的学习历史、WeaknessLog、遗忘曲线计算优先级，自动选择最适合当前时刻复习或学习的话题。 | "Topic Picker 推荐复习 'Transformer 位置编码'，距上次学习已过 5 天。" |
| **WeaknessLog** | Weakness Log | 记录用户知识盲区和薄弱点的结构化日志。由 Observer Agent 在每次 Socrates Session 后自动更新。每条记录包含：薄弱概念、暴露时间、严重程度评分、相关对话引用。 | "WeaknessLog 新增条目：用户对 'Layer Normalization 的位置选择' 理解不足（评分 2/5）。" |

### 1.3 Cartographer 模块

| 术语 | 英文 | 定义 | 上下文示例 |
|---|---|---|---|
| **Knowledge Base** | Knowledge Base | 本地 Markdown 结构化知识库。所有学习产出的最终沉淀地，采用 Markdown 文件 + 目录结构组织，支持 Git 版本控制。不是数据库，而是人类可直接阅读和编辑的文档集合。 | "Knowledge Base 当前包含 47 个知识文档，覆盖 12 个主题领域。" |
| **Deduper** | Deduper | 语义级去重与关联发现器。对即将入库的新知识进行语义检索，判断知识库中是否已存在相同或高度相关的内容。如果存在，将路由到 Merger 进行合并而非创建新文件。使用向量相似度而非文本匹配。 | "Deduper 发现新内容 'Multi-Head Attention 原理' 与已有文件 'Attention.md' 语义相似度 0.92，路由至 Merger。" |
| **Merger** | Merger | 增量合并器。负责将新的知识片段**插入到已有知识文档的正确位置**，而非简单追加到末尾。遵循"只增不改"原则——默认只增加新信息，不修改已有内容。当发现矛盾时生成 diff 供人工审核。 | "Merger 将 'Attention 的计算复杂度分析' 插入到 Attention.md 的第 3 章节。" |
| **Tagger** | Tagger | 自动标签与热度标注器。为入库的知识文档自动生成语义标签，并根据访问频率和关联度计算"热度"指标。标签用于知识检索和 Topic Picker 的选题参考。 | "Tagger 为新文档添加标签：#attention #transformer #计算复杂度，热度初始值：0.3。" |
| **Merge Operation** | Merge Operation | 增量合并操作的具体过程。包含以下步骤：① 语义定位（找到新内容在已有文档中的最佳插入点）→ ② 冲突检测（检查新旧内容是否矛盾）→ ③ 内容整合（将新内容融入已有结构）→ ④ 审核判断（如有修改则标记待审）。 | "本次 Merge Operation 在 Attention.md 中新增了 2 个段落，无冲突。" |

---

## 2. 技术术语

### 2.1 框架与工具

| 术语 | 全称 | 定义 | 在项目中的用途 |
|---|---|---|---|
| **LangGraph** | LangGraph | 基于图结构的 Agent 编排框架，由 LangChain 团队开发。允许将多个 Agent 和工具组织为有向图（可包含环），通过节点和边定义执行流程。支持状态管理、条件路由和循环执行。 | 编排 Socrates/Observer 的对话流程，编排 Cartographer 的处理管线。 |
| **StateGraph** | State Graph | LangGraph 中的核心构件——有向有环状态图。每个节点代表一个处理步骤（函数或 Agent 调用），边代表步骤之间的转移关系。全局状态（State）在节点之间传递和更新。 | 定义 Socrates Session 的状态机：选题 → 提问 → 等待 → 评估 → 追问/换题。 |
| **Conditional Edge** | Conditional Edge | LangGraph 中的条件路由边。根据当前状态中的某个值，决定从当前节点转移到哪个后续节点。是实现分支逻辑（如"答对了去下一题 / 答错了继续追问"）的核心机制。 | Observer Agent 评估后，通过 Conditional Edge 决定是追问、换角度还是进入下一题。 |
| **ChromaDB** | Chroma Database | 本地轻量级向量数据库。将文本转化为高维向量进行存储和检索，支持语义相似度搜索。无需外部服务，数据存储在本地文件系统。 | 存储知识库文档的向量嵌入，支持 Deduper 的语义去重和 RAG 的知识检索。 |

### 2.2 AI / NLP 概念

| 术语 | 全称 | 定义 | 在项目中的用途 |
|---|---|---|---|
| **RAG** | Retrieval-Augmented Generation | 检索增强生成。在 LLM 生成回答之前，先从外部知识库中检索相关文档片段，作为上下文注入到 Prompt 中，使生成内容更准确、更有依据。解决 LLM 知识截止和幻觉问题。 | Socrates Agent 基于知识库检索相关内容来设计追问问题；Observer Agent 基于检索结果评估用户回答的完整度。 |
| **System Prompt** | System Prompt | Agent 的角色定义与行为约束指令。在对话开始前注入，定义 Agent"是谁""能做什么""不能做什么"。是控制 Agent 行为的最重要手段。 | 每个 Agent 都有独立的 System Prompt，如 Socrates Agent 的 Prompt 中明确禁止给出标准答案。 |
| **Embedding** | Embedding | 将文本转化为高维数值向量的过程。语义相近的文本在向量空间中距离更近。是实现语义搜索、去重、分类的基础技术。 | 知识库文档被嵌入为向量存储在 ChromaDB 中，支撑语义检索和去重。 |

### 2.3 学习科学概念

| 术语 | 全称 | 定义 | 在项目中的体现 |
|---|---|---|---|
| **Spaced Repetition** | Spaced Repetition | 间隔重复学习法。基于遗忘曲线理论，在记忆即将衰退时安排复习，以最小的复习次数实现最大的记忆保持。核心参数包括：上次学习时间、掌握程度、最优复习间隔。 | Topic Picker 的核心算法，决定何时推荐用户复习哪个知识点。 |
| **Socratic Method** | Socratic Method | 苏格拉底式教学法。通过连续追问引导学习者自行发现答案，而非直接讲授。追问的目标不是"考倒"学习者，而是帮助他们发现自己认知中的盲区。 | Socrates 模块的核心设计理念。 |
| **Feynman Technique** | Feynman Technique | 费曼学习法。通过"用自己的话向别人解释"来检验是否真正理解一个概念。解释中的卡壳和含糊之处即为需要深入学习的部分。 | Socrates Agent 的追问策略中包含"请你用自己的话解释"类提问。 |

---

## 3. 关键概念辨析

### 3.1 Socrates Agent vs Observer Agent

| 维度 | Socrates Agent | Observer Agent |
|---|---|---|
| **用户可见性** | ✅ 用户直接交互的对象 | ❌ 用户完全不可见 |
| **核心职责** | 提问、追问、引导思考 | 评估回答、打分、决定追问方向 |
| **是否持有答案** | ❌ 不持有标准答案 | ✅ 持有参考答案和评估标准 |
| **输出对象** | 用户 | Socrates Agent（内部信号） |
| **行为约束** | 禁止给出答案、禁止评价对错 | 禁止直接与用户交流 |
| **类比** | 课堂上提问的老师 | 站在教室后面打分的督导 |
| **失败模式** | 如果违规给了答案 → 用户放弃思考 | 如果评估不准 → 追问方向偏离 |

```mermaid
sequenceDiagram
    participant U as 用户
    participant S as Socrates Agent
    participant O as Observer Agent
    
    S->>U: 提出问题
    U->>S: 回答
    S->>O: 转发用户回答
    O->>O: 对照参考答案评分
    O->>S: 返回评估结果 + 追问建议
    S->>U: 基于建议提出追问
    Note over U,O: 用户全程只看到<br/>Socrates Agent
```

### 3.2 Merge vs Append

| 维度 | Merge（增量合并） | Append（追加记录） |
|---|---|---|
| **操作方式** | 将新信息插入已有文档的对应位置 | 在已有文档末尾追加，或创建新文档 |
| **去重处理** | ✅ 语义去重，避免重复内容 | ❌ 不做去重，可能产生大量重复 |
| **知识结构** | 树状 / 图状，有组织 | 线性堆叠，无组织 |
| **长期维护成本** | 低——文档数量稳定，结构清晰 | 高——文档膨胀，需定期手动整理 |
| **回顾效率** | 高——打开一个文件即可获得完整视图 | 低——需搜索多个文件并手动综合 |
| **实现复杂度** | 高——需要语义理解和结构化插入 | 低——简单追加即可 |
| **类比** | 维基百科的持续编辑 | 论坛的帖子堆积 |

```mermaid
graph LR
    subgraph "Append 模式"
        A1["note_001.md<br/>Attention 基础"] 
        A2["note_047.md<br/>Attention 变体"]
        A3["note_128.md<br/>Multi-Head"]
        A4["note_213.md<br/>Attention 复杂度"]
        A5["...散落各处"]
    end
    
    subgraph "Merge 模式"
        M1["Attention.md"]
        M1 --- M1a["§1 基本原理"]
        M1 --- M1b["§2 变体与演进"]
        M1 --- M1c["§3 Multi-Head"]
        M1 --- M1d["§4 计算复杂度"]
    end
```

### 3.3 兴趣过滤 vs 关键词搜索

| 维度 | Interest Filter（兴趣过滤） | 关键词搜索（Keyword Search） |
|---|---|---|
| **触发方式** | 被动 — 系统自动执行 | 主动 — 用户手动输入 |
| **匹配方式** | 语义相似度（向量空间距离） | 文本精确匹配或模糊匹配 |
| **能否发现同义表达** | ✅ "注意力机制" ≈ "Attention Mechanism" | ❌ 必须包含完全相同的关键词 |
| **能否发现相关但不同的概念** | ✅ "Transformer" → 可能匹配 "Self-Attention" 相关论文 | ❌ 除非用户手动添加所有相关关键词 |
| **用户负担** | 低 — 一次性配置兴趣画像 | 高 — 每次需要想出合适的搜索词 |
| **精确度 vs 召回率** | 偏召回（可能有噪音，但不容易错过） | 偏精确（结果准确，但容易错过） |
| **适用场景** | 日常信息推送的初筛 | 已知目标的精确查找 |

### 3.4 自测（Self-assessment）vs 面试模拟（Mock Interview）

| 维度 | 自测（Lumina-Scholar 的定位） | 面试模拟 |
|---|---|---|
| **核心目标** | 发现知识盲区，促进深度理解 | 模拟面试场景，提高通过率 |
| **评价标准** | 理解的深度和完整度 | 回答的规范性和面试官的满意度 |
| **问题来源** | 基于用户自身的知识库和 WeaknessLog | 基于面试题库和岗位 JD |
| **追问动机** | "你真的理解了吗？" | "面试官可能会追问什么？" |
| **失败的处理** | 记录到 WeaknessLog，安排后续复习 | 查看标准答案，背诵改进 |
| **成功的定义** | 能用自己的话准确解释概念 | 在限定时间内给出面试官期望的回答 |
| **时间压力** | 无 — 按自己的节奏思考 | 有 — 模拟真实面试的时间限制 |
| **情绪基调** | 好奇心驱动，轻松 | 压力驱动，紧张 |
| **类比** | 和苏格拉底在雅典街头散步聊天 | 在面试间里面对三个面试官 |

> [!IMPORTANT]
> Lumina-Scholar 的 Socrates 模块是**自测工具**，不是面试模拟器。
> 如果用户的目标是"通过面试"，应直接使用面试刷题平台。
> 如果用户的目标是"真正理解"，Lumina-Scholar 是更好的选择。
> 
> 两者并不互斥——深度理解是通过面试的最佳基础，但我们不针对面试场景做特殊优化。

---

## 4. 术语索引

按字母顺序快速查找：

| 术语 | 章节 |
|---|---|
| Chromadb | [2.1 框架与工具](#21-框架与工具) |
| Conditional Edge | [2.1 框架与工具](#21-框架与工具) |
| DailyBrief | [1.1 News 模块](#11-news-模块) |
| Debater Panel | [1.1 News 模块](#11-news-模块) |
| Deduper | [1.3 Cartographer 模块](#13-cartographer-模块) |
| Embedding | [2.2 AI / NLP 概念](#22-ai--nlp-概念) |
| Evangelist | [1.1 News 模块](#11-news-模块) |
| Feynman Technique | [2.3 学习科学概念](#23-学习科学概念) |
| Interest Filter | [1.1 News 模块](#11-news-模块) |
| Knowledge Base | [1.3 Cartographer 模块](#13-cartographer-模块) |
| LangGraph | [2.1 框架与工具](#21-框架与工具) |
| Merge Operation | [1.3 Cartographer 模块](#13-cartographer-模块) |
| Merger | [1.3 Cartographer 模块](#13-cartographer-模块) |
| Observer Agent | [1.2 Socrates 模块](#12-socrates-模块) |
| RAG | [2.2 AI / NLP 概念](#22-ai--nlp-概念) |
| Skeptic | [1.1 News 模块](#11-news-模块) |
| Socrates Agent | [1.2 Socrates 模块](#12-socrates-模块) |
| Socratic Method | [2.3 学习科学概念](#23-学习科学概念) |
| Spaced Repetition | [2.3 学习科学概念](#23-学习科学概念) |
| StateGraph | [2.1 框架与工具](#21-框架与工具) |
| System Prompt | [2.2 AI / NLP 概念](#22-ai--nlp-概念) |
| Tagger | [1.3 Cartographer 模块](#13-cartographer-模块) |
| Topic Picker | [1.2 Socrates 模块](#12-socrates-模块) |
| WeaknessLog | [1.2 Socrates 模块](#12-socrates-模块) |
