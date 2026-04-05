import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import json
from dataclasses import dataclass, asdict
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier
import joblib


@dataclass
class Lead:
    lead_id: str
    company_name: str
    industry: str
    company_size: str
    website_traffic: int
    pricing_page_visits: int
    time_on_pricing_page: float
    days_since_last_activity: int
    engagement_velocity: float
    feature_adoption_depth: int
    growth_rate: float


@dataclass
class LeadScore:
    lead_id: str
    company_name: str
    score: int
    tier: str
    key_signals: Dict
    recommendation: str


class LeadScoringModel:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.le_industry = LabelEncoder()
        self.le_size = LabelEncoder()
        self.feature_names = [
            'website_traffic',
            'pricing_page_visits',
            'time_on_pricing_page',
            'days_since_last_activity',
            'engagement_velocity',
            'feature_adoption_depth',
            'growth_rate',
            'industry_encoded',
            'company_size_encoded'
        ]
    
    def prepare_training_data(self) -> Tuple[pd.DataFrame, np.ndarray]:
        """Generate synthetic training data for demonstration"""
        np.random.seed(42)
        
        n_samples = 500
        companies = ['Tech', 'Finance', 'Healthcare', 'Retail', 'Manufacturing', 'Services']
        sizes = ['Startup', 'SMB', 'Mid-Market', 'Enterprise']
        
        data = {
            'industry': np.random.choice(companies, n_samples),
            'company_size': np.random.choice(sizes, n_samples),
            'website_traffic': np.random.exponential(1000, n_samples).astype(int),
            'pricing_page_visits': np.random.exponential(2, n_samples).astype(int),
            'time_on_pricing_page': np.random.uniform(0, 30, n_samples),
            'days_since_last_activity': np.random.randint(0, 90, n_samples),
            'engagement_velocity': np.random.normal(1, 0.5, n_samples),
            'feature_adoption_depth': np.random.randint(0, 6, n_samples),
            'growth_rate': np.random.uniform(-0.5, 2, n_samples)
        }
        
        df = pd.DataFrame(data)
        
        labels = (
            (df['pricing_page_visits'] > 2).astype(int) * 0.3 +
            (df['time_on_pricing_page'] > 5).astype(int) * 0.25 +
            (df['days_since_last_activity'] < 14).astype(int) * 0.2 +
            (df['engagement_velocity'] > 0.8).astype(int) * 0.15 +
            (df['feature_adoption_depth'] > 2).astype(int) * 0.1
        )
        y = (labels > 0.4).astype(int)
        
        return df, y
    
    def train(self):
        """Train the lead scoring model"""
        df, y = self.prepare_training_data()
        
        self.le_industry.fit(df['industry'])
        self.le_size.fit(df['company_size'])
        
        df_encoded = df.copy()
        df_encoded['industry_encoded'] = self.le_industry.transform(df['industry'])
        df_encoded['company_size_encoded'] = self.le_size.transform(df['company_size'])
        
        X = df_encoded[self.feature_names]
        X_scaled = self.scaler.fit_transform(X)
        
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            min_samples_split=5,
            random_state=42
        )
        self.model.fit(X_scaled, y)
        
        feature_importance = pd.DataFrame({
            'feature': self.feature_names,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        return feature_importance
    
    def score_lead(self, lead: Lead) -> LeadScore:
        """Score a single lead"""
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        industry_enc = self.le_industry.transform([lead.industry])[0]
        size_enc = self.le_size.transform([lead.company_size])[0]
        
        X = np.array([[
            lead.website_traffic,
            lead.pricing_page_visits,
            lead.time_on_pricing_page,
            lead.days_since_last_activity,
            lead.engagement_velocity,
            lead.feature_adoption_depth,
            lead.growth_rate,
            industry_enc,
            size_enc
        ]])
        
        X_scaled = self.scaler.transform(X)
        probability = self.model.predict_proba(X_scaled)[0][1]
        score = int(probability * 100)
        
        if score >= 70:
            tier = "HIGH"
            recommendation = "Immediate follow-up - high conversion probability"
        elif score >= 45:
            tier = "MEDIUM"
            recommendation = "Schedule nurture campaign - review in 2 weeks"
        else:
            tier = "LOW"
            recommendation = "Low priority - add to long-term nurture list"
        
        key_signals = {
            "pricing_page_visits": lead.pricing_page_visits,
            "engagement_velocity": "high" if lead.engagement_velocity > 1 else "medium" if lead.engagement_velocity > 0.5 else "low",
            "company_size_fit": lead.company_size in ['SMB', 'Mid-Market'],
            "recency_score": round(1 - (lead.days_since_last_activity / 90), 2),
            "feature_adoption": lead.feature_adoption_depth
        }
        
        return LeadScore(
            lead_id=lead.lead_id,
            company_name=lead.company_name,
            score=score,
            tier=tier,
            key_signals=key_signals,
            recommendation=recommendation
        )
    
    def score_batch(self, leads: List[Lead]) -> List[LeadScore]:
        """Score multiple leads and return ranked list"""
        scores = [self.score_lead(lead) for lead in leads]
        scores.sort(key=lambda x: x.score, reverse=True)
        return scores


def generate_sample_leads(n: int = 10) -> List[Lead]:
    """Generate sample leads for demonstration"""
    np.random.seed(42)
    companies = ['TechCorp Inc', 'FinanceHub LLC', 'HealthTech Solutions', 'RetailMax', 'ManufactureX', 'ServicePro', 'StartupXY', 'OldBiz Ltd']
    industries = ['Tech', 'Finance', 'Healthcare', 'Retail', 'Manufacturing', 'Services']
    sizes = ['Startup', 'SMB', 'Mid-Market', 'Enterprise']
    
    leads = []
    for i in range(n):
        leads.append(Lead(
            lead_id=f"L_{i+1:03d}",
            company_name=np.random.choice(companies),
            industry=np.random.choice(industries),
            company_size=np.random.choice(sizes),
            website_traffic=np.random.exponential(1000),
            pricing_page_visits=np.random.exponential(2),
            time_on_pricing_page=np.random.uniform(0, 30),
            days_since_last_activity=np.random.randint(0, 90),
            engagement_velocity=np.random.normal(1, 0.5),
            feature_adoption_depth=np.random.randint(0, 6),
            growth_rate=np.random.uniform(-0.5, 2)
        ))
    return leads


def main():
    print("=" * 80)
    print("TOPHAWKS AI INTERNSHIP: LEAD SCORING SYSTEM")
    print("=" * 80)
    print()
    
    print("[Step 1] Training Lead Scoring Model...")
    model = LeadScoringModel()
    feature_importance = model.train()
    print("[OK] Model trained successfully")
    print("\nTop 5 Important Features:")
    print(feature_importance.head(5).to_string(index=False))
    print()
    
    print("[Step 2] Generating Sample Leads...")
    leads = generate_sample_leads(10)
    print(f"[OK] Generated {len(leads)} sample leads")
    print()
    
    print("[Step 3] Scoring Leads...")
    scored_leads = model.score_batch(leads)
    print(f"[OK] Scored all leads successfully")
    print()
    
    print("[Step 4] Results")
    print("-" * 80)
    print(f"{'Rank':<5} {'Lead ID':<10} {'Company':<18} {'Score':<8} {'Tier':<10} {'Recommendation':<30}")
    print("-" * 80)
    
    for i, lead_score in enumerate(scored_leads, 1):
        print(f"{i:<5} {lead_score.lead_id:<10} {lead_score.company_name:<18} {lead_score.score:<8} {lead_score.tier:<10} {lead_score.recommendation:<30}")
    
    print()
    print("[Step 5] JSON Export")
    print("-" * 80)
    output = {
        "timestamp": datetime.now().isoformat(),
        "total_leads": len(scored_leads),
        "leads": [asdict(lead) for lead in scored_leads]
    }
    print(json.dumps(output, indent=2))
    
    with open('lead_scores_output.json', 'w') as f:
        json.dump(output, f, indent=2)
    
    print()
    print("[OK] Results saved to lead_scores_output.json")
    print("=" * 80)


if __name__ == "__main__":
    main()
