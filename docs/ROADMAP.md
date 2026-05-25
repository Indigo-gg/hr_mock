0
# Lumina-Scholar 开发路线图

> **项目定位**：基于 LangGraph 的个人终身学习系统
> **启动日期**：2026-06-02（第 1 周周一）
> **预计核心交付**：8 周（远期迭代持续推进）
> **维护者**：Lumina-Scholar Team

---

## 目录

- [Lumina-Scholar 开发路线图](#lumina-scholar-开发路线图)
  - [目录](#目录)
  - [项目概览](#项目概览)
  - [开发阶段总览](#开发阶段总览)
  - [Phase 0：项目基础搭建（第 1 周）](#phase-0项目基础搭建第-1-周)
    - [任务清单](#任务清单)
    - [推荐目录结构](#推荐目录结构)
    - [交付物](#交付物)
  - [Phase 1：Socrates 自测核心（第 2-3 周）](#phase-1socrates-自测核心第-2-3-周)
    - [架构设计](#架构设计)
    - [任务清单](#任务清单-1)
    - [三层追问策略](#三层追问策略)
    - [交付物](#交付物-1)
  - [Phase 2：Cartographer 知识整理（第 4-5 周）](#phase-2cartographer-知识整理第-4-5-周)
    - [数据流设计](#数据流设计)
    - [任务清单](#任务清单-2)
    - [知识文件模板](#知识文件模板)
    - [交付物](#交付物-2)
  - [Phase 3：选题器增强 + 间隔重复（第 5 周）](#phase-3选题器增强--间隔重复第-5-周)
    - [选题策略架构](#选题策略架构)
    - [任务清单](#任务清单-3)
    - [间隔重复时间表](#间隔重复时间表)
    - [交付物](#交付物-3)
  - [Phase 4：News 前沿资讯（第 6-7 周）](#phase-4news-前沿资讯第-6-7-周)
    - [辩论式精读架构](#辩论式精读架构)
    - [任务清单](#任务清单-4)
    - [兴趣画像配置示例](#兴趣画像配置示例)
    - [交付物](#交付物-4)
  - [Phase 5：闭环打通 + 体验优化（第 8 周）](#phase-5闭环打通--体验优化第-8-周)
    - [闭环数据流](#闭环数据流)
    - [任务清单](#任务清单-5)
    - [交付物](#交付物-5)
  - [Phase 6：UI 与体验升级（远期）](#phase-6ui-与体验升级远期)
    - [规划概览](#规划概览)
    - [任务清单](#任务清单-6)
    - [交付物](#交付物-6)
  - [验收标准汇总](#验收标准汇总)
  - [风险与依赖](#风险与依赖)
    - [风险矩阵](#风险矩阵)
    - [外部依赖](#外部依赖)
    - [成本预估](#成本预估)
  - [里程碑总结](#里程碑总结)

---

## 项目概览

Lumina-Scholar 围绕 **"采集 → 内化 → 体系化"** 的学习闭环，构建三大核心模块：

```mermaid
graph LR
    subgraph Lumina-Scholar
        A["Lumina-News<br/>前沿资讯采集与辩证精读"]
        B["Lumina-Socrates<br/>苏格拉底式启发自测"]
        C["Lumina-Cartographer<br/>碎片知识增量系统化"]
    end

    A -- "DailyBrief 输入新知" --> B
    B -- "WeaknessLog 暴露盲区" --> C
    C -- "知识库反哺选题 & 标准答案" --> B
    C -- "关联锚点" --> A
    A -- "新知沉淀" --> C
```

| 模块 | 核心职责 | 关键技术 |
|------|----------|----------|
| **Lumina-News** | 从 arXiv / GitHub Trending 采集前沿资讯，经辩论式精读后生成 DailyBrief | arXiv API、LLM 辩论 Agent 组、APScheduler |
| **Lumina-Socrates** | 以苏格拉底追问法进行自测，暴露知识盲区并生成评估报告 | LangGraph StateGraph、多 Agent 协作、遗忘曲线 |
| **Lumina-Cartographer** | 将碎片知识去重、合并、标签化，增量维护结构化知识库 | ChromaDB 向量索引、语义去重、Markdown 模板 |

---

## 开发阶段总览

```mermaid
gantt
    title Lumina-Scholar 开发路线图
    dateFormat  YYYY-MM-DD
    axisFormat  %m/%d

    section Phase 0 - 基础搭建
    项目初始化与目录结构       :p0a, 2026-06-02, 2d
    LangGraph 基础设施         :p0b, after p0a, 2d
    LLM 接入层与配置框架       :p0c, after p0b, 1d

    section Phase 1 - Socrates 核心
    StateGraph 状态机设计      :p1a, 2026-06-09, 3d
    Socrates Agent 实现        :p1b, after p1a, 3d
    Observer Agent 实现        :p1c, after p1b, 2d
    选题器与评估报告           :p1d, after p1c, 2d
    CLI 交互与集成测试         :p1e, after p1d, 2d

    section Phase 2 - Cartographer
    知识文件模板设计           :p2a, 2026-06-23, 2d
    ChromaDB 向量索引          :p2b, after p2a, 3d
    Deduper 语义去重           :p2c, after p2b, 2d
    Merger 增量合并            :p2d, after p2c, 2d
    Tagger 与 WeaknessLog 对接 :p2e, after p2d, 2d

    section Phase 3 - 选题增强
    弱项优先与遗忘曲线         :p3a, 2026-07-06, 2d
    新知检验与向量联动         :p3b, after p3a, 2d

    section Phase 4 - News 资讯
    arXiv 与 GitHub 采集       :p4a, 2026-07-13, 3d
    兴趣过滤器                 :p4b, after p4a, 2d
    辩论式精读 Agent           :p4c, after p4b, 3d
    DailyBrief 与定时任务      :p4d, after p4c, 2d

    section Phase 5 - 闭环打通
    三模块数据流打通           :p5a, 2026-07-27, 3d
    配置收口与 CLI 优化        :p5b, after p5a, 3d

    section Phase 6 - UI 升级（远期）
    Streamlit Web UI           :p6a, 2026-08-10, 7d
    知识图谱与仪表盘           :p6b, after p6a, 7d
```

---

## Phase 0：项目基础搭建（第 1 周）

> **目标**：搭建可运行的项目骨架，确保 LLM 调用链路通畅。

### 任务清单

| # | 任务 | 说明 | 优先级 |
|---|------|------|--------|
| 0.1 | 初始化 Python 项目 | 使用 `uv` 初始化项目，配置 `pyproject.toml`，锁定 Python ≥ 3.11 | P0 |
| 0.2 | 搭建项目目录结构 | 按模块划分 `src/lumina_{news,socrates,cartographer}`，建立 `tests/`、`docs/`、`configs/` | P0 |
| 0.3 | 配置 LangGraph 基础设施 | 安装 `langgraph`，创建最小可用的 StateGraph demo | P0 |
| 0.4 | LLM 接入层抽象 | 封装统一的 `LLMProvider`，支持 Gemini / OpenAI 通过配置切换 | P0 |
| 0.5 | 基础配置文件框架 | 兴趣画像 YAML（`interest_profile.yaml`）、全局配置（`settings.yaml`） | P1 |
| 0.6 | 知识库目录结构初始化 | 创建 `knowledge_base/` 目录，含 `topics/`、`weakness_log/`、`daily_briefs/` | P1 |
| 0.7 | CI 与 Lint 配置 | 配置 `ruff`、`mypy`、`pytest`，编写 Makefile / Taskfile | P2 |

### 推荐目录结构

```
lumina-scholar/
├── pyproject.toml
├── README.md
├── configs/
│   ├── settings.yaml            # 全局配置
│   └── interest_profile.yaml    # 兴趣画像
├── src/
│   └── lumina/
│       ├── __init__.py
│       ├── core/                # 共享基础设施
│       │   ├── llm_provider.py  # LLM 接入层抽象
│       │   ├── config.py        # 配置加载
│       │   └── schema.py        # 共享数据模型
│       ├── socrates/            # 苏格拉底自测
│       ├── cartographer/        # 知识整理
│       └── news/                # 前沿资讯
├── knowledge_base/
│   ├── topics/                  # 知识文件（按主题）
│   ├── weakness_log/            # 弱项日志
│   └── daily_briefs/            # 每日简报
├── tests/
├── docs/
└── scripts/
```

### 交付物

- [x] 可通过 `uv run python -m lumina` 启动的空壳项目
- [x] `LLMProvider` 能成功调用 Gemini / OpenAI 并返回响应
- [x] 配置文件可正常加载与校验

---

## Phase 1：Socrates 自测核心（第 2-3 周）

> **目标**：实现核心自测体验——在终端完成一次完整的苏格拉底式自测，并输出评估报告。
> **优先级说明**：这是体验感最强的模块，优先开发以快速验证核心价值。

### 架构设计

```mermaid
stateDiagram-v2
    [*] --> TopicSelection: 启动自测
    TopicSelection --> SocraticDialogue: 确定主题

    state SocraticDialogue {
        [*] --> AskQuestion
        AskQuestion --> WaitForAnswer: 提出问题
        WaitForAnswer --> EvaluateAnswer: 用户作答
        EvaluateAnswer --> DeepDive: 回答模糊/错误
        EvaluateAnswer --> AskQuestion: 回答正确，继续追问
        DeepDive --> WaitForAnswer: 三层追问
        EvaluateAnswer --> [*]: 达到追问上限/覆盖完毕
    }

    SocraticDialogue --> ObserverEvaluation: 对话结束
    ObserverEvaluation --> ReportGeneration: 后台评估完成
    ReportGeneration --> WeaknessLogUpdate: 生成报告
    WeaknessLogUpdate --> [*]: 写入弱项日志
```

### 任务清单

| # | 任务 | 说明 | 优先级 |
|---|------|------|--------|
| 1.1 | LangGraph StateGraph 设计 | 定义状态节点（选题 → 对话 → 评估 → 报告）、状态数据结构 | P0 |
| 1.2 | Socrates Agent 实现 | 设计 System Prompt，实现三层追问逻辑：表层理解 → 底层原理 → 边界反例 | P0 |
| 1.3 | Observer Agent 实现 | 后台静默评估用户每轮回答，打分并记录知识盲区，写入 WeaknessLog | P0 |
| 1.4 | 基础选题器 | 支持手动指定主题 + 从预设主题池随机选题 | P1 |
| 1.5 | 评估报告生成器 | 汇总 Observer 评估结果，生成结构化 Markdown 报告 | P1 |
| 1.6 | CLI 交互循环 | 实现终端交互界面，支持实时对话、中途退出、报告查看 | P1 |
| 1.7 | 单元测试与集成测试 | 对状态机流转、Agent 输出格式进行测试 | P2 |

### 三层追问策略

```
┌─────────────────────────────────────────────┐
│  第一层：表层理解                              │
│  "请解释一下 X 的基本概念和核心作用"            │
├─────────────────────────────────────────────┤
│  第二层：底层原理                              │
│  "为什么 X 要这样设计？背后的权衡是什么？"       │
├─────────────────────────────────────────────┤
│  第三层：边界与反例                            │
│  "在什么场景下 X 会失效？有哪些替代方案？"       │
└─────────────────────────────────────────────┘
```

### 交付物

- [x] 在终端运行 `uv run lumina socrates start` 进入自测
- [x] 完成一轮 3-5 个问题的苏格拉底式追问对话
- [x] 自动生成 Markdown 格式的评估报告
- [x] WeaknessLog 文件正确写入并可查看

---

## Phase 2：Cartographer 知识整理（第 4-5 周）

> **目标**：实现碎片知识的自动归档与增量系统化，让自测暴露的盲区自动进入知识库。

### 数据流设计

```mermaid
flowchart TD
    A["WeaknessLog<br/>(来自 Socrates)"] --> B["Deduper<br/>语义去重与关联发现"]
    D["用户手动笔记"] --> B
    B --> C["Merger<br/>增量合并逻辑"]
    C --> E["知识文件<br/>统一 Markdown 模板"]
    E --> F["Tagger<br/>自动标签 + 热度统计"]
    F --> G["ChromaDB<br/>向量索引"]
    G --> H["语义检索 API"]
```

### 任务清单

| # | 任务 | 说明 | 优先级 |
|---|------|------|--------|
| 2.1 | 知识文件 Markdown 模板设计 | 统一格式：元数据（标签、来源、更新时间）+ 正文 + 关联链接 | P0 |
| 2.2 | ChromaDB 向量索引构建 | 对知识文件进行分块 embedding，支持语义检索 | P0 |
| 2.3 | Deduper 语义去重 | 基于向量相似度检测重复/高度相似的知识片段，合并或标记 | P0 |
| 2.4 | Merger 增量合并 | 新知识与已有知识文件的智能合并，保留历史版本 | P1 |
| 2.5 | Tagger 自动标签 | LLM 自动打标签 + 基于访问/更新频率的热度统计 | P1 |
| 2.6 | WeaknessLog 对接 | 将 Socrates 产出的 WeaknessLog 自动流入 Cartographer pipeline | P0 |
| 2.7 | 知识库 CLI 命令 | `lumina kb search`、`lumina kb list`、`lumina kb stats` | P2 |

### 知识文件模板

```markdown
---
title: "{{ 主题名称 }}"
tags: [tag1, tag2, tag3]
source: socrates | news | manual
created: 2026-06-23
updated: 2026-06-25
heat_score: 3
related: [other_topic_1.md, other_topic_2.md]
---

## 核心概念

（自动或手动填入的知识要点）

## 关键细节

（底层原理、实现细节）

## 盲区记录

- [ ] 2026-06-23: 对 X 的边界条件理解不足（来源：Socrates #12）

## 关联知识

- [[other_topic_1]] - 与 Y 的对比
- [[other_topic_2]] - Z 的前置依赖

## 更新日志

| 日期 | 来源 | 变更摘要 |
|------|------|----------|
| 2026-06-23 | Socrates | 初始创建，含 3 个盲区 |
| 2026-06-25 | News | 补充最新研究进展 |
```

### 交付物

- [x] 自测结束后，WeaknessLog 自动归档到知识库对应主题文件
- [x] 知识文件具有可读的 Markdown 格式，含元数据和更新日志
- [x] `lumina kb search "关键词"` 能返回语义相关的知识片段
- [x] 重复知识自动检测并提示合并

---

## Phase 3：选题器增强 + 间隔重复（第 5 周）

> **目标**：让选题不再随机——根据弱项记录和遗忘曲线，智能决定"今天该测什么"。

### 选题策略架构

```mermaid
flowchart LR
    subgraph 数据源
        WL["WeaknessLog<br/>弱项记录"]
        DB["DailyBrief<br/>最新资讯"]
        KB["知识库<br/>向量索引"]
    end

    subgraph 选题引擎
        FC["遗忘曲线计算器<br/>Ebbinghaus Model"]
        WP["弱项优先策略"]
        NP["新知检验策略"]
        MX["混合排序器"]
    end

    WL --> FC
    FC --> WP
    DB --> NP
    WP --> MX
    NP --> MX
    KB --> MX
    MX --> OUT["推荐主题列表<br/>含优先级和理由"]
```

### 任务清单

| # | 任务 | 说明 | 优先级 |
|---|------|------|--------|
| 3.1 | 遗忘曲线计算器 | 基于 Ebbinghaus 模型，根据上次测试时间和得分计算复习紧迫度 | P0 |
| 3.2 | 弱项优先选题 | 读取 WeaknessLog，按紧迫度排序，优先选择即将遗忘的弱项 | P0 |
| 3.3 | 新知检验选题 | 读取最新 DailyBrief，提取可测试的知识点 | P1 |
| 3.4 | 向量索引联动 | 选题时检索相关知识片段，为 Socrates Agent 提供上下文 | P1 |
| 3.5 | 混合排序策略 | 弱项复习 : 新知检验 = 7:3 的默认配比，可通过配置调整 | P2 |

### 间隔重复时间表

| 复习轮次 | 间隔时间 | 触发条件 |
|----------|----------|----------|
| 第 1 次 | 1 天后 | 首次测试得分 < 0.6 |
| 第 2 次 | 3 天后 | 第 1 次复习得分 < 0.8 |
| 第 3 次 | 7 天后 | 自动触发 |
| 第 4 次 | 14 天后 | 自动触发 |
| 第 5 次 | 30 天后 | 自动触发，通过后标记"已掌握" |

### 交付物

- [x] 运行 `uv run lumina socrates start` 时自动推荐测试主题，附带推荐理由
- [x] 弱项按遗忘曲线排序，紧迫的排在前面
- [x] 最新 DailyBrief 中的新知出现在候选列表中

---

## Phase 4：News 前沿资讯（第 6-7 周）

> **目标**：自动采集前沿资讯，经辩论式精读后生成带批判性视角的每日知识简报。

### 辩论式精读架构

```mermaid
sequenceDiagram
    participant Scheduler as 定时调度器
    participant Fetcher as 资讯采集器
    participant Filter as 兴趣过滤器
    participant Evangelist as 布道者 Agent
    participant Skeptic as 怀疑者 Agent
    participant Generator as 简报生成器
    participant KB as 知识库

    Scheduler->>Fetcher: 触发采集
    Fetcher->>Fetcher: arXiv API + GitHub Trending
    Fetcher->>Filter: 原始资讯列表
    Filter->>Filter: YAML 兴趣配置 + LLM 语义匹配
    Filter->>Evangelist: 精选资讯（Top N）
    Evangelist->>Evangelist: 提炼创新点与价值
    Evangelist->>Skeptic: 传递观点
    Skeptic->>Skeptic: 质疑局限性与可行性
    Skeptic->>Generator: 辩论结果
    Generator->>KB: 查询关联知识
    KB-->>Generator: 相关知识片段
    Generator->>Generator: 生成 DailyBrief
```

### 任务清单

| # | 任务 | 说明 | 优先级 |
|---|------|------|--------|
| 4.1 | arXiv API 接入 | 按分类（cs.AI、cs.LG 等）拉取最新论文，提取标题/摘要/链接 | P0 |
| 4.2 | GitHub Trending 采集 | 抓取每日 Trending 仓库，提取关键信息 | P1 |
| 4.3 | 兴趣过滤器 | 基于 `interest_profile.yaml` 配置 + LLM 语义匹配，筛选相关资讯 | P0 |
| 4.4 | Evangelist Agent | "布道者"角色——提炼资讯的创新点、潜在价值、应用场景 | P0 |
| 4.5 | Skeptic Agent | "怀疑者"角色——质疑局限性、可复现性、真实影响力 | P0 |
| 4.6 | DailyBrief 生成器 | 汇总辩论观点，关联知识库已有知识，生成结构化简报 | P0 |
| 4.7 | 定时任务集成 | APScheduler 实现每日定时采集（默认每天早 8 点） | P1 |
| 4.8 | 采集容错与限流 | arXiv API 限流处理、网络异常重试、采集结果缓存 | P2 |

### 兴趣画像配置示例

```yaml
# configs/interest_profile.yaml
domains:
  - name: "大语言模型"
    keywords: ["LLM", "Large Language Model", "GPT", "Gemini", "RAG"]
    arxiv_categories: ["cs.CL", "cs.AI"]
    priority: high

  - name: "知识图谱"
    keywords: ["Knowledge Graph", "Graph Neural Network", "Ontology"]
    arxiv_categories: ["cs.AI", "cs.DB"]
    priority: medium

  - name: "MLOps"
    keywords: ["MLOps", "Model Serving", "Feature Store"]
    github_topics: ["mlops", "ml-engineering"]
    priority: medium

filters:
  max_daily_items: 20
  min_relevance_score: 0.7
  language: ["en", "zh"]
```

### 交付物

- [x] 运行 `uv run lumina news fetch` 后自动采集并生成 DailyBrief
- [x] DailyBrief 包含辩论双方观点（创新价值 vs 局限质疑）
- [x] 简报中标注与知识库已有知识的关联
- [x] 定时任务可在后台持续运行

---

## Phase 5：闭环打通 + 体验优化（第 8 周）

> **目标**：将三大模块的数据流完整打通，实现"采集 → 内化 → 体系化"的自动闭环。

### 闭环数据流

```mermaid
flowchart TD
    subgraph News["Lumina-News"]
        N1["资讯采集"] --> N2["辩论精读"] --> N3["DailyBrief"]
    end

    subgraph Socrates["Lumina-Socrates"]
        S1["智能选题"] --> S2["苏格拉底追问"] --> S3["Observer 评估"]
        S3 --> S4["评估报告"]
        S3 --> S5["WeaknessLog"]
    end

    subgraph Cartographer["Lumina-Cartographer"]
        C1["Deduper 去重"] --> C2["Merger 合并"]
        C2 --> C3["Tagger 标签"]
        C3 --> C4["知识库"]
        C4 --> C5["ChromaDB 索引"]
    end

    N3 -- "① 新知沉淀" --> C1
    S5 -- "② 盲区归档" --> C1
    C4 -- "③ 标准答案源" --> S2
    C5 -- "④ 选题上下文" --> S1
    C4 -- "⑤ 关联锚点" --> N3
    N3 -- "⑥ 新知检验" --> S1

    User["用户"] -- "面试随手记" --> C1
    User -- "手动触发自测" --> S1
    User -- "查看简报" --> N3

    style News fill:#e3f2fd,stroke:#1565c0
    style Socrates fill:#fce4ec,stroke:#c62828
    style Cartographer fill:#e8f5e9,stroke:#2e7d32
```

### 任务清单

| # | 任务 | 说明 | 优先级 |
|---|------|------|--------|
| 5.1 | DailyBrief → Cartographer | 每日简报自动流入知识整理管线，沉淀为知识文件 | P0 |
| 5.2 | 知识库 → Socrates Observer | Observer 评估时参考知识库作为标准答案源 | P0 |
| 5.3 | 知识库 → DailyBrief 关联 | 生成简报时标注与已有知识的关联度和增量信息 | P1 |
| 5.4 | 用户随手记入口 | `lumina note add "..."` 快速记录面试/学习笔记，自动进入 pipeline | P1 |
| 5.5 | 配置文件完善 | 所有可配参数统一收口到 `settings.yaml`，支持环境变量覆盖 | P1 |
| 5.6 | CLI 体验优化 | Rich 美化输出、进度条、交互式菜单、帮助文档 | P2 |
| 5.7 | 端到端测试 | 从资讯采集到知识归档的完整流程自动化测试 | P2 |

### 交付物

- [x] 三大模块在无人工干预下闭环运行
- [x] 用户随手记能自动融入知识体系
- [x] 所有配置项文档化且可通过单一文件管理
- [x] CLI 体验流畅，输出美观

---

## Phase 6：UI 与体验升级（远期）

> **目标**：提供可视化界面，提升日常使用体验。

### 规划概览

```mermaid
mindmap
  root((Phase 6))
    Streamlit Web UI
      自测对话界面
      DailyBrief 阅读界面
      知识库浏览与搜索
    知识图谱可视化
      主题关联网络
      知识覆盖热力图
      盲区分布图
    学习进度仪表盘
      每日/每周学习统计
      知识掌握度趋势
      弱项消除进度
    多 LLM 模型对比
      Gemini vs OpenAI 评估质量对比
      成本/速度/质量权衡
      A/B 测试框架
```

### 任务清单

| # | 任务 | 说明 | 优先级 |
|---|------|------|--------|
| 6.1 | Streamlit Web UI | 替代 CLI 的 Web 界面，含自测对话、简报阅读、知识浏览 | P1 |
| 6.2 | 知识图谱可视化 | 基于 `pyvis` 或 `D3.js` 展示主题间关联 | P2 |
| 6.3 | 学习进度仪表盘 | 统计面板：测试次数、掌握度变化、弱项消除率 | P2 |
| 6.4 | 多 LLM 模型对比 | 支持对同一次自测使用不同 LLM 进行对比评估 | P3 |

### 交付物

- [ ] 可通过浏览器访问的完整学习系统
- [ ] 知识关联可视化，一目了然
- [ ] 学习数据可量化追踪

---

## 验收标准汇总

| Phase | 验收标准 | 验证方式 |
|-------|----------|----------|
| **Phase 0** | `uv run python -m lumina --version` 正常输出版本号 | 命令行执行 |
| | LLM Provider 能成功调用 Gemini 和 OpenAI 各返回一次响应 | 集成测试 |
| | `settings.yaml` 和 `interest_profile.yaml` 可被正确加载 | 单元测试 |
| **Phase 1** | 在终端完成一次包含 ≥3 轮追问的完整自测 | 手动测试 |
| | 追问覆盖三层（表层→原理→边界） | 输出审查 |
| | 自动生成 Markdown 评估报告，包含得分和盲区列表 | 文件检查 |
| | WeaknessLog 文件包含本次测试的所有弱项记录 | 文件检查 |
| **Phase 2** | 自测结束后 WeaknessLog 自动出现在知识库对应文件中 | 端到端测试 |
| | 对同一主题连续录入两条相似知识，Deduper 能检测并提示 | 手动测试 |
| | `lumina kb search` 能在 < 2 秒内返回语义相关结果 | 性能测试 |
| | 知识文件包含完整的元数据（标签、来源、热度） | 文件检查 |
| **Phase 3** | 选题器推荐列表中，上次得分最低的主题排名最前 | 逻辑验证 |
| | 超过遗忘间隔的弱项自动出现在推荐列表中 | 时间模拟测试 |
| | 推荐列表中包含最新 DailyBrief 的可测试知识点 | 端到端测试 |
| **Phase 4** | `lumina news fetch` 成功从 arXiv 拉取 ≥5 篇相关论文 | 命令行执行 |
| | DailyBrief 包含 Evangelist 和 Skeptic 双方观点 | 输出审查 |
| | 兴趣过滤器过滤掉 ≥50% 的不相关资讯 | 统计验证 |
| | 定时任务在指定时间自动执行并生成简报 | 计划任务验证 |
| **Phase 5** | DailyBrief 生成后 24 小时内自动出现在知识库中 | 端到端测试 |
| | Socrates Observer 在评估时引用知识库内容作为参考答案 | 输出审查 |
| | 从 `lumina note add` 到知识文件更新的完整流程 < 30 秒 | 性能测试 |
| | 无需手动干预即可完成 News → Socrates → Cartographer 全流程 | 端到端测试 |
| **Phase 6** | Streamlit UI 能在浏览器中完成完整自测流程 | 手动测试 |
| | 知识图谱正确展示 ≥10 个主题的关联关系 | 视觉审查 |

---

## 风险与依赖

### 风险矩阵

| 风险项 | 影响程度 | 发生概率 | 缓解措施 |
|--------|----------|----------|----------|
| **LLM API 成本失控** | 🔴 高 | 🟡 中 | 设定每日调用额度上限；使用 `gpt-4o-mini` / `gemini-flash` 处理低优先级任务；缓存重复查询 |
| **arXiv API 限流** | 🟡 中 | 🟡 中 | 遵守 3 秒/请求限制；本地缓存已拉取数据；失败后指数退避重试 |
| **向量索引性能下降** | 🟡 中 | 🟢 低 | 知识库超过 10,000 条时考虑分片索引；定期清理低热度知识；监控查询延迟 |
| **LangGraph 版本兼容** | 🟡 中 | 🟡 中 | 锁定 LangGraph 版本；编写适配层隔离 API 变更；关注 release notes |
| **GitHub Trending 采集不稳定** | 🟢 低 | 🟡 中 | 作为可选数据源，采集失败不阻塞主流程；支持降级为纯 arXiv 模式 |
| **多 LLM Provider 兼容性** | 🟡 中 | 🟢 低 | 统一 LLMProvider 抽象层；对输出格式做归一化处理 |

### 外部依赖

| 依赖项 | 版本要求 | 用途 |
|--------|----------|------|
| Python | ≥ 3.11 | 运行时 |
| LangGraph | ≥ 0.2.x | Agent 编排 |
| ChromaDB | ≥ 0.5.x | 向量存储 |
| LangChain | ≥ 0.3.x | LLM 调用链 |
| APScheduler | ≥ 3.10.x | 定时任务 |
| Rich | ≥ 13.x | CLI 美化 |
| Streamlit | ≥ 1.35.x | Web UI（Phase 6） |
| uv | ≥ 0.4.x | 包管理 |

### 成本预估

| 场景 | 预估 Token 消耗/天 | 月度成本（Gemini Flash） |
|------|---------------------|--------------------------|
| 每日资讯采集（20 篇） | ~50,000 tokens | ~$1.5 |
| 每日自测（1 轮 5 问） | ~30,000 tokens | ~$0.9 |
| 知识整理（去重+合并） | ~20,000 tokens | ~$0.6 |
| **合计** | **~100,000 tokens** | **~$3.0** |

> [!TIP]
> 建议开发阶段使用 `gemini-2.0-flash` 控制成本，待核心流程稳定后再切换至更强模型进行质量评估。

---

## 里程碑总结

```mermaid
timeline
    title Lumina-Scholar 里程碑
    第 1 周 : Phase 0 完成
             : 项目骨架就绪
             : LLM 调用通畅
    第 3 周 : Phase 1 完成
             : 苏格拉底自测可用
             : 终端完整体验
    第 5 周 : Phase 2 + 3 完成
             : 知识库自动化
             : 智能选题上线
    第 7 周 : Phase 4 完成
             : 每日简报生成
             : 辩证精读就绪
    第 8 周 : Phase 5 完成
             : 三模块闭环
             : 生产可用
    远期    : Phase 6 推进
             : Web UI
             : 可视化仪表盘
```

---

> **最后更新**：2026-05-25
