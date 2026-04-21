"""
Olist 电商数据分析项目
数据加载工具模块
"""

import pandas as pd
import os
from pathlib import Path
from typing import Dict, Optional
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class DataLoader:
    """数据加载器类，用于加载和预处理 Olist 数据集"""
    
    def __init__(self, raw_data_path: str = "data/raw", processed_data_path: str = "data/processed"):
        """
        初始化数据加载器
        
        Args:
            raw_data_path: 原始数据目录路径
            processed_data_path: 处理后数据目录路径
        """
        # 获取当前文件 (data_loader.py) 所在的绝对路径
        # src/data_loader.py -> parent 是 src -> parent 是 项目根目录
        _file = Path(__file__).resolve()
        project_root = _file.parent.parent.parent if _file.parent.parent.name == 'notebooks' else _file.parent.parent

        if raw_data_path is None:
            self.raw_data_path = project_root / "data" / "raw"
        else:
            self.raw_data_path = Path(raw_data_path)
            
        if processed_data_path is None:
            self.processed_data_path = project_root / "data" / "processed"
        else:
            self.processed_data_path = Path(processed_data_path)
        
        # 确保目录存在 (使用绝对路径创建，不会在 notebooks 下乱建文件夹)
        os.makedirs(self.raw_data_path, exist_ok=True)
        os.makedirs(self.processed_data_path, exist_ok=True)
        
        
        # 数据集文件名映射
        self.file_mapping = {
            'orders': 'olist_orders_dataset.csv',
            'customers': 'olist_customers_dataset.csv',
            'geolocation': 'olist_geolocation_dataset.csv',
            'order_items': 'olist_order_items_dataset.csv',
            'products': 'olist_products_dataset.csv',
            'sellers': 'olist_sellers_dataset.csv',
            'reviews': 'olist_order_reviews_dataset.csv',
            'payments': 'olist_order_payments_dataset.csv',
            'category_translation': 'product_category_name_translation.csv'
        }
    
    def load_csv(self, filename: str, **kwargs) -> pd.DataFrame:
        """
        加载单个 CSV 文件
        
        Args:
            filename: 文件名
            **kwargs: 传递给 pd.read_csv 的其他参数
            
        Returns:
            DataFrame
        """
        filepath = self.raw_data_path / filename 
        
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"文件不存在: {filepath}")
        
        print(f"正在加载: {filename}")
        df = pd.read_csv(filepath, **kwargs)
        print(f"加载完成: {df.shape[0]} 行, {df.shape[1]} 列")
        
        return df
    
    def load_all_datasets(self) -> Dict[str, pd.DataFrame]:
        """
        加载所有数据集
        
        Returns:
            包含所有数据集的字典
        """
        datasets = {}
        
        for key, filename in self.file_mapping.items():
            try:
                datasets[key] = self.load_csv(filename)
            except FileNotFoundError as e:
                print(f"警告: {e}")
                continue
        
        return datasets
    
    def load_orders(self) -> pd.DataFrame:
        """加载订单数据"""
        return self.load_csv(self.file_mapping['orders'], parse_dates=[
            'order_purchase_timestamp',
            'order_approved_at',
            'order_delivered_carrier_date',
            'order_delivered_customer_date',
            'order_estimated_delivery_date'
        ])
    
    def load_customers(self) -> pd.DataFrame:
        """加载客户数据"""
        return self.load_csv(self.file_mapping['customers'])
    
    def load_order_items(self) -> pd.DataFrame:
        """加载订单商品数据"""
        return self.load_csv(self.file_mapping['order_items'], parse_dates=['shipping_limit_date'])
    
    def load_products(self) -> pd.DataFrame:
        """加载产品数据"""
        return self.load_csv(self.file_mapping['products'])
    
    def load_reviews(self) -> pd.DataFrame:
        """加载评价数据"""
        return self.load_csv(self.file_mapping['reviews'], parse_dates=[
            'review_creation_date',
            'review_answer_timestamp'
        ])
    
    def load_payments(self) -> pd.DataFrame:
        """加载支付数据"""
        return self.load_csv(self.file_mapping['payments'])
    
    def save_processed_data(self, df: pd.DataFrame, filename: str, format: str = 'csv'):
        """
        保存处理后的数据
        
        Args:
            df: 要保存的 DataFrame
            filename: 文件名（不含扩展名）
            format: 保存格式 ('csv' 或 'parquet')
        """
        if format == 'csv':
            filepath = os.path.join(self.processed_data_path, f"{filename}.csv")
            df.to_csv(filepath, index=False, encoding='utf-8-sig')
        elif format == 'parquet':
            filepath = os.path.join(self.processed_data_path, f"{filename}.parquet")
            df.to_parquet(filepath, index=False)
        else:
            raise ValueError(f"不支持的格式: {format}")
        
        print(f"数据已保存至: {filepath}")
    
    def get_data_summary(self, df: pd.DataFrame, name: str = "Dataset"):
        """
        打印数据集摘要信息
        
        Args:
            df: DataFrame
            name: 数据集名称
        """
        print(f"\n{'='*60}")
        print(f"数据集: {name}")
        print(f"{'='*60}")
        print(f"形状: {df.shape[0]} 行 × {df.shape[1]} 列")
        print(f"\n数据类型:\n{df.dtypes}")
        print(f"\n缺失值统计:")
        missing = df.isnull().sum()
        missing_pct = (missing / len(df) * 100).round(2)
        missing_df = pd.DataFrame({
            '缺失数量': missing,
            '缺失比例(%)': missing_pct
        })
        missing_df = missing_df[missing_df['缺失数量'] > 0].sort_values('缺失数量', ascending=False)
        print(missing_df)
        print(f"\n基本统计:\n{df.describe()}")
        print(f"{'='*60}\n")


if __name__ == "__main__":
    # 测试数据加载
    loader = DataLoader()
    
    try:
        # 加载所有数据集
        datasets = loader.load_all_datasets()
        
        # 打印每个数据集的摘要
        for name, df in datasets.items():
            loader.get_data_summary(df, name)
            
    except Exception as e:
        print(f"错误: {e}")
        print("\n请确保已将 Olist 数据集 CSV 文件放置在 data/raw/ 目录下")
