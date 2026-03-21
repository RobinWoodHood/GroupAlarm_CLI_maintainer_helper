# GroupAlarm CLI Tool

Modern, modular command-line interface for GroupAlarm API management. Built with Python, featuring interactive menu navigation, rich terminal UI, and comprehensive testing. Export and Import Labels, Units and Appointments

## Features

- **Interactive CLI**: Navigate with arrow keys and select with Enter
- **Modern UI**: Rich, colored terminal output without emojis
- **Modular Architecture**: Cleanly separated API, UI, and export layers
- **7+ Actions**: Export users, labels, units; create labels and units from CSV
- **CSV + JSON Export**: Flexible data export formats
- **Configuration Management**: Centralized .env and YAML configuration
- **Comprehensive Testing**: Unit tests with pytest and mocks
- **Rate Limiting**: Built-in API rate limiting (0.5s between requests)
- **Error Handling**: Detailed error messages and validation

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Quick Start

1. **Navigate to the root directory** (where `.venv` will be located)
   ```bash
   cd GroupAlarm_CLI_maintainer_helper
   ```

2. **Create and activate virtual environment**
   ```bash
   # Create virtual environment
   python -m venv .venv

   # Activate virtual environment
   # On Windows (PowerShell):
   .venv\Scripts\Activate.ps1
   # On Windows (Command Prompt):
   .venv\Scripts\activate.bat
   # On macOS/Linux:
   source .venv/bin/activate
   ```

3. **Install dependencies** (from root directory)
   ```bash
   pip install -r requirements.txt
   pip install -e groupalarm-cli/
   ```
   
   The second command installs the `groupalarm_cli` package in editable mode, making it importable as a module.

4. **Configure .env and config.yaml**
   ```bash
   cp groupalarm-cli/config/.env.example groupalarm-cli/config/.env
   # Edit groupalarm-cli/config/.env and add your GroupAlarm API key

   cp groupalarm-cli/config/config.yaml.example groupalarm-cli/config/config.yaml
   # Edit groupalarm-cli/config/config.yaml and add your organization IDs
   ```

5. **Run the CLI** (from root directory)
   ```bash
   python -m groupalarm_cli.main
   ```
   
   **Note:** Use underscores `_` not dashes `-` in the module name!

## Configuration

### .env File

Located in `config/.env`:

```
GROUPALARM_API_URL=https://app.groupalarm.com/api/v1
GROUPALARM_API_KEY=your_personal_access_token_here
LOG_LEVEL=INFO
```

**Required**:
- `GROUPALARM_API_KEY`: Your GroupAlarm personal access token

**Optional**:
- `GROUPALARM_API_URL`: API endpoint (defaults to GroupAlarm cloud)
- `LOG_LEVEL`: DEBUG, INFO, WARNING, ERROR (default: INFO)
- `EXPORT_DIR`: Directory for exports (default: current directory)

### config.yaml

Located in `config/config.yaml`:

Define your organizations:

```yaml
organizations:
  1tz:
    id: 13915
    name: "1. Technisches Zug"
    description: "Technical unit"
    enabled: true
  
  my_org:
    id: 99999
    name: "My Organization"
    description: "Custom organization"
    enabled: true

api:
  timeout: 30           # Request timeout in seconds
  rate_limit_delay: 0.5 # Delay between API calls
  max_retries: 3        # Retry attempts

export:
  default_format: csv   # csv, json, or both
  encoding: utf-8-sig   # For Excel compatibility
```

## API Documentation

The OpenAPI specifications for GroupAlarm are located in the `api-docs/` directory:

- **`alarming.openapi.json`** - Alarming API specification
- **`appointment.openapi.json`** - Appointment API specification

These specifications can be viewed in SwaggerUI or imported into Postman for API exploration and testing.

## Usage

### Running the CLI

```bash
# Option 1: Module syntax (from root directory)
python -m groupalarm_cli.main
```

```bash
# Option 2: Console script (after pip install -e groupalarm-cli/)
groupalarm-cli
```

Note: The module name uses **underscores**, not dashes.

### Menu Navigation

Use **arrow keys** (↑/↓) to navigate and **Enter** to confirm:

1. **Select Organization**: Choose from configured organizations
2. **Select Action**: Choose from available operations
3. **Confirm Actions**: Additional confirmations appear as needed

### Available Actions

1. **Export Users with Labels**
   - Exports all users for selected organization
   - Includes all assigned labels in separate columns
   - Output: CSV file `GroupAlarm_[org]_users_with_labels.csv`

2. **Export Labels**
   - Exports all labels with metadata
   - Includes ID, name, description, color, priority, user counts
   - Output: CSV file `GroupAlarm_[org]_labels.csv`

3. **Create Label (Interactive)**
   - Create a single label interactively
   - Requires: label name, hex color (e.g., #FF0000)
   - Optional: description

4. **Import Labels from CSV**
   - Batch create labels from CSV file
   - CSV format: `name;color;description;priority`
   - Example:
     ```
     name;color;description;priority
     Admin;#FF0000;Administrator;1
     User;#00FF00;Regular User;2
     ```

5. **Export Units (JSON with UnitParts)**
   - Exports all units/teams with full unitParts structure
   - Includes assigned label names per unit
   - Output: JSON file `GroupAlarm_[org]_units.json`

6. **Import Units from JSON**
   - Batch create units from a previously exported JSON file
   - Automatically maps label names to new organization IDs
   - Input: JSON file generated by action 5 (Export Units)

7. **Export All**
   - Exports users, labels, and units in one operation
   - Creates 3 separate CSV files

## Import Formats

### Labels CSV (Action 4)

```csv
name;color;description;priority
Einsatzleitung;#FF0000;Leitet den Einsatz;1
Rettung;#00FF00;Rettungspersonal;2
Logistik;#0000FF;Logistische Unterstützung;3
```

### Units JSON (Action 6)

The JSON file is generated by **Action 5 (Export Units)**. Use the exported file directly to re-import units into another organization:

```json
[
  {
    "name": "Unit A",
    "shortname": "UA",
    "description": "First unit",
    "categoryID": 1,
    "isLocked": false,
    "unitParts": [
      {"labelName": "Admin"},
      {"labelName": "User"}
    ]
  }
]
```

Label names are resolved to new IDs automatically based on the target organization.

## Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=groupalarm_cli --cov-report=html

# Run specific test file
pytest tests/test_api.py

# Run in verbose mode
pytest -v
```

All tests use mocks - no live API calls are made during testing.

## Project Structure

```
.
├── groupalarm-cli/              # Main project
│   ├── groupalarm_cli/          # Main package
│   │   ├── config/              # Configuration management
│   │   │   ├── config_manager.py    # Config loader (.env + YAML)
│   │   │   └── constants.py         # Central constants
│   │   ├── api/                 # API client and operations
│   │   │   ├── client.py            # HTTP client with error handling
│   │   │   ├── users.py             # User operations
│   │   │   ├── labels.py            # Label operations
│   │   │   └── units.py             # Unit operations
│   │   ├── ui/                  # User interface
│   │   │   ├── menus.py             # Questionary menus
│   │   │   └── formatter.py         # Rich output formatting
│   │   ├── export/              # Data export
│   │   │   ├── csv_exporter.py      # CSV export/import
│   │   │   └── json_exporter.py     # JSON export/import
│   │   ├── utils/               # Utilities
│   │   │   ├── logger.py            # Logging setup
│   │   │   └── validators.py        # Input validation
│   │   └── main.py              # CLI entry point
│   ├── tests/                   # Test suite
│   │   ├── conftest.py          # Pytest fixtures
│   │   ├── test_config.py       # Config manager tests
│   │   ├── test_api.py          # API tests (with mocks)
│   │   └── test_export.py       # Export tests
│   ├── config/                  # Configuration files
│   │   ├── config.yaml          # Organization definitions
│   │   └── .env.example         # Environment template
│   ├── requirements.txt         # Python dependencies
│   ├── setup.py                 # Installation script
│   └── README.md                # Project documentation
├── api-docs/                    # API Documentation
│   ├── alarming.openapi.json    # Alarming API specification
│   └── appointment.openapi.json # Appointment API specification
├── requirements.txt             # Root level dependencies
└── README.md                    # This file
```

## Design Principles

- **No Emojis**: Clean ASCII interface with colors instead
- **Modular**: Each module has a single responsibility
- **Testable**: All functions designed for easy testing with mocks
- **User-Friendly**: Clear error messages and progress feedback
- **Centralized Config**: All settings in one place for easy customization

## Error Handling

The CLI provides detailed error messages for common issues:

- **Missing API Key**: Clear instruction to set `GROUPALARM_API_KEY` in `.env`
- **Invalid Input**: Validation messages explain expected format
- **API Errors**: HTTP status codes and API messages are shown
- **File Errors**: Clear messages when files are not found or invalid

## Performance

- **Rate Limiting**: 0.5 seconds between API calls (configurable)
- **Batch Operations**: CSV imports process multiple items efficiently
- **Memory Efficient**: Streaming where possible, no unnecessary copies
- **Preview Limiting**: Data previews show max 10 rows by default

## Troubleshooting

### Virtual Environment Issues

**"ModuleNotFoundError: No module named 'groupalarm_cli'"**
- Ensure you are in the **root directory** (where `.venv` is located)
- Check that `.venv` is **activated** (you should see `(.venv)` prefix in terminal)
- Run: `pip install -r requirements.txt` from root directory

**".venv\Scripts\Activate.ps1 cannot be loaded"** (PowerShell)
- This is a security policy issue on Windows
- Solution: Run this command once:
  ```powershell
  Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
  ```
- Then try activating again: `.venv\Scripts\Activate.ps1`

**"pip: command not found"**
- Virtual environment not activated
- Check the `(.venv)` prefix in your terminal
- Try: `.venv\Scripts\activate.bat` (Windows Command Prompt) instead of PowerShell

**"No module named 'groupalarm_cli'"**
- You forgot to install the package itself!
- Run: `pip install -e groupalarm-cli/` from the root directory
- Only running `pip install -r requirements.txt` installs dependencies, not the package

**"No module named groupalarm-cli.main"**
- You used dashes `-` instead of underscores `_`
- **Correct:** `python -m groupalarm_cli.main`
- **Wrong:** `python -m groupalarm-cli.main` ❌

### "GROUPALARM_API_KEY not found"
- Ensure `config/.env` file exists
- Add your API token: `GROUPALARM_API_KEY=your_token`
- Restart the CLI

### "Organizations not found in config.yaml"
- Check `config/config.yaml` exists
- Verify YAML syntax (use online YAML validator if unsure)
- Ensure at least one organization with `enabled: true`

### "Connection error: API did not respond"
- Check internet connection
- Verify `GROUPALARM_API_URL` is correct
- Try again later if API is temporarily down

### CSV Import Fails
- Check file encoding is UTF-8 (not UTF-16 or ANSI)
- Verify column separator is semicolon `;` not comma
- Ensure header row matches expected columns

## Contributing

To modify and extend:

1. **Add New Action**: Update `menus.py` and `main.py`
2. **Add API Function**: Create in appropriate module under `api/`
3. **Add Tests**: Follow patterns in `tests/` directory
4. **Update Docs**: Modify this README

## License

Specify your license here (e.g., MIT, Apache 2.0)

## Support

For issues, questions, or suggestions:
- Check the Troubleshooting section above
- Review test examples in `tests/`
- Check configuration examples in `config/`

## Version History

### v1.0.0 (2026-03-21)
- Initial release
- 7 main actions
- CSV export for users and labels
- JSON export/import for units (with full unitParts structure)
- Comprehensive testing
- Modern CLI interface
