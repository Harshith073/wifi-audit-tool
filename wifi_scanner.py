"""
WiFi Network Scanner Core Module
Cross-platform WiFi network scanner supporting Windows, Linux, and macOS
"""

import subprocess
import platform
import re
import time
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class WiFiNetwork:
    """Data class representing a WiFi network"""
    ssid: str
    bssid: str
    signal_strength: int  # in dBm or percentage
    channel: int
    frequency: float  # in GHz
    encryption: str
    last_seen: str

    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return asdict(self)


class WiFiScanner:
    """Cross-platform WiFi network scanner"""

    def __init__(self):
        self.platform = platform.system()
        self.networks: Dict[str, WiFiNetwork] = {}

    def scan(self) -> List[WiFiNetwork]:
        """
        Scan for WiFi networks based on the current platform
        Returns a list of WiFiNetwork objects
        """
        if self.platform == "Windows":
            return self._scan_windows()
        elif self.platform == "Linux":
            return self._scan_linux()
        elif self.platform == "Darwin":  # macOS
            return self._scan_macos()
        else:
            raise OSError(f"Unsupported platform: {self.platform}")

    def _scan_windows(self) -> List[WiFiNetwork]:
        """Scan WiFi networks on Windows using netsh"""
        networks = []

        try:
            # Run netsh command to scan networks
            result = subprocess.run(
                ["netsh", "wlan", "show", "networks", "mode=bssid"],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode != 0:
                print(f"Error scanning networks: {result.stderr}")
                return networks

            # Parse the output
            output = result.stdout
            network_blocks = output.split("\nSSID")[1:]  # Split by SSID entries

            for block in network_blocks:
                try:
                    network_info = self._parse_windows_network(block)
                    if network_info:
                        networks.append(network_info)
                except Exception as e:
                    print(f"Error parsing network block: {e}")
                    continue

        except subprocess.TimeoutExpired:
            print("Network scan timed out")
        except FileNotFoundError:
            print("netsh command not found. Are you running on Windows?")
        except Exception as e:
            print(f"Error during scan: {e}")

        return networks

    def _parse_windows_network(self, block: str) -> Optional[WiFiNetwork]:
        """Parse a single Windows network block"""
        lines = block.strip().split('\n')

        ssid = ""
        bssid = ""
        signal = 0
        channel = 0
        frequency = 0.0
        encryption = "Unknown"

        for i, line in enumerate(lines):
            line = line.strip()

            # Extract SSID
            if i == 0 and ":" in line:
                ssid = line.split(":", 1)[1].strip()

            # Extract authentication
            if "Authentication" in line:
                encryption = line.split(":", 1)[1].strip()

            # Extract BSSID
            if "BSSID" in line and ":" in line:
                parts = line.split(":", 1)
                if len(parts) > 1:
                    bssid = parts[1].strip()

            # Extract signal strength
            if "Signal" in line:
                match = re.search(r'(\d+)%', line)
                if match:
                    # Convert percentage to dBm approximation
                    percent = int(match.group(1))
                    signal = self._percent_to_dbm(percent)

            # Extract channel
            if "Channel" in line:
                match = re.search(r'(\d+)', line)
                if match:
                    channel = int(match.group(1))
                    frequency = self._channel_to_frequency(channel)

        if ssid and bssid:
            return WiFiNetwork(
                ssid=ssid,
                bssid=bssid,
                signal_strength=signal,
                channel=channel,
                frequency=frequency,
                encryption=encryption,
                last_seen=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )

        return None

    def _scan_linux(self) -> List[WiFiNetwork]:
        """Scan WiFi networks on Linux using iwlist or nmcli"""
        networks = []

        # Try iwlist first
        try:
            # First, get the wireless interface name
            interface = self._get_wireless_interface_linux()

            if not interface:
                print("No wireless interface found")
                return networks

            # Trigger scan
            subprocess.run(
                ["sudo", "iwlist", interface, "scan"],
                capture_output=True,
                timeout=2
            )

            # Get scan results
            result = subprocess.run(
                ["sudo", "iwlist", interface, "scan"],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0:
                networks = self._parse_iwlist_output(result.stdout)
            else:
                # Try nmcli as fallback
                networks = self._scan_linux_nmcli()

        except FileNotFoundError:
            # Try nmcli if iwlist is not available
            networks = self._scan_linux_nmcli()
        except Exception as e:
            print(f"Error during Linux scan: {e}")

        return networks

    def _get_wireless_interface_linux(self) -> Optional[str]:
        """Get the wireless interface name on Linux"""
        try:
            result = subprocess.run(
                ["iwconfig"],
                capture_output=True,
                text=True,
                timeout=5
            )

            # Parse iwconfig output to find wireless interface
            for line in result.stdout.split('\n'):
                if 'IEEE 802.11' in line or 'ESSID' in line:
                    interface = line.split()[0]
                    return interface

            # Try common interface names
            for iface in ['wlan0', 'wlp2s0', 'wlp3s0', 'wlo1']:
                test = subprocess.run(
                    ["iwconfig", iface],
                    capture_output=True,
                    text=True,
                    timeout=2
                )
                if 'IEEE 802.11' in test.stdout or 'ESSID' in test.stdout:
                    return iface

        except Exception as e:
            print(f"Error getting wireless interface: {e}")

        return None

    def _parse_iwlist_output(self, output: str) -> List[WiFiNetwork]:
        """Parse iwlist scan output"""
        networks = []
        current_network = {}

        for line in output.split('\n'):
            line = line.strip()

            # New cell indicates new network
            if 'Cell' in line and 'Address:' in line:
                if current_network:
                    network = self._create_network_from_dict(current_network)
                    if network:
                        networks.append(network)

                current_network = {}
                # Extract BSSID
                match = re.search(r'Address:\s*([0-9A-Fa-f:]+)', line)
                if match:
                    current_network['bssid'] = match.group(1)

            # Extract channel/frequency
            elif 'Channel:' in line:
                match = re.search(r'Channel:(\d+)', line)
                if match:
                    current_network['channel'] = int(match.group(1))

            elif 'Frequency:' in line:
                match = re.search(r'Frequency:([\d.]+)\s*GHz', line)
                if match:
                    freq = float(match.group(1))
                    current_network['frequency'] = freq
                    if 'channel' not in current_network:
                        current_network['channel'] = self._frequency_to_channel(freq)

            # Extract signal strength
            elif 'Signal level' in line:
                match = re.search(r'Signal level=(-?\d+)', line)
                if match:
                    current_network['signal'] = int(match.group(1))
                else:
                    # Try percentage format
                    match = re.search(r'Signal level=(\d+)/100', line)
                    if match:
                        percent = int(match.group(1))
                        current_network['signal'] = self._percent_to_dbm(percent)

            # Extract ESSID (SSID)
            elif 'ESSID:' in line:
                match = re.search(r'ESSID:"([^"]*)"', line)
                if match:
                    current_network['ssid'] = match.group(1)

            # Extract encryption
            elif 'Encryption key:' in line:
                if 'on' in line.lower():
                    current_network['encryption'] = 'Encrypted'
                else:
                    current_network['encryption'] = 'Open'

            elif 'IE: IEEE 802.11i/WPA2' in line:
                current_network['encryption'] = 'WPA2'

            elif 'IE: WPA Version' in line:
                current_network['encryption'] = 'WPA'

        # Add the last network
        if current_network:
            network = self._create_network_from_dict(current_network)
            if network:
                networks.append(network)

        return networks

    def _scan_linux_nmcli(self) -> List[WiFiNetwork]:
        """Scan WiFi networks on Linux using nmcli"""
        networks = []

        try:
            # Rescan
            subprocess.run(
                ["nmcli", "device", "wifi", "rescan"],
                capture_output=True,
                timeout=5
            )

            time.sleep(1)

            # Get results
            result = subprocess.run(
                ["nmcli", "-f", "SSID,BSSID,CHAN,FREQ,SIGNAL,SECURITY",
                 "device", "wifi", "list"],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0:
                networks = self._parse_nmcli_output(result.stdout)

        except Exception as e:
            print(f"Error with nmcli: {e}")

        return networks

    def _parse_nmcli_output(self, output: str) -> List[WiFiNetwork]:
        """Parse nmcli output"""
        networks = []
        lines = output.strip().split('\n')

        # Skip header
        for line in lines[1:]:
            parts = line.split()
            if len(parts) >= 6:
                try:
                    ssid = parts[0] if parts[0] != '--' else 'Hidden Network'
                    bssid = parts[1]
                    channel = int(parts[2]) if parts[2].isdigit() else 0
                    freq_mhz = int(parts[3]) if parts[3].isdigit() else 0
                    frequency = freq_mhz / 1000.0 if freq_mhz > 0 else 0.0
                    signal = int(parts[4]) if parts[4].lstrip('-').isdigit() else 0
                    encryption = ' '.join(parts[5:]) if len(parts) > 5 else 'Open'

                    network = WiFiNetwork(
                        ssid=ssid,
                        bssid=bssid,
                        signal_strength=signal,
                        channel=channel,
                        frequency=frequency,
                        encryption=encryption if encryption else 'Open',
                        last_seen=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    )
                    networks.append(network)
                except Exception as e:
                    print(f"Error parsing line: {e}")
                    continue

        return networks

    def _scan_macos(self) -> List[WiFiNetwork]:
        """Scan WiFi networks on macOS using airport"""
        networks = []

        try:
            # Run airport scan
            result = subprocess.run(
                ["/System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current/Resources/airport",
                 "-s"],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0:
                networks = self._parse_airport_output(result.stdout)

        except Exception as e:
            print(f"Error during macOS scan: {e}")

        return networks

    def _parse_airport_output(self, output: str) -> List[WiFiNetwork]:
        """Parse airport command output"""
        networks = []
        lines = output.strip().split('\n')

        # Skip header
        for line in lines[1:]:
            parts = line.split()
            if len(parts) >= 7:
                try:
                    ssid = parts[0]
                    bssid = parts[1]
                    signal = int(parts[2])
                    channel = int(parts[3].split(',')[0])  # Handle "channel,width" format
                    frequency = self._channel_to_frequency(channel)
                    encryption = parts[6] if len(parts) > 6 else 'Open'

                    network = WiFiNetwork(
                        ssid=ssid,
                        bssid=bssid,
                        signal_strength=signal,
                        channel=channel,
                        frequency=frequency,
                        encryption=encryption,
                        last_seen=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    )
                    networks.append(network)
                except Exception as e:
                    print(f"Error parsing line: {e}")
                    continue

        return networks

    def _create_network_from_dict(self, data: dict) -> Optional[WiFiNetwork]:
        """Create WiFiNetwork object from dictionary"""
        try:
            return WiFiNetwork(
                ssid=data.get('ssid', 'Hidden Network'),
                bssid=data.get('bssid', 'Unknown'),
                signal_strength=data.get('signal', 0),
                channel=data.get('channel', 0),
                frequency=data.get('frequency', 0.0),
                encryption=data.get('encryption', 'Unknown'),
                last_seen=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
        except Exception as e:
            print(f"Error creating network object: {e}")
            return None

    @staticmethod
    def _channel_to_frequency(channel: int) -> float:
        """Convert WiFi channel to frequency in GHz"""
        if 1 <= channel <= 13:
            # 2.4 GHz band
            return 2.407 + (channel * 0.005)
        elif channel == 14:
            return 2.484
        elif 36 <= channel <= 165:
            # 5 GHz band
            return 5.000 + (channel * 0.005)
        else:
            return 0.0

    @staticmethod
    def _frequency_to_channel(frequency: float) -> int:
        """Convert frequency in GHz to WiFi channel"""
        if 2.4 <= frequency <= 2.5:
            # 2.4 GHz band
            if frequency == 2.484:
                return 14
            return int(round((frequency - 2.407) / 0.005))
        elif 5.0 <= frequency <= 5.9:
            # 5 GHz band
            return int(round((frequency - 5.000) / 0.005))
        else:
            return 0

    @staticmethod
    def _percent_to_dbm(percent: int) -> int:
        """Convert signal percentage to dBm (approximation)"""
        # Rough approximation: 0% = -100 dBm, 100% = -50 dBm
        return -100 + (percent // 2)

    @staticmethod
    def _dbm_to_percent(dbm: int) -> int:
        """Convert dBm to percentage (approximation)"""
        # Rough approximation: -100 dBm = 0%, -50 dBm = 100%
        return max(0, min(100, (dbm + 100) * 2))

    @staticmethod
    def get_signal_quality(dbm: int) -> str:
        """Get signal quality description based on dBm"""
        if dbm >= -50:
            return "Excellent"
        elif dbm >= -60:
            return "Good"
        elif dbm >= -70:
            return "Fair"
        elif dbm >= -80:
            return "Weak"
        else:
            return "Very Weak"


if __name__ == "__main__":
    # Test the scanner
    scanner = WiFiScanner()
    print(f"Scanning WiFi networks on {scanner.platform}...")

    networks = scanner.scan()
    print(f"\nFound {len(networks)} networks:\n")

    for network in networks:
        print(f"SSID: {network.ssid}")
        print(f"BSSID: {network.bssid}")
        print(f"Signal: {network.signal_strength} dBm ({scanner.get_signal_quality(network.signal_strength)})")
        print(f"Channel: {network.channel} ({network.frequency:.3f} GHz)")
        print(f"Encryption: {network.encryption}")
        print(f"Last seen: {network.last_seen}")
        print("-" * 50)
