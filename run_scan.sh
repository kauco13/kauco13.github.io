#!/bin/bash
# Quick script to run a single scan for arbitrage opportunities

echo "=================================="
echo "Kalshi Arbitrage Scanner"
echo "=================================="
echo ""
echo "Scanning Kalshi markets for arbitrage opportunities..."
echo ""

python3 kalshi_arbitrage.py --scan-once --min-profit 0.5

echo ""
echo "Scan complete!"
echo ""
echo "Check 'arbitrage_opportunities.json' for any found opportunities."
echo "Check 'kalshi_arbitrage.log' for detailed logs."
echo ""
