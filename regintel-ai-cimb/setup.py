"""Setup configuration for RegIntel AI - CIMB Bank Berhad."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [
        line.strip()
        for line in fh
        if line.strip() and not line.startswith("#")
    ]

setup(
    name="regintel-ai-cimb",
    version="1.0.0",
    author="CIMB Bank Berhad - AI Platform Team",
    author_email="ai-platform@cimb.com",
    description="Agentic AI-Powered Compliance & Regulatory Intelligence Platform for CIMB Bank Berhad",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/cimb-bank/regintel-ai",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Financial and Insurance Industry",
        "Topic :: Office/Business :: Financial :: Investment",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
        "Environment :: Web Environment",
        "Framework :: Streamlit",
    ],
    python_requires=">=3.11",
    install_requires=requirements,
    extras_require={
        "dev": [
            "black>=24.1.0",
            "isort>=5.13.0",
            "flake8>=7.0.0",
            "mypy>=1.8.0",
            "pre-commit>=3.6.0",
            "pytest>=8.0.0",
            "pytest-asyncio>=0.23.0",
            "pytest-cov>=4.1.0",
        ],
        "gpu": [
            "faiss-gpu>=1.7.4",
        ],
    },
    entry_points={
        "console_scripts": [
            "regintel=app.main:main",
            "regintel-eval=scripts.evaluate_agents:main",
            "regintel-seed=scripts.seed_knowledge_base:main",
        ],
    },
    include_package_data=True,
    package_data={
        "config": ["*.yaml"],
        "knowledge_base": ["*.md", "*.pdf", "*.txt"],
    },
    zip_safe=False,
)
