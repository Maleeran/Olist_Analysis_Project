"""
项目结构树生成脚本
生成可视化的项目目录结构
"""

import os
from pathlib import Path


def generate_tree(startpath: str = ".", output_file: str = "PROJECT_STRUCTURE.txt"):
    """
    生成项目目录结构树
    
    Args:
        startpath: 起始路径
        output_file: 输出文件名
    """
    
    tree_lines = []
    
    def add_to_tree(path, prefix="", is_last=True):
        """递归添加目录结构"""
        # 获取当前目录/文件名称
        name = os.path.basename(path)
        
        # 跳过某些目录和文件
        skip_dirs = {'__pycache__', '.git', 'venv', 'env', '.vscode', '.idea'}
        skip_files = {'.DS_Store', 'Thumbs.db'}
        
        if name in skip_dirs or name in skip_files:
            return
        
        # 添加当前项
        connector = "└── " if is_last else "├── "
        tree_lines.append(f"{prefix}{connector}{name}")
        
        # 如果是目录，递归处理子项
        if os.path.isdir(path):
            extension = "    " if is_last else "│   "
            
            try:
                items = sorted(os.listdir(path))
                # 过滤掉要跳过的项
                items = [item for item in items if item not in skip_dirs and item not in skip_files]
                
                for i, item in enumerate(items):
                    item_path = os.path.join(path, item)
                    is_last_item = (i == len(items) - 1)
                    add_to_tree(item_path, prefix + extension, is_last_item)
            except PermissionError:
                pass
    
    # 开始生成
    print("正在生成项目结构树...")
    add_to_tree(startpath)
    
    # 写入文件
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("Olist E-Commerce Analysis Project\n")
        f.write("=" * 50 + "\n\n")
        f.write('\n'.join(tree_lines))
        f.write("\n")
    
    print(f"✓ 项目结构树已保存至: {output_file}")
    
    # 同时打印到控制台
    print("\n项目结构预览:\n")
    print('\n'.join(tree_lines[:50]))  # 只显示前50行
    if len(tree_lines) > 50:
        print(f"... 还有 {len(tree_lines) - 50} 行")


if __name__ == "__main__":
    project_root = Path(__file__).parent
    generate_tree(str(project_root), str(project_root / "PROJECT_STRUCTURE.txt"))
