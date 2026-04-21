# PowerBI 仪表盘设计指南

## 📊 仪表盘架构

### 页面布局

```
┌─────────────────────────────────────────────────────────────┐
│                     Olist 电商分析仪表盘                      │
├─────────────────────────────────────────────────────────────┤
│  [筛选器: 时间范围 | 州 | 产品类别 | 客户分群]                │
├──────────┬──────────┬──────────┬──────────┬─────────────────┤
│ 总销售额  │ 订单量    │ 客户数    │ 平均评分  │ 交付率          │
│ R$ XXXK  │ X,XXX    │ X,XXX    │ X.X/5.0  │ XX.X%          │
├──────────┴──────────┴──────────┴──────────┴─────────────────┤
│                                                               │
│  [左侧] 销售趋势折线图          [右侧] 地域分布地图            │
│                                                               │
├─────────────────────────────────────────────────────────────┤
│  [底部] Top 10 产品类别柱状图   |   客户分群饼图              │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎨 设计规范

### 配色方案

**主色调：**
- 主要蓝色：`#2E86AB` (用于主要数据系列)
- 次要紫色：`#A23B72` (用于对比数据)
- 强调橙色：`#F18F01` (用于警告/重点)
- 警示红色：`#C73E1D` (用于负面指标)
- 成功绿色：`#1B998B` (用于正面指标)

**背景色：**
- 画布背景：`#FFFFFF` (白色)
- 卡片背景：`#F8F9FA` (浅灰)
- 边框颜色：`#E9ECEF` (更浅的灰)

**文本颜色：**
- 标题：`#212529` (深灰黑)
- 正文：`#495057` (中灰)
- 辅助：`#6C757D` (浅灰)

### 字体规范

- **标题字体**: Segoe UI Semibold, 14-16pt
- **正文字体**: Segoe UI Regular, 10-12pt
- **数字字体**: Segoe UI Bold, 18-24pt (KPI 卡片)

---

## 📄 页面详细设计

### 页面 1: 执行摘要 (Executive Summary)

#### KPI 卡片 (顶部)

| 指标 | 计算公式 | 格式 |
|------|---------|------|
| 总销售额 | `SUM(total_value)` | R$ #,##0.00K |
| 总订单数 | `DISTINCTCOUNT(order_id)` | #,##0 |
| 活跃客户数 | `DISTINCTCOUNT(customer_id)` | #,##0 |
| 平均客单价 | `AVERAGE(total_value)` | R$ #,##0.00 |
| 平均评分 | `AVERAGE(review_score)` | #.#/5.0 |
| 准时交付率 | `CALCULATE(COUNT(is_delayed=0)) / COUNT(*)` | #.#% |

#### 图表 1: 月度销售趋势

**图表类型**: 折线图 + 面积图  
**X轴**: 月份 (YYYY-MM)  
**Y轴**: 
- 左轴: 销售额 (柱状)
- 右轴: 订单量 (折线)

**交互**:
- 点击月份可下钻到日级别
- 悬停显示详细数据

#### 图表 2: 巴西销售热力图

**图表类型**: 地图 (Shape Map)  
**数据**:
- 位置: customer_state
- 颜色深浅: total_revenue
- 气泡大小: order_count

**工具提示**:
```
州: São Paulo
销售额: R$ 125,430
订单数: 1,234
客户数: 890
平均评分: 4.2
```

#### 图表 3: Top 10 产品类别

**图表类型**: 水平条形图  
**排序**: 按销售额降序  
**颜色**: 渐变色 (深蓝 → 浅蓝)

---

### 页面 2: 客户洞察 (Customer Insights)

#### 图表 1: RFM 客户分群

**图表类型**: 饼图 / 环形图  
**维度**: customer_segment  
**度量**: 
- 客户数量 (扇区大小)
- 收入贡献 (颜色深浅)

**图例**:
- 🔵 重要价值客户
- 🟣 重要发展客户
- 🟠 重要保持客户
- 🔴 重要挽留客户
- 🟢 一般价值客户
- ⚪ 潜在客户

#### 图表 2: 客户生命周期价值分布

**图表类型**: 直方图  
**X轴**: monetary (分箱: 0-100, 100-500, 500-1000, 1000+)  
**Y轴**: 客户数量

#### 图表 3: 购买频次 vs 客单价散点图

**图表类型**: 散点图  
**X轴**: frequency  
**Y轴**: avg_order_value  
**颜色**: customer_segment  
**大小**: monetary

**洞察标注**:
- 添加参考线标记高价值区域
- 圈出异常值

#### 表格: 高价值客户列表

**列**:
- customer_unique_id
- customer_state
- frequency
- monetary
- last_purchase_date
- customer_segment

**筛选**: customer_segment = "重要价值客户"  
**排序**: monetary DESC  
**前 N**: 100

---

### 页面 3: 产品分析 (Product Analysis)

#### 图表 1: 品类销售排名

**图表类型**: 树状图 (Treemap)  
**分组**: product_category_name  
**大小**: total_revenue  
**颜色**: avg_rating

#### 图表 2: 价格区间分布

**图表类型**: 箱线图  
**X轴**: product_category_name (Top 10)  
**Y轴**: price

**统计线**:
- 中位数
- 四分位数
- 异常值

#### 图表 3: 产品销售表现矩阵

**图表类型**: 散点图  
**X轴**: total_items_sold  
**Y轴**: avg_rating  
**气泡大小**: total_revenue  
**颜色**: product_category_name

**象限标注**:
- 右上: 明星产品 (高销量 + 高评分)
- 左上: 潜力产品 (低销量 + 高评分)
- 右下: 现金牛 (高销量 + 低评分)
- 左下: 问题产品 (低销量 + 低评分)

---

### 页面 4: 物流与评价 (Logistics & Reviews)

#### 图表 1: 物流时效分布

**图表类型**: 直方图  
**X轴**: delivery_time_days (分箱)  
**Y轴**: 订单数量  
**颜色**: is_delayed (是/否)

**参考线**: 
- 平均交付天数 (虚线)
- 承诺交付天数 (实线)

#### 图表 2: 延迟交付对评分的影响

**图表类型**: 分组柱状图  
**X轴**: delay_category (Early, On Time, 1-3 Days, 4-7 Days, 7+ Days)  
**Y轴**: avg_review_score  
**颜色**: 不同州

#### 图表 3: 评分趋势

**图表类型**: 面积图  
**X轴**: 月份  
**Y轴**: avg_review_score  
**填充**: 渐变透明

**注释**: 标记重大事件 (如促销活动、物流改进)

#### 图表 4: 评价关键词云

**图表类型**: 词云 (自定义视觉对象)  
**数据源**: review_comment_message  
**处理**: 
- 去除停用词
- 提取高频词
- 情感分析 (正/负)

---

### 页面 5: 预测模型 (Predictive Model)

#### 图表 1: 模型性能对比

**图表类型**: 雷达图  
**维度**: AUC, Accuracy, Precision, Recall, F1-Score  
**系列**: Random Forest, Gradient Boosting, XGBoost

#### 图表 2: SHAP 特征重要性

**图表类型**: 水平条形图  
**Y轴**: feature_name  
**X轴**: mean(|SHAP value|)  
**排序**: 降序  
**颜色**: 渐变 (红 → 蓝)

#### 图表 3: 预测结果分布

**图表类型**: 堆叠柱状图  
**X轴**: predicted_segment  
**Y轴**: customer_count  
**颜色**: actual_segment

**对角线**: 正确预测  
**非对角线**: 误判

#### 图表 4: What-if 情景分析

**参数**:
- 物流提速 (天): -5 到 +5
- 评分提升: 0 到 1
- 营销投入增加 (%): 0% 到 50%

**输出**:
- 预计复购率变化
- 预计收入增长

---

## 🔧 技术实现

### DAX 关键度量值

```dax
// 总销售额
Total Revenue = SUM('orders'[total_value])

// 月同比增速
MoM Growth = 
VAR CurrentMonth = [Total Revenue]
VAR PreviousMonth = CALCULATE([Total Revenue], PREVIOUSMONTH('calendar'[Date]))
RETURN DIVIDE(CurrentMonth - PreviousMonth, PreviousMonth)

// 客户留存率
Retention Rate = 
VAR CustomersThisMonth = DISTINCTCOUNT('orders'[customer_id])
VAR CustomersLastMonth = CALCULATE(
    DISTINCTCOUNT('orders'[customer_id]),
    PREVIOUSMONTH('calendar'[Date])
)
VAR RetainedCustomers = CALCULATE(
    DISTINCTCOUNT('orders'[customer_id]),
    FILTER(
        ALL('orders'),
        'orders'[customer_id] IN VALUES('orders'[customer_id]) &&
        'orders'[order_month] = SELECTEDVALUE('calendar'[YearMonth])
    )
)
RETURN DIVIDE(RetainedCustomers, CustomersLastMonth)

// RFM 分数
R Score = 
VAR MaxRecency = MAXX(ALL('customers'), 'customers'[recency])
VAR MinRecency = MINX(ALL('customers'), 'customers'[recency])
RETURN DIVIDE(
    MaxRecency - SELECTEDVALUE('customers'[recency]),
    MaxRecency - MinRecency
) * 4
```

### 数据刷新策略

- **直接查询模式**: 连接 PostgreSQL 实时数据
- **导入模式**: 每日凌晨 2:00 自动刷新
- **增量刷新**: 仅刷新最近 30 天数据

---

## 📱 移动端优化

### 布局调整

- 单列布局，垂直滚动
- KPI 卡片改为轮播
- 图表简化，移除次要信息
- 增大触摸目标 (最小 44x44px)

### 隐藏元素

- 复杂的 What-if 分析
- 详细的表格数据
- 过多的筛选器

---

## ✅ 发布前检查清单

- [ ] 所有图表标题清晰易懂
- [ ] 坐标轴标签和单位完整
- [ ] 颜色对比度符合无障碍标准
- [ ] 工具提示信息丰富且简洁
- [ ] 筛选器逻辑正确
- [ ] 书签和按钮功能正常
- [ ] 移动端布局测试通过
- [ ] 数据刷新配置正确
- [ ] 行级安全性 (RLS) 设置 (如需要)
- [ ] 性能优化 (减少视觉对象数量)

---

## 🚀 发布步骤

1. **保存 PBIX 文件**
   ```
   powerbi/olist_dashboard.pbix
   ```

2. **发布到 PowerBI Service**
   - 登录 PowerBI Service
   - 点击 "发布"
   - 选择工作区

3. **配置数据网关** (如使用本地 PostgreSQL)
   - 安装 On-premises Data Gateway
   - 配置数据源连接

4. **设置刷新计划**
   - 进入数据集设置
   - 配置计划刷新 (每日/每周)

5. **创建应用**
   - 打包仪表盘为应用
   - 分享给利益相关者

---

## 📚 学习资源

- [PowerBI 官方文档](https://docs.microsoft.com/power-bi/)
- [DAX 指南](https://dax.guide/)
- [PowerBI 社区](https://community.powerbi.com/)
- [数据可视化最佳实践](https://storytellingwithdata.com/)

---

**最后更新**: 2026-04-19  
**作者**: Data Analyst Intern
