# NetSpeedTray

Windows 任务栏网速监控工具 - 在系统托盘区域直接显示实时网速数字，**像系统时间一样一目了然**。

## 效果说明

运行后，Windows 任务栏右下角系统托盘区域会显示一个网速数字图标，格式为 `下载速度(上传速度)`：

| 显示 | 含义 |
|------|------|
| `0(0)` | 无网络活动 |
| `1.2k(0.3k)` | 下载 1.2KB/s，上传 0.3KB/s |
| `5.6M(1.2M)` | 下载 5.6MB/s，上传 1.2MB/s |
| `23(15)` | 下载 23B/s，上传 15B/s |

**无需鼠标悬停，数字直接可见。**

## 安装与使用

### 前置要求

- Python 3.7 或更高版本
- Windows 10 / 11

### 安装步骤

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 运行
python NetSpeedTray.py
```

### 打包为独立 EXE（推荐）

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "NetSpeedTray" NetSpeedTray.py
```

打包完成后在 `dist/NetSpeedTray.exe` 找到生成的 EXE 文件，双击即可运行。

### 开机自启动

1. 按 `Win + R`，输入 `shell:startup` 回车
2. 将 `NetSpeedTray.exe` 的快捷方式放入启动文件夹

## 依赖

- `psutil` - 获取系统网络 I/O 数据
- `pystray` - 创建系统托盘图标
- `Pillow` - 在图标上绘制文字数字

## License

MIT