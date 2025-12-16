#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Network Connection Recorder
Automatically monitors network connections and saves data to CSV files
Supports setting recording duration, automatically stops when time is up
"""

import sys
import os
import csv
import time
import threading
from datetime import datetime, timedelta
import customtkinter as ctk
import psutil
from tkinter import filedialog, messagebox

try:
    import pywinstyles
    WINSTYLES_AVAILABLE = True
except ImportError:
    WINSTYLES_AVAILABLE = False

# 添加项目路径以便导入监控模块
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'core')))

try:
    from windows_traffic_monitor import WindowsTrafficMonitor
    MONITOR_AVAILABLE = True
except ImportError:
    MONITOR_AVAILABLE = False
    print("警告: 无法导入Windows流量监控模块")


class NetworkConnectionRecorder:
    def __init__(self):
        # 设置CustomTkinter外观模式 - 使用系统默认以匹配Win11风格
        ctk.set_appearance_mode("system")  # 可选: "light", "dark", "system"
        ctk.set_default_color_theme("blue")  # 使用蓝色主题，接近Win11风格
        
        self.root = ctk.CTk()
        self.root.title("Network Connection Recorder")
        self.root.geometry("900x650")
        self.root.minsize(700, 550)
        
        # 应用Win11风格
        if WINSTYLES_AVAILABLE:
            pywinstyles.apply_style(self.root, "mica")
            pywinstyles.change_header_color(self.root, "#0078D7")  # Win11蓝色标题栏
        
        # 初始化变量
        self.is_recording = False
        self.record_thread = None
        self.csv_file_path = None
        self.monitor = None
        self.end_time = None
        self.start_time = None
        self.record_interval = 1.0
        
        # 初始化监控器
        self.initialize_monitor()
        
        # 创建界面组件
        self.create_widgets()
        
    def initialize_monitor(self):
        """初始化网络监控器"""
        if MONITOR_AVAILABLE:
            try:
                self.monitor = WindowsTrafficMonitor()
                print("✓ Windows流量监控器已初始化")
            except Exception as e:
                print(f"✗ 初始化监控器失败: {e}")
                self.monitor = None
        else:
            print("✗ Windows流量监控模块不可用")
            self.monitor = None
    
    def create_widgets(self):
        """创建界面组件 - 微信Win11风格设计"""
        # 主框架 - 增加圆角和内边距以符合现代设计
        main_frame = ctk.CTkFrame(self.root, corner_radius=15, fg_color="#f0f0f0")
        main_frame.pack(fill="both", expand=True, padx=25, pady=25)
        
        # 标题区域 - 已删除以节省垂直空间
        pass
        
        # 卡片式输入区域框架 - 微信风格的卡片设计
        input_card = ctk.CTkFrame(main_frame, corner_radius=12, fg_color="#ffffff")
        input_card.pack(fill="x", padx=30, pady=(0, 15))
        
        # 文件路径选择 - 改进布局和样式
        file_path_frame = ctk.CTkFrame(input_card, fg_color="transparent")
        file_path_frame.pack(fill="x", padx=25, pady=20)
        
        ctk.CTkLabel(file_path_frame, text="保存目录:", font=ctk.CTkFont(size=15, weight="bold"),
                     text_color="#333333").pack(anchor="w", pady=(0, 8))
        
        path_input_frame = ctk.CTkFrame(file_path_frame, fg_color="transparent")
        path_input_frame.pack(fill="x")
        
        self.directory_var = ctk.StringVar()
        self.directory_entry = ctk.CTkEntry(path_input_frame, textvariable=self.directory_var, 
                                           placeholder_text="选择保存目录",
                                           height=38, corner_radius=8,
                                           font=ctk.CTkFont(size=14))
        self.directory_entry.pack(side="left", fill="x", expand=True, padx=(0, 12))
        
        directory_button = ctk.CTkButton(file_path_frame, text="浏览", width=90, 
                                        height=38, corner_radius=8,
                                        font=ctk.CTkFont(size=14, weight="bold"),
                                        command=self.browse_directory)
        directory_button.pack(side="left")
        
        # 文件名输入 - 改进布局
        filename_frame = ctk.CTkFrame(input_card, fg_color="transparent")
        filename_frame.pack(fill="x", padx=25, pady=(0, 10))
        
        ctk.CTkLabel(filename_frame, text="文件名:", font=ctk.CTkFont(size=14, weight="bold"),
                     text_color="#333333").pack(anchor="w", pady=(0, 5))
        
        name_input_frame = ctk.CTkFrame(filename_frame, fg_color="transparent")
        name_input_frame.pack(fill="x")
        
        self.filename_var = ctk.StringVar(value="network_connections")
        filename_input_frame = ctk.CTkFrame(name_input_frame, fg_color="transparent")
        filename_input_frame.pack(side="left", fill="x", expand=True)
        
        self.filename_entry = ctk.CTkEntry(filename_input_frame, textvariable=self.filename_var,
                                          height=38, corner_radius=8,
                                          font=ctk.CTkFont(size=14))
        self.filename_entry.pack(side="left", fill="x", expand=True)
        
        ctk.CTkLabel(filename_input_frame, text=".csv", font=ctk.CTkFont(size=14, weight="bold"),
                     text_color="#666666").pack(side="left", padx=(12, 0))
        
        # 监控设置区域 - 使用分组框样式
        settings_group = ctk.CTkFrame(input_card, fg_color="#fafafa", corner_radius=10)
        settings_group.pack(fill="x", padx=25, pady=(0, 20))
        
        ctk.CTkLabel(settings_group, text="监控设置", font=ctk.CTkFont(size=15, weight="bold"),
                     text_color="#333333").pack(anchor="w", padx=20, pady=(15, 10))
        
        # 监控时长选择 - 优化布局确保可见性
        duration_frame = ctk.CTkFrame(settings_group, fg_color="transparent")
        duration_frame.pack(fill="x", padx=20, pady=(0, 8))
        
        ctk.CTkLabel(duration_frame, text="监控时长:", font=ctk.CTkFont(size=13),
                     text_color="#444444").pack(anchor="w", pady=(0, 3))
        
        # 预设时长选项 - 紧凑型布局
        radio_container = ctk.CTkFrame(duration_frame, fg_color="transparent")
        radio_container.pack(fill="x")
        
        self.duration_var = ctk.StringVar(value="5_minutes")
        durations = [
            ("5分钟", "5_minutes"),
            ("10分钟", "10_minutes"),
            ("1小时", "1_hour"),
            ("10小时", "10_hours"),
            ("1天", "1_day"),
            ("自定义", "custom")
        ]
        
        # 创建更紧凑的单选按钮布局
        radio_row = ctk.CTkFrame(radio_container, fg_color="transparent")
        radio_row.pack(fill="x")
        
        for i, (text, value) in enumerate(durations):
            radio_btn = ctk.CTkRadioButton(radio_row, text=text, variable=self.duration_var, 
                                          value=value, command=self.on_duration_change,
                                          font=ctk.CTkFont(size=11),
                                          radiobutton_width=14, radiobutton_height=14)
            radio_btn.pack(side="left", padx=(0, 10))
        
        # 自定义时长输入
        custom_frame = ctk.CTkFrame(duration_frame, fg_color="transparent")
        custom_frame.pack(fill="x", pady=(10, 0))
        
        self.custom_hours_var = ctk.StringVar(value="1")
        self.custom_hours_entry = ctk.CTkEntry(custom_frame, textvariable=self.custom_hours_var, 
                                              width=120, height=36, corner_radius=8,
                                              font=ctk.CTkFont(size=14),
                                              state="disabled")
        self.custom_hours_entry.pack(side="left")
        ctk.CTkLabel(custom_frame, text="小时", font=ctk.CTkFont(size=14),
                     text_color="#444444").pack(side="left", padx=(12, 0))
        
        # 记录间隔设置
        interval_frame = ctk.CTkFrame(settings_group, fg_color="transparent")
        interval_frame.pack(fill="x", padx=20, pady=(0, 10))
        
        ctk.CTkLabel(interval_frame, text="记录间隔:", font=ctk.CTkFont(size=13),
                     text_color="#444444").pack(anchor="w", pady=(0, 5))
        
        interval_input_frame = ctk.CTkFrame(interval_frame, fg_color="transparent")
        interval_input_frame.pack(fill="x")
        
        self.interval_var = ctk.StringVar(value="1")
        self.interval_entry = ctk.CTkEntry(interval_input_frame, textvariable=self.interval_var, 
                                          width=120, height=36, corner_radius=8,
                                          font=ctk.CTkFont(size=14))
        self.interval_entry.pack(side="left")
        ctk.CTkLabel(interval_input_frame, text="秒", font=ctk.CTkFont(size=14),
                     text_color="#444444").pack(side="left", padx=(12, 0))
        
        # 控制按钮 - 使用更大更现代的按钮
        # 简化按钮布局以确保在所有窗口大小下都可见
        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack(pady=15, fill="x")
        
        # 直接在按钮框架中放置按钮并居中
        button_container = ctk.CTkFrame(button_frame, fg_color="transparent")
        button_container.pack(expand=True)
        
        self.start_button = ctk.CTkButton(button_container, text="开始记录", width=110, 
                                         height=34, corner_radius=8,
                                         font=ctk.CTkFont(size=13, weight="bold"),
                                         command=self.start_recording,
                                         fg_color="#0078D7", text_color="white",
                                         hover_color="#005A9E")
        self.start_button.pack(side="left", padx=(0, 10))
        
        self.stop_button = ctk.CTkButton(button_container, text="停止记录", width=110, 
                                        height=34, corner_radius=8,
                                        font=ctk.CTkFont(size=13, weight="bold"),
                                        state="disabled", command=self.stop_recording,
                                        fg_color="#f8f8f8", text_color="#333333",
                                        hover_color="#e0e0e0")
        self.stop_button.pack(side="left", padx=(10, 0))
        
        # 进度和状态显示卡片
        status_card = ctk.CTkFrame(main_frame, corner_radius=12, fg_color="#ffffff")
        status_card.pack(fill="x", padx=30, pady=(0, 10))
        
        ctk.CTkLabel(status_card, text="监控状态", font=ctk.CTkFont(size=15, weight="bold"),
                     text_color="#333333").pack(anchor="w", padx=25, pady=(15, 10))
        
        # 状态标签
        self.status_var = ctk.StringVar(value="就绪")
        self.status_label = ctk.CTkLabel(status_card, textvariable=self.status_var, 
                                        font=ctk.CTkFont(size=14, weight="bold"),
                                        text_color="#0078D7")
        self.status_label.pack(pady=(0, 10))
        
        # 进度条 - 使用更现代的样式
        progress_container = ctk.CTkFrame(status_card, fg_color="transparent")
        progress_container.pack(fill="x", padx=25, pady=(0, 10))
        
        self.progress_var = ctk.DoubleVar()
        self.progress_bar = ctk.CTkProgressBar(progress_container, variable=self.progress_var, 
                                              height=24, corner_radius=12,
                                              progress_color="#0078D7")
        self.progress_bar.pack(fill="x", side="left", expand=True)
        
        # 百分比显示标签
        self.percentage_label = ctk.CTkLabel(progress_container, text="0%", 
                                            font=ctk.CTkFont(size=14, weight="bold"),
                                            text_color="#0078D7", width=50)
        self.percentage_label.pack(side="right", padx=(15, 0))
        
        self.progress_bar.set(0)
        
        # 剩余时间显示
        self.remaining_var = ctk.StringVar(value="")
        self.remaining_label = ctk.CTkLabel(status_card, textvariable=self.remaining_var, 
                                           font=ctk.CTkFont(size=13),
                                           text_color="#666666")
        self.remaining_label.pack(pady=(0, 15))
        
        # 日志显示区域 - 卡片式设计
        log_card = ctk.CTkFrame(main_frame, corner_radius=12, fg_color="#ffffff")
        log_card.pack(fill="both", expand=True, padx=30, pady=(0, 10))
        
        ctk.CTkLabel(log_card, text="运行日志", font=ctk.CTkFont(size=15, weight="bold"),
                     text_color="#333333").pack(anchor="w", padx=25, pady=(15, 10))
        
        # 日志文本框和滚动条
        log_text_container = ctk.CTkFrame(log_card, fg_color="transparent")
        log_text_container.pack(fill="both", expand=True, padx=25, pady=(0, 25))
        
        self.log_text = ctk.CTkTextbox(log_text_container, wrap="word", 
                                      font=ctk.CTkFont(size=13),
                                      corner_radius=8, border_width=1,
                                      border_color="#e0e0e0")
        log_scrollbar = ctk.CTkScrollbar(log_text_container, command=self.log_text.yview,
                                        corner_radius=10, width=16)
        self.log_text.configure(yscrollcommand=log_scrollbar.set)
        
        self.log_text.pack(side="left", fill="both", expand=True)
        log_scrollbar.pack(side="right", fill="y")
        
    def browse_directory(self):
        """浏览目录对话框"""
        directory = filedialog.askdirectory()
        if directory:
            self.directory_var.set(directory)
    
    def on_duration_change(self):
        """时长选项改变时的回调"""
        if self.duration_var.get() == "custom":
            self.custom_hours_entry.configure(state="normal")
        else:
            self.custom_hours_entry.configure(state="disabled")
    
    def log_message(self, message, level="info"):
        """在日志区域添加消息"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}\n"
        
        # 根据级别设置颜色
        if level == "info":
            color = "#0078D7"  # Win11蓝色
        elif level == "success":
            color = "#107C10"  # Win11绿色
        elif level == "error":
            color = "#D13438"  # Win11红色
        elif level == "warning":
            color = "#FFAA00"  # Win11橙色
        else:
            color = "#333333"  # 默认黑色
        
        # 插入带颜色的消息
        self.log_text.insert("end", formatted_message)
        self.log_text.see("end")
        self.root.update_idletasks()
    
    def get_end_time(self):
        """根据用户选择计算结束时间"""
        duration_type = self.duration_var.get()
        
        if duration_type == "5_minutes":
            return datetime.now() + timedelta(minutes=5)
        elif duration_type == "10_minutes":
            return datetime.now() + timedelta(minutes=10)
        elif duration_type == "1_hour":
            return datetime.now() + timedelta(hours=1)
        elif duration_type == "10_hours":
            return datetime.now() + timedelta(hours=10)
        elif duration_type == "1_day":
            return datetime.now() + timedelta(days=1)
        elif duration_type == "custom":
            try:
                hours = float(self.custom_hours_var.get())
                return datetime.now() + timedelta(hours=hours)
            except ValueError:
                messagebox.showerror("错误", "请输入有效的小时数")
                return None
        else:
            return datetime.now() + timedelta(minutes=5)  # 默认5分钟
    
    def get_network_connections(self):
        """获取网络连接信息"""
        try:
            # 优先使用项目中的监控器获取详细连接信息
            if self.monitor and hasattr(self.monitor, 'get_detailed_connections'):
                connections = self.monitor.get_detailed_connections()
                # 转换格式以适应CSV写入
                csv_connections = []
                for conn in connections:
                    csv_connections.append({
                        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'protocol': conn.get('protocol', 'TCP'),
                        'local_address': conn.get('local_address', ''),
                        'remote_address': conn.get('remote_address', 'N/A'),
                        'status': conn.get('status', 'UNKNOWN'),
                        'pid': conn.get('pid', ''),
                        'process_name': conn.get('process_name', '未知'),
                        'bytes_sent': conn.get('bytes_sent', 0),
                        'bytes_received': conn.get('bytes_received', 0),
                        'location': conn.get('location', '未知')
                    })
                return csv_connections
            
            # 如果监控器不可用，使用psutil直接获取
            connections = psutil.net_connections(kind='inet')
            
            csv_connections = []
            
            for conn in connections:
                # 跳过监听端口和无效连接
                if conn.status == 'LISTEN' or not hasattr(conn, 'laddr') or not conn.laddr:
                    continue
                
                # 获取本地地址
                local_addr = f"{conn.laddr.ip}:{conn.laddr.port}"
                
                # 获取远程地址
                remote_addr = 'N/A'
                if hasattr(conn, 'raddr') and conn.raddr:
                    remote_addr = f"{conn.raddr.ip}:{conn.raddr.port}"
                
                # 获取状态
                status = conn.status if hasattr(conn, 'status') else 'UNKNOWN'
                
                # 获取PID
                pid = conn.pid if hasattr(conn, 'pid') else None
                
                # 获取协议类型
                protocol = 'TCP'
                if hasattr(conn, 'type') and conn.type:
                    if hasattr(conn.type, 'name'):
                        protocol_name = conn.type.name
                        protocol = 'TCP' if 'tcp' in protocol_name.lower() else 'UDP' if 'udp' in protocol_name.lower() else 'TCP'
                    else:
                        protocol = 'TCP' if conn.type == 1 else 'UDP'
                
                # 获取进程名称
                process_name = '未知'
                if pid:
                    try:
                        process = psutil.Process(pid)
                        process_name = process.name()
                        # 如果进程名无效，使用PID显示
                        if not process_name or process_name.lower() in ['unknown', 'system', 'idle']:
                            process_name = f"PID:{pid}"
                    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                        process_name = f"PID:{pid}"
                else:
                    process_name = '未知'
                
                csv_connections.append({
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'protocol': protocol,
                    'local_address': local_addr,
                    'remote_address': remote_addr,
                    'status': status,
                    'pid': pid or '',
                    'process_name': process_name,
                    'bytes_sent': 0,  # 简化版本不提供流量统计
                    'bytes_received': 0,
                    'location': '未知'
                })
            
            return csv_connections
        except Exception as e:
            self.log_message(f"获取连接信息失败: {e}", "error")
            return []
    
    def write_to_csv(self, connections):
        """将连接信息写入CSV文件"""
        try:
            # 确保目录存在
            directory = os.path.dirname(self.csv_file_path)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)
            
            file_exists = os.path.isfile(self.csv_file_path)
            
            with open(self.csv_file_path, 'a', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['timestamp', 'protocol', 'local_address', 'remote_address', 
                             'status', 'pid', 'process_name', 'bytes_sent', 'bytes_received', 'location']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                # 如果文件不存在，写入表头
                if not file_exists:
                    writer.writeheader()
                
                # 写入数据
                for conn in connections:
                    writer.writerow(conn)
            
            self.log_message(f"已记录 {len(connections)} 条连接信息到 {self.csv_file_path}", "success")
            return True
        except Exception as e:
            self.log_message(f"写入CSV文件失败: {e}", "error")
            return False
    
    def recording_loop(self):
        """记录循环"""
        try:
            # 开始监控
            if self.monitor:
                try:
                    self.monitor.start_monitoring()
                    self.log_message("监控器已启动", "info")
                except Exception as e:
                    self.log_message(f"启动监控器失败: {e}", "error")
            
            # 获取记录间隔
            try:
                interval = float(self.interval_var.get())
            except ValueError:
                interval = 1.0  # 默认1秒
            
            self.record_interval = max(0.1, interval)  # 最小0.1秒
            
            self.log_message(f"开始记录，间隔 {self.record_interval} 秒", "info")
            
            while self.is_recording and datetime.now() < self.end_time:
                # 获取连接信息
                connections = self.get_network_connections()
                
                # 写入CSV文件
                if connections:
                    if not self.write_to_csv(connections):
                        self.log_message("写入CSV文件失败，继续尝试", "error")
                else:
                    self.log_message("未获取到连接信息", "warning")
                
                # 更新进度
                total_duration = (self.end_time - self.start_time).total_seconds()
                elapsed_time = (datetime.now() - self.start_time).total_seconds()
                progress = min(100, (elapsed_time / total_duration) * 100)
                self.progress_var.set(progress / 100.0)
                # 更新百分比显示
                self.percentage_label.configure(text=f"{progress:.1f}%")
                
                # 更新剩余时间显示
                remaining_time = self.end_time - datetime.now()
                if remaining_time.total_seconds() > 0:
                    hours, remainder = divmod(remaining_time.total_seconds(), 3600)
                    minutes, seconds = divmod(remainder, 60)
                    self.remaining_var.set(f"剩余时间: {int(hours):02d}:{int(minutes):02d}:{int(seconds):02d}")
                else:
                    self.remaining_var.set("即将完成...")
                
                # 等待下次记录
                time.sleep(self.record_interval)
            
            # 停止监控
            if self.monitor:
                try:
                    self.monitor.stop_monitoring()
                    self.log_message("监控器已停止", "info")
                except Exception as e:
                    self.log_message(f"停止监控器失败: {e}", "error")
            
            # 完成记录
            if self.is_recording:
                self.is_recording = False
                self.log_message("记录完成!", "success")
                self.status_var.set("记录完成")
                self.progress_var.set(1.0)
                # 更新百分比显示为100%
                self.percentage_label.configure(text="100.0%")
                self.start_button.configure(state="normal")
                self.stop_button.configure(state="disabled")
                
                messagebox.showinfo("完成", f"网络连接记录已完成!\n文件保存在: {self.csv_file_path}")
                
        except Exception as e:
            self.log_message(f"记录过程中发生错误: {e}", "error")
            self.is_recording = False
            self.status_var.set("记录出错")
            self.start_button.configure(state="normal")
            self.stop_button.configure(state="disabled")
            
            # 确保监控器停止
            if self.monitor:
                try:
                    self.monitor.stop_monitoring()
                except:
                    pass
    
    def start_recording(self):
        """开始记录"""
        # 检查必要参数
        if not self.directory_var.get():
            messagebox.showerror("错误", "请选择保存目录")
            return
        
        if not self.filename_var.get():
            messagebox.showerror("错误", "请输入文件名")
            return
        
        # 构建完整文件路径
        filename = self.filename_var.get()
        if not filename.endswith('.csv'):
            filename += '.csv'
        self.csv_file_path = os.path.join(self.directory_var.get(), filename)
        
        # 检查目录是否存在，如果不存在则创建
        directory = self.directory_var.get()
        if directory and not os.path.exists(directory):
            try:
                os.makedirs(directory)
            except Exception as e:
                messagebox.showerror("错误", f"无法创建目录: {e}")
                return
        
        # 获取结束时间
        self.end_time = self.get_end_time()
        if not self.end_time:
            return
        
        self.start_time = datetime.now()
        
        # 更新UI状态
        self.is_recording = True
        self.status_var.set("正在记录...")
        self.progress_var.set(0)
        self.start_button.configure(state="disabled")
        self.stop_button.configure(state="normal", fg_color="#D13438", text_color="white",
                                 hover_color="#A02020")
        
        # 记录开始信息
        self.log_message(f"开始记录网络连接到 {self.csv_file_path}", "info")
        self.log_message(f"记录时长: {(self.end_time - self.start_time)}", "info")
        
        # 在新线程中开始记录
        self.record_thread = threading.Thread(target=self.recording_loop, daemon=True)
        self.record_thread.start()
    
    def stop_recording(self):
        """停止记录"""
        self.is_recording = False
        self.status_var.set("正在停止...")
        self.log_message("正在停止记录...", "info")
        
        # 停止监控
        if self.monitor:
            self.monitor.stop_monitoring()
        
        # 等待线程结束
        if self.record_thread and self.record_thread.is_alive():
            self.record_thread.join(timeout=2)
        
        # 更新UI状态
        self.status_var.set("记录已停止")
        self.start_button.configure(state="normal")
        self.stop_button.configure(state="disabled", fg_color="#f8f8f8", text_color="#333333",
                                 hover_color="#e0e0e0")
        self.log_message("记录已停止", "info")
        
        messagebox.showinfo("停止", "网络连接记录已停止")
    
    def run(self):
        """运行应用程序"""
        self.root.mainloop()


if __name__ == "__main__":
    app = NetworkConnectionRecorder()
    app.run()