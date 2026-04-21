"""
可视化模块
包含各种图表生成函数
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from typing import Optional
import os


class Visualizer:
    """可视化工具类"""
    
    def __init__(self, save_dir: str = "reports/figures"):
        """
        初始化可视化器
        
        Args:
            save_dir: 图表保存目录
        """
        self.save_dir = save_dir
        os.makedirs(save_dir, exist_ok=True)
        
        # 设置中文字体支持
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
        plt.rcParams['axes.unicode_minus'] = False
        
        # 设置样式
        sns.set_theme(style='whitegrid', font='SimHei')
        plt.rcParams['axes.unicode_minus'] = False # 依然需要这句解决负号问题
        plt.style.use('seaborn-v0_8-whitegrid')
    
    def plot_sales_trend(
        self, 
        df: pd.DataFrame,
        save_path: Optional[str] = None
    ):
        """
        绘制销售趋势图
        
        Args:
            df: 包含 order_year_month, total_revenue, total_orders 的 DataFrame
            save_path: 保存路径
        """
        fig, axes = plt.subplots(2, 1, figsize=(14, 10))
        
        # 收入趋势
        axes[0].plot(df['order_year_month'].astype(str), df['total_revenue'], 
                    marker='o', linewidth=2, color='#2E86AB', label='Revenue')
        axes[0].fill_between(range(len(df)), df['total_revenue'], alpha=0.1, color='#2E86AB')
        axes[0].set_ylabel('Total Revenue (BRL)', fontsize=12)
        axes[0].set_title('Monthly Sales Revenue Trend', fontsize=14, fontweight='bold')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        axes[0].tick_params(axis='x', rotation=45)
        
        # 订单量趋势
        axes[1].plot(df['order_year_month'].astype(str), df['total_orders'], 
                    marker='s', linewidth=2, color='#A23B72', label='Orders')
        axes[1].fill_between(range(len(df)), df['total_orders'], alpha=0.1, color='#A23B72')
        axes[1].set_ylabel('Number of Orders', fontsize=12)
        axes[1].set_xlabel('Month', fontsize=12)
        axes[1].set_title('Monthly Order Volume Trend', fontsize=14, fontweight='bold')
        axes[1].legend()
        axes[1].grid(True, alpha=0.3)
        axes[1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(self.save_dir, 'sales_trend.png')
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"销售趋势图已保存至: {save_path}")
        plt.show()
    
    def plot_geographic_distribution(
        self,
        df: pd.DataFrame,
        save_path: Optional[str] = None
    ):
        """
        绘制地理分布图
        
        Args:
            df: 包含 state, total_revenue 的 DataFrame
            save_path: 保存路径
        """
        plt.figure(figsize=(14, 8))
        
        # 按州排序
        df_sorted = df.sort_values('total_revenue', ascending=True)
        
        colors = plt.cm.viridis(np.linspace(0.3, 0.9, len(df_sorted)))
        
        bars = plt.barh(df_sorted['customer_state'], df_sorted['total_revenue'], color=colors)
        
        plt.xlabel('Total Revenue (BRL)', fontsize=12)
        plt.ylabel('State', fontsize=12)
        plt.title('Revenue Distribution by State', fontsize=14, fontweight='bold')
        plt.grid(axis='x', alpha=0.3)
        
        # 添加数值标签
        for i, (idx, row) in enumerate(df_sorted.iterrows()):
            plt.text(row['total_revenue'], i, f" {row['total_revenue']:,.0f}", 
                    va='center', fontsize=9)
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(self.save_dir, 'geographic_distribution.png')
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"地理分布图已保存至: {save_path}")
        plt.show()
    
    def plot_category_analysis(
        self,
        df: pd.DataFrame,
        top_n: int = 15,
        save_path: Optional[str] = None
    ):
        """
        绘制品类分析图
        
        Args:
            df: 包含 product_category_name_english, total_revenue, avg_rating 的 DataFrame
            top_n: 显示前N个品类
            save_path: 保存路径
        """
        df_top = df.nlargest(top_n, 'total_revenue')
        
        fig, ax1 = plt.subplots(figsize=(14, 8))
        
        # 收入柱状图
        bars = ax1.bar(range(len(df_top)), df_top['total_revenue'], 
                      color='#2E86AB', alpha=0.7, label='Revenue')
        ax1.set_xlabel('Product Category', fontsize=12)
        ax1.set_ylabel('Total Revenue (BRL)', fontsize=12, color='#2E86AB')
        ax1.tick_params(axis='y', labelcolor='#2E86AB')
        ax1.set_xticks(range(len(df_top)))
        ax1.set_xticklabels(df_top['product_category_name_english'], rotation=45, ha='right')
        ax1.set_title(f'Top {top_n} Product Categories by Revenue', fontsize=14, fontweight='bold')
        
        # 评分折线图
        ax2 = ax1.twinx()
        line = ax2.plot(range(len(df_top)), df_top['avg_rating'], 
                       marker='o', color='#A23B72', linewidth=2, label='Avg Rating')
        ax2.set_ylabel('Average Rating', fontsize=12, color='#A23B72')
        ax2.tick_params(axis='y', labelcolor='#A23B72')
        ax2.set_ylim(0, 5)
        
        # 合并图例
        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
        
        plt.grid(axis='y', alpha=0.3)
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(self.save_dir, 'category_analysis.png')
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"品类分析图已保存至: {save_path}")
        plt.show()
    
    def plot_rfm_distribution(
        self,
        df: pd.DataFrame,
        save_path: Optional[str] = None
    ):
        """
        绘制 RFM 分布图
        
        Args:
            df: RFM DataFrame
            save_path: 保存路径
        """
        fig, axes = plt.subplots(1, 3, figsize=(18, 5))
        
        # Recency 分布
        axes[0].hist(df['recency'], bins=30, color='#2E86AB', edgecolor='black', alpha=0.7)
        axes[0].axvline(df['recency'].median(), color='red', linestyle='--', 
                       label=f"Median: {df['recency'].median():.0f}")
        axes[0].set_xlabel('Recency (Days)', fontsize=11)
        axes[0].set_ylabel('Frequency', fontsize=11)
        axes[0].set_title('Recency Distribution', fontsize=12, fontweight='bold')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        
        # Frequency 分布
        axes[1].hist(df['frequency'], bins=30, color='#F18F01', edgecolor='black', alpha=0.7)
        axes[1].axvline(df['frequency'].median(), color='red', linestyle='--',
                       label=f"Median: {df['frequency'].median():.0f}")
        axes[1].set_xlabel('Frequency (Orders)', fontsize=11)
        axes[1].set_ylabel('Frequency', fontsize=11)
        axes[1].set_title('Frequency Distribution', fontsize=12, fontweight='bold')
        axes[1].legend()
        axes[1].grid(True, alpha=0.3)
        
        # Monetary 分布
        axes[2].hist(df['monetary'], bins=30, color='#C73E1D', edgecolor='black', alpha=0.7)
        axes[2].axvline(df['monetary'].median(), color='red', linestyle='--',
                       label=f"Median: {df['monetary'].median():.0f}")
        axes[2].set_xlabel('Monetary (BRL)', fontsize=11)
        axes[2].set_ylabel('Frequency', fontsize=11)
        axes[2].set_title('Monetary Distribution', fontsize=12, fontweight='bold')
        axes[2].legend()
        axes[2].grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(self.save_dir, 'rfm_distribution.png')
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"RFM 分布图已保存至: {save_path}")
        plt.show()
    
    def plot_customer_segments(
        self,
        df: pd.DataFrame,
        save_path: Optional[str] = None
    ):
        """
        绘制客户分群饼图
        
        Args:
            df: 包含 customer_segment 的 RFM DataFrame
            save_path: 保存路径
        """
        segment_counts = df['customer_segment'].value_counts()
        
        plt.figure(figsize=(12, 8))
        
        colors = ['#8D99AE','#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#6A4C93', '#1B998B' ]
        
        wedges, texts, autotexts = plt.pie(
            segment_counts.values,
            labels=segment_counts.index,
            autopct='%1.1f%%',
            colors=colors[:len(segment_counts)],
            startangle=90,
            textprops={'fontsize': 10, 'fontfamily': 'SimHei'}    
        )
        
        # 美化百分比文本
        for autotext in autotexts:
            autotext.set_fontsize(9)
            autotext.set_fontweight('bold')
        
        plt.title('Customer Segment Distribution', fontsize=14, fontweight='bold')
        plt.axis('equal')
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(self.save_dir, 'customer_segments.png')
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"客户分群图已保存至: {save_path}")
        plt.show()
    
    def plot_delivery_analysis(
        self,
        df: pd.DataFrame,
        save_path: Optional[str] = None
    ):
        """
        绘制物流分析图
        
        Args:
            df: 包含 delivery_delay_days, review_score 的 DataFrame
            save_path: 保存路径
        """
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))
        
        # 延迟分布
        delay_categories = pd.cut(
            df['delivery_delay_days'],
            bins=[-100, -1, 0, 3, 7, 100],
            labels=['Early', 'On Time', '1-3 Days', '4-7 Days', '7+ Days']
        )
        delay_counts = delay_categories.value_counts()
        
        axes[0].bar(range(len(delay_counts)), delay_counts.values, 
                   color=['#2E86AB', '#1B998B', '#F18F01', '#C73E1D', '#A23B72'])
        axes[0].set_xticks(range(len(delay_counts)))
        axes[0].set_xticklabels(delay_counts.index, rotation=45)
        axes[0].set_xlabel('Delivery Status', fontsize=12)
        axes[0].set_ylabel('Number of Orders', fontsize=12)
        axes[0].set_title('Delivery Delay Distribution', fontsize=14, fontweight='bold')
        axes[0].grid(axis='y', alpha=0.3)
        
        # 延迟与评分关系
        df['delay_category'] = delay_categories
        delay_vs_rating = df.groupby('delay_category', observed=True)['review_score'].mean()
        
        axes[1].bar(range(len(delay_vs_rating)), delay_vs_rating.values,
                   color=['#2E86AB', '#1B998B', '#F18F01', '#C73E1D', '#A23B72'])
        axes[1].set_xticks(range(len(delay_vs_rating)))
        axes[1].set_xticklabels(delay_vs_rating.index, rotation=45)
        axes[1].set_xlabel('Delivery Status', fontsize=12)
        axes[1].set_ylabel('Average Review Score', fontsize=12)
        axes[1].set_title('Impact of Delivery on Customer Rating', fontsize=14, fontweight='bold')
        axes[1].set_ylim(0, 5)
        axes[1].grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(self.save_dir, 'delivery_analysis.png')
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"物流分析图已保存至: {save_path}")
        plt.show()
    
    def create_interactive_dashboard_data(
        self,
        df_orders: pd.DataFrame,
        df_rfm: pd.DataFrame,
        output_path: str = "powerbi/dashboard_data.csv"
    ):
        """
        创建 PowerBI 交互式看板数据
        
        Args:
            df_orders: 订单数据
            df_rfm: RFM 数据
            output_path: 输出路径
        """
        # 聚合月度数据
        monthly_data = df_orders.groupby('order_year_month').agg(
            total_orders=('order_id', 'count'),
            unique_customers=('customer_id', 'nunique'),
            avg_order_value=('delivery_time_days', 'count')  # 占位，实际应该从items计算
        ).reset_index()
        
        # 保存为 CSV
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        monthly_data.to_csv(output_path, index=False, encoding='utf-8-sig')
        print(f"PowerBI 数据已保存至: {output_path}")
        
        return monthly_data


if __name__ == "__main__":
    # 测试代码
    from data_loader import DataLoader
    from preprocessing import DataPreprocessor
    
    loader = DataLoader()
    preprocessor = DataPreprocessor()
    viz = Visualizer()
    
    try:
        # 加载数据
        orders = loader.load_orders()
        items = loader.load_order_items()
        
        # 预处理
        orders_clean = preprocessor.clean_orders(orders)
        rfm = preprocessor.calculate_rfm(orders_clean, items)
        
        # 生成可视化
        viz.plot_rfm_distribution(rfm)
        viz.plot_customer_segments(rfm)
        
        print("\n可视化流程完成！")
        
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()
