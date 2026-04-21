# 🚀 快速启动指南

## 5 分钟快速开始

### 步骤 1: 安装依赖 (2 分钟)

```bash
# 进入项目目录
cd d:\MyPython\Olist_Analysis_Project

# 创建虚拟环境 (可选但推荐)
python -m venv venv
venv\Scripts\activate  # Windows

# 安装所有依赖
pip install -r requirements.txt
```

### 步骤 2: 获取数据 (2 分钟)

**选项 A: 从 Kaggle 下载**
1. 访问: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
2. 点击下载按钮
3. 解压所有 CSV 文件到 `data/raw/` 目录

**选项 B: 使用 Kaggle API**
```bash
pip install kaggle
kaggle datasets download -d olistbr/brazilian-ecommerce
unzip brazilian-ecommerce.zip -d data/raw/
```

### 步骤 3: 运行分析 (1 分钟)

```bash
# 一键执行完整分析流程
python main.py
```

**或者逐步执行 Notebooks:**
```bash
jupyter notebook
# 然后依次打开 notebooks/ 目录下的 .ipynb 文件
```

---

## 📊 预期输出

运行完成后，你将获得:

### 1. 可视化图表 (reports/figures/)
- ✅ 25+ 个专业图表
- ✅ PNG 格式，300 DPI
- ✅ 可直接用于报告

### 2. 处理后的数据 (data/processed/)
- ✅ rfm_analysis.csv (客户 RFM 分群)
- ✅ ml_features.csv (机器学习特征)
- ✅ model_predictions.csv (预测结果)

### 3. 分析报告 (reports/)
- ✅ analysis_summary.txt (关键洞察)

### 4. PowerBI 就绪数据 (powerbi/)
```bash
python scripts/export_powerbi_data.py
```
生成 7 个 CSV 文件，可直接导入 PowerBI

---

## 🔍 验证安装

运行以下命令检查环境:

```python
python -c "
import pandas as pd
import numpy as np
import sklearn
import xgboost as xgb
import shap
print('✅ 所有依赖安装成功!')
print(f'Pandas: {pd.__version__}')
print(f'Sklearn: {sklearn.__version__}')
print(f'XGBoost: {xgb.__version__}')
print(f'SHAP: {shap.__version__}')
"
```

---

## ⚠️ 常见问题

### Q1: 找不到数据文件
**解决**: 确保 CSV 文件在 `data/raw/` 目录，文件名完全匹配

### Q2: 内存不足
**解决**: 
- 关闭其他程序
- 在 Jupyter 中分批加载数据
- 增加虚拟内存

### Q3: 中文乱码
**解决**: 
- 确保系统已安装中文字体
- CSV 保存时使用 `encoding='utf-8-sig'`

### Q4: SHAP 绘图失败
**解决**: 
```bash
pip install shap==0.44.0
pip install matplotlib==3.8.2
```

---

## 📚 学习路径

### 第 1 天: 理解数据结构
- [ ] 阅读 `README.md`
- [ ] 查看 `sql/create_tables.sql` 了解表结构
- [ ] 运行 `01_exploratory_data_analysis.ipynb`

### 第 2 天: 客户分群
- [ ] 学习 RFM 模型理论
- [ ] 运行 `02_rfm_clustering.ipynb`
- [ ] 理解 K-Means 聚类结果

### 第 3 天: 机器学习
- [ ] 复习分类算法
- [ ] 运行 `03_churn_prediction_model.ipynb`
- [ ] 理解 SHAP 解释

### 第 4 天: PowerBI
- [ ] 阅读 `powerbi/POWERBI_GUIDE.md`
- [ ] 运行 `scripts/export_powerbi_data.py`
- [ ] 在 PowerBI Desktop 中创建仪表盘

### 第 5 天: 整合与优化
- [ ] 完善分析报告
- [ ] 优化代码
- [ ] 准备简历项目描述

---

## 🎯 下一步

1. **深入分析**
   - 尝试不同的特征组合
   - 调整模型超参数
   - 探索更多可视化方式

2. **部署应用**
   - 使用 Streamlit 创建 Web 应用
   - 部署到云平台 (Heroku/AWS)
   - 设置定时任务自动更新

3. **扩展功能**
   - 添加实时数据流
   - 集成推荐系统
   - 构建 A/B 测试框架

---

## 💬 获取帮助

- 📖 查看 `README.md` 详细文档
- 📝 阅读 `PROJECT_SUMMARY.md` 了解项目全貌
- 🐛 遇到问题请检查错误日志
- 📧 联系: your.email@example.com

---

**祝你分析愉快！** 🎉
