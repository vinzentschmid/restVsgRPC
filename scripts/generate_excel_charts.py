#!/usr/bin/env python3
"""
Automatische Excel-Chart-Generierung für REST vs gRPC Performance-Analyse
Jedes Chart wird auf einem separaten Sheet erstellt
"""

import pandas as pd
import json
from pathlib import Path
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Font
from openpyxl.utils.dataframe import dataframe_to_rows

# Pfade
RESULTS_DIR = Path(__file__).parent.parent / "results"
CPU_CSV = RESULTS_DIR / "cpu_metrics.csv"
SUMMARY_JSON = RESULTS_DIR / "full_metrics.json"  # Updated filename
OUTPUT_FILE = RESULTS_DIR / "performance_analysis.xlsx"

def load_data():
    """Lade alle Datenquellen"""
    print("📂 Lade Daten...")
    
    cpu_df = pd.read_csv(CPU_CSV)
    cpu_df['timestamp'] = pd.to_datetime(cpu_df['timestamp'])
    
    with open(SUMMARY_JSON, 'r') as f:
        k6_data = json.load(f)
    
    # Konvertiere k6 Metriken in einfachere Struktur
    metrics = k6_data.get('metrics', {})
    summary = convert_k6_metrics(metrics)
    
    print(f"  ✅ CPU Metrics: {len(cpu_df)} Zeilen")
    print(f"  ✅ k6 Metriken konvertiert")
    
    return summary, cpu_df

def convert_k6_metrics(metrics):
    """Konvertiere k6 Metriken in einfache Struktur für Charts"""
    summary = {
        'rest': {'latency': {}, 'throughput': {}, 'data_transfer': {}},
        'grpc': {'latency': {}, 'throughput': {}, 'data_transfer': {}},
        'test_info': {}
    }
    
    # Extrahiere Latenz-Metriken
    operations = ['get', 'create', 'update', 'delete']
    for op in operations:
        # REST Latenz
        rest_key = f'rest_{op}_latency_ms'
        if rest_key in metrics:
            values = metrics[rest_key].get('values', {})
            summary['rest']['latency'][op] = {
                'avg_ms': values.get('avg', 0),
                'min_ms': values.get('min', 0),
                'median_ms': values.get('med', 0),
                'max_ms': values.get('max', 0),
                'p90_ms': values.get('p(90)', 0),
                'p95_ms': values.get('p(95)', 0),
                'p99_ms': values.get('p(99)', 0)
            }
        
        # gRPC Latenz
        grpc_key = f'grpc_{op}_latency_ms'
        if grpc_key in metrics:
            values = metrics[grpc_key].get('values', {})
            summary['grpc']['latency'][op] = {
                'avg_ms': values.get('avg', 0),
                'min_ms': values.get('min', 0),
                'median_ms': values.get('med', 0),
                'max_ms': values.get('max', 0),
                'p90_ms': values.get('p(90)', 0),
                'p95_ms': values.get('p(95)', 0),
                'p99_ms': values.get('p(99)', 0)
            }
    
    # Throughput - verwende request_count statt requests_per_second
    if 'rest_request_count' in metrics:
        summary['rest']['throughput']['requests_per_sec'] = metrics['rest_request_count'].get('values', {}).get('rate', 0)
        summary['rest']['throughput']['total_requests'] = metrics['rest_request_count'].get('values', {}).get('count', 0)
    
    if 'grpc_request_count' in metrics:
        summary['grpc']['throughput']['requests_per_sec'] = metrics['grpc_request_count'].get('values', {}).get('rate', 0)
        summary['grpc']['throughput']['total_requests'] = metrics['grpc_request_count'].get('values', {}).get('count', 0)
    
    # Data Transfer
    if 'rest_data_sent_bytes' in metrics:
        summary['rest']['data_transfer']['sent_bytes'] = metrics['rest_data_sent_bytes'].get('values', {}).get('count', 0)
    if 'rest_data_received_bytes' in metrics:
        summary['rest']['data_transfer']['received_bytes'] = metrics['rest_data_received_bytes'].get('values', {}).get('count', 0)
    
    if 'grpc_data_sent_bytes' in metrics:
        summary['grpc']['data_transfer']['sent_bytes'] = metrics['grpc_data_sent_bytes'].get('values', {}).get('count', 0)
    if 'grpc_data_received_bytes' in metrics:
        summary['grpc']['data_transfer']['received_bytes'] = metrics['grpc_data_received_bytes'].get('values', {}).get('count', 0)
    
    return summary

def create_latency_comparison_chart(wb, summary):
    """Chart 1: Latency Vergleich REST vs gRPC"""
    print("\n📈 Chart 1: Latency Comparison...")
    
    ws = wb.create_sheet("Chart 1 - Latency")
    ws['A1'] = "REST vs gRPC Latency Comparison"
    ws['A1'].font = Font(bold=True, size=16)
    
    operations = ['get', 'create', 'update', 'delete']
    
    # Header
    ws['A3'] = "Operation"
    ws['B3'] = "REST (ms)"
    ws['C3'] = "gRPC (ms)"
    
    # Daten extrahieren
    row = 4
    for op in operations:
        rest_lat = summary.get('rest', {}).get('latency', {}).get(op, {}).get('avg_ms', 0)
        grpc_lat = summary.get('grpc', {}).get('latency', {}).get(op, {}).get('avg_ms', 0)
        
        ws[f'A{row}'] = op.upper()
        ws[f'B{row}'] = round(rest_lat, 2)
        ws[f'C{row}'] = round(grpc_lat, 2)
        row += 1
    
    # Chart erstellen
    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "Average Latency: REST vs gRPC"
    chart.y_axis.title = 'Latency (ms)'
    chart.x_axis.title = 'Operation'
    chart.height = 12
    chart.width = 20
    
    data = Reference(ws, min_col=2, min_row=3, max_row=7, max_col=3)
    cats = Reference(ws, min_col=1, min_row=4, max_row=7)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    
    # Farben
    chart.series[0].graphicalProperties.solidFill = "ED7D31"  # REST orange
    chart.series[1].graphicalProperties.solidFill = "5B9BD5"  # gRPC blau
    
    ws.add_chart(chart, "E3")
    print("  ✅ Erstellt")

def create_throughput_chart(wb, summary):
    """Chart 2: Throughput Vergleich"""
    print("\n📈 Chart 2: Throughput...")
    
    ws = wb.create_sheet("Chart 2 - Throughput")
    ws['A1'] = "Throughput: Requests per Second"
    ws['A1'].font = Font(bold=True, size=16)
    
    # Daten
    ws['A3'] = "API Type"
    ws['B3'] = "Requests/sec"
    
    rest_rps = summary.get('rest', {}).get('throughput', {}).get('requests_per_sec', 0)
    grpc_rps = summary.get('grpc', {}).get('throughput', {}).get('requests_per_sec', 0)
    
    ws['A4'] = "REST"
    ws['B4'] = round(rest_rps, 2)
    ws['A5'] = "gRPC"
    ws['B5'] = round(grpc_rps, 2)
    
    # Chart
    chart = BarChart()
    chart.type = "bar"
    chart.title = "Throughput Comparison"
    chart.x_axis.title = 'Requests/second'
    chart.y_axis.title = 'API Type'
    chart.height = 10
    chart.width = 15
    
    data = Reference(ws, min_col=2, min_row=3, max_row=5)
    cats = Reference(ws, min_col=1, min_row=4, max_row=5)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    
    chart.series[0].graphicalProperties.solidFill = "70AD47"  # grün
    
    ws.add_chart(chart, "D3")
    print("  ✅ Erstellt")

def create_improvement_chart(wb, summary):
    """Chart 3: Performance Verbesserung durch gRPC"""
    print("\n📈 Chart 3: Performance Improvement...")
    
    ws = wb.create_sheet("Chart 3 - Improvement")
    ws['A1'] = "gRPC Performance Improvement vs REST"
    ws['A1'].font = Font(bold=True, size=16)
    
    operations = ['get', 'create', 'update', 'delete']
    
    ws['A3'] = "Operation"
    ws['B3'] = "Improvement (%)"
    
    row = 4
    for op in operations:
        rest_lat = summary.get('rest', {}).get('latency', {}).get(op, {}).get('avg_ms', 0)
        grpc_lat = summary.get('grpc', {}).get('latency', {}).get(op, {}).get('avg_ms', 0)
        
        if rest_lat > 0:
            improvement = ((rest_lat - grpc_lat) / rest_lat) * 100
        else:
            improvement = 0
        
        ws[f'A{row}'] = op.upper()
        ws[f'B{row}'] = round(improvement, 2)
        row += 1
    
    # Chart
    chart = BarChart()
    chart.type = "col"
    chart.title = "gRPC Performance Improvement"
    chart.y_axis.title = 'Improvement (%)'
    chart.x_axis.title = 'Operation'
    chart.height = 12
    chart.width = 18
    
    data = Reference(ws, min_col=2, min_row=3, max_row=7)
    cats = Reference(ws, min_col=1, min_row=4, max_row=7)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    
    chart.series[0].graphicalProperties.solidFill = "70AD47"
    
    ws.add_chart(chart, "D3")
    print("  ✅ Erstellt")

def create_percentile_chart(wb, summary):
    """Chart 4: Percentile Vergleich"""
    print("\n📈 Chart 4: Percentile Distribution...")
    
    ws = wb.create_sheet("Chart 4 - Percentiles")
    ws['A1'] = "Latency Percentiles: REST vs gRPC"
    ws['A1'].font = Font(bold=True, size=16)
    
    percentiles = ['p90_ms', 'p95_ms', 'p99_ms']
    percentile_labels = ['P90', 'P95', 'P99']
    
    # Header
    ws['A3'] = "Percentile"
    ws['B3'] = "REST (ms)"
    ws['C3'] = "gRPC (ms)"
    
    # Durchschnitt über alle Operationen
    row = 4
    for p, label in zip(percentiles, percentile_labels):
        rest_total = 0
        grpc_total = 0
        
        for op in ['get', 'create', 'update', 'delete']:
            rest_total += summary.get('rest', {}).get('latency', {}).get(op, {}).get(p, 0)
            grpc_total += summary.get('grpc', {}).get('latency', {}).get(op, {}).get(p, 0)
        
        ws[f'A{row}'] = label
        ws[f'B{row}'] = round(rest_total / 4, 2)
        ws[f'C{row}'] = round(grpc_total / 4, 2)
        row += 1
    
    # Chart
    chart = LineChart()
    chart.title = "Latency Percentiles"
    chart.style = 12
    chart.y_axis.title = 'Latency (ms)'
    chart.x_axis.title = 'Percentile'
    chart.height = 12
    chart.width = 18
    
    data = Reference(ws, min_col=2, min_row=3, max_row=6, max_col=3)
    cats = Reference(ws, min_col=1, min_row=4, max_row=6)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    
    chart.series[0].graphicalProperties.line.solidFill = "ED7D31"
    chart.series[1].graphicalProperties.line.solidFill = "5B9BD5"
    
    ws.add_chart(chart, "E3")
    print("  ✅ Erstellt")

def create_cpu_usage_chart(wb, cpu_df):
    """Chart 5: CPU Usage über Zeit"""
    print("\n📈 Chart 5: CPU Usage Over Time...")
    
    ws = wb.create_sheet("Chart 5 - CPU Usage")
    ws['A1'] = "CPU Usage During Load Test"
    ws['A1'].font = Font(bold=True, size=16)
    
    # Exclude k6 container
    containers = sorted([c for c in cpu_df['container'].unique() if 'k6' not in c])
    # Verwende ALLE Zeitpunkte, sample alle 5 Sekunden für bessere Übersicht
    all_time_points = sorted(cpu_df['timestamp'].unique())
    time_points = all_time_points[::5]  # Jeder 5. Datenpunkt (ca. alle 5 Sekunden)
    
    # Header
    ws['A3'] = "Time"
    for i, container in enumerate(containers, 2):
        clean_name = container.replace('experiment-', '').replace('-1', '')
        ws.cell(row=3, column=i, value=clean_name)
    
    # Daten
    for row_idx, ts in enumerate(time_points, 4):
        ws.cell(row=row_idx, column=1, value=ts.strftime('%H:%M:%S'))
        for col_idx, container in enumerate(containers, 2):
            cpu_val = cpu_df[(cpu_df['timestamp'] == ts) & (cpu_df['container'] == container)]['cpu_percent'].mean()
            ws.cell(row=row_idx, column=col_idx, value=round(cpu_val, 2) if pd.notna(cpu_val) else 0)
    
    # Chart
    chart = LineChart()
    chart.title = "CPU Usage Over Time"
    chart.style = 12
    chart.y_axis.title = 'CPU %'
    chart.x_axis.title = 'Time'
    chart.height = 12
    chart.width = 22
    
    max_row = 4 + len(time_points) - 1
    data = Reference(ws, min_col=2, min_row=3, max_row=max_row, max_col=1+len(containers))
    cats = Reference(ws, min_col=1, min_row=4, max_row=max_row)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    
    ws.add_chart(chart, "H3")
    print("  ✅ Erstellt")

def create_memory_usage_chart(wb, cpu_df):
    """Chart 6: Memory Usage"""
    print("\n📈 Chart 6: Memory Usage...")
    
    ws = wb.create_sheet("Chart 6 - Memory")
    ws['A1'] = "Memory Usage During Load Test"
    ws['A1'].font = Font(bold=True, size=16)
    
    # Exclude k6 container
    containers = sorted([c for c in cpu_df['container'].unique() if 'k6' not in c])
    
    ws['A3'] = "Container"
    ws['B3'] = "Avg Memory %"
    ws['C3'] = "Peak Memory %"
    
    for row_idx, container in enumerate(containers, 4):
        container_data = cpu_df[cpu_df['container'] == container]
        avg_mem = container_data['memory_percent'].mean()
        peak_mem = container_data['memory_percent'].max()
        
        clean_name = container.replace('experiment-', '').replace('-1', '')
        ws.cell(row=row_idx, column=1, value=clean_name)
        ws.cell(row=row_idx, column=2, value=round(avg_mem, 2))
        ws.cell(row=row_idx, column=3, value=round(peak_mem, 2))
    
    # Chart
    chart = BarChart()
    chart.type = "col"
    chart.title = "Memory Usage Summary"
    chart.y_axis.title = 'Memory %'
    chart.x_axis.title = 'Container'
    chart.height = 12
    chart.width = 18
    
    max_row = 4 + len(containers) - 1
    data = Reference(ws, min_col=2, min_row=3, max_row=max_row, max_col=3)
    cats = Reference(ws, min_col=1, min_row=4, max_row=max_row)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    
    chart.series[0].graphicalProperties.solidFill = "FFC000"  # gelb
    chart.series[1].graphicalProperties.solidFill = "C00000"  # rot
    
    ws.add_chart(chart, "E3")
    print("  ✅ Erstellt")

def create_summary_sheet(wb, summary):
    """Summary Sheet mit allen wichtigen Metriken"""
    print("\n📊 Summary Sheet...")
    
    ws = wb.create_sheet("Summary", 0)
    ws['A1'] = "Performance Test Summary - REST vs gRPC Comparison"
    ws['A1'].font = Font(bold=True, size=18)
    
    # Test Info - Berechne aus den Daten
    rest_total = summary.get('rest', {}).get('throughput', {}).get('total_requests', 0)
    rest_rps = summary.get('rest', {}).get('throughput', {}).get('requests_per_sec', 0)
    grpc_total = summary.get('grpc', {}).get('throughput', {}).get('total_requests', 0)
    grpc_rps = summary.get('grpc', {}).get('throughput', {}).get('requests_per_sec', 0)
    
    # Schätze Dauer basierend auf total/rps
    if rest_rps > 0:
        duration = rest_total / rest_rps
    elif grpc_rps > 0:
        duration = grpc_total / grpc_rps
    else:
        duration = 0
    
    ws['A3'] = "Test Configuration"
    ws['A3'].font = Font(bold=True, size=14)
    
    ws['A5'] = "Test Duration:"
    ws['B5'] = f"{duration:.2f}s (~{duration/60:.1f} min)"
    
    ws['A6'] = "Total Iterations:"
    ws['B6'] = int(rest_total + grpc_total)
    
    ws['A7'] = "REST Requests:"
    ws['B7'] = int(rest_total)
    
    ws['A8'] = "gRPC Requests:"
    ws['B8'] = int(grpc_total)
    
    # Database Information
    ws['A10'] = "Database Information"
    ws['A10'].font = Font(bold=True, size=14)
    
    # Berechne geschätzte Datensatzanzahl (GET requests geben Auskunft)
    rest_get_count = summary.get('rest', {}).get('latency', {}).get('get', {}).get('avg_ms', 0)
    if rest_get_count > 0:
        # Schätzung: Wenn GET funktioniert, dann gibt es Daten
        ws['A12'] = "Data Collection:"
        ws['B12'] = "MongoDB with User data"
        
        ws['A13'] = "Operations Tested:"
        ws['B13'] = "GET, CREATE, UPDATE, DELETE"
        
        ws['A14'] = "Data Model:"
        ws['B14'] = "User (name, email, age, createdAt)"
    
    # Performance Highlights
    ws['A16'] = "Performance Results"
    ws['A16'].font = Font(bold=True, size=14)
    
    ws['A18'] = "REST API:"
    ws['A18'].font = Font(bold=True)
    ws['A19'] = "  Total Requests:"
    ws['B19'] = int(rest_total)
    ws['A20'] = "  Requests/sec:"
    ws['B20'] = round(rest_rps, 2)
    
    ws['A22'] = "gRPC API:"
    ws['A22'].font = Font(bold=True)
    ws['A23'] = "  Total Requests:"
    ws['B23'] = int(grpc_total)
    ws['A24'] = "  Requests/sec:"
    ws['B24'] = round(grpc_rps, 2)
    
    # Latency Comparison
    ws['A26'] = "Average Latency Comparison (ms)"
    ws['A26'].font = Font(bold=True, size=14)
    
    ws['A28'] = "Operation"
    ws['B28'] = "REST (ms)"
    ws['C28'] = "gRPC (ms)"
    ws['D28'] = "Improvement"
    ws['A28'].font = Font(bold=True)
    ws['B28'].font = Font(bold=True)
    ws['C28'].font = Font(bold=True)
    ws['D28'].font = Font(bold=True)
    
    row = 29
    for op in ['get', 'create', 'update', 'delete']:
        rest_lat = summary.get('rest', {}).get('latency', {}).get(op, {}).get('avg_ms', 0)
        grpc_lat = summary.get('grpc', {}).get('latency', {}).get(op, {}).get('avg_ms', 0)
        
        if rest_lat > 0:
            improvement = ((rest_lat - grpc_lat) / rest_lat) * 100
            ws[f'A{row}'] = op.upper()
            ws[f'B{row}'] = round(rest_lat, 2)
            ws[f'C{row}'] = round(grpc_lat, 2)
            ws[f'D{row}'] = f"{improvement:.2f}%"
            row += 1
    
    # Overall Summary
    ws['A34'] = "Key Findings"
    ws['A34'].font = Font(bold=True, size=14)
    
    # Berechne durchschnittliche Verbesserung
    improvements = []
    for op in ['get', 'create', 'update', 'delete']:
        rest_lat = summary.get('rest', {}).get('latency', {}).get(op, {}).get('avg_ms', 0)
        grpc_lat = summary.get('grpc', {}).get('latency', {}).get(op, {}).get('avg_ms', 0)
        if rest_lat > 0:
            improvements.append(((rest_lat - grpc_lat) / rest_lat) * 100)
    
    avg_improvement = sum(improvements) / len(improvements) if improvements else 0
    
    ws['A36'] = "Average Performance Improvement:"
    ws['B36'] = f"{avg_improvement:.2f}%"
    ws['A37'] = "Best Improvement:"
    ws['B37'] = f"{max(improvements) if improvements else 0:.2f}% ({['GET', 'CREATE', 'UPDATE', 'DELETE'][improvements.index(max(improvements))] if improvements else 'N/A'})"
    ws['A38'] = "Test Conclusion:"
    ws['B38'] = f"gRPC outperforms REST by {avg_improvement:.1f}% on average"
    
    print("  ✅ Erstellt")

def create_data_transfer_chart(wb, summary):
    """Chart 7: Datenverbrauch pro Request"""
    print("\n📊 Chart 7: Data Transfer per Request...")
    
    ws = wb.create_sheet("Chart 7 - Data Transfer")
    ws['A1'] = "DATA TRANSFER PER REQUEST"
    ws['A1'].font = Font(bold=True, size=16)
    
    # Berechne Datenverbrauch pro Request
    rest_sent = summary.get('rest', {}).get('data_transfer', {}).get('sent_bytes', 0)
    rest_recv = summary.get('rest', {}).get('data_transfer', {}).get('received_bytes', 0)
    grpc_sent = summary.get('grpc', {}).get('data_transfer', {}).get('sent_bytes', 0)
    grpc_recv = summary.get('grpc', {}).get('data_transfer', {}).get('received_bytes', 0)
    
    rest_reqs = summary.get('rest', {}).get('throughput', {}).get('total_requests', 1)
    grpc_reqs = summary.get('grpc', {}).get('throughput', {}).get('total_requests', 1)
    
    rest_total = rest_sent + rest_recv
    grpc_total = grpc_sent + grpc_recv
    
    rest_per_req = rest_total / rest_reqs / 1024  # KB
    grpc_per_req = grpc_total / grpc_reqs / 1024  # KB
    
    # Daten für Chart
    ws['A3'] = "Protocol"
    ws['B3'] = "Data per Request (KB)"
    ws['A3'].font = Font(bold=True)
    ws['B3'].font = Font(bold=True)
    
    ws['A4'] = "REST"
    ws['B4'] = round(rest_per_req, 2)
    
    ws['A5'] = "gRPC"
    ws['B5'] = round(grpc_per_req, 2)
    
    # Zusätzliche Details
    ws['A7'] = "Detailed Breakdown"
    ws['A7'].font = Font(bold=True, size=12)
    
    ws['A9'] = "REST:"
    ws['A9'].font = Font(bold=True)
    ws['A10'] = "  Total Sent:"
    ws['B10'] = f"{rest_sent/(1024**2):.2f} MB"
    ws['A11'] = "  Total Received:"
    ws['B11'] = f"{rest_recv/(1024**2):.2f} MB"
    ws['A12'] = "  Total:"
    ws['B12'] = f"{rest_total/(1024**2):.2f} MB"
    ws['A13'] = "  Requests:"
    ws['B13'] = int(rest_reqs)
    ws['A14'] = "  Per Request:"
    ws['B14'] = f"{rest_per_req:.2f} KB"
    
    ws['A16'] = "gRPC:"
    ws['A16'].font = Font(bold=True)
    ws['A17'] = "  Total Sent:"
    ws['B17'] = f"{grpc_sent/(1024**2):.2f} MB"
    ws['A18'] = "  Total Received:"
    ws['B18'] = f"{grpc_recv/(1024**2):.2f} MB"
    ws['A19'] = "  Total:"
    ws['B19'] = f"{grpc_total/(1024**2):.2f} MB"
    ws['A20'] = "  Requests:"
    ws['B20'] = int(grpc_reqs)
    ws['A21'] = "  Per Request:"
    ws['B21'] = f"{grpc_per_req:.2f} KB"
    
    # Differenz
    diff_percent = ((grpc_per_req - rest_per_req) / rest_per_req) * 100
    ws['A23'] = "Difference:"
    ws['A23'].font = Font(bold=True)
    ws['A24'] = "  gRPC vs REST:"
    ws['B24'] = f"+{diff_percent:.1f}%"
    ws['A25'] = "  Extra per Request:"
    ws['B25'] = f"+{grpc_per_req - rest_per_req:.2f} KB"
    ws['A26'] = "  Total Extra:"
    ws['B26'] = f"+{(grpc_total - rest_total)/(1024**2):.2f} MB"
    
    # Bar Chart
    chart = BarChart()
    chart.title = "Data Transfer per Request (KB)"
    chart.y_axis.title = "KB per Request"
    chart.x_axis.title = "Protocol"
    
    data = Reference(ws, min_col=2, min_row=3, max_row=5)
    cats = Reference(ws, min_col=1, min_row=4, max_row=5)
    
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    
    chart.width = 15
    chart.height = 10
    
    ws.add_chart(chart, "D3")
    
    print("  ✅ Erstellt")

def create_raw_data_sheet(wb, cpu_df):
    """Raw Data Sheet mit CPU Metrics"""
    print("\n📊 Raw Data Sheet...")
    
    ws = wb.create_sheet("Raw Data")
    ws['A1'] = "CPU METRICS"
    ws['A1'].font = Font(bold=True, size=14)
    
    for r_idx, row in enumerate(dataframe_to_rows(cpu_df, index=False, header=True), 3):
        for c_idx, value in enumerate(row, 1):
            ws.cell(row=r_idx, column=c_idx, value=value)
    
    print("  ✅ Erstellt")

def main():
    """Hauptfunktion"""
    print("=" * 60)
    print("🚀 Excel Chart Generator für Performance-Analyse")
    print("=" * 60)
    
    # Daten laden
    summary, cpu_df = load_data()
    
    # Workbook erstellen
    print("\n📝 Erstelle Excel Workbook...")
    wb = Workbook()
    wb.remove(wb.active)  # Remove default sheet
    
    # Alle Sheets erstellen
    create_summary_sheet(wb, summary)
    create_latency_comparison_chart(wb, summary)
    create_throughput_chart(wb, summary)
    create_improvement_chart(wb, summary)
    create_percentile_chart(wb, summary)
    create_cpu_usage_chart(wb, cpu_df)
    create_memory_usage_chart(wb, cpu_df)
    create_data_transfer_chart(wb, summary)
    create_raw_data_sheet(wb, cpu_df)
    
    # Speichern
    print(f"\n💾 Speichere Excel-Datei...")
    wb.save(OUTPUT_FILE)
    
    print("\n" + "=" * 60)
    print("✅ ERFOLGREICH!")
    print("=" * 60)
    print(f"\n📊 Excel-Datei: {OUTPUT_FILE}")
    print("\nEnthält 9 Sheets:")
    print("  1. Summary - Test Übersicht")
    print("  2. Chart 1 - Latency Comparison")
    print("  3. Chart 2 - Throughput")
    print("  4. Chart 3 - Performance Improvement")
    print("  5. Chart 4 - Percentile Distribution")
    print("  6. Chart 5 - CPU Usage Over Time")
    print("  7. Chart 6 - Memory Usage")
    print("  8. Chart 7 - Data Transfer per Request")
    print("  9. Raw Data - Alle CPU Metriken")
    print("\n🎉 Bereit für die Analyse!")

if __name__ == "__main__":
    main()
