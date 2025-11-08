#!/usr/bin/env python3
"""
Basic usage example for WiFi Scanner
Demonstrates how to use the WiFiScanner class directly
"""

from wifi_scanner import WiFiScanner


def main():
    """Basic scanning example"""

    # Create scanner instance
    scanner = WiFiScanner()

    print(f"WiFi Scanner - Platform: {scanner.platform}")
    print("=" * 60)
    print("\nScanning for networks...\n")

    # Perform a scan
    networks = scanner.scan()

    # Check if any networks were found
    if not networks:
        print("No networks found.")
        return

    print(f"Found {len(networks)} networks:\n")

    # Display each network
    for i, network in enumerate(networks, 1):
        print(f"{i}. SSID: {network.ssid}")
        print(f"   BSSID: {network.bssid}")
        print(f"   Signal: {network.signal_strength} dBm ({scanner.get_signal_quality(network.signal_strength)})")
        print(f"   Channel: {network.channel} ({network.frequency:.3f} GHz)")
        print(f"   Encryption: {network.encryption}")
        print(f"   Last seen: {network.last_seen}")
        print()


if __name__ == "__main__":
    main()
