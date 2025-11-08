#!/usr/bin/env python3
"""
Channel Analysis Example
Analyzes WiFi channel usage to identify congested channels
"""

from wifi_scanner import WiFiScanner
from collections import defaultdict


def analyze_channels():
    """Analyze channel usage and congestion"""

    scanner = WiFiScanner()

    print("WiFi Channel Analysis Tool")
    print("=" * 60)
    print("\nScanning networks...\n")

    networks = scanner.scan()

    if not networks:
        print("No networks found.")
        return

    # Analyze channel usage
    channel_usage = defaultdict(list)
    band_2ghz = []
    band_5ghz = []

    for network in networks:
        channel_usage[network.channel].append(network)

        if network.frequency < 3.0:  # 2.4 GHz
            band_2ghz.append(network)
        else:  # 5 GHz
            band_5ghz.append(network)

    # Display results
    print(f"Total Networks: {len(networks)}")
    print(f"2.4 GHz Networks: {len(band_2ghz)}")
    print(f"5 GHz Networks: {len(band_5ghz)}")
    print("\n" + "=" * 60)

    # Channel congestion report
    print("\nChannel Usage:")
    print("-" * 60)

    for channel in sorted(channel_usage.keys()):
        networks_on_channel = channel_usage[channel]
        count = len(networks_on_channel)

        # Determine band
        freq = networks_on_channel[0].frequency
        band = "2.4 GHz" if freq < 3.0 else "5 GHz"

        # Congestion level
        if count >= 5:
            congestion = "HIGH"
        elif count >= 3:
            congestion = "MEDIUM"
        else:
            congestion = "LOW"

        print(f"Channel {channel:3d} ({band:>8}): {count:2d} networks - {congestion} congestion")

        # Show strongest network on this channel
        strongest = max(networks_on_channel, key=lambda x: x.signal_strength)
        print(f"  └─ Strongest: {strongest.ssid} ({strongest.signal_strength} dBm)")

    # Recommendations
    print("\n" + "=" * 60)
    print("Recommendations:")
    print("-" * 60)

    # Find least congested 2.4 GHz channels (1, 6, 11)
    optimal_2g_channels = [1, 6, 11]
    least_congested_2g = min(
        optimal_2g_channels,
        key=lambda ch: len(channel_usage.get(ch, []))
    )

    print(f"\n2.4 GHz Band:")
    print(f"  • Recommended channel: {least_congested_2g}")
    print(f"  • Current usage: {len(channel_usage.get(least_congested_2g, []))} networks")
    print(f"  • Use channels 1, 6, or 11 to avoid interference")

    # Find least congested 5 GHz channel
    if band_5ghz:
        five_ghz_channels = [ch for ch in channel_usage.keys() if ch >= 36]
        if five_ghz_channels:
            least_congested_5g = min(
                five_ghz_channels,
                key=lambda ch: len(channel_usage.get(ch, []))
            )

            print(f"\n5 GHz Band:")
            print(f"  • Recommended channel: {least_congested_5g}")
            print(f"  • Current usage: {len(channel_usage.get(least_congested_5g, []))} networks")
            print(f"  • 5 GHz offers more channels and less interference")
    else:
        print(f"\n5 GHz Band:")
        print(f"  • No 5 GHz networks detected")
        print(f"  • Consider using 5 GHz for better performance")


if __name__ == "__main__":
    analyze_channels()
