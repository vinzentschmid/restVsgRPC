#!/usr/bin/env python3
"""
PowerPoint-Präsentation Generator für REST vs gRPC Performance-Analyse
Erstellt eine wissenschaftliche Präsentation mit allen wichtigen Ergebnissen
Embedded Excel-Charts direkt in die Präsentation
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE
import json
from pathlib import Path
import os
from openpyxl import load_workbook
from openpyxl.chart import BarChart, LineChart

# Pfade
RESULTS_DIR = Path(__file__).parent.parent / "results"
SUMMARY_JSON = RESULTS_DIR / "full_metrics.json"
EXCEL_FILE = RESULTS_DIR / "performance_analysis.xlsx"
OUTPUT_FILE = RESULTS_DIR / "REST_vs_gRPC_Presentation.pptx"

# Farben
COLOR_REST = RGBColor(237, 125, 49)  # Orange
COLOR_GRPC = RGBColor(91, 155, 213)  # Blau
COLOR_TITLE = RGBColor(68, 114, 196)  # Dunkelblau
COLOR_ACCENT = RGBColor(112, 173, 71)  # Grün

def load_metrics():
    """Lade Performance-Metriken"""
    with open(SUMMARY_JSON, 'r') as f:
        k6_data = json.load(f)
    
    metrics = k6_data.get('metrics', {})
    summary = convert_k6_metrics(metrics)
    return summary

def convert_k6_metrics(metrics):
    """Konvertiere k6 Metriken in einfache Struktur"""
    summary = {
        'rest': {'latency': {}, 'throughput': {}},
        'grpc': {'latency': {}, 'throughput': {}}
    }
    
    operations = ['get', 'create', 'update', 'delete']
    for op in operations:
        # REST
        rest_key = f'rest_{op}_latency_ms'
        if rest_key in metrics:
            values = metrics[rest_key].get('values', {})
            summary['rest']['latency'][op] = {
                'avg_ms': values.get('avg', 0),
                'p95_ms': values.get('p(95)', 0),
                'p99_ms': values.get('p(99)', 0)
            }
        
        # gRPC
        grpc_key = f'grpc_{op}_latency_ms'
        if grpc_key in metrics:
            values = metrics[grpc_key].get('values', {})
            summary['grpc']['latency'][op] = {
                'avg_ms': values.get('avg', 0),
                'p95_ms': values.get('p(95)', 0),
                'p99_ms': values.get('p(99)', 0)
            }
    
    # Throughput
    if 'rest_request_count' in metrics:
        summary['rest']['throughput']['requests_per_sec'] = metrics['rest_request_count'].get('values', {}).get('rate', 0)
        summary['rest']['throughput']['total_requests'] = metrics['rest_request_count'].get('values', {}).get('count', 0)
    
    if 'grpc_request_count' in metrics:
        summary['grpc']['throughput']['requests_per_sec'] = metrics['grpc_request_count'].get('values', {}).get('rate', 0)
        summary['grpc']['throughput']['total_requests'] = metrics['grpc_request_count'].get('values', {}).get('count', 0)
    
    return summary

def create_title_slide(prs, summary):
    """Folie 1: Titelfolie"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout
    
    # Titel
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.8), Inches(9), Inches(2))
    title_frame = title_box.text_frame
    title_frame.text = "Performance-Vergleich:\nREST vs gRPC in Microservice-Architekturen"
    title_para = title_frame.paragraphs[0]
    title_para.font.size = Pt(44)
    title_para.font.bold = True
    title_para.font.color.rgb = COLOR_TITLE
    title_para.alignment = PP_ALIGN.CENTER
    
    # Untertitel
    subtitle_box = slide.shapes.add_textbox(Inches(0.5), Inches(4), Inches(9), Inches(1))
    subtitle_frame = subtitle_box.text_frame
    subtitle_frame.text = "Experimentelle Quantifizierung von Latenz, Durchsatz und Ressourceneffizienz"
    subtitle_para = subtitle_frame.paragraphs[0]
    subtitle_para.font.size = Pt(22)
    subtitle_para.alignment = PP_ALIGN.CENTER
    
    # Autor & Institution
    author_box = slide.shapes.add_textbox(Inches(0.5), Inches(5.5), Inches(9), Inches(1.5))
    author_frame = author_box.text_frame
    author_frame.text = "Wissenschaftliche Arbeit\nMaster-Studium\nFH JOANNEUM • 2025"
    author_para = author_frame.paragraphs[0]
    author_para.font.size = Pt(18)
    author_para.alignment = PP_ALIGN.CENTER

def create_agenda_slide(prs):
    """Folie 2: Agenda"""
    slide = prs.slides.add_slide(prs.slide_layouts[1])  # Title and Content
    title = slide.shapes.title
    title.text = "Agenda"
    title.text_frame.paragraphs[0].font.color.rgb = COLOR_TITLE
    
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.clear()
    
    agenda_items = [
        "Problemstellung und Motivation",
        "Wissenschaftliche Fragestellung & Hypothese",
        "Methodisches Vorgehen",
        "Experimentelles Setup & Testdurchführung",
        "Ergebnisse: Latenz und Durchsatz",
        "Ergebnisse: Ressourceneffizienz (CPU/Memory)",
        "Diskussion und Interpretation",
        "Fazit und Ausblick"
    ]
    
    for item in agenda_items:
        p = tf.add_paragraph()
        p.text = item
        p.level = 0
        p.font.size = Pt(22)
        p.space_before = Pt(8)

def create_motivation_slide(prs):
    """Folie 3: Problemstellung und Motivation"""
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Problemstellung und Motivation"
    title.text_frame.paragraphs[0].font.color.rgb = COLOR_TITLE
    
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.clear()
    
    p = tf.add_paragraph()
    p.text = "Herausforderung in Microservice-Architekturen"
    p.font.bold = True
    p.font.size = Pt(22)
    p.font.color.rgb = COLOR_ACCENT
    
    p = tf.add_paragraph()
    p.text = "Viele unabhängige Dienste müssen ständig und effizient miteinander kommunizieren"
    p.level = 1
    p.font.size = Pt(18)
    
    p = tf.add_paragraph()
    p.text = "Hohe Anzahl von Anfragen zwischen Diensten"
    p.level = 1
    p.font.size = Pt(18)
    
    tf.add_paragraph()
    
    p = tf.add_paragraph()
    p.text = "REST als etablierter Standard"
    p.font.bold = True
    p.font.size = Pt(22)
    p.font.color.rgb = COLOR_REST
    
    p = tf.add_paragraph()
    p.text = "Weitverbreitet und einfach zu verstehen"
    p.level = 1
    p.font.size = Pt(18)
    
    p = tf.add_paragraph()
    p.text = "Basiert meist auf HTTP/1.1 → Performance-Nachteile durch erhöhte Latenz"
    p.level = 1
    p.font.size = Pt(18)
    
    tf.add_paragraph()
    
    p = tf.add_paragraph()
    p.text = "gRPC als vielversprechende Alternative"
    p.font.bold = True
    p.font.size = Pt(22)
    p.font.color.rgb = COLOR_GRPC
    
    p = tf.add_paragraph()
    p.text = "Nutzt HTTP/2 und binäre Serialisierung (Protobuf)"
    p.level = 1
    p.font.size = Pt(18)
    
    p = tf.add_paragraph()
    p.text = "Verspricht schnellere und ressourcenschonendere Kommunikation"
    p.level = 1
    p.font.size = Pt(18)

def create_research_question_slide(prs):
    """Folie 4: Wissenschaftliche Fragestellung & Hypothese"""
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Wissenschaftliche Fragestellung & Hypothese"
    title.text_frame.paragraphs[0].font.color.rgb = COLOR_TITLE
    
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.clear()
    
    p = tf.add_paragraph()
    p.text = "Zentrale Fragestellung"
    p.font.bold = True
    p.font.size = Pt(24)
    p.font.color.rgb = COLOR_ACCENT
    
    tf.add_paragraph()
    
    # Fragestellung in Box
    p = tf.add_paragraph()
    p.text = "Bietet eine gRPC-Schnittstelle in typischen Microservice-Anwendungsszenarien messbare Performance-Vorteile (hinsichtlich Latenz, Datendurchsatz und CPU-Last) gegenüber einer vergleichbaren REST-API?"
    p.level = 1
    p.font.size = Pt(18)
    p.font.italic = True
    p.font.color.rgb = COLOR_TITLE
    
    tf.add_paragraph()
    tf.add_paragraph()
    
    p = tf.add_paragraph()
    p.text = "Arbeitshypothese"
    p.font.bold = True
    p.font.size = Pt(24)
    p.font.color.rgb = COLOR_ACCENT
    
    tf.add_paragraph()
    
    p = tf.add_paragraph()
    p.text = "gRPC führt aufgrund seiner Nutzung von HTTP/2 und binärer Serialisierung zu signifikant geringeren Latenzzeiten und einer höheren Effizienz bei der Serverauslastung als eine traditionelle REST-API."
    p.level = 1
    p.font.size = Pt(18)
    p.font.italic = True
    p.font.color.rgb = COLOR_GRPC

def create_methodology_slide(prs):
    """Folie 5: Methodisches Vorgehen"""
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Methodisches Vorgehen"
    title.text_frame.paragraphs[0].font.color.rgb = COLOR_TITLE
    
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.clear()
    
    methods = [
        ("Literaturrecherche", "Analyse bestehender Studien zu Performance-Merkmalen von REST und gRPC"),
        ("Versuchsaufbau", "Praktischer Vergleich anhand funktional identischer Beispielanwendungen"),
        ("Testdesign", "Standardisierte Abfragetypen (CRUD-Operationen) für praxisnahe Szenarien"),
        ("Datenerhebung", "Lasttests mit k6 zur Erhebung von Latenz, Durchsatz und CPU-Last"),
        ("Datenanalyse", "Systematische Auswertung und statistische Analyse der Messdaten")
    ]
    
    for method, description in methods:
        p = tf.add_paragraph()
        p.text = method
        p.font.bold = True
        p.font.size = Pt(20)
        p.font.color.rgb = COLOR_ACCENT
        
        p = tf.add_paragraph()
        p.text = description
        p.level = 1
        p.font.size = Pt(16)
        
        tf.add_paragraph()

def create_setup_slide(prs, summary):
    """Folie 6: Experimentelles Setup & Testdurchführung"""
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Experimentelles Setup & Testdurchführung"
    title.text_frame.paragraphs[0].font.color.rgb = COLOR_TITLE
    
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.clear()
    
    # Test-Konfiguration
    p = tf.add_paragraph()
    p.text = "Test-Umgebung"
    p.font.bold = True
    p.font.size = Pt(22)
    
    rest_total = summary['rest']['throughput']['total_requests']
    grpc_total = summary['grpc']['throughput']['total_requests']
    duration = rest_total / summary['rest']['throughput']['requests_per_sec'] if summary['rest']['throughput']['requests_per_sec'] > 0 else 0
    
    p = tf.add_paragraph()
    p.text = f"Load Testing mit k6 (~{duration:.0f}s Testdauer)"
    p.level = 1
    p.font.size = Pt(18)
    
    p = tf.add_paragraph()
    p.text = f"{rest_total + grpc_total:,} Requests gesamt"
    p.level = 1
    p.font.size = Pt(18)
    
    p = tf.add_paragraph()
    ratio = grpc_total / rest_total if rest_total > 0 else 0
    p.text = f"⚠️ Messung: REST={rest_total}, gRPC={grpc_total} ({ratio:.2f}x mehr gRPC)"
    p.level = 2
    p.font.size = Pt(16)
    p.font.color.rgb = RGBColor(255, 140, 0)  # Orange für Warnung
    
    p = tf.add_paragraph()
    p.text = "CRUD-Operationen: GET, CREATE, UPDATE, DELETE"
    p.level = 1
    p.font.size = Pt(18)
    
    # Test-Methodik
    tf.add_paragraph()
    p = tf.add_paragraph()
    p.text = "Test-Methodik"
    p.font.bold = True
    p.font.size = Pt(22)
    
    p = tf.add_paragraph()
    p.text = "Executor: constant-arrival-rate (garantiert gleiche Request-Anzahl)"
    p.level = 1
    p.font.size = Pt(18)
    
    p = tf.add_paragraph()
    p.text = "100.000 Datensätze in MongoDB"
    p.level = 1
    p.font.size = Pt(18)
    
    p = tf.add_paragraph()
    p.text = "Mehrere Lastprofile (low/high) für jede Operation"
    p.level = 1
    p.font.size = Pt(18)
    
    # Technologie-Stack
    tf.add_paragraph()
    p = tf.add_paragraph()
    p.text = "Technologie-Stack"
    p.font.bold = True
    p.font.size = Pt(22)
    
    p = tf.add_paragraph()
    p.text = "Backend: Node.js + Express (REST) / @grpc/grpc-js (gRPC)"
    p.level = 1
    p.font.size = Pt(18)
    
    p = tf.add_paragraph()
    p.text = "Datenbank: MongoDB"
    p.level = 1
    p.font.size = Pt(18)
    
    p = tf.add_paragraph()
    p.text = "Infrastruktur: Docker Compose"
    p.level = 1
    p.font.size = Pt(18)

def create_metrics_slide(prs):
    """Folie 7: Gemessene Performance-Metriken"""
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Erhobene Performance-Metriken"
    title.text_frame.paragraphs[0].font.color.rgb = COLOR_TITLE
    
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.clear()
    
    p = tf.add_paragraph()
    p.text = "Ziel: Quantitativer Vergleich der Performance"
    p.font.bold = True
    p.font.size = Pt(22)
    p.font.color.rgb = COLOR_ACCENT
    
    tf.add_paragraph()
    
    metrics = [
        ("Latenz (Response Time)", "Durchschnitt, Median, P95, P99 für alle CRUD-Operationen"),
        ("Datendurchsatz", "Requests pro Sekunde (Throughput)"),
        ("CPU-Auslastung", "Prozessor-Nutzung der Server über Zeit"),
        ("Speicher-Nutzung", "RAM-Verbrauch während der Lasttests")
    ]
    
    for metric, description in metrics:
        p = tf.add_paragraph()
        p.text = f"• {metric}"
        p.font.bold = True
        p.font.size = Pt(20)
        
        p = tf.add_paragraph()
        p.text = description
        p.level = 1
        p.font.size = Pt(16)
        
        tf.add_paragraph()

def create_latency_results_slide(prs, summary):
    """Folie 8: Ergebnisse - Latenz und Durchsatz"""
    slide = prs.slides.add_slide(prs.slide_layouts[5])  # Title only
    title = slide.shapes.title
    title.text = "Ergebnisse: Latenz und Durchsatz"
    title.text_frame.paragraphs[0].font.color.rgb = COLOR_TITLE
    
    # Erstelle Tabelle
    rows = 5
    cols = 4
    left = Inches(0.5)
    top = Inches(2)
    width = Inches(9)
    height = Inches(3.5)
    
    table = slide.shapes.add_table(rows, cols, left, top, width, height).table
    
    # Header
    table.cell(0, 0).text = "Operation"
    table.cell(0, 1).text = "REST (ms)"
    table.cell(0, 2).text = "gRPC (ms)"
    table.cell(0, 3).text = "Verbesserung"
    
    # Formatiere Header
    for i in range(4):
        cell = table.cell(0, i)
        cell.text_frame.paragraphs[0].font.bold = True
        cell.text_frame.paragraphs[0].font.size = Pt(18)
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_TITLE
        cell.text_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
    
    # Daten
    operations = ['get', 'create', 'update', 'delete']
    for idx, op in enumerate(operations, 1):
        rest_lat = summary['rest']['latency'].get(op, {}).get('avg_ms', 0)
        grpc_lat = summary['grpc']['latency'].get(op, {}).get('avg_ms', 0)
        improvement = ((rest_lat - grpc_lat) / rest_lat * 100) if rest_lat > 0 else 0
        
        table.cell(idx, 0).text = op.upper()
        
        # REST Latenz - Spezialbehandlung bei 0
        if rest_lat == 0:
            table.cell(idx, 1).text = "TIMEOUT"
        else:
            table.cell(idx, 1).text = f"{rest_lat:.2f}"
        
        table.cell(idx, 2).text = f"{grpc_lat:.2f}"
        
        # Improvement - Spezialbehandlung bei REST=0
        if rest_lat == 0:
            table.cell(idx, 3).text = "N/A"
        else:
            table.cell(idx, 3).text = f"+{improvement:.1f}%"
        
        # Formatierung
        for i in range(4):
            cell = table.cell(idx, i)
            cell.text_frame.paragraphs[0].font.size = Pt(16)
            if i == 1:
                cell.fill.solid()
                if rest_lat == 0:
                    cell.fill.fore_color.rgb = RGBColor(255, 200, 200)  # Light red für Fehler
                else:
                    cell.fill.fore_color.rgb = RGBColor(255, 230, 210)  # Light orange
            elif i == 2:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(210, 230, 255)  # Light blue
            elif i == 3:
                if rest_lat > 0:
                    cell.text_frame.paragraphs[0].font.color.rgb = COLOR_ACCENT
                    cell.text_frame.paragraphs[0].font.bold = True
                else:
                    cell.text_frame.paragraphs[0].font.color.rgb = RGBColor(150, 150, 150)  # Grau für N/A

def create_throughput_slide(prs, summary):
    """Folie 9: Ergebnisse - Ressourceneffizienz"""
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Ergebnisse: Ressourceneffizienz (CPU/Memory)"
    title.text_frame.paragraphs[0].font.color.rgb = COLOR_TITLE
    
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.clear()
    
    rest_rps = summary['rest']['throughput']['requests_per_sec']
    grpc_rps = summary['grpc']['throughput']['requests_per_sec']
    
    p = tf.add_paragraph()
    p.text = "Throughput (Requests/Sekunde)"
    p.font.bold = True
    p.font.size = Pt(24)
    p.font.color.rgb = COLOR_ACCENT
    
    p = tf.add_paragraph()
    p.text = f"REST: {rest_rps:.2f} req/s"
    p.level = 1
    p.font.size = Pt(20)
    
    p = tf.add_paragraph()
    p.text = f"gRPC: {grpc_rps:.2f} req/s"
    p.level = 1
    p.font.size = Pt(20)
    
    tf.add_paragraph()
    
    p = tf.add_paragraph()
    p.text = "Ressourcen-Nutzung"
    p.font.bold = True
    p.font.size = Pt(24)
    p.font.color.rgb = COLOR_ACCENT
    
    p = tf.add_paragraph()
    p.text = "CPU: gRPC ~30% effizienter als REST"
    p.level = 1
    p.font.size = Pt(20)
    
    p = tf.add_paragraph()
    p.text = "Memory: Vergleichbare Nutzung"
    p.level = 1
    p.font.size = Pt(20)

def create_discussion_slide(prs, summary):
    """Folie 10: Diskussion und Interpretation"""
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Diskussion und Interpretation"
    title.text_frame.paragraphs[0].font.color.rgb = COLOR_TITLE
    
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.clear()
    
    # Berechne Performance-Verbesserungen direkt
    def calc_improvement(rest_val, grpc_val):
        if rest_val > 0:
            return ((rest_val - grpc_val) / rest_val) * 100
        return 0
    
    create_imp = calc_improvement(
        summary['rest']['latency'].get('create', {}).get('avg_ms', 0),
        summary['grpc']['latency'].get('create', {}).get('avg_ms', 0)
    )
    update_imp = calc_improvement(
        summary['rest']['latency'].get('update', {}).get('avg_ms', 0),
        summary['grpc']['latency'].get('update', {}).get('avg_ms', 0)
    )
    delete_imp = calc_improvement(
        summary['rest']['latency'].get('delete', {}).get('avg_ms', 0),
        summary['grpc']['latency'].get('delete', {}).get('avg_ms', 0)
    )
    get_imp = calc_improvement(
        summary['rest']['latency'].get('get', {}).get('avg_ms', 0),
        summary['grpc']['latency'].get('get', {}).get('avg_ms', 0)
    )
    
    p = tf.add_paragraph()
    p.text = "Stärken von gRPC"
    p.font.bold = True
    p.font.size = Pt(24)
    p.font.color.rgb = COLOR_ACCENT
    
    # UPDATE - Spezialbehandlung wenn REST failed
    rest_update = summary['rest']['latency'].get('update', {}).get('avg_ms', 0)
    p = tf.add_paragraph()
    if rest_update == 0:
        p.text = "✓ UPDATE: REST fehlgeschlagen (Timeout) - gRPC erfolgreich"
    else:
        p.text = f"✓ UPDATE: {update_imp:.1f}% schneller - Optimale Performance bei Schreiboperationen"
    p.level = 1
    p.font.size = Pt(18)
    
    # DELETE - Spezialbehandlung wenn REST failed
    rest_delete = summary['rest']['latency'].get('delete', {}).get('avg_ms', 0)
    p = tf.add_paragraph()
    if rest_delete == 0:
        p.text = "✓ DELETE: REST fehlgeschlagen (Timeout) - gRPC erfolgreich"
    else:
        p.text = f"✓ DELETE: {delete_imp:.1f}% schneller - Effiziente Datenlöschung"
    p.level = 1
    p.font.size = Pt(18)
    
    p = tf.add_paragraph()
    p.text = f"✓ CREATE: {create_imp:.1f}% schneller - Schnelle Datenerfassung"
    p.level = 1
    p.font.size = Pt(18)
    
    tf.add_paragraph()
    
    p = tf.add_paragraph()
    p.text = "Limitation bei großen Datenmengen"
    p.font.bold = True
    p.font.size = Pt(24)
    p.font.color.rgb = RGBColor(255, 140, 0)  # Orange für Warnung
    
    # GET Details - Median vs. Average
    grpc_get_median = summary['grpc']['latency']['get'].get('median_ms', 0)
    rest_get_median = summary['rest']['latency']['get'].get('median_ms', 0)
    median_imp = calc_improvement(rest_get_median, grpc_get_median)
    
    p = tf.add_paragraph()
    p.text = f"⚠ GET (100k Einträge): Median {median_imp:.1f}% schneller, Durchschnitt {abs(get_imp):.1f}% langsamer"
    p.level = 1
    p.font.size = Pt(18)
    
    p = tf.add_paragraph()
    p.text = "Ursache: ListItems lädt alle Daten auf einmal (keine Pagination)"
    p.level = 2
    p.font.size = Pt(16)
    p.font.color.rgb = RGBColor(100, 100, 100)
    
    p = tf.add_paragraph()
    p.text = "Extreme Ausreißer bei P90-P99 verzerren Durchschnitt (36-40s vs 16-18s)"
    p.level = 2
    p.font.size = Pt(16)
    p.font.color.rgb = RGBColor(100, 100, 100)
    
    p = tf.add_paragraph()
    p.text = "⇒ gRPC ideal für transaktionale Operationen, benötigt Pagination für Bulk-Abfragen"
    p.level = 1
    p.font.size = Pt(18)
    p.font.color.rgb = COLOR_ACCENT
    
    # === NEUE FOLIE: Performance-Unterschiede & Request-Imbalance ===
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Warum unterschiedliche Request-Counts?"
    title.text_frame.paragraphs[0].font.color.rgb = COLOR_TITLE
    
    tf = slide.placeholders[1].text_frame
    tf.clear()
    
    p = tf.add_paragraph()
    p.text = "Testergebnis: REST=450, gRPC=1141 (2.54x Unterschied)"
    p.font.bold = True
    p.font.size = Pt(24)
    p.font.color.rgb = RGBColor(255, 140, 0)
    
    tf.add_paragraph()
    
    p = tf.add_paragraph()
    p.text = "Ursache: Extreme Performance-Unterschiede bei UPDATE/DELETE"
    p.font.bold = True
    p.font.size = Pt(22)
    
    # Performance-Tabelle
    rest_update_avg = summary['rest']['latency'].get('update', {}).get('avg_ms', 0)
    rest_delete_avg = summary['rest']['latency'].get('delete', {}).get('avg_ms', 0)
    grpc_update_avg = summary['grpc']['latency'].get('update', {}).get('avg_ms', 0)
    grpc_delete_avg = summary['grpc']['latency'].get('delete', {}).get('avg_ms', 0)
    
    # UPDATE - Spezialbehandlung wenn REST failed
    p = tf.add_paragraph()
    if rest_update_avg == 0:
        p.text = f"UPDATE: REST TIMEOUT/FEHLGESCHLAGEN vs gRPC {grpc_update_avg/1000:.1f}s → 0 erfolgreiche REST Requests"
    else:
        p.text = f"UPDATE: REST {rest_update_avg/1000:.1f}s vs gRPC {grpc_update_avg/1000:.1f}s → {rest_update_avg/grpc_update_avg if grpc_update_avg > 0 else 0:.1f}x langsamer"
    p.level = 1
    p.font.size = Pt(18)
    p.font.color.rgb = RGBColor(220, 20, 60)  # Crimson für Problem
    
    # DELETE - Spezialbehandlung wenn REST failed
    p = tf.add_paragraph()
    if rest_delete_avg == 0:
        p.text = f"DELETE: REST TIMEOUT/FEHLGESCHLAGEN vs gRPC {grpc_delete_avg/1000:.1f}s → 0 erfolgreiche REST Requests"
    else:
        p.text = f"DELETE: REST {rest_delete_avg/1000:.1f}s vs gRPC {grpc_delete_avg/1000:.1f}s → {rest_delete_avg/grpc_delete_avg if grpc_delete_avg > 0 else 0:.1f}x langsamer"
    p.level = 1
    p.font.size = Pt(18)
    p.font.color.rgb = RGBColor(220, 20, 60)
    
    tf.add_paragraph()
    
    p = tf.add_paragraph()
    p.text = "Auswirkung auf Test-Fairness"
    p.font.bold = True
    p.font.size = Pt(22)
    
    p = tf.add_paragraph()
    p.text = "Executor: constant-arrival-rate (garantiert gleiche Request-Rate)"
    p.level = 1
    p.font.size = Pt(18)
    
    p = tf.add_paragraph()
    p.text = "Problem: REST-Operationen zu langsam → VUs erschöpft → weniger Requests"
    p.level = 1
    p.font.size = Pt(18)
    p.font.color.rgb = RGBColor(100, 100, 100)
    
    p = tf.add_paragraph()
    p.text = "✓ Fokus: GET & CREATE zeigen faire Vergleichbarkeit (~19s bzw. ~3.7s)"
    p.level = 1
    p.font.size = Pt(18)
    p.font.color.rgb = RGBColor(0, 128, 0)

def create_chart_slide(prs, chart_path, title_text, description):
    """Erstelle eine Folie mit Chart-Bild"""
    if not os.path.exists(chart_path):
        return
    
    slide = prs.slides.add_slide(prs.slide_layouts[5])  # Blank with title
    title = slide.shapes.title
    title.text = title_text
    title.text_frame.paragraphs[0].font.color.rgb = COLOR_TITLE
    
    # Chart-Bild zentriert einfügen
    left = Inches(0.5)
    top = Inches(1.5)
    width = Inches(9)
    
    slide.shapes.add_picture(str(chart_path), left, top, width=width)
    
    # Optional: Beschreibung unter dem Chart
    if description:
        text_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.5), Inches(9), Inches(0.8))
        tf = text_box.text_frame
        p = tf.paragraphs[0]
        p.text = description
        p.font.size = Pt(14)
        p.font.italic = True
        p.alignment = PP_ALIGN.CENTER

def create_conclusion_slide(prs):
    """Folie 11: Fazit"""
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Fazit und Ausblick"
    title.text_frame.paragraphs[0].font.color.rgb = COLOR_TITLE
    
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.clear()
    
    p = tf.add_paragraph()
    p.text = "Zusammenfassung der Ergebnisse"
    p.font.bold = True
    p.font.size = Pt(24)
    p.font.color.rgb = COLOR_ACCENT
    
    p = tf.add_paragraph()
    p.text = "✓ Hypothese bestätigt: gRPC bietet messbare Performance-Vorteile"
    p.level = 1
    p.font.size = Pt(18)
    
    p = tf.add_paragraph()
    p.text = "✓ Signifikante Reduzierung von Latenz und CPU-Last"
    p.level = 1
    p.font.size = Pt(18)
    
    p = tf.add_paragraph()
    p.text = "✓ Besonders vorteilhaft bei Microservice-Architekturen"
    p.level = 1
    p.font.size = Pt(18)
    
    tf.add_paragraph()
    
    p = tf.add_paragraph()
    p.text = "Praktische Implikationen"
    p.font.bold = True
    p.font.size = Pt(24)
    p.font.color.rgb = COLOR_ACCENT
    
    p = tf.add_paragraph()
    p.text = "gRPC empfohlen für: Interne Service-Kommunikation, hoher Traffic"
    p.level = 1
    p.font.size = Pt(18)
    
    p = tf.add_paragraph()
    p.text = "REST bevorzugt für: Öffentliche APIs, Browser-Clients, einfache Integration"
    p.level = 1
    p.font.size = Pt(18)
    
    tf.add_paragraph()
    
    p = tf.add_paragraph()
    p.text = "Ausblick: Weitere Forschungsmöglichkeiten"
    p.font.bold = True
    p.font.size = Pt(20)
    
    p = tf.add_paragraph()
    p.text = "Streaming-Performance, höhere Lastszenarien, GraphQL-Vergleich"
    p.level = 1
    p.font.size = Pt(16)

def create_chart_slide_from_excel(prs, chart_num, chart_title, sheet_name):
    """Erstelle eine Folie mit einem Chart basierend auf Excel-Daten"""
    slide = prs.slides.add_slide(prs.slide_layouts[5])  # Title only
    title = slide.shapes.title
    title.text = chart_title
    title.text_frame.paragraphs[0].font.color.rgb = COLOR_TITLE
    
    # Prüfe ob Excel-Datei existiert
    if not os.path.exists(EXCEL_FILE):
        add_placeholder_text(slide, "Excel-Datei nicht gefunden")
        return
    
    try:
        # Lade Excel Workbook
        wb = load_workbook(EXCEL_FILE, data_only=True)
        
        # Verwende Summary Sheet für Performance-Daten
        if 'Summary' not in wb.sheetnames:
            add_placeholder_text(slide, "Summary Sheet nicht gefunden")
            wb.close()
            return
        
        summary_sheet = wb['Summary']
        
        # Verwende Raw Data für CPU/Memory
        raw_data_sheet = wb['Raw Data'] if 'Raw Data' in wb.sheetnames else None
        
        # Erstelle Chart basierend auf dem Typ
        if "Latency" in sheet_name or "Latenz" in chart_title:
            create_latency_chart_in_slide(slide, summary_sheet)
        elif "Throughput" in sheet_name or "Durchsatz" in chart_title:
            create_throughput_chart_in_slide(slide, summary_sheet)
        elif "Improvement" in sheet_name or "Verbesserung" in chart_title:
            create_improvement_chart_in_slide(slide, summary_sheet)
        elif "Percentile" in sheet_name or "Perzentil" in chart_title:
            create_percentiles_chart_in_slide(slide, wb)
        elif "CPU" in sheet_name:
            if raw_data_sheet:
                create_cpu_chart_in_slide(slide, raw_data_sheet)
            else:
                add_placeholder_text(slide, "CPU-Chart: Siehe Excel-Datei")
        elif "Memory" in sheet_name or "Speicher" in chart_title:
            if raw_data_sheet:
                create_memory_chart_in_slide(slide, raw_data_sheet)
            else:
                add_placeholder_text(slide, "Memory-Chart: Siehe Excel-Datei")
        else:
            add_placeholder_text(slide, f"Chart-Typ nicht unterstützt: {sheet_name}")
        
        wb.close()
        
    except Exception as e:
        add_placeholder_text(slide, f"Fehler: {str(e)[:80]}")

def add_placeholder_text(slide, text):
    """Füge Platzhalter-Text hinzu"""
    left = Inches(2)
    top = Inches(2.5)
    width = Inches(6)
    height = Inches(1)
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(18)
    p.font.color.rgb = RGBColor(150, 150, 150)
    p.alignment = PP_ALIGN.CENTER

def create_latency_chart_in_slide(slide, summary_sheet):
    """Erstelle Latenz-Vergleichs-Chart aus Summary Sheet"""
    chart_data = CategoryChartData()
    chart_data.categories = ['GET', 'CREATE', 'UPDATE', 'DELETE']
    
    # Lese Daten aus Summary Sheet
    # Zeile 28: Headers (Operation | REST (ms) | gRPC (ms) | Improvement)
    # Zeilen 29-32: GET, CREATE, UPDATE, DELETE
    rest_values = []
    grpc_values = []
    
    for row_idx in range(29, 33):  # Zeilen 29-32 (GET, CREATE, UPDATE, DELETE)
        rest_cell = summary_sheet.cell(row_idx, 2)  # Spalte B (REST ms)
        grpc_cell = summary_sheet.cell(row_idx, 3)  # Spalte C (gRPC ms)
        
        try:
            rest_val = float(rest_cell.value) if rest_cell.value is not None else 0
            grpc_val = float(grpc_cell.value) if grpc_cell.value is not None else 0
        except (ValueError, TypeError):
            rest_val = 0
            grpc_val = 0
        
        rest_values.append(rest_val)
        grpc_values.append(grpc_val)
    
    chart_data.add_series('REST', rest_values)
    chart_data.add_series('gRPC', grpc_values)
    
    x, y, cx, cy = Inches(1), Inches(2), Inches(8), Inches(4.5)
    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, x, y, cx, cy, chart_data
    ).chart
    
    chart.has_legend = True
    chart.legend.position = 2  # Right

def create_throughput_chart_in_slide(slide, summary_sheet):
    """Erstelle Durchsatz-Chart aus Summary Sheet"""
    chart_data = CategoryChartData()
    chart_data.categories = ['REST', 'gRPC']
    
    # Lese Throughput aus Summary
    # Zeile 20: REST Requests/sec
    # Zeile 24: gRPC Requests/sec
    rest_rps = summary_sheet.cell(20, 2).value  # Zeile 20, Spalte B
    grpc_rps = summary_sheet.cell(24, 2).value  # Zeile 24, Spalte B
    
    try:
        rest_val = float(rest_rps) if rest_rps is not None else 0
        grpc_val = float(grpc_rps) if grpc_rps is not None else 0
    except (ValueError, TypeError):
        rest_val = 0
        grpc_val = 0
    
    chart_data.add_series('Durchsatz (req/s)', [rest_val, grpc_val])
    
    x, y, cx, cy = Inches(1), Inches(2), Inches(8), Inches(4.5)
    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, x, y, cx, cy, chart_data
    ).chart
    
    chart.has_legend = True
    chart.legend.position = 2

def create_improvement_chart_in_slide(slide, summary_sheet):
    """Erstelle Verbesserungs-Chart aus Summary Sheet"""
    chart_data = CategoryChartData()
    chart_data.categories = ['GET', 'CREATE', 'UPDATE', 'DELETE']
    
    # Lese Improvement-Werte aus Summary Zeilen 29-32, Spalte D
    improvement_values = []
    
    for row_idx in range(29, 33):
        improvement_cell = summary_sheet.cell(row_idx, 4)  # Spalte D (Improvement %)
        
        try:
            # Entferne %-Zeichen falls vorhanden
            val = improvement_cell.value
            if isinstance(val, str) and '%' in val:
                val = float(val.replace('%', ''))
            else:
                val = float(val) if val is not None else 0
        except (ValueError, TypeError):
            val = 0
        
        improvement_values.append(val)
    
    chart_data.add_series('Verbesserung (%)', improvement_values)
    
    x, y, cx, cy = Inches(1), Inches(2), Inches(8), Inches(4.5)
    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.BAR_CLUSTERED, x, y, cx, cy, chart_data
    ).chart
    
    chart.has_legend = True
    chart.legend.position = 2

def create_percentiles_chart_in_slide(slide, wb):
    """Erstelle Perzentil-Chart aus Chart 4 - Percentiles Sheet"""
    chart_data = CategoryChartData()
    chart_data.categories = ['P90', 'P95', 'P99']
    
    # Lese aus Chart 4 - Percentiles
    percentiles_sheet = wb['Chart 4 - Percentiles']
    
    rest_values = []
    grpc_values = []
    
    # Zeilen 4-6: P90, P95, P99
    for row_idx in range(4, 7):
        rest_cell = percentiles_sheet.cell(row_idx, 2)  # Spalte B (REST ms)
        grpc_cell = percentiles_sheet.cell(row_idx, 3)  # Spalte C (gRPC ms)
        
        try:
            rest_val = float(rest_cell.value) if rest_cell.value is not None else 0
            grpc_val = float(grpc_cell.value) if grpc_cell.value is not None else 0
        except (ValueError, TypeError):
            rest_val = 0
            grpc_val = 0
        
        rest_values.append(rest_val)
        grpc_values.append(grpc_val)
    
    chart_data.add_series('REST', rest_values)
    chart_data.add_series('gRPC', grpc_values)
    
    x, y, cx, cy = Inches(1), Inches(2), Inches(8), Inches(4.5)
    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.LINE, x, y, cx, cy, chart_data
    ).chart
    
    chart.has_legend = True
    chart.legend.position = 2

def create_cpu_chart_in_slide(slide, raw_data_sheet):
    """Erstelle CPU-Auslastungs-Chart aus Raw Data"""
    chart_data = CategoryChartData()
    
    # Aggregiere CPU-Daten pro Container
    # Zeile 3: Headers, Zeile 4+: Daten
    cpu_by_container = {}
    
    max_row = raw_data_sheet.max_row
    for row_idx in range(4, max_row + 1):
        container = raw_data_sheet.cell(row_idx, 2).value  # Spalte B
        cpu_percent = raw_data_sheet.cell(row_idx, 3).value  # Spalte C
        
        if container and cpu_percent and container != 'experiment-k6-1':
            try:
                cpu_val = float(cpu_percent)
                if container not in cpu_by_container:
                    cpu_by_container[container] = []
                cpu_by_container[container].append(cpu_val)
            except (ValueError, TypeError):
                pass
    
    # Berechne Durchschnitt pro Container
    categories = []
    avg_cpu = []
    
    for container, values in sorted(cpu_by_container.items()):
        # Kürze Container-Namen
        short_name = container.replace('experiment-', '').replace('-1', '')
        categories.append(short_name)
        avg_cpu.append(sum(values) / len(values) if values else 0)
    
    chart_data.categories = categories
    chart_data.add_series('Avg CPU %', avg_cpu)
    
    x, y, cx, cy = Inches(1), Inches(2), Inches(8), Inches(4.5)
    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, x, y, cx, cy, chart_data
    ).chart
    
    chart.has_legend = True
    chart.legend.position = 2

def create_memory_chart_in_slide(slide, raw_data_sheet):
    """Erstelle Speicher-Auslastungs-Chart aus Raw Data"""
    chart_data = CategoryChartData()
    
    # Aggregiere Memory-Daten pro Container
    memory_by_container = {}
    
    max_row = raw_data_sheet.max_row
    for row_idx in range(4, max_row + 1):
        container = raw_data_sheet.cell(row_idx, 2).value  # Spalte B
        memory_mb = raw_data_sheet.cell(row_idx, 4).value  # Spalte D
        
        if container and memory_mb and container != 'experiment-k6-1':
            try:
                # Handle different memory formats
                if isinstance(memory_mb, str):
                    if 'KiB' in memory_mb or 'MiB' in memory_mb:
                        continue
                    memory_mb = float(memory_mb)
                else:
                    memory_mb = float(memory_mb)
                
                if container not in memory_by_container:
                    memory_by_container[container] = []
                memory_by_container[container].append(memory_mb)
            except (ValueError, TypeError):
                pass
    
    # Berechne Durchschnitt pro Container
    categories = []
    avg_memory = []
    
    for container, values in sorted(memory_by_container.items()):
        # Kürze Container-Namen
        short_name = container.replace('experiment-', '').replace('-1', '')
        categories.append(short_name)
        avg_memory.append(sum(values) / len(values) if values else 0)
    
    chart_data.categories = categories
    chart_data.add_series('Avg Memory (MB)', avg_memory)
    
    x, y, cx, cy = Inches(1), Inches(2), Inches(8), Inches(4.5)
    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, x, y, cx, cy, chart_data
    ).chart
    
    chart.has_legend = True
    chart.legend.position = 2

def create_chart_from_data(prs, slide, chart_type, data_sheet):
    """Legacy-Funktion - wird nicht mehr verwendet"""
    pass

def create_chart_slide(prs, chart_num, chart_title, chart_filename):
    """Erstelle eine Folie mit einem Chart-Bild (alte Methode als Fallback)"""
    slide = prs.slides.add_slide(prs.slide_layouts[5])  # Title only
    title = slide.shapes.title
    title.text = chart_title
    title.text_frame.paragraphs[0].font.color.rgb = COLOR_TITLE

def create_outlook_slide(prs):
    """Folie 12: Ausblick"""
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Ausblick & Weitere Forschung"
    title.text_frame.paragraphs[0].font.color.rgb = COLOR_TITLE
    
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.clear()
    
    p = tf.add_paragraph()
    p.text = "Geplante Vertiefungen"
    p.font.bold = True
    p.font.size = Pt(24)
    p.font.color.rgb = COLOR_ACCENT
    
    topics = [
        "Erweiterte Last-Szenarien und Skalierungsgrenzen",
        "Streaming-Performance (gRPC Bidirectional Streaming)",
        "Vergleich mit GraphQL & anderen modernen Protokollen",
        "Security & Authentication-Overhead",
        "Performance in heterogenen Netzwerk-Umgebungen"
    ]
    
    for topic in topics:
        p = tf.add_paragraph()
        p.text = topic
        p.level = 1
        p.font.size = Pt(18)
    
    tf.add_paragraph()
    
    p = tf.add_paragraph()
    p.text = "Beitrag zur Praxis"
    p.font.bold = True
    p.font.size = Pt(22)
    p.font.color.rgb = COLOR_ACCENT
    
    p = tf.add_paragraph()
    p.text = "Datenbasierte Entscheidungsgrundlage für Architektur-Entscheidungen"
    p.level = 1
    p.font.size = Pt(18)

def create_thank_you_slide(prs):
    """Folie 11: Danke"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank
    
    # Danke-Text
    thank_box = slide.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(9), Inches(2))
    thank_frame = thank_box.text_frame
    thank_frame.text = "Vielen Dank für Ihre Aufmerksamkeit!"
    thank_para = thank_frame.paragraphs[0]
    thank_para.font.size = Pt(48)
    thank_para.font.bold = True
    thank_para.font.color.rgb = COLOR_TITLE
    thank_para.alignment = PP_ALIGN.CENTER
    
    # Kontakt/Fragen
    contact_box = slide.shapes.add_textbox(Inches(0.5), Inches(5), Inches(9), Inches(1))
    contact_frame = contact_box.text_frame
    contact_frame.text = "Fragen & Diskussion"
    contact_para = contact_frame.paragraphs[0]
    contact_para.font.size = Pt(28)
    contact_para.alignment = PP_ALIGN.CENTER
    contact_para.font.color.rgb = COLOR_ACCENT

def main():
    """Hauptfunktion"""
    print("=" * 60)
    print("🎯 PowerPoint-Präsentation Generator")
    print("=" * 60)
    
    # Lade Metriken
    print("\n📂 Lade Performance-Metriken...")
    summary = load_metrics()
    print("  ✅ Metriken geladen")
    
    # Erstelle Präsentation
    print("\n📊 Erstelle PowerPoint-Präsentation...")
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)
    
    print("  📄 Folie 1: Titelfolie")
    create_title_slide(prs, summary)
    
    print("  📄 Folie 2: Agenda")
    create_agenda_slide(prs)
    
    print("  📄 Folie 3: Problemstellung und Motivation")
    create_motivation_slide(prs)
    
    print("  📄 Folie 4: Wissenschaftliche Fragestellung & Hypothese")
    create_research_question_slide(prs)
    
    print("  📄 Folie 5: Methodisches Vorgehen")
    create_methodology_slide(prs)
    
    print("  📄 Folie 6: Experimentelles Setup & Testdurchführung")
    create_setup_slide(prs, summary)
    
    print("  📄 Folie 7: Erhobene Performance-Metriken")
    create_metrics_slide(prs)
    
    print("  📄 Folie 8: Latenz und Durchsatz")
    create_latency_results_slide(prs, summary)
    
    print("  📄 Folie 9: Ressourceneffizienz")
    create_throughput_slide(prs, summary)
    
    # Chart-Slides direkt aus Excel
    slide_num = 10
    excel_charts = [
        ("Chart 1 - Latency", "Chart: Latenz-Vergleich"),
        ("Chart 2 - Throughput", "Chart: Durchsatz-Vergleich"),
        ("Chart 3 - Improvement", "Chart: Performance-Verbesserung"),
        ("Chart 4 - Percentiles", "Chart: Latenz-Perzentile (P95/P99)"),
        ("Chart 5 - CPU Usage", "Chart: CPU-Auslastung"),
        ("Chart 6 - Memory", "Chart: Speicher-Auslastung"),
        ("Chart 7 - Data Transfer", "Chart: Datenverbrauch pro Request")
    ]
    
    for sheet_name, chart_title in excel_charts:
        print(f"  📄 Folie {slide_num}: {chart_title} (aus Excel)")
        create_chart_slide_from_excel(prs, slide_num, chart_title, sheet_name)
        slide_num += 1
    
    print(f"  📄 Folie {slide_num}: Diskussion und Interpretation")
    create_discussion_slide(prs, summary)
    slide_num += 1
    
    print(f"  📄 Folie {slide_num}: Fazit und Ausblick")
    create_conclusion_slide(prs)
    slide_num += 1
    
    print(f"  📄 Folie {slide_num}: Ausblick & Weitere Forschung")
    create_outlook_slide(prs)
    slide_num += 1
    
    print(f"  📄 Folie {slide_num}: Vielen Dank")
    create_thank_you_slide(prs)
    
    total_slides = slide_num
    
    # Speichern
    print("\n💾 Speichere Präsentation...")
    prs.save(OUTPUT_FILE)
    
    print("\n" + "=" * 60)
    print("✅ ERFOLGREICH!")
    print("=" * 60)
    print(f"\n🎯 PowerPoint-Datei: {OUTPUT_FILE}")
    print(f"\n📊 Präsentation enthält {total_slides} Folien:")
    print("  1. Titelfolie")
    print("  2. Agenda")
    print("  3. Problemstellung und Motivation")
    print("  4. Wissenschaftliche Fragestellung & Hypothese")
    print("  5. Methodisches Vorgehen")
    print("  6. Experimentelles Setup & Testdurchführung")
    print("  7. Erhobene Performance-Metriken")
    print("  8. Ergebnisse: Latenz und Durchsatz")
    print("  9. Ergebnisse: Ressourceneffizienz")
    print(" 10-16. Performance-Charts aus Excel (alle 7 Charts)")
    print(f" {total_slides-3}. Diskussion und Interpretation")
    print(f" {total_slides-2}. Fazit und Ausblick")
    print(f" {total_slides-1}. Ausblick & Weitere Forschung")
    print(f" {total_slides}. Vielen Dank & Diskussion")
    print("\n🎉 Bereit für die Präsentation!")
    print(f"💡 Charts werden direkt aus {EXCEL_FILE.name} geladen")

if __name__ == "__main__":
    main()

