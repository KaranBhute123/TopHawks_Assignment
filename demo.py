#!/usr/bin/env python
"""
Demo Script for Tophawks Lead Scoring AI System
This script demonstrates the full functionality of the lead scoring system
"""

import json
from datetime import datetime
from lead_scoring_model import LeadScoringModel, Lead


def header(text):
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70 + "\n")


def demo():
    header("TOPHAWKS LEAD SCORING AI SYSTEM - INTERACTIVE DEMO")
    
    print("Demo Overview:")
    print("  1. Initialize the ML model")
    print("  2. Score 5 real-world lead scenarios")
    print("  3. Analyze key signals and recommendations")
    print("  4. Show business impact\n")
    
    print("Initializing model...")
    model = LeadScoringModel()
    model.train()
    print("[OK] Model ready\n")
    
    demo_leads = [
        Lead(
            lead_id="DEMO_001",
            company_name="CloudScale AI",
            industry="Tech",
            company_size="Startup",
            website_traffic=15000,
            pricing_page_visits=6,
            time_on_pricing_page=22.5,
            days_since_last_activity=2,
            engagement_velocity=1.8,
            feature_adoption_depth=5,
            growth_rate=0.45
        ),
        Lead(
            lead_id="DEMO_002",
            company_name="Enterprise Solutions Corp",
            industry="Finance",
            company_size="Enterprise",
            website_traffic=2500,
            pricing_page_visits=2,
            time_on_pricing_page=8.0,
            days_since_last_activity=5,
            engagement_velocity=0.9,
            feature_adoption_depth=2,
            growth_rate=0.05
        ),
        Lead(
            lead_id="DEMO_003",
            company_name="MediTech Innovators",
            industry="Healthcare",
            company_size="Mid-Market",
            website_traffic=8000,
            pricing_page_visits=4,
            time_on_pricing_page=18.0,
            days_since_last_activity=1,
            engagement_velocity=1.5,
            feature_adoption_depth=4,
            growth_rate=0.25
        ),
        Lead(
            lead_id="DEMO_004",
            company_name="RetailPro Global",
            industry="Retail",
            company_size="Mid-Market",
            website_traffic=3000,
            pricing_page_visits=1,
            time_on_pricing_page=2.5,
            days_since_last_activity=45,
            engagement_velocity=0.2,
            feature_adoption_depth=0,
            growth_rate=-0.1
        ),
        Lead(
            lead_id="DEMO_005",
            company_name="FutureTech Startup",
            industry="Tech",
            company_size="Startup",
            website_traffic=20000,
            pricing_page_visits=8,
            time_on_pricing_page=30.0,
            days_since_last_activity=0,
            engagement_velocity=2.2,
            feature_adoption_depth=5,
            growth_rate=0.75
        ),
    ]
    
    header("LEAD SCORING RESULTS")
    
    scores = model.score_batch(demo_leads)
    
    print(f"{'Rank':<6} {'Lead ID':<12} {'Company':<28} {'Score':<8} {'Tier':<10}")
    print("-" * 70)
    
    for i, score in enumerate(scores, 1):
        print(f"{i:<6} {score.lead_id:<12} {score.company_name:<28} {score.score:<8} {score.tier:<10}")
    
    header("DETAILED ANALYSIS - TOP LEAD")
    
    top_lead = scores[0]
    print(f"Lead ID: {top_lead.lead_id}")
    print(f"Company: {top_lead.company_name}")
    print(f"Conversion Score: {top_lead.score}/100 ({top_lead.tier})")
    print(f"\nKey Signals:")
    for signal, value in top_lead.key_signals.items():
        print(f"  • {signal.replace('_', ' ').title()}: {value}")
    
    print(f"\nRecommendation: {top_lead.recommendation}")
    
    header("BUSINESS IMPACT ANALYSIS")
    
    high_tier_count = sum(1 for s in scores if s.tier == "HIGH")
    medium_tier_count = sum(1 for s in scores if s.tier == "MEDIUM")
    low_tier_count = sum(1 for s in scores if s.tier == "LOW")
    
    print(f"Lead Distribution:")
    print(f"  • HIGH tier (immediate action): {high_tier_count} leads")
    print(f"  • MEDIUM tier (nurture): {medium_tier_count} leads")
    print(f"  • LOW tier (long-term): {low_tier_count} leads")
    
    avg_high_score = sum(s.score for s in scores if s.tier == "HIGH") / max(high_tier_count, 1)
    print(f"\nAverage score (HIGH tier): {avg_high_score:.0f}")
    
    estimated_conversions = high_tier_count * 0.55 + medium_tier_count * 0.22 + low_tier_count * 0.05
    print(f"Estimated conversions from this batch: {estimated_conversions:.1f} deals")
    
    if estimated_conversions > 0:
        deal_value = 50000
        projected_revenue = estimated_conversions * deal_value
        print(f"Projected revenue (@ ${deal_value:,}/deal): ${projected_revenue:,.0f}")
    
    header("INTEGRATION EXAMPLE - JSON API OUTPUT")
    
    api_output = {
        "timestamp": datetime.now().isoformat(),
        "system": "Tophawks Lead Scoring AI",
        "version": "1.0.0",
        "batch_size": len(scores),
        "leads": [
            {
                "lead_id": s.lead_id,
                "company_name": s.company_name,
                "score": s.score,
                "tier": s.tier,
                "key_signals": s.key_signals,
                "recommendation": s.recommendation
            }
            for s in scores
        ]
    }
    
    print(json.dumps(api_output, indent=2))
    
    header("DEMO COMPLETE")
    
    print("Next Steps:")
    print("  1. Deploy REST API: python api.py")
    print("  2. Access API Docs: http://localhost:8000/docs")
    print("  3. Integrate with CRM: Use /score-batch endpoint")
    print("  4. Monitor performance: Track conversion rates vs. scores")
    print("\nFor production deployment:")
    print("  • Use FastAPI with Gunicorn")
    print("  • Add authentication and rate limiting")
    print("  • Set up continuous model retraining pipeline")
    print("  • Implement monitoring and alerting\n")


if __name__ == "__main__":
    demo()
