"""Setup configuration for the macOS M1 Translator Tool"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="macos-m1-translator",
    version="0.1.0",
    author="Development Team",
    description="A PyQt5-based desktop translator for macOS M1",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: MacOS :: MacOS 11",
        "Environment :: X11 Applications :: Qt",
        "Topic :: Office/Business",
        "Topic :: Text Processing",
    ],
    python_requires=">=3.9",
    install_requires=[
        "PyQt5>=5.15.0",
        "openai>=1.3.0",
        "python-dotenv>=0.21.0",
        "requests>=2.28.0",
    ],
    entry_points={
        "console_scripts": [
            "translator=src.app:main",
            "translator-cli=src.cli:main",
        ],
    },
)
