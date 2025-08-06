# Cursor Usage Report Generator

This repository contains tools to generate comprehensive usage reports for Cursor IDE across your organization. The tools analyze local Cursor installations and generate detailed CSV reports showing user activity, sorted by usage levels.

## 📋 Overview

The toolkit includes two complementary scripts:

1. **`cursor_usage_report.sh`** - Bash script for quick analysis
2. **`cursor_enterprise_usage.py`** - Python script with advanced features

Both scripts analyze local Cursor installations on macOS systems and generate detailed usage reports.

## 🚀 Quick Start

### Prerequisites

- **macOS** (both scripts are designed for Mac systems)
- **Cursor IDE** installed on target systems
- **Python 3.6+** (for the Python script)
- **Administrative access** to scan user directories

### Option 1: Bash Script (Recommended for simplicity)

```bash
# Make the script executable
chmod +x cursor_usage_report.sh

# Run the analysis
./cursor_usage_report.sh

# Or specify a custom output file
./cursor_usage_report.sh my_company_cursor_report.csv
```

### Option 2: Python Script (Recommended for advanced features)

```bash
# Install optional dependencies
pip install pandas

# Run the analysis
python3 cursor_enterprise_usage.py

# With custom options
python3 cursor_enterprise_usage.py --output company_report --format both --enterprise
```

## 📊 Generated Reports

### CSV Output Columns

| Column | Description |
|--------|-------------|
| Username | System username |
| Full Name | User's full name from system |
| Total Sessions | Number of Cursor sessions |
| AI Requests | Count of AI-related requests |
| Tab Completions | Number of tab completions used |
| Chat Messages | Chat interactions with AI |
| First Usage | Date of first Cursor usage |
| Last Usage | Date of most recent usage |
| Files Indexed | Number of indexed files |
| Privacy Mode | Whether privacy mode is enabled |
| Last System Login | Last system login date |
| Usage Score | Calculated composite usage score |

### Usage Score Calculation

The usage score is calculated using a weighted formula:
- Sessions × 10
- AI Requests × 5  
- Tab Completions × 2
- Chat Messages × 3
- Error penalty (max 50 points deducted)

Users are automatically sorted by usage score (highest to lowest).

## 🔍 What the Scripts Analyze

### Data Sources

1. **Cursor Logs** (`~/Library/Application Support/Cursor/logs/`)
   - Session directories (each represents a Cursor session)
   - Log files containing activity data
   - Error logs and system events

2. **User Settings** (`~/Library/Application Support/Cursor/User/settings.json`)
   - Privacy mode configuration
   - Indexing preferences
   - Preferred AI models

3. **System Information**
   - User full names
   - Last login times
   - Account types (Admin/Standard)

### Limitations

- **Local Analysis Only**: Scripts analyze local installations, not cloud-based enterprise data
- **macOS Specific**: Designed for Mac systems (paths and commands)
- **Privacy Mode Impact**: Users with privacy mode may have limited log data
- **Permissions Required**: Needs access to user directories (may require admin privileges)

## 🏢 Enterprise Considerations

### For Cursor Enterprise Customers

If your organization uses **Cursor Enterprise**, you may have access to:
- Centralized usage analytics via the admin dashboard
- Team-based reporting
- API access for programmatic data collection
- More detailed usage metrics

Contact your Cursor Enterprise administrator or Cursor support for enterprise-specific reporting options.

### Security & Privacy

- Scripts only read local log files and system information
- No data is transmitted externally
- Respects privacy mode settings
- Can be run offline

## 📋 Sample Output

```
==============================
CURSOR USAGE REPORT SUMMARY
==============================
Report generated: 2025-01-27 10:30:45
Total users analyzed: 12
Active users (with usage): 9
Average usage score: 156.78
Report saved to: cursor_usage_report.csv

TOP 5 USERS BY USAGE:
Rank | Username | Usage Score | Sessions | AI Requests
-----|----------|-------------|----------|-------------
1    | john.doe | 445         | 28       | 156
2    | jane.smith| 312        | 22       | 89
3    | dev.team | 298         | 19       | 102
4    | alice.dev| 245         | 15       | 76
5    | bob.code | 198         | 12       | 54
```

## 🛠 Advanced Usage

### Bash Script Options

```bash
# Basic usage
./cursor_usage_report.sh

# Custom output file
./cursor_usage_report.sh /path/to/custom_report.csv

# Run with elevated privileges (if needed)
sudo ./cursor_usage_report.sh
```

### Python Script Options

```bash
# Generate CSV report
python3 cursor_enterprise_usage.py --format csv

# Generate JSON report
python3 cursor_enterprise_usage.py --format json

# Generate both formats
python3 cursor_enterprise_usage.py --format both

# Custom output filename
python3 cursor_enterprise_usage.py --output my_report

# Enable enterprise features (placeholder)
python3 cursor_enterprise_usage.py --enterprise
```

## 🐛 Troubleshooting

### Common Issues

1. **"No users found with Cursor data"**
   - Ensure Cursor is installed in `/Applications/Cursor.app`
   - Check that users have actually used Cursor (created data directories)

2. **Permission Denied Errors**
   - Run with `sudo` if needed: `sudo ./cursor_usage_report.sh`
   - Ensure you have read access to `/Users/*/Library/Application Support/Cursor`

3. **Empty or Minimal Data**
   - Users may have privacy mode enabled (limits logging)
   - Check if Cursor logs exist in user directories
   - Verify users have actually used Cursor features

### Debug Information

Both scripts provide verbose output showing:
- Users being analyzed
- Data sources found
- Any errors encountered

## 📈 Use Cases

### IT Administrators
- Track Cursor adoption across the organization
- Identify power users and potential trainers
- Monitor usage patterns for license optimization

### Team Leads
- Understand team engagement with AI coding tools
- Identify users who might need additional training
- Track productivity tool adoption

### Executives
- ROI analysis for Cursor investment
- Usage statistics for budget planning
- Adoption metrics for reporting

## 🔒 Security Notes

- Scripts only read local system files
- No network connections made
- No data transmitted to external services
- Respects user privacy settings
- Can be audited (open source)

## 🤝 Contributing

Feel free to:
- Report issues or bugs
- Suggest improvements
- Add support for additional platforms
- Enhance the analysis algorithms

## 📄 License

This project is provided as-is for organizational use. Please respect user privacy and follow your organization's data handling policies.

---

**Note**: These tools are designed for organizational use to understand Cursor adoption and usage patterns. Always ensure you have proper authorization before analyzing user data, and respect privacy policies and local regulations.