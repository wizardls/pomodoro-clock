#!/usr/bin/env python3
"""
科技感番茄时钟 - Tech Style Pomodoro Clock
使用 tkinter + Canvas 实现霓虹科技风格
"""

import tkinter as tk
from tkinter import font as tkfont
import time
import threading
import json
import os
import math
import random

class TechPomodoroClock:
    def __init__(self, root):
        self.root = root
        self.root.title("POMODORO CLOCK // SYSTEM v2.0")
        self.root.geometry("500x720")
        self.root.resizable(False, False)
        self.root.configure(bg="#0a0a0f")

        # 科技配色
        self.colors = {
            "bg": "#0a0a0f",
            "bg_secondary": "#12121a",
            "accent_work": "#00f0ff",      # 青色 - 专注
            "accent_break": "#00ff88",     # 绿色 - 休息
            "accent_long_break": "#ff00aa", # 粉色 - 长休息
            "text": "#e0e0e0",
            "text_dim": "#666666",
            "grid": "#1a1a2e",
            "glow": "#00f0ff"
        }

        # 模式配置
        self.modes = {
            "work": {"name": "FOCUS MODE", "minutes": 25, "color": self.colors["accent_work"]},
            "short_break": {"name": "SHORT BREAK", "minutes": 5, "color": self.colors["accent_break"]},
            "long_break": {"name": "LONG BREAK", "minutes": 15, "color": self.colors["accent_long_break"]}
        }

        # 状态
        self.current_mode = "work"
        self.time_left = self.modes["work"]["minutes"] * 60
        self.total_time = self.time_left
        self.is_running = False
        self.completed_sessions = 0
        self.total_focus_minutes = 0
        self.particles = []

        # 加载配置
        self.config_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pomodoro_config.json")
        self.load_config()

        self.setup_ui()
        self.animate()

    def setup_ui(self):
        """设置科技感 UI"""
        # 创建 Canvas 作为主画布
        self.canvas = tk.Canvas(self.root, width=500, height=720, bg=self.colors["bg"], highlightthickness=0)
        self.canvas.pack()

        # 绘制背景网格
        self.draw_background_grid()

        # 绘制装饰线条和边框
        self.draw_decorative_frame()

        # 标题 - 科技感字体
        self.canvas.create_text(250, 40, text="◈ POMODORO SYSTEM ◈",
                               font=("Consolas", 16, "bold"), fill=self.colors["accent_work"])
        self.canvas.create_text(250, 60, text="CHRONO MODULE v2.0",
                               font=("Consolas", 9), fill=self.colors["text_dim"])

        # 系统状态指示器
        self.status_indicator = self.canvas.create_text(450, 30, text="●",
                                                       font=("Arial", 12), fill="#00ff00")
        self.status_text = self.canvas.create_text(450, 45, text="ONLINE",
                                                  font=("Consolas", 8), fill="#00ff00")

        # 模式选择器 - 六边形按钮风格
        self.mode_buttons = {}
        modes_data = [
            ("work", "FOCUS", 85, 110, self.colors["accent_work"]),
            ("short_break", "SHORT", 250, 110, self.colors["accent_break"]),
            ("long_break", "LONG", 415, 110, self.colors["accent_long_break"])
        ]

        for mode_id, label, x, y, color in modes_data:
            # 外框
            btn_frame = self.create_hexagon(x, y, 55, outline=color, width=2)
            # 文字
            btn_text = self.canvas.create_text(x, y, text=label,
                                              font=("Consolas", 9, "bold"), fill=color)
            # 标签
            sub_text = self.canvas.create_text(x, y + 75, text=f"{self.modes[mode_id]['minutes']}MIN",
                                              font=("Consolas", 8), fill=self.colors["text_dim"])

            self.mode_buttons[mode_id] = {"frame": btn_frame, "text": btn_text, "color": color}

            # 绑定点击事件
            self.canvas.tag_bind(btn_frame, "<Button-1>", lambda e, m=mode_id: self.switch_mode(m))
            self.canvas.tag_bind(btn_text, "<Button-1>", lambda e, m=mode_id: self.switch_mode(m))

        # 高亮当前模式
        self.highlight_mode(self.current_mode)

        # 主计时圆环 - 外圈
        self.canvas.create_oval(75, 180, 425, 530, outline=self.colors["grid"], width=2)

        # 主计时圆环 - 进度条
        self.progress_arc = self.canvas.create_arc(85, 190, 415, 520,
                                                  start=90, extent=0,
                                                  outline=self.colors["accent_work"],
                                                  width=6, style="arc")

        # 内部装饰圆环
        self.canvas.create_oval(130, 235, 370, 475, outline=self.colors["grid"], width=1, dash=(5, 5))

        # 粒子效果容器
        self.particle_items = []

        # 时间显示
        self.time_text = self.canvas.create_text(250, 355, text="25:00",
                                                font=("Consolas", 56, "bold"), fill=self.colors["text"])

        # 毫秒显示（科技风格）
        self.ms_text = self.canvas.create_text(250, 405, text=".00",
                                              font=("Consolas", 14), fill=self.colors["text_dim"])

        # 状态文本
        self.status_label = self.canvas.create_text(250, 440, text="SYSTEM READY",
                                                   font=("Consolas", 11), fill=self.colors["accent_work"])

        # 二进制装饰
        self.binary_text = self.canvas.create_text(250, 475, text=self.generate_binary(),
                                                  font=("Consolas", 8), fill=self.colors["text_dim"])

        # 控制按钮 - 科技风格
        self.setup_control_buttons()

        # 数据面板
        self.setup_data_panel()

        # 任务输入 - 终端风格
        self.setup_task_input()

    def draw_background_grid(self):
        """绘制科技感背景网格"""
        # 水平线
        for i in range(0, 721, 30):
            alpha = 0.1 + 0.05 * (i % 60 == 0)
            color = f"#{int(26*alpha):02x}{int(26*alpha):02x}{int(46*alpha):02x}"
            self.canvas.create_line(0, i, 500, i, fill=self.colors["grid"], width=1)

        # 垂直线
        for i in range(0, 501, 30):
            self.canvas.create_line(i, 0, i, 720, fill=self.colors["grid"], width=1)

    def draw_decorative_frame(self):
        """绘制装饰边框"""
        # 四角装饰
        corners = [
            (10, 10, 40, 10, 10, 40),      # 左上
            (460, 10, 490, 10, 490, 40),   # 右上
            (10, 710, 40, 710, 10, 680),   # 左下
            (460, 710, 490, 710, 490, 680) # 右下
        ]
        for x1, y1, x2, y2, x3, y3 in corners:
            self.canvas.create_line(x1, y1, x2, y2, fill=self.colors["accent_work"], width=2)
            self.canvas.create_line(x2, y2, x3, y3, fill=self.colors["accent_work"], width=2)

        # 扫描线效果
        self.scan_line = self.canvas.create_line(0, 0, 500, 0, fill=self.colors["accent_work"], width=1)

    def create_hexagon(self, x, y, size, outline, width=2):
        """创建六边形"""
        points = []
        for i in range(6):
            angle = math.pi / 3 * i - math.pi / 6
            px = x + size * math.cos(angle)
            py = y + size * math.sin(angle)
            points.extend([px, py])
        return self.canvas.create_polygon(points, outline=outline, fill="", width=width)

    def hex_to_darker(self, hex_color, factor=0.3):
        """将十六进制颜色变暗"""
        hex_color = hex_color.lstrip('#')
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        r = int(r * factor)
        g = int(g * factor)
        b = int(b * factor)
        return f"#{r:02x}{g:02x}{b:02x}"

    def highlight_mode(self, mode):
        """高亮当前模式"""
        for m, items in self.mode_buttons.items():
            if m == mode:
                darker_color = self.hex_to_darker(items["color"])
                self.canvas.itemconfig(items["frame"], fill=darker_color)
                self.canvas.itemconfig(items["text"], fill=self.colors["bg"])
            else:
                self.canvas.itemconfig(items["frame"], fill="")
                self.canvas.itemconfig(items["text"], fill=items["color"])

    def setup_control_buttons(self):
        """设置控制按钮"""
        # 启动/暂停按钮
        self.start_btn_bg = self.canvas.create_polygon(
            150, 540, 240, 540, 245, 565, 240, 590, 150, 590, 155, 565,
            fill=self.colors["accent_work"], outline="", tags="start_btn"
        )
        self.start_btn_text = self.canvas.create_text(197, 565, text="▶ START",
                                                      font=("Consolas", 12, "bold"),
                                                      fill=self.colors["bg"], tags="start_btn")

        self.canvas.tag_bind("start_btn", "<Button-1>", lambda e: self.toggle_timer())
        self.canvas.tag_bind("start_btn", "<Enter>", lambda e: self.on_hover("start_btn", True))
        self.canvas.tag_bind("start_btn", "<Leave>", lambda e: self.on_hover("start_btn", False))

        # 重置按钮
        self.reset_btn_bg = self.canvas.create_polygon(
            260, 540, 350, 540, 355, 565, 350, 590, 260, 590, 265, 565,
            fill=self.colors["bg_secondary"], outline=self.colors["text_dim"], width=1, tags="reset_btn"
        )
        self.reset_btn_text = self.canvas.create_text(307, 565, text="↺ RESET",
                                                      font=("Consolas", 12),
                                                      fill=self.colors["text_dim"], tags="reset_btn")

        self.canvas.tag_bind("reset_btn", "<Button-1>", lambda e: self.reset())

    def on_hover(self, tag, entering):
        """鼠标悬停效果"""
        if entering:
            if tag == "start_btn":
                color = self.get_bright_color(self.colors["accent_work"] if self.current_mode == "work"
                                              else self.colors["accent_break"] if self.current_mode == "short_break"
                                              else self.colors["accent_long_break"])
                self.canvas.itemconfig(self.start_btn_bg, fill=color)
        else:
            if tag == "start_btn":
                color = self.colors["accent_work"] if self.current_mode == "work" \
                        else self.colors["accent_break"] if self.current_mode == "short_break" \
                        else self.colors["accent_long_break"]
                self.canvas.itemconfig(self.start_btn_bg, fill=color)

    def get_bright_color(self, hex_color):
        """获取高亮色"""
        hex_color = hex_color.lstrip('#')
        r = min(255, int(int(hex_color[0:2], 16) * 1.3))
        g = min(255, int(int(hex_color[2:4], 16) * 1.3))
        b = min(255, int(int(hex_color[4:6], 16) * 1.3))
        return f"#{r:02x}{g:02x}{b:02x}"

    def setup_data_panel(self):
        """设置数据面板"""
        # 面板背景
        self.canvas.create_rectangle(30, 610, 245, 645, fill=self.colors["bg_secondary"],
                                    outline=self.colors["grid"], width=1)
        self.canvas.create_rectangle(255, 610, 470, 645, fill=self.colors["bg_secondary"],
                                    outline=self.colors["grid"], width=1)

        # 数据标签
        self.canvas.create_text(137, 622, text="SESSIONS", font=("Consolas", 8), fill=self.colors["text_dim"])
        self.canvas.create_text(362, 622, text="FOCUS TIME", font=("Consolas", 8), fill=self.colors["text_dim"])

        # 数据值
        self.sessions_text = self.canvas.create_text(137, 637, text=f"{self.completed_sessions:03d}",
                                                    font=("Consolas", 14, "bold"),
                                                    fill=self.colors["accent_work"])
        self.minutes_text = self.canvas.create_text(362, 637, text=f"{self.total_focus_minutes}MIN",
                                                   font=("Consolas", 14, "bold"),
                                                   fill=self.colors["accent_work"])

    def setup_task_input(self):
        """设置任务输入"""
        # 输入框框架 - 移到数据面板下方
        self.canvas.create_rectangle(30, 655, 470, 685, fill=self.colors["bg_secondary"],
                                    outline=self.colors["grid"], width=1)
        self.canvas.create_text(40, 670, text=">", font=("Consolas", 12), fill=self.colors["accent_work"])

        # 使用 Entry 控件
        self.task_var = tk.StringVar()
        self.task_var.set("ENTER_TASK_NAME")

        self.task_entry = tk.Entry(self.root, textvariable=self.task_var,
                                   font=("Consolas", 11), bg=self.colors["bg_secondary"],
                                   fg=self.colors["text_dim"], insertbackground=self.colors["accent_work"],
                                   relief="flat", highlightthickness=0)
        self.task_entry.place(x=55, y=658, width=400, height=24)

        self.task_entry.bind("<FocusIn>", self.on_entry_focus)
        self.task_entry.bind("<FocusOut>", self.on_entry_blur)

    def on_entry_focus(self, event):
        if self.task_var.get() == "ENTER_TASK_NAME":
            self.task_var.set("")
            self.task_entry.config(fg=self.colors["text"])

    def on_entry_blur(self, event):
        if self.task_var.get().strip() == "":
            self.task_var.set("ENTER_TASK_NAME")
            self.task_entry.config(fg=self.colors["text_dim"])

    def generate_binary(self):
        """生成随机二进制字符串"""
        return " ".join(["".join([str(random.randint(0, 1)) for _ in range(8)]) for _ in range(4)])

    def animate(self):
        """动画循环"""
        # 移动扫描线
        scan_y = (time.time() * 50) % 720
        self.canvas.coords(self.scan_line, 0, scan_y, 500, scan_y)
        self.canvas.itemconfig(self.scan_line, stipple="gray50")

        # 更新二进制显示（偶尔）
        if random.random() < 0.1:
            self.canvas.itemconfig(self.binary_text, text=self.generate_binary())

        # 更新毫秒显示
        if self.is_running:
            ms = int((time.time() % 1) * 100)
            self.canvas.itemconfig(self.ms_text, text=f".{ms:02d}")
            self.add_particle()
        else:
            self.canvas.itemconfig(self.ms_text, text=".00")

        # 更新粒子
        self.update_particles()

        # 状态指示器闪烁
        if self.is_running:
            blink = int(time.time() * 2) % 2
            color = self.colors["accent_work"] if blink else "#003333"
            self.canvas.itemconfig(self.status_indicator, fill=color)

        self.root.after(50, self.animate)

    def add_particle(self):
        """添加粒子效果"""
        if len(self.particle_items) < 20:
            angle = random.uniform(0, 2 * math.pi)
            r = 165
            x = 250 + r * math.cos(angle)
            y = 355 + r * math.sin(angle)

            particle = self.canvas.create_oval(x-2, y-2, x+2, y+2,
                                              fill=self.colors["accent_work"], outline="")
            self.particles.append({
                "id": particle,
                "x": x, "y": y,
                "vx": random.uniform(-2, 2),
                "vy": random.uniform(-2, 2),
                "life": 30
            })
            self.particle_items.append(particle)

    def update_particles(self):
        """更新粒子"""
        for p in self.particles[:]:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["life"] -= 1

            self.canvas.coords(p["id"], p["x"]-2, p["y"]-2, p["x"]+2, p["y"]+2)

            if p["life"] <= 0:
                self.canvas.delete(p["id"])
                self.particles.remove(p)
                self.particle_items.remove(p["id"])

    def switch_mode(self, mode):
        """切换模式"""
        if self.is_running:
            self.reset()

        self.current_mode = mode
        minutes = self.modes[mode]["minutes"]
        self.time_left = minutes * 60
        self.total_time = self.time_left

        # 更新颜色
        color = self.modes[mode]["color"]
        self.canvas.itemconfig(self.progress_arc, outline=color)
        self.canvas.itemconfig(self.start_btn_bg, fill=color)
        self.canvas.itemconfig(self.sessions_text, fill=color)
        self.canvas.itemconfig(self.minutes_text, fill=color)
        self.canvas.itemconfig(self.status_label, fill=color)

        self.highlight_mode(mode)
        self.update_display()

        status_map = {
            "work": "FOCUS MODE READY",
            "short_break": "SHORT BREAK READY",
            "long_break": "LONG BREAK READY"
        }
        self.canvas.itemconfig(self.status_label, text=status_map[mode])

    def toggle_timer(self):
        """切换计时器状态"""
        if not self.is_running:
            self.start()
        else:
            self.pause()

    def start(self):
        """开始计时"""
        self.is_running = True
        self.canvas.itemconfig(self.start_btn_text, text="⏸ PAUSE")

        status_map = {
            "work": "FOCUSING...",
            "short_break": "RESTING...",
            "long_break": "DEEP REST..."
        }
        self.canvas.itemconfig(self.status_label, text=status_map[self.current_mode])

        self.timer_thread = threading.Thread(target=self.timer_loop)
        self.timer_thread.daemon = True
        self.timer_thread.start()

    def pause(self):
        """暂停计时"""
        self.is_running = False
        self.canvas.itemconfig(self.start_btn_text, text="▶ RESUME")
        self.canvas.itemconfig(self.status_label, text="PAUSED")

    def reset(self):
        """重置计时器"""
        self.is_running = False
        minutes = self.modes[self.current_mode]["minutes"]
        self.time_left = minutes * 60
        self.canvas.itemconfig(self.start_btn_text, text="▶ START")

        status_map = {
            "work": "FOCUS MODE READY",
            "short_break": "SHORT BREAK READY",
            "long_break": "LONG BREAK READY"
        }
        self.canvas.itemconfig(self.status_label, text=status_map[self.current_mode])

        self.update_display()

    def timer_loop(self):
        """计时器循环"""
        while self.is_running and self.time_left > 0:
            time.sleep(1)
            self.time_left -= 1
            self.root.after(0, self.update_display)

        if self.is_running and self.time_left <= 0:
            self.root.after(0, self.timer_complete)

    def update_display(self):
        """更新显示"""
        minutes = self.time_left // 60
        seconds = self.time_left % 60
        time_str = f"{minutes:02d}:{seconds:02d}"
        self.canvas.itemconfig(self.time_text, text=time_str)
        self.root.title(f"[{time_str}] POMODORO CLOCK")

        # 更新进度圆弧
        progress = (self.total_time - self.time_left) / self.total_time
        extent = -360 * progress
        self.canvas.itemconfig(self.progress_arc, extent=extent)

    def timer_complete(self):
        """计时完成"""
        self.is_running = False
        self.canvas.itemconfig(self.start_btn_text, text="▶ START")
        self.canvas.itemconfig(self.status_label, text="CYCLE COMPLETE")

        # 播放提示音
        self.root.bell()

        # 更新统计
        if self.current_mode == "work":
            self.completed_sessions += 1
            self.total_focus_minutes += self.modes[self.current_mode]["minutes"]
            self.save_config()

            self.canvas.itemconfig(self.sessions_text, text=f"{self.completed_sessions:03d}")
            self.canvas.itemconfig(self.minutes_text, text=f"{self.total_focus_minutes}MIN")

        # 显示提示
        mode_name = self.modes[self.current_mode]["name"]

        # 创建提示弹窗
        self.show_notification(f"{mode_name} COMPLETE", "CYCLE FINISHED SUCCESSFULLY")

        # 重置
        minutes = self.modes[self.current_mode]["minutes"]
        self.time_left = minutes * 60
        self.update_display()

    def show_notification(self, title, message):
        """显示科技感通知"""
        notif = tk.Toplevel(self.root)
        notif.title("")
        notif.geometry("300x120+100+100")
        notif.overrideredirect(True)
        notif.configure(bg=self.colors["bg_secondary"])

        # 边框
        tk.Frame(notif, bg=self.colors["accent_work"], height=2).pack(fill="x")

        tk.Label(notif, text=title, font=("Consolas", 14, "bold"),
                bg=self.colors["bg_secondary"], fg=self.colors["accent_work"]).pack(pady=10)
        tk.Label(notif, text=message, font=("Consolas", 10),
                bg=self.colors["bg_secondary"], fg=self.colors["text"]).pack()

        tk.Button(notif, text="[ OK ]", command=notif.destroy,
                 font=("Consolas", 10), bg=self.colors["bg_secondary"],
                 fg=self.colors["accent_work"], relief="flat").pack(pady=10)

    def load_config(self):
        """加载配置"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    self.completed_sessions = config.get('completed_sessions', 0)
                    self.total_focus_minutes = config.get('total_focus_minutes', 0)
            except:
                pass

    def save_config(self):
        """保存配置"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump({
                    'completed_sessions': self.completed_sessions,
                    'total_focus_minutes': self.total_focus_minutes
                }, f)
        except:
            pass

def main():
    root = tk.Tk()
    app = TechPomodoroClock(root)
    root.mainloop()

if __name__ == "__main__":
    main()
