#!/usr/bin/env python3
"""
Security Audit Example
Analyzes WiFi network security and identifies potential vulnerabilities
"""

from wifi_scanner import WiFiScanner


def security_audit():
    """Perform a security audit of nearby WiFi networks"""

    scanner = WiFiScanner()

    print("WiFi Security Audit Tool")
    print("=" * 60)
    print("\nScanning networks...\n")

    networks = scanner.scan()

    if not networks:
        print("No networks found.")
        return

    # Categorize by security
    open_networks = []
    wep_networks = []
    wpa_networks = []
    wpa2_networks = []
    wpa3_networks = []
    unknown = []

    for network in networks:
        enc = network.encryption.lower()

        if 'open' in enc or enc == 'unknown':
            open_networks.append(network)
        elif 'wep' in enc:
            wep_networks.append(network)
        elif 'wpa3' in enc:
            wpa3_networks.append(network)
        elif 'wpa2' in enc:
            wpa2_networks.append(network)
        elif 'wpa' in enc:
            wpa_networks.append(network)
        else:
            unknown.append(network)

    # Display results
    print(f"Total Networks Scanned: {len(networks)}")
    print("\n" + "=" * 60)
    print("Security Distribution:")
    print("-" * 60)

    # Open networks (HIGH RISK)
    print(f"\n🔴 Open Networks (No Encryption): {len(open_networks)}")
    if open_networks:
        print("   Risk Level: HIGH")
        print("   Vulnerabilities:")
        print("   • Unencrypted data transmission")
        print("   • Easy to intercept traffic")
        print("   • No authentication required")
        print("\n   Networks:")
        for net in open_networks:
            print(f"   • {net.ssid} - {net.bssid} ({net.signal_strength} dBm)")

    # WEP networks (HIGH RISK)
    print(f"\n🟠 WEP-Encrypted Networks: {len(wep_networks)}")
    if wep_networks:
        print("   Risk Level: HIGH")
        print("   Vulnerabilities:")
        print("   • Deprecated encryption (broken since 2001)")
        print("   • Can be cracked in minutes")
        print("   • Provides false sense of security")
        print("\n   Networks:")
        for net in wep_networks:
            print(f"   • {net.ssid} - {net.bssid} ({net.signal_strength} dBm)")

    # WPA networks (MEDIUM RISK)
    print(f"\n🟡 WPA-Encrypted Networks: {len(wpa_networks)}")
    if wpa_networks:
        print("   Risk Level: MEDIUM")
        print("   Vulnerabilities:")
        print("   • Outdated, superseded by WPA2")
        print("   • Vulnerable to certain attacks")
        print("   • Should upgrade to WPA2/WPA3")
        print("\n   Networks:")
        for net in wpa_networks:
            print(f"   • {net.ssid} - {net.bssid} ({net.signal_strength} dBm)")

    # WPA2 networks (LOW RISK)
    print(f"\n🟢 WPA2-Encrypted Networks: {len(wpa2_networks)}")
    if wpa2_networks:
        print("   Risk Level: LOW")
        print("   Security:")
        print("   • Strong encryption (AES)")
        print("   • Current industry standard")
        print("   • Secure with strong password")
        print(f"\n   {len(wpa2_networks)} networks using WPA2")

    # WPA3 networks (VERY LOW RISK)
    print(f"\n🔵 WPA3-Encrypted Networks: {len(wpa3_networks)}")
    if wpa3_networks:
        print("   Risk Level: VERY LOW")
        print("   Security:")
        print("   • Latest security standard")
        print("   • Enhanced encryption")
        print("   • Protection against offline attacks")
        print(f"\n   {len(wpa3_networks)} networks using WPA3")

    # Unknown
    if unknown:
        print(f"\n⚪ Unknown Encryption: {len(unknown)}")

    # Summary and recommendations
    print("\n" + "=" * 60)
    print("Security Summary:")
    print("-" * 60)

    total_vulnerable = len(open_networks) + len(wep_networks) + len(wpa_networks)
    total_secure = len(wpa2_networks) + len(wpa3_networks)

    vulnerability_percentage = (total_vulnerable / len(networks)) * 100

    print(f"\nSecure Networks (WPA2/WPA3): {total_secure} ({(total_secure/len(networks)*100):.1f}%)")
    print(f"Vulnerable Networks: {total_vulnerable} ({vulnerability_percentage:.1f}%)")

    print("\n" + "=" * 60)
    print("Recommendations:")
    print("-" * 60)

    if open_networks or wep_networks:
        print("\n⚠️  CRITICAL:")
        print("   • Avoid connecting to Open or WEP networks")
        print("   • If you own these networks, upgrade security immediately")
        print("   • Use VPN when connecting to unsecured networks")

    if wpa_networks:
        print("\n⚡ WARNING:")
        print("   • WPA networks should be upgraded to WPA2/WPA3")
        print("   • Contact network administrator to upgrade")

    if wpa2_networks or wpa3_networks:
        print("\n✅ GOOD:")
        print("   • WPA2/WPA3 networks provide strong security")
        print("   • Ensure you use a strong, unique password")
        print("   • Consider upgrading WPA2 to WPA3 when available")

    print("\n" + "=" * 60)
    print("General Security Tips:")
    print("-" * 60)
    print("• Always use WPA2 or WPA3 encryption")
    print("• Use strong, unique passwords (12+ characters)")
    print("• Disable WPS (WiFi Protected Setup)")
    print("• Hide SSID broadcast if possible")
    print("• Regularly update router firmware")
    print("• Use MAC address filtering")
    print("• Change default router credentials")


if __name__ == "__main__":
    security_audit()
