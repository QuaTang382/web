# 🔥 Extreme WiFi Power Test Tool 🔥

Công cụ test sức mạnh WiFi và firewall CỰC MẠNH dành cho việc kiểm tra hiệu suất mạng WiFi tại nhà.

## ⚠️ CẢNH BÁO QUAN TRỌNG

**CHỈ SỬ DỤNG CHO MẠNG WIFI CÁ NHÂN CỦA BẠN**
- ❌ KHÔNG sử dụng cho mạng công cộng
- ❌ KHÔNG sử dụng cho mạng của người khác
- ❌ KHÔNG sử dụng để tấn công hệ thống
- ✅ CHỈ dùng để test mạng WiFi nhà riêng của bạn

## 🚀 Tính Năng Cực Mạnh

### 🔥 Core Features
- **Extreme Ping Flood**: Test với hàng nghìn ping packets đồng thời
- **Massive Concurrent Connections**: Tạo đến 2000+ kết nối đồng thời  
- **Bandwidth Saturation**: Test bão hòa băng thông với multi-threading
- **Port Scanning**: Quét ports để test firewall response
- **Async Performance**: Test hiệu suất với async connections
- **Connection Flooding**: Flood test với hàng nghìn connections

### 💪 Advanced Capabilities
- Multi-threading với 100+ threads đồng thời
- Real-time monitoring và statistics
- GUI interface trực quan và mạnh mẽ
- Async/await performance testing
- Firewall stress testing
- Network limits detection

## 📦 Cài Đặt

### 1. Clone hoặc download các files
```bash
# Download các files sau:
- extreme_wifi_test.py      # Core testing engine
- extreme_wifi_gui.py       # GUI interface  
- wifi_power_test.py        # Basic version
- requirements.txt          # Dependencies
```

### 2. Cài đặt dependencies
```bash
pip install -r requirements.txt
```

### 3. Cài đặt optional dependencies (Linux/Mac)
```bash
# Để có hiệu suất tốt nhất
pip install uvloop scapy netifaces numpy matplotlib colorlog tqdm
```

## 🎮 Cách Sử Dụng

### 🖥️ GUI Mode (Khuyến nghị)
```bash
python extreme_wifi_gui.py
```

**Tính năng GUI:**
- 🎛️ Control panel với các tùy chọn test
- 📊 Real-time progress và statistics  
- 📈 Live monitoring các metrics
- 💾 Save results tự động
- 🎯 Multiple test phases với progress tracking

### 💻 Command Line Mode

#### Extreme Test (Full Power)
```bash
python extreme_wifi_test.py
```

#### Quick Test
```bash
python extreme_wifi_test.py --quick
```

#### Custom Parameters
```bash
python extreme_wifi_test.py --max-connections 3000 --stress-duration 60 --ping-packets 5000
```

#### Basic Test
```bash
python wifi_power_test.py
```

## 🎯 Test Phases

### Phase 1: 🔥 Extreme Ping Flood
- Gửi hàng nghìn ping packets với 100 threads
- Test multiple DNS servers đồng thời
- Đo packet loss và response time
- Tốc độ: 500+ packets/second

### Phase 2: 💥 Massive Concurrent Connections  
- Tạo 500 → 1000 → 2000+ connections đồng thời
- Test khả năng xử lý của router/firewall
- Đo success rate và response time
- Real-time connection monitoring

### Phase 3: 🌊 Bandwidth Saturation
- Download đồng thời với 50 threads
- Test trong 45+ giây liên tục
- Đo throughput và data transfer
- Bandwidth utilization tracking

### Phase 4: 🔍 Port Scanning
- Scan multiple ports đồng thời
- Test firewall response
- Detect open/closed/filtered ports
- Security assessment

### Phase 5: 🚀 Async Performance
- 1500+ async connections đồng thời
- Test với aiohttp và asyncio
- Extreme concurrency testing
- Performance benchmarking

### Phase 6: 🌪️ Connection Flooding
- Tạo 3000+ TCP connections
- Stress test network stack
- Monitor active connections
- Connection rate testing

## 📊 Kết Quả & Đánh Giá

### 🏆 Performance Levels

#### 🔥 EXTREME Level
- Ping: 500+ packets/sec, <5% loss
- Concurrent: 2000+ connections, >95% success
- Bandwidth: 100+ Mbps sustained
- **Kết luận**: Firewall & WiFi cực mạnh!

#### 💪 VERY STRONG Level  
- Ping: 200+ packets/sec, <10% loss
- Concurrent: 1000+ connections, >90% success
- Bandwidth: 50+ Mbps sustained
- **Kết luận**: WiFi & Firewall rất mạnh!

#### ⚡ STRONG Level
- Ping: 100+ packets/sec, <20% loss
- Concurrent: 500+ connections, >80% success  
- Bandwidth: 25+ Mbps sustained
- **Kết luận**: WiFi & Firewall mạnh!

#### 📊 MODERATE Level
- Dưới các ngưỡng trên
- **Kết luận**: Có thể cải thiện cấu hình

## 🛠️ Tùy Chỉnh Parameters

### GUI Settings
- **Max Connections**: 500-5000 (default: 2000)
- **Stress Duration**: 30-120s (default: 45s)  
- **Ping Packets**: 500-10000 (default: 2000)

### Command Line Options
```bash
--max-connections 3000      # Số connections tối đa
--stress-duration 60        # Thời gian stress test (giây)
--ping-packets 5000         # Số ping packets
--quick                     # Chạy test nhanh
```

## 📈 Monitoring & Stats

### Real-time Metrics
- 📡 **Average Ping**: Ping trung bình realtime
- 🔗 **Connection Success**: Tỷ lệ kết nối thành công
- 📶 **Current Bandwidth**: Băng thông hiện tại
- 💾 **Total Data**: Tổng dữ liệu đã transfer
- 🌐 **Active Connections**: Số kết nối đang hoạt động
- ⏱️ **Test Duration**: Thời gian test

### Detailed Results
- Packet loss statistics
- Response time distribution  
- Throughput measurements
- Connection success rates
- Error analysis
- Performance scoring

## 💾 Lưu Kết Quả

### Auto Save Features
- 📝 Live test log
- 📊 Results summary
- 📋 Raw data (JSON format)
- ⏰ Timestamp tracking
- 🎯 Performance evaluation

### File Format
```
extreme_wifi_test_results_YYYYMMDD_HHMMSS.txt
```

## 🔧 Troubleshooting

### Common Issues

#### Permission Errors (Linux/Mac)
```bash
sudo python extreme_wifi_test.py
```

#### Windows Firewall Blocking
- Cho phép Python qua Windows Firewall
- Chạy Command Prompt as Administrator

#### High CPU Usage
- Giảm số threads trong code
- Sử dụng --quick mode
- Tăng sleep intervals

#### Network Timeouts  
- Kiểm tra kết nối internet
- Giảm timeout values
- Test với ít connections hơn

### Performance Optimization

#### Để có hiệu suất tốt nhất:
```bash
# Linux/Mac - sử dụng uvloop
pip install uvloop

# Tăng file descriptor limits (Linux)
ulimit -n 65536

# Tối ưu network stack (Linux)
echo 'net.core.somaxconn = 65536' >> /etc/sysctl.conf
```

## ⚡ Advanced Usage

### Custom Test Scripts
```python
from extreme_wifi_test import ExtremeWiFiTester

tester = ExtremeWiFiTester()

# Custom ping flood
result = tester.extreme_ping_flood("8.8.8.8", packets=5000, threads=200)

# Custom concurrent test
result = tester.massive_concurrent_connections(5000)

# Custom bandwidth test  
result = tester.bandwidth_saturation_test(duration=120, threads=100)
```

### Async Testing
```python
import asyncio
from extreme_wifi_test import ExtremeWiFiTester

async def custom_async_test():
    tester = ExtremeWiFiTester()
    result = await tester.extreme_async_test(3000)
    return result

# Run async test
result = asyncio.run(custom_async_test())
```

## 🛡️ Bảo Mật & Đạo Đức

### ✅ Sử Dụng Hợp Pháp
- Test mạng WiFi cá nhân của bạn
- Kiểm tra hiệu suất router/firewall
- Benchmark network performance
- Educational purposes

### ❌ KHÔNG Sử Dụng Cho
- Tấn công mạng của người khác
- DDoS attacks
- Penetration testing không được phép
- Làm quá tải mạng công cộng

### 🔒 Khuyến Nghị Bảo Mật
- Chỉ test trong môi trường kiểm soát
- Backup cấu hình router trước khi test
- Monitor system resources trong khi test
- Có kế hoạch recovery nếu cần

## 🤝 Contributing

### Bug Reports
- Mô tả chi tiết lỗi
- Include system info
- Attach log files
- Steps to reproduce

### Feature Requests  
- Mô tả tính năng mong muốn
- Use cases và benefits
- Technical requirements
- Implementation suggestions

## 📄 License

Công cụ này được tạo ra cho mục đích giáo dục và test mạng cá nhân. 
Người dùng chịu trách nhiệm sử dụng một cách hợp pháp và đạo đức.

## 🆘 Support

Nếu bạn gặp vấn đề:
1. Đọc kỹ phần Troubleshooting
2. Kiểm tra requirements và dependencies  
3. Test với --quick mode trước
4. Check system resources và network

---

**🔥 Chúc bạn test WiFi thành công! Hy vọng firewall nhà bạn đủ mạnh để chịu được! 🔥**