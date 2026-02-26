import os
import sys
from pathlib import Path

# 1. 配置忽略名单
IGNORE_DIRS = {'.git', '__pycache__', '.venv', 'venv', 'node_modules', '.idea', '.vscode', 'dist', 'build', 'unpackage'}
IGNORE_FILES = {'.DS_Store', 'package-lock.json', 'yarn.lock', 'project_context.md'}
# 2. 常见的文本文件后缀
TEXT_EXTENSIONS = {'.py', '.js', '.ts', '.c', '.cpp', '.h', '.java', '.go', '.html', '.css', '.vue', '.md', '.json', '.yaml', '.yml', '.txt', '.ini', '.conf', '.sql'}

def get_tree_structure(path, root_path, prefix=""):
    """递归生成目录树"""
    tree_text = ""
    try:
        # 过滤掉隐藏文件和忽略目录
        items = sorted([p for p in path.iterdir() if p.name not in IGNORE_DIRS and p.name not in IGNORE_FILES])
    except Exception:
        return ""

    for i, item in enumerate(items):
        is_last = (i == len(items) - 1)
        connector = "└── " if is_last else "├── "
        tree_text += f"{prefix}{connector}{item.name}\n"
        if item.is_dir():
            new_prefix = prefix + ("    " if is_last else "│   ")
            tree_text += get_tree_structure(item, root_path, new_prefix)
    return tree_text

def is_text_file(file_path):
    """通过后缀和二进制检测判断是否为文本"""
    if file_path.suffix.lower() in TEXT_EXTENSIONS:
        return True
    try:
        with open(file_path, 'rb') as f:
            return b'\x00' not in f.read(1024)
    except:
        return False

def main():
    # 获取路径
    if len(sys.argv) > 1:
        input_path = sys.argv[1]
    else:
        input_path = input("请输入项目文件夹路径: ").strip().strip('"').strip("'")
    
    source_dir = Path(input_path).absolute()
    if not source_dir.exists():
        print(f"❌ 找不到路径: {source_dir}")
        return

    # 输出文件放在当前脚本运行的目录下
    output_path = Path.cwd() / "project_context.md"
    
    print(f"📂 正在处理项目: {source_dir}")
    print(f"📝 结果将保存至: {output_path}")

    try:
        with open(output_path, 'w', encoding='utf-8') as md:
            # 第一部分：项目树
            md.write(f"# Project Structure: {source_dir.name}\n\n")
            md.write("## 1. Directory Tree\n```text\n")
            md.write(f"{source_dir.name}/\n")
            md.write(get_tree_structure(source_dir, source_dir))
            md.write("```\n\n---\n\n")
            
            # 第二部分：代码内容
            md.write("## 2. Source Code\n\n")
            file_count = 0
            
            for file_path in source_dir.rglob('*'):
                # 排除忽略目录和非文本文件
                if any(part in IGNORE_DIRS for part in file_path.parts): continue
                if file_path.is_file() and file_path.name not in IGNORE_FILES and is_text_file(file_path):
                    
                    # 【核心修复点】计算相对路径，如果跨盘符则显示绝对路径
                    try:
                        rel_path = file_path.relative_to(source_dir)
                    except ValueError:
                        rel_path = file_path
                    
                    print(f"  > 读取: {rel_path}")
                    
                    md.write(f"### File: {rel_path}\n")
                    # 根据后缀判断代码块语言
                    lang = file_path.suffix.lstrip('.')
                    md.write(f"```{lang}\n")
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                            md.write(f.read())
                            
                    except Exception as e:
                        md.write(f"// Error reading file: {e}")
                    md.write("\n```\n\n")
                    file_count += 1

        print(f"\n✅ 完成！共整理了 {file_count} 个文件。")
        
    except Exception as e:
        print(f"❌ 运行失败: {e}")

if __name__ == "__main__":
    main()