"""
数据预处理模块
包含数据清洗、特征工程等通用函数
"""

import pandas as pd
import numpy as np
from typing import Tuple, Optional


class DataPreprocessor:
    """数据预处理器类"""
    
    @staticmethod
    def clean_orders(df: pd.DataFrame) -> pd.DataFrame:
        """
        清洗订单数据
        
        Args:
            df: 原始订单 DataFrame
            
        Returns:
            清洗后的订单 DataFrame
        """
        df_clean = df.copy()
        
        # 删除完全重复的行
        df_clean = df_clean.drop_duplicates(subset=['order_id'])
        
        # 只保留已交付的订单进行分析
        df_clean = df_clean[df_clean['order_status'] == 'delivered'].copy()
        
        # 删除关键时间字段为空的记录
        df_clean = df_clean.dropna(subset=[
            'order_purchase_timestamp',
            'order_delivered_customer_date'
        ])
        
        # 计算物流时效特征
        df_clean['delivery_time_days'] = (
            df_clean['order_delivered_customer_date'] - df_clean['order_purchase_timestamp']
        ).dt.days
        
        # 计算交付延迟（实际交付日期 - 预计交付日期）
        df_clean['delivery_delay_days'] = (
            df_clean['order_delivered_customer_date'] - df_clean['order_estimated_delivery_date']
        ).dt.days
        
        # 标记是否延迟
        df_clean['is_delayed'] = (df_clean['delivery_delay_days'] > 0).astype(int)
        
        # 提取时间特征
        df_clean['order_year'] = df_clean['order_purchase_timestamp'].dt.year
        df_clean['order_month'] = df_clean['order_purchase_timestamp'].dt.month
        df_clean['order_year_month'] = df_clean['order_purchase_timestamp'].dt.to_period('M')
        df_clean['order_day_of_week'] = df_clean['order_purchase_timestamp'].dt.dayofweek
        df_clean['order_hour'] = df_clean['order_purchase_timestamp'].dt.hour
        
        print(f"订单数据清洗完成: {len(df_clean)} 条有效订单")
        
        return df_clean
    
    @staticmethod
    def calculate_rfm(df_orders: pd.DataFrame, df_items: pd.DataFrame) -> pd.DataFrame:
        """
        计算 RFM 指标
        
        Args:
            df_orders: 订单 DataFrame
            df_items: 订单商品 DataFrame
            
        Returns:
            包含 RFM 指标的 DataFrame
        """
        # 合并订单和商品信息
        df_merged = df_orders.merge(df_items, on='order_id', how='left')
        
        # 计算每个订单项的总价值
        df_merged['total_value'] = df_merged['price'] + df_merged['freight_value']
        
        # 以最新订单日期为基准计算 Recency
        reference_date = df_orders['order_purchase_timestamp'].max()
        
        rfm = df_merged.groupby('customer_id').agg(
            recency=('order_purchase_timestamp', lambda x: (reference_date - x.max()).days),
            frequency=('order_id', 'nunique'),
            monetary=('total_value', 'sum'),
            avg_order_value=('total_value', 'mean'),
            first_purchase=('order_purchase_timestamp', 'min'),
            last_purchase=('order_purchase_timestamp', 'max'),
            customer_lifetime_days=('order_purchase_timestamp', lambda x: (x.max() - x.min()).days)
        ).reset_index()
        
        # RFM 分箱（使用四分位数）
        rfm['R_score'] = pd.qcut(rfm['recency'], q=4, labels=[4, 3, 2, 1], duplicates='drop')
        rfm['F_score'] = pd.qcut(rfm['frequency'].rank(method='first'), q=4, labels=[1, 2, 3, 4], duplicates='drop')
        rfm['M_score'] = pd.qcut(rfm['monetary'].rank(method='first'), q=4, labels=[1, 2, 3, 4], duplicates='drop')
        
        # 计算综合 RFM 分数
        rfm['rfm_score'] = rfm['R_score'].astype(int) + rfm['F_score'].astype(int) + rfm['M_score'].astype(int)
        
        # 客户分层
        def segment_customer(row):
            if row['R_score'] >= 3 and row['F_score'] >= 3 and row['M_score'] >= 3:
                return '重要价值客户'
            elif row['R_score'] >= 3 and row['F_score'] >= 3:
                return '重要发展客户'
            elif row['R_score'] >= 3 and row['M_score'] >= 3:
                return '重要保持客户'
            elif row['R_score'] < 2 and row['F_score'] >= 3:
                return '重要挽留客户'
            elif row['R_score'] >= 3:
                return '一般价值客户'
            elif row['F_score'] >= 3:
                return '一般发展客户'
            else:
                return '潜在客户'
        
        rfm['customer_segment'] = rfm.apply(segment_customer, axis=1)
        
        print(f"RFM 分析完成: {len(rfm)} 个客户")
        
        return rfm
    
    @staticmethod
    def create_ml_features(
        df_rfm: pd.DataFrame,
        df_reviews: pd.DataFrame,
        df_orders: pd.DataFrame
    ) -> pd.DataFrame:
        """
        创建机器学习特征表
        
        Args:
            df_rfm: RFM 数据
            df_reviews: 评价数据
            df_orders: 订单数据
            
        Returns:
            机器学习特征 DataFrame
        """
        # 基于 RFM 的基础特征
        ml_df = df_rfm[[
            'customer_id', 'recency', 'frequency', 'monetary',
            'avg_order_value', 'customer_lifetime_days'
        ]].copy()
        
        # 添加评价相关特征
        review_features = df_reviews.groupby('order_id').agg(
            review_score=('review_score', 'mean'),
            has_comment=('review_comment_message', lambda x: x.notna().sum())
        ).reset_index()
        
        # 合并到订单级别
        order_review = df_orders.merge(review_features, on='order_id', how='left')
        
        # 聚合到客户级别
        customer_review_stats = order_review.groupby('customer_id').agg(
            avg_review_score=('review_score', 'mean'),
            min_review_score=('review_score', 'min'),
            max_review_score=('review_score', 'max'),
            total_reviews=('review_score', 'count'),
            reviews_with_comments=('has_comment', 'sum')
        ).reset_index()
        
        ml_df = ml_df.merge(customer_review_stats, on='customer_id', how='left')
        
        # 填充缺失值
        ml_df['avg_review_score'] = ml_df['avg_review_score'].fillna(3.0)
        ml_df['min_review_score'] = ml_df['min_review_score'].fillna(3.0)
        ml_df['max_review_score'] = ml_df['max_review_score'].fillna(3.0)
        ml_df['total_reviews'] = ml_df['total_reviews'].fillna(0)
        ml_df['reviews_with_comments'] = ml_df['reviews_with_comments'].fillna(0)
        
        # 创建目标变量：是否为高价值客户（购买次数 > 中位数）
        median_freq = ml_df['frequency'].median()
        ml_df['is_high_value'] = (ml_df['frequency'] > median_freq).astype(int)
        
        print(f"机器学习特征表创建完成: {ml_df.shape[0]} 行, {ml_df.shape[1]} 列")
        
        return ml_df
    
    @staticmethod
    def get_data_quality_report(df: pd.DataFrame, name: str = "Dataset") -> dict:
        """
        生成数据质量报告
        
        Args:
            df: DataFrame
            name: 数据集名称
            
        Returns:
            数据质量报告字典
        """
        report = {
            'dataset_name': name,
            'shape': df.shape,
            'missing_values': df.isnull().sum().to_dict(),
            'missing_percentage': (df.isnull().sum() / len(df) * 100).round(2).to_dict(),
            'duplicates': df.duplicated().sum(),
            'dtypes': df.dtypes.to_dict()
        }
        
        return report


if __name__ == "__main__":
    # 测试代码
    from data_loader import DataLoader
    
    loader = DataLoader()
    preprocessor = DataPreprocessor()
    
    try:
        # 加载数据
        orders = loader.load_orders()
        items = loader.load_order_items()
        reviews = loader.load_reviews()
        
        # 清洗订单数据
        orders_clean = preprocessor.clean_orders(orders)
        
        # 计算 RFM
        rfm = preprocessor.calculate_rfm(orders_clean, items)
        
        # 创建 ML 特征
        ml_features = preprocessor.create_ml_features(rfm, reviews, orders_clean)
        
        print("\n数据预处理流程完成！")
        print(f"RFM 数据形状: {rfm.shape}")
        print(f"ML 特征数据形状: {ml_features.shape}")
        
    except Exception as e:
        print(f"错误: {e}")
