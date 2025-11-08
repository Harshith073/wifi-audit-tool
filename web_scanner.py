#!/usr/bin/env python3
"""
WiFi Network Scanner - Web Interface
Web-based interface with real-time updates using Flask and SocketIO
"""

import json
import threading
import time
from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit
from wifi_scanner import WiFiScanner

app = Flask(__name__)
app.config['SECRET_KEY'] = 'wifi-scanner-secret-key-change-in-production'
socketio = SocketIO(app, cors_allowed_origins="*")

# Global scanner instance
scanner = WiFiScanner()

# Scanning control
scanning_active = False
scan_thread = None
scan_interval = 5  # seconds


def background_scan():
    """Background thread for continuous scanning"""
    global scanning_active

    while scanning_active:
        try:
            # Perform scan
            networks = scanner.scan()

            # Convert to list of dictionaries
            networks_data = [network.to_dict() for network in networks]

            # Sort by signal strength
            networks_data.sort(key=lambda x: x['signal_strength'], reverse=True)

            # Add signal quality
            for network in networks_data:
                network['signal_quality'] = scanner.get_signal_quality(network['signal_strength'])
                network['signal_percent'] = scanner._dbm_to_percent(network['signal_strength'])

            # Emit to all connected clients
            socketio.emit('scan_update', {
                'networks': networks_data,
                'count': len(networks_data),
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
            }, namespace='/wifi')

        except Exception as e:
            print(f"Error during background scan: {e}")
            socketio.emit('scan_error', {'error': str(e)}, namespace='/wifi')

        # Wait before next scan
        time.sleep(scan_interval)


@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html', platform=scanner.platform)


@app.route('/api/scan')
def api_scan():
    """API endpoint for single scan"""
    try:
        networks = scanner.scan()
        networks_data = [network.to_dict() for network in networks]

        # Sort by signal strength
        networks_data.sort(key=lambda x: x['signal_strength'], reverse=True)

        # Add signal quality
        for network in networks_data:
            network['signal_quality'] = scanner.get_signal_quality(network['signal_strength'])
            network['signal_percent'] = scanner._dbm_to_percent(network['signal_strength'])

        return jsonify({
            'success': True,
            'networks': networks_data,
            'count': len(networks_data),
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/status')
def api_status():
    """API endpoint for scanner status"""
    return jsonify({
        'platform': scanner.platform,
        'scanning': scanning_active,
        'interval': scan_interval
    })


@socketio.on('connect', namespace='/wifi')
def handle_connect():
    """Handle client connection"""
    print('Client connected')
    emit('connected', {'platform': scanner.platform})


@socketio.on('disconnect', namespace='/wifi')
def handle_disconnect():
    """Handle client disconnection"""
    print('Client disconnected')


@socketio.on('start_scan', namespace='/wifi')
def handle_start_scan(data=None):
    """Handle start scanning request"""
    global scanning_active, scan_thread, scan_interval

    if data and 'interval' in data:
        scan_interval = max(3, int(data['interval']))

    if not scanning_active:
        scanning_active = True
        scan_thread = threading.Thread(target=background_scan, daemon=True)
        scan_thread.start()
        emit('scan_started', {'interval': scan_interval})
        print('Live scanning started')
    else:
        emit('scan_already_running', {'interval': scan_interval})


@socketio.on('stop_scan', namespace='/wifi')
def handle_stop_scan():
    """Handle stop scanning request"""
    global scanning_active

    if scanning_active:
        scanning_active = False
        emit('scan_stopped', {})
        print('Live scanning stopped')
    else:
        emit('scan_not_running', {})


@socketio.on('single_scan', namespace='/wifi')
def handle_single_scan():
    """Handle single scan request"""
    try:
        networks = scanner.scan()
        networks_data = [network.to_dict() for network in networks]

        # Sort by signal strength
        networks_data.sort(key=lambda x: x['signal_strength'], reverse=True)

        # Add signal quality
        for network in networks_data:
            network['signal_quality'] = scanner.get_signal_quality(network['signal_strength'])
            network['signal_percent'] = scanner._dbm_to_percent(network['signal_strength'])

        emit('scan_update', {
            'networks': networks_data,
            'count': len(networks_data),
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
        })

    except Exception as e:
        emit('scan_error', {'error': str(e)})


def main():
    """Main entry point for web interface"""
    import argparse
    import os

    parser = argparse.ArgumentParser(description="WiFi Network Scanner - Web Interface")
    parser.add_argument('-p', '--port', type=int, default=5000,
                        help='Port to run web server on (default: 5000)')
    parser.add_argument('-h', '--host', type=str, default='127.0.0.1',
                        help='Host to bind to (default: 127.0.0.1)')
    parser.add_argument('--debug', action='store_true',
                        help='Enable debug mode')

    args = parser.parse_args()

    # Check for required permissions
    if scanner.platform == "Linux":
        if os.geteuid() != 0:
            print("\n⚠️  WARNING: WiFi scanning on Linux typically requires root privileges.")
            print("   Run with: sudo python3 web_scanner.py\n")

    print(f"\n🌐 Starting WiFi Scanner Web Interface...")
    print(f"   Platform: {scanner.platform}")
    print(f"   URL: http://{args.host}:{args.port}")
    print(f"\n   Press Ctrl+C to stop\n")

    try:
        socketio.run(app, host=args.host, port=args.port, debug=args.debug)
    except KeyboardInterrupt:
        print("\n\nShutting down...")
        scanning_active = False


if __name__ == '__main__':
    main()
