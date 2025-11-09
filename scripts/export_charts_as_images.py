#!/usr/bin/env python3
"""
Exportiert Charts direkt aus der Excel-Datei als PNG-Bilder für PowerPoint
"""

from openpyxl import load_workbook
from openpyxl.chart import Reference
from openpyxl.drawing.image import Image as XLImage
from pathlib import Path
import os
from PIL import Image
import io

# Pfade
SCRIPT_DIR = Path(__file__).parent
PROJECT_ROOT = SCRIPT_DIR.parent
RESULTS_DIR = PROJECT_ROOT / "results"
EXCEL_FILE = RESULTS_DIR / "performance_analysis.xlsx"
CHARTS_DIR = RESULTS_DIR / "charts"

def export_chart_as_image(sheet, chart_index, output_path):
    """
    Exportiert einen Chart aus einem Excel-Sheet als PNG
    Verwendet die _chart_image() Methode von openpyxl
    """
    if not sheet._charts:
        print(f"  ⚠️  Keine Charts in Sheet '{sheet.title}' gefunden")
        return False
    
    if chart_index >= len(sheet._charts):
        print(f"  ⚠️  Chart-Index {chart_index} existiert nicht in Sheet '{sheet.title}'")
        return False
    
    chart = sheet._charts[chart_index]
    
    # Verwende die interne Chart-Rendering-Methode
    # Hinweis: openpyxl kann Charts nicht direkt als Bilder exportieren
    # Wir müssen einen anderen Ansatz verwenden
    print(f"  ℹ️  Chart-Typ: {type(chart).__name__}")
    
    return False

def export_charts_from_excel():
    """Exportiere Charts aus Excel als PNG-Bilder"""
    
    # Erstelle Charts-Verzeichnis
    CHARTS_DIR.mkdir(exist_ok=True)
    
    print("=" * 60)
    print("� Excel Charts als PNG exportieren")
    print("=" * 60)
    
    # Prüfe ob Excel-Datei existiert
    if not EXCEL_FILE.exists():
        print(f"\n❌ FEHLER: Excel-Datei nicht gefunden!")
        print(f"   Pfad: {EXCEL_FILE}")
        print(f"   Bitte zuerst 'npm run generate:charts' ausführen")
        return False
    
    print(f"\n📂 Lade Excel-Datei: {EXCEL_FILE.name}")
    
    try:
        # Lade Workbook
        wb = load_workbook(EXCEL_FILE)
        
        # Chart-Sheets Mapping
        chart_sheets = {
            'Latency Comparison': 'chart1_latency.png',
            'Throughput Comparison': 'chart4_throughput.png',
            'CPU Usage': 'chart5_cpu.png',
            'Memory Usage': 'chart6_memory.png',
            'Success Rate': None,  # Optional
            'Response Time Distribution': None  # Optional
        }
        
        exported_count = 0
        
        for sheet_name, filename in chart_sheets.items():
            if sheet_name not in wb.sheetnames:
                print(f"  ⚠️  Sheet '{sheet_name}' nicht gefunden")
                continue
            
            sheet = wb[sheet_name]
            
            if not sheet._charts:
                print(f"  ⚠️  Keine Charts in '{sheet_name}'")
                continue
            
            print(f"  ✅ Chart gefunden: {sheet_name} ({len(sheet._charts)} Chart(s))")
            
            if filename:
                # Hinweis: Direkter Export nicht möglich mit openpyxl
                print(f"     → {filename}")
        
        wb.close()
        
        print(f"\n⚠️  HINWEIS: openpyxl unterstützt keinen direkten Chart-Export zu PNG")
        print(f"   Alternative: Verwende python-pptx um Charts direkt aus Excel einzubetten")
        print(f"   oder exportiere Charts manuell aus Excel")
        
        return False
        
    except Exception as e:
        print(f"\n❌ Fehler beim Laden der Excel-Datei: {e}")
        return False

def main():
    export_charts_from_excel()

if __name__ == '__main__':
    main()


def convert_k6_metrics(metrics):
    """Konvertiere k6 Metriken in einfache Struktur"""
    summary = {
        'rest': {'latency': {}, 'throughput': {}},
        'grpc': {'latency': {}, 'throughput': {}},
        'test_info': {}
    }
    
    operations = ['get', 'create', 'update', 'delete']
    for op in operations:
        rest_key = f'rest_{op}_latency_ms'
        grpc_key = f'grpc_{op}_latency_ms'
        
        if rest_key in metrics:
            summary['rest']['latency'][op] = {
                'avg_ms': metrics[rest_key]['values']['avg'],
                'p95_ms': metrics[rest_key]['values']['p(95)']
            }
        
        if grpc_key in metrics:
            summary['grpc']['latency'][op] = {
                'avg_ms': metrics[grpc_key]['values']['avg'],
                'p95_ms': metrics[grpc_key]['values']['p(95)']
            }
    
    # Throughput aus request_count
    for op in operations:
        rest_count_key = f'rest_{op}_request_count'
        grpc_count_key = f'grpc_{op}_request_count'
        
        if rest_count_key in metrics and 'values' in metrics[rest_count_key]:
            count = metrics[rest_count_key]['values'].get('count', 0)
            rate = metrics[rest_count_key]['values'].get('rate', 0)
            summary['rest']['throughput'][op] = {
                'requests_per_sec': rate,
                'total_requests': count
            }
        
        if grpc_count_key in metrics and 'values' in metrics[grpc_count_key]:
            count = metrics[grpc_count_key]['values'].get('count', 0)
            rate = metrics[grpc_count_key]['values'].get('rate', 0)
            summary['grpc']['throughput'][op] = {
                'requests_per_sec': rate,
                'total_requests': count
            }
    
    # Test Info
    if 'vus' in metrics:
        summary['test_info']['vus'] = metrics['vus']['values'].get('value', 0)
    if 'iterations' in metrics:
        summary['test_info']['iterations'] = metrics['iterations']['values'].get('count', 0)
    
    return summary

def create_latency_chart(summary):
    """Chart 1: Latenz-Vergleich"""
    print("  📊 Chart 1: Latenz-Vergleich")
    
    operations = ['GET', 'CREATE', 'UPDATE', 'DELETE']
    rest_latencies = []
    grpc_latencies = []
    
    for op in ['get', 'create', 'update', 'delete']:
        rest_lat = summary['rest']['latency'].get(op, {}).get('avg_ms', 0)
        grpc_lat = summary['grpc']['latency'].get(op, {}).get('avg_ms', 0)
        rest_latencies.append(rest_lat)
        grpc_latencies.append(grpc_lat)
    
    x = np.arange(len(operations))
    width = 0.35
    
    fig, ax = plt.subplots(figsize=(10, 6))
    rects1 = ax.bar(x - width/2, rest_latencies, width, label='REST', color=COLOR_REST)
    rects2 = ax.bar(x + width/2, grpc_latencies, width, label='gRPC', color=COLOR_GRPC)
    
    ax.set_ylabel('Durchschnittliche Latenz (ms)', fontsize=12)
    ax.set_title('Latenz-Vergleich: REST vs gRPC', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(operations)
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    # Werte über Balken
    def autolabel(rects):
        for rect in rects:
            height = rect.get_height()
            ax.annotate(f'{height:.1f}',
                       xy=(rect.get_x() + rect.get_width() / 2, height),
                       xytext=(0, 3),
                       textcoords="offset points",
                       ha='center', va='bottom', fontsize=9)
    
    autolabel(rects1)
    autolabel(rects2)
    
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / 'chart1_latency.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_p95_chart(summary):
    """Chart 2: P95 Latenz"""
    print("  📊 Chart 2: P95 Latenz")
    
    operations = ['GET', 'CREATE', 'UPDATE', 'DELETE']
    rest_p95 = []
    grpc_p95 = []
    
    for op in ['get', 'create', 'update', 'delete']:
        rest_lat = summary['rest']['latency'].get(op, {}).get('p95_ms', 0)
        grpc_lat = summary['grpc']['latency'].get(op, {}).get('p95_ms', 0)
        rest_p95.append(rest_lat)
        grpc_p95.append(grpc_lat)
    
    x = np.arange(len(operations))
    width = 0.35
    
    fig, ax = plt.subplots(figsize=(10, 6))
    rects1 = ax.bar(x - width/2, rest_p95, width, label='REST', color=COLOR_REST)
    rects2 = ax.bar(x + width/2, grpc_p95, width, label='gRPC', color=COLOR_GRPC)
    
    ax.set_ylabel('P95 Latenz (ms)', fontsize=12)
    ax.set_title('95. Perzentil Latenz: REST vs gRPC', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(operations)
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / 'chart2_p95.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_improvement_chart(summary):
    """Chart 3: Performance-Verbesserung"""
    print("  📊 Chart 3: Performance-Verbesserung")
    
    operations = ['GET', 'CREATE', 'UPDATE', 'DELETE']
    improvements = []
    
    for op in ['get', 'create', 'update', 'delete']:
        rest_lat = summary['rest']['latency'].get(op, {}).get('avg_ms', 0)
        grpc_lat = summary['grpc']['latency'].get(op, {}).get('avg_ms', 0)
        improvement = ((rest_lat - grpc_lat) / rest_lat * 100) if rest_lat > 0 else 0
        improvements.append(improvement)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(operations, improvements, color=COLOR_GRPC)
    
    ax.set_ylabel('Verbesserung (%)', fontsize=12)
    ax.set_title('Performance-Verbesserung durch gRPC', fontsize=14, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)
    ax.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    
    # Werte über Balken
    for bar in bars:
        height = bar.get_height()
        ax.annotate(f'+{height:.1f}%',
                   xy=(bar.get_x() + bar.get_width() / 2, height),
                   xytext=(0, 3),
                   textcoords="offset points",
                   ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / 'chart3_improvement.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_throughput_chart(summary):
    """Chart 4: Durchsatz-Vergleich"""
    print("  📊 Chart 4: Durchsatz-Vergleich")
    
    operations = ['GET', 'CREATE', 'UPDATE', 'DELETE']
    rest_throughput = []
    grpc_throughput = []
    
    for op in ['get', 'create', 'update', 'delete']:
        rest_rps = summary['rest']['throughput'].get(op, {}).get('requests_per_sec', 0)
        grpc_rps = summary['grpc']['throughput'].get(op, {}).get('requests_per_sec', 0)
        rest_throughput.append(rest_rps)
        grpc_throughput.append(grpc_rps)
    
    x = np.arange(len(operations))
    width = 0.35
    
    fig, ax = plt.subplots(figsize=(10, 6))
    rects1 = ax.bar(x - width/2, rest_throughput, width, label='REST', color=COLOR_REST)
    rects2 = ax.bar(x + width/2, grpc_throughput, width, label='gRPC', color=COLOR_GRPC)
    
    ax.set_ylabel('Durchsatz (Anfragen/Sekunde)', fontsize=12)
    ax.set_title('Durchsatz-Vergleich: REST vs gRPC', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(operations)
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / 'chart4_throughput.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_cpu_chart(cpu_df):
    """Chart 5: CPU-Auslastung"""
    print("  📊 Chart 5: CPU-Auslastung")
    
    # Filtere k6 heraus
    cpu_df = cpu_df[~cpu_df['container'].str.contains('k6', case=False, na=False)]
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    for container in cpu_df['container'].unique():
        container_data = cpu_df[cpu_df['container'] == container]
        
        if 'mongo' in container.lower():
            color = COLOR_MONGO
        elif 'api' in container.lower():
            color = COLOR_API
        elif 'grpc' in container.lower():
            color = COLOR_GRPC_SVC
        else:
            color = 'gray'
        
        ax.plot(container_data['timestamp'], 
               container_data['cpu_percent'],
               label=container,
               color=color,
               linewidth=2)
    
    ax.set_xlabel('Zeit', fontsize=12)
    ax.set_ylabel('CPU-Auslastung (%)', fontsize=12)
    ax.set_title('CPU-Auslastung während des Tests', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(alpha=0.3)
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / 'chart5_cpu.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_memory_chart(cpu_df):
    """Chart 6: Speicher-Auslastung"""
    print("  📊 Chart 6: Speicher-Auslastung")
    
    # Filtere k6 heraus
    cpu_df = cpu_df[~cpu_df['container'].str.contains('k6', case=False, na=False)]
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    for container in cpu_df['container'].unique():
        container_data = cpu_df[cpu_df['container'] == container]
        
        if 'mongo' in container.lower():
            color = COLOR_MONGO
        elif 'api' in container.lower():
            color = COLOR_API
        elif 'grpc' in container.lower():
            color = COLOR_GRPC_SVC
        else:
            color = 'gray'
        
        ax.plot(container_data['timestamp'], 
               container_data['memory_usage_mb'],
               label=container,
               color=color,
               linewidth=2)
    
    ax.set_xlabel('Zeit', fontsize=12)
    ax.set_ylabel('Speicher-Auslastung (MB)', fontsize=12)
    ax.set_title('Speicher-Auslastung während des Tests', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(alpha=0.3)
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / 'chart6_memory.png', dpi=300, bbox_inches='tight')
    plt.close()

def main():
    """Hauptfunktion"""
    print("=" * 60)
    print("📊 Chart Export als PNG-Bilder")
    print("=" * 60)
    
    setup_charts_dir()
    summary, cpu_df = load_data()
    
    print("\n📈 Erstelle Charts...")
    create_latency_chart(summary)
    create_p95_chart(summary)
    create_improvement_chart(summary)
    create_throughput_chart(summary)
    create_cpu_chart(cpu_df)
    create_memory_chart(cpu_df)
    
    print("\n" + "=" * 60)
    print("✅ ERFOLGREICH!")
    print("=" * 60)
    print(f"\n📁 6 Charts exportiert nach: {CHARTS_DIR}")
    print("  • chart1_latency.png")
    print("  • chart2_p95.png")
    print("  • chart3_improvement.png")
    print("  • chart4_throughput.png")
    print("  • chart5_cpu.png")
    print("  • chart6_memory.png")

if __name__ == '__main__':
    main()
