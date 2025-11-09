#!/bin/bash

# Combined Performance Test with CPU Monitoring
# Führt k6 Test und CPU Monitoring parallel aus

echo "🚀 Starting Performance Test with CPU Monitoring..."
echo ""

# Cleanup alte Results
rm -f results/cpu_metrics.csv
rm -f results/performance_data.csv
rm -f results/summary.json

# Container starten (ohne Test, nur Dependencies)
echo "🐳 Starting Docker containers..."
docker-compose up -d mongo api grpc

# Warten bis Container bereit sind
echo "⏳ Waiting for containers to be ready..."
sleep 5

# CPU Monitoring im Hintergrund starten
echo "📊 Starting CPU monitoring in background..."
./scripts/monitor_cpu.sh &
MONITOR_PID=$!

# Kurz warten damit Monitoring läuft
sleep 2

# k6 Test starten (nur k6 Container)
echo "🔥 Starting k6 performance test..."
echo ""

# Starte k6 in eigenem Container und warte darauf
docker-compose up k6 &
K6_PID=$!

# Warte bis k6 Container fertig ist
wait $K6_PID

# Warte kurz damit letzte Metriken geschrieben werden
echo ""
echo "⏳ Waiting for final metrics..."
sleep 3

# CPU Monitoring stoppen
echo "⏹️  Stopping CPU monitoring..."
kill $MONITOR_PID 2>/dev/null
wait $MONITOR_PID 2>/dev/null

# Container stoppen
echo "🛑 Stopping Docker containers..."
docker-compose down

# Results anzeigen
echo ""
echo "✅ Test completed!"
echo ""
echo "📁 Results saved to:"
echo "  - results/performance_data.csv (for Excel charts)"
echo "  - results/cpu_metrics.csv (CPU usage over time)"
echo "  - results/summary.json (detailed metrics)"
echo ""

# Kurze Zusammenfassung der CPU-Auslastung
if [ -f results/cpu_metrics.csv ]; then
    echo "📊 CPU Usage Summary:"
    echo ""
    
    # Durchschnittliche CPU pro Container berechnen
    tail -n +2 results/cpu_metrics.csv | awk -F',' '{
        container=$2
        cpu=$3
        sum[container] += cpu
        count[container]++
    }
    END {
        for (c in sum) {
            avg = sum[c] / count[c]
            printf "  %-30s Average CPU: %6.2f%%\n", c, avg
        }
    }'
    echo ""
fi

echo "🎉 All done! Open the CSV files in Excel for visualization."
