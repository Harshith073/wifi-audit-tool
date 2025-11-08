#!/usr/bin/env python3
"""
Signal Strength Mapper
Maps and tracks signal strength changes over time
"""

import time
from wifi_scanner import WiFiScanner
from datetime import datetime


def signal_mapper(duration_minutes=5, interval_seconds=10):
    """
    Track signal strength changes over time

    Args:
        duration_minutes: How long to monitor (in minutes)
        interval_seconds: How often to scan (in seconds)
    """

    scanner = WiFiScanner()

    print("WiFi Signal Strength Mapper")
    print("=" * 60)
    print(f"Monitoring for {duration_minutes} minutes")
    print(f"Scan interval: {interval_seconds} seconds")
    print("Press Ctrl+C to stop early\n")

    # Track signal history for each network
    signal_history = {}

    start_time = time.time()
    end_time = start_time + (duration_minutes * 60)
    scan_count = 0

    try:
        while time.time() < end_time:
            scan_count += 1
            current_time = datetime.now().strftime("%H:%M:%S")

            print(f"\n[{current_time}] Scan #{scan_count}")
            print("-" * 60)

            # Perform scan
            networks = scanner.scan()

            if not networks:
                print("No networks found")
            else:
                print(f"Found {len(networks)} networks\n")

                # Update signal history
                for network in networks:
                    bssid = network.bssid

                    if bssid not in signal_history:
                        signal_history[bssid] = {
                            'ssid': network.ssid,
                            'signals': [],
                            'channels': set(),
                            'encryption': network.encryption
                        }

                    signal_history[bssid]['signals'].append({
                        'time': current_time,
                        'strength': network.signal_strength,
                        'quality': scanner.get_signal_quality(network.signal_strength)
                    })
                    signal_history[bssid]['channels'].add(network.channel)

                # Display current state
                for network in sorted(networks, key=lambda x: x.signal_strength, reverse=True)[:10]:
                    history = signal_history[network.bssid]
                    signal_count = len(history['signals'])

                    if signal_count > 1:
                        # Calculate signal change
                        prev_signal = history['signals'][-2]['strength']
                        current_signal = network.signal_strength
                        change = current_signal - prev_signal

                        if change > 0:
                            trend = f"↑ +{change}"
                        elif change < 0:
                            trend = f"↓ {change}"
                        else:
                            trend = "→ 0"
                    else:
                        trend = "NEW"

                    print(f"{network.ssid[:25]:25} | {network.signal_strength:4} dBm | {trend:8} | Ch {network.channel}")

            # Wait for next scan
            if time.time() < end_time:
                print(f"\nNext scan in {interval_seconds} seconds...")
                time.sleep(interval_seconds)

    except KeyboardInterrupt:
        print("\n\nStopped by user.")

    # Generate final report
    print("\n" + "=" * 60)
    print("Signal Strength Report")
    print("=" * 60)

    for bssid, data in sorted(signal_history.items(), key=lambda x: len(x[1]['signals']), reverse=True):
        signals = [s['strength'] for s in data['signals']]

        if len(signals) < 2:
            continue

        avg_signal = sum(signals) / len(signals)
        min_signal = min(signals)
        max_signal = max(signals)
        signal_range = max_signal - min_signal

        print(f"\n{data['ssid']} ({bssid})")
        print(f"  Encryption: {data['encryption']}")
        print(f"  Channels: {', '.join(map(str, sorted(data['channels'])))}")
        print(f"  Scans detected: {len(signals)}")
        print(f"  Average signal: {avg_signal:.1f} dBm")
        print(f"  Min/Max: {min_signal} / {max_signal} dBm")
        print(f"  Range: {signal_range} dBm", end="")

        if signal_range > 10:
            print(" (UNSTABLE)")
        elif signal_range > 5:
            print(" (Moderate variation)")
        else:
            print(" (Stable)")

        # Show signal trend
        if len(signals) >= 3:
            first_avg = sum(signals[:3]) / 3
            last_avg = sum(signals[-3:]) / 3
            trend = last_avg - first_avg

            if abs(trend) > 2:
                if trend > 0:
                    print(f"  Trend: Improving (+{trend:.1f} dBm)")
                else:
                    print(f"  Trend: Degrading ({trend:.1f} dBm)")
            else:
                print(f"  Trend: Stable")


if __name__ == "__main__":
    import sys

    # Parse command line arguments
    duration = 5
    interval = 10

    if len(sys.argv) > 1:
        duration = int(sys.argv[1])
    if len(sys.argv) > 2:
        interval = int(sys.argv[2])

    signal_mapper(duration_minutes=duration, interval_seconds=interval)
