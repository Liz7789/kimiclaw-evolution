# KimiClaw Evolution - 自进化AI Agent框架

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

> **让 KimiClaw 具备自我进化能力** - 基于 HyperAgents 思想实现的轻量级自进化框架

## 🎯 核心特性

- **🧬 自进化循环**: 评估 → 变异 → 选择 → 归档，持续优化Agent能力
- **📝 Prompt级进化**: 安全地进化系统提示词，而非直接修改代码
- **💰 成本控制**: 单日$5封顶，智能降级策略
- **🔒 安全沙箱**: 所有进化操作可追溯、可回滚
- **📊 实时监控**: 进化过程可视化，关键指标实时追踪

## 🚀 快速开始

### 1. 克隆仓库

```bash
git clone https://github.com/[你的用户名]/kimiclaw-evolution.git
cd kimiclaw-evolution
```

### 2. 配置环境

```bash
# 安装依赖
pip install -r requirements.txt

# 配置API密钥
cp .env.example .env
# 编辑 .env 文件，填入你的API密钥
```

### 3. 启动24小时自进化

```bash
# 前台运行（测试模式）
python scripts/evolution_loop.py --mode continuous --duration 24h

# 后台守护进程运行（生产模式）
python scripts/evolution_daemon.py start
```

## 📁 项目结构

```
kimiclaw-evolution/
├── specs/                      # Spec-kit规格文档
│   └── 001-kimiclaw-evolution/ # 自进化系统规格
│       ├── spec.md
│       └── plan.md
├── scripts/                    # 核心脚本
│   ├── evolution_loop.py       # 进化主循环
│   ├── evolution_daemon.py     # 守护进程管理
│   ├── skill_optimizer.py      # Skill优化器
│   └── metrics_collector.py    # 指标收集器
├── .claw-evolution/            # 进化运行时数据
│   ├── archive/                # 历史版本归档
│   ├── metrics/                # 性能指标数据
│   └── skills/                 # 可进化的skills
├── .claude/commands/           # Claude Code命令
│   └── evo.*.md               # 进化相关命令
└── docs/                       # 文档
    ├── architecture.md
    └── usage-guide.md
```

## 🧠 自进化原理

### 进化循环

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Evaluate  │───→│   Mutate    │───→│   Select    │───→│   Archive   │
│   (评估)     │    │   (变异)     │    │   (选择)     │    │   (归档)     │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
       ↑                                                      │
       └──────────────────────────────────────────────────────┘
                           (下一代)
```

### 进化维度

1. **系统提示词优化**: 根据任务表现调整Claude的系统提示词
2. **Skill组合优化**: 发现最优的skill组合和调用顺序
3. **工具选择优化**: 学习在何时使用哪个工具最有效
4. **记忆管理优化**: 改进长期记忆的存储和检索策略

## 📊 进化指标

| 指标 | 说明 | 目标 |
|------|------|------|
| **任务成功率** | 完成任务的比例 | > 90% |
| **平均耗时** | 完成任务的平均时间 | 持续下降 |
| **用户满意度** | 基于反馈的评分 | > 4.5/5 |
| **成本效率** | 每任务平均成本 | 持续优化 |
| **进化收益** | 新版本vs旧版本提升 | > 5% |

## 🛡️ 安全机制

- **版本控制**: 所有进化版本Git管理，可随时回滚
- **A/B测试**: 新版本先小流量测试，稳定后全量
- **熔断机制**: 性能下降自动回退到上一个稳定版本
- **人工审核**: 关键进化节点可配置人工确认

## 📝 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

## 🙏 致谢

- 受 [HyperAgents](https://github.com/facebookresearch/HyperAgents) 启发
- 基于 [OpenClaw](https://openclaw.io) 架构设计
- 使用 [Spec-Kit](https://github.com/spec-kit/spec-kit) 规范
