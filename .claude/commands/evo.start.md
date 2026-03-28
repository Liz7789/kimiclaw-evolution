# Evolution Start

启动KimiClaw自进化过程

## Usage

```bash
evo start [--duration 24h] [--interval 60m] [--budget 5]
```

## Parameters

- `--duration`: 进化时长 (默认: 24h)
- `--interval`: 进化间隔 (默认: 60m)
- `--budget`: 日预算上限$ (默认: 5)

## Example

```bash
# 启动24小时自进化，每小时进化一次
evo start

# 启动48小时，每30分钟进化一次，预算$10
evo start --duration 48h --interval 30m --budget 10
```

## Implementation

```python
scripts/evolution_daemon.py start {{ARGUMENTS}}
```
