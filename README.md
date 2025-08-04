# FUTMINNA Citation Checker

An automated citation error identification system for FUTMINNA reference style, designed as a Microsoft Word add-in.

## Overview

This project provides a Python-based solution for automatically identifying and correcting citation errors in academic documents according to the Federal University of Technology, Minna (FUTMINNA) reference style guidelines.

## Features

- **Automated Citation Detection**: Identifies citations in Microsoft Word documents
- **Style Validation**: Validates citations against FUTMINNA reference style guidelines
- **Error Reporting**: Provides detailed error reports with suggestions for corrections
- **Microsoft Word Integration**: Works as an add-in within Microsoft Word
- **Batch Processing**: Can process multiple documents simultaneously
- **Customizable Rules**: Configurable citation style rules

## Project Structure

```
citationchecker/
├── src/
│   ├── core/
│   │   ├── __init__.py
│   │   ├── citation_parser.py
│   │   ├── style_validator.py
│   │   └── error_detector.py
│   ├── word_addin/
│   │   ├── __init__.py
│   │   ├── word_interface.py
│   │   └── addin_controller.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── text_processor.py
│   │   └── file_handler.py
│   └── config/
│       ├── __init__.py
│       ├── futminna_rules.py
│       └── settings.py
├── tests/
│   ├── __init__.py
│   ├── test_citation_parser.py
│   ├── test_style_validator.py
│   └── test_word_interface.py
├── docs/
│   ├── futminna_style_guide.md
│   └── api_documentation.md
├── requirements.txt
├── setup.py
├── main.py
└── README.md
```

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd citationchecker
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install the Word add-in:
```bash
python setup.py install
```

## Usage

### As a Python Module

```python
from src.core.citation_parser import CitationParser
from src.core.style_validator import StyleValidator

# Initialize components
parser = CitationParser()
validator = StyleValidator()

# Process a document
citations = parser.extract_citations(document_text)
errors = validator.validate_citations(citations)

# Print results
for error in errors:
    print(f"Error: {error.message}")
    print(f"Location: {error.location}")
    print(f"Suggestion: {error.suggestion}")
```

### As a Word Add-in

1. Open Microsoft Word
2. Navigate to the Add-ins section
3. Select "FUTMINNA Citation Checker"
4. Click "Check Citations" to analyze the current document

## FUTMINNA Reference Style Guidelines

The system validates citations according to the following FUTMINNA guidelines:

- **Author Format**: Last name, First initial(s)
- **Year Format**: (YYYY) or [YYYY]
- **Page Numbers**: p. or pp. for page references
- **Multiple Authors**: Use "&" for 2 authors, "et al." for 3+ authors
- **In-text Citations**: (Author, Year) or Author (Year)
- **Reference List**: Alphabetical order by author's last name

## Configuration

Edit `src/config/futminna_rules.py` to customize citation style rules:

```python
# Example rule configuration
CITATION_RULES = {
    'author_format': 'last_first',
    'year_format': 'parentheses',
    'page_format': 'p_pp',
    'multiple_authors': 'et_al_after_2'
}
```

## Testing

Run the test suite:

```bash
python -m pytest tests/
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions, please contact the development team or create an issue in the repository. 