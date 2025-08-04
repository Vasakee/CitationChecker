"""
FUTMINNA Citation Checker

An automated citation error identification system for FUTMINNA reference style.
"""

__version__ = "1.0.0"
__author__ = "FUTMINNA Citation Checker Team"
__email__ = "support@futminna-citation-checker.com"

from .core.citation_parser import CitationParser
from .core.style_validator import StyleValidator
from .core.error_detector import ErrorDetector

__all__ = [
    "CitationParser",
    "StyleValidator", 
    "ErrorDetector"
] 