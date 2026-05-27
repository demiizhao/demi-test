# 俄罗斯方块

使用 Python + tkinter（标准库）编写的经典俄罗斯方块小游戏。

> 说明：当前环境为 Python 3.14，尚无 pygame 预编译包，因此采用 tkinter，无需额外依赖。`venv` 已创建，便于日后添加其他包。

## 环境准备

```bash
cd "/Users/bytedance/Documents/vibe coding 练习/俄罗斯方块"
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt   # 当前无第三方依赖，可跳过
```

## 运行

```bash
cd "/Users/bytedance/Documents/vibe coding 练习/俄罗斯方块"
source venv/bin/activate
python main.py
```

## 操作说明

| 按键 | 功能 |
|------|------|
| ← → / A D | 左右移动 |
| ↑ / W | 顺时针旋转 |
| Z | 逆时针旋转 |
| ↓ / S | 软降（加速下落） |
| 空格 | 硬降（瞬间落底） |
| P | 暂停 / 继续 |
| R | 重新开始 |
| Enter | 游戏结束后重开 |
| Esc | 退出 |
