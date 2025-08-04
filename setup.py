"""
Setup script for FUTMINNA Citation Checker

This script handles the installation and distribution of the citation checker.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

# Read requirements
requirements = []
with open('requirements.txt', 'r', encoding='utf-8') as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith('#'):
            requirements.append(line)

setup(
    name="futminna-citation-checker",
    version="1.0.0",
    author="FUTMINNA Citation Checker Team",
    author_email="support@futminna-citation-checker.com",
    description="Automated citation error identification for FUTMINNA reference style",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/futminna/citation-checker",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Education",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Education",
        "Topic :: Scientific/Engineering :: Information Analysis",
        "Topic :: Text Processing :: Linguistic",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.3.0",
            "pytest-cov>=4.0.0",
            "pytest-mock>=3.10.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.0.0",
        ],
        "gui": [
            "tkinter-tooltip>=2.0.0",
            "PyQt5>=5.15.0",
        ],
        "docs": [
            "sphinx>=6.0.0",
            "sphinx-rtd-theme>=1.2.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "futminna-citation-checker=main:main",
            "citation-checker=main:main",
        ],
    },
    include_package_data=True,
    package_data={
        "src.config": ["*.yaml", "*.yml", "*.json"],
        "src.docs": ["*.md", "*.txt"],
    },
    keywords=[
        "citation",
        "reference",
        "academic",
        "research",
        "writing",
        "style",
        "futminna",
        "university",
        "education",
        "automation",
    ],
    project_urls={
        "Bug Reports": "https://github.com/futminna/citation-checker/issues",
        "Source": "https://github.com/futminna/citation-checker",
        "Documentation": "https://futminna-citation-checker.readthedocs.io/",
    },
    zip_safe=False,
) 