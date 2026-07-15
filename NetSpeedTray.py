#!/usr/bin/env python3
"""
NetSpeedTray - Windows 任务栏网速监控工具
在系统托盘区域直接显示上传/下载速度数字（类似时间显示）
"""

import time
import threading
import psutil
import pystray
from PIL import Image, ImageDraw, ImageFont
from collections import deque


class NetSpeedTray:
    def __init__(self):
        # 网速数据缓存（平滑显示用）
        self.download_speeds = deque(maxlen=3)
        self.upload_speeds = deque(maxlen=3)

        # 上一次的网络 I/O 计数
        self.last_recv = 0
        self.last_sent = 0
        self.last_time = time.time()

        # 当前速度值
        self.current_down = 0.0
        self.current_up = 0.0

        # 控制标志
        self.running = False

        # 创建系统托盘图标（初始占位）
        self.icon = pystray.Icon(
            "NetSpeedTray",
            self.create_speed_image(0.0, 0.0),
            "NetSpeedTray 网速监控",
            menu=pystray.Menu(
                pystray.MenuItem("退出", self.quit_app)
            ),
        )

    @staticmethod
    def create_speed_image(down_speed, up_speed):
        """
        创建显示网速数字的托盘图标
        在托盘区域直接显示数字文字（类似时间日期显示效果）
        """
        # 下载和上传速度格式化为短字符串
        down_text = NetSpeedTray.format_speed_short(down_speed)
        up_text = NetSpeedTray.format_speed_short(up_speed)

        # 组合显示文字：下行速度（上行速度）
        display = f"{down_text}({up_text})"

        # 图标尺寸 - 使用高分辨率以显示清晰文字
        # Windows 10/11 支持高 DPI 托盘图标
        width, height = 96, 32

        # 创建半透明背景
        image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)

        try:
            # Windows 系统字体 - 优先使用 Segoe UI（Windows 默认字体）
            font = ImageFont.truetype("segoeuib.ttf", 14)
        except Exception:
            try:
                font = ImageFont.truetype("segoeui.ttf", 14)
            except Exception:
                try:
                    font = ImageFont.truetype("arial.ttf", 14)
                except Exception:
                    try:
                        # 尝试使用更小的字体
                        font = ImageFont.truetype("lucon.ttf", 14)
                    except Exception:
                        font = ImageFont.load_default()

        # 测量文字大小以居中绘制
        try:
            bbox = draw.textbbox((0, 0), display, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
        except Exception:
            text_width = width
            text_height = height

        # 水平居中，垂直居中
        x = (width - text_width) // 2
        y = (height - text_height) // 2 - 1

        # 绘制深色半透明背景圆角矩形（类似任务栏时间区域的风格）
        draw.rounded_rectangle(
            [(2, 2), (width - 3, height - 3)],
            radius=4,
            fill=(0, 0, 0, 160),
        )

        # 绘制白色文字
        draw.text((x, y), display, fill="white", font=font)

        # 调整图片大小到 Windows 托盘图标尺寸
        # 使用 LANCZOS 高质量缩放
        image = image.resize((32, 32), Image.LANCZOS)

        return image

    @staticmethod
    def format_speed_short(bytes_per_sec):
        """
        将速度格式化为短字符串（适配小图标显示）
        例如: 1.2K, 5.6M, 102, 0
        """
        if bytes_per_sec < 0:
            bytes_per_sec = 0

        if bytes_per_sec < 1024:
            # 小于 1KB 显示字节数
            if bytes_per_sec < 10:
                return "0"
            return f"{bytes_per_sec:.0f}"
        elif bytes_per_sec < 1024 * 1024:
            # KB 级别
            speed = bytes_per_sec / 1024
            if speed < 10:
                return f"{speed:.1f}k"
            return f"{speed:.0f}k"
        elif bytes_per_sec < 1024 * 1024 * 1024:
            # MB 级别
            speed = bytes_per_sec / (1024 * 1024)
            return f"{speed:.1f}M"
        else:
            # GB 级别
            speed = bytes_per_sec / (1024 * 1024 * 1024)
            return f"{speed:.1f}G"

    def get_network_speed(self):
        """获取当前网络上下行速度"""
        net_io = psutil.net_io_counters()
        current_recv = net_io.bytes_recv
        current_sent = net_io.bytes_sent
        current_time = time.time()

        time_diff = current_time - self.last_time
        if time_diff <= 0:
            return 0, 0

        download_speed = (current_recv - self.last_recv) / time_diff
        upload_speed = (current_sent - self.last_sent) / time_diff

        self.last_recv = current_recv
        self.last_sent = current_sent
        self.last_time = current_time

        return download_speed, upload_speed

    def monitor_loop(self):
        """后台监控线程：持续采集网速数据并更新托盘图标"""
        # 初始化 net_io 计数
        net_io = psutil.net_io_counters()
        self.last_recv = net_io.bytes_recv
        self.last_sent = net_io.bytes_sent
        self.last_time = time.time()

        self.running = True
        while self.running:
            time.sleep(1)
            down, up = self.get_network_speed()
            self.download_speeds.append(down)
            self.upload_speeds.append(up)

            # 取平均速度（平滑显示）
            avg_down = sum(self.download_speeds) / len(self.download_speeds)
            avg_up = sum(self.upload_speeds) / len(self.upload_speeds)

            self.current_down = avg_down
            self.current_up = avg_up

            # 更新托盘图标（直接显示速度数字在图标上）
            new_icon = self.create_speed_image(avg_down, avg_up)
            self.icon.icon = new_icon

            # 同时也更新 tooltip 作为详细信息的补充
            down_str = self.format_speed_short(avg_down)
            up_str = self.format_speed_short(avg_up)
            self.icon.title = f"⬇ {down_str}/s ⬆ {up_str}/s"

    def run(self):
        """启动监控"""
        monitor_thread = threading.Thread(target=self.monitor_loop, daemon=True)
        monitor_thread.start()
        self.icon.run()

    def quit_app(self):
        """退出应用"""
        self.running = False
        self.icon.stop()


if __name__ == "__main__":
    app = NetSpeedTray()
    app.run()