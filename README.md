# 课程作业合集

这个仓库用来存放我的课程作业，按作业分文件夹管理。每份作业都有自己的说明文档，写明用了什么工具、怎么复现、得出什么结论。

<!-- 课程作业索引 -->

| 编号 | 作业主题 | 所在位置 | 主要工具 |
|---|---|---|---|
| 作业一 | 个人财务看板 | 仓库根目录（`app.py` 等） | Python + Streamlit + Pandas |
| 作业二 | 描述性统计分析 | [`stata-descriptive-stats/`](stata-descriptive-stats) | Stata 12 SE |
| 作业三 | 双向固定效应模型回归 | [`stata-two-way-fixed-effects/`](stata-two-way-fixed-effects) | Stata 12 SE + Pandas |
| 作业四 | 跨境电商综试区政策多期 DID、平行趋势、异质性检验与机制分析 | [`cross-border-ecommerce-did/`](cross-border-ecommerce-did) | Stata 12 SE + Pandas + PIL |
| 作业五 | 上市公司绿色投资数据合并与三图可视化（柱状／散点／折线） | [`大数据金融_绿色投资分析/`](大数据金融_绿色投资分析) | Python + Pandas + ECharts + Matplotlib |
| 作业六 | 供应链中断风险语料词频分析：SCDRisk 指标复现、词云与关注度测算 | [`supply-chain-disruption-text-analysis/`](supply-chain-disruption-text-analysis) | Python + Jieba + Gensim(Word2Vec) + WordCloud + Matplotlib |

---

## 作业一 · 个人财务看板（Python + Streamlit）

A web-based interactive Personal Finance Dashboard built using **Python**, **Pandas**, and **Streamlit** to help you track, analyze, and visualize your spending habits.
## 🌟 Features
* **Automated Categorization**: Uses keyword heuristics to automatically categorize your transactions into `Groceries`, `Subscriptions`, `Transportation`, or `Other`.
* **High-Level Financial Metrics**: Instantly displays Total Spending, Top Expense Category, and Total Transaction Count.
* **Interactive Data Visualizations**:
  - **Spending Trend**: Timeline bar/line chart displaying monthly or daily transaction flow.
  - **Spending Breakdown**: Clean donut/pie chart displaying spending allocation by category.
* **Dynamic Sidebar Filters**: Filter transaction data on-the-fly by Date Range and Categories.
* **Searchable Transactions Table**: Easily search through merchant descriptions or categories, and download your filtered data back to CSV.
* **Built-in Mock Data Generator**: Test and explore the dashboard immediately with the built-in mock data button without needing an actual bank statement CSV.
---
## 🛠️ Tech Stack
* **Frontend & UI**: [Streamlit](https://streamlit.io/)
* **Data Processing**: [Pandas](https://pandas.pydata.org/)
* **Visualizations**: [Plotly Express](https://plotly.com/python/)
---
## 🚀 Getting Started
Follow these steps to run the project locally on your machine:
### 1. Prerequisites
Ensure you have Python installed (Python 3.8 or higher is recommended).
### 2. Clone/Open the Project Directory
Navigate to the folder containing the project files:
```bash
cd 本仓库文件夹（即 app.py 所在的那一层）
```
### 3. Install Dependencies
Install the required packages using pip:
```bash
pip install -r requirements.txt
```
### 4. Run the Application
Start the Streamlit development server:
```bash
python -m streamlit run app.py
```
*Note: If you are running it inside your custom virtual environment folder, you can run:*
```bash
.\Scripts\streamlit.exe run app.py
```
After running the command, your default browser will open the dashboard automatically at `http://localhost:8501`.
---
## 📂 Project Structure
```text
personal_finance_dashboard/
├── app.py                     # Main Streamlit application
├── generate_sample_data.py    # Utility script to generate test data
├── sample_transactions.csv    # Pre-generated sample transactions dataset
├── requirements.txt           # Python dependencies list
├── .gitignore                 # Files to exclude from Git uploads
└── README.md                  # Project documentation (this file)
```
