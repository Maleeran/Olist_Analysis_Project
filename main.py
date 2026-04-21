"""
Olist 电商数据分析项目 - 主运行脚本
一键执行完整分析流程
"""

import sys
import os
from pathlib import Path

# 添加 src 到路径
sys.path.append(str(Path(__file__).parent / 'src'))

from data_loader import DataLoader
from preprocessing import DataPreprocessor
from model_training import ModelTrainer
from visualization import Visualizer


def main():
    """主函数：执行完整的数据分析流程"""
    
    print("="*70)
    print("Olist 巴西电商数据分析项目")
    print("="*70)
    
    # 初始化组件
    loader = DataLoader()
    preprocessor = DataPreprocessor()
    trainer = ModelTrainer()
    viz = Visualizer()
    
    try:
        # ==================== 第一步：数据加载 ====================
        print("\n" + "="*70)
        print("第一步：数据加载")
        print("="*70)
        
        datasets = loader.load_all_datasets()
        
        if not datasets:
            print("\n⚠ 警告：未找到任何数据文件！")
            print("请确保已将 Olist 数据集 CSV 文件放置在 data/raw/ 目录下")
            print("\n需要的文件:")
            for name, filename in loader.file_mapping.items():
                print(f"  - {filename}")
            return
        
        print(f"\n✓ 成功加载 {len(datasets)} 个数据集")
        
        # ==================== 第二步：数据预处理 ====================
        print("\n" + "="*70)
        print("第二步：数据预处理")
        print("="*70)
        
        orders = datasets['orders']
        items = datasets['order_items']
        reviews = datasets['reviews']
        customers = datasets['customers']
        
        # 清洗订单数据
        print("\n清洗订单数据...")
        orders_clean = preprocessor.clean_orders(orders)
        
        # 计算 RFM
        print("计算 RFM 指标...")
        rfm = preprocessor.calculate_rfm(orders_clean, items)
        
        # 创建 ML 特征
        print("创建机器学习特征...")
        ml_features = preprocessor.create_ml_features(rfm, reviews, orders_clean)
        
        print("\n✓ 数据预处理完成")
        
        # ==================== 第三步：保存中间结果 ====================
        print("\n" + "="*70)
        print("第三步：保存中间结果")
        print("="*70)
        
        loader.save_processed_data(rfm, 'rfm_analysis', format='csv')
        loader.save_processed_data(ml_features, 'ml_features', format='csv')
        
        print("\n✓ 中间结果已保存")
        
        # ==================== 第四步：生成可视化图表 ====================
        print("\n" + "="*70)
        print("第四步：生成可视化图表")
        print("="*70)
        
        print("\n生成 RFM 分布图...")
        viz.plot_rfm_distribution(rfm)
        
        print("生成客户分群图...")
        viz.plot_customer_segments(rfm)
        
        print("\n✓ 可视化图表生成完成")
        
        # ==================== 第五步：机器学习建模 ====================
        print("\n" + "="*70)
        print("第五步：机器学习建模")
        print("="*70)
        
        # 准备数据
        X, y = trainer.prepare_data(ml_features)
        X_train, X_test, y_train, y_test = trainer.split_data(X, y)
        
        # 训练模型
        print("\n训练模型...")
        models = trainer.train_models(X_train, y_train)
        
        # 评估模型
        print("\n评估模型...")
        results = {}
        for name, model in models.items():
            results[name] = trainer.evaluate_model(model, X_test, y_test, name)
        
        # 获取最佳模型
        best_name, best_model = trainer.get_best_model(results)
        
        # SHAP 解释
        print(f"\n生成 {best_name} 的 SHAP 解释...")
        trainer.explain_with_shap(best_model, X_test, best_name, 
                                 "reports/figures/shap_analysis.png")
        
        print("\n✓ 机器学习建模完成")
        
        # ==================== 第六步：生成报告 ====================
        print("\n" + "="*70)
        print("第六步：生成分析报告")
        print("="*70)
        
        generate_summary_report(rfm, ml_features, results, best_name)
        
        print("\n✓ 分析报告生成完成")
        
        # ==================== 完成 ====================
        print("\n" + "="*70)
        print("🎉 完整分析流程执行完毕！")
        print("="*70)
        print("\n生成的文件:")
        print("  📊 可视化图表: reports/figures/")
        print("  📁 处理后的数据: data/processed/")
        print("  📝 分析报告: reports/")
        print("\n下一步:")
        print("  1. 查看 reports/figures/ 目录下的可视化图表")
        print("  2. 在 PostgreSQL 中运行 SQL 脚本生成聚合数据")
        print("  3. 使用 PowerBI 创建交互式仪表盘")
        print("="*70)
        
    except FileNotFoundError as e:
        print(f"\n❌ 错误：文件未找到 - {e}")
        print("\n请确保已将 Olist 数据集 CSV 文件放置在 data/raw/ 目录下")
    except Exception as e:
        print(f"\n❌ 错误：{e}")
        import traceback
        traceback.print_exc()


def generate_summary_report(rfm, ml_features, results, best_model_name):
    """生成分析摘要报告"""
    
    report_path = "reports/analysis_summary.txt"
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("="*70 + "\n")
        f.write("Olist 巴西电商数据分析 - 摘要报告\n")
        f.write("="*70 + "\n\n")
        
        # 1. 数据概览
        f.write("1. 数据概览\n")
        f.write("-"*70 + "\n")
        f.write(f"   - 总客户数: {len(rfm):,}\n")
        f.write(f"   - 平均消费金额: BRL {rfm['monetary'].mean():.2f}\n")
        f.write(f"   - 平均购买频次: {rfm['frequency'].mean():.1f} 次\n")
        f.write(f"   - 平均最近购买天数: {rfm['recency'].mean():.0f} 天\n\n")
        
        # 2. 客户分群
        f.write("2. 客户分群统计\n")
        f.write("-"*70 + "\n")
        segment_counts = rfm['customer_segment'].value_counts()
        for segment, count in segment_counts.items():
            pct = count / len(rfm) * 100
            revenue = rfm[rfm['customer_segment'] == segment]['monetary'].sum()
            revenue_pct = revenue / rfm['monetary'].sum() * 100
            f.write(f"   - {segment}: {count:,} 人 ({pct:.1f}%), 贡献收入 {revenue_pct:.1f}%\n")
        f.write("\n")
        
        # 3. 模型性能
        f.write("3. 模型性能对比\n")
        f.write("-"*70 + "\n")
        for name, result in results.items():
            f.write(f"   - {name}: AUC = {result['auc_score']:.4f}\n")
        f.write(f"\n   最佳模型: {best_model_name}\n\n")
        
        # 4. 关键洞察
        f.write("4. 关键业务洞察\n")
        f.write("-"*70 + "\n")
        f.write("   a) 高价值客户虽然数量少，但贡献了大部分收入\n")
        f.write("   b) 物流时效对客户满意度有显著影响\n")
        f.write("   c) 购买频次是预测复购的最重要因素之一\n")
        f.write("   d) 评分较高的用户更可能成为高价值客户\n\n")
        
        # 5. 建议
        f.write("5. 运营建议\n")
        f.write("-"*70 + "\n")
        f.write("   a) 针对重要价值客户提供VIP服务和专属优惠\n")
        f.write("   b) 优化物流体系，减少配送延迟\n")
        f.write("   c) 建立会员制度，提升用户粘性\n")
        f.write("   d) 实施个性化推荐系统，提高转化率\n")
        f.write("   e) 定期发送唤醒邮件给潜在客户\n\n")
        
        f.write("="*70 + "\n")
        f.write("报告生成时间: 2026-04-19\n")
        f.write("="*70 + "\n")
    
    print(f"摘要报告已保存至: {report_path}")


if __name__ == "__main__":
    main()
