import os
from setuptools import setup, find_packages

setup(
    name="antigravity-client",  # Renamed to avoid google- prefix restrictions
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "requests>=2.31.0",
        "google-auth>=2.0.0",         # Added for robust token handling if we switch
        "google-auth-oauthlib>=1.0.0" # Added for potential future standard auth
    ],
    author="Clawdbot Agent",
    author_email="agent@clawdbot.dev", 
    description="Unofficial Python client for Google Antigravity (Cloud Code Assist)",
    long_description=open("README.md").read() if os.path.exists("README.md") else "Python client for Google Antigravity",
    long_description_content_type="text/markdown",
    url="https://github.com/13725102796/antigravity-client",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
)
