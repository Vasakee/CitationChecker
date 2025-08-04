"""
Microsoft Word Interface Module

This module provides the interface for communicating with Microsoft Word
and extracting document content for citation analysis.
"""

import win32com.client
import logging
from typing import Optional, List, Dict, Any
from pathlib import Path
import tempfile
import os

logger = logging.getLogger(__name__)


class WordInterface:
    """
    Interface for interacting with Microsoft Word documents.
    
    This class handles:
    - Connecting to Microsoft Word
    - Extracting document content
    - Highlighting errors in the document
    - Applying corrections
    """
    
    def __init__(self):
        self.word_app = None
        self.active_document = None
        self.is_connected = False
        
    def connect_to_word(self) -> bool:
        """
        Connect to Microsoft Word application.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            self.word_app = win32com.client.Dispatch("Word.Application")
            self.word_app.Visible = True
            self.is_connected = True
            logger.info("Successfully connected to Microsoft Word")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Microsoft Word: {e}")
            self.is_connected = False
            return False
    
    def get_active_document(self) -> Optional[Any]:
        """
        Get the currently active document.
        
        Returns:
            Word document object or None if no document is active
        """
        if not self.is_connected:
            if not self.connect_to_word():
                return None
        
        try:
            self.active_document = self.word_app.ActiveDocument
            logger.info(f"Active document: {self.active_document.Name}")
            return self.active_document
        except Exception as e:
            logger.error(f"Failed to get active document: {e}")
            return None
    
    def extract_document_text(self, document=None) -> str:
        """
        Extract text content from a Word document.
        
        Args:
            document: Word document object (uses active document if None)
            
        Returns:
            Document text content
        """
        if document is None:
            document = self.get_active_document()
        
        if document is None:
            logger.error("No document available for text extraction")
            return ""
        
        try:
            # Extract text from the entire document
            text = document.Content.Text
            logger.info(f"Extracted {len(text)} characters from document")
            return text
        except Exception as e:
            logger.error(f"Failed to extract document text: {e}")
            return ""
    
    def get_document_info(self, document=None) -> Dict[str, Any]:
        """
        Get document metadata and information.
        
        Args:
            document: Word document object (uses active document if None)
            
        Returns:
            Dictionary containing document information
        """
        if document is None:
            document = self.get_active_document()
        
        if document is None:
            return {}
        
        try:
            info = {
                'name': document.Name,
                'path': document.FullName,
                'word_count': document.Words.Count,
                'character_count': document.Characters.Count,
                'paragraph_count': document.Paragraphs.Count,
                'page_count': document.ComputeStatistics(2),  # wdStatisticPages
                'created_date': document.BuiltinDocumentProperties("Creation Date").Value,
                'modified_date': document.BuiltinDocumentProperties("Last Save Time").Value,
                'author': document.BuiltinDocumentProperties("Author").Value,
                'title': document.BuiltinDocumentProperties("Title").Value,
            }
            logger.info(f"Document info: {info['name']} ({info['word_count']} words)")
            return info
        except Exception as e:
            logger.error(f"Failed to get document info: {e}")
            return {}
    
    def highlight_error(self, start_pos: int, end_pos: int, error_type: str = "citation_error"):
        """
        Highlight an error in the document.
        
        Args:
            start_pos: Start position of the error
            end_pos: End position of the error
            error_type: Type of error for color coding
        """
        if not self.active_document:
            logger.error("No active document for highlighting")
            return
        
        try:
            # Get the range for the error
            error_range = self.active_document.Range(start_pos, end_pos)
            
            # Apply highlighting based on error type
            if error_type == "critical":
                error_range.HighlightColorIndex = 6  # Red
            elif error_type == "high":
                error_range.HighlightColorIndex = 7  # Yellow
            elif error_type == "medium":
                error_range.HighlightColorIndex = 8  # Blue
            else:
                error_range.HighlightColorIndex = 9  # Green
            
            logger.info(f"Highlighted error at positions {start_pos}-{end_pos}")
        except Exception as e:
            logger.error(f"Failed to highlight error: {e}")
    
    def add_comment(self, start_pos: int, end_pos: int, comment_text: str):
        """
        Add a comment to the document at the specified position.
        
        Args:
            start_pos: Start position for the comment
            end_pos: End position for the comment
            comment_text: Text of the comment
        """
        if not self.active_document:
            logger.error("No active document for adding comment")
            return
        
        try:
            # Get the range for the comment
            comment_range = self.active_document.Range(start_pos, end_pos)
            
            # Add the comment
            comment = self.active_document.Comments.Add(comment_range, comment_text)
            logger.info(f"Added comment at positions {start_pos}-{end_pos}")
        except Exception as e:
            logger.error(f"Failed to add comment: {e}")
    
    def replace_text(self, start_pos: int, end_pos: int, new_text: str) -> bool:
        """
        Replace text in the document.
        
        Args:
            start_pos: Start position of text to replace
            end_pos: End position of text to replace
            new_text: New text to insert
            
        Returns:
            True if replacement successful, False otherwise
        """
        if not self.active_document:
            logger.error("No active document for text replacement")
            return False
        
        try:
            # Get the range to replace
            replace_range = self.active_document.Range(start_pos, end_pos)
            
            # Replace the text
            replace_range.Text = new_text
            logger.info(f"Replaced text at positions {start_pos}-{end_pos}")
            return True
        except Exception as e:
            logger.error(f"Failed to replace text: {e}")
            return False
    
    def save_document(self, file_path: Optional[str] = None) -> bool:
        """
        Save the active document.
        
        Args:
            file_path: Optional path to save the document (if None, saves to current location)
            
        Returns:
            True if save successful, False otherwise
        """
        if not self.active_document:
            logger.error("No active document to save")
            return False
        
        try:
            if file_path:
                self.active_document.SaveAs(file_path)
                logger.info(f"Document saved to: {file_path}")
            else:
                self.active_document.Save()
                logger.info("Document saved to current location")
            return True
        except Exception as e:
            logger.error(f"Failed to save document: {e}")
            return False
    
    def create_backup(self) -> Optional[str]:
        """
        Create a backup of the current document.
        
        Returns:
            Path to backup file or None if failed
        """
        if not self.active_document:
            logger.error("No active document to backup")
            return None
        
        try:
            # Get original file path
            original_path = self.active_document.FullName
            
            # Create backup path
            original_file = Path(original_path)
            backup_path = original_file.parent / f"{original_file.stem}_backup{original_file.suffix}"
            
            # Save backup
            self.active_document.SaveAs(str(backup_path))
            logger.info(f"Backup created: {backup_path}")
            return str(backup_path)
        except Exception as e:
            logger.error(f"Failed to create backup: {e}")
            return None
    
    def get_selection_text(self) -> str:
        """
        Get the currently selected text in the document.
        
        Returns:
            Selected text or empty string if no selection
        """
        if not self.active_document:
            logger.error("No active document for selection")
            return ""
        
        try:
            selection = self.word_app.Selection
            selected_text = selection.Text
            logger.info(f"Selected text: {len(selected_text)} characters")
            return selected_text
        except Exception as e:
            logger.error(f"Failed to get selection: {e}")
            return ""
    
    def go_to_position(self, position: int):
        """
        Move cursor to a specific position in the document.
        
        Args:
            position: Character position to move to
        """
        if not self.active_document:
            logger.error("No active document for navigation")
            return
        
        try:
            selection = self.word_app.Selection
            selection.GoTo(What=1, Which=1, Count=position)  # wdGoToCharacter
            logger.info(f"Moved cursor to position {position}")
        except Exception as e:
            logger.error(f"Failed to navigate to position: {e}")
    
    def close_document(self, save_changes: bool = True):
        """
        Close the active document.
        
        Args:
            save_changes: Whether to save changes before closing
        """
        if not self.active_document:
            logger.error("No active document to close")
            return
        
        try:
            if save_changes:
                self.active_document.Save()
            self.active_document.Close()
            self.active_document = None
            logger.info("Document closed")
        except Exception as e:
            logger.error(f"Failed to close document: {e}")
    
    def quit_word(self):
        """Close Microsoft Word application."""
        if self.word_app:
            try:
                self.word_app.Quit()
                self.word_app = None
                self.is_connected = False
                logger.info("Microsoft Word closed")
            except Exception as e:
                logger.error(f"Failed to close Microsoft Word: {e}")
    
    def __del__(self):
        """Cleanup when object is destroyed."""
        if self.is_connected:
            self.quit_word() 