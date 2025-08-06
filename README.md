# Cursor Usage Report Generator

Generate comprehensive usage reports for your company's Cursor AI IDE usage, showing which team members are using Cursor most effectively, ordered from highest to lowest usage.

## Features

- 📊 **Comprehensive Usage Metrics**: Tracks AI requests, code generation, tab completions, and more
- 🏆 **Smart Ranking System**: Uses a weighted scoring algorithm to rank users by actual usage
- 💰 **Spending Analysis**: Includes cost breakdown per user
- 📈 **Detailed CSV Reports**: Export to CSV for further analysis in Excel/Google Sheets
- 🔒 **Secure API Access**: Uses official Cursor Admin API with proper authentication

## Prerequisites

1. **Team Admin Access**: You must be a team admin in Cursor
2. **API Key**: Generate from [cursor.com/dashboard](https://cursor.com/dashboard) → Settings → Cursor Admin API Keys
3. **Python 3.6+**: Required to run the script (uses only standard library)
4. **Mac Terminal**: This guide is optimized for Mac users

## Quick Setup

### 1. Download the Files

Save these files to a folder on your Mac:
- `cursor_usage_report.py` (main script)
- `README.md` (this documentation)

### 2. No Dependencies Required

The script uses only Python's standard library, so no additional packages need to be installed!

### 3. Get Your API Key

1. Go to [cursor.com/dashboard](https://cursor.com/dashboard)
2. Click **Settings** tab
3. Scroll to **Cursor Admin API Keys**
4. Click **Create New API Key**
5. Give it a name (e.g., "Usage Report")
6. Copy the key (starts with `key_...`)

### 4. Run the Report

```bash
# Option 1: Pass API key directly
python3 cursor_usage_report.py --api-key key_your_api_key_here --days 30

# Option 2: Set environment variable (more secure)
export CURSOR_API_KEY=key_your_api_key_here
python3 cursor_usage_report.py --days 30
```

## Usage Examples

### Basic Usage (30 days)
```bash
python3 cursor_usage_report.py --api-key key_abc123... --days 30
```

### Weekly Report
```bash
python3 cursor_usage_report.py --api-key key_abc123... --days 7 --output weekly_report.csv
```

### Just View Summary (No CSV)
```bash
python3 cursor_usage_report.py --api-key key_abc123... --days 30 --summary-only
```

### Using Environment Variable
```bash
export CURSOR_API_KEY=key_abc123...
python3 cursor_usage_report.py --days 30
```

## Report Contents

The CSV report includes these columns for each user:

### User Information
- **Rank**: Position based on usage score
- **Name**: Team member name
- **Email**: Team member email
- **Role**: Team role (owner/admin/member)

### Usage Metrics
- **Usage Score**: Weighted score combining all usage factors
- **Active Days**: Days the user was active in Cursor
- **Total AI Requests**: Combined chat, composer, and agent requests

### AI Interaction Details
- **Composer Requests**: Cmd+K inline edits
- **Chat Requests**: AI chat conversations
- **Agent Requests**: AI agent interactions
- **Cmd+K Usages**: Command palette usage

### Code Generation
- **Tabs Shown/Accepted**: AI code suggestions
- **Total Applies/Accepts/Rejects**: AI suggestion interactions
- **AI Acceptance Rate**: Percentage of AI suggestions accepted
- **Lines Added/Deleted**: Code changes (total and AI-generated)

### Financial Data
- **Spend (Dollars)**: Current month spending per user
- **Fast Premium Requests**: Premium model usage
- **Usage-Based Requests**: Pay-per-use requests

### Additional Info
- **Most Used Model**: Primary AI model (GPT-4, Claude, etc.)
- **Client Version**: Cursor version being used
- **Bugbot Usages**: Bug detection feature usage

## Understanding the Usage Score

The script calculates a weighted usage score based on:

- **AI Interactions (40%)**: Chat, composer, and agent requests
- **Code Generation (35%)**: Lines of AI-generated code
- **Activity (25%)**: Active days and general usage

Higher scores indicate more effective Cursor usage.

## Command Line Options

```bash
python3 cursor_usage_report.py [OPTIONS]

Options:
  --api-key TEXT     Cursor Admin API key (or set CURSOR_API_KEY env var)
  --days INTEGER     Number of days to analyze (default: 30, max: 90)
  --output TEXT      Output CSV file name (auto-generated if not specified)
  --summary-only     Only print summary, don't generate CSV file
  --help            Show help message
```

## Troubleshooting

### "Authentication failed"
- Check your API key is correct and starts with `key_`
- Ensure you have team admin privileges
- Verify the API key hasn't expired

### "Access denied"
- You need team admin or owner role in Cursor
- Contact your team owner to grant admin access

### "No usage data found"
- Normal if team hasn't used Cursor much recently
- Try a longer time period (e.g., 60 or 90 days)
- Check that team members are actually using Cursor

### "Maximum 90 days allowed"
- Cursor API limits data to 90 days maximum
- Run multiple reports for longer periods

## Security Notes

- **API Key Security**: Never commit API keys to version control
- **Environment Variables**: Use `export CURSOR_API_KEY=...` for better security
- **Team Data**: This script only accesses data you already have admin access to
- **Privacy**: All data stays on your local machine

## Sample Output

```
🚀 Starting Cursor Usage Report Generation
📅 Analyzing 30 days of data
------------------------------------------------------------
📥 Fetching team members...
📥 Fetching usage data from 2024-12-01 to 2024-12-31...
📥 Fetching spending data...
🔄 Processing and aggregating usage data...
💰 Adding spending data...
📊 Calculating usage scores...

================================================================================
📊 CURSOR USAGE SUMMARY
================================================================================
👥 Total Users: 15
🤖 Total AI Requests: 2,847
✅ Total Applies: 892
💰 Total Spend: $234.56

🏆 TOP 5 USERS BY USAGE:
--------------------------------------------------------------------------------
Rank Name                 Email                          Score      AI Req
--------------------------------------------------------------------------------
1    John Smith           john@company.com               1247.5     456   
2    Sarah Johnson        sarah@company.com              892.3      312   
3    Mike Chen            mike@company.com               634.1      198   
4    Emily Davis          emily@company.com              445.7      134   
5    Alex Rodriguez       alex@company.com               298.2      89    

📝 Generating CSV report: cursor_usage_report_20241231_143022.csv
✅ Report generated successfully!
📊 Report covers 30 days of usage data
👥 Total users: 15
📈 Top user: John Smith (john@company.com) with score 1247.5
```

## Next Steps

1. **Open the CSV**: Import into Excel or Google Sheets for analysis
2. **Share with Leadership**: Use data to demonstrate Cursor ROI
3. **Identify Training Needs**: Help low-usage team members get more value
4. **Track Progress**: Run monthly reports to track adoption
5. **Cost Management**: Use spending data for budget planning

## Support

If you encounter issues:

1. Check the troubleshooting section above
2. Verify your API key and permissions
3. Ensure Python and requests library are installed
4. Check Cursor's API documentation for any changes

---

**Note**: This tool uses Cursor's official Admin API and respects all security and privacy controls already in place for your team.