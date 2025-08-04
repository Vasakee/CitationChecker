"""
Microsoft Word Add-in Interface

This package provides the interface for integrating the citation checker
with Microsoft Word as an add-in.
"""

from .word_interface import WordInterface
from .addin_controller import AddinController

__all__ = ["WordInterface", "AddinController"] 