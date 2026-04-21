"""
模型训练与评估模块
包含机器学习模型训练、评估和解释功能
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Tuple, Dict, Optional
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    classification_report, 
    confusion_matrix, 
    roc_auc_score,
    roc_curve,
    precision_recall_curve
)
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
import xgboost as xgb
import shap
import warnings
warnings.filterwarnings('ignore')


class ModelTrainer:
    """模型训练器类"""
    
    def __init__(self, random_state: int = 42):
        """
        初始化模型训练器
        
        Args:
            random_state: 随机种子
        """
        self.random_state = random_state
        self.models = {}
        self.scaler = StandardScaler()
        self.feature_importance = {}
        
    def prepare_data(
        self, 
        df: pd.DataFrame, 
        target_column: str = 'is_high_value',
        exclude_columns: list = None
    ) -> Tuple[pd.DataFrame, pd.Series]:
        """
        准备训练数据
        
        Args:
            df: 特征 DataFrame
            target_column: 目标变量列名
            exclude_columns: 需要排除的列
            
        Returns:
            X: 特征矩阵
            y: 目标变量
        """
        if exclude_columns is None:
            exclude_columns = ['customer_id', target_column]
        
        # 分离特征和目标
        X = df.drop(columns=[col for col in exclude_columns if col in df.columns])
        y = df[target_column]
        
        # 处理缺失值
        X = X.fillna(X.median())
        
        print(f"特征矩阵形状: {X.shape}")
        print(f"目标变量分布:\n{y.value_counts()}")
        print(f"正样本比例: {y.mean():.2%}")
        
        return X, y
    
    def split_data(
        self, 
        X: pd.DataFrame, 
        y: pd.Series, 
        test_size: float = 0.2
    ) -> Tuple:
        """
        划分训练集和测试集
        
        Args:
            X: 特征矩阵
            y: 目标变量
            test_size: 测试集比例
            
        Returns:
            X_train, X_test, y_train, y_test
        """
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=self.random_state, stratify=y
        )
        
        print(f"训练集: {X_train.shape[0]} 样本")
        print(f"测试集: {X_test.shape[0]} 样本")
        
        return X_train, X_test, y_train, y_test
    
    def train_models(
        self, 
        X_train: pd.DataFrame, 
        y_train: pd.DataFrame
    ) -> Dict:
        """
        训练多个模型
        
        Args:
            X_train: 训练特征
            y_train: 训练标签
            
        Returns:
            训练好的模型字典
        """
        models = {
            'Random Forest': RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=self.random_state,
                n_jobs=-1
            ),
            'Gradient Boosting': GradientBoostingClassifier(
                n_estimators=100,
                max_depth=5,
                learning_rate=0.1,
                random_state=self.random_state
            ),
            'XGBoost': xgb.XGBClassifier(
                n_estimators=100,
                max_depth=6,
                learning_rate=0.1,
                use_label_encoder=False,
                eval_metric='logloss',
                random_state=self.random_state
            )
        }
        
        trained_models = {}
        
        for name, model in models.items():
            print(f"\n训练模型: {name}")
            model.fit(X_train, y_train)
            trained_models[name] = model
            
            # 交叉验证评分
            cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='roc_auc')
            print(f"  CV AUC: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
        
        self.models = trained_models
        return trained_models
    
    def evaluate_model(
        self, 
        model, 
        X_test: pd.DataFrame, 
        y_test: pd.Series,
        model_name: str = "Model"
    ) -> Dict:
        """
        评估模型性能
        
        Args:
            model: 训练好的模型
            X_test: 测试特征
            y_test: 测试标签
            model_name: 模型名称
            
        Returns:
            评估结果字典
        """
        # 预测
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)[:, 1]
        
        # 计算指标
        auc_score = roc_auc_score(y_test, y_pred_proba)
        
        results = {
            'model_name': model_name,
            'auc_score': auc_score,
            'classification_report': classification_report(y_test, y_pred),
            'confusion_matrix': confusion_matrix(y_test, y_pred),
            'y_pred_proba': y_pred_proba
        }
        
        print(f"\n{'='*60}")
        print(f"模型评估: {model_name}")
        print(f"{'='*60}")
        print(f"AUC Score: {auc_score:.4f}")
        print(f"\n分类报告:\n{results['classification_report']}")
        
        return results
    
    def plot_roc_curve(
        self, 
        models_results: Dict, 
        X_test: pd.DataFrame, 
        y_test: pd.Series,
        save_path: Optional[str] = None
    ):
        """
        绘制 ROC 曲线
        
        Args:
            models_results: 模型结果字典
            X_test: 测试特征
            y_test: 测试标签
            save_path: 保存路径
        """
        plt.figure(figsize=(10, 8))
        
        for model_name, result in models_results.items():
            y_pred_proba = result['y_pred_proba']
            fpr, tpr, _ = roc_curve(y_test, y_pred_proba)
            auc_score = result['auc_score']
            
            plt.plot(fpr, tpr, linewidth=2, label=f'{model_name} (AUC = {auc_score:.3f})')
        
        plt.plot([0, 1], [0, 1], 'k--', linewidth=1)
        plt.xlabel('False Positive Rate', fontsize=12)
        plt.ylabel('True Positive Rate', fontsize=12)
        plt.title('ROC Curve Comparison', fontsize=14)
        plt.legend(loc='lower right', fontsize=10)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"ROC 曲线已保存至: {save_path}")
        
        plt.show()
    
    def explain_with_shap(
        self, 
        model, 
        X_test: pd.DataFrame,
        model_name: str = "Model",
        save_path: Optional[str] = None
    ):
        """
        使用 SHAP 解释模型
        
        Args:
            model: 训练好的模型
            X_test: 测试特征
            model_name: 模型名称
            save_path: 保存路径
        """
        print(f"\n生成 SHAP 解释: {model_name}")
        
        # 创建 SHAP explainer
        if hasattr(model, 'feature_names_in_'):
            feature_names = model.feature_names_in_
        else:
            feature_names = X_test.columns.tolist()
        
        explainer = shap.TreeExplainer(model)
        shap_values = explainer.shap_values(X_test)
        
        # Summary Plot
        plt.figure(figsize=(12, 8))
        shap.summary_plot(shap_values, X_test, feature_names=feature_names, show=False)
        plt.title(f'SHAP Summary - {model_name}', fontsize=14)
        plt.tight_layout()
        
        if save_path:
            summary_path = save_path.replace('.png', '_summary.png')
            plt.savefig(summary_path, dpi=300, bbox_inches='tight')
            print(f"SHAP Summary 图已保存至: {summary_path}")
        
        plt.show()
        
        # Feature Importance
        plt.figure(figsize=(10, 6))
        shap.summary_plot(shap_values, X_test, feature_names=feature_names, plot_type="bar", show=False)
        plt.title(f'SHAP Feature Importance - {model_name}', fontsize=14)
        plt.tight_layout()
        
        if save_path:
            importance_path = save_path.replace('.png', '_importance.png')
            plt.savefig(importance_path, dpi=300, bbox_inches='tight')
            print(f"SHAP Feature Importance 图已保存至: {importance_path}")
        
        plt.show()
        
        # 保存特征重要性
        if hasattr(model, 'feature_importances_'):
            importance_df = pd.DataFrame({
                'feature': feature_names,
                'importance': model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            print("\n特征重要性排名:")
            print(importance_df.head(10))
            
            self.feature_importance[model_name] = importance_df
        
        return shap_values
    
    def get_best_model(self, results: Dict) -> Tuple[str, object]:
        """
        获取最佳模型
        
        Args:
            results: 模型评估结果字典
            
        Returns:
            最佳模型名称和模型对象
        """
        best_model_name = max(results, key=lambda k: results[k]['auc_score'])
        best_model = self.models[best_model_name]
        
        print(f"\n最佳模型: {best_model_name} (AUC: {results[best_model_name]['auc_score']:.4f})")
        
        return best_model_name, best_model


if __name__ == "__main__":
    # 测试代码
    from data_loader import DataLoader
    from preprocessing import DataPreprocessor
    
    loader = DataLoader()
    preprocessor = DataPreprocessor()
    trainer = ModelTrainer()
    
    try:
        # 加载和预处理数据
        orders = loader.load_orders()
        items = loader.load_order_items()
        reviews = loader.load_reviews()
        
        orders_clean = preprocessor.clean_orders(orders)
        rfm = preprocessor.calculate_rfm(orders_clean, items)
        ml_features = preprocessor.create_ml_features(rfm, reviews, orders_clean)
        
        # 准备数据
        X, y = trainer.prepare_data(ml_features)
        X_train, X_test, y_train, y_test = trainer.split_data(X, y)
        
        # 训练模型
        models = trainer.train_models(X_train, y_train)
        
        # 评估模型
        results = {}
        for name, model in models.items():
            results[name] = trainer.evaluate_model(model, X_test, y_test, name)
        
        # 获取最佳模型并解释
        best_name, best_model = trainer.get_best_model(results)
        trainer.explain_with_shap(best_model, X_test, best_name, "reports/figures/shap_analysis.png")
        
        print("\n模型训练流程完成！")
        
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()
