# 🌟 Lumina-Scholar

> **你的 AI 终身学习伴侣 —— 不给答案，只给方向。**

Lumina-Scholar 是一个面向 AI / LLM / Agent 领域从业者的**个人终身学习系统**。它通过「前沿资讯输入 → 苏格拉底式自测 → 碎片知识增量系统化」三大闭环，帮助你构建系统化、有深度的技术知识体系。

> [!NOTE]
> 这不是一个面试刷题工具。它的核心目的是帮助你**真的学会**，而不是**背答案**。

---

## 📖 项目概览

Lumina-Scholar 由三大核心模块组成，它们协同工作，形成完整的「输入 → 检验 → 沉淀」知识闭环：

```mermaid
graph TB
    subgraph Input ["📡 信息输入层"]
        A1[arXiv 论文]
        A2[GitHub Trending]
        A3[RSS 订阅源]
    end

    subgraph News ["🗞️ Lumina-News · 前沿资讯"]
        B1["兴趣过滤器 (YAML 配置)"]
        B2["辩论式精读"]
        B3["每日知识简报 (DailyBrief)"]
        B2 --> |布道师 vs 怀疑派| B3
    end

    subgraph Socrates ["🏛️ Lumina-Socrates · 苏格拉底自测"]
        C1["三层选题策略"]
        C2["苏格拉底导师 Agent"]
        C3["静默观察者 Agent"]
        C4["评估报告生成器"]
        C1 --> C2
        C2 --> C3
        C3 --> C4
    end

    subgraph Carto ["🗺️ Lumina-Cartographer · 知识制图"]
        D1["去重与关联发现器"]
        D2["增量合并器"]
        D3["标签与热度标注器"]
        D1 --> D2 --> D3
    end

    subgraph KB ["💾 知识库"]
        E1["本地 Markdown 文件"]
        E2["ChromaDB 向量索引"]
    end

    A1 & A2 & A3 --> B1 --> B2
    B3 --> |新知检验| C1
    C4 --> |WeaknessLog| D1
    B3 --> |DailyBrief| D1
    D3 --> KB
    KB --> |已有知识关联| B3
    KB --> |弱项优先| C1
```

---

## ✨ 核心特性

| 特性 | 说明 |
|------|------|
| 🗞️ **辩论式资讯精读** | 两个 Agent 以布道师 vs 怀疑派的视角辩论，产出带批判性思考的知识简报 |
| 🏛️ **苏格拉底追问** | 永不给标准答案，通过「概念定义 → 对比辨析 → 工程边界」三层递进引导思考 |
| 🔍 **盲区自动发现** | 静默观察者 Agent 在后台比对你的回答，悄悄记录你的知识盲区 |
| 🗺️ **知识增量沉淀** | 语义级去重 + 智能关联，新知识自动插入已有体系的正确位置 |
| 🔄 **间隔重复选题** | 弱项优先 → 新知检验 → 随机覆盖，科学的三层选题策略 |
| 🏠 **完全本地运行** | 所有数据留在本地，兼容 Obsidian，你的知识只属于你 |

---

## 🧩 三大核心模块

### 🗞️ Lumina-News · 前沿资讯模块

> 让前沿信息主动找到你，而不是你去找它。

```mermaid
flowchart LR
    Sources["数据源\narXiv / GitHub / RSS"] --> Filter["兴趣过滤器\n(YAML 可配置)"]
    Filter --> Debate["辩论式精读"]
    
    subgraph Debate["🎭 辩论式精读"]
        Advocate["布道师 Agent\n看到潜力与价值"]
        Skeptic["怀疑派 Agent\n追问局限与风险"]
    end

    Debate --> Brief["📋 每日知识简报\n(DailyBrief)"]
    KB2["已有知识库"] -.-> |自动关联| Brief
```

- **定时/手动触发**：从 arXiv、GitHub Trending、RSS 等源采集前沿信息
- **兴趣过滤器**：用户通过 YAML 配置自己的关注领域，完成第一轮筛选
- **辩论式精读**：布道师 Agent 与怀疑派 Agent 从正反两面深度解读，避免单一视角
- **知识关联**：每日简报自动关联用户已有知识库中的相关条目，构建上下文

---

### 🏛️ Lumina-Socrates · 苏格拉底自测模块

> 不给答案，只给方向 —— 像苏格拉底一样，用提问激发思考。

```mermaid
flowchart TB
    Selector["🎯 选题器"] --> Socrates["🏛️ 苏格拉底导师 Agent"]
    Socrates --> |追问式对话| User["👤 用户"]
    User --> |回答| Socrates

    Observer["👁️ 静默观察者 Agent"] -.-> |后台比对| Socrates
    Observer --> |记录盲区| WL["📝 WeaknessLog"]
    Observer --> Report["📊 评估报告"]

    subgraph 选题策略
        S1["1️⃣ 弱项优先\n(间隔重复)"]
        S2["2️⃣ 新知检验"]
        S3["3️⃣ 随机覆盖"]
    end
    选题策略 --> Selector
```

**核心设计：职责分离**

| 角色 | 持有标准答案？ | 职责 |
|------|:-:|------|
| 🏛️ 苏格拉底导师 | ❌ | 三层递进追问：概念定义 → 对比辨析 → 工程边界 |
| 👁️ 静默观察者 | ✅ | 后台比对用户回答，记录盲区到 WeaknessLog |
| 📊 评估报告生成器 | — | 输出结构化的掌握度评估 |

- **选题器**：三层选题策略 —— 弱项优先（间隔重复）→ 新知检验 → 随机覆盖
- **苏格拉底导师**：永不直接给答案，通过递进式追问引导用户自行推导
- **静默观察者**：不参与对话，只在后台默默比对，确保不干扰用户思考

---

### 🗺️ Lumina-Cartographer · 知识制图模块

> 碎片知识不会凭空变成体系 —— 你需要一个制图师。

```mermaid
flowchart LR
    Input1["WeaknessLog"] --> Dedup
    Input2["DailyBrief"] --> Dedup
    Input3["手动输入"] --> Dedup
    
    Dedup["🔍 去重与关联发现器\n(语义匹配)"] --> Merge["📎 增量合并器\n(只增不改)"]
    Merge --> Tag["🏷️ 标签与热度标注器"]
    Tag --> KB3["💾 知识库\nMarkdown + 向量索引"]
```

**关联发现的四种判定：**

| 判定结果 | 处理方式 |
|---------|---------|
| 🔴 完全重复 | 跳过，不写入 |
| 🟡 部分重叠 | 合并到已有条目，补充增量信息 |
| 🟢 全新知识 | 创建新条目，插入合适位置 |
| 🔵 跨主题关联 | 建立双向链接，丰富知识图谱 |

- **增量合并器**：默认只增不改，新知识插入已有文件的正确位置
- **标签与热度标注**：自动打标签 + 追踪被考频次，越常考的知识点热度越高

---

## 🛠️ 技术栈

| 类别 | 选型 |
|------|------|
| **语言** | Python |
| **Agent 编排** | LangGraph |
| **LLM** | Gemini 2.5 Flash / GPT-4o-mini |
| **知识库** | 本地 Markdown 文件 + 向量索引（兼容 Obsidian） |
| **向量数据库** | ChromaDB |
| **定时任务** | APScheduler |
| **用户交互** | CLI（MVP）→ Streamlit（进阶） |

---

## 🚀 快速开始

> [!IMPORTANT]
> 🚧 **TODO** — 项目处于早期开发阶段，快速开始指南将在 MVP 完成后补充。

```bash
# 1. 克隆项目
git clone https://github.com/your-username/lumina-scholar.git
cd lumina-scholar

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置 LLM API Key
cp .env.example .env
# 编辑 .env 文件，填入你的 API Key

# 4. 启动
python -m lumina_scholar
```

---

## 📁 项目结构

> [!NOTE]
> 以下为预期的目录结构，将随开发逐步完善。

```
lumina-scholar/
├── 📄 README.md
├── 📄 pyproject.toml
├── 📄 .env.example
│
├── 📂 lumina_scholar/              # 主包
│   ├── __init__.py
│   ├── main.py                     # 入口
│   ├── config.py                   # 全局配置
│   │
│   ├── 📂 news/                    # Lumina-News 模块
│   │   ├── sources/                # 数据源适配器 (arXiv, GitHub, RSS)
│   │   ├── filters/                # 兴趣过滤器
│   │   ├── debate/                 # 辩论式精读 Agent
│   │   └── briefing.py             # 每日简报生成
│   │
│   ├── 📂 socrates/                # Lumina-Socrates 模块
│   │   ├── selector.py             # 选题器
│   │   ├── tutor.py                # 苏格拉底导师 Agent
│   │   ├── observer.py             # 静默观察者 Agent
│   │   └── evaluator.py            # 评估报告生成器
│   │
│   ├── 📂 cartographer/            # Lumina-Cartographer 模块
│   │   ├── dedup.py                # 去重与关联发现器
│   │   ├── merger.py               # 增量合并器
│   │   └── tagger.py               # 标签与热度标注器
│   │
│   ├── 📂 knowledge/               # 知识库管理
│   │   ├── store.py                # Markdown 文件管理
│   │   └── vector.py               # ChromaDB 向量索引
│   │
│   └── 📂 cli/                     # CLI 交互层
│       └── app.py
│
├── 📂 configs/                     # 用户配置
│   ├── interests.yaml              # 兴趣过滤器配置
│   └── sources.yaml                # 数据源配置
│
├── 📂 knowledge_base/              # 知识库存储 (兼容 Obsidian)
│   └── ...
│
└── 📂 tests/                       # 测试
    ├── test_news/
    ├── test_socrates/
    └── test_cartographer/
```

---

## 💡 设计哲学

### 1. 不给答案，只给方向

苏格拉底导师 Agent **不持有标准答案**，它只会用递进式追问引导你推理。答案的比对由静默观察者在后台完成 —— 你在思考过程中感受到的只有"被引导"，而不是"被纠正"。

### 2. 增量沉淀，而非重复记录

知识库不做全量覆写。每一次新知识的写入都经过语义级去重和关联发现，确保知识体系**只增长、不膨胀**。同一个概念不会散落在十个文件里。

### 3. 被动推送 + 主动探索，双轨并行

- **被动推送**：Lumina-News 定时为你推送筛选后的前沿资讯
- **主动探索**：Lumina-Socrates 随时可用，想学就学

两条轨道互相喂料 —— 推送的新资讯可以变成自测题，自测暴露的盲区可以触发更精准的推送。

---

## 🗺️ 开发路线图

```mermaid
gantt
    title Lumina-Scholar 开发路线图
    dateFormat  YYYY-MM
    axisFormat  %Y-%m

    section MVP
    知识库基础设施 (Markdown + ChromaDB)     :done, kb, 2026-05, 2026-06
    Socrates 核心对话循环                      :active, soc, 2026-06, 2026-07
    CLI 交互界面                              :cli, 2026-06, 2026-07
    WeaknessLog 记录与选题器                   :sel, 2026-07, 2026-08

    section v0.2
    News 数据源接入 (arXiv + RSS)             :news1, 2026-08, 2026-09
    辩论式精读 Agent                          :debate, 2026-09, 2026-10
    Cartographer 增量合并                     :carto, 2026-09, 2026-10

    section v0.3
    Streamlit UI                             :ui, 2026-10, 2026-11
    三模块闭环打通                            :loop, 2026-11, 2026-12
    Obsidian 深度兼容                         :obs, 2026-11, 2026-12
```

---

## 🚫 Anti-features（我们故意不做的事）

| 不做什么 | 原因 |
|---------|------|
| ❌ 真实面试的实时辅助 | 伦理问题 |
| ❌ 完整面试流程模拟 | 已有成熟方案，不重复造轮子 |
| ❌ 多用户 / SaaS | 这是个人工具，简单即正义 |
| ❌ MVP 阶段追求 UI 精美 | 先把核心闭环跑通 |

---

## 🤝 贡献指南

欢迎对 Lumina-Scholar 感兴趣的朋友参与贡献！

1. **Fork** 本仓库
2. 创建你的特性分支：`git checkout -b feature/your-feature`
3. 提交你的改动：`git commit -m 'feat: add some feature'`
4. 推送到远程分支：`git push origin feature/your-feature`
5. 创建一个 **Pull Request**

> [!TIP]
> 提交信息请遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范。

---

## 📄 License

本项目基于 [MIT License](LICENSE) 开源。

---

<p align="center">
  <em>「学而不思则罔，思而不学则殆。」—— 孔子</em>
  <br/>
  <sub>Lumina-Scholar · 以提问驱动学习，以沉淀构建体系。</sub>
</p>
