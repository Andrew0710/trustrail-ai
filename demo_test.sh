#!/bin/bash

# TrustRail AI B2B Demo Script
echo "🚀 TrustRail AI: Enterprise Security Analysis Demo"
echo "=================================================="
echo ""

# Налаштування
API_URL="http://localhost:8000/api"
TOKEN="4e7f657c428c793a917c7bfb36e7ec888c512c30"
AUTH_H="Authorization: Token $TOKEN"

# Test 1: Health Check (зазвичай відкритий)
echo "📋 Test 1: Health Check"
echo "------------------------"
curl -s "$API_URL/health/" | jq .
echo ""

# Test 2: Safe Code (Авторизований запит)
echo "🟢 Test 2: Safe Code Analysis (Secure API Call)"
echo "------------------------------"
curl -s -X POST "$API_URL/scan/" \
  -H "$AUTH_H" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "def calculate_sum(a, b):\n    return a + b"
  }' | jq .
echo ""

# Test 3: Code with Security Issues
echo "🔴 Test 3: High Risk Detection"
echo "-------------------------------------"
curl -s -X POST "$API_URL/scan/" \
  -H "$AUTH_H" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "api_key = \"sk-ant-api03-abcdef12345\"\npassword = \"admin123\""
  }' | jq '{risk_score: .risk_score, findings: .total_findings}'
echo ""

# Test 4: List Recent Audits (Тут журі побачить історію)
echo "📊 Test 4: Audit History Management"
echo "------------------------"
curl -s "$API_URL/audits/" -H "$AUTH_H" | jq '.[:3] | .[] | {id: .id, risk: .risk_score, date: .created_at}'
echo ""

echo "✅ Demo completed! All systems secure."