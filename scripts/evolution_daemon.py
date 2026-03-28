#!/usr/bin/env python3
"""
KimiClaw Evolution 守护进程管理器
支持后台运行、自动重启、状态监控
"""

import os
import sys
import json
import time
import signal
import subprocess
import argparse
from pathlib import Path
from datetime import datetime

PID_FILE = ".claw-evolution/evolution.pid"
STATUS_FILE = ".claw-evolution/evolution.status"
LOG_FILE = ".claw-evolution/evolution.log"


def get_pid() -> int:
    """获取当前运行的进化进程PID"""
    if os.path.exists(PID_FILE):
        try:
            with open(PID_FILE) as f:
                return int(f.read().strip())
        except:
            pass
    return None


def is_running(pid: int) -> bool:
    """检查进程是否正在运行"""
    if not pid:
        return False
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def start_daemon(duration: str = "24h", interval: str = "60m", budget: float = 5.0):
    """启动守护进程"""
    # 检查是否已在运行
    pid = get_pid()
    if pid and is_running(pid):
        print(f"❌ 进化进程已在运行 (PID: {pid})")
        print(f"   使用 'status' 查看状态，或使用 'restart' 重启")
        return False
    
    print("🚀 启动 KimiClaw Evolution 守护进程...")
    
    # 准备启动参数
    cmd = [
        sys.executable,
        "scripts/evolution_loop.py",
        "--mode", "continuous",
        "--duration", duration,
        "--interval", interval,
        "--budget", str(budget)
    ]
    
    # 在后台启动
    try:
        # Unix/Linux/Mac
        process = subprocess.Popen(
            cmd,
            stdout=open(LOG_FILE, 'a'),
            stderr=subprocess.STDOUT,
            start_new_session=True
        )
    except AttributeError:
        # Windows
        process = subprocess.Popen(
            cmd,
            stdout=open(LOG_FILE, 'a'),
            stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
        )
    
    # 保存PID
    with open(PID_FILE, 'w') as f:
        f.write(str(process.pid))
    
    # 保存状态
    status = {
        'pid': process.pid,
        'started_at': datetime.now().isoformat(),
        'duration': duration,
        'interval': interval,
        'budget': budget,
        'status': 'running'
    }
    with open(STATUS_FILE, 'w') as f:
        json.dump(status, f, indent=2)
    
    print(f"✅ 守护进程已启动")
    print(f"   PID: {process.pid}")
    print(f"   日志: {LOG_FILE}")
    print(f"   使用 'status' 查看详细状态")
    
    return True


def stop_daemon():
    """停止守护进程"""
    pid = get_pid()
    
    if not pid:
        print("❌ 没有找到运行中的进化进程")
        return False
    
    if not is_running(pid):
        print(f"⚠️  进程 (PID: {pid}) 已经停止")
        os.remove(PID_FILE)
        return False
    
    print(f"🛑 正在停止进化进程 (PID: {pid})...")
    
    try:
        # 先尝试优雅终止
        os.kill(pid, signal.SIGTERM)
        
        # 等待最多5秒
        for _ in range(5):
            time.sleep(1)
            if not is_running(pid):
                break
        
        # 如果还在运行，强制终止
        if is_running(pid):
            os.kill(pid, signal.SIGKILL)
            print("⚠️  强制终止进程")
        
        # 清理文件
        if os.path.exists(PID_FILE):
            os.remove(PID_FILE)
        
        # 更新状态
        if os.path.exists(STATUS_FILE):
            with open(STATUS_FILE) as f:
                status = json.load(f)
            status['status'] = 'stopped'
            status['stopped_at'] = datetime.now().isoformat()
            with open(STATUS_FILE, 'w') as f:
                json.dump(status, f, indent=2)
        
        print("✅ 进化进程已停止")
        return True
        
    except Exception as e:
        print(f"❌ 停止进程时出错: {e}")
        return False


def get_status():
    """获取进化进程状态"""
    pid = get_pid()
    
    if not pid:
        print("📊 KimiClaw Evolution 状态")
        print("   状态: 未运行")
        print("   使用 'start' 启动进化")
        return
    
    running = is_running(pid)
    
    print("📊 KimiClaw Evolution 状态")
    print(f"   PID: {pid}")
    print(f"   运行状态: {'🟢 运行中' if running else '🔴 已停止'}")
    
    # 读取详细状态
    if os.path.exists(STATUS_FILE):
        with open(STATUS_FILE) as f:
            status = json.load(f)
        
        print(f"   启动时间: {status.get('started_at', 'Unknown')}")
        print(f"   配置时长: {status.get('duration', 'Unknown')}")
        print(f"   进化间隔: {status.get('interval', 'Unknown')}")
        print(f"   日预算: ${status.get('budget', 'Unknown')}")
    
    # 读取最新日志
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, 'r') as f:
                lines = f.readlines()
                if lines:
                    print(f"\n   最新日志 (最后3行):")
                    for line in lines[-3:]:
                        print(f"   {line.strip()}")
        except:
            pass
    
    if running:
        print(f"\n💡 提示: 使用 'stop' 停止，'restart' 重启")


def restart_daemon(duration: str = "24h", interval: str = "60m", budget: float = 5.0):
    """重启守护进程"""
    print("🔄 重启 KimiClaw Evolution...")
    stop_daemon()
    time.sleep(2)
    start_daemon(duration, interval, budget)


def tail_logs(lines: int = 20):
    """查看日志"""
    if not os.path.exists(LOG_FILE):
        print("❌ 日志文件不存在")
        return
    
    try:
        with open(LOG_FILE, 'r') as f:
            all_lines = f.readlines()
            print(f"📜 最近 {lines} 行日志:\n")
            for line in all_lines[-lines:]:
                print(line.rstrip())
    except Exception as e:
        print(f"❌ 读取日志失败: {e}")


def main():
    parser = argparse.ArgumentParser(
        description='KimiClaw Evolution 守护进程管理器',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  python evolution_daemon.py start           # 启动24小时进化
  python evolution_daemon.py start --duration 48h --budget 10  # 48小时，$10预算
  python evolution_daemon.py status          # 查看状态
  python evolution_daemon.py stop            # 停止进化
  python evolution_daemon.py restart         # 重启进化
  python evolution_daemon.py logs            # 查看日志
        '''
    )
    
    parser.add_argument('action', choices=[
        'start', 'stop', 'restart', 'status', 'logs'
    ], help='操作命令')
    
    parser.add_argument('--duration', type=str, default='24h',
                       help='进化时长 (默认: 24h)')
    parser.add_argument('--interval', type=str, default='60m',
                       help='进化间隔 (默认: 60m)')
    parser.add_argument('--budget', type=float, default=5.0,
                       help='日预算上限 (默认: $5)')
    parser.add_argument('--lines', type=int, default=20,
                       help='查看日志行数 (默认: 20)')
    
    args = parser.parse_args()
    
    # 确保目录存在
    os.makedirs(".claw-evolution", exist_ok=True)
    
    if args.action == 'start':
        start_daemon(args.duration, args.interval, args.budget)
    elif args.action == 'stop':
        stop_daemon()
    elif args.action == 'restart':
        restart_daemon(args.duration, args.interval, args.budget)
    elif args.action == 'status':
        get_status()
    elif args.action == 'logs':
        tail_logs(args.lines)


if __name__ == '__main__':
    main()
