#!/usr/bin/env python3
"""
Extreme WiFi Test GUI - Giao diện đồ họa cho tool test WiFi cực mạnh
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import time
import queue
import sys
import os
from datetime import datetime
import json

# Import extreme wifi tester
try:
    from extreme_wifi_test import ExtremeWiFiTester
    import asyncio
except ImportError as e:
    print(f"Lỗi import: {e}")
    print("Hãy đảm bảo file extreme_wifi_test.py nằm cùng thư mục")
    sys.exit(1)

class ExtremeWiFiGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🔥 Extreme WiFi Power Test Tool 🔥")
        self.root.geometry("1200x800")
        self.root.configure(bg='#1a1a1a')
        
        # Queue để communication giữa threads
        self.message_queue = queue.Queue()
        self.tester = ExtremeWiFiTester()
        self.is_testing = False
        self.test_thread = None
        
        # Style configuration
        self.setup_styles()
        self.create_widgets()
        self.setup_layout()
        
        # Start message processor
        self.process_messages()

    def setup_styles(self):
        """Setup custom styles"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure styles
        style.configure('Title.TLabel', 
                       foreground='#ff6b6b', 
                       background='#1a1a1a', 
                       font=('Arial', 16, 'bold'))
        
        style.configure('Header.TLabel', 
                       foreground='#4ecdc4', 
                       background='#1a1a1a', 
                       font=('Arial', 12, 'bold'))
        
        style.configure('Info.TLabel', 
                       foreground='#ffffff', 
                       background='#1a1a1a', 
                       font=('Arial', 10))
        
        style.configure('Extreme.TButton',
                       foreground='#ffffff',
                       background='#ff6b6b',
                       font=('Arial', 11, 'bold'))
        
        style.configure('Stop.TButton',
                       foreground='#ffffff',
                       background='#e74c3c',
                       font=('Arial', 11, 'bold'))

    def create_widgets(self):
        """Tạo các widgets"""
        # Main frame
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = ttk.Label(main_frame, 
                               text="🔥 EXTREME WiFi POWER TEST TOOL 🔥", 
                               style='Title.TLabel')
        title_label.pack(pady=(0, 20))
        
        # Warning
        warning_text = "⚠️ CHỈ SỬ DỤNG CHO MẠNG WIFI CÁ NHÂN - KHÔNG SỬ DỤNG CÔNG CỘNG ⚠️"
        warning_label = ttk.Label(main_frame, text=warning_text, 
                                 foreground='#f39c12', background='#1a1a1a',
                                 font=('Arial', 10, 'bold'))
        warning_label.pack(pady=(0, 20))
        
        # Control Panel
        control_frame = ttk.LabelFrame(main_frame, text="🎛️ Control Panel", padding=10)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Test Configuration
        config_frame = ttk.Frame(control_frame)
        config_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Max Connections
        ttk.Label(config_frame, text="Max Connections:", style='Info.TLabel').grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.max_connections_var = tk.StringVar(value="2000")
        max_conn_entry = ttk.Entry(config_frame, textvariable=self.max_connections_var, width=10)
        max_conn_entry.grid(row=0, column=1, padx=(0, 20))
        
        # Stress Duration
        ttk.Label(config_frame, text="Stress Duration (s):", style='Info.TLabel').grid(row=0, column=2, sticky=tk.W, padx=(0, 10))
        self.stress_duration_var = tk.StringVar(value="45")
        stress_duration_entry = ttk.Entry(config_frame, textvariable=self.stress_duration_var, width=10)
        stress_duration_entry.grid(row=0, column=3, padx=(0, 20))
        
        # Ping Packets
        ttk.Label(config_frame, text="Ping Packets:", style='Info.TLabel').grid(row=0, column=4, sticky=tk.W, padx=(0, 10))
        self.ping_packets_var = tk.StringVar(value="2000")
        ping_packets_entry = ttk.Entry(config_frame, textvariable=self.ping_packets_var, width=10)
        ping_packets_entry.grid(row=0, column=5)
        
        # Buttons Frame
        buttons_frame = ttk.Frame(control_frame)
        buttons_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Test Buttons
        self.start_extreme_btn = ttk.Button(buttons_frame, text="🔥 START EXTREME TEST", 
                                           command=self.start_extreme_test, style='Extreme.TButton')
        self.start_extreme_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.start_quick_btn = ttk.Button(buttons_frame, text="⚡ QUICK TEST", 
                                         command=self.start_quick_test)
        self.start_quick_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.stop_btn = ttk.Button(buttons_frame, text="⏹️ STOP TEST", 
                                  command=self.stop_test, style='Stop.TButton', state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.clear_btn = ttk.Button(buttons_frame, text="🗑️ CLEAR LOG", 
                                   command=self.clear_log)
        self.clear_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.save_btn = ttk.Button(buttons_frame, text="💾 SAVE RESULTS", 
                                  command=self.save_results)
        self.save_btn.pack(side=tk.LEFT)
        
        # Progress Frame
        progress_frame = ttk.LabelFrame(main_frame, text="📊 Progress", padding=10)
        progress_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Progress Bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, 
                                           maximum=100, length=400)
        self.progress_bar.pack(side=tk.LEFT, padx=(0, 10))
        
        # Status Label
        self.status_var = tk.StringVar(value="Ready to test...")
        self.status_label = ttk.Label(progress_frame, textvariable=self.status_var, 
                                     style='Info.TLabel')
        self.status_label.pack(side=tk.LEFT)
        
        # Results Frame
        results_frame = ttk.LabelFrame(main_frame, text="📈 Test Results & Log", padding=10)
        results_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(results_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Log Tab
        log_frame = ttk.Frame(self.notebook)
        self.notebook.add(log_frame, text="📝 Live Log")
        
        self.log_text = scrolledtext.ScrolledText(log_frame, 
                                                 bg='#2c3e50', fg='#ecf0f1',
                                                 font=('Consolas', 10),
                                                 wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Results Summary Tab
        summary_frame = ttk.Frame(self.notebook)
        self.notebook.add(summary_frame, text="📊 Results Summary")
        
        self.summary_text = scrolledtext.ScrolledText(summary_frame,
                                                     bg='#34495e', fg='#ecf0f1',
                                                     font=('Consolas', 10),
                                                     wrap=tk.WORD)
        self.summary_text.pack(fill=tk.BOTH, expand=True)
        
        # Real-time Stats Tab
        stats_frame = ttk.Frame(self.notebook)
        self.notebook.add(stats_frame, text="⚡ Real-time Stats")
        
        # Stats display
        self.create_stats_display(stats_frame)

    def create_stats_display(self, parent):
        """Tạo display cho real-time stats"""
        # Stats variables
        self.stats_vars = {
            'ping_avg': tk.StringVar(value="0.0 ms"),
            'connections_success': tk.StringVar(value="0%"),
            'bandwidth_current': tk.StringVar(value="0.0 Mbps"),
            'total_data': tk.StringVar(value="0.0 MB"),
            'active_connections': tk.StringVar(value="0"),
            'test_duration': tk.StringVar(value="0s")
        }
        
        # Create stats grid
        stats_grid = ttk.Frame(parent)
        stats_grid.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Row 1
        ttk.Label(stats_grid, text="📡 Avg Ping:", style='Header.TLabel').grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        ttk.Label(stats_grid, textvariable=self.stats_vars['ping_avg'], style='Info.TLabel', font=('Arial', 14, 'bold')).grid(row=0, column=1, sticky=tk.W, padx=10, pady=10)
        
        ttk.Label(stats_grid, text="🔗 Connection Success:", style='Header.TLabel').grid(row=0, column=2, sticky=tk.W, padx=10, pady=10)
        ttk.Label(stats_grid, textvariable=self.stats_vars['connections_success'], style='Info.TLabel', font=('Arial', 14, 'bold')).grid(row=0, column=3, sticky=tk.W, padx=10, pady=10)
        
        # Row 2
        ttk.Label(stats_grid, text="📶 Current Bandwidth:", style='Header.TLabel').grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        ttk.Label(stats_grid, textvariable=self.stats_vars['bandwidth_current'], style='Info.TLabel', font=('Arial', 14, 'bold')).grid(row=1, column=1, sticky=tk.W, padx=10, pady=10)
        
        ttk.Label(stats_grid, text="💾 Total Data:", style='Header.TLabel').grid(row=1, column=2, sticky=tk.W, padx=10, pady=10)
        ttk.Label(stats_grid, textvariable=self.stats_vars['total_data'], style='Info.TLabel', font=('Arial', 14, 'bold')).grid(row=1, column=3, sticky=tk.W, padx=10, pady=10)
        
        # Row 3
        ttk.Label(stats_grid, text="🌐 Active Connections:", style='Header.TLabel').grid(row=2, column=0, sticky=tk.W, padx=10, pady=10)
        ttk.Label(stats_grid, textvariable=self.stats_vars['active_connections'], style='Info.TLabel', font=('Arial', 14, 'bold')).grid(row=2, column=1, sticky=tk.W, padx=10, pady=10)
        
        ttk.Label(stats_grid, text="⏱️ Test Duration:", style='Header.TLabel').grid(row=2, column=2, sticky=tk.W, padx=10, pady=10)
        ttk.Label(stats_grid, textvariable=self.stats_vars['test_duration'], style='Info.TLabel', font=('Arial', 14, 'bold')).grid(row=2, column=3, sticky=tk.W, padx=10, pady=10)

    def setup_layout(self):
        """Setup layout configuration"""
        # Configure grid weights
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

    def log_message(self, message, level="INFO"):
        """Thêm message vào log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        if level == "ERROR":
            prefix = "❌"
            color = "#e74c3c"
        elif level == "SUCCESS":
            prefix = "✅"
            color = "#27ae60"
        elif level == "WARNING":
            prefix = "⚠️"
            color = "#f39c12"
        else:
            prefix = "ℹ️"
            color = "#3498db"
        
        formatted_message = f"[{timestamp}] {prefix} {message}\n"
        
        # Add to queue for thread-safe GUI update
        self.message_queue.put(('log', formatted_message, color))

    def update_status(self, status):
        """Update status label"""
        self.message_queue.put(('status', status))

    def update_progress(self, value):
        """Update progress bar"""
        self.message_queue.put(('progress', value))

    def update_stats(self, stats_dict):
        """Update real-time stats"""
        self.message_queue.put(('stats', stats_dict))

    def process_messages(self):
        """Process messages from queue (thread-safe GUI updates)"""
        try:
            while True:
                message_type, *args = self.message_queue.get_nowait()
                
                if message_type == 'log':
                    formatted_message, color = args
                    self.log_text.insert(tk.END, formatted_message)
                    self.log_text.see(tk.END)
                    
                elif message_type == 'status':
                    status = args[0]
                    self.status_var.set(status)
                    
                elif message_type == 'progress':
                    value = args[0]
                    self.progress_var.set(value)
                    
                elif message_type == 'stats':
                    stats_dict = args[0]
                    for key, value in stats_dict.items():
                        if key in self.stats_vars:
                            self.stats_vars[key].set(value)
                            
                elif message_type == 'summary':
                    summary = args[0]
                    self.summary_text.delete(1.0, tk.END)
                    self.summary_text.insert(tk.END, summary)
                    
                elif message_type == 'test_complete':
                    self.on_test_complete()
                    
        except queue.Empty:
            pass
        
        # Schedule next check
        self.root.after(100, self.process_messages)

    def start_extreme_test(self):
        """Bắt đầu extreme test"""
        if self.is_testing:
            messagebox.showwarning("Warning", "Test đang chạy!")
            return
        
        # Validate inputs
        try:
            max_conn = int(self.max_connections_var.get())
            stress_duration = int(self.stress_duration_var.get())
            ping_packets = int(self.ping_packets_var.get())
        except ValueError:
            messagebox.showerror("Error", "Vui lòng nhập số hợp lệ!")
            return
        
        # Confirm extreme test
        if not messagebox.askyesno("Xác nhận", 
                                  f"Bạn có chắc muốn chạy EXTREME TEST?\n\n"
                                  f"• Max Connections: {max_conn}\n"
                                  f"• Stress Duration: {stress_duration}s\n"
                                  f"• Ping Packets: {ping_packets}\n\n"
                                  f"Test này sẽ rất intensive!"):
            return
        
        self.start_test_thread(extreme=True, max_conn=max_conn, 
                             stress_duration=stress_duration, ping_packets=ping_packets)

    def start_quick_test(self):
        """Bắt đầu quick test"""
        if self.is_testing:
            messagebox.showwarning("Warning", "Test đang chạy!")
            return
        
        self.start_test_thread(extreme=False)

    def start_test_thread(self, extreme=True, **kwargs):
        """Bắt đầu test trong thread riêng"""
        self.is_testing = True
        self.start_extreme_btn.config(state=tk.DISABLED)
        self.start_quick_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        
        self.clear_log()
        self.update_status("Preparing test...")
        self.update_progress(0)
        
        # Start test thread
        if extreme:
            self.test_thread = threading.Thread(target=self.run_extreme_test_thread, kwargs=kwargs)
        else:
            self.test_thread = threading.Thread(target=self.run_quick_test_thread)
        
        self.test_thread.daemon = True
        self.test_thread.start()

    def run_extreme_test_thread(self, **kwargs):
        """Chạy extreme test trong thread"""
        try:
            start_time = time.time()
            
            self.log_message("🔥 Bắt đầu EXTREME WiFi Power Test!", "SUCCESS")
            self.update_status("Running extreme test...")
            
            # Customize tester parameters
            max_conn = kwargs.get('max_conn', 2000)
            stress_duration = kwargs.get('stress_duration', 45)
            ping_packets = kwargs.get('ping_packets', 2000)
            
            # Phase 1: Extreme Ping Flood
            self.log_message("🎯 PHASE 1: Extreme Ping Flood", "INFO")
            self.update_progress(10)
            self.update_status("Phase 1: Ping Flood...")
            
            for i, host in enumerate(["8.8.8.8", "1.1.1.1"]):
                if self.tester.stop_flag:
                    break
                    
                self.log_message(f"Testing ping flood to {host}...")
                result = self.tester.extreme_ping_flood(host, packets=ping_packets, threads=100)
                self.tester.results['extreme_ping'].append(result)
                
                self.log_message(f"✅ {host}: {result['packets_per_second']:.1f} pps, {result['packet_loss']:.1f}% loss", "SUCCESS")
                
                # Update stats
                self.update_stats({
                    'ping_avg': f"{result['avg_time']:.1f} ms",
                    'test_duration': f"{int(time.time() - start_time)}s"
                })
            
            # Phase 2: Massive Concurrent Connections
            if not self.tester.stop_flag:
                self.log_message("🎯 PHASE 2: Massive Concurrent Connections", "INFO")
                self.update_progress(30)
                self.update_status("Phase 2: Concurrent Connections...")
                
                for connections in [500, 1000, max_conn]:
                    if self.tester.stop_flag:
                        break
                        
                    self.log_message(f"Testing {connections} concurrent connections...")
                    result = self.tester.massive_concurrent_connections(connections)
                    self.tester.results['massive_concurrent'].append(result)
                    
                    self.log_message(f"✅ {connections} connections: {result['success_rate']:.1f}% success", "SUCCESS")
                    
                    # Update stats
                    self.update_stats({
                        'connections_success': f"{result['success_rate']:.1f}%",
                        'active_connections': str(result['successful']),
                        'test_duration': f"{int(time.time() - start_time)}s"
                    })
            
            # Phase 3: Bandwidth Saturation
            if not self.tester.stop_flag:
                self.log_message("🎯 PHASE 3: Bandwidth Saturation", "INFO")
                self.update_progress(50)
                self.update_status("Phase 3: Bandwidth Saturation...")
                
                result = self.tester.bandwidth_saturation_test(duration=stress_duration, threads=50)
                self.tester.results['bandwidth_saturation'].append(result)
                
                self.log_message(f"✅ Bandwidth: {result['avg_throughput_mbps']:.2f} Mbps", "SUCCESS")
                
                # Update stats
                self.update_stats({
                    'bandwidth_current': f"{result['avg_throughput_mbps']:.2f} Mbps",
                    'total_data': f"{result['total_mb_downloaded']:.1f} MB",
                    'test_duration': f"{int(time.time() - start_time)}s"
                })
            
            # Phase 4: Port Scan
            if not self.tester.stop_flag:
                self.log_message("🎯 PHASE 4: Port Scan Test", "INFO")
                self.update_progress(70)
                self.update_status("Phase 4: Port Scanning...")
                
                for host in ["8.8.8.8", "1.1.1.1"]:
                    if self.tester.stop_flag:
                        break
                        
                    try:
                        result = self.tester.port_scan_test(host)
                        self.tester.results['port_scan'].append(result)
                        self.log_message(f"✅ Port scan {host}: {len(result['open_ports'])} open ports", "SUCCESS")
                    except Exception as e:
                        self.log_message(f"❌ Port scan failed for {host}: {e}", "ERROR")
            
            # Phase 5: Async Test
            if not self.tester.stop_flag:
                self.log_message("🎯 PHASE 5: Extreme Async Test", "INFO")
                self.update_progress(85)
                self.update_status("Phase 5: Async Performance...")
                
                try:
                    result = asyncio.run(self.tester.extreme_async_test(1500))
                    self.tester.results['async_performance'].append(result)
                    self.log_message(f"✅ Async: {result['connections_per_second']:.1f} conn/sec", "SUCCESS")
                except Exception as e:
                    self.log_message(f"❌ Async test failed: {e}", "ERROR")
            
            # Phase 6: Connection Flood
            if not self.tester.stop_flag:
                self.log_message("🎯 PHASE 6: Connection Flood Test", "INFO")
                self.update_progress(95)
                self.update_status("Phase 6: Connection Flood...")
                
                result = self.tester.connection_flood_test(target_connections=3000, duration=30)
                self.tester.results['connection_flood'].append(result)
                self.log_message(f"✅ Flood: {result['connections_per_second']:.1f} conn/sec", "SUCCESS")
            
            # Complete
            if not self.tester.stop_flag:
                self.update_progress(100)
                self.update_status("Test completed!")
                self.log_message("🎉 EXTREME TEST HOÀN THÀNH!", "SUCCESS")
                
                # Generate summary
                summary = self.generate_test_summary()
                self.message_queue.put(('summary', summary))
            else:
                self.log_message("⚠️ Test bị dừng bởi người dùng", "WARNING")
                self.update_status("Test stopped by user")
            
        except Exception as e:
            self.log_message(f"❌ Lỗi trong quá trình test: {e}", "ERROR")
            self.update_status("Test failed!")
        
        finally:
            self.message_queue.put(('test_complete',))

    def run_quick_test_thread(self):
        """Chạy quick test trong thread"""
        try:
            start_time = time.time()
            
            self.log_message("⚡ Bắt đầu Quick WiFi Test!", "SUCCESS")
            self.update_status("Running quick test...")
            
            # Quick Ping Test
            self.update_progress(20)
            self.log_message("📡 Quick Ping Test...")
            result = self.tester.extreme_ping_flood("8.8.8.8", packets=500, threads=25)
            self.log_message(f"✅ Ping: {result['packets_per_second']:.1f} pps, {result['packet_loss']:.1f}% loss", "SUCCESS")
            
            # Quick Concurrent Test
            self.update_progress(50)
            self.log_message("🔗 Quick Concurrent Test...")
            result = self.tester.massive_concurrent_connections(500)
            self.log_message(f"✅ Concurrent: {result['success_rate']:.1f}% success rate", "SUCCESS")
            
            # Quick Async Test
            self.update_progress(80)
            self.log_message("🚀 Quick Async Test...")
            result = asyncio.run(self.tester.extreme_async_test(300))
            self.log_message(f"✅ Async: {result['connections_per_second']:.1f} conn/sec", "SUCCESS")
            
            self.update_progress(100)
            self.update_status("Quick test completed!")
            self.log_message("🎉 QUICK TEST HOÀN THÀNH!", "SUCCESS")
            
        except Exception as e:
            self.log_message(f"❌ Lỗi trong quick test: {e}", "ERROR")
            self.update_status("Quick test failed!")
        
        finally:
            self.message_queue.put(('test_complete',))

    def stop_test(self):
        """Dừng test"""
        if self.is_testing:
            self.tester.stop_flag = True
            self.log_message("⚠️ Đang dừng test...", "WARNING")
            self.update_status("Stopping test...")

    def on_test_complete(self):
        """Xử lý khi test hoàn thành"""
        self.is_testing = False
        self.tester.stop_flag = False
        
        self.start_extreme_btn.config(state=tk.NORMAL)
        self.start_quick_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)

    def clear_log(self):
        """Xóa log"""
        self.log_text.delete(1.0, tk.END)
        self.summary_text.delete(1.0, tk.END)
        
        # Reset stats
        for var in self.stats_vars.values():
            if 'ms' in var.get():
                var.set("0.0 ms")
            elif '%' in var.get():
                var.set("0%")
            elif 'Mbps' in var.get():
                var.set("0.0 Mbps")
            elif 'MB' in var.get():
                var.set("0.0 MB")
            elif 's' in var.get():
                var.set("0s")
            else:
                var.set("0")

    def save_results(self):
        """Lưu kết quả test"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"extreme_wifi_test_results_{timestamp}.txt"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("🔥 EXTREME WiFi POWER TEST RESULTS 🔥\n")
                f.write("="*80 + "\n")
                f.write(f"Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                
                # Log content
                f.write("📝 TEST LOG:\n")
                f.write("-"*40 + "\n")
                f.write(self.log_text.get(1.0, tk.END))
                f.write("\n")
                
                # Summary content
                f.write("📊 TEST SUMMARY:\n")
                f.write("-"*40 + "\n")
                f.write(self.summary_text.get(1.0, tk.END))
                
                # Raw results (JSON)
                f.write("\n📋 RAW RESULTS (JSON):\n")
                f.write("-"*40 + "\n")
                f.write(json.dumps(self.tester.results, indent=2, ensure_ascii=False))
            
            self.log_message(f"✅ Kết quả đã được lưu: {filename}", "SUCCESS")
            messagebox.showinfo("Success", f"Kết quả đã được lưu vào file:\n{filename}")
            
        except Exception as e:
            self.log_message(f"❌ Lỗi khi lưu file: {e}", "ERROR")
            messagebox.showerror("Error", f"Không thể lưu file: {e}")

    def generate_test_summary(self):
        """Tạo tóm tắt kết quả test"""
        summary = "🔥 EXTREME WiFi POWER TEST SUMMARY 🔥\n"
        summary += "="*80 + "\n\n"
        
        # Extreme Ping Results
        if self.tester.results['extreme_ping']:
            summary += "⚡ EXTREME PING FLOOD RESULTS:\n"
            for result in self.tester.results['extreme_ping']:
                summary += f"  {result['host']:15} | {result['packets_sent']:4d} packets | Loss: {result['packet_loss']:5.1f}% | Speed: {result['packets_per_second']:6.1f} pps\n"
            summary += "\n"
        
        # Massive Concurrent Results
        if self.tester.results['massive_concurrent']:
            summary += "💥 MASSIVE CONCURRENT RESULTS:\n"
            for result in self.tester.results['massive_concurrent']:
                summary += f"  {result['max_connections']:4d} connections | Success: {result['success_rate']:5.1f}% | Speed: {result['connections_per_second']:6.1f} conn/s\n"
            summary += "\n"
        
        # Bandwidth Saturation Results
        if self.tester.results['bandwidth_saturation']:
            summary += "🌊 BANDWIDTH SATURATION RESULTS:\n"
            for result in self.tester.results['bandwidth_saturation']:
                summary += f"  Downloaded: {result['total_mb_downloaded']:8.1f}MB | Throughput: {result['avg_throughput_mbps']:8.2f} Mbps\n"
                summary += f"  Success: {result['successful_downloads']:6d} | Failed: {result['failed_downloads']:6d} | Rate: {result['downloads_per_second']:6.1f} dl/s\n"
            summary += "\n"
        
        # Performance Evaluation
        summary += self.generate_performance_evaluation()
        
        return summary

    def generate_performance_evaluation(self):
        """Tạo đánh giá hiệu suất"""
        eval_text = "🎯 ĐÁNH GIÁ EXTREME PERFORMANCE:\n"
        eval_text += "-"*50 + "\n"
        
        scores = []
        
        # Đánh giá ping performance
        if self.tester.results['extreme_ping']:
            import statistics
            avg_pps = statistics.mean([r['packets_per_second'] for r in self.tester.results['extreme_ping']])
            avg_loss = statistics.mean([r['packet_loss'] for r in self.tester.results['extreme_ping']])
            
            if avg_pps > 500 and avg_loss < 5:
                ping_score = "🔥 EXTREME"
            elif avg_pps > 200 and avg_loss < 10:
                ping_score = "💪 VERY STRONG"
            elif avg_pps > 100 and avg_loss < 20:
                ping_score = "⚡ STRONG"
            else:
                ping_score = "📊 MODERATE"
                
            scores.append(("Ping Flood Performance", ping_score, f"{avg_pps:.1f} pps, {avg_loss:.1f}% loss"))
        
        # Đánh giá concurrent performance
        if self.tester.results['massive_concurrent']:
            max_conn_test = max(self.tester.results['massive_concurrent'], key=lambda x: x['max_connections'])
            
            if max_conn_test['success_rate'] > 95 and max_conn_test['max_connections'] >= 2000:
                conn_score = "🔥 EXTREME"
            elif max_conn_test['success_rate'] > 90 and max_conn_test['max_connections'] >= 1000:
                conn_score = "💪 VERY STRONG"
            elif max_conn_test['success_rate'] > 80 and max_conn_test['max_connections'] >= 500:
                conn_score = "⚡ STRONG"
            else:
                conn_score = "📊 MODERATE"
                
            scores.append(("Concurrent Connections", conn_score, f"{max_conn_test['max_connections']} conn, {max_conn_test['success_rate']:.1f}% success"))
        
        # Hiển thị scores
        for category, score, details in scores:
            eval_text += f"  {category:25} | {score:15} | {details}\n"
        
        # Tổng kết
        extreme_count = sum(1 for _, score, _ in scores if "EXTREME" in score)
        strong_count = sum(1 for _, score, _ in scores if "STRONG" in score)
        
        eval_text += "\n"
        if extreme_count >= 2:
            overall = "🔥🔥🔥 FIREWALL & WIFI CỰC MẠNH - EXTREME LEVEL! 🔥🔥🔥"
        elif extreme_count >= 1 or strong_count >= 2:
            overall = "💪💪 WIFI & FIREWALL RẤT MẠNH - VERY STRONG LEVEL! 💪💪"
        elif strong_count >= 1:
            overall = "⚡ WIFI & FIREWALL MẠNH - STRONG LEVEL! ⚡"
        else:
            overall = "📊 WIFI & FIREWALL MODERATE LEVEL"
        
        eval_text += f"🏆 TỔNG KẾT: {overall}\n"
        eval_text += f"⏰ Test hoàn thành lúc: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        
        return eval_text

    def run(self):
        """Chạy GUI"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            print("\nĐang thoát...")
            if self.is_testing:
                self.tester.stop_flag = True
            self.root.quit()

def main():
    """Main function"""
    try:
        app = ExtremeWiFiGUI()
        app.run()
    except Exception as e:
        print(f"Lỗi khởi động GUI: {e}")
        print("Hãy đảm bảo bạn đã cài đặt tất cả dependencies!")

if __name__ == "__main__":
    main()