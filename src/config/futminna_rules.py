"""
FUTMINNA Reference Style Rules Configuration

This module contains the specific rules and patterns for the FUTMINNA
reference style used by the Federal University of Technology, Minna.
"""

# FUTMINNA Citation Style Rules
FUTMINNA_RULES = {
    # Author formatting rules
    'author_format': {
        'style': 'last_first',  # Last name, First initial(s)
        'capitalization': 'title_case',
        'initials': 'uppercase',
        'separator': ', ',
        'multiple_authors': {
            'two_authors': '&',
            'three_plus_authors': 'et al.',
            'et_al_threshold': 3
        }
    },
    
    # Year formatting rules
    'year_format': {
        'style': 'parentheses',  # (YYYY) or [YYYY]
        'brackets': 'round',  # () or []
        'required': True,
        'range': {
            'min': 1900,
            'max': 2030
        }
    },
    
    # Page number formatting rules
    'page_format': {
        'single_page': 'p.',
        'multiple_pages': 'pp.',
        'separator': ' ',
        'range_separator': '-',
        'required': False
    },
    
    # In-text citation rules
    'in_text_citation': {
        'preferred_format': 'parenthetical',  # (Author, Year)
        'alternative_format': 'narrative',    # Author (Year)
        'punctuation': {
            'before_citation': '',
            'after_citation': '',
            'author_year_separator': ', '
        }
    },
    
    # Reference list rules
    'reference_list': {
        'ordering': 'alphabetical',
        'sort_by': 'last_name',
        'format': 'hanging_indent',
        'spacing': 'double',
        'punctuation': {
            'author_separator': ', ',
            'author_year_separator': '. ',
            'year_title_separator': '. ',
            'title_publisher_separator': '. '
        }
    },
    
    # Error severity levels
    'error_severity': {
        'critical': [
            'missing_authors',
            'missing_year',
            'invalid_year_format'
        ],
        'high': [
            'future_year',
            'unreasonable_year',
            'missing_parentheses'
        ],
        'medium': [
            'author_format',
            'page_format',
            'inconsistent_author'
        ],
        'low': [
            'duplicate_citation',
            'mixed_styles',
            'minor_formatting'
        ]
    }
}

# Citation patterns for parsing
CITATION_PATTERNS = {
    'in_text': [
        # Pattern 1: (Author, Year)
        r'\(([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*(\d{4})\)',
        
        # Pattern 2: (Author1 & Author2, Year)
        r'\(([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+&\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*(\d{4})\)',
        
        # Pattern 3: (Author et al., Year)
        r'\(([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+et\s+al\.),\s*(\d{4})\)',
        
        # Pattern 4: (Author, Year, p. X)
        r'\(([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*(\d{4}),\s*p\.\s*(\d+)\)',
        
        # Pattern 5: (Author, Year, pp. X-Y)
        r'\(([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*(\d{4}),\s*pp\.\s*(\d+-\d+)\)',
        
        # Pattern 6: Author (Year)
        r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+\((\d{4})\)',
        
        # Pattern 7: Author (Year, p. X)
        r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+\((\d{4}),\s*p\.\s*(\d+)\)',
        
        # Pattern 8: Author (Year, pp. X-Y)
        r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+\((\d{4}),\s*pp\.\s*(\d+-\d+)\)'
    ],
    
    'reference_list': [
        # Pattern 1: LastName, F. (Year). Title. Publisher.
        r'([A-Z][a-z]+),\s*([A-Z])\.\s*\((\d{4})\)\.\s*(.+)',
        
        # Pattern 2: LastName, F. & LastName, G. (Year). Title. Publisher.
        r'([A-Z][a-z]+),\s*([A-Z])\.\s*&\s*([A-Z][a-z]+),\s*([A-Z])\.\s*\((\d{4})\)\.\s*(.+)',
        
        # Pattern 3: LastName, F. et al. (Year). Title. Publisher.
        r'([A-Z][a-z]+),\s*([A-Z])\.\s+et\s+al\.\s*\((\d{4})\)\.\s*(.+)'
    ]
}

# Common author name patterns
AUTHOR_PATTERNS = {
    'single_author': r'^[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*$',
    'two_authors': r'^[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+&\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*$',
    'multiple_authors': r'^[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+et\s+al\.$',
    'initials': r'^[A-Z]\.[A-Z]\.$'
}

# Page number patterns
PAGE_PATTERNS = {
    'single_page': r'^\d+$',
    'page_range': r'^\d+-\d+$',
    'multiple_pages': r'^\d+(?:,\s*\d+)*$'
}

# Year validation patterns
YEAR_PATTERNS = {
    'four_digit': r'^\d{4}$',
    'year_range': r'^\d{4}-\d{4}$',
    'year_with_letter': r'^\d{4}[a-z]$'
}

# Error messages and suggestions
ERROR_MESSAGES = {
    'missing_authors': {
        'message': 'Citation is missing author information',
        'suggestion': 'Add author name(s) to citation'
    },
    'missing_year': {
        'message': 'Citation is missing year',
        'suggestion': 'Add publication year to citation'
    },
    'invalid_year_format': {
        'message': 'Invalid year format',
        'suggestion': 'Use 4-digit year format (e.g., 2023)'
    },
    'future_year': {
        'message': 'Year is in the future',
        'suggestion': 'Verify year is correct'
    },
    'unreasonable_year': {
        'message': 'Year is outside reasonable range',
        'suggestion': 'Check if year is correct'
    },
    'missing_parentheses': {
        'message': 'In-text citation should be in parentheses',
        'suggestion': 'Use format (Author, Year) or Author (Year)'
    },
    'author_format': {
        'message': 'Incorrect author name format',
        'suggestion': 'Use format: LastName, FirstInitial.'
    },
    'page_format': {
        'message': 'Incorrect page number format',
        'suggestion': 'Use format: p. 123 or pp. 123-456'
    },
    'inconsistent_author': {
        'message': 'Inconsistent author format throughout document',
        'suggestion': 'Use consistent author format'
    },
    'duplicate_citation': {
        'message': 'Duplicate citation found',
        'suggestion': 'Consider combining or removing duplicate'
    },
    'mixed_styles': {
        'message': 'Mixed citation styles detected',
        'suggestion': 'Choose one citation style and use consistently'
    }
}

# Validation functions
def validate_author_name(author: str) -> bool:
    """Validate author name format according to FUTMINNA rules."""
    import re
    return bool(re.match(AUTHOR_PATTERNS['single_author'], author))

def validate_year(year: str) -> bool:
    """Validate year format according to FUTMINNA rules."""
    import re
    if not re.match(YEAR_PATTERNS['four_digit'], year):
        return False
    
    try:
        year_int = int(year)
        return FUTMINNA_RULES['year_format']['range']['min'] <= year_int <= FUTMINNA_RULES['year_format']['range']['max']
    except ValueError:
        return False

def validate_page_numbers(pages: str) -> bool:
    """Validate page number format according to FUTMINNA rules."""
    import re
    return (bool(re.match(PAGE_PATTERNS['single_page'], pages)) or
            bool(re.match(PAGE_PATTERNS['page_range'], pages)) or
            bool(re.match(PAGE_PATTERNS['multiple_pages'], pages)))

def format_author_name(last_name: str, first_initial: str) -> str:
    """Format author name according to FUTMINNA rules."""
    return f"{last_name}, {first_initial}."

def format_citation(authors: list, year: str, pages: str = None) -> str:
    """Format citation according to FUTMINNA rules."""
    if len(authors) == 1:
        author_text = authors[0]
    elif len(authors) == 2:
        author_text = f"{authors[0]} & {authors[1]}"
    else:
        author_text = f"{authors[0]} et al."
    
    citation = f"({author_text}, {year})"
    
    if pages:
        if '-' in pages:
            citation += f", pp. {pages}"
        else:
            citation += f", p. {pages}"
    
    return citation 