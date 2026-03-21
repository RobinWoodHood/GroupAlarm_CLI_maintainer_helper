"""Setup script for GroupAlarm CLI"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_file = Path(__file__).parent / "README.md"
if readme_file.exists():
    long_description = readme_file.read_text(encoding="utf-8")
else:
    long_description = "Modern CLI tool for GroupAlarm API"

setup(
    name="groupalarm-cli",
    version="1.0.0",
    author="GroupAlarm CLI Contributors",
    description="Modern, modular CLI tool for GroupAlarm API management",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/groupalarm-cli",
    packages=find_packages(exclude=["tests", "*.tests", "*.tests.*"]),
    python_requires=">=3.8",
    install_requires=[
        "requests>=2.28.0",
        "pandas>=1.5.0",
        "python-dotenv>=0.20.0",
        "pyyaml>=6.0",
        "questionary>=1.10.0,<2.0.0",
        "prompt-toolkit>=3.0.0,<3.0.37",
        "rich>=13.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "pytest-mock>=3.10.0",
            "black>=23.0.0",
            "flake8>=5.0.0",
            "pylint>=2.16.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "groupalarm-cli=groupalarm_cli.main:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: System Administrators",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
        "Topic :: System :: Monitoring",
        "Topic :: Internet :: WWW/HTTP",
    ],
)
