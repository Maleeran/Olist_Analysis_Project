# 数据下载指南

## 📥 如何获取 Olist 数据集

### 方法一：从 Kaggle 下载（推荐）

1. 访问 [Olist Brazilian E-Commerce Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
2. 点击 "Download" 按钮
3. 解压 ZIP 文件
4. 将所有 `.csv` 文件复制到 `data/raw/` 目录

### 方法二：使用 Kaggle API

```bash
# 安装 Kaggle CLI
pip install kaggle

# 配置 API 凭证
# 在 ~/.kaggle/kaggle.json 中放置你的 API token

# 下载数据集
kaggle datasets download -d olistbr/brazilian-ecommerce

# 解压到 data/raw 目录
unzip brazilian-ecommerce.zip -d data/raw/
```

## 📋 必需的文件列表

确保 `data/raw/` 目录包含以下 9 个文件：

```
data/raw/
├── olist_orders_dataset.csv              ✓ 订单数据
├── olist_customers_dataset.csv           ✓ 客户数据
├── olist_geolocation_dataset.csv         ✓ 地理位置数据
├── olist_order_items_dataset.csv         ✓ 订单商品明细
├── olist_products_dataset.csv            ✓ 产品信息
├── olist_sellers_dataset.csv             ✓ 卖家信息
├── olist_order_reviews_dataset.csv       ✓ 订单评价
├── olist_order_payments_dataset.csv      ✓ 支付信息
└── product_category_name_translation.csv ✓ 品类翻译
```

## 🔍 数据验证

运行以下命令验证数据是否完整：

```python
from src.data_loader import DataLoader

loader = DataLoader()
datasets = loader.load_all_datasets()

print(f"加载的数据集数量: {len(datasets)}")
for name, df in datasets.items():
    print(f"  - {name}: {len(df):,} 行")
```

预期输出应显示 9 个数据集。

## ⚠️ 注意事项

1. **文件大小**：完整数据集约 100MB+
2. **编码**：所有文件均为 UTF-8 编码
3. **分隔符**：CSV 文件使用逗号分隔
4. **隐私**：数据已脱敏，不包含个人敏感信息

## 🆘 遇到问题？

如果下载或加载数据时遇到问题：

1. 检查网络连接
2. 确认文件完整性（MD5 校验）
3. 查看 `data/raw/` 目录权限
4. 参考项目 README.md 的常见问题部分

---

**数据更新时间**: 2026-04-19  
**数据来源**: Olist Store (Brazilian E-Commerce)
