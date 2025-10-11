#!/usr/bin/env python3
"""
WiFi Power Test Tool - Công cụ test sức mạnh WiFi tại nhà
Chỉ sử dụng để test mạng WiFi cá nhân, không sử dụng cho mạng công cộng
"""

import threading
import time
import requests
import socket
import subprocess
import sys
import json
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import argparse

class WiFiPowerTester:
    def __init__(self):
        self.test_servers = [
            "https://httpbin.org/bytes/1048576",  # 1MB test file
            "https://httpbin.org/bytes/5242880",  # 5MB test file  
            "https://httpbin.org/bytes/10485760", # 10MB test file
        ]
        self.ping_hosts = [
            "8.8.8.8",      # Google DNS
            "1.1.1.1",      # Cloudflare DNS
            "208.67.222.222" # OpenDNS
        ]
        self.results = {
            'bandwidth': {'download': [], 'upload': []},
            'ping': [],
            'latency': [],
            'concurrent_connections': [],
            'stress_test': []
        }

    def print_banner(self):
        """In banner của tool"""
        banner = """
╔══════════════════════════════════════════════════════════════╗
║                    WiFi POWER TEST TOOL                      ║
║              Test sức mạnh WiFi tại nhà của bạn              ║
║                                                              ║
║  ⚠️  CHỈ SỬ DỤNG CHO MẠNG WIFI CÁ NHÂN                     ║
║      KHÔNG SỬ DỤNG CHO MẠNG CÔNG CỘNG                       ║
╚══════════════════════════════════════════════════════════════╝
        """
        print(banner)

    def test_ping(self, host, count=10):
        """Test ping đến một host"""
        try:
            if sys.platform.startswith('win'):
                cmd = f"ping -n {count} {host}"
            else:
                cmd = f"ping -c {count} {host}"
            
            result = subprocess.run(cmd.split(), capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                # Parse ping results
                lines = result.stdout.split('\n')
                times = []
                for line in lines:
                    if 'time=' in line:
                        try:
                            time_str = line.split('time=')[1].split()[0]
                            times.append(float(time_str.replace('ms', '')))
                        except:
                            continue
                
                if times:
                    return {
                        'host': host,
                        'avg_ping': statistics.mean(times),
                        'min_ping': min(times),
                        'max_ping': max(times),
                        'packet_loss': 0
                    }
            
            return {'host': host, 'avg_ping': 9999, 'min_ping': 9999, 'max_ping': 9999, 'packet_loss': 100}
            
        except Exception as e:
            print(f"Lỗi ping {host}: {e}")
            return {'host': host, 'avg_ping': 9999, 'min_ping': 9999, 'max_ping': 9999, 'packet_loss': 100}

    def test_download_speed(self, url, timeout=30):
        """Test tốc độ download"""
        try:
            start_time = time.time()
            response = requests.get(url, timeout=timeout, stream=True)
            
            total_size = 0
            for chunk in response.iter_content(chunk_size=8192):
                total_size += len(chunk)
            
            end_time = time.time()
            duration = end_time - start_time
            
            if duration > 0:
                speed_mbps = (total_size * 8) / (duration * 1000000)  # Convert to Mbps
                return {
                    'size_mb': total_size / 1048576,
                    'duration': duration,
                    'speed_mbps': speed_mbps,
                    'success': True
                }
            
        except Exception as e:
            print(f"Lỗi download test: {e}")
            
        return {'size_mb': 0, 'duration': 0, 'speed_mbps': 0, 'success': False}

    def test_upload_speed(self, size_mb=1):
        """Test tốc độ upload (giả lập)"""
        try:
            # Tạo dữ liệu test
            data = b'0' * (size_mb * 1048576)
            
            start_time = time.time()
            
            # Upload test đến httpbin
            response = requests.post(
                'https://httpbin.org/post',
                data=data,
                timeout=30,
                headers={'Content-Type': 'application/octet-stream'}
            )
            
            end_time = time.time()
            duration = end_time - start_time
            
            if response.status_code == 200 and duration > 0:
                speed_mbps = (len(data) * 8) / (duration * 1000000)
                return {
                    'size_mb': size_mb,
                    'duration': duration,
                    'speed_mbps': speed_mbps,
                    'success': True
                }
                
        except Exception as e:
            print(f"Lỗi upload test: {e}")
            
        return {'size_mb': 0, 'duration': 0, 'speed_mbps': 0, 'success': False}

    def concurrent_connection_test(self, num_connections=50):
        """Test khả năng xử lý nhiều kết nối đồng thời"""
        print(f"\n🔄 Testing {num_connections} concurrent connections...")
        
        def single_request():
            try:
                start_time = time.time()
                response = requests.get('https://httpbin.org/get', timeout=10)
                end_time = time.time()
                
                if response.status_code == 200:
                    return {
                        'success': True,
                        'response_time': end_time - start_time,
                        'status_code': response.status_code
                    }
            except Exception as e:
                return {
                    'success': False,
                    'response_time': 0,
                    'error': str(e)
                }
        
        successful_connections = 0
        total_response_time = 0
        
        with ThreadPoolExecutor(max_workers=num_connections) as executor:
            futures = [executor.submit(single_request) for _ in range(num_connections)]
            
            for future in as_completed(futures):
                result = future.result()
                if result and result.get('success'):
                    successful_connections += 1
                    total_response_time += result.get('response_time', 0)
        
        success_rate = (successful_connections / num_connections) * 100
        avg_response_time = total_response_time / successful_connections if successful_connections > 0 else 0
        
        return {
            'total_connections': num_connections,
            'successful_connections': successful_connections,
            'success_rate': success_rate,
            'avg_response_time': avg_response_time
        }

    def stress_test(self, duration_seconds=60, threads=20):
        """Stress test mạng trong thời gian nhất định"""
        print(f"\n💪 Stress test: {threads} threads trong {duration_seconds} giây...")
        
        start_time = time.time()
        end_time = start_time + duration_seconds
        
        results = {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'total_data_mb': 0
        }
        
        def stress_worker():
            while time.time() < end_time:
                try:
                    response = requests.get('https://httpbin.org/bytes/102400', timeout=5)  # 100KB
                    results['total_requests'] += 1
                    
                    if response.status_code == 200:
                        results['successful_requests'] += 1
                        results['total_data_mb'] += 0.1  # 100KB = 0.1MB
                    else:
                        results['failed_requests'] += 1
                        
                except Exception:
                    results['total_requests'] += 1
                    results['failed_requests'] += 1
                
                time.sleep(0.1)  # Ngắt nghỉ ngắn
        
        threads_list = []
        for _ in range(threads):
            thread = threading.Thread(target=stress_worker)
            thread.start()
            threads_list.append(thread)
        
        # Chờ tất cả threads hoàn thành
        for thread in threads_list:
            thread.join()
        
        actual_duration = time.time() - start_time
        
        return {
            'duration': actual_duration,
            'threads': threads,
            'total_requests': results['total_requests'],
            'successful_requests': results['successful_requests'],
            'failed_requests': results['failed_requests'],
            'success_rate': (results['successful_requests'] / results['total_requests'] * 100) if results['total_requests'] > 0 else 0,
            'requests_per_second': results['total_requests'] / actual_duration,
            'total_data_mb': results['total_data_mb'],
            'throughput_mbps': (results['total_data_mb'] * 8) / actual_duration
        }

    def run_full_test(self):
        """Chạy tất cả các test"""
        self.print_banner()
        
        print("🚀 Bắt đầu test sức mạnh WiFi...")
        print("=" * 60)
        
        # 1. Ping Test
        print("\n📡 Testing Ping & Latency...")
        for host in self.ping_hosts:
            print(f"  Ping {host}...", end=" ")
            result = self.test_ping(host)
            self.results['ping'].append(result)
            print(f"✅ {result['avg_ping']:.1f}ms")
        
        # 2. Download Speed Test
        print("\n⬇️  Testing Download Speed...")
        for i, url in enumerate(self.test_servers):
            print(f"  Test {i+1}/3...", end=" ")
            result = self.test_download_speed(url)
            if result['success']:
                self.results['bandwidth']['download'].append(result)
                print(f"✅ {result['speed_mbps']:.2f} Mbps")
            else:
                print("❌ Failed")
        
        # 3. Upload Speed Test
        print("\n⬆️  Testing Upload Speed...")
        for size in [1, 2, 5]:
            print(f"  Upload {size}MB...", end=" ")
            result = self.test_upload_speed(size)
            if result['success']:
                self.results['bandwidth']['upload'].append(result)
                print(f"✅ {result['speed_mbps']:.2f} Mbps")
            else:
                print("❌ Failed")
        
        # 4. Concurrent Connections Test
        print("\n🔗 Testing Concurrent Connections...")
        for connections in [10, 25, 50, 100]:
            result = self.concurrent_connection_test(connections)
            self.results['concurrent_connections'].append(result)
            print(f"  {connections} connections: {result['success_rate']:.1f}% success")
        
        # 5. Stress Test
        print("\n💪 Running Stress Test...")
        stress_result = self.stress_test(duration_seconds=30, threads=15)
        self.results['stress_test'].append(stress_result)
        
        # Hiển thị kết quả
        self.display_results()

    def display_results(self):
        """Hiển thị kết quả test"""
        print("\n" + "="*80)
        print("📊 KẾT QUẢ TEST SỨC MẠNH WIFI")
        print("="*80)
        
        # Ping Results
        print("\n📡 PING & LATENCY:")
        for result in self.results['ping']:
            print(f"  {result['host']:15} | Avg: {result['avg_ping']:6.1f}ms | Min: {result['min_ping']:6.1f}ms | Max: {result['max_ping']:6.1f}ms")
        
        # Download Speed
        if self.results['bandwidth']['download']:
            print("\n⬇️  DOWNLOAD SPEED:")
            download_speeds = [r['speed_mbps'] for r in self.results['bandwidth']['download']]
            print(f"  Average: {statistics.mean(download_speeds):8.2f} Mbps")
            print(f"  Maximum: {max(download_speeds):8.2f} Mbps")
            print(f"  Minimum: {min(download_speeds):8.2f} Mbps")
        
        # Upload Speed
        if self.results['bandwidth']['upload']:
            print("\n⬆️  UPLOAD SPEED:")
            upload_speeds = [r['speed_mbps'] for r in self.results['bandwidth']['upload']]
            print(f"  Average: {statistics.mean(upload_speeds):8.2f} Mbps")
            print(f"  Maximum: {max(upload_speeds):8.2f} Mbps")
            print(f"  Minimum: {min(upload_speeds):8.2f} Mbps")
        
        # Concurrent Connections
        print("\n🔗 CONCURRENT CONNECTIONS:")
        for result in self.results['concurrent_connections']:
            print(f"  {result['total_connections']:3d} connections | Success: {result['success_rate']:6.1f}% | Avg Response: {result['avg_response_time']:6.3f}s")
        
        # Stress Test
        if self.results['stress_test']:
            stress = self.results['stress_test'][0]
            print(f"\n💪 STRESS TEST ({stress['duration']:.1f}s):")
            print(f"  Total Requests:     {stress['total_requests']:6d}")
            print(f"  Successful:         {stress['successful_requests']:6d} ({stress['success_rate']:.1f}%)")
            print(f"  Failed:             {stress['failed_requests']:6d}")
            print(f"  Requests/sec:       {stress['requests_per_second']:6.1f}")
            print(f"  Throughput:         {stress['throughput_mbps']:6.2f} Mbps")
        
        # Đánh giá tổng thể
        self.evaluate_performance()

    def evaluate_performance(self):
        """Đánh giá hiệu suất WiFi"""
        print("\n🎯 ĐÁNH GIÁ TỔNG THỂ:")
        
        # Đánh giá ping
        avg_pings = [r['avg_ping'] for r in self.results['ping'] if r['avg_ping'] < 9999]
        if avg_pings:
            avg_ping = statistics.mean(avg_pings)
            if avg_ping < 20:
                ping_rating = "Xuất sắc"
            elif avg_ping < 50:
                ping_rating = "Tốt"
            elif avg_ping < 100:
                ping_rating = "Trung bình"
            else:
                ping_rating = "Kém"
            print(f"  Ping/Latency:       {ping_rating} ({avg_ping:.1f}ms)")
        
        # Đánh giá tốc độ download
        if self.results['bandwidth']['download']:
            download_speeds = [r['speed_mbps'] for r in self.results['bandwidth']['download']]
            avg_download = statistics.mean(download_speeds)
            if avg_download > 100:
                download_rating = "Xuất sắc"
            elif avg_download > 50:
                download_rating = "Tốt"
            elif avg_download > 25:
                download_rating = "Trung bình"
            else:
                download_rating = "Kém"
            print(f"  Download Speed:     {download_rating} ({avg_download:.1f} Mbps)")
        
        # Đánh giá khả năng xử lý concurrent
        if self.results['concurrent_connections']:
            high_conn_test = [r for r in self.results['concurrent_connections'] if r['total_connections'] >= 50]
            if high_conn_test:
                success_rate = high_conn_test[0]['success_rate']
                if success_rate > 95:
                    conn_rating = "Xuất sắc"
                elif success_rate > 85:
                    conn_rating = "Tốt"
                elif success_rate > 70:
                    conn_rating = "Trung bình"
                else:
                    conn_rating = "Kém"
                print(f"  Concurrent Handling: {conn_rating} ({success_rate:.1f}%)")
        
        print("\n✅ Test hoàn thành!")
        print(f"⏰ Thời gian: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

def main():
    parser = argparse.ArgumentParser(description='WiFi Power Test Tool')
    parser.add_argument('--quick', action='store_true', help='Chạy test nhanh (ít test hơn)')
    parser.add_argument('--stress-time', type=int, default=30, help='Thời gian stress test (giây)')
    parser.add_argument('--stress-threads', type=int, default=15, help='Số threads cho stress test')
    
    args = parser.parse_args()
    
    tester = WiFiPowerTester()
    
    if args.quick:
        print("🚀 Chạy Quick Test...")
        tester.print_banner()
        
        # Quick ping test
        print("📡 Quick Ping Test...")
        result = tester.test_ping("8.8.8.8", count=5)
        print(f"Ping Google DNS: {result['avg_ping']:.1f}ms")
        
        # Quick download test
        print("⬇️  Quick Download Test...")
        result = tester.test_download_speed("https://httpbin.org/bytes/5242880")
        if result['success']:
            print(f"Download Speed: {result['speed_mbps']:.2f} Mbps")
        
        # Quick concurrent test
        result = tester.concurrent_connection_test(25)
        print(f"Concurrent Test: {result['success_rate']:.1f}% success rate")
        
    else:
        # Full test với custom parameters
        if hasattr(tester, 'stress_test'):
            original_stress_test = tester.stress_test
            def custom_stress_test(duration_seconds=args.stress_time, threads=args.stress_threads):
                return original_stress_test(duration_seconds, threads)
            tester.stress_test = custom_stress_test
        
        tester.run_full_test()

if __name__ == "__main__":
    main()