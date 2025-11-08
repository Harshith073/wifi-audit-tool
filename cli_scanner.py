#!/usr/bin/env python3
"""
WiFi Network Scanner - CLI Interface
Interactive command-line interface with live updates and signal visualization
"""

import sys
import time
import argparse
from typing import List
from wifi_scanner import WiFiScanner, WiFiNetwork

try:
    from rich.console import Console
    from rich.table import Table
    from rich.live import Live
    from rich.layout import Layout
    from rich.panel import Panel
    from rich.progress import BarColumn, Progress, SpinnerColumn, TextColumn
    from rich.text import Text
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False
    print("Note: Install 'rich' for enhanced CLI experience: pip install rich")


class WiFiCLI:
    """Command-line interface for WiFi scanning"""

    def __init__(self, use_rich: bool = True):
        self.scanner = WiFiScanner()
        self.use_rich = use_rich and RICH_AVAILABLE

        if self.use_rich:
            self.console = Console()

    def create_signal_bar(self, dbm: int, width: int = 20) -> str:
        """Create a visual signal strength bar"""
        # Convert dBm to percentage for visualization
        percent = self.scanner._dbm_to_percent(dbm)
        filled = int((percent / 100) * width)
        bar = '█' * filled + '░' * (width - filled)

        return bar

    def create_signal_bar_simple(self, dbm: int, width: int = 10) -> str:
        """Create a simple ASCII signal bar"""
        percent = self.scanner._dbm_to_percent(dbm)
        filled = int((percent / 100) * width)
        bar = '#' * filled + '-' * (width - filled)

        return f"[{bar}]"

    def get_signal_color(self, dbm: int) -> str:
        """Get color based on signal strength for rich console"""
        if dbm >= -50:
            return "green"
        elif dbm >= -60:
            return "bright_green"
        elif dbm >= -70:
            return "yellow"
        elif dbm >= -80:
            return "orange1"
        else:
            return "red"

    def get_encryption_color(self, encryption: str) -> str:
        """Get color based on encryption type"""
        encryption_lower = encryption.lower()
        if 'open' in encryption_lower or encryption == 'Unknown':
            return "red"
        elif 'wep' in encryption_lower:
            return "orange1"
        elif 'wpa2' in encryption_lower or 'wpa3' in encryption_lower:
            return "green"
        elif 'wpa' in encryption_lower:
            return "yellow"
        else:
            return "white"

    def scan_once_rich(self) -> None:
        """Scan and display results once using rich formatting"""
        self.console.print("\n[bold cyan]Scanning for WiFi networks...[/bold cyan]\n")

        with self.console.status("[bold green]Scanning...") as status:
            networks = self.scanner.scan()

        if not networks:
            self.console.print("[yellow]No networks found.[/yellow]")
            return

        # Sort networks by signal strength
        networks.sort(key=lambda x: x.signal_strength, reverse=True)

        # Create table
        table = Table(title=f"WiFi Networks Found: {len(networks)}", show_header=True, header_style="bold magenta")
        table.add_column("SSID", style="cyan", width=25)
        table.add_column("BSSID", style="blue")
        table.add_column("Signal", justify="right", width=30)
        table.add_column("Ch", justify="center", width=4)
        table.add_column("Freq", justify="center")
        table.add_column("Encryption", style="yellow")

        for network in networks:
            signal_bar = self.create_signal_bar(network.signal_strength)
            signal_quality = self.scanner.get_signal_quality(network.signal_strength)
            signal_color = self.get_signal_color(network.signal_strength)
            encryption_color = self.get_encryption_color(network.encryption)

            signal_text = f"[{signal_color}]{signal_bar} {network.signal_strength} dBm ({signal_quality})[/{signal_color}]"

            table.add_row(
                network.ssid[:24],
                network.bssid,
                signal_text,
                str(network.channel),
                f"{network.frequency:.3f} GHz",
                f"[{encryption_color}]{network.encryption}[/{encryption_color}]"
            )

        self.console.print(table)
        self.console.print(f"\n[dim]Last scan: {networks[0].last_seen}[/dim]")

    def scan_once_simple(self) -> None:
        """Scan and display results once using simple ASCII formatting"""
        print("\nScanning for WiFi networks...\n")
        networks = self.scanner.scan()

        if not networks:
            print("No networks found.")
            return

        # Sort networks by signal strength
        networks.sort(key=lambda x: x.signal_strength, reverse=True)

        print(f"Found {len(networks)} WiFi networks:\n")
        print("=" * 100)
        print(f"{'SSID':<25} {'BSSID':<18} {'Signal':<25} {'Ch':<4} {'Frequency':<12} {'Encryption':<15}")
        print("=" * 100)

        for network in networks:
            signal_bar = self.create_signal_bar_simple(network.signal_strength)
            signal_quality = self.scanner.get_signal_quality(network.signal_strength)

            print(f"{network.ssid:<25.24} "
                  f"{network.bssid:<18} "
                  f"{signal_bar:<15} {network.signal_strength:>3} dBm "
                  f"{network.channel:<4} "
                  f"{network.frequency:>6.3f} GHz   "
                  f"{network.encryption:<15}")

        print("=" * 100)
        print(f"\nLast scan: {networks[0].last_seen}")

    def create_rich_table(self, networks: List[WiFiNetwork]) -> Table:
        """Create a rich table for live display"""
        table = Table(title=f"WiFi Networks - Live Scan ({len(networks)} found)", show_header=True, header_style="bold magenta")
        table.add_column("SSID", style="cyan", width=25)
        table.add_column("BSSID", style="blue", width=17)
        table.add_column("Signal", justify="right", width=30)
        table.add_column("Ch", justify="center", width=4)
        table.add_column("Freq", justify="center", width=10)
        table.add_column("Encryption", width=15)

        # Sort by signal strength
        networks.sort(key=lambda x: x.signal_strength, reverse=True)

        for network in networks:
            signal_bar = self.create_signal_bar(network.signal_strength, width=15)
            signal_quality = self.scanner.get_signal_quality(network.signal_strength)
            signal_color = self.get_signal_color(network.signal_strength)
            encryption_color = self.get_encryption_color(network.encryption)

            signal_text = f"[{signal_color}]{signal_bar} {network.signal_strength:>3} dBm[/{signal_color}]"

            table.add_row(
                network.ssid[:24],
                network.bssid,
                signal_text,
                str(network.channel),
                f"{network.frequency:.2f} GHz",
                f"[{encryption_color}]{network.encryption[:14]}[/{encryption_color}]"
            )

        return table

    def live_scan_rich(self, interval: int = 5) -> None:
        """Continuously scan and update display using rich live updates"""
        self.console.print("\n[bold cyan]Starting live WiFi scan...[/bold cyan]")
        self.console.print("[yellow]Press Ctrl+C to stop[/yellow]\n")

        try:
            with Live(console=self.console, refresh_per_second=1) as live:
                scan_count = 0
                while True:
                    scan_count += 1
                    networks = self.scanner.scan()

                    # Create layout
                    layout = Layout()
                    layout.split_column(
                        Layout(name="header", size=3),
                        Layout(name="main"),
                        Layout(name="footer", size=3)
                    )

                    # Header
                    header_text = Text(f"WiFi Network Scanner - Scan #{scan_count}", style="bold white on blue", justify="center")
                    layout["header"].update(Panel(header_text))

                    # Main content
                    if networks:
                        table = self.create_rich_table(networks)
                        layout["main"].update(table)
                    else:
                        layout["main"].update(Panel("[yellow]No networks found[/yellow]", title="Status"))

                    # Footer
                    footer_text = f"Platform: {self.scanner.platform} | Last update: {time.strftime('%H:%M:%S')} | Press Ctrl+C to exit"
                    layout["footer"].update(Panel(Text(footer_text, style="dim", justify="center")))

                    live.update(layout)

                    # Wait before next scan
                    time.sleep(interval)

        except KeyboardInterrupt:
            self.console.print("\n[green]Scan stopped by user.[/green]")

    def live_scan_simple(self, interval: int = 5) -> None:
        """Continuously scan and update display using simple ASCII"""
        print("\nStarting live WiFi scan...")
        print("Press Ctrl+C to stop\n")

        try:
            scan_count = 0
            while True:
                scan_count += 1

                # Clear screen (works on Unix and Windows)
                print("\033[2J\033[H", end="")

                print(f"WiFi Network Scanner - Scan #{scan_count}")
                print(f"Platform: {self.scanner.platform} | Last update: {time.strftime('%H:%M:%S')}")
                print("=" * 100)

                networks = self.scanner.scan()

                if networks:
                    networks.sort(key=lambda x: x.signal_strength, reverse=True)

                    print(f"\nFound {len(networks)} WiFi networks:\n")
                    print(f"{'SSID':<25} {'BSSID':<18} {'Signal':<25} {'Ch':<4} {'Frequency':<12} {'Encryption':<15}")
                    print("-" * 100)

                    for network in networks:
                        signal_bar = self.create_signal_bar_simple(network.signal_strength)
                        print(f"{network.ssid:<25.24} "
                              f"{network.bssid:<18} "
                              f"{signal_bar:<15} {network.signal_strength:>3} dBm "
                              f"{network.channel:<4} "
                              f"{network.frequency:>6.3f} GHz   "
                              f"{network.encryption:<15}")
                else:
                    print("\nNo networks found.")

                print("=" * 100)
                print(f"\nNext scan in {interval} seconds... (Press Ctrl+C to stop)")

                time.sleep(interval)

        except KeyboardInterrupt:
            print("\n\nScan stopped by user.")

    def export_to_csv(self, filename: str) -> None:
        """Export scan results to CSV file"""
        import csv

        networks = self.scanner.scan()

        if not networks:
            print("No networks to export.")
            return

        with open(filename, 'w', newline='') as csvfile:
            fieldnames = ['SSID', 'BSSID', 'Signal_dBm', 'Signal_Quality', 'Channel', 'Frequency_GHz', 'Encryption', 'Timestamp']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            writer.writeheader()
            for network in networks:
                writer.writerow({
                    'SSID': network.ssid,
                    'BSSID': network.bssid,
                    'Signal_dBm': network.signal_strength,
                    'Signal_Quality': self.scanner.get_signal_quality(network.signal_strength),
                    'Channel': network.channel,
                    'Frequency_GHz': network.frequency,
                    'Encryption': network.encryption,
                    'Timestamp': network.last_seen
                })

        print(f"Exported {len(networks)} networks to {filename}")


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="WiFi Network Scanner - Scan and analyze nearby WiFi networks",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                    # Single scan with rich output
  %(prog)s --live             # Continuous live scanning
  %(prog)s --live -i 10       # Live scan with 10 second interval
  %(prog)s --simple           # Use simple ASCII output
  %(prog)s --export wifi.csv  # Export results to CSV
        """
    )

    parser.add_argument('-l', '--live', action='store_true',
                        help='Enable live scanning mode with continuous updates')
    parser.add_argument('-i', '--interval', type=int, default=5,
                        help='Scan interval in seconds for live mode (default: 5)')
    parser.add_argument('-s', '--simple', action='store_true',
                        help='Use simple ASCII output instead of rich formatting')
    parser.add_argument('-e', '--export', metavar='FILE',
                        help='Export scan results to CSV file')

    args = parser.parse_args()

    # Create CLI instance
    cli = WiFiCLI(use_rich=not args.simple)

    # Check for required permissions
    if cli.scanner.platform == "Linux":
        import os
        if os.geteuid() != 0:
            print("\n⚠️  WARNING: WiFi scanning on Linux typically requires root privileges.")
            print("   Run with: sudo python3 cli_scanner.py\n")

    try:
        if args.export:
            # Export mode
            cli.export_to_csv(args.export)
        elif args.live:
            # Live scanning mode
            if cli.use_rich:
                cli.live_scan_rich(interval=args.interval)
            else:
                cli.live_scan_simple(interval=args.interval)
        else:
            # Single scan mode
            if cli.use_rich:
                cli.scan_once_rich()
            else:
                cli.scan_once_simple()

    except KeyboardInterrupt:
        print("\n\nExiting...")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
