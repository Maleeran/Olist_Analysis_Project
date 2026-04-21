# 许可证与贡献指南

## 📄 许可证

本项目采用 **MIT License** 开源协议。

### 简要说明

✅ **你可以**:
- 商业使用
- 修改代码
- 分发代码
- 私人使用

❌ **你不能**:
- 追究作者责任
- 要求担保

📝 **你必须**:
- 保留版权声明
- 包含许可证副本

完整许可证文本请见 [LICENSE](LICENSE) 文件。

---

## 🤝 贡献指南

欢迎贡献代码、报告问题或提出改进建议！

### 贡献流程

#### 1. Fork 仓库
点击 GitHub 页面右上角的 "Fork" 按钮

#### 2. 克隆到本地
```bash
git clone https://github.com/YOUR_USERNAME/Olist_Analysis_Project.git
cd Olist_Analysis_Project
```

#### 3. 创建分支
```bash
git checkout -b feature/your-feature-name
# 或
git checkout -b fix/issue-description
```

#### 4. 进行修改
- 保持代码风格一致
- 添加必要的注释
- 更新相关文档

#### 5. 测试
```bash
python main.py
# 确保所有功能正常运行
```

#### 6. 提交更改
```bash
git add .
git commit -m "feat: add new feature description"
# 或
git commit -m "fix: resolve issue description"
```

**Commit 消息规范**:
- `feat:` 新功能
- `fix:` 修复 bug
- `docs:` 文档更新
- `style:` 代码格式调整
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建过程或辅助工具变动

#### 7. 推送到远程
```bash
git push origin feature/your-feature-name
```

#### 8. 创建 Pull Request
- 访问你的 Fork 仓库
- 点击 "Compare & pull request"
- 填写 PR 描述
- 等待审核

---

## 📋 贡献类型

### 1. 代码贡献
- 修复 Bug
- 添加新功能
- 性能优化
- 代码重构

### 2. 文档贡献
- 修正拼写错误
- 补充缺失文档
- 改进示例代码
- 翻译文档

### 3. 问题报告
- 发现 Bug
- 提出功能建议
- 文档不清楚的地方
- 兼容性问题

### 4. 代码审查
- Review 他人的 PR
- 提供建设性意见
- 帮助测试新功能

---

## 🎨 代码规范

### Python 代码风格

遵循 [PEP 8](https://www.python.org/dev/peps/pep-0008/) 规范：

```python
# ✅ 好的写法
def calculate_rfm(df: pd.DataFrame) -> pd.DataFrame:
    """计算 RFM 指标
    
    Args:
        df: 订单数据 DataFrame
        
    Returns:
        包含 RFM 指标的 DataFrame
    """
    result = df.groupby('customer_id').agg(
        recency=('date', 'max'),
        frequency=('order_id', 'count')
    )
    return result

# ❌ 不好的写法
def calc(x):
    r=x.groupby('id').agg({'date':'max'})
    return r
```

### 命名规范

- **变量/函数**: snake_case (`calculate_rfm`)
- **类名**: PascalCase (`DataLoader`)
- **常量**: UPPER_CASE (`MAX_RETRIES`)
- **私有方法**: 前导下划线 (`_internal_method`)

### 文档字符串

所有公共函数和类必须有文档字符串：

```python
class ModelTrainer:
    """模型训练器类
    
    支持多种机器学习模型的训练、评估和解释。
    
    Attributes:
        random_state: 随机种子
        models: 训练好的模型字典
    """
```

---

## 🧪 测试要求

### 单元测试

为新功能编写单元测试：

```python
# tests/test_preprocessing.py
import unittest
from src.preprocessing import DataPreprocessor

class TestPreprocessor(unittest.TestCase):
    
    def test_clean_orders(self):
        """测试订单清洗功能"""
        df = pd.DataFrame({...})
        result = DataPreprocessor.clean_orders(df)
        self.assertEqual(len(result), expected_length)
        
    def test_calculate_rfm(self):
        """测试 RFM 计算"""
        # 测试逻辑
        pass

if __name__ == '__main__':
    unittest.main()
```

### 运行测试

```bash
python -m pytest tests/ -v
```

---

## 📝 Issue 模板

### Bug 报告

```markdown
**描述问题**
清晰简洁地描述 bug 是什么。

**复现步骤**
1. 执行命令 '...'
2. 点击 '....'
3. 出现错误 '....'

**预期行为**
清晰简洁地描述你期望发生的事情。

**截图**
如果适用，添加截图以帮助解释问题。

**环境信息**
- OS: [e.g. Windows 10]
- Python: [e.g. 3.8.0]
- 依赖版本: [e.g. pandas 1.3.0]

**其他信息**
添加任何其他关于问题的上下文。
```

### 功能请求

```markdown
**功能描述**
清晰简洁地描述你想要的功能。

**使用场景**
描述这个功能能解决什么问题。

**解决方案**
如果你想到了解决方案，请描述出来。

**替代方案**
描述你考虑过的替代解决方案。

**其他信息**
添加任何其他上下文或截图。
```

---

## 🔍 Code Review 标准

提交 PR 后，维护者会检查以下方面：

### 代码质量
- [ ] 代码是否清晰易读
- [ ] 是否有必要的注释
- [ ] 是否遵循代码规范
- [ ] 是否有冗余代码

### 功能完整性
- [ ] 新功能是否按预期工作
- [ ] 是否破坏了现有功能
- [ ] 边界情况是否处理

### 测试覆盖
- [ ] 是否添加了单元测试
- [ ] 测试是否通过
- [ ] 覆盖率是否下降

### 文档更新
- [ ] README 是否需要更新
- [ ] 函数文档是否完整
- [ ] 示例代码是否正确

---

## 🌟 成为贡献者

### 贡献者权益
- 名字出现在 CONTRIBUTORS.md
- 获得项目徽章
- 参与项目决策讨论

### 如何成为核心贡献者
1. 持续贡献高质量代码
2. 积极帮助其他贡献者
3. 参与项目规划和设计
4. 维护项目文档

---

## 📞 联系方式

- **Issues**: [GitHub Issues](https://github.com/yourusername/Olist_Analysis_Project/issues)
- **Email**: your.email@example.com
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/Olist_Analysis_Project/discussions)

---

## 🙏 致谢

感谢所有为这个项目做出贡献的人！

### 核心贡献者
- Your Name - 项目发起人和维护者

### 特别感谢
- Olist 公司提供公开数据集
- Kaggle 社区
- 所有开源库的作者们

---

## 📊 贡献统计

![Contributors](https://contrib.rocks/image?repo=yourusername/Olist_Analysis_Project)

---

**让我们一起打造更好的数据分析项目！** 🚀
