# 🚀 Quick Start Guide

Get up and running with WiFi Network Scanner in under 5 minutes!

## Installation (30 seconds)

```bash
# Clone and enter directory
git clone <repository-url>
cd wifi-audit-tool

# Install dependencies
pip install -r requirements.txt
```

## Your First Scan (1 minute)

### Option 1: CLI Interface

```bash
# Single scan
python3 cli_scanner.py

# Live scanning
python3 cli_scanner.py --live
```

**Linux users**: Add `sudo` before the command:
```bash
sudo python3 cli_scanner.py --live
```

### Option 2: Web Interface

```bash
# Start web server
python3 web_scanner.py

# Linux users
sudo python3 web_scanner.py
```

Then open your browser to: **http://localhost:5000**

## Common Commands

```bash
# CLI with custom interval (10 seconds)
python3 cli_scanner.py --live -i 10

# Export to CSV
python3 cli_scanner.py --export my_networks.csv

# Web on custom port
python3 web_scanner.py --port 8080

# Simple ASCII output (no dependencies)
python3 cli_scanner.py --simple --live
```

## Understanding the Output

### Signal Strength
- **-50 dBm or higher** = Excellent (green)
- **-50 to -60 dBm** = Good
- **-60 to -70 dBm** = Fair (yellow)
- **-70 to -80 dBm** = Weak (orange)
- **Below -80 dBm** = Very Weak (red)

### Encryption
- **Open** = No security ⚠️
- **WEP** = Weak security ⚠️
- **WPA** = Moderate security
- **WPA2/WPA3** = Strong security ✅

## Troubleshooting

### "Permission denied" (Linux)
```bash
sudo python3 cli_scanner.py --live
```

### "No networks found"
- Check if WiFi is enabled
- Ensure WiFi adapter is working
- Try running with admin/root privileges

### Web interface won't start
```bash
# Try a different port
python3 web_scanner.py --port 8080
```

## Next Steps

- Read the full [README.md](README.md) for advanced features
- Check the [examples/](examples/) directory for code samples
- Explore different visualization options

Happy scanning! 📡
