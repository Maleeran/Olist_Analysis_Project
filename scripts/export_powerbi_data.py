"""
PowerBI 数据导出脚本
生成适合 PowerBI 可视化的聚合数据
"""

import pandas as pd
import numpy as np
from pathlib import Path
import sys

# 添加 src 到路径
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from data_loader import DataLoader
from preprocessing import DataPreprocessor


def export_powerbi_data():
    """导出 PowerBI 所需的数据集"""
    
    print("="*70)
    print("PowerBI 数据导出工具")
    print("="*70)
    
    # 初始化
    loader = DataLoader()
    preprocessor = DataPreprocessor()
    
    try:
        # 加载数据
        print("\n正在加载数据...")
        orders = loader.load_orders()
        items = loader.load_order_items()
        customers = loader.load_customers()
        products = loader.load_products()
        reviews = loader.load_reviews()
        payments = loader.load_payments()
        
        # 数据预处理
        print("正在预处理数据...")
        orders_clean = preprocessor.clean_orders(orders)
        
        # ==================== 数据集 1: 月度销售汇总 ====================
        print("\n生成月度销售汇总...")
        
        orders_items = orders_clean.merge(items, on='order_id', how='left')
        orders_items['total_value'] = orders_items['price'] + orders_items['freight_value']
        
        monthly_sales = orders_items.groupby(
            orders_items['order_purchase_timestamp'].dt.to_period('M').astype(str)
        ).agg(
            total_orders=('order_id', 'nunique'),
            unique_customers=('customer_id', 'nunique'),
            total_revenue=('total_value', 'sum'),
            avg_order_value=('total_value', 'mean'),
            total_items=('order_item_id', 'count')
        ).reset_index()
        
        monthly_sales.rename(columns={'order_purchase_timestamp': 'month'}, inplace=True)
        
        # ==================== 数据集 2: 客户 RFM 分群 ====================
        print("生成客户 RFM 分群数据...")
        
        rfm = preprocessor.calculate_rfm(orders_clean, items)
        
        rfm_export = rfm[[
            'customer_id', 'customer_unique_id', 'customer_city', 
            'customer_state', 'recency', 'frequency', 'monetary',
            'avg_order_value', 'rfm_score', 'customer_segment'
        ]].copy()
        
        # ==================== 数据集 3: 产品类别分析 ====================
        print("生成产品类别分析数据...")
        
        category_analysis = orders_items.merge(products, on='product_id', how='left')
        
        category_stats = category_analysis.groupby('product_category_name').agg(
            total_orders=('order_id', 'nunique'),
            total_items_sold=('order_item_id', 'count'),
            total_revenue=('price', 'sum'),
            avg_price=('price', 'mean'),
            avg_freight=('freight_value', 'mean')
        ).reset_index()
        
        category_stats = category_stats.sort_values('total_revenue', ascending=False)
        
        # ==================== 数据集 4: 地域分布 ====================
        print("生成地域分布数据...")
        
        geo_sales = orders_clean.merge(customers, on='customer_id', how='left')
        geo_sales = geo_sales.merge(items, on='order_id', how='left')
        geo_sales['total_value'] = geo_sales['price'] + geo_sales['freight_value']
        
        state_stats = geo_sales.groupby(['customer_state', 'customer_city']).agg(
            total_orders=('order_id', 'nunique'),
            unique_customers=('customer_id', 'nunique'),
            total_revenue=('total_value', 'sum')
        ).reset_index()
        
        # ==================== 数据集 5: 评价分析 ====================
        print("生成评价分析数据...")
        
        review_analysis = orders_clean.merge(reviews, on='order_id', how='left')
        
        monthly_reviews = review_analysis.groupby(
            review_analysis['order_purchase_timestamp'].dt.to_period('M').astype(str)
        ).agg(
            total_reviews=('review_id', 'count'),
            avg_rating=('review_score', 'mean'),
            rating_5_pct=('review_score', lambda x: (x == 5).sum() / len(x) * 100),
            rating_1_pct=('review_score', lambda x: (x == 1).sum() / len(x) * 100)
        ).reset_index()
        
        monthly_reviews.rename(columns={'order_purchase_timestamp': 'month'}, inplace=True)
        
        # ==================== 数据集 6: 物流时效分析 ====================
        print("生成物流时效分析数据...")
        
        delivery_analysis = orders_clean[[
            'order_id', 'delivery_time_days', 'delivery_delay_days', 
            'is_delayed', 'order_year_month'
        ]].copy()
        
        delivery_analysis['order_year_month'] = delivery_analysis['order_year_month'].astype(str)
        
        # ==================== 数据集 7: 支付方式分析 ====================
        print("生成支付方式分析数据...")
        
        payment_analysis = orders_clean.merge(payments, on='order_id', how='left')
        
        payment_stats = payment_analysis.groupby('payment_type').agg(
            total_orders=('order_id', 'nunique'),
            total_payment_value=('payment_value', 'sum'),
            avg_payment_value=('payment_value', 'mean'),
            avg_installments=('payment_installments', 'mean')
        ).reset_index()
        
        # ==================== 保存所有数据集 ====================
        print("\n保存数据到 CSV...")
        
        output_dir = Path(__file__).parent.parent / 'powerbi'
        output_dir.mkdir(exist_ok=True)
        
        datasets = {
            'monthly_sales': monthly_sales,
            'customer_rfm': rfm_export,
            'category_analysis': category_stats,
            'geographic_distribution': state_stats,
            'review_analysis': monthly_reviews,
            'delivery_analysis': delivery_analysis,
            'payment_analysis': payment_stats
        }
        
        for name, df in datasets.items():
            output_path = output_dir / f'{name}.csv'
            df.to_csv(output_path, index=False, encoding='utf-8-sig')
            print(f"  ✓ {name}.csv ({len(df):,} 行)")
        
        print("\n" + "="*70)
        print("✅ PowerBI 数据导出完成！")
        print("="*70)
        print(f"\n输出目录: {output_dir}")
        print("\n下一步:")
        print("  1. 打开 PowerBI Desktop")
        print("  2. 选择 '获取数据' → '文本/CSV'")
        print("  3. 导入上述生成的 CSV 文件")
        print("  4. 创建可视化报表和仪表盘")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    export_powerbi_data()
