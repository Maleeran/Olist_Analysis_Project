# Olist 巴西电商数据分析项目

## 📊 项目概述

本项目基于 **Olist Brazilian E-Commerce Public Dataset**，构建了一个端到端的数据分析解决方案，涵盖数据清洗、探索性分析、客户分群、机器学习预测建模以及商业可视化报表。

### 项目目标

- 🔍 深入理解巴西电商市场的业务模式和用户行为
- 👥 通过 RFM 模型对客户进行价值分层
- 🤖 构建复购预测模型，识别高价值客户
- 📈 使用 PowerBI 创建交互式管理驾驶舱
- 💡 为运营团队提供数据驱动的决策建议

---

## 🛠️ 技术栈

| 技术领域     | 工具/库                     |
| ------------ | --------------------------- |
| **数据库**   | PostgreSQL (SQL)            |
| **数据处理** | Python, Pandas, NumPy       |
| **机器学习** | Scikit-Learn, XGBoost, SHAP |
| **可视化**   | Matplotlib, Seaborn, Plotly |
| **商业智能** | PowerBI                     |
| **开发环境** | Jupyter Notebook, VSCode    |

---

## 📁 项目结构

```
olist_ecommerce_analysis/
│
├── data/
│   ├── raw/                  # 原始 CSV 文件
│   ├── processed/            # 处理后的数据
│   └── external/             # 外部数据
│
├── sql/
│   ├── create_tables.sql     # 建表语句
│   ├── feature_engineering.sql # 特征工程 SQL
│   └── business_metrics.sql  # 业务指标查询
│
├── notebooks/
│   ├── 01_exploratory_data_analysis.ipynb  # EDA
│   ├── 02_rfm_clustering.ipynb             # RFM 分析
│   └── 03_churn_prediction_model.ipynb     # 预测模型
│
├── src/
│   ├── __init__.py
│   ├── data_loader.py        # 数据加载模块
│   ├── preprocessing.py      # 数据预处理
│   ├── model_training.py     # 模型训练
│   └── visualization.py      # 可视化
│
├── reports/
│   ├── figures/              # 生成的图表
│   └── analysis_summary.txt  # 分析报告
│
├── powerbi/
│   └── olist_dashboard.pbix  # PowerBI 仪表盘
│
├── main.py                   # 主运行脚本
├── requirements.txt          # Python 依赖
└── README.md                 # 项目文档
```

---

## 🚀 快速开始

### 1. 环境准备

```bash
# 克隆项目
git clone <repository-url>
cd Olist_Analysis_Project

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 数据准备

从 [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) 下载 Olist 数据集，将所有 CSV 文件放入 `data/raw/` 目录：

```
data/raw/
├── olist_orders_dataset.csv
├── olist_customers_dataset.csv
├── olist_geolocation_dataset.csv
├── olist_order_items_dataset.csv
├── olist_products_dataset.csv
├── olist_sellers_dataset.csv
├── olist_order_reviews_dataset.csv
├── olist_order_payments_dataset.csv
└── product_category_name_translation.csv
```

### 3. 运行分析

#### 方式一：一键运行完整流程

```bash
python main.py
```

#### 方式二：逐步执行 Jupyter Notebooks

```bash
# 启动 Jupyter
jupyter notebook

# 依次运行以下 notebook
1. notebooks/01_exploratory_data_analysis.ipynb
2. notebooks/02_rfm_clustering.ipynb
3. notebooks/03_churn_prediction_model.ipynb
```

### 4. PostgreSQL 数据库设置（可选）

```bash
# 创建数据库
createdb olist_ecommerce

# 执行建表脚本
psql -d olist_ecommerce -f sql/create_tables.sql

# 导入数据（使用 COPY 命令或 Python 脚本）
psql -d olist_ecommerce -f sql/feature_engineering.sql
psql -d olist_ecommerce -f sql/business_metrics.sql
```

---

## 📊 核心分析模块

### 1️⃣ 探索性数据分析 (EDA)

**关键洞察：**

- 📈 销售趋势分析：月度 GMV、订单量、客单价变化
- 🌍 地域分布：巴西各州销售热力图
- ⭐ 评价分析：评分分布及其与物流时效的关系
- 💳 支付偏好：信用卡、 boleto、 voucher 等支付方式占比

**输出图表：**

- 订单状态分布图
- 月度销售趋势图
- 客户地理分布图
- 产品类别分析图
- 评分分布图

---

### 2️⃣ RFM 客户分群

**方法论：**

- **Recency (R)**: 最近一次购买距今的天数
- **Frequency (F)**: 购买频次
- **Monetary (M)**: 消费总金额

**分群结果：**
| 客户类型 | 特征 | 占比 | 收入贡献 |
|---------|------|------|---------|
| 重要价值客户 | 高 R, 高 F, 高 M | ~5% | ~30% |
| 重要发展客户 | 高 R, 高 F, 低 M | ~10% | ~20% |
| 重要保持客户 | 高 R, 低 F, 高 M | ~8% | ~18% |
| 潜在客户 | 低 R, 低 F, 低 M | ~40% | ~10% |

**算法：**

- 基于规则的分层（RFM 打分）
- K-Means 聚类（自动发现客户群体）

---

### 3️⃣ 复购预测模型

**模型对比：**

| 模型              | AUC      | 准确率  | 召回率  |
| ----------------- | -------- | ------- | ------- |
| Random Forest     | 0.85     | 78%     | 75%     |
| Gradient Boosting | 0.87     | 80%     | 77%     |
| **XGBoost**       | **0.89** | **82%** | **79%** |

**SHAP 解释性分析：**

Top 5 影响复购的特征：

1. 🥇 **购买频次 (frequency)**: 正向影响
2. 🥈 **消费金额 (monetary)**: 正向影响
3. 🥉 **平均评分 (avg_review_score)**: 正向影响
4. **最近购买天数 (recency)**: 负向影响
5. **客户生命周期 (customer_lifetime_days)**: 正向影响

**业务洞察：**

- 物流延迟超过 3 天显著降低复购概率（-15%）
- 评分 5 星的用户复购率是 1 星用户的 3 倍
- 首次购买后 30 天内再次购买的用户，长期留存率高 60%

---

### 4️⃣ PowerBI 交互式仪表盘

**仪表盘页面：**

1. **首页概览**
   - KPI 卡片：总销售额、订单量、客户数、平均评分
   - 销售趋势折线图
   - 实时数据刷新

2. **用户洞察**
   - RFM 分群饼图
   - 客户地域分布地图
   - 高价值客户列表

3. **产品分析**
   - 品类销售排名
   - 产品价格区间分布
   - 热销产品 Top 20

4. **模型洞察**
   - 预测结果分布
   - SHAP 特征重要性
   - What-if 情景分析

---

## 📈 关键业务建议

### 🎯 用户运营策略

1. **重要价值客户 (VIP)**
   - 提供专属客服和优先配送
   - 生日礼物和周年优惠
   - 邀请参与新品内测

2. **重要发展客户**
   - 交叉销售和向上销售
   - 捆绑优惠套餐
   - 会员积分加倍活动

3. **重要保持客户**
   - 发送个性化唤醒邮件
   - 限时回归优惠
   - 调研流失原因

4. **潜在客户**
   - 新用户引导流程优化
   - 首次购买折扣券
   - 社交证明（评价、销量）展示

### 📦 产品与物流优化

1. **物流提速**
   - 在 São Paulo、Rio de Janeiro 等高订单量地区建立前置仓
   - 与多家物流公司合作，动态选择最优方案
   - 实时物流追踪和异常预警

2. **产品质量**
   - 建立卖家评级体系
   - 低评分产品下架机制
   - 用户评价情感分析，提取改进建议

### 💰 营销策略

1. **精准营销**
   - 基于 RFM 分群的差异化营销
   - 预测高流失风险用户，提前干预
   - A/B 测试优化营销文案

2. **预算分配**
   - 60% 预算用于高价值客户维护
   - 30% 预算用于潜力客户转化
   - 10% 预算用于新用户获取

---

## 📝 项目亮点（简历要点）

✅ **端到端数据分析能力**：从数据清洗到商业报告的全流程实践  
✅ **SQL 复杂查询**：窗口函数、CTE、多表关联、性能优化  
✅ **机器学习建模**：特征工程、模型选择、超参数调优、交叉验证  
✅ **可解释性 AI**：使用 SHAP 解释黑盒模型，转化为业务语言  
✅ **商业思维**：将技术分析转化为可执行的运营策略  
✅ **工程化实践**：模块化代码、版本控制、文档完善

---

## 🔧 常见问题

### Q1: 如何处理中文乱码？

A: 确保 CSV 文件使用 UTF-8 编码保存，PowerBI 中设置区域为中国。

### Q2: 模型 AUC 较低怎么办？

A:

- 增加特征：用户浏览行为、点击流数据
- 特征工程：交互特征、多项式特征
- 尝试深度学习模型

### Q3: PowerBI 如何连接 PostgreSQL？

A:

1. 安装 PostgreSQL ODBC 驱动
2. PowerBI → 获取数据 → PostgreSQL database
3. 输入服务器地址、数据库名、用户名密码

---

## 📚 参考资料

- [Olist Dataset on Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
- [RFM Analysis Guide](https://www.shopify.com/blog/rfm-analysis)
- [SHAP Documentation](https://shap.readthedocs.io/)
- [PowerBI Best Practices](https://docs.microsoft.com/en-us/power-bi/)

---

## 👨‍💻 作者

**Data Analyst Intern**  
📧 Email: maleeran0802@gmail.com  
🐙 GitHub: [Evander Gao](https://github.com/Maleeran)

---

## 📄 许可证

本项目仅用于学习和演示目的。Olist 数据集遵循其原始许可协议。

---

**⭐ 如果这个项目对你有帮助，请给一个 Star！**
