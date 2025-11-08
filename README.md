# 📡 WiFi Network Scanner

A powerful, cross-platform WiFi network auditing tool that scans for nearby wireless networks and displays comprehensive information including SSID, signal strength, channel, frequency, and encryption type. Perfect for network analysis, security auditing, and understanding wireless network infrastructure.

## ✨ Features

### Core Capabilities
- 🌍 **Cross-Platform Support**: Works on Windows, Linux, and macOS
- 🔄 **Real-Time Scanning**: Continuous live updates with configurable intervals
- 📊 **Rich Visualization**: Signal strength graphs and interactive charts
- 🎨 **Dual Interface**: Both CLI and web-based interfaces
- 📈 **Network Analytics**: Track signal quality, encryption types, and channel distribution
- 💾 **Data Export**: Export scan results to CSV for further analysis
- 🔒 **Offline & Safe**: Purely informational, no unauthorized access attempts

### Technical Features
- Multi-method scanning (system commands + native APIs)
- Signal strength visualization with quality indicators
- Channel and frequency analysis
- Encryption type detection (Open, WEP, WPA, WPA2, WPA3)
- Network statistics and trends
- WebSocket-based real-time updates for web interface

## 🖥️ Supported Platforms

| Platform | Method | Requirements |
|----------|--------|--------------|
| **Windows** | `netsh` | Windows 7 or later |
| **Linux** | `iwlist` or `nmcli` | Wireless interface + root privileges |
| **macOS** | `airport` | macOS 10.10 or later |

## 📦 Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)
- Administrator/root privileges (required for WiFi scanning)

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/wifi-audit-tool.git
cd wifi-audit-tool
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Platform-Specific Setup

#### Linux
Ensure you have wireless tools installed:

```bash
# Debian/Ubuntu
sudo apt-get install wireless-tools network-manager

# Fedora/RHEL
sudo dnf install wireless-tools NetworkManager

# Arch Linux
sudo pacman -S wireless_tools networkmanager
```

#### macOS
No additional setup required. The `airport` utility is pre-installed.

#### Windows
No additional setup required. The `netsh` command is built into Windows.

## 🚀 Usage

### CLI Interface

#### Basic Scan (One-time)

```bash
# Simple scan with rich formatting
python3 cli_scanner.py

# Simple ASCII output (no dependencies)
python3 cli_scanner.py --simple
```

#### Live Scanning Mode

```bash
# Start live scanning with default 5-second interval
python3 cli_scanner.py --live

# Custom scan interval (10 seconds)
python3 cli_scanner.py --live -i 10

# Live scan with simple ASCII output
python3 cli_scanner.py --live --simple -i 5
```

#### Export to CSV

```bash
# Export scan results to CSV file
python3 cli_scanner.py --export networks.csv
```

#### Linux Root Privileges

```bash
# Run with sudo on Linux
sudo python3 cli_scanner.py --live
```

### Web Interface

#### Start Web Server

```bash
# Default (localhost:5000)
python3 web_scanner.py

# Custom port
python3 web_scanner.py --port 8080

# Bind to all interfaces (accessible from network)
python3 web_scanner.py --host 0.0.0.0 --port 5000

# Linux with root privileges
sudo python3 web_scanner.py
```

#### Access Web Interface

Open your browser and navigate to:
```
http://localhost:5000
```

### Web Interface Features

- **Single Scan**: Click "Scan Once" for a one-time scan
- **Live Scanning**: Click "Start Live Scan" for continuous updates
- **Configurable Interval**: Adjust scan frequency (3-60 seconds)
- **Interactive Charts**: Visual signal strength distribution
- **Network Statistics**: View total networks, secure vs. open, average signal
- **Responsive Design**: Works on desktop, tablet, and mobile devices

## 📊 Understanding the Data

### Signal Strength (dBm)

| Range | Quality | Description |
|-------|---------|-------------|
| -50 dBm or higher | Excellent | Maximum signal strength |
| -50 to -60 dBm | Good | Strong, reliable connection |
| -60 to -70 dBm | Fair | Acceptable signal |
| -70 to -80 dBm | Weak | Minimum for basic connectivity |
| Below -80 dBm | Very Weak | Unreliable connection |

### WiFi Channels & Frequencies

#### 2.4 GHz Band
- **Channels**: 1-14
- **Frequency Range**: 2.401 - 2.495 GHz
- **Channel Width**: 20 MHz or 40 MHz
- **Best Channels**: 1, 6, 11 (non-overlapping)

#### 5 GHz Band
- **Channels**: 36-165
- **Frequency Range**: 5.150 - 5.825 GHz
- **Channel Width**: 20, 40, 80, or 160 MHz
- **Advantages**: Less interference, higher speeds

### Encryption Types

| Type | Security Level | Description |
|------|----------------|-------------|
| **Open** | ⚠️ None | No encryption, public network |
| **WEP** | ⚠️ Weak | Deprecated, easily cracked |
| **WPA** | ⚡ Moderate | Better than WEP, but outdated |
| **WPA2** | ✅ Strong | Current standard, secure |
| **WPA3** | ✅ Strongest | Latest standard, maximum security |

## 🛠️ Development

### Project Structure

```
wifi-audit-tool/
├── wifi_scanner.py      # Core scanner module
├── cli_scanner.py       # CLI interface
├── web_scanner.py       # Web server
├── templates/
│   └── index.html       # Web interface template
├── requirements.txt     # Python dependencies
├── README.md           # This file
└── LICENSE             # License file
```

### Core Module (`wifi_scanner.py`)

The `WiFiScanner` class provides cross-platform scanning:

```python
from wifi_scanner import WiFiScanner

# Create scanner instance
scanner = WiFiScanner()

# Perform scan
networks = scanner.scan()

# Process results
for network in networks:
    print(f"SSID: {network.ssid}")
    print(f"Signal: {network.signal_strength} dBm")
    print(f"Channel: {network.channel}")
```

### Extending the Tool

#### Add Custom Analysis

```python
from wifi_scanner import WiFiScanner

scanner = WiFiScanner()
networks = scanner.scan()

# Example: Find networks on congested channels
channel_count = {}
for network in networks:
    channel = network.channel
    channel_count[channel] = channel_count.get(channel, 0) + 1

print("Channel congestion:")
for channel, count in sorted(channel_count.items()):
    print(f"Channel {channel}: {count} networks")
```

## 🔒 Security & Ethics

### Important Notes

⚠️ **This tool is for educational and authorized auditing purposes only.**

- ✅ **Permitted Uses**:
  - Analyzing your own network
  - Authorized penetration testing
  - Network optimization and planning
  - Educational purposes
  - Security research

- ❌ **Prohibited Uses**:
  - Unauthorized network access
  - Interception of network traffic
  - Attacking or disrupting networks
  - Violating privacy or laws

### Legal Considerations

- Scanning for WiFi networks is generally legal in most jurisdictions
- The tool only reads broadcast information (beacon frames)
- No connection attempts or authentication are made
- Always obtain proper authorization before auditing networks
- Respect local laws and regulations regarding wireless networks

### Privacy

- The tool does not collect or transmit any data
- All scanning is performed locally
- No data is sent to external servers
- Export files contain only publicly broadcast information

## 🐛 Troubleshooting

### Linux: "Permission denied" or "Operation not permitted"

**Solution**: Run with sudo
```bash
sudo python3 cli_scanner.py --live
```

### Linux: "No wireless interface found"

**Solution**: Check if wireless interface exists
```bash
iwconfig
ip link show
```

Install missing wireless tools:
```bash
sudo apt-get install wireless-tools
```

### Windows: "netsh command not found"

**Solution**: Run in Command Prompt or PowerShell (not Git Bash)

### No Networks Found

**Possible causes**:
1. WiFi adapter is disabled
2. Insufficient permissions
3. WiFi adapter not in monitor mode (Linux)
4. System firewall blocking

**Solutions**:
- Enable WiFi adapter in system settings
- Run with administrator/root privileges
- Check that WiFi is enabled on your device

### Web Interface Not Loading

**Solution**: Check that port is not in use
```bash
# Check if port 5000 is available
netstat -an | grep 5000

# Use different port
python3 web_scanner.py --port 8080
```

## 📚 Educational Value

This project demonstrates:

- **Network Layer Understanding**: OSI model layers 1-2
- **WiFi Protocol Knowledge**: 802.11 standards
- **Radio Frequency Concepts**: Channels, frequencies, signal propagation
- **Security Principles**: Encryption types, security levels
- **Cross-Platform Development**: Platform detection and abstraction
- **Data Visualization**: Charts, graphs, and UI design
- **Real-Time Updates**: WebSocket communication
- **System Programming**: Interfacing with OS commands

## 🤝 Contributing

Contributions are welcome! Areas for improvement:

- Additional platform support
- Enhanced visualization options
- More detailed network analysis
- Performance optimizations
- UI/UX improvements
- Documentation enhancements

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Built with Python and modern web technologies
- Uses Rich library for CLI formatting
- Chart.js for web visualizations
- Flask and SocketIO for real-time web interface

## 📞 Support

For issues, questions, or contributions:
- Open an issue on GitHub
- Check existing documentation
- Review troubleshooting section

## 🔮 Future Enhancements

- [ ] Signal strength history and trends
- [ ] Network mapping and topology
- [ ] Interference detection and analysis
- [ ] Bluetooth and other wireless protocols
- [ ] Mobile app version
- [ ] Advanced filtering and search
- [ ] Network health scoring
- [ ] Custom alert thresholds
- [ ] Multi-language support
- [ ] Dark mode for web interface

---

**Disclaimer**: This tool is provided for educational and legitimate auditing purposes only. Users are responsible for ensuring their use complies with applicable laws and regulations. The authors assume no liability for misuse of this software.
