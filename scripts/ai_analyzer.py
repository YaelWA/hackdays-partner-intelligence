"""
AI-Powered Feedback Analyzer
Categorizes feedback, scores opportunities, and checks against Shopify roadmap
"""

import json
from pathlib import Path

# SHOPIFY ROADMAP - Add known projects here
SHOPIFY_ROADMAP = {
    # B2B
    "customer impersonation": {"status": "in_progress", "project": "B2B Customer Impersonation", "eta": "Q2 2026"},
    "login as customer": {"status": "in_progress", "project": "B2B Customer Impersonation", "eta": "Q2 2026"},
    "company accounts": {"status": "shipped", "project": "B2B Company Accounts", "eta": "Shipped"},
    "price lists": {"status": "shipped", "project": "B2B Price Lists", "eta": "Shipped"},
    "payment terms": {"status": "shipped", "project": "B2B Payment Terms", "eta": "Shipped"},
    "quantity rules": {"status": "shipped", "project": "B2B Quantity Rules", "eta": "Shipped"},
    "draft orders": {"status": "shipped", "project": "Draft Orders", "eta": "Shipped"},
    
    # Checkout
    "checkout extensibility": {"status": "shipped", "project": "Checkout Extensibility", "eta": "Shipped"},
    "one page checkout": {"status": "in_progress", "project": "Checkout Optimization", "eta": "Q3 2026"},
    
    # POS / Retail
    "tap to pay": {"status": "shipped", "project": "Tap to Pay", "eta": "Shipped"},
    "bundles pos": {"status": "planned", "project": "POS Bundles Support", "eta": "Q4 2026"},
    "endless aisle": {"status": "in_progress", "project": "Endless Aisle", "eta": "Q2 2026"},
    
    # Markets / Expansion
    "markets pro": {"status": "shipped", "project": "Shopify Markets Pro", "eta": "Shipped"},
    "duties and taxes": {"status": "shipped", "project": "Markets Pro D&T", "eta": "Shipped"},
    
    # AI
    "shopify magic": {"status": "shipped", "project": "Shopify Magic", "eta": "Shipped"},
    "sidekick": {"status": "shipped", "project": "Sidekick AI", "eta": "Shipped"},
    
    # Subscriptions
    "native subscriptions": {"status": "in_progress", "project": "Native Subscriptions", "eta": "Q3 2026"},
    "subscription api": {"status": "shipped", "project": "Subscription APIs", "eta": "Shipped"},
    
    # Product
    "product bundles": {"status": "shipped", "project": "Bundles", "eta": "Shipped"},
    "combined listings": {"status": "shipped", "project": "Combined Listings", "eta": "Shipped"},
    
    # Order Management
    "split shipments": {"status": "shipped", "project": "Split Fulfillment", "eta": "Shipped"},
    "order routing": {"status": "in_progress", "project": "Smart Order Routing", "eta": "Q2 2026"},
    
    # Enterprise
    "hydrogen": {"status": "shipped", "project": "Hydrogen", "eta": "Shipped"},
    "headless": {"status": "shipped", "project": "Headless Commerce", "eta": "Shipped"},
}


def check_roadmap_overlap(feedback_text):
    feedback_lower = feedback_text.lower()
    matches = []
    for keyword, info in SHOPIFY_ROADMAP.items():
        if keyword in feedback_lower:
            matches.append({"keyword": keyword, "project": info["project"], "status": info["status"], "eta": info["eta"]})
    if not matches: return True, None
    risky = [m for m in matches if m["status"] in ["in_progress", "planned"]]
    return (False, risky) if risky else (True, matches)


def calculate_opportunity_score(record):
    score = 50
    try:
        revenue = float(record.get('revenue', 0) or 0)
        if revenue > 10_000_000_000: score += 20
        elif revenue > 1_000_000_000: score += 15
        elif revenue > 100_000_000: score += 10
        elif revenue > 10_000_000: score += 5
    except: pass
    
    category = record.get('feedback_category', '').lower()
    if 'product gap' in category or 'missing feature' in category: score += 15
    elif 'suggestion' in category or 'enhancement' in category: score += 10
    elif 'technical limitation' in category: score += 8
    
    area = record.get('product_area_primary', '').lower()
    if 'enterprise' in area: score += 10
    elif 'b2b' in area: score += 8
    elif 'plus' in area: score += 5
    
    if len(record.get('feedback', '')) > 500: score += 5
    elif len(record.get('feedback', '')) > 200: score += 3
    
    return min(100, score)


def categorize_opportunity_type(feedback_text):
    feedback_lower = feedback_text.lower()
    categories = []
    if any(w in feedback_lower for w in ['integrate', 'integration', 'connect', 'api', 'erp', 'crm', 'pim']): categories.append("Integration App")
    if any(w in feedback_lower for w in ['custom', 'bespoke', 'unique', 'specific workflow']): categories.append("Custom App")
    if any(w in feedback_lower for w in ['setup', 'configure', 'migration', 'implement']): categories.append("Services/Consulting")
    if any(w in feedback_lower for w in ['theme', 'design', 'storefront', 'ui', 'ux']): categories.append("Theme/Design")
    if any(w in feedback_lower for w in ['automate', 'automation', 'workflow', 'trigger']): categories.append("Automation/Workflow App")
    if not categories: categories.append("General App Opportunity")
    return categories


def extract_keywords(feedback_text):
    keywords_to_find = [
        'checkout', 'cart', 'inventory', 'fulfillment', 'shipping', 'payment',
        'subscription', 'bundle', 'discount', 'pricing', 'catalog', 'product',
        'order', 'customer', 'account', 'b2b', 'wholesale', 'pos', 'retail',
        'omnichannel', 'marketplace', 'multi-store', 'multi-location',
        'international', 'currency', 'tax', 'duties', 'localization',
        'api', 'integration', 'erp', 'crm', 'pim', 'wms', 'oms',
        'analytics', 'reporting', 'dashboard', 'insights',
        'loyalty', 'rewards', 'referral', 'marketing', 'email',
        'search', 'merchandising', 'recommendation', 'personalization',
        'returns', 'exchanges', 'warranty', 'support',
        'mobile', 'app', 'headless', 'hydrogen'
    ]
    feedback_lower = feedback_text.lower()
    return [kw for kw in keywords_to_find if kw in feedback_lower][:5]


def analyze_feedback(feedback_data):
    enriched = []
    for record in feedback_data:
        feedback_text = record.get('feedback', '')
        score = calculate_opportunity_score(record)
        is_safe, roadmap_info = check_roadmap_overlap(feedback_text)
        opp_types = categorize_opportunity_type(feedback_text)
        keywords = extract_keywords(feedback_text)
        
        enriched.append({
            **record,
            'opportunity_score': score,
            'safe_to_build': is_safe,
            'roadmap_overlap': roadmap_info,
            'opportunity_types': opp_types,
            'keywords': keywords,
            'priority': 'High' if score >= 75 else ('Medium' if score >= 50 else 'Low')
        })
    enriched.sort(key=lambda x: x['opportunity_score'], reverse=True)
    return enriched


def main():
    print("=" * 60)
    print("AI Feedback Analyzer - Partner Opportunity Scoring")
    print("=" * 60)
    
    data_path = Path(__file__).parent.parent / 'data' / 'all_feedback_latest.json'
    if not data_path.exists():
        print("No feedback data found. Run import_all_reports.py first.")
        return
    
    with open(data_path, 'r') as f: data = json.load(f)
    feedback = data.get('feedback', [])
    print(f"\nAnalyzing {len(feedback)} feedback records...")
    
    enriched = analyze_feedback(feedback)
    safe_count = sum(1 for r in enriched if r['safe_to_build'])
    risky_count = len(enriched) - safe_count
    high_priority = sum(1 for r in enriched if r['priority'] == 'High')
    
    print(f"\nResults:")
    print(f"   Safe to Build: {safe_count}")
    print(f"   Roadmap Overlap: {risky_count}")
    print(f"   High Priority: {high_priority}")
    
    print(f"\nTop 5 Partner Opportunities:")
    print("-" * 60)
    for i, record in enumerate(enriched[:5]):
        safe_icon = "✅" if record['safe_to_build'] else "⚠️"
        print(f"{i+1}. [{record['opportunity_score']}/100] {safe_icon} {record.get('account_name', 'Unknown')}")
        print(f"   Area: {record.get('product_area_primary', 'N/A')}")
        print(f"   Types: {', '.join(record['opportunity_types'])}")
    
    output_path = Path(__file__).parent.parent / 'data' / 'enriched_feedback.json'
    output_data = {
        **data,
        'feedback': enriched,
        'analysis': {
            'safe_to_build_count': safe_count,
            'roadmap_overlap_count': risky_count,
            'high_priority_count': high_priority,
            'total_analyzed': len(enriched)
        }
    }
    with open(output_path, 'w') as f: json.dump(output_data, f, indent=2)
    print(f"\nSaved enriched data to: {output_path}")
    return enriched


if __name__ == "__main__":
    main()
