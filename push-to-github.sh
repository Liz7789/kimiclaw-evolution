#!/bin/bash
# KimiClaw Evolution 推送到GitHub脚本
# 用法: ./push-to-github.sh YOUR_GITHUB_TOKEN YOUR_USERNAME

set -e

TOKEN=$1
USERNAME=$2
REPO_NAME="kimiclaw-evolution"

if [ -z "$TOKEN" ] || [ -z "$USERNAME" ]; then
    echo "❌ 使用方法: ./push-to-github.sh YOUR_GITHUB_TOKEN YOUR_USERNAME"
    echo ""
    echo "获取GitHub Token步骤:"
    echo "1. 访问 https://github.com/settings/tokens"
    echo "2. 点击 'Generate new token (classic)'"
    echo "3. 勾选 'repo' 权限"
    echo "4. 生成后复制token"
    exit 1
fi

echo "🚀 开始推送到GitHub..."
echo "   仓库: $USERNAME/$REPO_NAME"
echo ""

# 检查远程仓库是否存在
echo "🔍 检查远程仓库..."
if git ls-remote "https://$TOKEN@github.com/$USERNAME/$REPO_NAME.git" HEAD >/dev/null 2>&1; then
    echo "   ✅ 远程仓库已存在"
else
    echo "   ⚠️  远程仓库不存在，正在创建..."
    
    # 使用GitHub API创建仓库
    curl -s -X POST \
        -H "Authorization: token $TOKEN" \
        -H "Accept: application/vnd.github.v3+json" \
        https://api.github.com/user/repos \
        -d "{\"name\":\"$REPO_NAME\",\"description\":\"让KimiClaw具备自我进化能力的轻量级框架 - 基于HyperAgents思想实现\",\"private\":false}" \
        > /dev/null
    
    echo "   ✅ 仓库创建成功"
    sleep 2
fi

# 配置远程仓库
echo ""
echo "🔗 配置远程仓库..."
if git remote | grep -q "origin"; then
    git remote remove origin
fi
git remote add origin "https://$TOKEN@github.com/$USERNAME/$REPO_NAME.git"
echo "   ✅ 远程仓库配置完成"

# 推送代码
echo ""
echo "📤 推送代码到GitHub..."
git push -u origin main --force
echo "   ✅ 代码推送成功"

# 清理token（从git配置中移除）
echo ""
echo "🧹 清理安全信息..."
git remote remove origin
git remote add origin "https://github.com/$USERNAME/$REPO_NAME.git"
echo "   ✅ 已移除token from remote URL"

echo ""
echo "🎉 推送完成！"
echo ""
echo "📎 仓库地址: https://github.com/$USERNAME/$REPO_NAME"
echo ""
echo "💡 后续使用（无需token）:"
echo "   git push origin main"
