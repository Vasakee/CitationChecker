"""
Configuration package for FUTMINNA Citation Checker.

This package contains configuration files and settings for the citation checker.
"""

from .futminna_rules import FUTMINNA_RULES, CITATION_PATTERNS
from .settings import Settings

__all__ = ["FUTMINNA_RULES", "CITATION_PATTERNS", "Settings"] 