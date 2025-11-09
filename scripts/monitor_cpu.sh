#!/bin/bash

# CPU Monitoring Script for Docker Containers
# Misst CPU-Auslastung während des Performance-Tests

# Skript-Verzeichnis ermitteln (unabhängig von wo es aufgerufen wird)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
OUTPUT_DIR="$PROJECT_ROOT/results"
OUTPUT_FILE="$OUTPUT_DIR/cpu_metrics.csv"
INTERVAL=1  # Messung jede Sekunde

# Sicherstellen dass results-Verzeichnis existiert
mkdir -p "$OUTPUT_DIR"

# CSV Header erstellen
echo "timestamp,container,cpu_percent,memory_usage_mb,memory_limit_mb,memory_percent" > "$OUTPUT_FILE"

echo "🔍 Starting CPU monitoring... (Press Ctrl+C to stop)"
echo "📊 Output: $OUTPUT_FILE"
echo ""

# Monitoring Loop
while true; do
    TIMESTAMP=$(date +"%Y-%m-%d %H:%M:%S")
    
    # Docker stats mit korrektem Format abrufen
    STATS_OUTPUT=$(docker stats --no-stream --format "{{.Name}},{{.CPUPerc}},{{.MemUsage}}" 2>/dev/null)
    
    # Debug: Prüfen ob Output da ist
    if [ -n "$STATS_OUTPUT" ]; then
        # Stats parsen
        echo "$STATS_OUTPUT" | while IFS=',' read -r CONTAINER CPU_RAW MEM_RAW; do
            # Nur relevante Container erfassen
            if [[ "$CONTAINER" == *"experiment"* ]]; then
                # CPU Percent (z.B. "1.23%" -> "1.23")
                CPU_PERCENT=$(echo "$CPU_RAW" | sed 's/%//' | sed 's/ //g')
                
                # Memory Usage mit GiB/MiB Konvertierung
                MEM_USAGE=$(echo "$MEM_RAW" | awk '{print $1}' | sed 's/MiB//')
                MEM_LIMIT_RAW=$(echo "$MEM_RAW" | awk '{print $3}')
                
                # GiB → MiB konvertieren
                if [[ "$MEM_LIMIT_RAW" == *"GiB"* ]]; then
                    MEM_LIMIT=$(echo "$MEM_LIMIT_RAW" | sed 's/GiB//' | awk '{printf "%.0f", $1 * 1024}')
                else
                    MEM_LIMIT=$(echo "$MEM_LIMIT_RAW" | sed 's/MiB//')
                fi
                
                # Fallback-Werte
                [ -z "$CPU_PERCENT" ] && CPU_PERCENT="0.00"
                [ -z "$MEM_USAGE" ] && MEM_USAGE="0"
                [ -z "$MEM_LIMIT" ] && MEM_LIMIT="0"
                
                # Memory Percent mit awk berechnen
                if [ "$MEM_LIMIT" != "0" ]; then
                    MEM_PERCENT=$(awk "BEGIN {printf \"%.2f\", ($MEM_USAGE / $MEM_LIMIT) * 100}")
                else
                    MEM_PERCENT="0.00"
                fi
                
                # In CSV schreiben
                echo "$TIMESTAMP,$CONTAINER,$CPU_PERCENT,$MEM_USAGE,$MEM_LIMIT,$MEM_PERCENT" >> "$OUTPUT_FILE"
                
                # Live-Anzeige
                printf "%-30s CPU: %6s%%  MEM: %8s MB / %8s MB (%6s%%)\n" \
                    "$CONTAINER" "$CPU_PERCENT" "$MEM_USAGE" "$MEM_LIMIT" "$MEM_PERCENT"
            fi
        done
    else
        echo "[WARN] Waiting for containers..."
    fi
    
    echo "---"
    sleep $INTERVAL
done
