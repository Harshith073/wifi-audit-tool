# Example Scripts

This directory contains example scripts demonstrating various use cases for the WiFi Scanner.

## Available Examples

### 1. Basic Usage (`basic_usage.py`)
Simple demonstration of how to use the WiFiScanner class directly in your own code.

```bash
python3 basic_usage.py
```

**What it does:**
- Creates a WiFiScanner instance
- Performs a single scan
- Displays all detected networks with details

### 2. Channel Analysis (`channel_analysis.py`)
Analyzes WiFi channel usage to identify congested channels and provides recommendations.

```bash
python3 channel_analysis.py
```

**Features:**
- Channel congestion analysis
- 2.4 GHz vs 5 GHz band breakdown
- Recommendations for optimal channel selection
- Identification of strongest network per channel

**Use case:** Planning optimal WiFi channel for your router

### 3. Security Audit (`security_audit.py`)
Comprehensive security analysis of nearby WiFi networks.

```bash
python3 security_audit.py
```

**Features:**
- Categorizes networks by encryption type
- Identifies vulnerable networks (Open, WEP)
- Provides security recommendations
- Calculates vulnerability percentage
- Generates detailed security report

**Use case:** Security assessment and network hardening

### 4. Signal Mapper (`signal_mapper.py`)
Tracks signal strength changes over time for all detected networks.

```bash
# Monitor for 5 minutes with 10-second intervals (default)
python3 signal_mapper.py

# Monitor for 10 minutes with 5-second intervals
python3 signal_mapper.py 10 5
```

**Features:**
- Real-time signal strength monitoring
- Signal trend analysis (improving/degrading/stable)
- Network stability assessment
- Historical signal tracking
- Final report with statistics

**Use case:** Finding optimal location for WiFi router or device placement

## Running Examples on Linux

Remember to use `sudo` on Linux systems:

```bash
sudo python3 basic_usage.py
sudo python3 channel_analysis.py
sudo python3 security_audit.py
sudo python3 signal_mapper.py
```

## Creating Your Own Scripts

All examples use the `WiFiScanner` class from `wifi_scanner.py`. Here's a minimal example:

```python
from wifi_scanner import WiFiScanner

# Create scanner
scanner = WiFiScanner()

# Scan for networks
networks = scanner.scan()

# Process results
for network in networks:
    print(f"{network.ssid}: {network.signal_strength} dBm")
```

## Integration Ideas

These examples can be extended for:

- **Automated monitoring**: Schedule scans and send alerts
- **Data logging**: Save results to database for long-term analysis
- **Network mapping**: Create visual maps of signal coverage
- **Performance testing**: Measure connection quality over time
- **Security monitoring**: Alert on new networks or security changes
- **Channel optimization**: Automatically suggest best channels
- **Interference detection**: Identify sources of WiFi interference

## Advanced Usage

Combine multiple examples:

```python
# Example: Security audit + Channel analysis
from wifi_scanner import WiFiScanner

scanner = WiFiScanner()
networks = scanner.scan()

# Analyze security
secure = [n for n in networks if 'wpa2' in n.encryption.lower() or 'wpa3' in n.encryption.lower()]
print(f"Secure networks: {len(secure)}/{len(networks)}")

# Find best channel
from collections import Counter
channels = Counter(n.channel for n in networks)
least_used_channel = channels.most_common()[-1][0]
print(f"Least congested channel: {least_used_channel}")
```

## Contributing

Have an interesting use case? Feel free to contribute your own examples!
