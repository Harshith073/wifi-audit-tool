#!/usr/bin/env python3
"""
Setup script for WiFi Network Scanner
"""

from setuptools import setup, find_packages
import os

# Read the README file
with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

# Read requirements
with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="wifi-audit-tool",
    version="1.0.0",
    author="WiFi Audit Tool Contributors",
    description="Cross-platform WiFi network scanner and analyzer",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/wifi-audit-tool",
    py_modules=["wifi_scanner", "cli_scanner", "web_scanner"],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "Intended Audience :: Education",
        "Topic :: System :: Networking",
        "Topic :: Security",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
        "Operating System :: Microsoft :: Windows",
        "Operating System :: POSIX :: Linux",
        "Operating System :: MacOS",
    ],
    python_requires=">=3.7",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "wifi-scan=cli_scanner:main",
            "wifi-web=web_scanner:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["templates/*.html"],
    },
    keywords="wifi scanner network security audit wireless 802.11 penetration-testing",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/wifi-audit-tool/issues",
        "Source": "https://github.com/yourusername/wifi-audit-tool",
    },
)
