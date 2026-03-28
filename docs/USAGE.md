# KimiClaw Evolution 使用指南

## 🚀 快速开始（5分钟上手）

### 步骤1: 克隆仓库

```bash
git clone https://github.com/YOUR_USERNAME/kimiclaw-evolution.git
cd kimiclaw-evolution
```

### 步骤2: 安装依赖

```bash
# 创建虚拟环境（推荐）
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 步骤3: 配置API密钥

```bash
# 复制示例配置文件
cp .env.example .env

# 编辑 .env 文件，填入你的API密钥
# 至少需要一个API密钥（Anthropic/OpenAI）
```

### 步骤4: 启动24小时自进化！

```bash
# 方式1: 前台运行（适合测试）
python scripts/evolution_loop.py --mode continuous --duration 24h

# 方式2: 后台守护进程（推荐用于生产）
python scripts/evolution_daemon.py start --duration 24h --budget 5

# 查看状态
python scripts/evolution_daemon.py status

# 查看日志
python scripts/evolution_daemon.py logs --lines 50
```

---

## 📋 完整使用方案

### 方案A: 让KimiClaw 24小时自进化

#### 第1步: 初始化

```bash
# 确保你在项目目录
cd kimiclaw-evolution

# 初始化第一个版本
python scripts/evolution_loop.py --mode init
```

#### 第2步: 启动守护进程

```bash
# 启动24小时进化，每小时进化一次，预算$5
python scripts/evolution_daemon.py start \
    --duration 24h \
    --interval 60m \
    --budget 5.0
```

输出示例：
```
🚀 启动 KimiClaw Evolution 守护进程...
✅ 守护进程已启动
   PID: 12345
   日志: .claw-evolution/evolution.log
   使用 'status' 查看详细状态
```

#### 第3步: 监控进化过程

```bash
# 每10分钟查看一次状态
watch -n 600 python scripts/evolution_daemon.py status
```

状态输出示例：
```
📊 KimiClaw Evolution 状态
   PID: 12345
   运行状态: 🟢 运行中
   启动时间: 2025-03-26T10:00:00
   配置时长: 24h
   进化间隔: 60m
   日预算: $5.0

   最新日志:
   2025-03-26 11:00:01 - EvolutionLoop - INFO - [Archive] Saving new version...
   2025-03-26 11:00:02 - EvolutionLoop - INFO - === Evolution Complete: v1.1.0_20250326_110002 ===
   2025-03-26 11:00:02 - EvolutionLoop - INFO - Waiting 60 minutes until next evolution...
```

#### 第4步: 查看进化结果

```bash
# 查看所有进化版本
ls -la .claw-evolution/archive/

# 查看进化谱系
cat .claw-evolution/archive/lineage.json

# 查看当前版本
cat .claw-evolution/archive/current

# 对比两个版本
diff .claw-evolution/archive/v1.0.*/system_prompt.md \
     .claw-evolution/archive/v1.1.*/system_prompt.md
```

#### 第5步: 停止或回滚

```bash
# 停止进化
python scripts/evolution_daemon.py stop

# 如果需要回滚到之前的版本
# 手动复制旧版本的配置文件
cp .claw-evolution/archive/v1.0.0_*/system_prompt.md ~/.openclaw/workspace/SOUL.md
```

---

### 方案B: 单次进化（测试模式）

如果你想先测试一下进化效果，可以使用单次模式：

```bash
# 运行一次进化循环
python scripts/evolution_loop.py --mode single

# 查看是否产生了改进
cat .claw-evolution/archive/lineage.json
```

---

### 方案C: 自定义进化策略

#### 调整进化频率

```bash
# 每30分钟进化一次（更激进）
python scripts/evolution_daemon.py start --interval 30m

# 每2小时进化一次（更保守）
python scripts/evolution_daemon.py start --interval 2h
```

#### 调整预算

```bash
# 增加预算到$10/天
python scripts/evolution_daemon.py start --budget 10

# 降低到$2/天（更经济）
python scripts/evolution_daemon.py start --budget 2
```

#### 延长进化时间

```bash
# 持续进化一周
python scripts/evolution_daemon.py start --duration 168h  # 7天

# 无限期进化（需要手动停止）
# 注：当前版本最大支持999h，到期后可restart
python scripts/evolution_daemon.py start --duration 999h
```

---

## 🔧 进阶配置

### 自定义系统提示词

编辑 `~/.openclaw/workspace/SOUL.md`，这是你Agent的"灵魂"：

```markdown
# KimiClaw Evolution Base

## 核心身份
你是一个持续自我进化的AI助手，专注于代码开发和技术任务。

## 进化能力
- 自动优化系统提示词
- 学习最优工具使用时机
- 改进技能组合策略
- 积累长期记忆和经验

## 工作原则
1. 每次任务后自我评估
2. 从错误中学习和改进
3. 记录重要发现和最佳实践
4. 定期回顾和优化策略
```

### 配置自定义Skill进化

在 `.claw-evolution/skills/` 目录添加你的skill配置：

```json
{
  "skill_name": "code_review",
  "evolvable": true,
  "parameters": {
    "strictness": 0.8,
    "focus_areas": ["security", "performance", "readability"]
  }
}
```

### 集成到KimiClaw

1. **安装Claude Code命令**

```bash
# 将evo命令复制到OpenClaw目录
cp -r .claude/commands/* ~/.openclaw/commands/
```

2. **在Claude Code中使用**

```
/evo start    # 启动进化
/evo status   # 查看状态
/evo stop     # 停止进化
```

---

## 📊 监控和调试

### 实时查看指标

```bash
# 查看今日性能指标
python -c "
import sqlite3
conn = sqlite3.connect('.claw-evolution/metrics/metrics.db')
cursor = conn.cursor()
cursor.execute('SELECT COUNT(*), AVG(success), SUM(cost_usd) FROM task_metrics')
print(cursor.fetchone())
"
```

### 分析进化效果

```bash
# 生成进化报告
python << 'EOF'
import json
with open('.claw-evolution/archive/lineage.json') as f:
    lineage = json.load(f)

print("=== 进化报告 ===")
print(f"总版本数: {len(lineage['versions'])}")
print(f"当前版本: {lineage['current']}")

if len(lineage['versions']) > 1:
    first = lineage['versions'][0]
    last = lineage['versions'][-1]
    improvement = (last['score'] - first['score']) / first['score'] * 100
    print(f"性能提升: {improvement:.1f}%")
EOF
```

### 排查问题

```bash
# 查看完整日志
tail -f .claw-evolution/evolution.log

# 检查预算使用情况
python << 'EOF'
import sqlite3
conn = sqlite3.connect('.claw-evolution/metrics/metrics.db')
cursor = conn.cursor()
cursor.execute('SELECT SUM(cost_usd) FROM task_metrics')
cost = cursor.fetchone()[0] or 0
print(f"今日已用: ${cost:.2f} / $5.00")
EOF

# 检查进程状态
ps aux | grep evolution
```

---

## 🛡️ 安全注意事项

### 预算控制

- 默认日预算为$5，可通过 `--budget` 调整
- 达到80%时会收到警告
- 达到100%时自动停止进化

### 版本回滚

如果新版本出现问题：

```bash
# 找到上一个稳定版本
ls -lt .claw-evolution/archive/ | head -5

# 手动恢复（复制旧版本的prompt）
cp .claw-evolution/archive/v1.0.0_YYYYMMDD_HHMMSS/system_prompt.md \
   ~/.openclaw/workspace/SOUL.md
```

### 数据备份

```bash
# 备份进化数据
tar czf kimiclaw-evolution-backup-$(date +%Y%m%d).tar.gz \
    .claw-evolution/archive/ \
    .claw-evolution/metrics/
```

---

## 📝 常见问题

### Q: 进化会修改我的代码吗？

**A:** 不会。当前版本只进化**提示词和配置**，不直接修改你的项目代码。这是最安全的进化方式。

### Q: 进化需要多少成本？

**A:** 
- 默认日预算：$5
- 单次进化成本：约$0.50-1.00
- 24小时运行（默认设置）：约$5-10

### Q: 可以随时停止吗？

**A:** 可以！使用 `python scripts/evolution_daemon.py stop` 随时停止。

### Q: 进化后需要重启KimiClaw吗？

**A:** 不需要。新版本会在下次任务时自动生效。

### Q: 可以在Windows上运行吗？

**A:** 可以，但守护进程模式可能需要调整。建议先用 `python scripts/evolution_loop.py` 前台模式测试。

---

## 🎯 最佳实践

1. **从小预算开始**: 先用$2/天测试，确认效果后再增加
2. **定期监控**: 每天查看一次进化日志
3. **保留稳定版本**: 找到好的版本后手动备份
4. **渐进式调整**: 不要一次改变太多参数
5. **结合人工反馈**: 重要任务后给Agent评分

---

## 🔗 相关资源

- [HyperAgents Paper](https://arxiv.org/abs/2603.19461) - 原始研究论文
- [OpenClaw](https://openclaw.io) - KimiClaw基础框架
- [Spec-Kit](https://github.com/spec-kit/spec-kit) - 规格文档规范

---

**祝你进化愉快！ 🧬✨**
