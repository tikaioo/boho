#!/usr/bin/env python3
"""
Cursor Usage Report Generator

This script fetches usage data from Cursor's Admin API and generates a CSV report
showing team members ordered by their usage (highest to lowest).

Requirements:
- Team admin access to Cursor
- API key from cursor.com/dashboard -> Settings -> Cursor Admin API Keys
- Python 3.6+
- requests library (pip install requests)

Usage:
    python cursor_usage_report.py --api-key YOUR_API_KEY --days 30
    
    Or set CURSOR_API_KEY environment variable:
    export CURSOR_API_KEY=your_api_key_here
    python cursor_usage_report.py --days 30
"""

import argparse
import csv
import json
import os
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import urllib.request
import urllib.parse
import urllib.error
import base64
from collections import defaultdict


class CursorUsageReporter:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.cursor.com"
        self.headers = {
            "Content-Type": "application/json"
        }
        
    def _make_request(self, method: str, endpoint: str, data: Optional[Dict] = None) -> Dict:
        """Make authenticated request to Cursor API"""
        url = f"{self.base_url}{endpoint}"
        
        # Create basic auth header
        auth_string = f"{self.api_key}:"
        auth_bytes = auth_string.encode('ascii')
        auth_b64 = base64.b64encode(auth_bytes).decode('ascii')
        
        headers = {
            "Authorization": f"Basic {auth_b64}",
            "Content-Type": "application/json"
        }
        
        try:
            if method.upper() == "GET":
                req = urllib.request.Request(url, headers=headers)
            elif method.upper() == "POST":
                json_data = json.dumps(data or {}).encode('utf-8')
                req = urllib.request.Request(url, data=json_data, headers=headers)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            with urllib.request.urlopen(req) as response:
                response_data = response.read().decode('utf-8')
                return json.loads(response_data)
                
        except urllib.error.HTTPError as e:
            if e.code == 401:
                print("❌ Authentication failed. Please check your API key.")
                print("   Get your API key from: https://cursor.com/dashboard -> Settings -> Cursor Admin API Keys")
            elif e.code == 403:
                print("❌ Access denied. Make sure you have team admin privileges.")
            else:
                print(f"❌ HTTP Error {e.code}: {e.reason}")
            sys.exit(1)
        except urllib.error.URLError as e:
            print(f"❌ Request failed: {e.reason}")
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"❌ Invalid JSON response: {e}")
            sys.exit(1)
    
    def get_team_members(self) -> List[Dict]:
        """Fetch all team members"""
        print("📥 Fetching team members...")
        response = self._make_request("GET", "/teams/members")
        return response.get("teamMembers", [])
    
    def get_daily_usage_data(self, days: int = 30) -> List[Dict]:
        """Fetch daily usage data for the specified number of days"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Convert to epoch milliseconds
        start_epoch = int(start_date.timestamp() * 1000)
        end_epoch = int(end_date.timestamp() * 1000)
        
        print(f"📥 Fetching usage data from {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}...")
        
        data = {
            "startDate": start_epoch,
            "endDate": end_epoch
        }
        
        response = self._make_request("POST", "/teams/daily-usage-data", data)
        return response.get("data", [])
    
    def get_spending_data(self) -> List[Dict]:
        """Fetch current month spending data"""
        print("📥 Fetching spending data...")
        response = self._make_request("POST", "/teams/spend", {})
        return response.get("teamMemberSpend", [])
    
    def aggregate_usage_data(self, usage_data: List[Dict], members: List[Dict]) -> List[Dict]:
        """Aggregate usage data by user email"""
        print("🔄 Processing and aggregating usage data...")
        
        # Create a mapping of email to member info
        member_info = {member["email"]: member for member in members}
        
        # Aggregate data by email
        user_aggregates = defaultdict(lambda: {
            "email": "",
            "name": "",
            "role": "",
            "total_lines_added": 0,
            "total_lines_deleted": 0,
            "accepted_lines_added": 0,
            "accepted_lines_deleted": 0,
            "total_applies": 0,
            "total_accepts": 0,
            "total_rejects": 0,
            "tabs_shown": 0,
            "tabs_accepted": 0,
            "composer_requests": 0,
            "chat_requests": 0,
            "agent_requests": 0,
            "cmdK_usages": 0,
            "subscription_requests": 0,
            "api_key_requests": 0,
            "usage_based_requests": 0,
            "bugbot_usages": 0,
            "active_days": 0,
            "total_ai_requests": 0,
            "ai_acceptance_rate": 0.0,
            "most_used_model": "",
            "client_version": ""
        })
        
        for record in usage_data:
            email = record.get("email", "")
            if not email:
                continue
                
            user_data = user_aggregates[email]
            
            # Set user info from members list
            if email in member_info:
                user_data["email"] = email
                user_data["name"] = member_info[email]["name"]
                user_data["role"] = member_info[email]["role"]
            
            # Aggregate metrics
            if record.get("isActive", False):
                user_data["active_days"] += 1
            
            user_data["total_lines_added"] += record.get("totalLinesAdded", 0)
            user_data["total_lines_deleted"] += record.get("totalLinesDeleted", 0)
            user_data["accepted_lines_added"] += record.get("acceptedLinesAdded", 0)
            user_data["accepted_lines_deleted"] += record.get("acceptedLinesDeleted", 0)
            user_data["total_applies"] += record.get("totalApplies", 0)
            user_data["total_accepts"] += record.get("totalAccepts", 0)
            user_data["total_rejects"] += record.get("totalRejects", 0)
            user_data["tabs_shown"] += record.get("totalTabsShown", 0)
            user_data["tabs_accepted"] += record.get("totalTabsAccepted", 0)
            user_data["composer_requests"] += record.get("composerRequests", 0)
            user_data["chat_requests"] += record.get("chatRequests", 0)
            user_data["agent_requests"] += record.get("agentRequests", 0)
            user_data["cmdK_usages"] += record.get("cmdkUsages", 0)
            user_data["subscription_requests"] += record.get("subscriptionIncludedReqs", 0)
            user_data["api_key_requests"] += record.get("apiKeyReqs", 0)
            user_data["usage_based_requests"] += record.get("usageBasedReqs", 0)
            user_data["bugbot_usages"] += record.get("bugbotUsages", 0)
            
            # Store most recent model and version info
            if record.get("mostUsedModel"):
                user_data["most_used_model"] = record.get("mostUsedModel", "")
            if record.get("clientVersion"):
                user_data["client_version"] = record.get("clientVersion", "")
        
        # Calculate derived metrics
        for user_data in user_aggregates.values():
            # Total AI requests
            user_data["total_ai_requests"] = (
                user_data["composer_requests"] + 
                user_data["chat_requests"] + 
                user_data["agent_requests"]
            )
            
            # AI acceptance rate
            total_suggestions = user_data["total_accepts"] + user_data["total_rejects"]
            if total_suggestions > 0:
                user_data["ai_acceptance_rate"] = (user_data["total_accepts"] / total_suggestions) * 100
        
        return list(user_aggregates.values())
    
    def add_spending_data(self, user_data: List[Dict], spending_data: List[Dict]) -> List[Dict]:
        """Add spending information to user data"""
        print("💰 Adding spending data...")
        
        # Create spending lookup by email
        spending_lookup = {spend["email"]: spend for spend in spending_data}
        
        for user in user_data:
            email = user["email"]
            if email in spending_lookup:
                spend_info = spending_lookup[email]
                user["spend_cents"] = spend_info.get("spendCents", 0)
                user["spend_dollars"] = user["spend_cents"] / 100
                user["fast_premium_requests"] = spend_info.get("fastPremiumRequests", 0)
            else:
                user["spend_cents"] = 0
                user["spend_dollars"] = 0.0
                user["fast_premium_requests"] = 0
        
        return user_data
    
    def calculate_usage_score(self, user_data: List[Dict]) -> List[Dict]:
        """Calculate a comprehensive usage score for ranking users"""
        print("📊 Calculating usage scores...")
        
        for user in user_data:
            # Usage score based on multiple factors (weighted)
            score = 0
            
            # AI interaction score (40% weight)
            ai_score = (
                user["total_ai_requests"] * 2 +  # Chat, composer, agent requests
                user["tabs_accepted"] * 1 +      # Tab completions
                user["total_applies"] * 3        # Applied suggestions (higher weight)
            )
            score += ai_score * 0.4
            
            # Code generation score (35% weight)
            code_score = (
                user["accepted_lines_added"] * 0.1 +     # AI-generated code
                user["total_lines_added"] * 0.05         # All code
            )
            score += code_score * 0.35
            
            # Activity score (25% weight)
            activity_score = (
                user["active_days"] * 10 +               # Active days
                user["cmdK_usages"] * 2                  # Command palette usage
            )
            score += activity_score * 0.25
            
            user["usage_score"] = round(score, 2)
        
        return user_data
    
    def generate_csv_report(self, user_data: List[Dict], output_file: str, days: int):
        """Generate CSV report ordered by usage score"""
        print(f"📝 Generating CSV report: {output_file}")
        
        # Sort by usage score (highest first)
        sorted_users = sorted(user_data, key=lambda x: x["usage_score"], reverse=True)
        
        # Define CSV headers
        headers = [
            "Rank",
            "Name",
            "Email", 
            "Role",
            "Usage Score",
            "Active Days",
            "Total AI Requests",
            "Composer Requests",
            "Chat Requests", 
            "Agent Requests",
            "Cmd+K Usages",
            "Tabs Shown",
            "Tabs Accepted",
            "Total Applies",
            "Total Accepts", 
            "Total Rejects",
            "AI Acceptance Rate (%)",
            "Lines Added (Total)",
            "Lines Added (AI-Accepted)",
            "Lines Deleted (Total)", 
            "Lines Deleted (AI-Accepted)",
            "Subscription Requests",
            "API Key Requests",
            "Usage-Based Requests",
            "Fast Premium Requests",
            "Spend (Dollars)",
            "Bugbot Usages",
            "Most Used Model",
            "Client Version"
        ]
        
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(headers)
            
            for rank, user in enumerate(sorted_users, 1):
                row = [
                    rank,
                    user["name"],
                    user["email"],
                    user["role"],
                    user["usage_score"],
                    user["active_days"],
                    user["total_ai_requests"],
                    user["composer_requests"],
                    user["chat_requests"],
                    user["agent_requests"],
                    user["cmdK_usages"],
                    user["tabs_shown"],
                    user["tabs_accepted"],
                    user["total_applies"],
                    user["total_accepts"],
                    user["total_rejects"],
                    f"{user['ai_acceptance_rate']:.1f}",
                    user["total_lines_added"],
                    user["accepted_lines_added"],
                    user["total_lines_deleted"],
                    user["accepted_lines_deleted"],
                    user["subscription_requests"],
                    user["api_key_requests"],
                    user["usage_based_requests"],
                    user["fast_premium_requests"],
                    f"{user['spend_dollars']:.2f}",
                    user["bugbot_usages"],
                    user["most_used_model"],
                    user["client_version"]
                ]
                writer.writerow(row)
        
        print(f"✅ Report generated successfully!")
        print(f"📊 Report covers {days} days of usage data")
        print(f"👥 Total users: {len(sorted_users)}")
        print(f"📈 Top user: {sorted_users[0]['name']} ({sorted_users[0]['email']}) with score {sorted_users[0]['usage_score']}")
    
    def print_summary(self, user_data: List[Dict]):
        """Print a summary of the usage data"""
        sorted_users = sorted(user_data, key=lambda x: x["usage_score"], reverse=True)
        
        print("\n" + "="*80)
        print("📊 CURSOR USAGE SUMMARY")
        print("="*80)
        
        total_requests = sum(user["total_ai_requests"] for user in user_data)
        total_applies = sum(user["total_applies"] for user in user_data)
        total_spend = sum(user["spend_dollars"] for user in user_data)
        
        print(f"👥 Total Users: {len(user_data)}")
        print(f"🤖 Total AI Requests: {total_requests:,}")
        print(f"✅ Total Applies: {total_applies:,}")
        print(f"💰 Total Spend: ${total_spend:.2f}")
        
        print(f"\n🏆 TOP 5 USERS BY USAGE:")
        print("-" * 80)
        print(f"{'Rank':<4} {'Name':<20} {'Email':<30} {'Score':<10} {'AI Req':<8}")
        print("-" * 80)
        
        for i, user in enumerate(sorted_users[:5], 1):
            print(f"{i:<4} {user['name'][:19]:<20} {user['email'][:29]:<30} {user['usage_score']:<10} {user['total_ai_requests']:<8}")


def main():
    parser = argparse.ArgumentParser(
        description="Generate Cursor usage report for your company team",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cursor_usage_report.py --api-key key_abc123... --days 30
  python cursor_usage_report.py --days 7 --output usage_weekly.csv
  
Set API key via environment variable:
  export CURSOR_API_KEY=key_abc123...
  python cursor_usage_report.py --days 30
        """
    )
    
    parser.add_argument(
        "--api-key", 
        type=str, 
        help="Cursor Admin API key (or set CURSOR_API_KEY env var)"
    )
    parser.add_argument(
        "--days", 
        type=int, 
        default=30,
        help="Number of days to analyze (default: 30, max: 90)"
    )
    parser.add_argument(
        "--output", 
        type=str, 
        default=f"cursor_usage_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        help="Output CSV file name"
    )
    parser.add_argument(
        "--summary-only",
        action="store_true",
        help="Only print summary, don't generate CSV file"
    )
    
    args = parser.parse_args()
    
    # Get API key from argument or environment
    api_key = args.api_key or os.getenv("CURSOR_API_KEY")
    
    if not api_key:
        print("❌ Error: API key required!")
        print("   Option 1: Use --api-key argument")
        print("   Option 2: Set CURSOR_API_KEY environment variable")
        print("   Get your API key from: https://cursor.com/dashboard -> Settings -> Cursor Admin API Keys")
        sys.exit(1)
    
    if not api_key.startswith("key_"):
        print("❌ Error: Invalid API key format. Should start with 'key_'")
        sys.exit(1)
    
    if args.days > 90:
        print("❌ Error: Maximum 90 days allowed by Cursor API")
        sys.exit(1)
    
    print("🚀 Starting Cursor Usage Report Generation")
    print(f"📅 Analyzing {args.days} days of data")
    print("-" * 60)
    
    try:
        reporter = CursorUsageReporter(api_key)
        
        # Fetch all data
        members = reporter.get_team_members()
        usage_data = reporter.get_daily_usage_data(args.days)
        spending_data = reporter.get_spending_data()
        
        if not members:
            print("❌ No team members found. Make sure you have admin access.")
            sys.exit(1)
        
        if not usage_data:
            print("⚠️  No usage data found for the specified period.")
            print("   This might be normal if your team hasn't used Cursor much recently.")
        
        # Process data
        aggregated_data = reporter.aggregate_usage_data(usage_data, members)
        final_data = reporter.add_spending_data(aggregated_data, spending_data)
        final_data = reporter.calculate_usage_score(final_data)
        
        # Generate outputs
        reporter.print_summary(final_data)
        
        if not args.summary_only:
            reporter.generate_csv_report(final_data, args.output, args.days)
        
    except KeyboardInterrupt:
        print("\n❌ Operation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()