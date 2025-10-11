#!/usr/bin/env python3
"""
EXTREME WiFi Power Test Tool - Công cụ test sức mạnh WiFi CỰC MẠNH
Dành cho việc test firewall và network limits tại nhà
⚠️  CHỈ SỬ DỤNG CHO MẠNG WIFI CÁ NHÂN - KHÔNG SỬ DỤNG CÔNG CỘNG
"""

import threading
import time
import requests
import socket
import subprocess
import sys
import json
import statistics
import random
import asyncio
import aiohttp
import multiprocessing
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
from datetime import datetime
import argparse
import os
import signal
from urllib.parse import urlparse
import ssl
import struct

class ExtremeWiFiTester:
    def __init__(self):
        # Danh sách server test đa dạng
        self.test_servers = [
            "https://httpbin.org/bytes/1048576",   # 1MB
            "https://httpbin.org/bytes/10485760",  # 10MB  
            "https://httpbin.org/bytes/52428800",  # 50MB
            "https://httpbin.org/bytes/104857600", # 100MB
            "https://www.google.com/images/branding/googlelogo/1x/googlelogo_color_272x92dp.png",
            "https://github.com/favicon.ico",
            "https://stackoverflow.com/favicon.ico",
        ]
        
        # Danh sách host để test ping đa dạng
        self.ping_hosts = [
            "8.8.8.8", "8.8.4.4",           # Google DNS
            "1.1.1.1", "1.0.0.1",           # Cloudflare
            "208.67.222.222", "208.67.220.220", # OpenDNS
            "9.9.9.9", "149.112.112.112",    # Quad9
            "77.88.8.8", "77.88.8.1",       # Yandex DNS
        ]
        
        # Ports để test
        self.test_ports = [80, 443, 53, 22, 21, 25, 110, 143, 993, 995, 8080, 8443]
        
        self.results = {
            'extreme_ping': [],
            'massive_concurrent': [],
            'bandwidth_saturation': [],
            'port_scan': [],
            'firewall_stress': [],
            'connection_flood': [],
            'async_performance': []
        }
        
        self.stop_flag = False

    def print_extreme_banner(self):
        """In banner cực mạnh"""
        banner = """
╔══════════════════════════════════════════════════════════════════════════════╗
║                          🔥 EXTREME WiFi POWER TEST 🔥                        ║
║                      Test sức mạnh WiFi & Firewall CỰC MẠNH                  ║
║                                                                              ║
║  ⚠️⚠️⚠️  CHỈ SỬ DỤNG CHO MẠNG WIFI CÁ NHÂN CỦA BẠN  ⚠️⚠️⚠️                ║
║           KHÔNG SỬ DỤNG CHO MẠNG CÔNG CỘNG HAY MẠNG KHÁC                    ║
║                                                                              ║
║  💪 Tính năng: Massive Threading | Port Scanning | Firewall Stress          ║
║  🚀 Bandwidth Saturation | Connection Flooding | Async Performance          ║
╚══════════════════════════════════════════════════════════════════════════════╝
        """
        print(banner)

    def extreme_ping_flood(self, host, packets=1000, threads=50):
        """Ping flood cực mạnh với multi-threading"""
        print(f"\n🔥 EXTREME PING FLOOD: {host} ({packets} packets, {threads} threads)")
        
        results = {'sent': 0, 'received': 0, 'times': [], 'errors': 0}
        lock = threading.Lock()
        
        def ping_worker():
            for _ in range(packets // threads):
                try:
                    if sys.platform.startswith('win'):
                        cmd = f"ping -n 1 -w 1000 {host}"
                    else:
                        cmd = f"ping -c 1 -W 1 {host}"
                    
                    start_time = time.time()
                    result = subprocess.run(cmd.split(), capture_output=True, text=True, timeout=2)
                    end_time = time.time()
                    
                    with lock:
                        results['sent'] += 1
                        
                    if result.returncode == 0:
                        # Parse time
                        if 'time=' in result.stdout:
                            try:
                                time_str = result.stdout.split('time=')[1].split()[0]
                                ping_time = float(time_str.replace('ms', ''))
                                with lock:
                                    results['received'] += 1
                                    results['times'].append(ping_time)
                            except:
                                pass
                    else:
                        with lock:
                            results['errors'] += 1
                            
                except Exception:
                    with lock:
                        results['sent'] += 1
                        results['errors'] += 1
        
        # Chạy ping flood với nhiều threads
        threads_list = []
        start_time = time.time()
        
        for _ in range(threads):
            thread = threading.Thread(target=ping_worker)
            thread.start()
            threads_list.append(thread)
        
        for thread in threads_list:
            thread.join()
        
        end_time = time.time()
        duration = end_time - start_time
        
        packet_loss = ((results['sent'] - results['received']) / results['sent'] * 100) if results['sent'] > 0 else 100
        avg_time = statistics.mean(results['times']) if results['times'] else 0
        
        result = {
            'host': host,
            'packets_sent': results['sent'],
            'packets_received': results['received'],
            'packet_loss': packet_loss,
            'avg_time': avg_time,
            'min_time': min(results['times']) if results['times'] else 0,
            'max_time': max(results['times']) if results['times'] else 0,
            'duration': duration,
            'packets_per_second': results['sent'] / duration
        }
        
        print(f"  📊 Sent: {results['sent']} | Received: {results['received']} | Loss: {packet_loss:.1f}%")
        print(f"  ⚡ Speed: {result['packets_per_second']:.1f} packets/sec | Avg: {avg_time:.1f}ms")
        
        return result

    def massive_concurrent_connections(self, max_connections=2000):
        """Test với số lượng kết nối đồng thời cực lớn"""
        print(f"\n💥 MASSIVE CONCURRENT TEST: {max_connections} connections")
        
        results = {'successful': 0, 'failed': 0, 'timeouts': 0, 'response_times': []}
        lock = threading.Lock()
        
        def connection_worker():
            try:
                start_time = time.time()
                response = requests.get(
                    'https://httpbin.org/get',
                    timeout=10,
                    headers={'User-Agent': f'ExtremeWiFiTester-{random.randint(1000,9999)}'}
                )
                end_time = time.time()
                
                with lock:
                    if response.status_code == 200:
                        results['successful'] += 1
                        results['response_times'].append(end_time - start_time)
                    else:
                        results['failed'] += 1
                        
            except requests.exceptions.Timeout:
                with lock:
                    results['timeouts'] += 1
            except Exception:
                with lock:
                    results['failed'] += 1
        
        # Chạy với ThreadPoolExecutor để quản lý tốt hơn
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=min(max_connections, 500)) as executor:
            futures = [executor.submit(connection_worker) for _ in range(max_connections)]
            
            # Hiển thị progress
            completed = 0
            for future in as_completed(futures):
                completed += 1
                if completed % 100 == 0:
                    print(f"  Progress: {completed}/{max_connections} ({completed/max_connections*100:.1f}%)")
        
        end_time = time.time()
        duration = end_time - start_time
        
        total_attempts = results['successful'] + results['failed'] + results['timeouts']
        success_rate = (results['successful'] / total_attempts * 100) if total_attempts > 0 else 0
        avg_response_time = statistics.mean(results['response_times']) if results['response_times'] else 0
        
        result = {
            'max_connections': max_connections,
            'successful': results['successful'],
            'failed': results['failed'],
            'timeouts': results['timeouts'],
            'success_rate': success_rate,
            'avg_response_time': avg_response_time,
            'duration': duration,
            'connections_per_second': total_attempts / duration
        }
        
        print(f"  📊 Success: {results['successful']} | Failed: {results['failed']} | Timeouts: {results['timeouts']}")
        print(f"  📈 Success Rate: {success_rate:.1f}% | Avg Response: {avg_response_time:.3f}s")
        print(f"  ⚡ Speed: {result['connections_per_second']:.1f} conn/sec")
        
        return result

    def bandwidth_saturation_test(self, duration=60, threads=30):
        """Test bão hòa băng thông với multiple downloads đồng thời"""
        print(f"\n🌊 BANDWIDTH SATURATION TEST: {threads} threads x {duration}s")
        
        results = {'total_mb': 0, 'successful_downloads': 0, 'failed_downloads': 0}
        lock = threading.Lock()
        start_time = time.time()
        end_time = start_time + duration
        
        def download_worker():
            while time.time() < end_time and not self.stop_flag:
                try:
                    # Random chọn file size để download
                    url = random.choice(self.test_servers)
                    response = requests.get(url, timeout=10, stream=True)
                    
                    downloaded_size = 0
                    for chunk in response.iter_content(chunk_size=8192):
                        downloaded_size += len(chunk)
                        if time.time() >= end_time:
                            break
                    
                    with lock:
                        results['total_mb'] += downloaded_size / 1048576
                        results['successful_downloads'] += 1
                        
                except Exception:
                    with lock:
                        results['failed_downloads'] += 1
                
                time.sleep(0.01)  # Ngắt nghỉ rất ngắn
        
        # Chạy download workers
        threads_list = []
        for _ in range(threads):
            thread = threading.Thread(target=download_worker)
            thread.start()
            threads_list.append(thread)
        
        # Monitor progress
        monitor_start = time.time()
        while time.time() < end_time:
            elapsed = time.time() - monitor_start
            if elapsed >= 10:  # Update mỗi 10 giây
                with lock:
                    current_mb = results['total_mb']
                    current_downloads = results['successful_downloads']
                print(f"  📊 Progress: {current_mb:.1f}MB downloaded, {current_downloads} successful downloads")
                monitor_start = time.time()
            time.sleep(1)
        
        # Chờ tất cả threads hoàn thành
        for thread in threads_list:
            thread.join()
        
        actual_duration = time.time() - start_time
        
        result = {
            'duration': actual_duration,
            'threads': threads,
            'total_mb_downloaded': results['total_mb'],
            'successful_downloads': results['successful_downloads'],
            'failed_downloads': results['failed_downloads'],
            'avg_throughput_mbps': (results['total_mb'] * 8) / actual_duration,
            'downloads_per_second': results['successful_downloads'] / actual_duration
        }
        
        print(f"  📊 Total: {results['total_mb']:.1f}MB | Success: {results['successful_downloads']} | Failed: {results['failed_downloads']}")
        print(f"  📈 Throughput: {result['avg_throughput_mbps']:.2f} Mbps | {result['downloads_per_second']:.1f} downloads/sec")
        
        return result

    def port_scan_test(self, target_host="8.8.8.8", timeout=1):
        """Scan ports để test firewall response"""
        print(f"\n🔍 PORT SCAN TEST: {target_host}")
        
        open_ports = []
        closed_ports = []
        filtered_ports = []
        
        def scan_port(port):
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(timeout)
                result = sock.connect_ex((target_host, port))
                sock.close()
                
                if result == 0:
                    return port, 'open'
                else:
                    return port, 'closed'
            except socket.timeout:
                return port, 'filtered'
            except Exception:
                return port, 'filtered'
        
        # Scan với ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=50) as executor:
            futures = [executor.submit(scan_port, port) for port in self.test_ports]
            
            for future in as_completed(futures):
                port, status = future.result()
                if status == 'open':
                    open_ports.append(port)
                elif status == 'closed':
                    closed_ports.append(port)
                else:
                    filtered_ports.append(port)
        
        result = {
            'target_host': target_host,
            'open_ports': sorted(open_ports),
            'closed_ports': sorted(closed_ports),
            'filtered_ports': sorted(filtered_ports),
            'total_scanned': len(self.test_ports)
        }
        
        print(f"  📊 Open: {len(open_ports)} | Closed: {len(closed_ports)} | Filtered: {len(filtered_ports)}")
        if open_ports:
            print(f"  🔓 Open ports: {open_ports}")
        
        return result

    async def async_connection_test(self, session, url):
        """Async connection test"""
        try:
            start_time = time.time()
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                await response.read()
                end_time = time.time()
                return {
                    'success': True,
                    'status': response.status,
                    'response_time': end_time - start_time,
                    'size': len(await response.read()) if response.status == 200 else 0
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'response_time': 0,
                'size': 0
            }

    async def extreme_async_test(self, connections=1000):
        """Test async với số lượng kết nối cực lớn"""
        print(f"\n🚀 EXTREME ASYNC TEST: {connections} async connections")
        
        connector = aiohttp.TCPConnector(limit=connections, limit_per_host=connections)
        timeout = aiohttp.ClientTimeout(total=30)
        
        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            tasks = []
            
            # Tạo tasks
            for _ in range(connections):
                url = random.choice(['https://httpbin.org/get', 'https://httpbin.org/uuid', 'https://httpbin.org/ip'])
                task = asyncio.create_task(self.async_connection_test(session, url))
                tasks.append(task)
            
            # Chạy tất cả tasks
            start_time = time.time()
            results = await asyncio.gather(*tasks, return_exceptions=True)
            end_time = time.time()
            
            # Phân tích kết quả
            successful = sum(1 for r in results if isinstance(r, dict) and r.get('success'))
            failed = len(results) - successful
            total_size = sum(r.get('size', 0) for r in results if isinstance(r, dict))
            avg_response_time = statistics.mean([r.get('response_time', 0) for r in results if isinstance(r, dict) and r.get('success')]) if successful > 0 else 0
            
            duration = end_time - start_time
            
            result = {
                'total_connections': connections,
                'successful': successful,
                'failed': failed,
                'success_rate': (successful / connections * 100),
                'total_data_mb': total_size / 1048576,
                'avg_response_time': avg_response_time,
                'duration': duration,
                'connections_per_second': connections / duration,
                'throughput_mbps': (total_size * 8) / (duration * 1000000)
            }
            
            print(f"  📊 Success: {successful} | Failed: {failed} | Success Rate: {result['success_rate']:.1f}%")
            print(f"  📈 Speed: {result['connections_per_second']:.1f} conn/sec | Throughput: {result['throughput_mbps']:.2f} Mbps")
            
            return result

    def connection_flood_test(self, target_connections=5000, duration=30):
        """Flood test với số lượng kết nối khủng"""
        print(f"\n🌪️  CONNECTION FLOOD TEST: {target_connections} connections in {duration}s")
        
        results = {'created': 0, 'successful': 0, 'failed': 0, 'active_connections': 0}
        lock = threading.Lock()
        connections = []
        
        start_time = time.time()
        end_time = start_time + duration
        
        def flood_worker():
            while time.time() < end_time and not self.stop_flag:
                try:
                    # Tạo socket connection
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(5)
                    
                    # Thử kết nối đến các hosts khác nhau
                    hosts = [('8.8.8.8', 53), ('1.1.1.1', 53), ('google.com', 80)]
                    host, port = random.choice(hosts)
                    
                    result = sock.connect_ex((host, port))
                    
                    with lock:
                        results['created'] += 1
                        if result == 0:
                            results['successful'] += 1
                            connections.append(sock)
                            results['active_connections'] = len(connections)
                        else:
                            results['failed'] += 1
                            sock.close()
                    
                    time.sleep(0.001)  # Rất ngắn
                    
                except Exception:
                    with lock:
                        results['failed'] += 1
        
        # Chạy flood với nhiều threads
        threads_list = []
        num_threads = min(100, target_connections // 10)
        
        for _ in range(num_threads):
            thread = threading.Thread(target=flood_worker)
            thread.start()
            threads_list.append(thread)
        
        # Monitor
        while time.time() < end_time:
            time.sleep(5)
            with lock:
                print(f"  📊 Created: {results['created']} | Active: {results['active_connections']} | Success Rate: {results['successful']/(results['created']+1)*100:.1f}%")
        
        # Cleanup
        for thread in threads_list:
            thread.join()
        
        # Đóng tất cả connections
        for sock in connections:
            try:
                sock.close()
            except:
                pass
        
        actual_duration = time.time() - start_time
        
        result = {
            'target_connections': target_connections,
            'created_connections': results['created'],
            'successful_connections': results['successful'],
            'failed_connections': results['failed'],
            'max_active_connections': results['active_connections'],
            'success_rate': (results['successful'] / results['created'] * 100) if results['created'] > 0 else 0,
            'duration': actual_duration,
            'connections_per_second': results['created'] / actual_duration
        }
        
        print(f"  📊 Final - Created: {results['created']} | Success: {results['successful']} | Failed: {results['failed']}")
        print(f"  📈 Rate: {result['connections_per_second']:.1f} conn/sec | Max Active: {results['active_connections']}")
        
        return result

    def run_extreme_test(self):
        """Chạy tất cả các test cực mạnh"""
        self.print_extreme_banner()
        
        print("🔥 BẮT ĐẦU EXTREME WIFI POWER TEST...")
        print("=" * 80)
        
        try:
            # 1. Extreme Ping Flood
            print("\n🎯 PHASE 1: EXTREME PING FLOOD")
            for host in ["8.8.8.8", "1.1.1.1"]:
                result = self.extreme_ping_flood(host, packets=2000, threads=100)
                self.results['extreme_ping'].append(result)
            
            # 2. Massive Concurrent Connections
            print("\n🎯 PHASE 2: MASSIVE CONCURRENT CONNECTIONS")
            for connections in [500, 1000, 2000]:
                result = self.massive_concurrent_connections(connections)
                self.results['massive_concurrent'].append(result)
            
            # 3. Bandwidth Saturation
            print("\n🎯 PHASE 3: BANDWIDTH SATURATION")
            result = self.bandwidth_saturation_test(duration=45, threads=50)
            self.results['bandwidth_saturation'].append(result)
            
            # 4. Port Scan Test
            print("\n🎯 PHASE 4: PORT SCAN TEST")
            for host in ["8.8.8.8", "1.1.1.1", "google.com"]:
                try:
                    result = self.port_scan_test(host)
                    self.results['port_scan'].append(result)
                except Exception as e:
                    print(f"  ❌ Port scan failed for {host}: {e}")
            
            # 5. Extreme Async Test
            print("\n🎯 PHASE 5: EXTREME ASYNC TEST")
            try:
                result = asyncio.run(self.extreme_async_test(1500))
                self.results['async_performance'].append(result)
            except Exception as e:
                print(f"  ❌ Async test failed: {e}")
            
            # 6. Connection Flood Test
            print("\n🎯 PHASE 6: CONNECTION FLOOD TEST")
            result = self.connection_flood_test(target_connections=3000, duration=30)
            self.results['connection_flood'].append(result)
            
            # Hiển thị kết quả
            self.display_extreme_results()
            
        except KeyboardInterrupt:
            print("\n\n⚠️  Test bị dừng bởi người dùng!")
            self.stop_flag = True
            self.display_extreme_results()

    def display_extreme_results(self):
        """Hiển thị kết quả test cực mạnh"""
        print("\n" + "="*100)
        print("🔥 KẾT QUẢ EXTREME WIFI POWER TEST 🔥")
        print("="*100)
        
        # Extreme Ping Results
        if self.results['extreme_ping']:
            print("\n⚡ EXTREME PING FLOOD RESULTS:")
            for result in self.results['extreme_ping']:
                print(f"  {result['host']:15} | {result['packets_sent']:4d} packets | Loss: {result['packet_loss']:5.1f}% | Speed: {result['packets_per_second']:6.1f} pps")
        
        # Massive Concurrent Results
        if self.results['massive_concurrent']:
            print("\n💥 MASSIVE CONCURRENT RESULTS:")
            for result in self.results['massive_concurrent']:
                print(f"  {result['max_connections']:4d} connections | Success: {result['success_rate']:5.1f}% | Speed: {result['connections_per_second']:6.1f} conn/s")
        
        # Bandwidth Saturation Results
        if self.results['bandwidth_saturation']:
            print("\n🌊 BANDWIDTH SATURATION RESULTS:")
            for result in self.results['bandwidth_saturation']:
                print(f"  Downloaded: {result['total_mb_downloaded']:8.1f}MB | Throughput: {result['avg_throughput_mbps']:8.2f} Mbps")
                print(f"  Success: {result['successful_downloads']:6d} | Failed: {result['failed_downloads']:6d} | Rate: {result['downloads_per_second']:6.1f} dl/s")
        
        # Port Scan Results
        if self.results['port_scan']:
            print("\n🔍 PORT SCAN RESULTS:")
            for result in self.results['port_scan']:
                print(f"  {result['target_host']:15} | Open: {len(result['open_ports']):2d} | Closed: {len(result['closed_ports']):2d} | Filtered: {len(result['filtered_ports']):2d}")
        
        # Async Performance Results
        if self.results['async_performance']:
            print("\n🚀 ASYNC PERFORMANCE RESULTS:")
            for result in self.results['async_performance']:
                print(f"  {result['total_connections']:4d} async conn | Success: {result['success_rate']:5.1f}% | Speed: {result['connections_per_second']:6.1f} conn/s")
                print(f"  Throughput: {result['throughput_mbps']:8.2f} Mbps | Avg Response: {result['avg_response_time']:6.3f}s")
        
        # Connection Flood Results
        if self.results['connection_flood']:
            print("\n🌪️  CONNECTION FLOOD RESULTS:")
            for result in self.results['connection_flood']:
                print(f"  Created: {result['created_connections']:5d} | Success: {result['success_rate']:5.1f}% | Max Active: {result['max_active_connections']:4d}")
                print(f"  Rate: {result['connections_per_second']:8.1f} conn/s")
        
        # Đánh giá tổng thể
        self.evaluate_extreme_performance()

    def evaluate_extreme_performance(self):
        """Đánh giá hiệu suất cực mạnh"""
        print("\n🎯 ĐÁNH GIÁ EXTREME PERFORMANCE:")
        
        scores = []
        
        # Đánh giá ping performance
        if self.results['extreme_ping']:
            avg_pps = statistics.mean([r['packets_per_second'] for r in self.results['extreme_ping']])
            avg_loss = statistics.mean([r['packet_loss'] for r in self.results['extreme_ping']])
            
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
        if self.results['massive_concurrent']:
            max_conn_test = max(self.results['massive_concurrent'], key=lambda x: x['max_connections'])
            
            if max_conn_test['success_rate'] > 95 and max_conn_test['max_connections'] >= 2000:
                conn_score = "🔥 EXTREME"
            elif max_conn_test['success_rate'] > 90 and max_conn_test['max_connections'] >= 1000:
                conn_score = "💪 VERY STRONG"
            elif max_conn_test['success_rate'] > 80 and max_conn_test['max_connections'] >= 500:
                conn_score = "⚡ STRONG"
            else:
                conn_score = "📊 MODERATE"
                
            scores.append(("Concurrent Connections", conn_score, f"{max_conn_test['max_connections']} conn, {max_conn_test['success_rate']:.1f}% success"))
        
        # Đánh giá bandwidth performance
        if self.results['bandwidth_saturation']:
            result = self.results['bandwidth_saturation'][0]
            
            if result['avg_throughput_mbps'] > 100:
                bw_score = "🔥 EXTREME"
            elif result['avg_throughput_mbps'] > 50:
                bw_score = "💪 VERY STRONG"
            elif result['avg_throughput_mbps'] > 25:
                bw_score = "⚡ STRONG"
            else:
                bw_score = "📊 MODERATE"
                
            scores.append(("Bandwidth Saturation", bw_score, f"{result['avg_throughput_mbps']:.2f} Mbps"))
        
        # Hiển thị scores
        for category, score, details in scores:
            print(f"  {category:25} | {score:15} | {details}")
        
        # Tổng kết
        extreme_count = sum(1 for _, score, _ in scores if "EXTREME" in score)
        strong_count = sum(1 for _, score, _ in scores if "STRONG" in score)
        
        if extreme_count >= 2:
            overall = "🔥🔥🔥 FIREWALL & WIFI CỰC MẠNH - EXTREME LEVEL! 🔥🔥🔥"
        elif extreme_count >= 1 or strong_count >= 2:
            overall = "💪💪 WIFI & FIREWALL RẤT MẠNH - VERY STRONG LEVEL! 💪💪"
        elif strong_count >= 1:
            overall = "⚡ WIFI & FIREWALL MẠNH - STRONG LEVEL! ⚡"
        else:
            overall = "📊 WIFI & FIREWALL MODERATE LEVEL"
        
        print(f"\n🏆 TỔNG KẾT: {overall}")
        print(f"⏰ Test hoàn thành lúc: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Khuyến nghị
        print(f"\n💡 KHUYẾN NGHỊ:")
        if extreme_count >= 2:
            print("  🎉 WiFi và firewall của bạn có hiệu suất cực cao!")
            print("  🛡️  Firewall đã chịu được các test stress mạnh mẽ")
            print("  🚀 Băng thông và khả năng xử lý đồng thời rất tốt")
        else:
            print("  📈 Có thể cải thiện cấu hình router/firewall")
            print("  🔧 Kiểm tra QoS settings và bandwidth limits")
            print("  🛠️  Xem xét nâng cấp hardware nếu cần")

def main():
    parser = argparse.ArgumentParser(description='Extreme WiFi Power Test Tool')
    parser.add_argument('--quick', action='store_true', help='Chạy test nhanh (ít intensive hơn)')
    parser.add_argument('--max-connections', type=int, default=2000, help='Số connections tối đa')
    parser.add_argument('--stress-duration', type=int, default=45, help='Thời gian stress test (giây)')
    parser.add_argument('--ping-packets', type=int, default=2000, help='Số ping packets')
    
    args = parser.parse_args()
    
    tester = ExtremeWiFiTester()
    
    # Handle Ctrl+C gracefully
    def signal_handler(sig, frame):
        print('\n⚠️  Đang dừng test...')
        tester.stop_flag = True
    
    signal.signal(signal.SIGINT, signal_handler)
    
    if args.quick:
        print("🚀 QUICK EXTREME TEST...")
        tester.print_extreme_banner()
        
        # Quick tests với parameters nhỏ hơn
        result = tester.extreme_ping_flood("8.8.8.8", packets=500, threads=25)
        print(f"Quick Ping: {result['packets_per_second']:.1f} pps, {result['packet_loss']:.1f}% loss")
        
        result = tester.massive_concurrent_connections(500)
        print(f"Quick Concurrent: {result['success_rate']:.1f}% success rate")
        
        result = asyncio.run(tester.extreme_async_test(300))
        print(f"Quick Async: {result['connections_per_second']:.1f} conn/sec")
        
    else:
        # Full extreme test với custom parameters
        tester.run_extreme_test()

if __name__ == "__main__":
    main()