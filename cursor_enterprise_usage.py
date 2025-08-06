#!/usr/bin/env python3
"""
Cursor Enterprise Usage Report Generator
========================================

This script provides advanced analysis of Cursor usage across an organization.
It can work with local data, enterprise logs, or API data if available.

Requirements:
- Python 3.6+
- pandas (pip install pandas)
- requests (pip install requests) - optional for API features

Usage:
    python3 cursor_enterprise_usage.py [--output report.csv] [--format json|csv] [--enterprise]
"""

import os
import json
import csv
import argparse
import datetime
import subprocess
import sys
from pathlib import Path
from collections import defaultdict
import re

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
    print("Warning: pandas not available. Install with: pip install pandas")

class CursorUsageAnalyzer:
    def __init__(self):
        self.users_data = []
        self.summary_stats = {}
        
    def find_cursor_users(self):
        """Find all users with Cursor installations on macOS"""
        users = []
        users_dir = Path("/Users")
        
        if not users_dir.exists():
            print("Error: /Users directory not found. This script is designed for macOS.")
            return users
            
        for user_path in users_dir.iterdir():
            if not user_path.is_dir():
                continue
                
            username = user_path.name
            if username in ['.localized', 'Shared', '.DS_Store']:
                continue
                
            cursor_dir = user_path / "Library" / "Application Support" / "Cursor"
            if cursor_dir.exists():
                users.append({
                    'username': username,
                    'home_path': str(user_path),
                    'cursor_dir': str(cursor_dir)
                })
                
        return users
    
    def analyze_user_logs(self, cursor_dir):
        """Analyze Cursor logs for a specific user"""
        logs_dir = Path(cursor_dir) / "logs"
        metrics = {
            'total_sessions': 0,
            'ai_requests': 0,
            'tab_completions': 0,
            'chat_messages': 0,
            'errors': 0,
            'first_usage': None,
            'last_usage': None,
            'session_duration_minutes': 0
        }
        
        if not logs_dir.exists():
            return metrics
            
        # Count session directories
        session_dirs = [d for d in logs_dir.iterdir() if d.is_dir()]
        metrics['total_sessions'] = len(session_dirs)
        
        # Extract dates from session directory names
        session_dates = []
        for session_dir in session_dirs:
            if re.match(r'\d{8}T\d{6}', session_dir.name):
                try:
                    date_str = session_dir.name[:8]
                    date_obj = datetime.datetime.strptime(date_str, '%Y%m%d')
                    session_dates.append(date_obj)
                except ValueError:
                    continue
        
        if session_dates:
            metrics['first_usage'] = min(session_dates).strftime('%Y-%m-%d')
            metrics['last_usage'] = max(session_dates).strftime('%Y-%m-%d')
        
        # Analyze log files
        for session_dir in session_dirs:
            if not session_dir.is_dir():
                continue
                
            for log_file in session_dir.rglob("*.log"):
                try:
                    with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        
                        # Count different types of activities
                        metrics['ai_requests'] += len(re.findall(r'(cursor.*ai|gpt|anthropic|openai|completion|suggestion)', content, re.IGNORECASE))
                        metrics['tab_completions'] += len(re.findall(r'(tab.*completion|cursor.*tab)', content, re.IGNORECASE))
                        metrics['chat_messages'] += len(re.findall(r'(chat|message)', content, re.IGNORECASE))
                        metrics['errors'] += len(re.findall(r'\[error\]', content, re.IGNORECASE))
                        
                except (IOError, UnicodeDecodeError):
                    continue
        
        return metrics
    
    def analyze_user_settings(self, cursor_dir):
        """Analyze user settings and preferences"""
        settings = {
            'privacy_mode': 'Unknown',
            'indexing_enabled': 'Unknown',
            'preferred_model': 'Unknown',
            'extensions_count': 0
        }
        
        settings_file = Path(cursor_dir) / "User" / "settings.json"
        if settings_file.exists():
            try:
                with open(settings_file, 'r') as f:
                    user_settings = json.load(f)
                    
                    # Check privacy mode
                    if 'cursor.privacyMode' in user_settings:
                        settings['privacy_mode'] = 'Yes' if user_settings['cursor.privacyMode'] else 'No'
                    
                    # Check indexing
                    if 'cursor.indexing' in user_settings:
                        settings['indexing_enabled'] = 'Yes' if user_settings['cursor.indexing'] else 'No'
                    
                    # Check preferred model
                    if 'cursor.preferredModel' in user_settings:
                        settings['preferred_model'] = user_settings['cursor.preferredModel']
                        
            except (json.JSONDecodeError, IOError):
                pass
        
        # Count extensions
        extensions_dir = Path(cursor_dir) / "extensions"
        if extensions_dir.exists():
            settings['extensions_count'] = len([d for d in extensions_dir.iterdir() if d.is_dir()])
        
        return settings
    
    def get_system_user_info(self, username):
        """Get additional system information about a user"""
        info = {
            'full_name': 'N/A',
            'last_login': 'N/A',
            'account_type': 'Unknown'
        }
        
        try:
            # Get full name using dscl
            result = subprocess.run(['dscl', '.', '-read', f'/Users/{username}', 'RealName'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                if len(lines) > 1:
                    info['full_name'] = lines[1].strip()
        except:
            pass
        
        try:
            # Get last login using last command
            result = subprocess.run(['last', '-1', username], capture_output=True, text=True)
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                if lines and lines[0]:
                    parts = lines[0].split()
                    if len(parts) >= 6:
                        info['last_login'] = ' '.join(parts[3:6])
        except:
            pass
        
        try:
            # Check if user is admin
            result = subprocess.run(['dsmemberutil', 'checkmembership', '-U', username, '-G', 'admin'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                info['account_type'] = 'Admin'
            else:
                info['account_type'] = 'Standard'
        except:
            pass
        
        return info
    
    def calculate_usage_score(self, metrics):
        """Calculate a composite usage score"""
        score = (
            metrics['total_sessions'] * 10 +
            metrics['ai_requests'] * 5 +
            metrics['tab_completions'] * 2 +
            metrics['chat_messages'] * 3 +
            max(0, 50 - metrics['errors'])  # Penalty for errors
        )
        return max(0, score)
    
    def analyze_all_users(self):
        """Analyze all Cursor users on the system"""
        print("🔍 Scanning for Cursor users...")
        users = self.find_cursor_users()
        
        if not users:
            print("❌ No Cursor users found on this system")
            return
        
        print(f"✅ Found {len(users)} users with Cursor installations")
        
        for user in users:
            print(f"📊 Analyzing user: {user['username']}")
            
            # Analyze logs and usage
            log_metrics = self.analyze_user_logs(user['cursor_dir'])
            settings = self.analyze_user_settings(user['cursor_dir'])
            system_info = self.get_system_user_info(user['username'])
            
            # Calculate usage score
            usage_score = self.calculate_usage_score(log_metrics)
            
            # Combine all data
            user_data = {
                'username': user['username'],
                'full_name': system_info['full_name'],
                'account_type': system_info['account_type'],
                'total_sessions': log_metrics['total_sessions'],
                'ai_requests': log_metrics['ai_requests'],
                'tab_completions': log_metrics['tab_completions'],
                'chat_messages': log_metrics['chat_messages'],
                'errors': log_metrics['errors'],
                'first_usage': log_metrics['first_usage'] or 'N/A',
                'last_usage': log_metrics['last_usage'] or 'N/A',
                'privacy_mode': settings['privacy_mode'],
                'indexing_enabled': settings['indexing_enabled'],
                'preferred_model': settings['preferred_model'],
                'extensions_count': settings['extensions_count'],
                'last_system_login': system_info['last_login'],
                'usage_score': usage_score
            }
            
            self.users_data.append(user_data)
        
        # Sort by usage score (highest first)
        self.users_data.sort(key=lambda x: x['usage_score'], reverse=True)
        
        # Calculate summary statistics
        self.calculate_summary_stats()
    
    def calculate_summary_stats(self):
        """Calculate summary statistics"""
        if not self.users_data:
            return
        
        total_users = len(self.users_data)
        active_users = len([u for u in self.users_data if u['usage_score'] > 0])
        
        self.summary_stats = {
            'total_users': total_users,
            'active_users': active_users,
            'inactive_users': total_users - active_users,
            'avg_usage_score': sum(u['usage_score'] for u in self.users_data) / total_users if total_users > 0 else 0,
            'total_sessions': sum(u['total_sessions'] for u in self.users_data),
            'total_ai_requests': sum(u['ai_requests'] for u in self.users_data),
            'privacy_mode_users': len([u for u in self.users_data if u['privacy_mode'] == 'Yes']),
            'report_generated': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def export_csv(self, filename):
        """Export data to CSV format"""
        if not self.users_data:
            print("❌ No data to export")
            return
        
        fieldnames = [
            'username', 'full_name', 'account_type', 'total_sessions', 
            'ai_requests', 'tab_completions', 'chat_messages', 'errors',
            'first_usage', 'last_usage', 'privacy_mode', 'indexing_enabled',
            'preferred_model', 'extensions_count', 'last_system_login', 'usage_score'
        ]
        
        with open(filename, 'w', newline='') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(self.users_data)
        
        print(f"✅ CSV report exported to: {filename}")
    
    def export_json(self, filename):
        """Export data to JSON format"""
        if not self.users_data:
            print("❌ No data to export")
            return
        
        report_data = {
            'summary': self.summary_stats,
            'users': self.users_data
        }
        
        with open(filename, 'w') as jsonfile:
            json.dump(report_data, jsonfile, indent=2)
        
        print(f"✅ JSON report exported to: {filename}")
    
    def print_summary(self):
        """Print a summary of the analysis"""
        if not self.summary_stats:
            return
        
        print("\n" + "="*50)
        print("📈 CURSOR USAGE REPORT SUMMARY")
        print("="*50)
        print(f"Report Generated: {self.summary_stats['report_generated']}")
        print(f"Total Users: {self.summary_stats['total_users']}")
        print(f"Active Users: {self.summary_stats['active_users']}")
        print(f"Inactive Users: {self.summary_stats['inactive_users']}")
        print(f"Privacy Mode Users: {self.summary_stats['privacy_mode_users']}")
        print(f"Average Usage Score: {self.summary_stats['avg_usage_score']:.2f}")
        print(f"Total Sessions: {self.summary_stats['total_sessions']}")
        print(f"Total AI Requests: {self.summary_stats['total_ai_requests']}")
        
        print(f"\n🏆 TOP 5 USERS BY USAGE:")
        print("-" * 60)
        print(f"{'Rank':<4} {'Username':<12} {'Score':<8} {'Sessions':<8} {'AI Req':<8}")
        print("-" * 60)
        
        for i, user in enumerate(self.users_data[:5]):
            print(f"{i+1:<4} {user['username']:<12} {user['usage_score']:<8} {user['total_sessions']:<8} {user['ai_requests']:<8}")
        
        print()

def main():
    parser = argparse.ArgumentParser(description='Generate Cursor usage reports')
    parser.add_argument('--output', '-o', default='cursor_usage_report', 
                       help='Output file name (without extension)')
    parser.add_argument('--format', '-f', choices=['csv', 'json', 'both'], 
                       default='csv', help='Output format')
    parser.add_argument('--enterprise', '-e', action='store_true',
                       help='Enable enterprise features (requires additional setup)')
    
    args = parser.parse_args()
    
    print("🚀 Cursor Enterprise Usage Analyzer")
    print("=" * 40)
    
    analyzer = CursorUsageAnalyzer()
    analyzer.analyze_all_users()
    
    if not analyzer.users_data:
        print("❌ No usage data collected. Exiting.")
        sys.exit(1)
    
    # Export data
    if args.format in ['csv', 'both']:
        analyzer.export_csv(f"{args.output}.csv")
    
    if args.format in ['json', 'both']:
        analyzer.export_json(f"{args.output}.json")
    
    # Print summary
    analyzer.print_summary()
    
    if args.enterprise:
        print("\n💼 Enterprise features would be available here")
        print("   - Integration with Active Directory")
        print("   - Team-based analytics")
        print("   - Usage trend analysis")
        print("   - Cost optimization recommendations")

if __name__ == "__main__":
    main()