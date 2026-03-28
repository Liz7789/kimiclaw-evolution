#!/usr/bin/env python3
"""
KimiClaw Evolution - 自进化主循环
基于HyperAgents思想实现的轻量级自进化框架

Usage:
    python evolution_loop.py --mode continuous --duration 24h
    python evolution_loop.py --mode single --target prompt
"""

import os
import sys
import json
import time
import uuid
import shutil
import hashlib
import sqlite3
import argparse
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('.claw-evolution/evolution.log')
    ]
)
logger = logging.getLogger('EvolutionLoop')


class EvolutionMode(Enum):
    """进化运行模式"""
    CONTINUOUS = "continuous"      # 连续进化
    SCHEDULED = "scheduled"        # 定时进化
    MANUAL = "manual"              # 手动触发
    SINGLE = "single"              # 单次进化


class EvolutionTarget(Enum):
    """进化目标维度"""
    PROMPT = "prompt"              # 系统提示词
    SKILL = "skill"                # Skill配置
    PARAMETER = "parameter"        # 参数调优
    WORKFLOW = "workflow"          # 工作流优化


@dataclass
class TaskMetrics:
    """任务执行指标"""
    task_id: str
    timestamp: str
    skill_used: str
    success: bool
    duration_ms: int
    tokens_input: int
    tokens_output: int
    cost_usd: float
    user_rating: Optional[int] = None
    error_type: Optional[str] = None
    metadata: Dict = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass
class EvolutionCandidate:
    """进化候选版本"""
    version_id: str
    parent_version: str
    mutation_type: str
    system_prompt: str
    skills_config: Dict
    parameters: Dict
    created_at: str
    performance_score: float = 0.0
    test_results: Dict = None
    
    def __post_init__(self):
        if self.test_results is None:
            self.test_results = {}


class MetricsCollector:
    """指标收集器 - Evaluate阶段"""
    
    def __init__(self, db_path: str = ".claw-evolution/metrics/metrics.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        """初始化数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS task_metrics (
                task_id TEXT PRIMARY KEY,
                timestamp TEXT,
                skill_used TEXT,
                success INTEGER,
                duration_ms INTEGER,
                tokens_input INTEGER,
                tokens_output INTEGER,
                cost_usd REAL,
                user_rating INTEGER,
                error_type TEXT,
                metadata TEXT
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS evolution_history (
                version_id TEXT PRIMARY KEY,
                parent_version TEXT,
                mutation_type TEXT,
                performance_score REAL,
                created_at TEXT,
                metadata TEXT
            )
        ''')
        conn.commit()
        conn.close()
    
    def record_task(self, metrics: TaskMetrics):
        """记录任务执行指标"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO task_metrics VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            metrics.task_id,
            metrics.timestamp,
            metrics.skill_used,
            int(metrics.success),
            metrics.duration_ms,
            metrics.tokens_input,
            metrics.tokens_output,
            metrics.cost_usd,
            metrics.user_rating,
            metrics.error_type,
            json.dumps(metrics.metadata)
        ))
        conn.commit()
        conn.close()
        logger.info(f"Recorded task {metrics.task_id}: success={metrics.success}, cost=${metrics.cost_usd:.4f}")
    
    def get_performance_summary(self, hours: int = 24) -> Dict:
        """获取性能摘要"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        since = (datetime.now() - timedelta(hours=hours)).isoformat()
        
        # 基础统计
        cursor.execute('''
            SELECT 
                COUNT(*) as total_tasks,
                SUM(success) as successful_tasks,
                AVG(duration_ms) as avg_duration,
                AVG(cost_usd) as avg_cost,
                AVG(user_rating) as avg_rating,
                SUM(cost_usd) as total_cost
            FROM task_metrics
            WHERE timestamp > ?
        ''', (since,))
        
        row = cursor.fetchone()
        conn.close()
        
        total = row[0] or 0
        successful = row[1] or 0
        
        return {
            'total_tasks': total,
            'success_rate': successful / total if total > 0 else 0,
            'avg_duration_ms': row[2] or 0,
            'avg_cost_usd': row[3] or 0,
            'avg_user_rating': row[4] or 0,
            'total_cost_usd': row[5] or 0,
            'period_hours': hours
        }
    
    def get_common_issues(self, limit: int = 5) -> List[str]:
        """获取常见问题"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT error_type, COUNT(*) as count
            FROM task_metrics
            WHERE success = 0 AND error_type IS NOT NULL
            GROUP BY error_type
            ORDER BY count DESC
            LIMIT ?
        ''', (limit,))
        
        issues = [row[0] for row in cursor.fetchall()]
        conn.close()
        return issues


class Mutator:
    """变异器 - Mutate阶段"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            logger.warning("No API key provided, using mock mutations")
    
    def mutate_prompt(self, current_prompt: str, performance_data: Dict) -> List[str]:
        """
        生成优化的prompt候选版本
        实际实现会调用LLM API，这里提供模拟实现
        """
        candidates = []
        
        # 策略1: 基于成功率的调整
        if performance_data.get('success_rate', 1.0) < 0.9:
            candidates.append(self._add_clarity_instructions(current_prompt))
        
        # 策略2: 基于耗时的调整
        if performance_data.get('avg_duration_ms', 0) > 10000:
            candidates.append(self._add_efficiency_instructions(current_prompt))
        
        # 策略3: 基于用户评分的调整
        if performance_data.get('avg_user_rating', 5) < 4:
            candidates.append(self._add_quality_instructions(current_prompt))
        
        # 策略4: 通用优化
        candidates.append(self._general_optimization(current_prompt))
        
        return candidates[:5]  # 最多5个候选
    
    def _add_clarity_instructions(self, prompt: str) -> str:
        """增加清晰度指导"""
        return prompt + "\n\n[进化添加] 请确保每一步都清晰明确，如果不确定请主动询问。"
    
    def _add_efficiency_instructions(self, prompt: str) -> str:
        """增加效率指导"""
        return prompt + "\n\n[进化添加] 优先考虑高效方案，避免不必要的复杂步骤。"
    
    def _add_quality_instructions(self, prompt: str) -> str:
        """增加质量指导"""
        return prompt + "\n\n[进化添加] 注重输出质量，完成后请自检。"
    
    def _general_optimization(self, prompt: str) -> str:
        """通用优化"""
        # 简单的格式优化示例
        lines = prompt.split('\n')
        optimized = []
        for line in lines:
            if line.strip() and not line.startswith('#'):
                optimized.append(line.strip())
            else:
                optimized.append(line)
        return '\n'.join(optimized)


class Selector:
    """选择器 - Select阶段"""
    
    def __init__(self, metrics_collector: MetricsCollector):
        self.metrics = metrics_collector
    
    def evaluate_candidate(self, candidate: EvolutionCandidate, 
                          test_tasks: List[Dict]) -> float:
        """
        评估候选版本性能
        返回0-1之间的分数
        """
        # 实际实现会在测试集上运行候选版本
        # 这里使用模拟评分
        
        scores = []
        
        # 模拟成功率
        scores.append(0.92)
        
        # 模拟效率
        scores.append(0.85)
        
        # 模拟用户满意度
        scores.append(0.88)
        
        # 模拟成本效率
        scores.append(0.90)
        
        # 加权平均
        weights = [0.4, 0.3, 0.2, 0.1]
        return sum(s * w for s, w in zip(scores, weights))
    
    def select_best(self, candidates: List[EvolutionCandidate], 
                   current_score: float) -> Optional[EvolutionCandidate]:
        """
        选择最优候选版本
        只有显著提升才接受
        """
        if not candidates:
            return None
        
        # 评估所有候选
        for candidate in candidates:
            candidate.performance_score = self.evaluate_candidate(candidate, [])
        
        # 选择最佳
        best = max(candidates, key=lambda c: c.performance_score)
        
        # 检查是否显著提升（>5%）
        if best.performance_score > current_score * 1.05:
            logger.info(f"Selected candidate with score {best.performance_score:.3f} "
                       f"(improvement: {(best.performance_score/current_score - 1)*100:.1f}%)")
            return best
        
        logger.info(f"No significant improvement found. Best: {best.performance_score:.3f}, "
                   f"Current: {current_score:.3f}")
        return None


class Archiver:
    """归档器 - Archive阶段"""
    
    def __init__(self, archive_dir: str = ".claw-evolution/archive"):
        self.archive_dir = Path(archive_dir)
        self.archive_dir.mkdir(parents=True, exist_ok=True)
    
    def save_version(self, candidate: EvolutionCandidate, 
                     lineage: Dict) -> str:
        """
        保存版本到归档
        """
        version_dir = self.archive_dir / candidate.version_id
        version_dir.mkdir(exist_ok=True)
        
        # 保存系统提示词
        with open(version_dir / "system_prompt.md", 'w') as f:
            f.write(candidate.system_prompt)
        
        # 保存配置
        with open(version_dir / "config.json", 'w') as f:
            json.dump({
                'version_id': candidate.version_id,
                'parent_version': candidate.parent_version,
                'mutation_type': candidate.mutation_type,
                'parameters': candidate.parameters,
                'created_at': candidate.created_at,
                'performance_score': candidate.performance_score,
                'test_results': candidate.test_results
            }, f, indent=2)
        
        # 保存skill配置
        skills_dir = version_dir / "skills"
        skills_dir.mkdir(exist_ok=True)
        for skill_name, skill_config in candidate.skills_config.items():
            with open(skills_dir / f"{skill_name}.json", 'w') as f:
                json.dump(skill_config, f, indent=2)
        
        # 更新谱系
        lineage_path = self.archive_dir / "lineage.json"
        with open(lineage_path, 'w') as f:
            json.dump(lineage, f, indent=2)
        
        logger.info(f"Archived version {candidate.version_id}")
        return str(version_dir)
    
    def load_version(self, version_id: str) -> EvolutionCandidate:
        """加载指定版本"""
        version_dir = self.archive_dir / version_id
        
        with open(version_dir / "config.json") as f:
            config = json.load(f)
        
        with open(version_dir / "system_prompt.md") as f:
            system_prompt = f.read()
        
        # 加载skills
        skills_config = {}
        skills_dir = version_dir / "skills"
        if skills_dir.exists():
            for skill_file in skills_dir.glob("*.json"):
                with open(skill_file) as f:
                    skills_config[skill_file.stem] = json.load(f)
        
        return EvolutionCandidate(
            version_id=config['version_id'],
            parent_version=config['parent_version'],
            mutation_type=config['mutation_type'],
            system_prompt=system_prompt,
            skills_config=skills_config,
            parameters=config['parameters'],
            created_at=config['created_at'],
            performance_score=config.get('performance_score', 0),
            test_results=config.get('test_results', {})
        )
    
    def get_current_version(self) -> Optional[str]:
        """获取当前版本ID"""
        current_file = self.archive_dir / "current"
        if current_file.exists():
            return current_file.read_text().strip()
        return None
    
    def set_current_version(self, version_id: str):
        """设置当前版本"""
        current_file = self.archive_dir / "current"
        current_file.write_text(version_id)


class CostGuard:
    """成本守卫 - 预算控制"""
    
    def __init__(self, daily_budget: float = 5.0):
        self.daily_budget = daily_budget
        self.db_path = ".claw-evolution/metrics/metrics.db"
    
    def get_today_cost(self) -> float:
        """获取今日成本"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        today = datetime.now().strftime('%Y-%m-%d')
        cursor.execute('''
            SELECT SUM(cost_usd) FROM task_metrics
            WHERE timestamp LIKE ?
        ''', (f"{today}%",))
        
        result = cursor.fetchone()[0]
        conn.close()
        return result or 0.0
    
    def check_budget(self) -> Tuple[bool, str]:
        """
        检查预算状态
        返回: (是否可继续, 状态消息)
        """
        cost = self.get_today_cost()
        ratio = cost / self.daily_budget
        
        if ratio >= 1.0:
            return False, f"预算已用完: ${cost:.2f}/${self.daily_budget}"
        elif ratio >= 0.95:
            return True, f"警告: 预算即将用完 ({ratio*100:.1f}%)"
        elif ratio >= 0.8:
            return True, f"注意: 预算使用 {ratio*100:.1f}%"
        else:
            return True, f"预算充足: ${cost:.2f}/${self.daily_budget} ({ratio*100:.1f}%)"
    
    def can_run_evolution(self, estimated_cost: float = 0.5) -> bool:
        """检查是否可以运行进化"""
        cost = self.get_today_cost()
        return (cost + estimated_cost) <= self.daily_budget


class EvolutionLoop:
    """
    进化主循环
    实现: Evaluate → Mutate → Select → Archive
    """
    
    def __init__(self, config: Dict = None):
        self.config = config or {}
        
        # 初始化组件
        self.metrics = MetricsCollector()
        self.mutator = Mutator()
        self.selector = Selector(self.metrics)
        self.archiver = Archiver()
        self.cost_guard = CostGuard(
            daily_budget=self.config.get('daily_budget', 5.0)
        )
        
        # 运行状态
        self.running = False
        self.generation = 0
        self.lineage = {'versions': [], 'current': None}
    
    def initialize(self):
        """初始化第一个版本"""
        logger.info("Initializing first version...")
        
        # 创建初始版本
        initial = EvolutionCandidate(
            version_id=f"v1.0.0_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            parent_version="none",
            mutation_type="initialization",
            system_prompt=self._load_default_prompt(),
            skills_config=self._load_default_skills(),
            parameters={'temperature': 0.7, 'max_tokens': 4096},
            created_at=datetime.now().isoformat(),
            performance_score=0.5  # 初始基准
        )
        
        # 归档
        self.archiver.save_version(initial, self.lineage)
        self.archiver.set_current_version(initial.version_id)
        
        self.lineage['versions'].append({
            'version_id': initial.version_id,
            'parent': 'none',
            'score': initial.performance_score,
            'created_at': initial.created_at
        })
        self.lineage['current'] = initial.version_id
        
        logger.info(f"Initialized version {initial.version_id}")
    
    def _load_default_prompt(self) -> str:
        """加载默认系统提示词"""
        return """你是一个 helpful 的AI助手，擅长代码开发和技术任务。

核心能力：
- 代码编写和审查
- Bug修复和调试
- 技术文档撰写
- 项目分析和规划

工作原则：
1. 先理解需求，再动手实现
2. 代码要清晰、可维护
3. 主动解释关键决策
4. 遇到不确定的地方及时询问
"""
    
    def _load_default_skills(self) -> Dict:
        """加载默认skill配置"""
        return {
            'code_review': {
                'enabled': True,
                'priority': 1,
                'triggers': ['code', 'review', 'refactor']
            },
            'debug': {
                'enabled': True,
                'priority': 2,
                'triggers': ['bug', 'error', 'debug']
            },
            'documentation': {
                'enabled': True,
                'priority': 3,
                'triggers': ['doc', 'readme', 'document']
            }
        }
    
    def run_single_evolution(self) -> bool:
        """
        运行单次进化循环
        返回: 是否成功进化
        """
        logger.info(f"=== Evolution Generation {self.generation} ===")
        
        # 1. Evaluate - 评估当前性能
        logger.info("[Evaluate] Collecting performance metrics...")
        performance = self.metrics.get_performance_summary(hours=24)
        logger.info(f"Current performance: {json.dumps(performance, indent=2)}")
        
        # 2. 检查预算
        can_continue, budget_msg = self.cost_guard.check_budget()
        logger.info(f"[Budget] {budget_msg}")
        if not can_continue:
            logger.warning("Budget exhausted, skipping evolution")
            return False
        
        if not self.cost_guard.can_run_evolution():
            logger.warning("Not enough budget for evolution")
            return False
        
        # 3. Mutate - 生成候选版本
        logger.info("[Mutate] Generating candidates...")
        current_version_id = self.archiver.get_current_version()
        current = self.archiver.load_version(current_version_id)
        
        prompt_candidates = self.mutator.mutate_prompt(
            current.system_prompt,
            performance
        )
        
        candidates = []
        for i, prompt in enumerate(prompt_candidates):
            candidate = EvolutionCandidate(
                version_id=f"v1.{self.generation+1}.{i}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                parent_version=current_version_id,
                mutation_type="prompt_optimization",
                system_prompt=prompt,
                skills_config=current.skills_config.copy(),
                parameters=current.parameters.copy(),
                created_at=datetime.now().isoformat()
            )
            candidates.append(candidate)
        
        logger.info(f"Generated {len(candidates)} candidates")
        
        # 4. Select - 选择最优版本
        logger.info("[Select] Evaluating candidates...")
        best = self.selector.select_best(candidates, current.performance_score)
        
        if not best:
            logger.info("No significant improvement found")
            return False
        
        # 5. Archive - 归档新版本
        logger.info("[Archive] Saving new version...")
        
        self.lineage['versions'].append({
            'version_id': best.version_id,
            'parent': best.parent_version,
            'score': best.performance_score,
            'created_at': best.created_at
        })
        self.lineage['current'] = best.version_id
        
        self.archiver.save_version(best, self.lineage)
        self.archiver.set_current_version(best.version_id)
        
        self.generation += 1
        
        logger.info(f"=== Evolution Complete: {best.version_id} ===")
        logger.info(f"Performance: {best.performance_score:.3f}")
        
        return True
    
    def run_continuous(self, duration_hours: float = 24, 
                      interval_minutes: float = 60):
        """
        持续运行进化循环
        
        Args:
            duration_hours: 总运行时长
            interval_minutes: 每次进化间隔
        """
        logger.info(f"Starting continuous evolution for {duration_hours}h "
                   f"with {interval_minutes}min intervals")
        
        self.running = True
        start_time = time.time()
        end_time = start_time + (duration_hours * 3600)
        
        # 初始化（如果没有版本）
        if not self.archiver.get_current_version():
            self.initialize()
        
        evolution_count = 0
        
        while self.running and time.time() < end_time:
            try:
                # 运行单次进化
                success = self.run_single_evolution()
                if success:
                    evolution_count += 1
                
                # 检查预算
                can_continue, budget_msg = self.cost_guard.check_budget()
                if not can_continue:
                    logger.warning("Budget exhausted, stopping evolution")
                    break
                
                # 等待下一次进化
                logger.info(f"Waiting {interval_minutes} minutes until next evolution...")
                time.sleep(interval_minutes * 60)
                
            except KeyboardInterrupt:
                logger.info("Evolution interrupted by user")
                break
            except Exception as e:
                logger.error(f"Error in evolution loop: {e}", exc_info=True)
                time.sleep(60)  # 出错后等待1分钟再继续
        
        elapsed = (time.time() - start_time) / 3600
        logger.info(f"=== Evolution Session Complete ===")
        logger.info(f"Duration: {elapsed:.2f} hours")
        logger.info(f"Evolutions: {evolution_count}")
        logger.info(f"Final version: {self.archiver.get_current_version()}")
    
    def stop(self):
        """停止进化"""
        self.running = False
        logger.info("Evolution stop requested")


def main():
    parser = argparse.ArgumentParser(description='KimiClaw Evolution - 自进化框架')
    parser.add_argument('--mode', type=str, default='continuous',
                       choices=['continuous', 'single', 'init'],
                       help='运行模式')
    parser.add_argument('--duration', type=str, default='24h',
                       help='持续运行时长 (如: 24h, 30m)')
    parser.add_argument('--interval', type=str, default='60m',
                       help='进化间隔 (如: 60m, 1h)')
    parser.add_argument('--budget', type=float, default=5.0,
                       help='日预算上限 ($)')
    
    args = parser.parse_args()
    
    # 解析时长
    duration_hours = 24
    if args.duration.endswith('h'):
        duration_hours = float(args.duration[:-1])
    elif args.duration.endswith('m'):
        duration_hours = float(args.duration[:-1]) / 60
    
    # 解析间隔
    interval_minutes = 60
    if args.interval.endswith('m'):
        interval_minutes = float(args.interval[:-1])
    elif args.interval.endswith('h'):
        interval_minutes = float(args.interval[:-1]) * 60
    
    # 创建进化循环
    config = {'daily_budget': args.budget}
    loop = EvolutionLoop(config)
    
    if args.mode == 'init':
        # 仅初始化
        loop.initialize()
        print("✅ 初始化完成")
        
    elif args.mode == 'single':
        # 单次进化
        if not loop.archiver.get_current_version():
            loop.initialize()
        success = loop.run_single_evolution()
        print(f"{'✅' if success else '❌'} 单次进化{'成功' if success else '未产生改进'}")
        
    elif args.mode == 'continuous':
        # 持续进化
        if not loop.archiver.get_current_version():
            loop.initialize()
        
        print(f"🚀 启动持续进化")
        print(f"   时长: {duration_hours}小时")
        print(f"   间隔: {interval_minutes}分钟")
        print(f"   预算: ${args.budget}/天")
        print(f"   按 Ctrl+C 停止")
        print()
        
        try:
            loop.run_continuous(duration_hours, interval_minutes)
        except KeyboardInterrupt:
            print("\n🛑 进化已停止")


if __name__ == '__main__':
    main()
