# Lumina-Scholar 系统架构设计文档

> **版本**: v0.1.0 · **最后更新**: 2026-05-25 · **状态**: Draft

---

## 目录

- [1. 架构概览](#1-架构概览)
- [2. 核心技术选型及理由](#2-核心技术选型及理由)
- [3. 模块间通信与数据流](#3-模块间通信与数据流)
- [4. 各模块内部架构](#4-各模块内部架构)
  - [4.1 Lumina-News](#41-lumina-news-模块架构)
  - [4.2 Lumina-Socrates](#42-lumina-socrates-模块架构)
  - [4.3 Lumina-Cartographer](#43-lumina-cartographer-模块架构)
- [5. 持久化层设计](#5-持久化层设计)
- [6. 可扩展性设计](#6-可扩展性设计)
- [7. 关键设计决策记录（ADR）](#7-关键设计决策记录adr)

---

## 1. 架构概览

Lumina-Scholar 是一个面向个人用户的**终身学习闭环系统**，围绕"采集 → 理解 → 自测 → 系统化"的认知循环构建。系统采用**模块化单体（Modular Monolith）** 架构风格——三大模块共享进程和本地文件系统，模块内部通过 LangGraph Agent 编排实现各自的多步骤工作流，模块间通过共享文件和事件回调完成松耦合协作。

### 系统全局架构

```mermaid
graph TB
    subgraph External["外部数据源"]
        RSS["RSS Feeds"]
        API["API 数据源<br/>(arXiv / HackerNews / etc.)"]
        USER_INPUT["用户手动输入"]
    end

    subgraph LuminaScholar["Lumina-Scholar 核心系统"]
        direction TB

        subgraph News["Lumina-News<br/>前沿资讯采集与辩论式精读"]
            N_Crawler["Crawler"]
            N_Filter["Interest Filter"]
            N_Debater["Debater Panel"]
            N_Brief["DailyBrief Generator"]
        end

        subgraph Socrates["Lumina-Socrates<br/>苏格拉底式启发自测"]
            S_Picker["Topic Picker"]
            S_Ask["Socrates Agent"]
            S_Observe["Observer Agent"]
            S_Report["Report Generator"]
        end

        subgraph Cartographer["Lumina-Cartographer<br/>碎片知识增量系统化"]
            C_Intake["Intake"]
            C_Dedup["Deduper"]
            C_Router["Router"]
            C_Merge["Merger / Creator / Linker"]
            C_Tag["Tagger"]
        end
    end

    subgraph Persistence["持久化层"]
        KB["知识库<br/>(Markdown Files)"]
        VDB["向量数据库<br/>(ChromaDB)"]
        WL["WeaknessLog<br/>(YAML)"]
        CONFIG["全局配置<br/>(YAML)"]
    end

    RSS --> N_Crawler
    API --> N_Crawler
    USER_INPUT --> C_Intake

    N_Brief -->|DailyBrief| C_Intake
    N_Brief -->|DailyBrief| S_Picker
    S_Report -->|WeaknessLog| WL
    WL -->|薄弱点反馈| S_Picker
    WL -->|补强信号| C_Intake
    C_Tag -->|更新| KB
    C_Tag -->|索引| VDB
    KB -->|关联锚点| N_Filter
    KB -->|标准答案源| S_Ask
    VDB -->|语义检索| S_Ask
    VDB -->|去重查询| C_Dedup
```

### 架构风格说明

| 特性 | 说明 |
|---|---|
| **风格** | 模块化单体（Modular Monolith） |
| **进程模型** | 单进程，三模块以 Python 包的形式共存 |
| **模块内编排** | 每个模块内部使用 LangGraph 状态机编排 Agent 交互 |
| **模块间耦合** | 松耦合——通过共享文件系统和事件回调通信，无直接函数调用 |
| **部署目标** | 本地单机运行（个人工作站） |

选择模块化单体而非微服务的核心原因：这是一个**单用户本地应用**，微服务带来的网络开销、部署复杂度和运维成本完全没有必要。模块化单体在保持清晰边界的同时，避免了分布式系统的所有复杂性。

---

## 2. 核心技术选型及理由

| 层面 | 选型 | 理由 |
|---|---|---|
| **Agent 编排** | LangGraph | 状态机 + 条件路由天然适合多轮对话和分支工作流；内置持久化 checkpoint 支持中断恢复；与 LangChain 生态无缝集成 |
| **LLM** | Gemini 2.5 Flash / GPT-4o-mini | 日常摘要和问答使用 Flash/mini 控制成本（约 $0.01/次会话）；研报生成和深度辩论可按需切换 Gemini 2.5 Pro 或 GPT-4o |
| **知识库存储** | 本地 Markdown | 人可读可编辑；兼容 Obsidian/Logseq 等笔记工具；Git 友好，天然支持版本控制；无数据库运维负担 |
| **向量数据库** | ChromaDB | 本地轻量（纯 Python，SQLite 后端）；单用户场景性能充足；支持元数据过滤；零配置启动 |
| **定时任务** | APScheduler | Python 原生；支持 cron 和 interval 两种触发模式；可持久化任务到 SQLite；不依赖系统级 cron |
| **Embedding** | text-embedding-3-small | 维度灵活（256/512/1536）；成本极低（$0.02/1M tokens）；中英文表现均衡 |
| **交互层** | CLI（MVP）→ Streamlit | 先用 CLI 跑通核心逻辑和验证闭环，MVP 验证后再用 Streamlit 构建可视化界面；降低前期开发成本 |
| **配置管理** | Pydantic Settings | 类型安全；支持环境变量和 YAML 文件双重加载；自动校验 |

### LLM 模型调度策略

系统不绑定单一模型，而是按任务类型动态选择：

```python
# config/models.yaml 中的模型映射示例
model_routing:
  news_summary: "gemini-2.5-flash"         # 成本敏感，速度优先
  debate_argument: "gemini-2.5-flash"       # 创造性论证
  debate_synthesis: "gemini-2.5-pro"        # 深度综合需要更强推理
  socrates_question: "gemini-2.5-flash"     # 低延迟交互
  observer_eval: "gpt-4o-mini"             # 结构化评估
  cartographer_merge: "gemini-2.5-flash"    # 大量碎片处理
  report_generation: "gemini-2.5-pro"       # 高质量长文本
```

---

## 3. 模块间通信与数据流

### 数据流全景图

```mermaid
flowchart LR
    subgraph INPUT["输入层"]
        RSS_FEEDS["RSS/API<br/>数据源"]
        MANUAL["用户手动<br/>输入片段"]
    end

    subgraph NEWS["Lumina-News"]
        CRAWL["爬取 & 去噪"]
        FILTER["兴趣过滤<br/>(基于知识库锚点)"]
        DEBATE["辩论式精读"]
        BRIEF["DailyBrief<br/>生成"]
    end

    subgraph SOCRATES["Lumina-Socrates"]
        PICK["选题器<br/>(间隔重复)"]
        QA_LOOP["苏格拉底<br/>问答循环"]
        EVAL["Observer<br/>评估"]
        REPORT["自测报告<br/>& WeaknessLog"]
    end

    subgraph CARTO["Lumina-Cartographer"]
        INTAKE["Intake<br/>接收碎片"]
        DEDUP["语义去重"]
        ROUTE["路由分流"]
        MERGE["增量合并"]
        TAG["标签 &<br/>向量索引"]
    end

    subgraph STORE["持久化层"]
        KB_FILES["知识库 MD"]
        VECTOR["ChromaDB"]
        WEAK["WeaknessLog"]
    end

    RSS_FEEDS --> CRAWL --> FILTER --> DEBATE --> BRIEF

    BRIEF -->|"① DailyBrief<br/>(JSON)"| INTAKE
    BRIEF -->|"② DailyBrief<br/>可考核片段"| PICK

    MANUAL --> INTAKE
    INTAKE --> DEDUP --> ROUTE --> MERGE --> TAG

    TAG -->|"③ 写入"| KB_FILES
    TAG -->|"④ 更新索引"| VECTOR

    PICK --> QA_LOOP --> EVAL --> REPORT
    REPORT -->|"⑤ 写入"| WEAK

    WEAK -->|"⑥ 薄弱点 → 选题权重"| PICK
    WEAK -->|"⑦ 补强信号 → 触发采集"| FILTER

    KB_FILES -->|"⑧ 关联锚点 → 兴趣匹配"| FILTER
    KB_FILES -->|"⑨ 标准答案源"| QA_LOOP
    VECTOR -->|"⑩ 语义检索"| QA_LOOP
    VECTOR -->|"⑪ 相似度查询"| DEDUP
```

### 关键数据流路径说明

#### 路径 ①②：News → Cartographer / Socrates

News 模块每日输出 `DailyBrief`（JSON 格式），包含精读后的文章摘要、关键论点、辩论结论。该输出同时流向两个消费者：

- **Cartographer（路径 ①）**：作为新的知识碎片，经过去重和路由后增量合并到知识库
- **Socrates（路径 ②）**：选题器将 DailyBrief 中标记为 `testable: true` 的知识点加入候选题池

```yaml
# DailyBrief 单条目结构示例
- source_url: "https://arxiv.org/abs/2406.xxxxx"
  title: "Attention Is All You Need... Again"
  summary: "..."
  debate_conclusion: "..."
  key_claims:
    - claim: "稀疏注意力在长序列上的加速比达到 O(n√n)"
      confidence: 0.85
      testable: true
  tags: ["transformer", "attention", "efficiency"]
  timestamp: "2026-05-25T08:00:00Z"
```

#### 路径 ⑤⑥⑦：Socrates → WeaknessLog → 反馈闭环

Socrates 模块在每次自测后生成 `WeaknessLog`，记录用户的薄弱知识点。该日志产生两条反馈路径：

- **路径 ⑥ → 选题器**：薄弱点提高对应主题的选题权重，触发间隔重复机制进行强化测试
- **路径 ⑦ → News 兴趣过滤**：持续薄弱的领域会提高相关主题的采集优先级，引导用户补强

#### 路径 ⑧⑨：知识库 → News / Socrates（锚点与答案源）

- **路径 ⑧ 关联锚点**：News 的 Interest Filter 读取知识库中已有的主题标签和概念网络，将新文章与已有知识关联，优先采集与用户知识图谱相关的内容
- **路径 ⑨ 标准答案源**：Socrates Agent 在提问时，从知识库中检索对应的权威内容作为评判用户回答的参考标准

### 闭环机制

三个模块形成一个**自强化的学习闭环**：

```
学新知（News）→ 固化为知识体系（Cartographer）→ 检验掌握程度（Socrates）
     ↑                                                        |
     └──────── 薄弱反馈驱动定向采集和强化 ←─────────────────────┘
```

这个闭环确保系统不是简单的信息堆积，而是一个具备自我诊断和自我修正能力的学习系统。

---

## 4. 各模块内部架构

### 4.1 Lumina-News 模块架构

#### 流水线架构

```mermaid
flowchart TB
    subgraph Crawler["① Crawler 爬取层"]
        DS1["RSS DataSource"]
        DS2["arXiv DataSource"]
        DS3["HackerNews DataSource"]
        DS_N["... 更多数据源"]
        AGG["Aggregator<br/>统一格式化"]
    end

    subgraph Filter["② Interest Filter 兴趣过滤"]
        EMB["Embedding<br/>向量化"]
        SIM["相似度匹配<br/>(vs 知识库锚点)"]
        SCORE["综合评分<br/>兴趣分 + 新颖度 + 薄弱点加权"]
        TOP_K["Top-K 筛选"]
    end

    subgraph Debate["③ Debater Panel 辩论式精读"]
        ADVOCATE["Advocate Agent<br/>(倡导者)"]
        CRITIC["Critic Agent<br/>(批判者)"]
        SYNTH["Synthesizer<br/>(综合者)"]
        MULTI["多轮辩论循环<br/>(2-3 轮)"]
    end

    subgraph Brief["④ DailyBrief Generator"]
        COMPILE["编译辩论结论"]
        FORMAT["格式化输出<br/>(JSON + Markdown)"]
        EMIT["发射事件<br/>通知下游模块"]
    end

    DS1 & DS2 & DS3 & DS_N --> AGG
    AGG -->|"RawArticle[]"| EMB
    EMB --> SIM --> SCORE --> TOP_K
    TOP_K -->|"FilteredArticle[]<br/>(Top 5-10)"| ADVOCATE & CRITIC
    ADVOCATE <-->|"多轮论证"| CRITIC
    ADVOCATE & CRITIC --> SYNTH
    SYNTH -->|"DebateResult[]"| COMPILE
    COMPILE --> FORMAT --> EMIT
```

#### 各组件详细说明

| 组件 | 输入 | 输出 | 职责 |
|---|---|---|---|
| **Crawler** | 配置的数据源列表 | `RawArticle[]` | 从各源拉取原始内容，统一为 `RawArticle` 格式（title, content, url, timestamp） |
| **Interest Filter** | `RawArticle[]` + 知识库锚点 + WeaknessLog | `FilteredArticle[]` | 通过向量相似度和规则评分筛选出用户最可能感兴趣的 Top-K 篇文章 |
| **Debater Panel** | `FilteredArticle` | `DebateResult` | 对每篇文章进行辩论式精读，输出多角度分析结论 |
| **DailyBrief Generator** | `DebateResult[]` | `DailyBrief` (JSON + MD) | 汇编所有辩论结果，生成每日简报，并通知 Cartographer 和 Socrates |

#### 辩论式精读机制

辩论面板由两个对立的 Agent 角色和一个综合者组成：

**Advocate Agent（倡导者）**
- **System Prompt 定位**：你是该论文/文章的积极支持者，负责提炼其核心贡献、创新点和潜在影响力
- **输出**：结构化论证（核心论点、支撑证据、应用前景）

**Critic Agent（批判者）**
- **System Prompt 定位**：你是严谨的学术审稿人，负责找出方法论缺陷、实验局限、未解决的问题和潜在偏见
- **输出**：结构化反驳（方法论质疑、证据不足之处、替代解释、局限性）

**多轮 Prompting 交互流程**：

```
第 1 轮：Advocate 阅读原文 → 生成正面论证
         Critic 阅读原文   → 生成批判意见
第 2 轮：Advocate 阅读 Critic 的批判 → 针对性回应和补充论证
         Critic 阅读 Advocate 的回应 → 进一步质疑或承认合理性
第 3 轮（可选）：若分歧仍大，再进行一轮交锋
最终：  Synthesizer 综合双方论点 → 生成平衡结论 + 可信度评分
```

这种设计模拟了学术 Peer Review 的过程，确保用户获取的不是单一视角的简单摘要，而是经过**对抗性思辨**后的深度理解。

---

### 4.2 Lumina-Socrates 模块架构

#### LangGraph 状态机

```mermaid
stateDiagram-v2
    [*] --> TopicSelection: 启动自测

    TopicSelection --> SocratesAsk: 选定主题 & 首层问题

    SocratesAsk --> WaitUserResponse: 提出启发式问题

    WaitUserResponse --> ObserverEval: 用户作答

    ObserverEval --> RouteDecision: 评估完成

    state RouteDecision <<choice>>
    RouteDecision --> SocratesAsk: 追问<br/>[理解不充分,<br/>同层深挖]
    RouteDecision --> HintProvider: 给提示<br/>[方向正确但卡住]
    RouteDecision --> NextLayer: 进入下一层<br/>[当前层掌握良好]
    RouteDecision --> SessionEnd: 结束<br/>[达到最大层数<br/>或所有层完成]

    HintProvider --> WaitUserResponse: 提供苏格拉底式引导

    NextLayer --> SocratesAsk: 递进到更深层次

    SessionEnd --> ReportGeneration: 生成自测报告

    ReportGeneration --> [*]: 写入 WeaknessLog
```

#### Agent 职责分离设计

系统严格将"提问"和"评估"拆分为两个独立 Agent，避免角色冲突：

| 维度 | Socrates Agent | Observer Agent |
|---|---|---|
| **角色定位** | 苏格拉底式教师——只提问，不给答案 | 隐形考官——静默评估，不干预对话 |
| **输入** | 当前主题、层级、对话历史 | 用户回答、标准答案（来自知识库）、评估 rubric |
| **输出** | 启发式问题 / 苏格拉底式提示 | 结构化评分（理解度、准确性、深度）+ 路由建议 |
| **关键约束** | 绝不直接给出答案；问题逐层递进（表层 → 机制 → 应用 → 批判） | 评估独立于提问逻辑；输出必须包含路由决策 |
| **System Prompt 核心指令** | "你是苏格拉底，通过反问引导学生自己发现答案" | "你是考试观察员，根据 rubric 客观评分并决定下一步动作" |

#### 状态定义（State Schema）

```python
from typing import TypedDict, Literal
from langgraph.graph import MessagesState

class SocratesState(TypedDict):
    # ---- 会话上下文 ----
    topic_id: str                          # 当前考核主题 ID
    topic_title: str                       # 主题标题
    knowledge_context: str                 # 从知识库检索的参考内容

    # ---- 层级控制 ----
    current_layer: int                     # 当前考核层级 (1=表层理解, 2=机制原理, 3=应用迁移, 4=批判反思)
    max_layers: int                        # 本次会话最大层级（默认 3）
    question_count: int                    # 当前层级已提问数
    max_questions_per_layer: int           # 每层最大提问数（默认 5）

    # ---- 对话历史 ----
    conversation_history: list[dict]       # 完整对话记录 [{role, content, timestamp}]
    current_question: str                  # 当前问题
    user_response: str                     # 用户当前回答

    # ---- 评估状态 ----
    layer_scores: list[dict]              # 各层评分 [{layer, score, feedback}]
    weakness_log: list[dict]              # 发现的薄弱点 [{topic, gap, severity}]
    hint_count: int                        # 当前层级已给提示数

    # ---- 路由决策 ----
    route_decision: Literal[
        "follow_up",    # 追问（同层深挖）
        "hint",         # 给提示
        "next_layer",   # 进入下一层
        "end"           # 结束会话
    ]
```

#### 条件边路由逻辑

Observer Agent 输出评估结果后，系统根据以下逻辑决定路由：

```python
def route_after_eval(state: SocratesState) -> str:
    score = state["layer_scores"][-1]["score"]  # 最新评分 (0-10)
    hints = state["hint_count"]
    questions = state["question_count"]
    layer = state["current_layer"]
    max_layers = state["max_layers"]

    # 规则 1: 掌握良好 → 进入下一层
    if score >= 7:
        if layer >= max_layers:
            return "end"
        return "next_layer"

    # 规则 2: 方向正确但不完整 → 给提示（最多 2 次）
    if 4 <= score < 7 and hints < 2:
        return "hint"

    # 规则 3: 理解不足 → 追问深挖
    if score < 4 and questions < state["max_questions_per_layer"]:
        return "follow_up"

    # 规则 4: 当前层已耗尽尝试 → 记录薄弱点并继续
    if questions >= state["max_questions_per_layer"]:
        if layer >= max_layers:
            return "end"
        return "next_layer"  # 带着薄弱记录进入下一层

    return "follow_up"  # 默认：继续追问
```

#### 问题层级递进示例

以"Transformer 中的 Attention 机制"为例：

| 层级 | 考核目标 | 问题示例 |
|---|---|---|
| Layer 1 表层理解 | 能否描述核心概念 | "你能解释一下 Self-Attention 的基本思想是什么吗？" |
| Layer 2 机制原理 | 能否解释内部运作 | "Q、K、V 三个矩阵分别扮演什么角色？为什么要做 scale？" |
| Layer 3 应用迁移 | 能否联系其他场景 | "如果要处理长度为 10 万的序列，标准 Attention 会遇到什么问题？你会如何改进？" |
| Layer 4 批判反思 | 能否评价和质疑 | "有人说 Attention 本质上是一种软检索，你同意吗？它与传统信息检索有什么根本区别？" |

---

### 4.3 Lumina-Cartographer 模块架构

#### 处理流水线

```mermaid
flowchart TB
    subgraph Intake["① Intake 碎片接收"]
        FROM_NEWS["来自 News<br/>DailyBrief"]
        FROM_SOCRATES["来自 Socrates<br/>WeaknessLog 补强"]
        FROM_USER["用户手动输入"]
        NORMALIZE["归一化<br/>→ KnowledgeFragment"]
    end

    subgraph Dedup["② Deduper 语义去重"]
        EMBED_FRAG["Fragment 向量化"]
        QUERY_VDB["查询 ChromaDB<br/>Top-3 相似"]
        DEDUP_DECIDE{"相似度<br/>> 0.92?"}
    end

    subgraph Router["③ Router 关系分流"]
        CLASSIFY["LLM 分类<br/>关系类型"]
        R_EXTEND["EXTEND<br/>扩展已有笔记"]
        R_NEW["NEW<br/>创建新笔记"]
        R_LINK["LINK<br/>建立关联"]
    end

    subgraph Processors["④ 处理器"]
        MERGER["Merger<br/>增量合并到已有笔记"]
        CREATOR["Creator<br/>生成新笔记文件"]
        LINKER["Linker<br/>更新双向链接"]
    end

    subgraph Tagger["⑤ Tagger 标签与索引"]
        AUTO_TAG["自动标签提取"]
        UPDATE_IDX["更新 ChromaDB 索引"]
        UPDATE_META["更新笔记 Frontmatter"]
    end

    FROM_NEWS & FROM_SOCRATES & FROM_USER --> NORMALIZE
    NORMALIZE -->|"KnowledgeFragment"| EMBED_FRAG
    EMBED_FRAG --> QUERY_VDB --> DEDUP_DECIDE
    DEDUP_DECIDE -->|"是：标记为重复<br/>跳过或仅追加来源"| UPDATE_META
    DEDUP_DECIDE -->|"否：新碎片"| CLASSIFY
    CLASSIFY --> R_EXTEND & R_NEW & R_LINK
    R_EXTEND --> MERGER
    R_NEW --> CREATOR
    R_LINK --> LINKER
    MERGER & CREATOR & LINKER --> AUTO_TAG
    AUTO_TAG --> UPDATE_IDX --> UPDATE_META
```

#### 碎片接收与归一化

所有输入（无论来自 News、Socrates 还是用户手动输入）都先被归一化为统一的 `KnowledgeFragment` 结构：

```python
@dataclass
class KnowledgeFragment:
    id: str                    # UUID
    content: str               # 核心内容（纯文本）
    source: str                # 来源标识（"news", "socrates", "manual"）
    source_ref: str            # 来源引用（URL / session_id / 用户标注）
    tags: list[str]            # 初始标签（来源模块预打的标签）
    timestamp: datetime        # 接收时间
    metadata: dict             # 附加元数据（如 confidence score）
```

#### 增量合并（Merge）操作逻辑

Merger 是 Cartographer 最核心的组件，其设计遵循**"只增不改"** 原则（详见 [ADR-004](#adr-004-为什么-merger-默认只增不改)）：

```mermaid
flowchart TB
    INPUT["输入：KnowledgeFragment<br/>+ 目标笔记路径"] --> LOAD["加载目标笔记"]
    LOAD --> PARSE["解析笔记结构<br/>(Frontmatter + Sections)"]
    PARSE --> LOCATE["定位最佳插入位置<br/>(按 Section 语义匹配)"]
    LOCATE --> DECIDE{"操作类型"}

    DECIDE -->|"追加新段落"| APPEND["在匹配 Section 末尾<br/>追加新内容段"]
    DECIDE -->|"追加新 Section"| NEW_SEC["创建新 Section<br/>并追加"]
    DECIDE -->|"补充细节"| ENRICH["在已有段落后<br/>追加补充说明块"]

    APPEND & NEW_SEC & ENRICH --> ADD_SOURCE["追加来源引用<br/>到 References Section"]
    ADD_SOURCE --> UPDATE_FM["更新 Frontmatter<br/>(updated_at, sources)"]
    UPDATE_FM --> WRITE["写回文件"]
```

**合并规则**：

| 规则 | 说明 |
|---|---|
| **不修改已有文本** | 已有内容视为"已验证的知识"，不做改写或删除 |
| **追加有标记** | 新增内容以 `<!-- added: 2026-05-25, source: news -->` 注释标记来源和时间 |
| **冲突保留双方** | 若新碎片与已有内容矛盾，保留双方并标记 `<!-- conflict -->` 供人工审阅 |
| **来源可追溯** | 每个新增段落都链接到原始来源，方便回溯验证 |

#### 知识库目录结构与文件模板

```
knowledge-base/
├── _index.md                  # 知识库全局索引
├── _templates/                # 笔记模板
│   ├── concept.md            # 概念笔记模板
│   ├── paper.md              # 论文笔记模板
│   └── topic.md              # 主题综述模板
├── areas/                     # 按领域分类
│   ├── machine-learning/
│   │   ├── _overview.md      # 领域概览
│   │   ├── transformer.md
│   │   ├── attention.md
│   │   └── ...
│   ├── systems/
│   └── ...
├── papers/                    # 论文笔记
│   ├── 2026/
│   │   ├── arxiv-2406-xxxxx.md
│   │   └── ...
│   └── ...
└── daily-briefs/             # DailyBrief 归档
    ├── 2026-05-25.md
    └── ...
```

**概念笔记模板** (`_templates/concept.md`)：

```markdown
---
title: "{{ title }}"
aliases: []
tags: []
created_at: "{{ timestamp }}"
updated_at: "{{ timestamp }}"
sources: []
status: "seed"  # seed → growing → mature
---

# {{ title }}

## 定义

## 核心原理

## 关键要点

## 应用场景

## 与其他概念的关系

## 参考资料
```

---

## 5. 持久化层设计

### 总览

```mermaid
graph LR
    subgraph Files["文件系统"]
        KB["知识库<br/>Markdown"]
        BRIEF["DailyBrief<br/>JSON + MD"]
        CONFIG_F["配置文件<br/>YAML"]
        WL_F["WeaknessLog<br/>YAML"]
    end

    subgraph DB["嵌入式数据库"]
        CHROMA["ChromaDB<br/>(SQLite 后端)"]
        SCHED["APScheduler<br/>JobStore (SQLite)"]
    end

    KB --- CHROMA
```

### 5.1 知识库文件结构和命名规范

| 规范 | 说明 | 示例 |
|---|---|---|
| **文件命名** | 全小写，连字符分隔，避免特殊字符 | `attention-mechanism.md` |
| **论文笔记** | 格式：`{source}-{id}.md` | `arxiv-2406-12345.md` |
| **DailyBrief** | 格式：`YYYY-MM-DD.md` | `2026-05-25.md` |
| **Frontmatter** | 每个 MD 文件必须包含 YAML Frontmatter | 见上方模板 |
| **内部链接** | 使用 Obsidian 兼容的 `[[wikilink]]` 格式 | `[[transformer]]` |

### 5.2 向量索引的构建和更新策略

```yaml
# ChromaDB 集合设计
collections:
  - name: "knowledge_base"
    description: "知识库笔记的段落级索引"
    embedding_model: "text-embedding-3-small"
    embedding_dim: 512
    metadata_fields:
      - file_path        # 源文件路径
      - section_title    # 所属 Section 标题
      - tags             # 标签列表
      - updated_at       # 最后更新时间
    chunking:
      strategy: "section"  # 按 Markdown Section 分块
      max_tokens: 500      # 单块最大 token 数
      overlap: 50          # 块间重叠 token 数

  - name: "daily_briefs"
    description: "DailyBrief 条目索引"
    embedding_model: "text-embedding-3-small"
    embedding_dim: 256    # 更短的维度，节省存储
    metadata_fields:
      - date
      - source_url
      - tags
```

**索引更新策略**：

| 触发条件 | 操作 | 说明 |
|---|---|---|
| Cartographer 写入新笔记 | 增量索引 | 仅对新增/修改的 Section 生成向量并 upsert |
| Cartographer 修改已有笔记 | 部分更新 | 重新向量化被修改的 Section，替换旧向量 |
| 每日定时任务 | 全量校验 | 扫描文件系统与 ChromaDB 的一致性，修复漂移 |
| 用户手动触发 | 全量重建 | `lumina reindex` 命令，重建全部向量索引 |

### 5.3 WeaknessLog 数据格式

```yaml
# weakness_log.yaml
version: "1.0"
entries:
  - id: "wl-20260525-001"
    timestamp: "2026-05-25T09:30:00Z"
    session_id: "socrates-session-abc123"
    topic_id: "attention-mechanism"
    topic_title: "Attention 机制"

    weaknesses:
      - gap: "无法准确解释 Multi-Head Attention 中 head 数量对性能的影响"
        layer: 2        # 在第几层暴露的
        severity: "high"  # low / medium / high
        score: 3          # Observer 评分 (0-10)
        related_notes:
          - "areas/machine-learning/attention.md"
          - "areas/machine-learning/transformer.md"

      - gap: "混淆了 Cross-Attention 和 Self-Attention 的使用场景"
        layer: 3
        severity: "medium"
        score: 5
        related_notes:
          - "areas/machine-learning/attention.md"

    overall_score: 5.5
    recommended_review_date: "2026-05-28T00:00:00Z"  # 间隔重复计算出的下次复习日期
    review_count: 0       # 已复习次数
    last_review: null
```

### 5.4 全局配置文件结构

```yaml
# config/settings.yaml
app:
  name: "Lumina-Scholar"
  version: "0.1.0"
  data_dir: "./data"
  knowledge_base_dir: "./data/knowledge-base"
  log_level: "INFO"

llm:
  default_provider: "google"        # google / openai
  model_routing:                     # 按任务路由模型
    news_summary: "gemini-2.5-flash"
    debate_argument: "gemini-2.5-flash"
    debate_synthesis: "gemini-2.5-pro"
    socrates_question: "gemini-2.5-flash"
    observer_eval: "gpt-4o-mini"
    cartographer_merge: "gemini-2.5-flash"
    report_generation: "gemini-2.5-pro"
  temperature:
    creative: 0.8     # 辩论、提问
    analytical: 0.2   # 评估、合并
  api_keys:
    google: "${GOOGLE_API_KEY}"      # 从环境变量加载
    openai: "${OPENAI_API_KEY}"

embedding:
  model: "text-embedding-3-small"
  dimensions: 512
  provider: "openai"

vector_db:
  provider: "chromadb"
  persist_dir: "./data/chromadb"
  distance_metric: "cosine"

news:
  schedule: "0 8 * * *"              # 每天早上 8 点运行
  sources:                            # 数据源列表
    - type: "rss"
      name: "ArXiv CS.AI"
      url: "https://rss.arxiv.org/rss/cs.AI"
      enabled: true
    - type: "api"
      name: "HackerNews Top"
      endpoint: "https://hacker-news.firebaseio.com/v0/topstories.json"
      enabled: true
  filter:
    top_k: 8                         # 每日精选篇数
    similarity_threshold: 0.3        # 兴趣匹配最低阈值
  debate:
    rounds: 2                         # 辩论轮数
    max_tokens_per_turn: 800

socrates:
  default_max_layers: 3
  max_questions_per_layer: 5
  max_hints_per_layer: 2
  scoring_rubric:
    follow_up_threshold: 4           # 低于此分追问
    hint_threshold: 7                # 低于此分给提示
    pass_threshold: 7                # 高于此分通过
  spaced_repetition:
    algorithm: "sm2"                  # SuperMemo 2 算法
    initial_interval_days: 3
    easy_bonus: 1.3

cartographer:
  dedup_threshold: 0.92              # 语义去重相似度阈值
  merge_strategy: "append_only"      # append_only / smart_merge
  auto_tag_count: 5                  # 自动标签数量上限
```

---

## 6. 可扩展性设计

### 6.1 添加新的数据源

所有数据源实现 `DataSource` 抽象接口，通过配置文件注册即可接入：

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass
class RawArticle:
    title: str
    content: str
    url: str
    timestamp: datetime
    source_name: str
    metadata: dict = field(default_factory=dict)

class DataSource(ABC):
    """数据源抽象接口——实现此接口即可接入新数据源"""

    @abstractmethod
    def get_name(self) -> str:
        """数据源的唯一名称标识"""
        ...

    @abstractmethod
    async def fetch(self, since: datetime | None = None) -> list[RawArticle]:
        """
        拉取新内容。

        Args:
            since: 可选，仅拉取此时间之后的内容

        Returns:
            标准化的 RawArticle 列表
        """
        ...

    @abstractmethod
    def is_available(self) -> bool:
        """检查数据源是否可用（网络连通性、API Key 有效等）"""
        ...
```

**添加新数据源的步骤**：

1. 在 `lumina/news/sources/` 下创建新文件，实现 `DataSource` 接口
2. 在 `config/settings.yaml` 的 `news.sources` 中添加配置项
3. 无需修改 Crawler 或 Filter 的任何代码——Aggregator 自动发现并调用

### 6.2 自定义 Agent 角色

所有 Agent 的行为通过 System Prompt 配置文件驱动，无需修改代码：

```yaml
# config/prompts/socrates_agent.yaml
name: "Socrates Agent"
version: "1.0"
system_prompt: |
  你是苏格拉底，一位古希腊哲学家，以提问法著称。
  你的核心原则：
  1. 绝不直接给出答案
  2. 通过反问引导学生自己发现真理
  3. 从简单到复杂逐步深入
  4. 对学生的每个回答都追问"为什么"
  ...

# 自定义角色示例：将苏格拉底替换为费曼
# config/prompts/feynman_agent.yaml
name: "Feynman Agent"
version: "1.0"
system_prompt: |
  你是理查德·费曼，一位以简洁解释著称的物理学家。
  你的核心原则：
  1. 用最简单的语言解释最复杂的概念
  2. 要求学生用自己的话重新表述
  3. 如果学生无法简单解释，说明他还没真正理解
  ...
```

切换方式：在 `config/settings.yaml` 中修改 prompt 文件路径即可。

### 6.3 切换 LLM 后端

通过 `LLMProvider` 抽象层隔离具体模型调用：

```python
class LLMProvider(ABC):
    @abstractmethod
    async def generate(self, messages: list[dict], **kwargs) -> str: ...

    @abstractmethod
    async def embed(self, texts: list[str]) -> list[list[float]]: ...

# 内置实现
class GoogleProvider(LLMProvider): ...   # Gemini 系列
class OpenAIProvider(LLMProvider): ...   # GPT 系列
class OllamaProvider(LLMProvider): ...   # 本地模型（扩展）
```

切换步骤：

1. 实现 `LLMProvider` 接口
2. 在 `config/settings.yaml` 中设置 `llm.default_provider`
3. 配置对应的 API Key 或本地模型路径

---

## 7. 关键设计决策记录（ADR）

### ADR-001: 为什么 Socrates 和 Observer 分离

| 项目 | 内容 |
|---|---|
| **状态** | 已采纳 |
| **日期** | 2026-05-25 |
| **上下文** | 在自测模块中，需要一个角色提问、一个角色评估。最初考虑用单一 Agent 同时完成提问和评估。 |
| **决策** | 将提问（Socrates Agent）和评估（Observer Agent）拆分为两个独立 Agent，各自拥有独立的 System Prompt 和调用链。 |
| **理由** | 1. **角色冲突**：单一 Agent 同时扮演"不给答案的提问者"和"知道标准答案的评估者"会导致 Prompt 指令矛盾，实测中出现提问时泄露答案的情况。<br/>2. **评估客观性**：Observer 独立于对话流程，不会被对话惯性影响，评分更客观。<br/>3. **可独立优化**：两个 Agent 可以分别选择不同的模型（Socrates 用低延迟模型保证交互流畅，Observer 用更强模型保证评估质量）。<br/>4. **可测试性**：评估逻辑独立后，可以用标准化测试集单独验证 Observer 的评分一致性。 |
| **后果** | 增加了一次 LLM 调用（每轮多一次 Observer 评估），但总 token 消耗可控（Observer 输入简短，输出结构化）。 |

---

### ADR-002: 为什么知识库用 Markdown 而非数据库

| 项目 | 内容 |
|---|---|
| **状态** | 已采纳 |
| **日期** | 2026-05-25 |
| **上下文** | 知识库需要持久存储用户的结构化知识。候选方案包括：关系数据库（SQLite/PostgreSQL）、图数据库（Neo4j）、本地 Markdown 文件。 |
| **决策** | 使用本地 Markdown 文件作为知识库的主存储格式，辅以 ChromaDB 向量索引支持语义检索。 |
| **理由** | 1. **人可读可编辑**：用户可以直接用任何文本编辑器查看和修改知识库，无需专用工具。<br/>2. **Obsidian 兼容**：大量用户已使用 Obsidian 管理笔记，Markdown + Wikilink 格式可以无缝对接。<br/>3. **Git 友好**：纯文本文件天然支持 Git 版本控制，用户可以追踪知识库的每一次变更。<br/>4. **无运维负担**：无需安装、配置或维护数据库服务。<br/>5. **数据主权**：用户的知识完全以人类可读的文件存储在本地，不依赖任何私有格式或服务。 |
| **权衡** | 复杂查询（如"找出所有引用了某论文的笔记"）性能不如数据库，但通过 ChromaDB 向量检索和文件扫描可以弥补，在单用户规模下性能完全足够。 |

---

### ADR-003: 为什么辩论式精读而非单 Agent 总结

| 项目 | 内容 |
|---|---|
| **状态** | 已采纳 |
| **日期** | 2026-05-25 |
| **上下文** | News 模块需要对采集到的文章进行深度阅读并生成摘要。最简方案是单个 Agent 直接总结，但担心产出质量不够高。 |
| **决策** | 采用 Advocate + Critic 双 Agent 辩论机制，再由 Synthesizer 综合结论。 |
| **理由** | 1. **对抗性思辨消除偏见**：单一 Agent 倾向于生成正面或中性总结，缺乏批判性。双 Agent 辩论迫使系统考虑正反两面。<br/>2. **可信度评分更准确**：经过辩论后，Synthesizer 能更准确地给出论点的可信度评分——有充分反驳的论点会获得更低的可信度。<br/>3. **学习价值更高**：用户不仅获得"这篇文章说了什么"，还获得"这篇文章的论点有哪些值得质疑之处"，培养批判性思维。<br/>4. **实测效果**：在原型测试中，辩论式精读生成的 DailyBrief 在"信息密度"和"观点多样性"上显著优于单 Agent 总结。 |
| **后果** | 每篇文章的 LLM 调用从 1 次增加到 5-7 次（2 轮辩论 + 综合），成本增加约 5 倍。但由于 Interest Filter 已将文章数量控制在 5-10 篇/天，总成本仍在可接受范围（约 $0.1-0.3/天）。 |

---

### ADR-004: 为什么 Merger 默认只增不改

| 项目 | 内容 |
|---|---|
| **状态** | 已采纳 |
| **日期** | 2026-05-25 |
| **上下文** | Cartographer 的 Merger 组件需要将新的知识碎片合并到已有笔记中。需要决定合并策略：是允许 LLM 自由改写已有内容，还是仅追加新内容。 |
| **决策** | Merger 默认采用 `append_only` 策略——只在已有笔记中追加新段落和新信息，绝不修改或删除已有文本。 |
| **理由** | 1. **知识安全**：已有内容可能已经被用户手动审阅和修正过，LLM 改写可能引入错误或丢失用户的修订。<br/>2. **可追溯性**：每次追加都带有来源和时间标记，用户可以清晰看到知识是如何增长的。<br/>3. **冲突可见**：当新碎片与已有内容矛盾时，保留双方并标记 `<!-- conflict -->`，让用户做最终判断。<br/>4. **信任建设**：用户需要信任系统不会悄悄修改已有知识，`append_only` 提供了这种信任基础。<br/>5. **可逆性**：追加操作天然可逆（删除最新追加的段落即可），而改写操作难以回滚。 |
| **备选** | 保留 `smart_merge` 模式作为高级选项（配置开关），允许 LLM 在用户确认后重组笔记结构，但默认关闭。 |

---

### ADR-005: 为什么选题器使用间隔重复机制

| 项目 | 内容 |
|---|---|
| **状态** | 已采纳 |
| **日期** | 2026-05-25 |
| **上下文** | Socrates 模块的选题器需要决定"今天测什么"。简单方案是随机选题或按时间倒序，但这无法针对性地强化薄弱点。 |
| **决策** | 选题器采用基于 SM-2（SuperMemo 2）算法的间隔重复机制，结合 WeaknessLog 中的薄弱点数据动态调整选题权重。 |
| **理由** | 1. **认知科学支撑**：间隔重复是经过大量实证研究验证的最高效记忆强化策略。遗忘曲线表明，在即将遗忘时复习效果最佳。<br/>2. **个性化强化**：WeaknessLog 中 severity 为 `high` 的薄弱点会被分配更短的复习间隔，确保薄弱环节得到及时强化。<br/>3. **避免重复测试已掌握内容**：已经多次通过测试的主题，复习间隔会指数级增长，避免浪费用户时间。<br/>4. **与闭环协同**：当某个主题的薄弱点被 Cartographer 补强（新增了相关知识）后，选题器会适时安排复测，验证补强效果。 |
| **实现要点** | 每个主题维护 `easiness_factor`、`interval`、`repetitions` 三个 SM-2 核心参数，存储在 WeaknessLog 中。选题时计算所有候选主题的优先级分数：`priority = (1 / days_until_review) * severity_weight`，选取 Top-N 进行测试。 |
| **后果** | 需要持久化每个主题的 SM-2 状态，增加了 WeaknessLog 的数据复杂度。但 YAML 格式足以承载，无需额外存储。 |

---

> **文档维护说明**：本文档随系统迭代持续更新。重大架构变更需先在 ADR 区记录决策，再更新对应的架构图和说明。
