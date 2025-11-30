# -*- coding: utf-8 -*-
import sys
import os
import json
import requests
from datetime import datetime
from jinja2 import Template

# Force UTF-8 encoding for Windows compatibility
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
    # Set console to UTF-8 mode
    os.system('chcp 65001 > nul 2>&1')


def fetch_workflow_runs(repo_owner, repo_name, workflow_file, token=None):
    """Fetch workflow run history from GitHub Actions API"""
    
    url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/actions/workflows/{workflow_file}/runs"
    
    headers = {
        'Accept': 'application/vnd.github.v3+json',
        'User-Agent': 'GitHub-Actions-Reporter'
    }
    
    if token:
        headers['Authorization'] = f'Bearer {token}'
    
    params = {
        'per_page': 100,  # Get last 100 runs
        'page': 1
    }
    
    all_runs = []
    
    try:
        print(f"ðŸ” Fetching workflow runs from: {url}")
        print(f"   Workflow file: {workflow_file}")
        print(f"   Token available: {'Yes' if token else 'No'}")
        
        # Fetch multiple pages if needed
        for page in range(1, 3):  # Get up to 200 runs (2 pages)
            params['page'] = page
            response = requests.get(url, headers=headers, params=params, timeout=30)
            
            print(f"   API Response Status: {response.status_code}")
            
            if response.status_code == 404:
                print(f"   âš ï¸  Workflow file not found. Trying alternative name...")
                return None
            
            response.raise_for_status()
            data = response.json()
            
            workflow_runs = data.get('workflow_runs', [])
            print(f"   Page {page}: Found {len(workflow_runs)} runs")
            
            if not workflow_runs:
                break
            
            for run in workflow_runs:
                # Only include completed runs
                if run.get('status') == 'completed':
                    # Calculate duration in seconds
                    try:
                        from dateutil import parser
                        run_started = run.get('run_started_at')
                        if not run_started:
                            # Fallback: use created_at
                            run_started = run['created_at']
                            print(f"   ⚠️  Run #{run['run_number']}: No run_started_at, using created_at")
                        
                        start_time = parser.parse(run_started)
                        end_time = parser.parse(run['updated_at'])
                        duration_seconds = (end_time - start_time).total_seconds()
                        
                        print(f"   Run #{run['run_number']}: Duration = {duration_seconds:.1f}s")
                    except Exception as e:
                        print(f"   ❌ Run #{run['run_number']}: Duration calculation failed: {e}")
                        duration_seconds = 0
                    
                    all_runs.append({
                        'id': run['id'],
                        'name': run['name'],
                        'status': run['conclusion'],  # success, failure, etc.
                        'created_at': run['created_at'],
                        'updated_at': run['updated_at'],
                        'run_number': run['run_number'],
                        'html_url': run['html_url'],
                        'run_started_at': run.get('run_started_at', run['created_at']),
                        'duration_seconds': duration_seconds
                    })
            
            # If we got less than per_page results, no need to fetch next page
            if len(workflow_runs) < params['per_page']:
                break
        
        print(f"âœ… Total workflow runs fetched: {len(all_runs)}")
        return all_runs
        
    except requests.exceptions.RequestException as e:
        print(f"âŒ Error fetching workflow history: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"   Response content: {e.response.text[:500]}")
        return None

def get_workflow_filename():
    """Determine which workflow file we're running"""
    workflow_name = os.getenv('GITHUB_WORKFLOW', '').lower()
    
    # Try to detect from environment
    if 'ubuntu' in workflow_name:
        return 'test-ubuntu.yml'
    elif 'windows' in workflow_name:
        return 'test-windows.yml'
    
    # Default to ubuntu if can't determine
    print("âš ï¸  Could not determine workflow file, defaulting to test-ubuntu.yml")
    return 'test-ubuntu.yml'

def parse_current_run():
    """Parse current test run from test-report.html"""
    try:
        with open('test-report.html', 'r', encoding='utf-8') as f:
            content = f.read()
        
        import re
        passed_match = re.search(r'(\d+) passed', content)
        failed_match = re.search(r'(\d+) failed', content)
        
        passed = int(passed_match.group(1)) if passed_match else 0
        failed = int(failed_match.group(1)) if failed_match else 0
        
        # Try multiple patterns for duration (ordered by likelihood)
        duration = 0
        
        # Pattern 1: "10 passed in 265.43 seconds" (pytest console output)
        # FIXED: Require at least one digit
        duration_match = re.search(r'\d+ passed.*?in ([\d]+\.?[\d]*) seconds?', content, re.IGNORECASE)
        if duration_match:
            duration = float(duration_match.group(1))
            print(f"   ✅ Parsed duration (pytest 'X passed in Y seconds'): {duration}s")
        else:
            # Pattern 2: "in 265.43s" (short format)
            # FIXED: Require at least one digit before optional decimal
            duration_match = re.search(r'in ([\d]+\.?[\d]*)s(?!\w)', content)
            if duration_match:
                duration = float(duration_match.group(1))
                print(f"   ✅ Parsed duration (short 'in Ys'): {duration}s")
            else:
                # Pattern 3: "Duration: 265.43" or "Duration 265.43"
                # FIXED: Require at least one digit
                duration_match = re.search(r'Duration:?\s*([\d]+\.?[\d]*)', content, re.IGNORECASE)
                if duration_match:
                    duration = float(duration_match.group(1))
                    print(f"   ✅ Parsed duration (labeled): {duration}s")
                else:
                    # Pattern 4: Look in summary section
                    # FIXED: Require at least one digit
                    duration_match = re.search(r'summary[^>]*>.*?([\d]+\.?[\d]*)\s*seconds?', content, re.IGNORECASE | re.DOTALL)
                    if duration_match:
                        duration = float(duration_match.group(1))
                        print(f"   ✅ Parsed duration (from summary): {duration}s")
                    else:
                        print(f"   ⚠️  Could not find duration - Showing file snippet for debugging:")
                        # Show first part with 'passed' keyword
                        passed_context = re.search(r'.{0,200}passed.{0,200}', content, re.IGNORECASE)
                        if passed_context:
                            print(f"      Context: ...{passed_context.group(0)}...")
        
        return {
            'status': 'success' if failed == 0 else 'failure',
            'passed': passed,
            'failed': failed,
            'duration': duration,
            'duration_seconds': duration,
            'created_at': datetime.now().isoformat()
        }
    except Exception as e:
        print(f"   ⚠️  Could not parse current run: {e}")
        import traceback
        traceback.print_exc()
        return None

def format_duration(seconds):
    """Format duration in seconds to human-readable format (e.g., '5m 30s')"""
    if seconds < 60:
        return f"{int(seconds)}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}m {secs}s"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{hours}h {minutes}m"

def generate_historical_report(runs_data, output_file='historical-test-report.html'):
    """Generate comprehensive historical report with trends and statistics"""
    
    if not runs_data:
        print("âŒ No runs data available. Cannot generate report.")
        return None
    
    # Calculate overall statistics
    total_runs = len(runs_data)
    successful_runs = sum(1 for r in runs_data if r['status'] == 'success')
    failed_runs = total_runs - successful_runs
    success_rate = (successful_runs / total_runs * 100) if total_runs > 0 else 0
    
    # Get recent runs (last 20 for table display)
    recent_runs = runs_data[:20]
    
    template_str = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Historical Test Report - E-commerce System</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #E2E2FF 0%, #C7C5FF 100%);
            padding: 20px;
            min-height: 100vh;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 16px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }
        
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }
        
        .header .subtitle {
            font-size: 1.1em;
            opacity: 0.9;
        }
        
        .header .timestamp {
            margin-top: 10px;
            font-size: 0.9em;
            opacity: 0.8;
        }
        
        .content {
            padding: 40px;
        }
        
        .summary-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }
        
        .summary-card {
            background: linear-gradient(135deg, var(--color-start), var(--color-end));
            color: white;
            padding: 30px;
            border-radius: 12px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }
        
        .summary-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 8px 25px rgba(0,0,0,0.2);
        }
        
        .summary-card.total {
            --color-start: #4facfe;
            --color-end: #00f2fe;
        }
        
        .summary-card.success {
            --color-start: #43e97b;
            --color-end: #38f9d7;
        }
        
        .summary-card.failed {
            --color-start: #fa709a;
            --color-end: #fee140;
        }
        
        .summary-card.rate {
            --color-start: #a8edea;
            --color-end: #fed6e3;
        }
        
        .summary-card .label {
            font-size: 0.9em;
            opacity: 0.9;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 10px;
        }
        
        .summary-card .value {
            font-size: 3em;
            font-weight: bold;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
        }
        
        .section-title {
            font-size: 1.8em;
            color: #333;
            margin: 40px 0 20px 0;
            padding-bottom: 10px;
            border-bottom: 3px solid #667eea;
        }
        
        .chart-container {
            background: #f8f9fa;
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        }
        
        .chart-container h3 {
            color: #555;
            margin-bottom: 20px;
            text-align: center;
        }
        
        .chart-wrapper {
            position: relative;
            height: 350px;
        }
        
        .runs-table {
            width: 100%;
            border-collapse: separate;
            border-spacing: 0;
            margin-top: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
            border-radius: 12px;
            overflow: hidden;
        }
        
        .runs-table thead {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        
        .runs-table th {
            padding: 15px;
            text-align: left;
            font-weight: 600;
            text-transform: uppercase;
            font-size: 0.9em;
            letter-spacing: 0.5px;
        }
        
        .runs-table td {
            padding: 15px;
            border-bottom: 1px solid #e9ecef;
        }
        
        .runs-table tbody tr {
            background: white;
            transition: background-color 0.2s ease;
        }
        
        .runs-table tbody tr:hover {
            background: #f8f9fa;
        }
        
        .status-badge {
            display: inline-block;
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 0.85em;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .status-badge.success {
            background: #d4edda;
            color: #155724;
        }
        
        .status-badge.failure {
            background: #f8d7da;
            color: #721c24;
        }
        
        .run-link {
            color: #667eea;
            text-decoration: none;
            font-weight: 500;
        }
        
        .run-link:hover {
            text-decoration: underline;
        }
        
        @media (max-width: 768px) {
            .summary-grid {
                grid-template-columns: 1fr;
            }
            
            .content {
                padding: 20px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>ðŸ“Š Historical Test Report</h1>
            <div class="subtitle">E-commerce Order System - Complete Test History</div>
            <div class="timestamp">Generated: {{ timestamp }}</div>
        </div>
        
        <div class="content">
            <!-- Overall Statistics -->
            <div class="summary-grid">
                <div class="summary-card total">
                    <div class="label">Total Runs</div>
                    <div class="value">{{ total_runs }}</div>
                </div>
                <div class="summary-card success">
                    <div class="label">Successful</div>
                    <div class="value">{{ successful_runs }}</div>
                </div>
                <div class="summary-card failed">
                    <div class="label">Failed</div>
                    <div class="value">{{ failed_runs }}</div>
                </div>
                <div class="summary-card rate">
                    <div class="label">Success Rate</div>
                    <div class="value">{{ "%.1f"|format(success_rate) }}%</div>
                </div>
            </div>
            
            <!-- Charts Section -->
            <h2 class="section-title">ðŸ“ˆ Trends & Analytics</h2>
            
            <!-- Single centered chart -->
            <div style="max-width: 600px; margin: 0 auto 40px auto;">
                <div class="chart-container">
                    <h3>Success Rate Visualization</h3>
                    <div class="chart-wrapper">
                        <canvas id="doughnutChart"></canvas>
                    </div>
                </div>
            </div>
            
            <!-- Bar chart for recent runs -->
            <div class="chart-container" style="margin-bottom: 40px;">
                <h3>Recent Runs Status (Last 20)</h3>
                <div class="chart-wrapper">
                    <canvas id="barChart"></canvas>
                </div>
            </div>
            
            <!-- Recent Runs Table -->
            <h2 class="section-title">ðŸ—‚ï¸ Recent Test Runs (Last 20)</h2>
            <table class="runs-table">
                <thead>
                    <tr>
                        <th>Run #</th>
                        <th>Date & Time</th>
                        <th>Duration</th>
                        <th>Status</th>
                        <th>Link</th>
                    </tr>
                </thead>
                <tbody>
                    {% for run in recent_runs %}
                    <tr>
                        <td><strong>#{{ run.run_number }}</strong></td>
                        <td>{{ run.created_at }}</td>
                        <td>{{ run.duration_formatted }}</td>
                        <td><span class="status-badge {{ run.status }}">{{ run.status|upper }}</span></td>
                        <td>
                            {% if run.html_url %}
                            <a href="{{ run.html_url }}" class="run-link" target="_blank">View Run â†’</a>
                            {% else %}
                            Current Run
                            {% endif %}
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
    
    <script>
        Chart.defaults.font.family = "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif";
        Chart.defaults.font.size = 14;
        
        // Doughnut Chart
        const doughnutCtx = document.getElementById('doughnutChart').getContext('2d');
        new Chart(doughnutCtx, {
            type: 'doughnut',
            data: {
                labels: ['Success Rate', 'Failure Rate'],
                datasets: [{
                    data: [{{ success_rate }}, {{ 100 - success_rate }}],
                    backgroundColor: [
                        'rgba(67, 233, 123, 0.8)',
                        'rgba(250, 112, 154, 0.8)'
                    ],
                    borderColor: [
                        'rgba(67, 233, 123, 1)',
                        'rgba(250, 112, 154, 1)'
                    ],
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: { padding: 15, font: { size: 13 } }
                    }
                }
            }
        });
        
        // Bar Chart - Recent 20 runs
        const barCtx = document.getElementById('barChart').getContext('2d');
        const runsData = {{ runs_json|safe }};
        const recentRuns = runsData.slice(0, 20);
        
        // Helper function to format duration
        function formatDuration(seconds) {
            if (seconds < 60) {
                return `${Math.floor(seconds)}s`;
            } else if (seconds < 3600) {
                const minutes = Math.floor(seconds / 60);
                const secs = Math.floor(seconds % 60);
                return `${minutes}m ${secs}s`;
            } else {
                const hours = Math.floor(seconds / 3600);
                const minutes = Math.floor((seconds % 3600) / 60);
                return `${hours}h ${minutes}m`;
            }
        }
        
        new Chart(barCtx, {
            type: 'bar',
            data: {
                labels: recentRuns.map(r => [`#${r.run_number}`, formatDuration(r.duration_seconds || 0)]),
                datasets: [{
                    label: 'Test Result',
                    data: recentRuns.map(r => r.status === 'success' ? 1 : 0),
                    backgroundColor: recentRuns.map(r => 
                        r.status === 'success' ? 
                        'rgba(67, 233, 123, 0.8)' : 
                        'rgba(250, 112, 154, 0.8)'
                    ),
                    borderColor: recentRuns.map(r => 
                        r.status === 'success' ? 
                        'rgba(67, 233, 123, 1)' : 
                        'rgba(250, 112, 154, 1)'
                    ),
                    borderWidth: 2,
                    borderRadius: 8
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: {
                        ticks: {
                            font: {
                                size: 11
                            }
                        }
                    },
                    y: {
                        beginAtZero: true,
                        max: 1,
                        ticks: {
                            stepSize: 1,
                            callback: function(value) {
                                return value === 1 ? 'Pass' : 'Fail';
                            }
                        }
                    }
                },
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            title: function(context) {
                                const index = context[0].dataIndex;
                                const run = recentRuns[index];
                                return `Run #${run.run_number}`;
                            },
                            afterTitle: function(context) {
                                const index = context[0].dataIndex;
                                const run = recentRuns[index];
                                return `Duration: ${formatDuration(run.duration_seconds || 0)}`;
                            },
                            label: function(context) {
                                return context.parsed.y === 1 ? 'Status: Passed' : 'Status: Failed';
                            }
                        }
                    }
                }
            }
        });
    </script>
</body>
</html>
    """
    
    # Format dates and durations for display
    for run in runs_data:
        try:
            dt = datetime.fromisoformat(run['created_at'].replace('Z', '+00:00'))
            run['created_at'] = dt.strftime('%Y-%m-%d %H:%M:%S')
        except:
            pass
        
        # Format duration
        duration_seconds = run.get('duration_seconds', 0)
        run['duration_formatted'] = format_duration(duration_seconds)
        # Debug output
        if duration_seconds == 0:
            print(f"   ⚠️  Run #{run.get('run_number', '?')}: duration_seconds = 0")
    
    # Debug: Check if any runs have non-zero duration
    non_zero_durations = [r for r in runs_data if r.get('duration_seconds', 0) > 0]
    print(f"\n📊 Runs with non-zero duration: {len(non_zero_durations)} out of {len(runs_data)}")
    
    template = Template(template_str)
    html_content = template.render(
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        total_runs=total_runs,
        successful_runs=successful_runs,
        failed_runs=failed_runs,
        success_rate=success_rate,
        recent_runs=recent_runs,
        runs_json=json.dumps(runs_data),
        min=min  # Make min function available in template
    )
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"\n{'='*70}")
    print(f"âœ… Historical Report Generated: {output_file}")
    print(f"   Total Runs: {total_runs}")
    print(f"   Successful: {successful_runs}")
    print(f"   Failed: {failed_runs}")
    print(f"   Success Rate: {success_rate:.1f}%")
    print(f"{'='*70}")
    
    return output_file

if __name__ == "__main__":
    # Get environment variables from GitHub Actions
    github_repository = os.getenv('GITHUB_REPOSITORY', '')  # format: owner/repo
    github_token = os.getenv('GITHUB_TOKEN', '')
    
    print("\n" + "="*70)
    print("HISTORICAL REPORT GENERATOR")
    print("="*70)
    print(f"Repository: {github_repository}")
    print(f"Token available: {'Yes' if github_token else 'No'}")
    
    if github_repository and '/' in github_repository:
        repo_owner, repo_name = github_repository.split('/')
        workflow_file = get_workflow_filename()
        
        print(f"Workflow file: {workflow_file}")
        print(f"\nðŸ“¡ Fetching workflow history for {github_repository}...")
        
        runs = fetch_workflow_runs(repo_owner, repo_name, workflow_file, github_token)
        
        # If first workflow file didn't work, try the other one
        if runs is None:
            alt_workflow = 'test-windows.yml' if workflow_file == 'test-ubuntu.yml' else 'test-ubuntu.yml'
            print(f"\nðŸ”„ Trying alternative workflow: {alt_workflow}")
            runs = fetch_workflow_runs(repo_owner, repo_name, alt_workflow, github_token)
        
        if runs and len(runs) > 0:
            # Add current run if available
            current_run = parse_current_run()
            if current_run:
                # Use the highest run number + 1
                max_run_number = max(r['run_number'] for r in runs)
                current_run['run_number'] = max_run_number + 1
                current_run['name'] = os.getenv('GITHUB_WORKFLOW', 'Current Test')
                current_run['html_url'] = None
                runs.insert(0, current_run)
                print(f"âœ… Added current run to history (Run #{current_run['run_number']})")
            
            generate_historical_report(runs, 'historical-test-report.html')
        else:
            print("\nâŒ Could not fetch workflow runs from GitHub API.")
            print("   This might be due to:")
            print("   - Token permissions issue")
            print("   - API rate limiting")
            print("   - Network connectivity")
            print("\n   Generating report with current run only...")
            
            # Fallback: Create report with just current run
            current_run = parse_current_run()
            if current_run:
                current_run['run_number'] = 1
                current_run['name'] = os.getenv('GITHUB_WORKFLOW', 'Current Test')
                current_run['html_url'] = None
                generate_historical_report([current_run], 'historical-test-report.html')
            else:
                print("âŒ Cannot generate report without any run data.")
                exit(1)
    else:
        print("\nâš ï¸  Not running in GitHub Actions environment.")
        print("   GITHUB_REPOSITORY not set.")
        print("   Generating report with current run only...")
        
        current_run = parse_current_run()
        if current_run:
            current_run['run_number'] = 1
            current_run['name'] = 'Local Test'
            current_run['html_url'] = None
            generate_historical_report([current_run], 'historical-test-report.html')
        else:
            print("âŒ Cannot generate report without any run data.")
            exit(1)