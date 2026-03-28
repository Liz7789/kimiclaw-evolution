#!/bin/bash
# KimiClaw Evolution 一键推送到 GitHub

set -e

echo "🚀 KimiClaw Evolution GitHub 推送脚本"
echo ""

# 检查是否已配置远程仓库
if git remote | grep -q "origin"; then
    echo "✅ 远程仓库已配置:"
    git remote -v
    echo ""
    echo "直接推送..."
    git push -u origin main
    echo ""
    echo "🎉 推送完成！"
    echo "📎 仓库地址: $(git remote get-url origin | sed 's/\.git$//' | sed 's/git@github\.com:/https:\/\/github.com\//')"
else
    echo "❌ 尚未配置远程仓库"
    echo ""
    echo "请先在 GitHub 创建仓库:"
    echo "1. 访问 https://github.com/new"
    echo "2. Repository name: kimiclaw-evolution"
    echo "3. 选择 Public"
    echo "4. 不要勾选初始化选项"
    echo ""
    echo "然后运行:"
    echo "  git remote add origin https://github.com/YOUR_USERNAME/kimiclaw-evolution.git"
    echo "  git push -u origin main"
fi
