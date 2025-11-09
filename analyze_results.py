#!/usr/bin/env python3
"""
Performance Metrics Analyzer for REST vs gRPC Comparison
Analyzes the k6 test results and generates visualizations and statistical summaries.
"""

import json
import sys
from pathlib import Path
from typing import Dict, Any
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

def load_summary(file_path: str = "results/summary.json") -> Dict[str, Any]:
    """Load the summary JSON file."""
    with open(file_path, 'r') as f:
        return json.load(f)

def create_latency_comparison_plot(data: Dict[str, Any], output_file: str = "results/latency_comparison.png"):
    """Create a bar chart comparing latency metrics."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    # GET operation latency
    get_metrics = ['avg_ms', 'median_ms', 'p90_ms', 'p95_ms', 'p99_ms']
    rest_get = [data['rest']['latency']['get'][m] for m in get_metrics]
    grpc_get = [data['grpc']['latency']['get'][m] for m in get_metrics]
    
    x = np.arange(len(get_metrics))
    width = 0.35
    
    ax1.bar(x - width/2, rest_get, width, label='REST', color='#3498db')
    ax1.bar(x + width/2, grpc_get, width, label='gRPC', color='#2ecc71')
    ax1.set_xlabel('Metric')
    ax1.set_ylabel('Latency (ms)')
    ax1.set_title('GET Operation Latency Comparison')
    ax1.set_xticks(x)
    ax1.set_xticklabels(['Avg', 'Median', 'p90', 'p95', 'p99'])
    ax1.legend()
    ax1.grid(axis='y', alpha=0.3)
    
    # CREATE operation latency
    create_metrics = ['avg_ms', 'median_ms', 'p90_ms', 'p95_ms', 'p99_ms']
    rest_create = [data['rest']['latency']['create'][m] for m in create_metrics]
    grpc_create = [data['grpc']['latency']['create'][m] for m in create_metrics]
    
    ax2.bar(x - width/2, rest_create, width, label='REST', color='#3498db')
    ax2.bar(x + width/2, grpc_create, width, label='gRPC', color='#2ecc71')
    ax2.set_xlabel('Metric')
    ax2.set_ylabel('Latency (ms)')
    ax2.set_title('CREATE Operation Latency Comparison')
    ax2.set_xticks(x)
    ax2.set_xticklabels(['Avg', 'Median', 'p90', 'p95', 'p99'])
    ax2.legend()
    ax2.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Latency comparison plot saved to {output_file}")

def create_throughput_comparison_plot(data: Dict[str, Any], output_file: str = "results/throughput_comparison.png"):
    """Create a bar chart comparing throughput metrics."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    # Requests per second
    categories = ['Requests/sec', 'Data Sent\n(MB)', 'Data Received\n(MB)']
    rest_values = [
        data['rest']['throughput']['requests_per_second'],
        data['rest']['throughput']['data_sent_mb'],
        data['rest']['throughput']['data_received_mb']
    ]
    grpc_values = [
        data['grpc']['throughput']['requests_per_second'],
        data['grpc']['throughput']['data_sent_mb'],
        data['grpc']['throughput']['data_received_mb']
    ]
    
    x = np.arange(len(categories))
    width = 0.35
    
    ax1.bar(x - width/2, rest_values, width, label='REST', color='#3498db')
    ax1.bar(x + width/2, grpc_values, width, label='gRPC', color='#2ecc71')
    ax1.set_xlabel('Metric')
    ax1.set_ylabel('Value')
    ax1.set_title('Throughput Comparison')
    ax1.set_xticks(x)
    ax1.set_xticklabels(categories)
    ax1.legend()
    ax1.grid(axis='y', alpha=0.3)
    
    # Throughput rates (MB/s)
    rate_categories = ['Sent (MB/s)', 'Received (MB/s)']
    rest_rates = [
        data['rest']['throughput']['throughput_sent_mbps'],
        data['rest']['throughput']['throughput_received_mbps']
    ]
    grpc_rates = [
        data['grpc']['throughput']['throughput_sent_mbps'],
        data['grpc']['throughput']['throughput_received_mbps']
    ]
    
    x2 = np.arange(len(rate_categories))
    ax2.bar(x2 - width/2, rest_rates, width, label='REST', color='#3498db')
    ax2.bar(x2 + width/2, grpc_rates, width, label='gRPC', color='#2ecc71')
    ax2.set_xlabel('Metric')
    ax2.set_ylabel('MB/s')
    ax2.set_title('Data Throughput Rates')
    ax2.set_xticks(x2)
    ax2.set_xticklabels(rate_categories)
    ax2.legend()
    ax2.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Throughput comparison plot saved to {output_file}")

def create_percentile_distribution(data: Dict[str, Any], output_file: str = "results/percentile_distribution.png"):
    """Create line plots showing latency percentile distributions."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    percentiles = [0, 50, 90, 95, 99, 99.9, 100]
    
    # GET operation
    rest_get_values = [
        data['rest']['latency']['get']['min_ms'],
        data['rest']['latency']['get']['median_ms'],
        data['rest']['latency']['get']['p90_ms'],
        data['rest']['latency']['get']['p95_ms'],
        data['rest']['latency']['get']['p99_ms'],
        data['rest']['latency']['get']['p99_9_ms'],
        data['rest']['latency']['get']['max_ms']
    ]
    grpc_get_values = [
        data['grpc']['latency']['get']['min_ms'],
        data['grpc']['latency']['get']['median_ms'],
        data['grpc']['latency']['get']['p90_ms'],
        data['grpc']['latency']['get']['p95_ms'],
        data['grpc']['latency']['get']['p99_ms'],
        data['grpc']['latency']['get']['p99_9_ms'],
        data['grpc']['latency']['get']['max_ms']
    ]
    
    ax1.plot(percentiles, rest_get_values, marker='o', label='REST', linewidth=2, color='#3498db')
    ax1.plot(percentiles, grpc_get_values, marker='s', label='gRPC', linewidth=2, color='#2ecc71')
    ax1.set_xlabel('Percentile')
    ax1.set_ylabel('Latency (ms)')
    ax1.set_title('GET Operation - Latency Percentile Distribution')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    ax1.set_xscale('log')
    ax1.set_xticks(percentiles)
    ax1.set_xticklabels(['min', 'p50', 'p90', 'p95', 'p99', 'p99.9', 'max'])
    
    # CREATE operation
    rest_create_values = [
        data['rest']['latency']['create']['min_ms'],
        data['rest']['latency']['create']['median_ms'],
        data['rest']['latency']['create']['p90_ms'],
        data['rest']['latency']['create']['p95_ms'],
        data['rest']['latency']['create']['p99_ms'],
        data['rest']['latency']['create']['p99_9_ms'],
        data['rest']['latency']['create']['max_ms']
    ]
    grpc_create_values = [
        data['grpc']['latency']['create']['min_ms'],
        data['grpc']['latency']['create']['median_ms'],
        data['grpc']['latency']['create']['p90_ms'],
        data['grpc']['latency']['create']['p95_ms'],
        data['grpc']['latency']['create']['p99_ms'],
        data['grpc']['latency']['create']['p99_9_ms'],
        data['grpc']['latency']['create']['max_ms']
    ]
    
    ax2.plot(percentiles, rest_create_values, marker='o', label='REST', linewidth=2, color='#3498db')
    ax2.plot(percentiles, grpc_create_values, marker='s', label='gRPC', linewidth=2, color='#2ecc71')
    ax2.set_xlabel('Percentile')
    ax2.set_ylabel('Latency (ms)')
    ax2.set_title('CREATE Operation - Latency Percentile Distribution')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    ax2.set_xscale('log')
    ax2.set_xticks(percentiles)
    ax2.set_xticklabels(['min', 'p50', 'p90', 'p95', 'p99', 'p99.9', 'max'])
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Percentile distribution plot saved to {output_file}")

def generate_csv_report(data: Dict[str, Any], output_file: str = "results/performance_report.csv"):
    """Generate a CSV file with all metrics for further analysis."""
    rows = []
    
    # Latency metrics
    for operation in ['get', 'create']:
        for metric in ['min_ms', 'avg_ms', 'median_ms', 'max_ms', 'p90_ms', 'p95_ms', 'p99_ms', 'p99_9_ms']:
            rows.append({
                'Category': 'Latency',
                'Operation': operation.upper(),
                'Metric': metric,
                'REST': data['rest']['latency'][operation][metric],
                'gRPC': data['grpc']['latency'][operation][metric],
                'Unit': 'ms'
            })
    
    # Throughput metrics
    for metric in ['total_requests', 'requests_per_second', 'data_sent_mb', 'data_received_mb', 
                   'throughput_sent_mbps', 'throughput_received_mbps']:
        unit = 'count' if 'total' in metric else ('req/s' if 'requests_per_second' in metric else 
                ('MB' if '_mb' in metric and 'mbps' not in metric else 'MB/s'))
        rows.append({
            'Category': 'Throughput',
            'Operation': 'ALL',
            'Metric': metric,
            'REST': data['rest']['throughput'][metric],
            'gRPC': data['grpc']['throughput'][metric],
            'Unit': unit
        })
    
    # Reliability metrics
    rows.append({
        'Category': 'Reliability',
        'Operation': 'ALL',
        'Metric': 'success_rate',
        'REST': data['rest']['reliability']['success_rate_percent'],
        'gRPC': data['grpc']['reliability']['success_rate_percent'],
        'Unit': '%'
    })
    rows.append({
        'Category': 'Reliability',
        'Operation': 'ALL',
        'Metric': 'total_errors',
        'REST': data['rest']['reliability']['total_errors'],
        'gRPC': data['grpc']['reliability']['total_errors'],
        'Unit': 'count'
    })
    
    df = pd.DataFrame(rows)
    df.to_csv(output_file, index=False)
    print(f"✓ CSV report saved to {output_file}")
    return df

def print_summary_statistics(data: Dict[str, Any]):
    """Print a summary of key statistics."""
    print("\n" + "="*80)
    print("PERFORMANCE SUMMARY STATISTICS")
    print("="*80)
    
    print(f"\nTest Duration: {data['test_info']['duration_seconds']:.2f}s")
    print(f"Timestamp: {data['test_info']['timestamp']}")
    
    print("\n--- LATENCY IMPROVEMENTS (gRPC vs REST) ---")
    print(f"GET Avg Latency:    {data['performance_delta']['latency_get_avg_improvement_percent']}% faster")
    print(f"CREATE Avg Latency: {data['performance_delta']['latency_create_avg_improvement_percent']}% faster")
    
    print("\n--- THROUGHPUT COMPARISON ---")
    print(f"Throughput Delta:   {data['performance_delta']['throughput_improvement_percent']}%")
    print(f"REST:  {data['rest']['throughput']['requests_per_second']:.2f} req/s")
    print(f"gRPC:  {data['grpc']['throughput']['requests_per_second']:.2f} req/s")
    
    print("\n--- DATA TRANSFER ---")
    print(f"REST:  Sent {data['rest']['throughput']['data_sent_mb']:.4f} MB, "
          f"Received {data['rest']['throughput']['data_received_mb']:.2f} MB")
    print(f"gRPC:  Sent {data['grpc']['throughput']['data_sent_mb']:.4f} MB, "
          f"Received {data['grpc']['throughput']['data_received_mb']:.2f} MB")
    
    print("\n--- RELIABILITY ---")
    print(f"REST:  {data['rest']['reliability']['success_rate_percent']:.2f}% success rate, "
          f"{data['rest']['reliability']['total_errors']} errors")
    print(f"gRPC:  {data['grpc']['reliability']['success_rate_percent']:.2f}% success rate, "
          f"{data['grpc']['reliability']['total_errors']} errors")
    
    print("\n" + "="*80)

def main():
    """Main function to run all analyses."""
    print("Starting performance metrics analysis...")
    
    # Check if results exist
    if not Path("results/summary.json").exists():
        print("ERROR: results/summary.json not found. Please run the k6 test first.")
        sys.exit(1)
    
    # Load data
    data = load_summary()
    
    # Print summary
    print_summary_statistics(data)
    
    # Generate visualizations
    print("\nGenerating visualizations...")
    create_latency_comparison_plot(data)
    create_throughput_comparison_plot(data)
    create_percentile_distribution(data)
    
    # Generate CSV report
    print("\nGenerating CSV report...")
    df = generate_csv_report(data)
    
    print("\n✓ Analysis complete! Check the results/ directory for outputs.")
    print("\nGenerated files:")
    print("  - results/latency_comparison.png")
    print("  - results/throughput_comparison.png")
    print("  - results/percentile_distribution.png")
    print("  - results/performance_report.csv")

if __name__ == "__main__":
    main()
