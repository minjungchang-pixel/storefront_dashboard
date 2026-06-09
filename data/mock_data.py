import math
from datetime import date, timedelta

# ─── Ethnicity ────────────────────────────────────────────────────────────────

ETHNICITIES = ["Total", "Chinese", "Vietnamese", "Korean", "Japanese", "Filipino", "Indian"]

ETHNICITY_SCALES = {
    "Total":      {"volume": 4.00, "ctr": 1.00, "cvr": 1.00, "revenue": 4.00, "openRate": 1.00},
    "Chinese":    {"volume": 1.00, "ctr": 1.00, "cvr": 1.00, "revenue": 1.00, "openRate": 1.00},
    "Vietnamese": {"volume": 0.72, "ctr": 0.94, "cvr": 0.91, "revenue": 0.68, "openRate": 0.96},
    "Korean":     {"volume": 0.58, "ctr": 1.06, "cvr": 0.87, "revenue": 0.55, "openRate": 1.04},
    "Japanese":   {"volume": 0.48, "ctr": 0.98, "cvr": 0.93, "revenue": 0.46, "openRate": 1.02},
    "Filipino":   {"volume": 0.42, "ctr": 0.89, "cvr": 0.82, "revenue": 0.38, "openRate": 0.94},
    "Indian":     {"volume": 0.35, "ctr": 0.96, "cvr": 0.88, "revenue": 0.32, "openRate": 0.98},
}

# ─── Regions & Categories ─────────────────────────────────────────────────────

SALES_REGIONS = ["New York", "SF Bay Area", "LA", "Chicago", "Tampa", "Houston", "Seattle"]

PRODUCT_CATEGORIES = ["Snacks", "Beverages", "Frozen", "Produce", "Pantry", "Meat & Seafood", "Dairy"]

STOREFRONT_CATEGORIES = [
    "Meat & Seafood", "Frozen", "Snacks", "Beverages", "Vegetables",
    "Fruits", "Kimchi & Banchan", "Dairy & Soy", "Ramyun", "Pantry", "Bakery",
]

# ─── Storefronts ──────────────────────────────────────────────────────────────

STOREFRONTS = [
    {"id": "sf-1", "name": "K-Snacks Corner",       "category": "Snacks",    "status": "active", "lastUpdated": "2026-05-13", "description": "Popular Korean snacks, chips, and sweet treats"},
    {"id": "sf-2", "name": "Asian Beverages Hub",    "category": "Beverages", "status": "active", "lastUpdated": "2026-05-12", "description": "Teas, juices, and specialty drinks from across Asia"},
    {"id": "sf-3", "name": "Frozen Delights",        "category": "Frozen",    "status": "paused", "lastUpdated": "2026-05-10", "description": "Dumplings, mochi ice cream, and frozen specialty items"},
    {"id": "sf-4", "name": "Fresh Produce Market",   "category": "Produce",   "status": "active", "lastUpdated": "2026-05-14", "description": "Fresh Asian vegetables, herbs, and seasonal fruits"},
    {"id": "sf-5", "name": "Pantry Essentials",      "category": "Pantry",    "status": "active", "lastUpdated": "2026-05-11", "description": "Sauces, seasonings, rice, and pantry staples"},
]

# ─── Helpers ──────────────────────────────────────────────────────────────────

def _seeded_rand(seed: int) -> float:
    """Deterministic pseudo-random matching TypeScript seededRand."""
    x = math.sin(seed + 1) * 10000
    return x - math.floor(x)

# ─── Daily Metrics ────────────────────────────────────────────────────────────

_STOREFRONT_CONFIG = {
    "sf-1": {"baseImpressions": 14200, "baseCtr": 5.2, "baseCvr": 3.1, "baseRevenue": 3800},
    "sf-2": {"baseImpressions":  9800, "baseCtr": 3.9, "baseCvr": 2.4, "baseRevenue": 2600},
    "sf-3": {"baseImpressions":  7400, "baseCtr": 4.8, "baseCvr": 2.8, "baseRevenue": 2200},
    "sf-4": {"baseImpressions": 11600, "baseCtr": 3.4, "baseCvr": 2.0, "baseRevenue": 1950},
    "sf-5": {"baseImpressions":  8900, "baseCtr": 4.3, "baseCvr": 2.6, "baseRevenue": 2450},
}

def _generate_daily_metrics():
    metrics = []
    end_date = date(2026, 5, 14)
    sf_ids = list(_STOREFRONT_CONFIG.keys())

    for day in range(89, -1, -1):
        d = end_date - timedelta(days=day)
        date_str = d.isoformat()
        dow = d.weekday()  # 0=Mon, 6=Sun
        weekend_boost = 1.18 if dow >= 5 else 1.0
        trend_factor = 1 + (89 - day) * 0.0018

        for sf_idx, sf_id in enumerate(sf_ids):
            cfg = _STOREFRONT_CONFIG[sf_id]
            seed = day * 500 + sf_idx * 7919

            imp_variance = 0.72 + _seeded_rand(seed) * 0.56
            impressions = round(cfg["baseImpressions"] * imp_variance * weekend_boost * trend_factor)

            ctr_variance = 0.78 + _seeded_rand(seed + 1) * 0.44
            ctr = min(14.0, round(cfg["baseCtr"] * ctr_variance, 2))
            clicks = round(impressions * ctr / 100)

            cvr_variance = 0.78 + _seeded_rand(seed + 2) * 0.44
            cvr = min(9.0, round(cfg["baseCvr"] * cvr_variance, 2))
            conversions = round(clicks * cvr / 100)

            rev_variance = 0.72 + _seeded_rand(seed + 3) * 0.56
            revenue = round(cfg["baseRevenue"] * rev_variance * weekend_boost * trend_factor)

            metrics.append({
                "date": date_str, "storefrontId": sf_id,
                "impressions": impressions, "clicks": clicks, "ctr": ctr,
                "conversions": conversions, "cvr": cvr, "revenue": revenue,
            })
    return metrics

DAILY_METRICS = _generate_daily_metrics()

# ─── Banners ──────────────────────────────────────────────────────────────────

BANNERS = [
    {"id": "b-1",  "name": "New Arrival: Buldak Ramen Bundle",  "storefrontId": "sf-1", "storefrontName": "K-Snacks Corner",      "impressions": 18420, "clicks": 1692, "ctr": 9.19, "position": 1},
    {"id": "b-2",  "name": "Summer Barley Tea Sale",             "storefrontId": "sf-2", "storefrontName": "Asian Beverages Hub",   "impressions": 12350, "clicks":  864, "ctr": 6.99, "position": 2},
    {"id": "b-3",  "name": "Frozen Dumpling Fiesta",             "storefrontId": "sf-3", "storefrontName": "Frozen Delights",       "impressions":  9870, "clicks":  553, "ctr": 5.60, "position": 1},
    {"id": "b-4",  "name": "Korean Veggie Bundle",               "storefrontId": "sf-4", "storefrontName": "Fresh Produce Market",  "impressions": 14200, "clicks":  724, "ctr": 5.10, "position": 3},
    {"id": "b-5",  "name": "Doenjang & Gochujang Set",           "storefrontId": "sf-5", "storefrontName": "Pantry Essentials",     "impressions": 11500, "clicks":  805, "ctr": 7.00, "position": 2},
    {"id": "b-6",  "name": "Lotte Choco Pie Deal",               "storefrontId": "sf-1", "storefrontName": "K-Snacks Corner",      "impressions": 16800, "clicks":  806, "ctr": 4.80, "position": 3},
    {"id": "b-7",  "name": "Yakult Multi-Pack Offer",            "storefrontId": "sf-2", "storefrontName": "Asian Beverages Hub",   "impressions": 10200, "clicks":  938, "ctr": 9.20, "position": 1},
    {"id": "b-8",  "name": "Mochi Ice Cream Assortment",         "storefrontId": "sf-3", "storefrontName": "Frozen Delights",       "impressions": 13500, "clicks":  729, "ctr": 5.40, "position": 4},
    {"id": "b-9",  "name": "Premium Ginseng Roots",              "storefrontId": "sf-4", "storefrontName": "Fresh Produce Market",  "impressions":  7800, "clicks":  671, "ctr": 8.60, "position": 5},
    {"id": "b-10", "name": "Sesame Oil Family Pack",             "storefrontId": "sf-5", "storefrontName": "Pantry Essentials",     "impressions":  9300, "clicks":  512, "ctr": 5.50, "position": 3},
]

# ─── Storefront Management Items ──────────────────────────────────────────────

CAROUSEL_ITEMS = [
    {"id": "dc-1", "name": "Flash Sale: 20% Off Everything",  "position": 1, "impressions": 42500, "clicks": 3825, "ctr": 9.00},
    {"id": "dc-2", "name": "New Arrivals This Week",           "position": 2, "impressions": 38200, "clicks": 2674, "ctr": 7.00},
    {"id": "dc-3", "name": "Free Delivery Weekend",            "position": 3, "impressions": 35100, "clicks": 2106, "ctr": 6.00},
    {"id": "dc-4", "name": "Member Exclusive: Double Points",  "position": 4, "impressions": 29800, "clicks": 1788, "ctr": 6.00},
    {"id": "dc-5", "name": "Summer Snack Box Launch",          "position": 5, "impressions": 26400, "clicks": 1584, "ctr": 6.00},
]

PORTAL_TOP_ITEMS = [
    {"id": "pt-1", "name": "Asian Kitchen Essentials",   "position": 1, "impressions": 31200, "clicks": 2808, "ctr": 9.00},
    {"id": "pt-2", "name": "Top Seller: Buldak Bundle",  "position": 2, "impressions": 28500, "clicks": 2280, "ctr": 8.00},
    {"id": "pt-3", "name": "Fresh Seafood Drop",         "position": 3, "impressions": 24800, "clicks": 1736, "ctr": 7.00},
    {"id": "pt-4", "name": "Weekend Flash Sale",         "position": 4, "impressions": 22100, "clicks": 1327, "ctr": 6.00},
    {"id": "pt-5", "name": "Lunar New Year Special",     "position": 5, "impressions": 19600, "clicks":  980, "ctr": 5.00},
]

POPUP_ITEMS = [
    {"id": "pu-1", "name": "Summer Pop-up Sale",           "position": 1, "impressions": 28400, "clicks": 2556, "ctr": 9.00},
    {"id": "pu-2", "name": "New User Welcome Pop-up",      "position": 2, "impressions": 24600, "clicks": 1968, "ctr": 8.00},
    {"id": "pu-3", "name": "Flash Deal: Boba Bundle",      "position": 3, "impressions": 21800, "clicks": 1526, "ctr": 7.00},
    {"id": "pu-4", "name": "Weekend Only: Free Topping",   "position": 4, "impressions": 18200, "clicks": 1092, "ctr": 6.00},
    {"id": "pu-5", "name": "Member Appreciation Pop-up",   "position": 5, "impressions": 15600, "clicks":  780, "ctr": 5.00},
]

ICON_ITEMS = [
    {"id": "ic-1", "name": "K-Beauty Picks",    "position": 1, "impressions": 18400, "clicks": 1288, "ctr": 7.00},
    {"id": "ic-2", "name": "Daily Deals",       "position": 2, "impressions": 17200, "clicks": 1204, "ctr": 7.00},
    {"id": "ic-3", "name": "Frozen Must-Haves", "position": 3, "impressions": 15800, "clicks": 1106, "ctr": 7.00},
    {"id": "ic-4", "name": "Pantry Staples",    "position": 4, "impressions": 14200, "clicks":  852, "ctr": 6.00},
    {"id": "ic-5", "name": "Beverage Bar",      "position": 5, "impressions": 12600, "clicks":  756, "ctr": 6.00},
]

EDITOR_PICK_ITEMS = [
    {"id": "ep-1", "name": "Editor's Top 5: Korean Ramen",  "position": 1, "impressions": 22800, "clicks": 2280, "ctr": 10.00},
    {"id": "ep-2", "name": "This Week's Must-Tries",         "position": 2, "impressions": 19500, "clicks": 1560, "ctr":  8.00},
    {"id": "ep-3", "name": "Staff Favorite: Frozen Snacks",  "position": 3, "impressions": 17200, "clicks": 1204, "ctr":  7.00},
    {"id": "ep-4", "name": "Spring Produce Picks",           "position": 4, "impressions": 15600, "clicks":  936, "ctr":  6.00},
    {"id": "ep-5", "name": "Health Snack Spotlight",         "position": 5, "impressions": 13800, "clicks":  690, "ctr":  5.00},
]

SUBCATEGORY_ITEMS = [
    {"id": "sc-1", "name": "Korean Snacks",          "position": 1, "impressions": 24600, "clicks": 2214, "ctr": 9.00},
    {"id": "sc-2", "name": "Asian Beverages",         "position": 2, "impressions": 21400, "clicks": 1712, "ctr": 8.00},
    {"id": "sc-3", "name": "Frozen Meals",            "position": 3, "impressions": 18800, "clicks": 1316, "ctr": 7.00},
    {"id": "sc-4", "name": "Fresh Produce",           "position": 4, "impressions": 16200, "clicks":  972, "ctr": 6.00},
    {"id": "sc-5", "name": "Pantry & Condiments",     "position": 5, "impressions": 14600, "clicks":  730, "ctr": 5.00},
]

# ─── Email Campaigns ──────────────────────────────────────────────────────────

EMAIL_CAMPAIGNS = [
    {"id": "em-n1",   "name": "Welcome to Sayweee!",              "segment": "new",          "sentDate": "2026-05-12", "recipients":  45200, "openRate": 41.2, "ctr": 12.4, "conversionRate": 4.8},
    {"id": "em-n2",   "name": "Your First Order Awaits",           "segment": "new",          "sentDate": "2026-05-05", "recipients":  38700, "openRate": 38.6, "ctr": 10.8, "conversionRate": 4.2},
    {"id": "em-n3",   "name": "New Member Exclusive Deals",        "segment": "new",          "sentDate": "2026-04-28", "recipients":  31200, "openRate": 35.4, "ctr":  9.6, "conversionRate": 3.8},
    {"id": "em-n4",   "name": "Top Picks Just for You",            "segment": "new",          "sentDate": "2026-04-21", "recipients":  28900, "openRate": 33.1, "ctr":  8.9, "conversionRate": 3.4},
    {"id": "em-n5",   "name": "Complete Your First Order",         "segment": "new",          "sentDate": "2026-04-14", "recipients":  24600, "openRate": 30.8, "ctr":  8.2, "conversionRate": 3.1},
    {"id": "em-aa1",  "name": "Flash Sale Friday",                 "segment": "active_all",   "sentDate": "2026-05-10", "recipients":  92400, "openRate": 28.4, "ctr":  9.2, "conversionRate": 5.1},
    {"id": "em-aa2",  "name": "Weekly Fresh Picks",                "segment": "active_all",   "sentDate": "2026-05-03", "recipients":  88600, "openRate": 24.6, "ctr":  7.8, "conversionRate": 4.3},
    {"id": "em-aa3",  "name": "Double Points Weekend",             "segment": "active_all",   "sentDate": "2026-04-26", "recipients":  85200, "openRate": 26.8, "ctr":  8.6, "conversionRate": 4.9},
    {"id": "em-aa4",  "name": "New Arrivals This Week",            "segment": "active_all",   "sentDate": "2026-04-19", "recipients":  79800, "openRate": 22.4, "ctr":  6.9, "conversionRate": 3.8},
    {"id": "em-aa5",  "name": "Summer Savings Event",              "segment": "active_all",   "sentDate": "2026-04-12", "recipients":  74300, "openRate": 21.2, "ctr":  6.4, "conversionRate": 3.5},
    {"id": "em-12-1", "name": "Come Back for More!",               "segment": "active_1to2",  "sentDate": "2026-05-08", "recipients":  48200, "openRate": 25.6, "ctr":  7.8, "conversionRate": 4.2},
    {"id": "em-12-2", "name": "Reorder Your Favorites",            "segment": "active_1to2",  "sentDate": "2026-05-01", "recipients":  44800, "openRate": 23.4, "ctr":  6.9, "conversionRate": 3.8},
    {"id": "em-12-3", "name": "Exclusive Member Offer",            "segment": "active_1to2",  "sentDate": "2026-04-24", "recipients":  41300, "openRate": 21.8, "ctr":  6.4, "conversionRate": 3.4},
    {"id": "em-12-4", "name": "Based on Your Last Purchase",       "segment": "active_1to2",  "sentDate": "2026-04-17", "recipients":  38900, "openRate": 20.6, "ctr":  5.9, "conversionRate": 3.1},
    {"id": "em-12-5", "name": "New Deals Just for You",            "segment": "active_1to2",  "sentDate": "2026-04-10", "recipients":  35600, "openRate": 19.4, "ctr":  5.4, "conversionRate": 2.8},
    {"id": "em-3p1",  "name": "Loyal Member VIP Sale",             "segment": "active_3plus", "sentDate": "2026-05-09", "recipients":  28400, "openRate": 34.2, "ctr": 11.6, "conversionRate": 6.4},
    {"id": "em-3p2",  "name": "Early Access: Weekend Flash Sale",  "segment": "active_3plus", "sentDate": "2026-05-02", "recipients":  26800, "openRate": 31.8, "ctr": 10.4, "conversionRate": 5.9},
    {"id": "em-3p3",  "name": "Your Personalized Weekly Deals",    "segment": "active_3plus", "sentDate": "2026-04-25", "recipients":  24600, "openRate": 29.6, "ctr":  9.2, "conversionRate": 5.2},
    {"id": "em-3p4",  "name": "Reward Points Balance Update",      "segment": "active_3plus", "sentDate": "2026-04-18", "recipients":  22800, "openRate": 27.4, "ctr":  8.4, "conversionRate": 4.8},
    {"id": "em-3p5",  "name": "Premium Member Exclusive",          "segment": "active_3plus", "sentDate": "2026-04-11", "recipients":  21200, "openRate": 25.2, "ctr":  7.8, "conversionRate": 4.4},
    {"id": "em-d1",   "name": "We Miss You!",                      "segment": "dormant",      "sentDate": "2026-05-11", "recipients":  62400, "openRate": 18.6, "ctr":  5.4, "conversionRate": 2.2},
    {"id": "em-d2",   "name": "It's Been a While—Here's 15% Off", "segment": "dormant",      "sentDate": "2026-05-04", "recipients":  58800, "openRate": 21.2, "ctr":  6.8, "conversionRate": 2.8},
    {"id": "em-d3",   "name": "Your Favorites Are Back in Stock",  "segment": "dormant",      "sentDate": "2026-04-27", "recipients":  54200, "openRate": 17.4, "ctr":  4.8, "conversionRate": 1.9},
    {"id": "em-d4",   "name": "Don't Let Your Points Expire",      "segment": "dormant",      "sentDate": "2026-04-20", "recipients":  49800, "openRate": 22.8, "ctr":  7.2, "conversionRate": 3.1},
    {"id": "em-d5",   "name": "Special Comeback Offer",            "segment": "dormant",      "sentDate": "2026-04-13", "recipients":  45600, "openRate": 19.4, "ctr":  5.9, "conversionRate": 2.5},
]

# ─── App Push Campaigns ───────────────────────────────────────────────────────

APP_PUSH_CAMPAIGNS = [
    {"id": "push-n1", "name": "Welcome! Browse Today's Deals",      "segment": "new",     "sentDate": "2026-05-13", "recipients": 42800, "openRate": 35.4, "ctr": 14.2, "conversionRate": 5.8},
    {"id": "push-n2", "name": "Your Account Is Ready",              "segment": "new",     "sentDate": "2026-05-06", "recipients": 38400, "openRate": 32.6, "ctr": 12.8, "conversionRate": 5.2},
    {"id": "push-n3", "name": "First Order: Free Delivery",         "segment": "new",     "sentDate": "2026-04-29", "recipients": 34600, "openRate": 29.8, "ctr": 11.4, "conversionRate": 4.8},
    {"id": "push-n4", "name": "Discover What's Popular",            "segment": "new",     "sentDate": "2026-04-22", "recipients": 30200, "openRate": 27.4, "ctr": 10.2, "conversionRate": 4.2},
    {"id": "push-n5", "name": "New User Bonus Inside",              "segment": "new",     "sentDate": "2026-04-15", "recipients": 26800, "openRate": 25.2, "ctr":  9.4, "conversionRate": 3.8},
    {"id": "push-a1", "name": "Flash Sale Starts Now!",             "segment": "active",  "sentDate": "2026-05-11", "recipients": 88600, "openRate": 31.4, "ctr": 12.8, "conversionRate": 5.6},
    {"id": "push-a2", "name": "Cart Items Are Almost Gone",         "segment": "active",  "sentDate": "2026-05-04", "recipients": 82400, "openRate": 28.6, "ctr": 10.4, "conversionRate": 4.9},
    {"id": "push-a3", "name": "New Arrivals: Asian Grocery Faves",  "segment": "active",  "sentDate": "2026-04-27", "recipients": 76800, "openRate": 24.2, "ctr":  8.6, "conversionRate": 4.1},
    {"id": "push-a4", "name": "Weekend Special: 20% Off Seafood",   "segment": "active",  "sentDate": "2026-04-20", "recipients": 72400, "openRate": 22.8, "ctr":  7.8, "conversionRate": 3.8},
    {"id": "push-a5", "name": "Order Now, Deliver Tomorrow",        "segment": "active",  "sentDate": "2026-04-13", "recipients": 68200, "openRate": 21.4, "ctr":  6.9, "conversionRate": 3.4},
    {"id": "push-d1", "name": "We Miss You!",                       "segment": "dormant", "sentDate": "2026-05-12", "recipients": 58400, "openRate": 16.8, "ctr":  6.2, "conversionRate": 2.4},
    {"id": "push-d2", "name": "Points Expiring Soon",               "segment": "dormant", "sentDate": "2026-05-05", "recipients": 54200, "openRate": 19.4, "ctr":  7.8, "conversionRate": 2.9},
    {"id": "push-d3", "name": "New Products You'll Love",           "segment": "dormant", "sentDate": "2026-04-28", "recipients": 49800, "openRate": 15.6, "ctr":  5.4, "conversionRate": 2.1},
    {"id": "push-d4", "name": "Exclusive Deal Just for You",        "segment": "dormant", "sentDate": "2026-04-21", "recipients": 46200, "openRate": 17.8, "ctr":  6.8, "conversionRate": 2.6},
    {"id": "push-d5", "name": "Back in Stock: Your Favorites",      "segment": "dormant", "sentDate": "2026-04-14", "recipients": 42600, "openRate": 14.4, "ctr":  4.8, "conversionRate": 1.8},
]

# ─── Campaign Daily Metrics ───────────────────────────────────────────────────

_CAMPAIGN_BASE_RATES = {
    "email-new":          {"openRate": 36.0, "ctr": 10.2, "convRate": 4.0},
    "email-active_all":   {"openRate": 24.7, "ctr":  7.8, "convRate": 4.3},
    "email-active_1to2":  {"openRate": 22.2, "ctr":  6.5, "convRate": 3.5},
    "email-active_3plus": {"openRate": 29.6, "ctr":  9.5, "convRate": 5.3},
    "email-dormant":      {"openRate": 19.9, "ctr":  6.0, "convRate": 2.5},
    "push-new":           {"openRate": 30.1, "ctr": 11.6, "convRate": 4.8},
    "push-active":        {"openRate": 25.7, "ctr":  9.3, "convRate": 4.4},
    "push-dormant":       {"openRate": 16.8, "ctr":  6.2, "convRate": 2.4},
}

def _generate_campaign_daily_metrics():
    metrics = []
    end_date = date(2026, 5, 14)
    for key_idx, (key, base) in enumerate(_CAMPAIGN_BASE_RATES.items()):
        dash_idx = key.index("-")
        channel = key[:dash_idx]
        segment = key[dash_idx + 1:]
        for day in range(29, -1, -1):
            d = end_date - timedelta(days=day)
            date_str = d.isoformat()
            seed = day * 31 + key_idx * 97
            metrics.append({
                "date": date_str,
                "channel": channel,
                "segment": segment,
                "openRate":       round(base["openRate"]  * (0.82 + _seeded_rand(seed)     * 0.36), 2),
                "ctr":            round(base["ctr"]       * (0.82 + _seeded_rand(seed + 1) * 0.36), 2),
                "conversionRate": round(base["convRate"]  * (0.80 + _seeded_rand(seed + 2) * 0.40), 2),
            })
    return metrics

CAMPAIGN_DAILY_METRICS = _generate_campaign_daily_metrics()

# ─── Booking Alerts ───────────────────────────────────────────────────────────

BOOKING_ALERTS = [
    {"id": "alert-1", "timestamp": "2026-05-15 14:32", "region": "SF Bay Area", "ethnicity": "Chinese",    "category": "Frozen",         "bookingChange": -25.3, "currentBookings":  342, "previousBookings":  458, "severity": "critical"},
    {"id": "alert-2", "timestamp": "2026-05-15 13:48", "region": "New York",    "ethnicity": "Korean",     "category": "Snacks",         "bookingChange": -22.1, "currentBookings":  289, "previousBookings":  371, "severity": "critical"},
    {"id": "alert-6", "timestamp": "2026-05-15 09:45", "region": "Tampa",       "ethnicity": "Chinese",    "category": "Meat & Seafood", "bookingChange": -28.7, "currentBookings":   87, "previousBookings":  122, "severity": "critical"},
    {"id": "alert-3", "timestamp": "2026-05-15 12:15", "region": "LA",          "ethnicity": "Vietnamese", "category": "Beverages",      "bookingChange": -14.8, "currentBookings":  412, "previousBookings":  483, "severity": "warning"},
    {"id": "alert-4", "timestamp": "2026-05-15 11:32", "region": "Chicago",     "ethnicity": "Indian",     "category": "Pantry",         "bookingChange": -18.5, "currentBookings":  156, "previousBookings":  191, "severity": "warning"},
    {"id": "alert-5", "timestamp": "2026-05-15 10:20", "region": "Houston",     "ethnicity": "Filipino",   "category": "Produce",        "bookingChange": -11.2, "currentBookings":  198, "previousBookings":  223, "severity": "warning"},
    {"id": "alert-7", "timestamp": "2026-05-15 08:30", "region": "Seattle",     "ethnicity": "Japanese",   "category": "Dairy",          "bookingChange":   3.2, "currentBookings":  245, "previousBookings":  237, "severity": "normal"},
    {"id": "alert-8", "timestamp": "2026-05-15 07:55", "region": "Seattle",     "ethnicity": "Korean",     "category": "Pantry",         "bookingChange":   5.8, "currentBookings":  318, "previousBookings":  301, "severity": "normal"},
]

# ─── Region × Category × Ethnicity Sales ─────────────────────────────────────

def _generate_region_category_sales():
    regions     = SALES_REGIONS
    ethnicities = ["Chinese", "Vietnamese", "Korean", "Japanese", "Filipino", "Indian"]
    categories  = STOREFRONT_CATEGORIES
    base_sales  = {
        "Meat & Seafood": 6200, "Frozen": 4100, "Snacks": 3800, "Beverages": 3400,
        "Vegetables": 2800, "Fruits": 2400, "Kimchi & Banchan": 2100,
        "Dairy & Soy": 1600, "Ramyun": 2200, "Pantry": 2600, "Bakery": 1400,
    }
    region_mult = {"New York": 1.4, "SF Bay Area": 1.2, "LA": 1.6, "Chicago": 0.9,
                   "Tampa": 0.5, "Houston": 0.7, "Seattle": 0.8}
    eth_mult    = {"Chinese": 1.0, "Vietnamese": 0.72, "Korean": 0.58,
                   "Japanese": 0.48, "Filipino": 0.42, "Indian": 0.35}
    avg_order_value = {
        "Meat & Seafood": 42, "Frozen": 28, "Snacks": 18, "Beverages": 22,
        "Vegetables": 16, "Fruits": 18, "Kimchi & Banchan": 24, "Dairy & Soy": 20,
        "Ramyun": 20, "Pantry": 22, "Bakery": 16,
    }
    anchors = {
        "SF Bay Area|Chinese|Frozen":       -25.3,
        "New York|Korean|Snacks":           -22.1,
        "Tampa|Chinese|Meat & Seafood":     -28.7,
        "LA|Vietnamese|Beverages":          -14.8,
        "Chicago|Indian|Pantry":            -18.5,
        "Houston|Filipino|Vegetables":      -11.2,
        "Seattle|Japanese|Dairy & Soy":       3.2,
        "Seattle|Korean|Pantry":              5.8,
    }
    results = []
    for r_idx, region in enumerate(regions):
        for e_idx, eth in enumerate(ethnicities):
            for c_idx, cat in enumerate(categories):
                s = r_idx * 1000 + e_idx * 100 + c_idx * 10
                key = f"{region}|{eth}|{cat}"
                sales_change = anchors.get(key, round(_seeded_rand(s) * 40 - 22, 1))
                prev_base = round(
                    base_sales.get(cat, 1000) * region_mult[region] * eth_mult[eth]
                    * (0.85 + _seeded_rand(s + 1) * 0.3)
                )
                current_sales  = round(prev_base * (1 + sales_change / 100))
                previous_sales = prev_base
                aov            = avg_order_value.get(cat, 20)
                bookings       = round(current_sales  / aov)
                prev_bookings  = round(previous_sales / aov)
                booking_change = round((bookings - prev_bookings) / prev_bookings * 100, 1) if prev_bookings > 0 else 0
                results.append({
                    "region": region, "ethnicity": eth, "category": cat,
                    "currentSales": current_sales, "previousSales": previous_sales,
                    "salesChange": sales_change, "bookings": bookings, "bookingChange": booking_change,
                })
    return results

REGION_CATEGORY_SALES = _generate_region_category_sales()

# ─── Storefront Element Details ───────────────────────────────────────────────

STOREFRONT_ELEMENT_DETAILS = [
    # SF Bay Area · Chinese
    {"region": "SF Bay Area", "ethnicity": "Chinese", "elementType": "Carousel Banner",      "elementName": "Memorial Day Deals",         "impressions": 32400, "clicks": 2010, "ctr": 6.2, "ctrChange": -18.4, "bookings": 124, "bookingChange": -25.3},
    {"region": "SF Bay Area", "ethnicity": "Chinese", "elementType": "Carousel Banner",      "elementName": "Hot Deals - Score BIG",      "impressions": 28600, "clicks": 1574, "ctr": 5.5, "ctrChange": -22.1, "bookings":  98, "bookingChange": -19.6},
    {"region": "SF Bay Area", "ethnicity": "Chinese", "elementType": "Portal Banner",        "elementName": "Melon Mood Summer Special",  "impressions": 24200, "clicks": 1452, "ctr": 6.0, "ctrChange": -14.8, "bookings":  87, "bookingChange": -18.6},
    {"region": "SF Bay Area", "ethnicity": "Chinese", "elementType": "Portal Banner",        "elementName": "Cold Noodles Festival",      "impressions": 21800, "clicks": 1178, "ctr": 5.4, "ctrChange": -16.2, "bookings":  76, "bookingChange": -22.4},
    {"region": "SF Bay Area", "ethnicity": "Chinese", "elementType": "Editor's Pick",        "elementName": "Marinated Beef Short Rib",   "impressions": 18400, "clicks": 1288, "ctr": 7.0, "ctrChange": -12.6, "bookings":  68, "bookingChange": -16.8},
    {"region": "SF Bay Area", "ethnicity": "Chinese", "elementType": "Editor's Pick",        "elementName": "Wagyu Beef Sliced",          "impressions": 16200, "clicks": 1069, "ctr": 6.6, "ctrChange": -19.2, "bookings":  54, "bookingChange": -28.4},
    {"region": "SF Bay Area", "ethnicity": "Chinese", "elementType": "Category Icon",        "elementName": "Frozen",                     "impressions": 42600, "clicks": 2130, "ctr": 5.0, "ctrChange": -28.6, "bookings": 142, "bookingChange": -31.2},
    {"region": "SF Bay Area", "ethnicity": "Chinese", "elementType": "Category Icon",        "elementName": "Meat & Seafood",             "impressions": 38400, "clicks": 1958, "ctr": 5.1, "ctrChange": -15.4, "bookings": 118, "bookingChange": -18.8},
    {"region": "SF Bay Area", "ethnicity": "Chinese", "elementType": "Sub-category Section", "elementName": "Lightning Deals",            "impressions": 28800, "clicks": 1440, "ctr": 5.0, "ctrChange": -21.4, "bookings":  92, "bookingChange": -24.6},
    {"region": "SF Bay Area", "ethnicity": "Chinese", "elementType": "Sub-category Section", "elementName": "New Arrivals",               "impressions": 24400, "clicks": 1098, "ctr": 4.5, "ctrChange": -18.8, "bookings":  74, "bookingChange": -22.8},
    {"region": "SF Bay Area", "ethnicity": "Chinese", "elementType": "Pop-up Banner",        "elementName": "Flash Sale Pop-up",          "impressions": 18600, "clicks": 1116, "ctr": 6.0, "ctrChange": -12.8, "bookings":  64, "bookingChange": -16.2},
    {"region": "SF Bay Area", "ethnicity": "Chinese", "elementType": "Pop-up Banner",        "elementName": "New User Welcome Coupon",    "impressions": 15400, "clicks":  847, "ctr": 5.5, "ctrChange":  -9.6, "bookings":  48, "bookingChange": -12.4},
    # New York · Korean
    {"region": "New York",    "ethnicity": "Korean",  "elementType": "Carousel Banner",      "elementName": "Hot Deals - Score BIG",      "impressions": 28400, "clicks": 1562, "ctr": 5.5, "ctrChange": -24.6, "bookings": 112, "bookingChange": -31.4},
    {"region": "New York",    "ethnicity": "Korean",  "elementType": "Carousel Banner",      "elementName": "Memorial Day Deals",         "impressions": 24800, "clicks": 1488, "ctr": 6.0, "ctrChange": -18.6, "bookings":  88, "bookingChange": -20.4},
    {"region": "New York",    "ethnicity": "Korean",  "elementType": "Portal Banner",        "elementName": "Weekly Fresh Picks",         "impressions": 22600, "clicks": 1243, "ctr": 5.5, "ctrChange": -16.4, "bookings":  76, "bookingChange": -18.8},
    {"region": "New York",    "ethnicity": "Korean",  "elementType": "Editor's Pick",        "elementName": "Buldak Ramen Bundle",        "impressions": 19400, "clicks": 1358, "ctr": 7.0, "ctrChange": -14.2, "bookings":  82, "bookingChange": -16.6},
    {"region": "New York",    "ethnicity": "Korean",  "elementType": "Editor's Pick",        "elementName": "Seasoned Pollock Roe",       "impressions": 16800, "clicks": 1075, "ctr": 6.4, "ctrChange": -22.8, "bookings":  64, "bookingChange": -26.4},
    {"region": "New York",    "ethnicity": "Korean",  "elementType": "Category Icon",        "elementName": "Snacks",                     "impressions": 38200, "clicks": 1948, "ctr": 5.1, "ctrChange": -26.4, "bookings": 128, "bookingChange": -32.8},
    {"region": "New York",    "ethnicity": "Korean",  "elementType": "Category Icon",        "elementName": "Ramyun",                     "impressions": 32600, "clicks": 1793, "ctr": 5.5, "ctrChange": -18.4, "bookings":  96, "bookingChange": -22.1},
    {"region": "New York",    "ethnicity": "Korean",  "elementType": "Sub-category Section", "elementName": "Bestsellers",                "impressions": 26400, "clicks": 1320, "ctr": 5.0, "ctrChange": -20.2, "bookings":  84, "bookingChange": -24.8},
    {"region": "New York",    "ethnicity": "Korean",  "elementType": "Sub-category Section", "elementName": "Top Charts",                 "impressions": 22800, "clicks": 1140, "ctr": 5.0, "ctrChange": -16.8, "bookings":  68, "bookingChange": -19.6},
    {"region": "New York",    "ethnicity": "Korean",  "elementType": "Pop-up Banner",        "elementName": "New User Welcome Coupon",    "impressions": 16200, "clicks":  891, "ctr": 5.5, "ctrChange": -12.4, "bookings":  52, "bookingChange": -14.8},
    # Tampa · Chinese
    {"region": "Tampa",       "ethnicity": "Chinese", "elementType": "Carousel Banner",      "elementName": "Your Freebie Awaits",        "impressions": 12400, "clicks":  670, "ctr": 5.4, "ctrChange": -26.8, "bookings":  34, "bookingChange": -28.7},
    {"region": "Tampa",       "ethnicity": "Chinese", "elementType": "Carousel Banner",      "elementName": "Hot Deals - Score BIG",      "impressions": 10800, "clicks":  583, "ctr": 5.4, "ctrChange": -32.4, "bookings":  28, "bookingChange": -35.2},
    {"region": "Tampa",       "ethnicity": "Chinese", "elementType": "Portal Banner",        "elementName": "Melon Mood Summer Special",  "impressions":  9600, "clicks":  518, "ctr": 5.4, "ctrChange": -22.6, "bookings":  24, "bookingChange": -26.4},
    {"region": "Tampa",       "ethnicity": "Chinese", "elementType": "Category Icon",        "elementName": "Meat & Seafood",             "impressions": 16400, "clicks":  820, "ctr": 5.0, "ctrChange": -34.2, "bookings":  42, "bookingChange": -38.6},
    {"region": "Tampa",       "ethnicity": "Chinese", "elementType": "Category Icon",        "elementName": "Frozen",                     "impressions": 14200, "clicks":  710, "ctr": 5.0, "ctrChange": -28.8, "bookings":  36, "bookingChange": -32.4},
    {"region": "Tampa",       "ethnicity": "Chinese", "elementType": "Sub-category Section", "elementName": "Lightning Deals",            "impressions": 11800, "clicks":  531, "ctr": 4.5, "ctrChange": -24.4, "bookings":  28, "bookingChange": -28.2},
    {"region": "Tampa",       "ethnicity": "Chinese", "elementType": "Editor's Pick",        "elementName": "Marinated Beef Short Rib",   "impressions":  8600, "clicks":  602, "ctr": 7.0, "ctrChange": -18.6, "bookings":  20, "bookingChange": -22.4},
    {"region": "Tampa",       "ethnicity": "Chinese", "elementType": "Pop-up Banner",        "elementName": "Flash Sale Pop-up",          "impressions":  7400, "clicks":  444, "ctr": 6.0, "ctrChange": -14.8, "bookings":  16, "bookingChange": -18.6},
    # LA · Vietnamese
    {"region": "LA",          "ethnicity": "Vietnamese", "elementType": "Carousel Banner",      "elementName": "Memorial Day Deals",      "impressions": 29600, "clicks": 1776, "ctr": 6.0, "ctrChange": -14.8, "bookings": 145, "bookingChange": -14.8},
    {"region": "LA",          "ethnicity": "Vietnamese", "elementType": "Carousel Banner",      "elementName": "Stock Up Your Go-To Soups","impressions": 25200,"clicks": 1386, "ctr": 5.5, "ctrChange": -18.4, "bookings": 118, "bookingChange": -16.2},
    {"region": "LA",          "ethnicity": "Vietnamese", "elementType": "Portal Banner",        "elementName": "Melon Mood Summer Special","impressions": 22800, "clicks": 1254, "ctr": 5.5, "ctrChange": -11.2, "bookings": 102, "bookingChange": -12.4},
    {"region": "LA",          "ethnicity": "Vietnamese", "elementType": "Editor's Pick",        "elementName": "Seasoned Pollock Roe",    "impressions": 18200, "clicks": 1274, "ctr": 7.0, "ctrChange":  -9.8, "bookings":  86, "bookingChange": -10.6},
    {"region": "LA",          "ethnicity": "Vietnamese", "elementType": "Category Icon",        "elementName": "Beverages",               "impressions": 36400, "clicks": 1820, "ctr": 5.0, "ctrChange": -19.6, "bookings": 168, "bookingChange": -21.4},
    {"region": "LA",          "ethnicity": "Vietnamese", "elementType": "Category Icon",        "elementName": "Kimchi & Banchan",        "impressions": 30800, "clicks": 1694, "ctr": 5.5, "ctrChange":  -8.4, "bookings": 132, "bookingChange":  -9.8},
    {"region": "LA",          "ethnicity": "Vietnamese", "elementType": "Sub-category Section", "elementName": "New Arrivals",            "impressions": 24600, "clicks": 1230, "ctr": 5.0, "ctrChange": -13.2, "bookings": 112, "bookingChange": -14.6},
    {"region": "LA",          "ethnicity": "Vietnamese", "elementType": "Pop-up Banner",        "elementName": "Flash Sale Pop-up",       "impressions": 17800, "clicks":  979, "ctr": 5.5, "ctrChange":  -6.8, "bookings":  84, "bookingChange":  -8.2},
    # Chicago · Indian
    {"region": "Chicago",     "ethnicity": "Indian",  "elementType": "Carousel Banner",      "elementName": "Stock Up Your Go-To Soups", "impressions": 16200, "clicks":  891, "ctr": 5.5, "ctrChange": -19.8, "bookings":  54, "bookingChange": -21.6},
    {"region": "Chicago",     "ethnicity": "Indian",  "elementType": "Portal Banner",        "elementName": "Weekly Fresh Picks",        "impressions": 13800, "clicks":  759, "ctr": 5.5, "ctrChange": -16.4, "bookings":  46, "bookingChange": -18.2},
    {"region": "Chicago",     "ethnicity": "Indian",  "elementType": "Category Icon",        "elementName": "Pantry",                    "impressions": 24400, "clicks": 1220, "ctr": 5.0, "ctrChange": -23.6, "bookings":  78, "bookingChange": -26.4},
    {"region": "Chicago",     "ethnicity": "Indian",  "elementType": "Editor's Pick",        "elementName": "Wagyu Beef Sliced",         "impressions": 10800, "clicks":  648, "ctr": 6.0, "ctrChange": -14.2, "bookings":  36, "bookingChange": -16.8},
    {"region": "Chicago",     "ethnicity": "Indian",  "elementType": "Sub-category Section", "elementName": "Bestsellers",               "impressions": 18400, "clicks":  920, "ctr": 5.0, "ctrChange": -18.6, "bookings":  58, "bookingChange": -22.4},
    {"region": "Chicago",     "ethnicity": "Indian",  "elementType": "Pop-up Banner",        "elementName": "New User Welcome Coupon",   "impressions": 12600, "clicks":  693, "ctr": 5.5, "ctrChange": -11.4, "bookings":  42, "bookingChange": -14.6},
    # Houston · Filipino
    {"region": "Houston",     "ethnicity": "Filipino", "elementType": "Carousel Banner",      "elementName": "Your Freebie Awaits",      "impressions": 18600, "clicks": 1023, "ctr": 5.5, "ctrChange": -13.6, "bookings":  72, "bookingChange": -11.2},
    {"region": "Houston",     "ethnicity": "Filipino", "elementType": "Category Icon",        "elementName": "Snacks",                   "impressions": 28400, "clicks": 1420, "ctr": 5.0, "ctrChange": -16.8, "bookings":  98, "bookingChange": -13.8},
    {"region": "Houston",     "ethnicity": "Filipino", "elementType": "Sub-category Section", "elementName": "Lightning Deals",          "impressions": 22200, "clicks": 1110, "ctr": 5.0, "ctrChange": -11.2, "bookings":  82, "bookingChange":  -9.6},
    {"region": "Houston",     "ethnicity": "Filipino", "elementType": "Pop-up Banner",        "elementName": "Flash Sale Pop-up",        "impressions": 14800, "clicks":  814, "ctr": 5.5, "ctrChange":  -8.4, "bookings":  56, "bookingChange":  -7.2},
    # Seattle · normal
    {"region": "Seattle",     "ethnicity": "Japanese", "elementType": "Carousel Banner",      "elementName": "Memorial Day Deals",       "impressions": 21400, "clicks": 1284, "ctr": 6.0, "ctrChange":  4.2, "bookings":  86, "bookingChange":  3.2},
    {"region": "Seattle",     "ethnicity": "Korean",   "elementType": "Category Icon",        "elementName": "Pantry",                   "impressions": 18600, "clicks": 1116, "ctr": 6.0, "ctrChange":  7.8, "bookings":  74, "bookingChange":  5.8},
]

# ─── Weekly Review ────────────────────────────────────────────────────────────

WEEKLY_REVIEW_DATA = {
    "weeklyKPIs": {
        "totalBookings": {"current": 68500,  "previous": 63000},
        "totalRevenue":  {"current": 14100,  "previous": 12800},
        "avgCTR":        {"current":  5.82,  "previous":  5.41},
        "avgCVR":        {"current":  2.94,  "previous":  2.72},
        "activeUsers":   {"current": 45200,  "previous": 42800},
        "newUsers":      {"current":  8340,  "previous":  7650},
        "dormantUsers":  {"current": 12100,  "previous": 11200},
    },
    "weeklyDailyTrend": [
        {"day": "Mon 5/12", "bookings": 105, "revenue": 1800},
        {"day": "Tue 5/13", "bookings": 110, "revenue": 1870},
        {"day": "Wed 5/14", "bookings": 113, "revenue": 1955},
        {"day": "Thu 5/15", "bookings": 116, "revenue": 2025},
        {"day": "Fri 5/16", "bookings": 128, "revenue": 2238},
        {"day": "Sat 5/17", "bookings": 125, "revenue": 2155},
        {"day": "Sun 5/18", "bookings": 113, "revenue": 2057},
    ],
    "topPerformers": [
        {"name": "Editor's Top 5: Korean Ramen",    "type": "Editor's Pick", "impressions":  5700, "clicks":  570, "ctr": 10.00, "bookings": 46},
        {"name": "Yakult Multi-Pack Offer",          "type": "Portal Top",    "impressions":  2550, "clicks":  235, "ctr":  9.22, "bookings": 35},
        {"name": "New Arrival: Buldak Ramen Bundle", "type": "Carousel",      "impressions":  4605, "clicks":  423, "ctr":  9.19, "bookings": 42},
        {"name": "Flash Sale: 20% Off Everything",   "type": "Carousel",      "impressions": 10625, "clicks":  956, "ctr":  9.00, "bookings": 78},
        {"name": "Asian Kitchen Essentials",         "type": "Portal Top",    "impressions":  7800, "clicks":  702, "ctr":  9.00, "bookings": 62},
    ],
    "underperformers": [
        {"name": "Frozen Dumpling Fiesta",         "type": "Carousel", "ctrChange": -18.4, "bookingChange": -25.3, "region": "SF Bay Area", "status": "Needs Review"},
        {"name": "Flash Sale: 20% Off Everything", "type": "Carousel", "ctrChange": -24.6, "bookingChange": -31.4, "region": "New York",    "status": "Needs Review"},
        {"name": "Your Freebie Awaits",            "type": "Carousel", "ctrChange": -26.8, "bookingChange": -28.7, "region": "Tampa",       "status": "Needs Review"},
        {"name": "Memorial Day Deals",             "type": "Carousel", "ctrChange": -11.3, "bookingChange": -14.8, "region": "LA",          "status": "Monitoring"},
        {"name": "Daily Deals",                    "type": "Icon",     "ctrChange": -13.6, "bookingChange": -11.2, "region": "Houston",     "status": "Monitoring"},
    ],
    "weeklyRegionData": [
        {"region": "New York",    "bookings": 1410, "wowChange":  -4.2},
        {"region": "LA",          "bookings": 1570, "wowChange":   2.8},
        {"region": "SF Bay Area", "bookings": 1205, "wowChange":  -8.4},
        {"region": "Seattle",     "bookings":  790, "wowChange":   6.8},
        {"region": "Chicago",     "bookings":  735, "wowChange":  -6.1},
        {"region": "Houston",     "bookings":  545, "wowChange":   4.6},
        {"region": "Tampa",       "bookings":  355, "wowChange": -15.3},
    ],
}

WEEKLY_REGIONAL_REVENUE = [
    {"region": "SF Bay Area", "bookings_cw":  5788, "bookings_pw":  6047, "revenue_cw": 173646, "revenue_pw": 181411},
    {"region": "LA",          "bookings_cw":  6439, "bookings_pw":  6895, "revenue_cw": 193168, "revenue_pw": 206839},
    {"region": "New York",    "bookings_cw": 15255, "bookings_pw": 15919, "revenue_cw": 457667, "revenue_pw": 477586},
    {"region": "Seattle",     "bookings_cw":  1579, "bookings_pw":  1523, "revenue_cw":  47370, "revenue_pw":  45680},
    {"region": "Houston",     "bookings_cw":  2403, "bookings_pw":  2328, "revenue_cw":  72096, "revenue_pw":  69845},
    {"region": "Chicago",     "bookings_cw":  3474, "bookings_pw":  3541, "revenue_cw": 104209, "revenue_pw": 106240},
    {"region": "Tampa",       "bookings_cw":  1928, "bookings_pw":  1996, "revenue_cw":  57838, "revenue_pw":  59894},
]

_CAT_SPLITS = [
    {"cat": "Frozen",            "cw": 0.148, "pw": 0.132},
    {"cat": "Vegetables",        "cw": 0.114, "pw": 0.126},
    {"cat": "Meat",              "cw": 0.120, "pw": 0.101},
    {"cat": "Fruits",            "cw": 0.090, "pw": 0.110},
    {"cat": "Seafood",           "cw": 0.093, "pw": 0.088},
    {"cat": "RFG Food",          "cw": 0.077, "pw": 0.083},
    {"cat": "Dry Goods",         "cw": 0.075, "pw": 0.065},
    {"cat": "Seasonings",        "cw": 0.046, "pw": 0.054},
    {"cat": "Snacks",            "cw": 0.052, "pw": 0.048},
    {"cat": "Instant Food",      "cw": 0.038, "pw": 0.042},
    {"cat": "Beverage",          "cw": 0.042, "pw": 0.039},
    {"cat": "Canned & Packaged", "cw": 0.035, "pw": 0.045},
    {"cat": "Personal Care",     "cw": 0.031, "pw": 0.028},
    {"cat": "Bakery",            "cw": 0.018, "pw": 0.022},
    {"cat": "Household",         "cw": 0.016, "pw": 0.014},
    {"cat": "Health",            "cw": 0.005, "pw": 0.003},
]

def _build_weekly_regional_categories():
    out = []
    for reg in WEEKLY_REGIONAL_REVENUE:
        r_cw_acc = r_pw_acc = b_cw_acc = b_pw_acc = 0
        for idx, s in enumerate(_CAT_SPLITS):
            last = idx == len(_CAT_SPLITS) - 1
            r_cw = (reg["revenue_cw"]  - r_cw_acc) if last else round(reg["revenue_cw"]  * s["cw"])
            r_pw = (reg["revenue_pw"]  - r_pw_acc) if last else round(reg["revenue_pw"]  * s["pw"])
            b_cw = (reg["bookings_cw"] - b_cw_acc) if last else round(reg["bookings_cw"] * s["cw"])
            b_pw = (reg["bookings_pw"] - b_pw_acc) if last else round(reg["bookings_pw"] * s["pw"])
            r_cw_acc += r_cw; r_pw_acc += r_pw; b_cw_acc += b_cw; b_pw_acc += b_pw
            out.append({"region": reg["region"], "category": s["cat"],
                        "revenue_cw": r_cw, "revenue_pw": r_pw,
                        "bookings_cw": b_cw, "bookings_pw": b_pw})
    return out

WEEKLY_REGIONAL_CATEGORIES = _build_weekly_regional_categories()

_USER_REGION_SPLITS = [
    {"region": "SF Bay Area", "actCw": 0.158, "actPw": 0.164, "drmCw": 0.160, "drmPw": 0.162, "newCw": 0.155, "newPw": 0.160},
    {"region": "LA",          "actCw": 0.178, "actPw": 0.182, "drmCw": 0.175, "drmPw": 0.178, "newCw": 0.175, "newPw": 0.178},
    {"region": "New York",    "actCw": 0.405, "actPw": 0.388, "drmCw": 0.400, "drmPw": 0.395, "newCw": 0.410, "newPw": 0.400},
    {"region": "Seattle",     "actCw": 0.044, "actPw": 0.044, "drmCw": 0.044, "drmPw": 0.038, "newCw": 0.044, "newPw": 0.037},
    {"region": "Houston",     "actCw": 0.066, "actPw": 0.068, "drmCw": 0.068, "drmPw": 0.070, "newCw": 0.068, "newPw": 0.072},
    {"region": "Chicago",     "actCw": 0.094, "actPw": 0.098, "drmCw": 0.095, "drmPw": 0.097, "newCw": 0.092, "newPw": 0.095},
    {"region": "Tampa",       "actCw": 0.055, "actPw": 0.056, "drmCw": 0.058, "drmPw": 0.060, "newCw": 0.056, "newPw": 0.058},
]

def _build_weekly_regional_users():
    ACT_CW, ACT_PW = 45200, 42800
    DRM_CW, DRM_PW = 12100, 11200
    NEW_CW, NEW_PW =  8340,  7650
    out = []
    a_cacc = a_pacc = d_cacc = d_pacc = n_cacc = n_pacc = 0
    for idx, s in enumerate(_USER_REGION_SPLITS):
        last = idx == len(_USER_REGION_SPLITS) - 1
        aC = (ACT_CW - a_cacc) if last else round(ACT_CW * s["actCw"])
        aP = (ACT_PW - a_pacc) if last else round(ACT_PW * s["actPw"])
        dC = (DRM_CW - d_cacc) if last else round(DRM_CW * s["drmCw"])
        dP = (DRM_PW - d_pacc) if last else round(DRM_PW * s["drmPw"])
        nC = (NEW_CW - n_cacc) if last else round(NEW_CW * s["newCw"])
        nP = (NEW_PW - n_pacc) if last else round(NEW_PW * s["newPw"])
        a_cacc += aC; a_pacc += aP; d_cacc += dC; d_pacc += dP; n_cacc += nC; n_pacc += nP
        out.append({"region": s["region"], "activeUsers_cw": aC, "activeUsers_pw": aP,
                    "dormantUsers_cw": dC, "dormantUsers_pw": dP,
                    "newUsers_cw": nC, "newUsers_pw": nP})
    return out

WEEKLY_REGIONAL_USERS = _build_weekly_regional_users()

def _build_weekly_regional_user_categories():
    out = []
    for reg in WEEKLY_REGIONAL_USERS:
        a_cacc = a_pacc = d_cacc = d_pacc = n_cacc = n_pacc = 0
        for idx, s in enumerate(_CAT_SPLITS):
            last = idx == len(_CAT_SPLITS) - 1
            aC = (reg["activeUsers_cw"]  - a_cacc) if last else round(reg["activeUsers_cw"]  * s["cw"])
            aP = (reg["activeUsers_pw"]  - a_pacc) if last else round(reg["activeUsers_pw"]  * s["pw"])
            dC = (reg["dormantUsers_cw"] - d_cacc) if last else round(reg["dormantUsers_cw"] * s["cw"])
            dP = (reg["dormantUsers_pw"] - d_pacc) if last else round(reg["dormantUsers_pw"] * s["pw"])
            nC = (reg["newUsers_cw"]     - n_cacc) if last else round(reg["newUsers_cw"]     * s["cw"])
            nP = (reg["newUsers_pw"]     - n_pacc) if last else round(reg["newUsers_pw"]     * s["pw"])
            a_cacc += aC; a_pacc += aP; d_cacc += dC; d_pacc += dP; n_cacc += nC; n_pacc += nP
            out.append({"region": reg["region"], "category": s["cat"],
                        "activeUsers_cw": aC, "activeUsers_pw": aP,
                        "dormantUsers_cw": dC, "dormantUsers_pw": dP,
                        "newUsers_cw": nC, "newUsers_pw": nP})
    return out

WEEKLY_REGIONAL_USER_CATEGORIES = _build_weekly_regional_user_categories()

# ─── Promotion Tracking ───────────────────────────────────────────────────────

PROMOTION_PRODUCTS = [
    {"productId": 30439,  "productTitle": "Saturday Unagi Kabayaki",         "actualBooking":  5622, "forecastBooking":  4287, "actualQty":  512, "forecastQty":  390, "actualGM": 32.1, "forecastGM": 32.1, "firstATCPercent": 0.55, "firstATCCount":  34, "newUserPenPercent":  5.9},
    {"productId": 34588,  "productTitle": "Harim Ginseng Chicken Stew",       "actualBooking":  4524, "forecastBooking":  3721, "actualQty":  412, "forecastQty":  339, "actualGM": 23.5, "forecastGM": 23.7, "firstATCPercent": 0.40, "firstATCCount":  25, "newUserPenPercent":  2.8},
    {"productId": 35348,  "productTitle": "Pasco Chojuku Shokupan Bread",     "actualBooking":  1903, "forecastBooking":  2026, "actualQty":  390, "forecastQty":  415, "actualGM": 29.2, "forecastGM": 28.8, "firstATCPercent": 0.53, "firstATCCount":  33, "newUserPenPercent":  2.5},
    {"productId": 40975,  "productTitle": "Bibigo Savory Roasted Seaweed",    "actualBooking":  3725, "forecastBooking":  2880, "actualQty":  960, "forecastQty":  742, "actualGM": 24.4, "forecastGM": 25.4, "firstATCPercent": 1.04, "firstATCCount":  64, "newUserPenPercent": 13.8},
    {"productId": 43779,  "productTitle": "Thin-Sliced Beef Short Plate",     "actualBooking":  9021, "forecastBooking": 10623, "actualQty":  623, "forecastQty":  734, "actualGM": 26.6, "forecastGM": 26.9, "firstATCPercent": 0.92, "firstATCCount":  57, "newUserPenPercent": 13.6},
    {"productId": 44897,  "productTitle": "Wang Korea Busan Fish Cake",       "actualBooking":  3879, "forecastBooking":  4003, "actualQty":  683, "forecastQty":  705, "actualGM": 22.8, "forecastGM": 23.2, "firstATCPercent": 1.00, "firstATCCount":  62, "newUserPenPercent": 12.7},
    {"productId": 77361,  "productTitle": "Joycook Aluminum Durastone Pan",   "actualBooking":  1027, "forecastBooking":   857, "actualQty":   43, "forecastQty":   36, "actualGM": 24.4, "forecastGM": 24.4, "firstATCPercent": 0.11, "firstATCCount":   7, "newUserPenPercent":  0.6},
    {"productId": 83521,  "productTitle": "Dongwon Premium Quality Luncheon", "actualBooking":  2157, "forecastBooking":  1570, "actualQty":  542, "forecastQty":  394, "actualGM": 24.5, "forecastGM": 24.8, "firstATCPercent": 0.47, "firstATCCount":  29, "newUserPenPercent":  5.4},
    {"productId": 91431,  "productTitle": "Haitai Kimchi and Pureed Soy",     "actualBooking":  3837, "forecastBooking":  5368, "actualQty":  850, "forecastQty": 1183, "actualGM": 27.1, "forecastGM": 26.8, "firstATCPercent": 0.96, "firstATCCount":  59, "newUserPenPercent":  9.9},
    {"productId": 107711, "productTitle": "DAEDOO Real Corn Sausage",         "actualBooking":   888, "forecastBooking":  2927, "actualQty":  945, "forecastQty":  402, "actualGM": 26.9, "forecastGM": 27.3, "firstATCPercent": 0.25, "firstATCCount":  13, "newUserPenPercent": 21.8},
    {"productId": 107737, "productTitle": "DAEDOO Real Pumpkin Bread",        "actualBooking":   583, "forecastBooking":  1376, "actualQty":   73, "forecastQty":  172, "actualGM": 28.7, "forecastGM": 28.9, "firstATCPercent": 0.23, "firstATCCount":  11, "newUserPenPercent":  4.0},
    {"productId": 108802, "productTitle": "JEOLLANAM-DO Napa Cabbage",        "actualBooking":  9807, "forecastBooking": 10809, "actualQty":  581, "forecastQty":  640, "actualGM": 29.5, "forecastGM": 29.5, "firstATCPercent": 0.68, "firstATCCount":  42, "newUserPenPercent":  8.2},
]

PROMOTION_TREND_DATA = [
    {"week": "3/20", "bookingForecast": 48000, "bookingActual": 45600, "pgmForecast": 27.2, "pgmActual": 26.8, "marginForecast": 13056, "marginActual": 12221},
    {"week": "3/27", "bookingForecast": 52000, "bookingActual": 49800, "pgmForecast": 28.0, "pgmActual": 27.4, "marginForecast": 14560, "marginActual": 13645},
    {"week": "4/3",  "bookingForecast": 55000, "bookingActual": 52400, "pgmForecast": 28.8, "pgmActual": 28.1, "marginForecast": 15840, "marginActual": 14724},
    {"week": "4/10", "bookingForecast": 58000, "bookingActual": 56200, "pgmForecast": 29.5, "pgmActual": 28.9, "marginForecast": 17110, "marginActual": 16242},
    {"week": "4/17", "bookingForecast": 62000, "bookingActual": 60100, "pgmForecast": 30.2, "pgmActual": 29.8, "marginForecast": 18724, "marginActual": 17910},
    {"week": "4/24", "bookingForecast": 65000, "bookingActual": 63400, "pgmForecast": 31.0, "pgmActual": 30.4, "marginForecast": 20150, "marginActual": 19274},
    {"week": "5/1",  "bookingForecast": 68000, "bookingActual": 64200, "pgmForecast": 30.8, "pgmActual": 29.6, "marginForecast": 20944, "marginActual": 19003},
    {"week": "5/8",  "bookingForecast": 72000, "bookingActual": 65800, "pgmForecast": 31.5, "pgmActual": 29.2, "marginForecast": 22680, "marginActual": 19214},
    {"week": "5/15", "bookingForecast": 75000, "bookingActual": 66100, "pgmForecast": 32.0, "pgmActual": 28.8, "marginForecast": 24000, "marginActual": 19037},
    {"week": "5/22", "bookingForecast": 78000, "bookingActual": 67200, "pgmForecast": 32.5, "pgmActual": 27.9, "marginForecast": 25350, "marginActual": 18749},
    {"week": "5/29", "bookingForecast": 80000, "bookingActual": 68100, "pgmForecast": 33.0, "pgmActual": 27.4, "marginForecast": 26400, "marginActual": 18659},
    {"week": "6/5",  "bookingForecast": 75000, "bookingActual": 46973, "pgmForecast": 31.8, "pgmActual": 26.6, "marginForecast": 23850, "marginActual": 12491},
]
