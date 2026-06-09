<p align="center">
  <h1>🧭 DBPilot-CLI</h1>
  <p><strong>Lightweight Terminal AI Database Intelligent Assistant</strong></p>
  <p>轻量级终端AI数据库智能助手</p>
</p>

<p align="center">
  <a href="#-简体中文">简体中文</a> ·
  <a href="#-繁體中文">繁體中文</a> ·
  <a href="#-english">English</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/Dependencies-Zero-success.svg" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg" alt="Cross Platform">
</p>

---

# 🇨🇳 简体中文

## 🎉 项目介绍

**DBPilot-CLI** 是一款轻量级终端AI数据库智能助手，旨在让开发者通过**自然语言**直接与数据库交互，无需记忆复杂的SQL语法。

### 💡 解决的痛点
- 🧠 **SQL记忆负担**：不记得精确的SQL语法？用自然语言描述你的需求即可
- 🔍 **数据库探索困难**：新接手项目时，快速了解数据库结构和数据分布
- 📊 **数据分析门槛**：想快速查看数据趋势，却不想写复杂的聚合查询
- 🔌 **多数据库切换**：在SQLite、PostgreSQL、MySQL之间频繁切换，工具链不统一

### ✨ 灵感来源
受GitHub Trending上AI+数据库工具（如pg_durable、AI SQL生成器）的启发，结合终端开发者的实际需求，独立自研了这款零依赖、开箱即用的数据库智能助手。

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🗣️ **自然语言转SQL** | 用中文或英文描述需求，AI自动生成精准SQL查询 |
| 🗄️ **多数据库支持** | 内置SQLite，可选支持PostgreSQL和MySQL |
| 🤖 **多LLM后端** | 支持OpenAI、Anthropic Claude、Ollama本地模型 |
| 📊 **智能结果分析** | AI自动分析查询结果，提取数据洞察 |
| 📋 **多格式导出** | 查询结果一键导出为CSV、JSON、Markdown |
| 📝 **查询历史** | 自动记录查询历史，支持搜索和统计 |
| 💾 **连接配置持久化** | 保存数据库连接配置，下次直接使用 |
| 🎨 **彩色终端UI** | 美观的表格展示，支持ANSI彩色输出 |
| 🧪 **内置演示数据库** | 一键加载电商示例数据，快速上手体验 |
| 📦 **零核心依赖** | 纯Python标准库实现，无需安装额外包 |

## 🚀 快速开始

### 环境要求
- **Python 3.8+**（仅此一个要求）
- AI功能需要配置LLM API Key或本地Ollama（可选）

### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/DBPilot-CLI.git
cd DBPilot-CLI

# 无需安装任何依赖，直接运行
python dbpilot.py
```

### 快速体验

```bash
# 启动并加载演示数据库
python dbpilot.py demo

# 或进入交互模式后输入
dbpilot> demo
```

### 基本使用

```bash
# 查看所有表
dbpilot> tables

# 查看表结构
dbpilot> schema products

# 自然语言查询
dbpilot> ask 显示价格最高的5个产品

# 直接执行SQL
dbpilot> SELECT category, COUNT(*) as cnt FROM products GROUP BY category

# 导出结果
dbpilot> export csv ./output.csv
```

## 📖 详细使用指南

### 🔌 连接数据库

```bash
# SQLite（内置，零配置）
dbpilot> connect mydb sqlite path=./data.db

# PostgreSQL（需安装 psycopg2-binary）
dbpilot> connect mypg postgresql host=localhost port=5432 database=mydb user=postgres password=xxx

# MySQL（需安装 mysql-connector-python）
dbpilot> connect mymysql mysql host=localhost port=3306 database=mydb user=root password=xxx
```

### 🗣️ AI自然语言查询

```bash
# 配置AI提供商
dbpilot> provider openai          # 或 anthropic / ollama
dbpilot> model gpt-4o-mini        # 设置模型

# 自然语言查询示例
dbpilot> ask 查找北京的所有客户
dbpilot> ask 统计每个产品类别的平均价格和总库存
dbpilot> ask 找出消费金额最高的前10位客户
dbpilot> ask 最近7天有多少订单被取消
```

### 📊 结果导出

```bash
# 导出为CSV
dbpilot> export csv ./result.csv

# 导出为JSON
dbpilot> export json ./result.json

# 导出为Markdown表格
dbpilot> export md ./result.md
```

### 💾 连接配置管理

```bash
# 保存当前连接
dbpilot> save mydb_profile

# 查看已保存的配置
dbpilot> profiles

# 查看查询历史
dbpilot> history
```

## 💡 设计思路与迭代规划

### 设计理念
- **零依赖哲学**：核心功能仅使用Python标准库，降低使用门槛
- **渐进式AI**：AI功能是增强而非必需，没有API Key也能用全部SQL功能
- **终端原生**：专为终端工作流设计，不依赖GUI框架

### 技术选型
- **Python标准库**：sqlite3、urllib、json、csv — 零安装成本
- **ANSI转义码**：彩色终端输出，无需Rich等第三方库
- **urllib**：LLM API调用，无需requests库

### 后续迭代计划
- [ ] 📊 查询结果可视化（ASCII图表）
- [ ] 🔔 数据变更实时监控
- [ ] 📝 SQL查询自动补全
- [ ] 🔄 数据库迁移工具
- [ ] 🌐 Web界面模式

## 📦 打包与部署

### 作为Python包安装

```bash
cd DBPilot-CLI
pip install .

# 使用
dbpilot
```

### 可选依赖

```bash
# PostgreSQL支持
pip install psycopg2-binary

# MySQL支持
pip install mysql-connector-python

# 全部安装
pip install ".[all]"
```

### 环境变量配置

```bash
# OpenAI
export OPENAI_API_KEY="sk-xxx"
export DBPILOT_MODEL="gpt-4o-mini"

# Anthropic
export ANTHROPIC_API_KEY="sk-ant-xxx"
export DBPILOT_PROVIDER="anthropic"

# Ollama（本地）
export DBPILOT_PROVIDER="ollama"
export DBPILOT_MODEL="qwen2.5-coder:7b"
```

## 🤝 贡献指南

欢迎贡献代码！请遵循以下步骤：

1. 🍴 Fork 本仓库
2. 🌿 创建特性分支：`git checkout -b feature/amazing-feature`
3. ✅ 确保所有测试通过：`python -m pytest tests/`
4. 📝 提交变更：`git commit -m 'feat: add amazing feature'`
5. 🚀 推送分支：`git push origin feature/amazing-feature`
6. 📮 提交Pull Request

### 提交规范
- `feat:` 新增功能
- `fix:` 修复问题
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建/工具链

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

---

# 🇹🇼 繁體中文

## 🎉 專案介紹

**DBPilot-CLI** 是一款輕量級終端AI資料庫智慧助手，旨在讓開發者透過**自然語言**直接與資料庫互動，無需記憶複雜的SQL語法。

### 💡 解決的痛點
- 🧠 **SQL記憶負擔**：不記得精確的SQL語法？用自然語言描述你的需求即可
- 🔍 **資料庫探索困難**：新接手專案時，快速了解資料庫結構和資料分佈
- 📊 **資料分析門檻**：想快速查看資料趨勢，卻不想寫複雜的聚合查詢
- 🔌 **多資料庫切換**：在SQLite、PostgreSQL、MySQL之間頻繁切換，工具鏈不統一

### ✨ 靈感來源
受GitHub Trending上AI+資料庫工具的啟發，結合終端開發者的實際需求，獨立自研了這款零依賴、開箱即用的資料庫智慧助手。

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🗣️ **自然語言轉SQL** | 用中文或英文描述需求，AI自動生成精準SQL查詢 |
| 🗄️ **多資料庫支援** | 內建SQLite，可選支援PostgreSQL和MySQL |
| 🤖 **多LLM後端** | 支援OpenAI、Anthropic Claude、Ollama本地模型 |
| 📊 **智慧結果分析** | AI自動分析查詢結果，提取資料洞察 |
| 📋 **多格式匯出** | 查詢結果一鍵匯出為CSV、JSON、Markdown |
| 📝 **查詢歷史** | 自動記錄查詢歷史，支援搜尋和統計 |
| 💾 **連線配置持久化** | 儲存資料庫連線配置，下次直接使用 |
| 🎨 **彩色終端UI** | 美觀的表格展示，支援ANSI彩色輸出 |
| 🧪 **內建演示資料庫** | 一鍵載入電商範例資料，快速上手體驗 |
| 📦 **零核心依賴** | 純Python標準庫實現，無需安裝額外套件 |

## 🚀 快速開始

### 環境要求
- **Python 3.8+**（僅此一個要求）
- AI功能需要配置LLM API Key或本地Ollama（可選）

### 安裝

```bash
# 克隆倉庫
git clone https://github.com/gitstq/DBPilot-CLI.git
cd DBPilot-CLI

# 無需安裝任何依賴，直接執行
python dbpilot.py
```

### 快速體驗

```bash
# 啟動並載入演示資料庫
python dbpilot.py demo

# 或進入互動模式後輸入
dbpilot> demo
```

### 基本使用

```bash
# 查看所有表
dbpilot> tables

# 查看表結構
dbpilot> schema products

# 自然語言查詢
dbpilot> ask 顯示價格最高的5個產品

# 直接執行SQL
dbpilot> SELECT category, COUNT(*) as cnt FROM products GROUP BY category

# 匯出結果
dbpilot> export csv ./output.csv
```

## 📖 詳細使用指南

### 🔌 連接資料庫

```bash
# SQLite（內建，零配置）
dbpilot> connect mydb sqlite path=./data.db

# PostgreSQL（需安裝 psycopg2-binary）
dbpilot> connect mypg postgresql host=localhost port=5432 database=mydb user=postgres password=xxx

# MySQL（需安裝 mysql-connector-python）
dbpilot> connect mymysql mysql host=localhost port=3306 database=mydb user=root password=xxx
```

### 🗣️ AI自然語言查詢

```bash
# 配置AI提供商
dbpilot> provider openai          # 或 anthropic / ollama
dbpilot> model gpt-4o-mini        # 設定模型

# 自然語言查詢範例
dbpilot> ask 查找北京的所有客戶
dbpilot> ask 統計每個產品類別的平均價格和總庫存
dbpilot> ask 找出消費金額最高的前10位客戶
```

### 📊 結果匯出

```bash
# 匯出為CSV
dbpilot> export csv ./result.csv

# 匯出為JSON
dbpilot> export json ./result.json

# 匯出為Markdown表格
dbpilot> export md ./result.md
```

## 💡 設計思路與迭代規劃

### 設計理念
- **零依賴哲學**：核心功能僅使用Python標準庫，降低使用門檻
- **漸進式AI**：AI功能是增強而非必需，沒有API Key也能用全部SQL功能
- **終端原生**：專為終端工作流設計，不依賴GUI框架

### 後續迭代計劃
- [ ] 📊 查詢結果視覺化（ASCII圖表）
- [ ] 🔔 資料變更即時監控
- [ ] 📝 SQL查詢自動補全
- [ ] 🔄 資料庫遷移工具

## 📦 打包與部署

```bash
# 作為Python套件安裝
cd DBPilot-CLI
pip install .

# 可選依賴
pip install ".[all]"
```

## 🤝 貢獻指南

歡迎貢獻程式碼！請遵循Angular提交規範：
- `feat:` 新增功能
- `fix:` 修復問題
- `docs:` 文件更新
- `refactor:` 程式碼重構

## 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

---

# 🇺🇸 English

## 🎉 Introduction

**DBPilot-CLI** is a lightweight terminal AI database intelligent assistant that enables developers to interact with databases using **natural language** instead of memorizing complex SQL syntax.

### 💡 Problems Solved
- 🧠 **SQL Memory Burden**: Can't remember the exact SQL syntax? Just describe what you need in plain language
- 🔍 **Database Exploration**: Quickly understand database structure and data distribution when onboarding a new project
- 📊 **Data Analysis Barrier**: Want to quickly view data trends without writing complex aggregation queries
- 🔌 **Multi-DB Switching**: Frequently switching between SQLite, PostgreSQL, and MySQL with fragmented toolchains

### ✨ Inspiration
Inspired by AI+database tools trending on GitHub (such as pg_durable, AI SQL generators), combined with the real needs of terminal developers, we independently developed this zero-dependency, ready-to-use database intelligent assistant.

## ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🗣️ **Natural Language to SQL** | Describe your needs in Chinese or English, AI generates precise SQL queries |
| 🗄️ **Multi-Database Support** | Built-in SQLite, optional PostgreSQL and MySQL support |
| 🤖 **Multi-LLM Backends** | Supports OpenAI, Anthropic Claude, Ollama local models |
| 📊 **Smart Result Analysis** | AI automatically analyzes query results and extracts data insights |
| 📋 **Multi-Format Export** | One-click export to CSV, JSON, Markdown |
| 📝 **Query History** | Automatically records query history with search and statistics |
| 💾 **Connection Profiles** | Save database connection configs for quick reuse |
| 🎨 **Colorful Terminal UI** | Beautiful table display with ANSI color support |
| 🧪 **Built-in Demo Database** | One-command e-commerce sample data for quick tryout |
| 📦 **Zero Core Dependencies** | Pure Python standard library, no extra packages needed |

## 🚀 Quick Start

### Requirements
- **Python 3.8+** (that's the only requirement)
- AI features require an LLM API key or local Ollama (optional)

### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/DBPilot-CLI.git
cd DBPilot-CLI

# No dependencies to install, just run
python dbpilot.py
```

### Quick Try

```bash
# Launch with demo database
python dbpilot.py demo

# Or enter interactive mode and type
dbpilot> demo
```

### Basic Usage

```bash
# List all tables
dbpilot> tables

# Show table schema
dbpilot> schema products

# Natural language query
dbpilot> ask Show the top 5 products by price

# Execute raw SQL
dbpilot> SELECT category, COUNT(*) as cnt FROM products GROUP BY category

# Export results
dbpilot> export csv ./output.csv
```

## 📖 Detailed Usage Guide

### 🔌 Connecting to Databases

```bash
# SQLite (built-in, zero config)
dbpilot> connect mydb sqlite path=./data.db

# PostgreSQL (requires psycopg2-binary)
dbpilot> connect mypg postgresql host=localhost port=5432 database=mydb user=postgres password=xxx

# MySQL (requires mysql-connector-python)
dbpilot> connect mymysql mysql host=localhost port=3306 database=mydb user=root password=xxx
```

### 🗣️ AI Natural Language Queries

```bash
# Configure AI provider
dbpilot> provider openai          # or anthropic / ollama
dbpilot> model gpt-4o-mini        # set model

# Natural language query examples
dbpilot> ask Find all customers in Beijing
dbpilot> ask Calculate average price and total stock by category
dbpilot> ask Show top 10 customers by total spending
dbpilot> ask How many orders were cancelled in the last 7 days
```

### 📊 Result Export

```bash
# Export as CSV
dbpilot> export csv ./result.csv

# Export as JSON
dbpilot> export json ./result.json

# Export as Markdown table
dbpilot> export md ./result.md
```

## 💡 Design Philosophy & Roadmap

### Design Principles
- **Zero-Dependency Philosophy**: Core features use only Python standard library for minimal friction
- **Progressive AI**: AI features enhance rather than replace — full SQL functionality works without an API key
- **Terminal-Native**: Designed specifically for terminal workflows, no GUI frameworks

### Technology Choices
- **Python Standard Library**: sqlite3, urllib, json, csv — zero installation cost
- **ANSI Escape Codes**: Colorful terminal output without Rich or similar libraries
- **urllib**: LLM API calls without the requests library

### Roadmap
- [ ] 📊 Query result visualization (ASCII charts)
- [ ] 🔔 Real-time data change monitoring
- [ ] 📝 SQL auto-completion
- [ ] 🔄 Database migration tools
- [ ] 🌐 Web interface mode

## 📦 Packaging & Deployment

### Install as Python Package

```bash
cd DBPilot-CLI
pip install .

# Use
dbpilot
```

### Optional Dependencies

```bash
# PostgreSQL support
pip install psycopg2-binary

# MySQL support
pip install mysql-connector-python

# Install all
pip install ".[all]"
```

### Environment Variables

```bash
# OpenAI
export OPENAI_API_KEY="sk-xxx"
export DBPILOT_MODEL="gpt-4o-mini"

# Anthropic
export ANTHROPIC_API_KEY="sk-ant-xxx"
export DBPILOT_PROVIDER="anthropic"

# Ollama (local)
export DBPILOT_PROVIDER="ollama"
export DBPILOT_MODEL="qwen2.5-coder:7b"
```

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. 🍴 Fork this repository
2. 🌿 Create a feature branch: `git checkout -b feature/amazing-feature`
3. ✅ Ensure all tests pass: `python -m pytest tests/`
4. 📝 Commit your changes: `git commit -m 'feat: add amazing feature'`
5. 🚀 Push the branch: `git push origin feature/amazing-feature`
6. 📮 Submit a Pull Request

### Commit Convention
- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation updates
- `refactor:` Code refactoring
- `test:` Test-related changes
- `chore:` Build/tooling changes

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
