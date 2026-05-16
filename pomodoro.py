#!/usr/bin/env python3
"""
番茄时钟桌面应用
使用 tkinter 构建，无需额外依赖
"""

import tkinter as tk
from tkinter import ttk, messagebox
import time
import threading
import json
import os

class PomodoroClock:
    def __init__(self, root):
        self.root = root
        self.root.title("番茄时钟")
        self.root.geometry("400x500")
        self.root.resizable(False, False)

        # 配置文件路径
        self.config_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pomodoro_config.json")

        # 默认设置
        self.modes = {
            "work": {"name": "专注", "minutes": 25, "color": "#ff6b6b"},
            "short_break": {"name": "短休息", "minutes": 5, "color": "#4ecdc4"},
            "long_break": {"name": "长休息", "minutes": 15, "color": "#45b7d1"}
        }

        # 状态变量
        self.current_mode = "work"
        self.time_left = self.modes["work"]["minutes"] * 60
        self.total_time = self.time_left
        self.is_running = False
        self.timer_thread = None
        self.completed_sessions = 0
        self.total_focus_minutes = 0

        # 加载配置
        self.load_config()

        self.setup_ui()
        self.update_display()

    def setup_ui(self):
        """设置用户界面"""
        # 设置窗口背景色
        self.root.configure(bg="white")

        # 标题
        title_frame = tk.Frame(self.root, bg="white")
        title_frame.pack(pady=20)

        title_label = tk.Label(
            title_frame,
            text="番茄时钟",
            font=("Microsoft YaHei", 24, "bold"),
            bg="white",
            fg="#333"
        )
        title_label.pack()

        # 模式选择
        mode_frame = tk.Frame(self.root, bg="#f5f5f5", padx=5, pady=5)
        mode_frame.pack(pady=15, padx=30, fill=tk.X)

        self.mode_buttons = {}
        for mode_id, mode_info in self.modes.items():
            btn = tk.Button(
                mode_frame,
                text=mode_info["name"],
                font=("Microsoft YaHei", 11),
                bg="white" if mode_id == self.current_mode else "#f5f5f5",
                fg="#333",
                bd=0,
                padx=15,
                pady=5,
                cursor="hand2",
                command=lambda m=mode_id: self.switch_mode(m)
            )
            btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
            self.mode_buttons[mode_id] = btn

        # 计时器显示
        timer_frame = tk.Frame(self.root, bg="white")
        timer_frame.pack(pady=20)

        # 圆形进度画布
        self.canvas = tk.Canvas(timer_frame, width=200, height=200, bg="white", highlightthickness=0)
        self.canvas.pack()

        # 绘制圆形进度条背景
        self.canvas.create_oval(10, 10, 190, 190, outline="#e0e0e0", width=8)
        self.progress_arc = self.canvas.create_arc(
            10, 10, 190, 190,
            start=90,
            extent=0,
            outline=self.modes[self.current_mode]["color"],
            width=8,
            style="arc"
        )

        # 时间显示
        self.time_label = tk.Label(
            timer_frame,
            text="25:00",
            font=("Microsoft YaHei", 48),
            bg="white",
            fg="#333"
        )
        self.time_label.place(relx=0.5, rely=0.5, anchor="center")

        # 状态文本
        self.status_label = tk.Label(
            self.root,
            text="准备专注",
            font=("Microsoft YaHei", 12),
            bg="white",
            fg="#666"
        )
        self.status_label.pack(pady=5)

        # 控制按钮
        control_frame = tk.Frame(self.root, bg="white")
        control_frame.pack(pady=15)

        self.start_btn = tk.Button(
            control_frame,
            text="开始",
            font=("Microsoft YaHei", 12, "bold"),
            bg=self.modes[self.current_mode]["color"],
            fg="white",
            bd=0,
            padx=30,
            pady=10,
            cursor="hand2",
            command=self.start
        )
        self.start_btn.pack(side=tk.LEFT, padx=5)

        self.reset_btn = tk.Button(
            control_frame,
            text="重置",
            font=("Microsoft YaHei", 12),
            bg="#f0f0f0",
            fg="#333",
            bd=0,
            padx=30,
            pady=10,
            cursor="hand2",
            command=self.reset
        )
        self.reset_btn.pack(side=tk.LEFT, padx=5)

        # 统计信息
        stats_frame = tk.Frame(self.root, bg="#f8f9fa", padx=20, pady=15)
        stats_frame.pack(pady=10, padx=30, fill=tk.X)

        # 完成次数
        completed_frame = tk.Frame(stats_frame, bg="#f8f9fa")
        completed_frame.pack(side=tk.LEFT, expand=True)

        self.completed_value = tk.Label(
            completed_frame,
            text=str(self.completed_sessions),
            font=("Microsoft YaHei", 20, "bold"),
            bg="#f8f9fa",
            fg=self.modes[self.current_mode]["color"]
        )
        self.completed_value.pack()

        tk.Label(
            completed_frame,
            text="完成次数",
            font=("Microsoft YaHei", 10),
            bg="#f8f9fa",
            fg="#666"
        ).pack()

        # 专注分钟
        minutes_frame = tk.Frame(stats_frame, bg="#f8f9fa")
        minutes_frame.pack(side=tk.LEFT, expand=True)

        self.minutes_value = tk.Label(
            minutes_frame,
            text=str(self.total_focus_minutes),
            font=("Microsoft YaHei", 20, "bold"),
            bg="#f8f9fa",
            fg=self.modes[self.current_mode]["color"]
        )
        self.minutes_value.pack()

        tk.Label(
            minutes_frame,
            text="专注分钟",
            font=("Microsoft YaHei", 10),
            bg="#f8f9fa",
            fg="#666"
        ).pack()

        # 任务输入
        task_frame = tk.Frame(self.root, bg="white")
        task_frame.pack(pady=10, padx=30, fill=tk.X)

        self.task_entry = tk.Entry(
            task_frame,
            font=("Microsoft YaHei", 11),
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightcolor=self.modes[self.current_mode]["color"],
            highlightbackground="#e0e0e0"
        )
        self.task_entry.pack(fill=tk.X, ipady=8)
        self.task_entry.insert(0, "当前任务是什么？")
        self.task_entry.bind("<FocusIn>", self.on_entry_focus_in)
        self.task_entry.bind("<FocusOut>", self.on_entry_focus_out)

        # 窗口关闭处理
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def on_entry_focus_in(self, event):
        if self.task_entry.get() == "当前任务是什么？":
            self.task_entry.delete(0, tk.END)

    def on_entry_focus_out(self, event):
        if self.task_entry.get().strip() == "":
            self.task_entry.delete(0, tk.END)
            self.task_entry.insert(0, "当前任务是什么？")

    def switch_mode(self, mode):
        """切换模式"""
        if self.is_running:
            self.reset()

        self.current_mode = mode
        minutes = self.modes[mode]["minutes"]
        self.time_left = minutes * 60
        self.total_time = self.time_left

        # 更新按钮颜色
        for m, btn in self.mode_buttons.items():
            btn.configure(bg="white" if m == mode else "#f5f5f5")

        # 更新进度条颜色
        self.canvas.itemconfig(self.progress_arc, outline=self.modes[mode]["color"])

        # 更新按钮颜色
        self.start_btn.configure(bg=self.modes[mode]["color"])

        # 更新统计数字颜色
        self.completed_value.configure(fg=self.modes[mode]["color"])
        self.minutes_value.configure(fg=self.modes[mode]["color"])

        # 更新状态文本
        status_text = {
            "work": "准备专注",
            "short_break": "准备短休息",
            "long_break": "准备长休息"
        }
        self.status_label.configure(text=status_text[mode])

        self.update_display()

    def start(self):
        """开始计时"""
        if not self.is_running:
            self.is_running = True
            self.start_btn.configure(text="暂停", command=self.pause)

            status_text = {
                "work": "专注中...",
                "short_break": "休息中...",
                "long_break": "长休息中..."
            }
            self.status_label.configure(text=status_text[self.current_mode])

            self.timer_thread = threading.Thread(target=self.timer_loop)
            self.timer_thread.daemon = True
            self.timer_thread.start()

    def pause(self):
        """暂停计时"""
        self.is_running = False
        self.start_btn.configure(text="继续", command=self.start)
        self.status_label.configure(text="已暂停")

    def reset(self):
        """重置计时器"""
        self.is_running = False
        minutes = self.modes[self.current_mode]["minutes"]
        self.time_left = minutes * 60
        self.start_btn.configure(text="开始", command=self.start)

        status_text = {
            "work": "准备专注",
            "short_break": "准备短休息",
            "long_break": "准备长休息"
        }
        self.status_label.configure(text=status_text[self.current_mode])

        self.update_display()

    def timer_loop(self):
        """计时器循环"""
        while self.is_running and self.time_left > 0:
            time.sleep(1)
            self.time_left -= 1

            # 使用 after 方法在主线程更新 UI
            self.root.after(0, self.update_display)

        if self.is_running and self.time_left <= 0:
            self.root.after(0, self.timer_complete)

    def update_display(self):
        """更新显示"""
        minutes = self.time_left // 60
        seconds = self.time_left % 60
        time_str = f"{minutes:02d}:{seconds:02d}"
        self.time_label.configure(text=time_str)
        self.root.title(f"{time_str} - 番茄时钟")

        # 更新进度圆弧
        progress = (self.total_time - self.time_left) / self.total_time
        extent = -360 * progress
        self.canvas.itemconfig(self.progress_arc, extent=extent)

    def timer_complete(self):
        """计时完成"""
        self.is_running = False
        self.start_btn.configure(text="开始", command=self.start)
        self.status_label.configure(text="时间到！")

        # 播放提示音（使用系统默认蜂鸣声）
        self.root.bell()

        # 如果是专注模式，更新统计
        if self.current_mode == "work":
            self.completed_sessions += 1
            self.total_focus_minutes += self.modes[self.current_mode]["minutes"]
            self.save_config()

            self.completed_value.configure(text=str(self.completed_sessions))
            self.minutes_value.configure(text=str(self.total_focus_minutes))

        # 显示提示
        mode_name = self.modes[self.current_mode]["name"]
        messagebox.showinfo("番茄时钟", f"{mode_name}时间结束！", icon="info")

        # 重置计时器
        minutes = self.modes[self.current_mode]["minutes"]
        self.time_left = minutes * 60
        self.update_display()

    def load_config(self):
        """加载配置文件"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.completed_sessions = config.get('completed_sessions', 0)
                    self.total_focus_minutes = config.get('total_focus_minutes', 0)
            except Exception as e:
                print(f"加载配置失败: {e}")

    def save_config(self):
        """保存配置文件"""
        try:
            config = {
                'completed_sessions': self.completed_sessions,
                'total_focus_minutes': self.total_focus_minutes
            }
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存配置失败: {e}")

    def on_closing(self):
        """窗口关闭处理"""
        self.is_running = False
        self.save_config()
        self.root.destroy()

def main():
    root = tk.Tk()
    app = PomodoroClock(root)
    root.mainloop()

if __name__ == "__main__":
    main()
