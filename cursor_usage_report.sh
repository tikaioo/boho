#!/bin/bash

# Cursor Usage Report Generator for macOS
# This script collects Cursor usage data from local logs and generates a CSV report
# Usage: ./cursor_usage_report.sh [output_file.csv]

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Default output file
OUTPUT_FILE="${1:-cursor_usage_report.csv}"
TEMP_DIR="/tmp/cursor_usage_$$"
mkdir -p "$TEMP_DIR"

echo -e "${GREEN}Cursor Usage Report Generator${NC}"
echo "==============================="

# Function to log messages
log() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if Cursor is installed
check_cursor_installation() {
    if [ ! -d "/Applications/Cursor.app" ]; then
        error "Cursor.app not found in /Applications/"
        error "Please ensure Cursor is installed before running this script."
        exit 1
    fi
    log "Cursor installation found"
}

# Function to get system users with Cursor data
get_cursor_users() {
    local users=()
    for user_home in /Users/*; do
        if [ -d "$user_home" ] && [ -d "$user_home/Library/Application Support/Cursor" ]; then
            username=$(basename "$user_home")
            if [ "$username" != "Shared" ] && [ "$username" != ".localized" ]; then
                users+=("$username")
            fi
        fi
    done
    echo "${users[@]}"
}

# Function to analyze user's Cursor usage
analyze_user_usage() {
    local username="$1"
    local user_home="/Users/$username"
    local cursor_dir="$user_home/Library/Application Support/Cursor"
    local logs_dir="$cursor_dir/logs"
    
    # Initialize metrics
    local total_sessions=0
    local total_ai_requests=0
    local total_tab_completions=0
    local total_chat_messages=0
    local first_usage="N/A"
    local last_usage="N/A"
    local total_files_indexed=0
    local privacy_mode_enabled="Unknown"
    
    # Check if user has Cursor data
    if [ ! -d "$cursor_dir" ]; then
        echo "0,0,0,0,N/A,N/A,0,Unknown"
        return
    fi
    
    # Analyze logs if they exist
    if [ -d "$logs_dir" ]; then
        # Count session directories (each represents a Cursor session)
        if [ "$(ls -1 "$logs_dir" 2>/dev/null | wc -l)" -gt 0 ]; then
            total_sessions=$(ls -1 "$logs_dir" 2>/dev/null | wc -l)
        fi
        
        # Get first and last usage dates from log directories
        local oldest_log=$(ls -1t "$logs_dir" 2>/dev/null | tail -1)
        local newest_log=$(ls -1t "$logs_dir" 2>/dev/null | head -1)
        
        if [ -n "$oldest_log" ]; then
            # Extract date from log directory name (format: YYYYMMDDTHHMMSS)
            if [[ $oldest_log =~ ^[0-9]{8}T[0-9]{6}$ ]]; then
                local date_part=${oldest_log:0:8}
                first_usage="${date_part:0:4}-${date_part:4:2}-${date_part:6:2}"
            fi
        fi
        
        if [ -n "$newest_log" ]; then
            if [[ $newest_log =~ ^[0-9]{8}T[0-9]{6}$ ]]; then
                local date_part=${newest_log:0:8}
                last_usage="${date_part:0:4}-${date_part:4:2}-${date_part:6:2}"
            fi
        fi
        
        # Analyze log files for usage patterns
        find "$logs_dir" -name "*.log" -type f 2>/dev/null | while read -r logfile; do
            if [ -r "$logfile" ]; then
                # Count AI-related requests
                local ai_count=$(grep -c -i "cursor.*ai\|gpt\|anthropic\|openai\|completion\|suggestion" "$logfile" 2>/dev/null || echo 0)
                total_ai_requests=$((total_ai_requests + ai_count))
                
                # Count tab completions
                local tab_count=$(grep -c -i "tab.*completion\|cursor.*tab" "$logfile" 2>/dev/null || echo 0)
                total_tab_completions=$((total_tab_completions + tab_count))
                
                # Count chat messages
                local chat_count=$(grep -c -i "chat\|message" "$logfile" 2>/dev/null || echo 0)
                total_chat_messages=$((total_chat_messages + chat_count))
            fi
        done
    fi
    
    # Check for settings to determine privacy mode
    local settings_file="$cursor_dir/User/settings.json"
    if [ -f "$settings_file" ] && [ -r "$settings_file" ]; then
        if grep -q '"cursor.privacyMode".*true' "$settings_file" 2>/dev/null; then
            privacy_mode_enabled="Yes"
        elif grep -q '"cursor.privacyMode".*false' "$settings_file" 2>/dev/null; then
            privacy_mode_enabled="No"
        fi
    fi
    
    # Check for indexed codebases
    local workspaces_dir="$cursor_dir/User/workspaceStorage"
    if [ -d "$workspaces_dir" ]; then
        total_files_indexed=$(find "$workspaces_dir" -type f 2>/dev/null | wc -l)
    fi
    
    # Calculate usage score (weighted combination of different metrics)
    local usage_score=$((total_sessions * 10 + total_ai_requests * 5 + total_tab_completions * 2 + total_chat_messages * 3))
    
    echo "$total_sessions,$total_ai_requests,$total_tab_completions,$total_chat_messages,$first_usage,$last_usage,$total_files_indexed,$privacy_mode_enabled,$usage_score"
}

# Function to get additional user info
get_user_info() {
    local username="$1"
    local full_name="N/A"
    local last_login="N/A"
    
    # Get full name from system
    full_name=$(dscl . -read "/Users/$username" RealName 2>/dev/null | grep -v "RealName:" | sed 's/^ //' | tr -d '\n' || echo "N/A")
    if [ -z "$full_name" ] || [ "$full_name" = " " ]; then
        full_name="N/A"
    fi
    
    # Get last login time
    last_login=$(last -1 "$username" 2>/dev/null | head -1 | awk '{print $4, $5, $6}' || echo "N/A")
    if [ -z "$last_login" ] || [ "$last_login" = "  " ]; then
        last_login="N/A"
    fi
    
    echo "$full_name,$last_login"
}

# Main execution
main() {
    log "Starting Cursor usage analysis..."
    
    # Check prerequisites
    check_cursor_installation
    
    # Get list of users with Cursor data
    log "Scanning for users with Cursor data..."
    cursor_users=($(get_cursor_users))
    
    if [ ${#cursor_users[@]} -eq 0 ]; then
        error "No users found with Cursor data"
        exit 1
    fi
    
    log "Found ${#cursor_users[@]} users with Cursor data"
    
    # Create CSV header
    echo "Username,Full Name,Total Sessions,AI Requests,Tab Completions,Chat Messages,First Usage,Last Usage,Files Indexed,Privacy Mode,Last System Login,Usage Score" > "$OUTPUT_FILE"
    
    # Collect data for each user
    log "Analyzing usage data for each user..."
    
    declare -A user_data
    
    for username in "${cursor_users[@]}"; do
        log "Analyzing user: $username"
        
        # Get usage metrics
        usage_data=$(analyze_user_usage "$username")
        
        # Get additional user info
        user_info=$(get_user_info "$username")
        
        # Parse usage data
        IFS=',' read -r sessions ai_requests tab_completions chat_messages first_usage last_usage files_indexed privacy_mode usage_score <<< "$usage_data"
        
        # Parse user info
        IFS=',' read -r full_name last_login <<< "$user_info"
        
        # Store data with usage score for sorting
        user_data["$username"]="$username,$full_name,$sessions,$ai_requests,$tab_completions,$chat_messages,$first_usage,$last_usage,$files_indexed,$privacy_mode,$last_login,$usage_score"
    done
    
    # Sort users by usage score (descending)
    log "Sorting users by usage score..."
    
    for username in "${!user_data[@]}"; do
        echo "${user_data[$username]}"
    done | sort -t',' -k12 -nr >> "$OUTPUT_FILE"
    
    # Generate summary
    log "Generating summary report..."
    
    total_users=${#cursor_users[@]}
    active_users=$(awk -F',' 'NR>1 && $12>0 {count++} END {print count+0}' "$OUTPUT_FILE")
    avg_usage_score=$(awk -F',' 'NR>1 {sum+=$12; count++} END {if(count>0) print sum/count; else print 0}' "$OUTPUT_FILE")
    
    echo ""
    echo "==============================="
    echo -e "${GREEN}CURSOR USAGE REPORT SUMMARY${NC}"
    echo "==============================="
    echo "Report generated: $(date)"
    echo "Total users analyzed: $total_users"
    echo "Active users (with usage): $active_users"
    echo "Average usage score: $(printf "%.2f" "$avg_usage_score")"
    echo "Report saved to: $OUTPUT_FILE"
    echo ""
    
    # Show top 5 users
    echo -e "${GREEN}TOP 5 USERS BY USAGE:${NC}"
    echo "Rank | Username | Usage Score | Sessions | AI Requests"
    echo "-----|----------|-------------|----------|-------------"
    awk -F',' 'NR>1 {print NR-1 "|" $1 "|" $12 "|" $3 "|" $4}' "$OUTPUT_FILE" | head -5 | while IFS='|' read -r rank username score sessions ai_requests; do
        printf "%-4s | %-8s | %-11s | %-8s | %s\n" "$rank" "$username" "$score" "$sessions" "$ai_requests"
    done
    
    echo ""
    log "Analysis complete! CSV report saved to: $OUTPUT_FILE"
    
    # Cleanup
    rm -rf "$TEMP_DIR"
}

# Cleanup on exit
trap 'rm -rf "$TEMP_DIR" 2>/dev/null' EXIT

# Check if running as root
if [ "$EUID" -eq 0 ]; then
    warn "Running as root. This may limit access to user directories."
    warn "Consider running as a regular user with sudo for specific operations."
fi

# Run main function
main "$@"