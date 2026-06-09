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

# ─── Grocery Booking Summary (Booking Tracker page) ───────────────────────────

GROCERY_BOOKING_BY_REGION = [
    {"region": "All",  "todayGM": 41.0, "lwGM": 40.3, "today": 1511000, "lastWeek": 1600000, "wow":  -5.6},
    {"region": "NY",   "todayGM": 40.3, "lwGM": 39.3, "today":  544000, "lastWeek":  583000, "wow":  -6.6},
    {"region": "BA",   "todayGM": 40.8, "lwGM": 41.2, "today":  281000, "lastWeek":  293000, "wow":  -4.1},
    {"region": "LA",   "todayGM": 41.2, "lwGM": 40.5, "today":  229000, "lastWeek":  249000, "wow":  -8.1},
    {"region": "SEA",  "todayGM": 41.3, "lwGM": 39.8, "today":   92000, "lastWeek":   81000, "wow":  13.2},
    {"region": "TX",   "todayGM": 40.1, "lwGM": 39.6, "today":  110000, "lastWeek":  120000, "wow":  -8.7},
    {"region": "CHI",  "todayGM": 41.5, "lwGM": 39.9, "today":  112000, "lastWeek":  131000, "wow": -14.3},
    {"region": "FL",   "todayGM": 42.1, "lwGM": 41.9, "today":  101000, "lastWeek":  103000, "wow":  -2.5},
    {"region": "MO/F", "todayGM": 46.3, "lwGM": 46.9, "today":   42000, "lastWeek":   40000, "wow":   4.9},
]

GROCERY_BOOKING_BY_DIVISION = [
    {"division": "All",         "todayGM": 41.0, "lwGM": 40.3, "today": 1511000, "lastWeek": 1600000, "wow":  -5.6},
    {"division": "Produce",     "todayGM": 39.1, "lwGM": 37.9, "today":  358000, "lastWeek":  385000, "wow":  -7.2},
    {"division": "Protein",     "todayGM": 37.6, "lwGM": 37.3, "today":  284000, "lastWeek":  300000, "wow":  -5.3},
    {"division": "Frozen",      "todayGM": 43.2, "lwGM": 42.3, "today":  274000, "lastWeek":  292000, "wow":  -6.3},
    {"division": "Dairy/Deli",  "todayGM": 39.8, "lwGM": 39.0, "today":  102000, "lastWeek":  102000, "wow":  -0.2},
    {"division": "Dry Grocery", "todayGM": 43.4, "lwGM": 43.1, "today":  454000, "lastWeek":  480000, "wow":  -5.5},
    {"division": "GM/HBC",      "todayGM": 40.1, "lwGM": 40.4, "today":   39000, "lastWeek":   40000, "wow":  -2.2},
]

GM_BY_REGION = [
    {"region": "All",  "todayGM": 41.0, "targetGM": 42.0, "variance": -1.0},
    {"region": "NY",   "todayGM": 40.3, "targetGM": 41.5, "variance": -1.2},
    {"region": "BA",   "todayGM": 40.8, "targetGM": 41.0, "variance": -0.2},
    {"region": "LA",   "todayGM": 41.2, "targetGM": 41.0, "variance":  0.2},
    {"region": "SEA",  "todayGM": 41.3, "targetGM": 40.5, "variance":  0.8},
    {"region": "TX",   "todayGM": 40.1, "targetGM": 41.0, "variance": -0.9},
    {"region": "CHI",  "todayGM": 41.5, "targetGM": 41.0, "variance":  0.5},
    {"region": "FL",   "todayGM": 42.1, "targetGM": 41.5, "variance":  0.6},
    {"region": "MO/F", "todayGM": 46.3, "targetGM": 45.0, "variance":  1.3},
]

# ─── Booking Impact Events ────────────────────────────────────────────────────

BOOKING_IMPACT_EVENTS = [
    {"id": "evt-1",  "time": "6:00 AM",  "type": "storefront-update", "title": "Korean Storefront Banner Updated",        "description": "New Memorial Day banner with 50% off deals",                    "impact": "medium", "expectedEffect": "+3-5% CTR lift",                   "ethnicity": "Korean"},
    {"id": "evt-2",  "time": "7:00 AM",  "type": "lightning-deal",    "title": "Lightning Deals Started",                "description": "Flash sale on Frozen items - 20+ SKUs discounted",               "impact": "high",   "expectedEffect": "+8-12% booking lift in Frozen",    "ethnicity": "All"},
    {"id": "evt-3",  "time": "8:00 AM",  "type": "app-push",          "title": "App Push: Morning Fresh Deals",           "description": "Push notification to 45K active users about produce deals",      "impact": "medium", "expectedEffect": "+5-7% produce booking lift",        "ethnicity": "Chinese"},
    {"id": "evt-4",  "time": "9:00 AM",  "type": "email",             "title": "Email Campaign: Weekly Deals Roundup",    "description": "Sent to 120K subscribers - all ethnicities",                    "impact": "high",   "expectedEffect": "+6-10% overall booking lift",       "ethnicity": "All"},
    {"id": "evt-5",  "time": "10:00 AM", "type": "app-push",          "title": "App Push: Korean Snack Bundle",           "description": "Targeted push to Korean segment - 15K users",                   "impact": "medium", "expectedEffect": "+10-15% Korean snack booking",      "ethnicity": "Korean"},
    {"id": "evt-6",  "time": "11:00 AM", "type": "promotion",         "title": "Free Delivery Promo Activated",           "description": "Free delivery for orders $49+ until 3PM",                       "impact": "high",   "expectedEffect": "+15-20% order conversion",          "ethnicity": "All"},
    {"id": "evt-7",  "time": "12:00 PM", "type": "social-media",      "title": "Instagram Reel: Summer BBQ Essentials",   "description": "Posted on @sayweee - 50K followers",                            "impact": "low",    "expectedEffect": "+1-2% traffic from social",         "ethnicity": "All"},
    {"id": "evt-8",  "time": "1:00 PM",  "type": "storefront-update", "title": "Vietnamese Storefront: Editor's Pick Refresh", "description": "Updated Editor's Pick with new Pho ingredients bundle",  "impact": "medium", "expectedEffect": "+5-8% Vietnamese CTR",              "ethnicity": "Vietnamese"},
    {"id": "evt-9",  "time": "2:00 PM",  "type": "email",             "title": "Email: Dormant User Re-engagement",       "description": "Win-back email to 25K dormant users with $10 coupon",           "impact": "high",   "expectedEffect": "+3-5% dormant user reactivation",   "ethnicity": "All"},
    {"id": "evt-10", "time": "3:00 PM",  "type": "lightning-deal",    "title": "Lightning Deals Round 2",                "description": "New flash deals on Meat & Seafood - limited quantity",           "impact": "high",   "expectedEffect": "+10-15% protein booking lift",      "ethnicity": "All"},
    {"id": "evt-11", "time": "5:00 PM",  "type": "app-push",          "title": "App Push: Dinner Time Reminder",          "description": "Push to 80K users - last chance for same-day delivery",         "impact": "high",   "expectedEffect": "+12-18% evening booking spike",     "ethnicity": "All"},
    {"id": "evt-12", "time": "7:00 PM",  "type": "promotion",         "title": "Happy Hour: 10% Off Beverages",           "description": "Evening beverage discount until 10PM",                          "impact": "medium", "expectedEffect": "+8-12% beverage booking lift",      "ethnicity": "All"},
]

# ─── Hourly Booking Data ──────────────────────────────────────────────────────

HOURLY_BOOKING_DATA = [
    {"region": "New York",    "hours": [1200,600,400,300,300,500,1100,3500,7200,11500,14800,17200,19600,18400,16100,11000,8200,12500,18600,16800,13200,8500,4200,2000]},
    {"region": "SF Bay Area", "hours": [600,300,200,150,150,250,600,1800,4000,6500,8800,10200,11500,10800,9400,6000,4200,6800,9800,8200,6200,3800,1800,700]},
    {"region": "LA",          "hours": [500,250,170,130,130,220,550,1600,3500,5800,7800,9000,10200,9600,8400,5600,3800,6200,8800,7400,5600,3400,1600,600]},
    {"region": "Chicago",     "hours": [300,150,100,80,80,150,400,1100,2400,4000,5400,6200,7000,6500,5600,3800,2800,4200,6000,5200,3900,2400,1100,400]},
    {"region": "Tampa",       "hours": [120,60,40,30,30,60,180,550,1200,2100,2900,3400,3800,3500,3000,2100,1600,2300,3200,2700,2000,1300,600,180]},
    {"region": "Houston",     "hours": [160,80,60,50,50,80,250,750,1600,2800,3800,4400,5000,4600,4000,2800,2000,3000,4200,3600,2700,1700,800,250]},
    {"region": "Seattle",     "hours": [200,100,80,60,60,100,300,900,2000,3400,4600,5400,6000,5600,4800,3200,2400,3600,5000,4300,3200,2000,900,300]},
]

# ─── Weekly Daily Trend Data ──────────────────────────────────────────────────

WEEKLY_DAILY_BOOKING_TREND = [
    {"date": "05/10", "booking": 1980000, "gm": 39.5},
    {"date": "05/11", "booking": 2120000, "gm": 40.2},
    {"date": "05/12", "booking": 2050000, "gm": 39.8},
    {"date": "05/13", "booking": 2280000, "gm": 41.0},
    {"date": "05/14", "booking": 2150000, "gm": 40.5},
    {"date": "05/15", "booking": 1970000, "gm": 39.2},
    {"date": "05/16", "booking": 1960000, "gm": 39.0},
]

WEEKLY_DAILY_REVENUE_TREND = [
    {"date": "05/10", "revenue": 2080000, "gm": 40.1},
    {"date": "05/11", "revenue": 2020000, "gm": 39.8},
    {"date": "05/12", "revenue": 2000000, "gm": 39.5},
    {"date": "05/13", "revenue": 2000000, "gm": 39.6},
    {"date": "05/14", "revenue": 2120000, "gm": 40.2},
    {"date": "05/15", "revenue": 2250000, "gm": 40.8},
    {"date": "05/16", "revenue": 2200000, "gm": 40.5},
]

WEEKLY_DAILY_ACTIVE_USERS_TREND = [
    {"date": "05/10", "activeUsers": 25800, "retention": 68.2},
    {"date": "05/11", "activeUsers": 26200, "retention": 69.1},
    {"date": "05/12", "activeUsers": 25500, "retention": 67.8},
    {"date": "05/13", "activeUsers": 27100, "retention": 70.3},
    {"date": "05/14", "activeUsers": 26800, "retention": 69.5},
    {"date": "05/15", "activeUsers": 25200, "retention": 67.2},
    {"date": "05/16", "activeUsers": 24800, "retention": 66.8},
]

WEEKLY_DAILY_NEW_USERS_TREND = [
    {"date": "05/10", "newUsers": 4200, "conversion": 3.8},
    {"date": "05/11", "newUsers": 4500, "conversion": 4.1},
    {"date": "05/12", "newUsers": 4100, "conversion": 3.6},
    {"date": "05/13", "newUsers": 4800, "conversion": 4.3},
    {"date": "05/14", "newUsers": 4600, "conversion": 4.0},
    {"date": "05/15", "newUsers": 4300, "conversion": 3.9},
    {"date": "05/16", "newUsers": 4100, "conversion": 3.7},
]

# ─── Active Users Breakdown ───────────────────────────────────────────────────

TRAFFIC_CHANNEL_DATA = [
    {"channel": "Direct",         "activeUsers_cw": 82000, "activeUsers_pw": 78000},
    {"channel": "Email/Push",     "activeUsers_cw": 35000, "activeUsers_pw": 33500},
    {"channel": "Organic Search", "activeUsers_cw": 28000, "activeUsers_pw": 26000},
    {"channel": "Incentive",      "activeUsers_cw": 15000, "activeUsers_pw": 18000},
    {"channel": "Ads",            "activeUsers_cw": 12000, "activeUsers_pw": 11000},
    {"channel": "Other",          "activeUsers_cw":  5000, "activeUsers_pw":  4800},
    {"channel": "Branding",       "activeUsers_cw":  3800, "activeUsers_pw":  3500},
]

STOREFRONT_BREAKDOWN_DATA = [
    {"storefront": "lang_zh",    "activeUsers_cw": 65000, "activeUsers_pw": 62000},
    {"storefront": "en_cn",      "activeUsers_cw": 32000, "activeUsers_pw": 30000},
    {"storefront": "lang_zh-Ha", "activeUsers_cw":  8500, "activeUsers_pw":  8200},
    {"storefront": "en_ph",      "activeUsers_cw": 15000, "activeUsers_pw": 14000},
    {"storefront": "lang_vi",    "activeUsers_cw": 22000, "activeUsers_pw": 20500},
    {"storefront": "en_vn",      "activeUsers_cw": 12000, "activeUsers_pw": 11500},
    {"storefront": "en_ko",      "activeUsers_cw": 18000, "activeUsers_pw": 17000},
    {"storefront": "lang_es",    "activeUsers_cw":  3500, "activeUsers_pw":  3200},
    {"storefront": "lang_ko",    "activeUsers_cw":  8000, "activeUsers_pw":  7500},
    {"storefront": "en_ja",      "activeUsers_cw":  5000, "activeUsers_pw":  4800},
    {"storefront": "en_in",      "activeUsers_cw":  4000, "activeUsers_pw":  3800},
]

# Active user drilldown: parent (channel/storefront) → region
ACTIVE_USER_DRILLDOWN = [
    {"parent": "Direct",         "parentType": "channel",    "region": "New York",    "activeUsers_cw": 23000, "activeUsers_pw": 21900},
    {"parent": "Direct",         "parentType": "channel",    "region": "SF Bay Area", "activeUsers_cw": 18000, "activeUsers_pw": 17100},
    {"parent": "Direct",         "parentType": "channel",    "region": "LA",          "activeUsers_cw": 16400, "activeUsers_pw": 15600},
    {"parent": "Direct",         "parentType": "channel",    "region": "Chicago",     "activeUsers_cw":  9800, "activeUsers_pw":  9400},
    {"parent": "Direct",         "parentType": "channel",    "region": "Tampa",       "activeUsers_cw":  5000, "activeUsers_pw":  4700},
    {"parent": "Direct",         "parentType": "channel",    "region": "Houston",     "activeUsers_cw":  5800, "activeUsers_pw":  5500},
    {"parent": "Direct",         "parentType": "channel",    "region": "Seattle",     "activeUsers_cw":  4000, "activeUsers_pw":  3800},
    {"parent": "Email/Push",     "parentType": "channel",    "region": "New York",    "activeUsers_cw":  9800, "activeUsers_pw":  9400},
    {"parent": "Email/Push",     "parentType": "channel",    "region": "SF Bay Area", "activeUsers_cw":  7700, "activeUsers_pw":  7400},
    {"parent": "Email/Push",     "parentType": "channel",    "region": "LA",          "activeUsers_cw":  7000, "activeUsers_pw":  6700},
    {"parent": "Email/Push",     "parentType": "channel",    "region": "Chicago",     "activeUsers_cw":  4200, "activeUsers_pw":  4000},
    {"parent": "Email/Push",     "parentType": "channel",    "region": "Tampa",       "activeUsers_cw":  2100, "activeUsers_pw":  2000},
    {"parent": "Email/Push",     "parentType": "channel",    "region": "Houston",     "activeUsers_cw":  2500, "activeUsers_pw":  2400},
    {"parent": "Email/Push",     "parentType": "channel",    "region": "Seattle",     "activeUsers_cw":  1700, "activeUsers_pw":  1600},
    {"parent": "Organic Search", "parentType": "channel",    "region": "New York",    "activeUsers_cw":  7800, "activeUsers_pw":  7200},
    {"parent": "Organic Search", "parentType": "channel",    "region": "SF Bay Area", "activeUsers_cw":  6200, "activeUsers_pw":  5800},
    {"parent": "Organic Search", "parentType": "channel",    "region": "LA",          "activeUsers_cw":  5600, "activeUsers_pw":  5200},
    {"parent": "Organic Search", "parentType": "channel",    "region": "Chicago",     "activeUsers_cw":  3400, "activeUsers_pw":  3200},
    {"parent": "Organic Search", "parentType": "channel",    "region": "Tampa",       "activeUsers_cw":  1700, "activeUsers_pw":  1600},
    {"parent": "Organic Search", "parentType": "channel",    "region": "Houston",     "activeUsers_cw":  2000, "activeUsers_pw":  1800},
    {"parent": "Organic Search", "parentType": "channel",    "region": "Seattle",     "activeUsers_cw":  1300, "activeUsers_pw":  1200},
    {"parent": "Incentive",      "parentType": "channel",    "region": "New York",    "activeUsers_cw":  4200, "activeUsers_pw":  5000},
    {"parent": "Incentive",      "parentType": "channel",    "region": "SF Bay Area", "activeUsers_cw":  3300, "activeUsers_pw":  4000},
    {"parent": "Incentive",      "parentType": "channel",    "region": "LA",          "activeUsers_cw":  3000, "activeUsers_pw":  3600},
    {"parent": "Incentive",      "parentType": "channel",    "region": "Chicago",     "activeUsers_cw":  1800, "activeUsers_pw":  2200},
    {"parent": "Incentive",      "parentType": "channel",    "region": "Tampa",       "activeUsers_cw":   900, "activeUsers_pw":  1100},
    {"parent": "Incentive",      "parentType": "channel",    "region": "Houston",     "activeUsers_cw":  1000, "activeUsers_pw":  1300},
    {"parent": "Incentive",      "parentType": "channel",    "region": "Seattle",     "activeUsers_cw":   800, "activeUsers_pw":   800},
    {"parent": "lang_zh",        "parentType": "storefront", "region": "New York",    "activeUsers_cw": 18000, "activeUsers_pw": 17300},
    {"parent": "lang_zh",        "parentType": "storefront", "region": "SF Bay Area", "activeUsers_cw": 14300, "activeUsers_pw": 13600},
    {"parent": "lang_zh",        "parentType": "storefront", "region": "LA",          "activeUsers_cw": 13000, "activeUsers_pw": 12400},
    {"parent": "lang_zh",        "parentType": "storefront", "region": "Chicago",     "activeUsers_cw":  7800, "activeUsers_pw":  7400},
    {"parent": "lang_zh",        "parentType": "storefront", "region": "Tampa",       "activeUsers_cw":  3900, "activeUsers_pw":  3700},
    {"parent": "lang_zh",        "parentType": "storefront", "region": "Houston",     "activeUsers_cw":  4600, "activeUsers_pw":  4300},
    {"parent": "lang_zh",        "parentType": "storefront", "region": "Seattle",     "activeUsers_cw":  3400, "activeUsers_pw":  3300},
    {"parent": "en_cn",          "parentType": "storefront", "region": "New York",    "activeUsers_cw":  8900, "activeUsers_pw":  8400},
    {"parent": "en_cn",          "parentType": "storefront", "region": "SF Bay Area", "activeUsers_cw":  7000, "activeUsers_pw":  6600},
    {"parent": "en_cn",          "parentType": "storefront", "region": "LA",          "activeUsers_cw":  6400, "activeUsers_pw":  6000},
    {"parent": "en_cn",          "parentType": "storefront", "region": "Chicago",     "activeUsers_cw":  3900, "activeUsers_pw":  3600},
    {"parent": "en_cn",          "parentType": "storefront", "region": "Tampa",       "activeUsers_cw":  1900, "activeUsers_pw":  1800},
    {"parent": "en_cn",          "parentType": "storefront", "region": "Houston",     "activeUsers_cw":  2200, "activeUsers_pw":  2100},
    {"parent": "en_cn",          "parentType": "storefront", "region": "Seattle",     "activeUsers_cw":  1700, "activeUsers_pw":  1500},
]

# ─── Top Selling SKUs by Ethnicity ────────────────────────────────────────────

# ─── Banner Type KPIs ─────────────────────────────────────────────────────────

BANNER_TYPE_KPIS = {
    "carousel": {
        "totalClicks": 11977, "avgCTR": 6.80,
        "registeredUsers": 8550, "newBuyer": 1285, "dormantBuyer": 685,
        "conversionRate": 3.2, "orders": 1700, "booking": 71400,
        "totalClicksWoW": 5.2, "avgCTRWoW": 0.3, "registeredUsersWoW": 3.8,
        "newBuyerWoW": 8.4, "dormantBuyerWoW": -2.1, "conversionRateWoW": 1.8,
        "ordersWoW": 6.2, "bookingWoW": 4.9,
    },
    "portal_top": {
        "totalClicks": 9131, "avgCTR": 7.00,
        "registeredUsers": 6600, "newBuyer": 990, "dormantBuyer": 528,
        "conversionRate": 2.9, "orders": 1200, "booking": 51600,
        "totalClicksWoW": 3.8, "avgCTRWoW": 0.5, "registeredUsersWoW": 2.1,
        "newBuyerWoW": 6.2, "dormantBuyerWoW": -4.3, "conversionRateWoW": 2.4,
        "ordersWoW": 4.8, "bookingWoW": 3.6,
    },
    "popup": {
        "totalClicks": 7922, "avgCTR": 7.00,
        "registeredUsers": 5200, "newBuyer": 780, "dormantBuyer": 416,
        "conversionRate": 4.8, "orders": 950, "booking": 40600,
        "totalClicksWoW": -1.2, "avgCTRWoW": -0.8, "registeredUsersWoW": 1.4,
        "newBuyerWoW": 3.6, "dormantBuyerWoW": -5.8, "conversionRateWoW": 0.9,
        "ordersWoW": -2.4, "bookingWoW": -1.8,
    },
    "icons": {
        "totalClicks": 5206, "avgCTR": 6.60,
        "registeredUsers": 4100, "newBuyer": 615, "dormantBuyer": 328,
        "conversionRate": 2.1, "orders": 600, "booking": 24600,
        "totalClicksWoW": 2.4, "avgCTRWoW": 0.2, "registeredUsersWoW": 1.8,
        "newBuyerWoW": 4.2, "dormantBuyerWoW": -1.6, "conversionRateWoW": 0.8,
        "ordersWoW": 2.9, "bookingWoW": 2.2,
    },
    "editors_pick": {
        "totalClicks": 6670, "avgCTR": 7.20,
        "registeredUsers": 5400, "newBuyer": 810, "dormantBuyer": 432,
        "conversionRate": 3.8, "orders": 800, "booking": 34400,
        "totalClicksWoW": 7.2, "avgCTRWoW": 1.1, "registeredUsersWoW": 5.8,
        "newBuyerWoW": 11.4, "dormantBuyerWoW": -3.2, "conversionRateWoW": 2.6,
        "ordersWoW": 8.4, "bookingWoW": 6.8,
    },
    "subcategory": {
        "totalClicks": 6944, "avgCTR": 7.00,
        "registeredUsers": 5900, "newBuyer": 885, "dormantBuyer": 472,
        "conversionRate": 2.6, "orders": 700, "booking": 29400,
        "totalClicksWoW": 4.1, "avgCTRWoW": 0.6, "registeredUsersWoW": 3.2,
        "newBuyerWoW": 7.6, "dormantBuyerWoW": -2.8, "conversionRateWoW": 1.4,
        "ordersWoW": 5.2, "bookingWoW": 3.9,
    },
}

_SKU_COLS = ["sku", "productName", "division", "rev", "revPercent", "qty", "pgm", "buyers", "pen", "weeklyPA", "i90PA"]

TOP_SELLING_SKUS_BY_ETHNICITY = {
    "Total": [
        {"sku": 10023, "productName": "Jasmine Rice 25lb",            "division": "Pantry",         "rev": 285000, "revPercent":  8.2, "qty": 9500, "pgm": 32.1, "buyers": 4200, "pen":  8.5, "weeklyPA":  2.3, "i90PA":  4.8},
        {"sku": 20145, "productName": "Korean BBQ Short Rib",          "division": "Meat & Seafood", "rev": 312000, "revPercent":  9.0, "qty": 3100, "pgm": 28.5, "buyers": 3800, "pen":  7.7, "weeklyPA":  1.2, "i90PA":  2.9},
        {"sku": 30087, "productName": "Frozen Dim Sum Assorted 40pc",  "division": "Frozen",         "rev": 198000, "revPercent":  5.7, "qty": 6600, "pgm": 38.2, "buyers": 3500, "pen":  7.1, "weeklyPA":  3.8, "i90PA":  7.2},
        {"sku": 40221, "productName": "Coconut Milk 12-pack",          "division": "Pantry",         "rev": 145000, "revPercent":  4.2, "qty": 4800, "pgm": 41.5, "buyers": 3200, "pen":  6.5, "weeklyPA":  4.2, "i90PA":  9.1},
        {"sku": 50334, "productName": "Bok Choy Fresh Bag 3lb",        "division": "Produce",        "rev":  89000, "revPercent":  2.6, "qty": 8900, "pgm": 36.8, "buyers": 3100, "pen":  6.3, "weeklyPA":  5.6, "i90PA": 11.2},
        {"sku": 60112, "productName": "Instant Ramen Variety 24pk",    "division": "Snacks",         "rev": 112000, "revPercent":  3.2, "qty": 5600, "pgm": 29.3, "buyers": 2900, "pen":  5.9, "weeklyPA":  3.1, "i90PA":  6.4},
        {"sku": 70443, "productName": "Tiger Beer 24-can Pack",        "division": "Beverages",      "rev": 178000, "revPercent":  5.1, "qty": 2800, "pgm": 22.1, "buyers": 2750, "pen":  5.6, "weeklyPA":  1.4, "i90PA":  3.2},
        {"sku": 80156, "productName": "Frozen Potstickers 50pc",       "division": "Frozen",         "rev": 134000, "revPercent":  3.9, "qty": 4450, "pgm": 37.4, "buyers": 2600, "pen":  5.3, "weeklyPA":  3.4, "i90PA":  7.8},
        {"sku": 90278, "productName": "Kikkoman Soy Sauce 1.9L",       "division": "Pantry",         "rev":  76000, "revPercent":  2.2, "qty": 3800, "pgm": 44.2, "buyers": 2400, "pen":  4.9, "weeklyPA":  8.9, "i90PA": 15.3},
        {"sku": 10567, "productName": "Enoki Mushroom 6-pack",         "division": "Produce",        "rev":  67000, "revPercent":  1.9, "qty": 5600, "pgm": 39.1, "buyers": 2200, "pen":  4.5, "weeklyPA":  6.2, "i90PA": 12.7},
    ],
    "Chinese": [
        {"sku": 30087, "productName": "Frozen Dim Sum Assorted 40pc",   "division": "Frozen",         "rev": 142000, "revPercent": 10.1, "qty": 4730, "pgm": 38.2, "buyers": 3200, "pen": 11.2, "weeklyPA":  3.8, "i90PA":  7.2},
        {"sku": 10023, "productName": "Jasmine Rice 25lb",              "division": "Pantry",         "rev": 198000, "revPercent": 14.1, "qty": 6600, "pgm": 32.1, "buyers": 2900, "pen": 10.2, "weeklyPA":  2.3, "i90PA":  4.8},
        {"sku": 11234, "productName": "Char Siu BBQ Pork",              "division": "Meat & Seafood", "rev": 168000, "revPercent": 11.9, "qty": 2800, "pgm": 29.4, "buyers": 2600, "pen":  9.1, "weeklyPA":  1.5, "i90PA":  3.4},
        {"sku": 12456, "productName": "Chinese Broccoli (Gai Lan) 2lb", "division": "Produce",        "rev":  61000, "revPercent":  4.3, "qty": 6100, "pgm": 41.3, "buyers": 2400, "pen":  8.4, "weeklyPA":  6.8, "i90PA": 13.5},
        {"sku": 13678, "productName": "XO Sauce Hoisin Premium",        "division": "Pantry",         "rev":  89000, "revPercent":  6.3, "qty": 2970, "pgm": 46.2, "buyers": 2100, "pen":  7.4, "weeklyPA":  5.1, "i90PA": 10.2},
    ],
    "Korean": [
        {"sku": 20145, "productName": "Korean BBQ Short Rib (Galbi)",  "division": "Meat & Seafood", "rev": 218000, "revPercent": 15.2, "qty": 2180, "pgm": 28.5, "buyers": 3100, "pen": 12.4, "weeklyPA":  1.2, "i90PA":  2.9},
        {"sku": 21234, "productName": "Kimchi Napa Cabbage 5lb Jar",   "division": "Pantry",         "rev": 145000, "revPercent": 10.1, "qty": 4830, "pgm": 38.9, "buyers": 2700, "pen": 10.8, "weeklyPA":  4.5, "i90PA":  9.3},
        {"sku": 22456, "productName": "Gochujang Paste 3kg",           "division": "Pantry",         "rev":  98000, "revPercent":  6.8, "qty": 3267, "pgm": 42.1, "buyers": 2300, "pen":  9.2, "weeklyPA":  6.2, "i90PA": 12.8},
        {"sku": 23678, "productName": "Shin Ramyun 20-pack",           "division": "Snacks",         "rev": 112000, "revPercent":  7.8, "qty": 5600, "pgm": 29.7, "buyers": 2100, "pen":  8.4, "weeklyPA":  3.8, "i90PA":  7.6},
        {"sku": 24890, "productName": "Chadol Baegi Beef Brisket",     "division": "Meat & Seafood", "rev": 167000, "revPercent": 11.6, "qty": 1670, "pgm": 26.3, "buyers": 1900, "pen":  7.6, "weeklyPA":  1.1, "i90PA":  2.4},
    ],
    "Vietnamese": [
        {"sku": 31234, "productName": "Pho Beef Broth Concentrate",    "division": "Pantry",         "rev": 134000, "revPercent": 11.2, "qty": 4467, "pgm": 39.4, "buyers": 2800, "pen": 12.8, "weeklyPA":  5.6, "i90PA": 11.3},
        {"sku": 32456, "productName": "Banh Cuon Rice Noodle Kit",     "division": "Pantry",         "rev":  89000, "revPercent":  7.4, "qty": 4450, "pgm": 36.7, "buyers": 2400, "pen": 11.0, "weeklyPA":  4.2, "i90PA":  8.9},
        {"sku": 33678, "productName": "Fish Sauce Phu Quoc Premium",   "division": "Pantry",         "rev":  76000, "revPercent":  6.3, "qty": 3800, "pgm": 43.5, "buyers": 2100, "pen":  9.6, "weeklyPA":  7.4, "i90PA": 14.8},
        {"sku": 34890, "productName": "Fresh Lemongrass 3-pack",       "division": "Produce",        "rev":  45000, "revPercent":  3.8, "qty": 4500, "pgm": 41.8, "buyers": 1900, "pen":  8.7, "weeklyPA":  8.9, "i90PA": 17.2},
        {"sku": 35012, "productName": "Banh Mi Bread Frozen 6-pack",   "division": "Frozen",         "rev":  67000, "revPercent":  5.6, "qty": 2233, "pgm": 34.2, "buyers": 1700, "pen":  7.8, "weeklyPA":  3.1, "i90PA":  6.8},
    ],
    "Japanese": [
        {"sku": 41234, "productName": "Wagyu Ground Beef 1lb",          "division": "Meat & Seafood", "rev": 198000, "revPercent": 13.7, "qty": 1980, "pgm": 31.2, "buyers": 2500, "pen": 11.8, "weeklyPA":  1.0, "i90PA":  2.3},
        {"sku": 42456, "productName": "White Miso Paste 2.2lb",         "division": "Pantry",         "rev":  89000, "revPercent":  6.2, "qty": 2967, "pgm": 42.6, "buyers": 2200, "pen": 10.4, "weeklyPA":  5.9, "i90PA": 12.1},
        {"sku": 43678, "productName": "Sushi Rice Nishiki 15lb",        "division": "Pantry",         "rev": 145000, "revPercent": 10.0, "qty": 4833, "pgm": 35.4, "buyers": 2000, "pen":  9.5, "weeklyPA":  3.2, "i90PA":  6.7},
        {"sku": 44890, "productName": "Dashi Stock Powder 500g",        "division": "Pantry",         "rev":  67000, "revPercent":  4.6, "qty": 2233, "pgm": 46.8, "buyers": 1800, "pen":  8.5, "weeklyPA":  7.8, "i90PA": 15.9},
        {"sku": 45012, "productName": "Japanese Ramen Noodle Kit 4-pk", "division": "Snacks",         "rev":  78000, "revPercent":  5.4, "qty": 3900, "pgm": 33.7, "buyers": 1650, "pen":  7.8, "weeklyPA":  4.1, "i90PA":  8.3},
    ],
    "Filipino": [
        {"sku": 51234, "productName": "Pork Belly Lechon Seasoned",    "division": "Meat & Seafood", "rev": 178000, "revPercent": 14.3, "qty": 1780, "pgm": 29.6, "buyers": 2400, "pen": 12.6, "weeklyPA":  1.1, "i90PA":  2.5},
        {"sku": 52456, "productName": "Banana Ketchup Jufran 3-pack",  "division": "Pantry",         "rev":  54000, "revPercent":  4.3, "qty": 2700, "pgm": 45.2, "buyers": 2100, "pen": 11.0, "weeklyPA":  8.3, "i90PA": 16.7},
        {"sku": 53678, "productName": "Pancit Canton Noodles 16-pack", "division": "Snacks",         "rev":  89000, "revPercent":  7.2, "qty": 4450, "pgm": 33.4, "buyers": 1900, "pen":  9.9, "weeklyPA":  4.6, "i90PA":  9.3},
        {"sku": 54890, "productName": "Coconut Vinegar Datu Puti 1L",  "division": "Pantry",         "rev":  45000, "revPercent":  3.6, "qty": 2250, "pgm": 42.8, "buyers": 1700, "pen":  8.9, "weeklyPA":  7.5, "i90PA": 15.1},
        {"sku": 55012, "productName": "Bagoong Shrimp Paste 16oz",     "division": "Pantry",         "rev":  67000, "revPercent":  5.4, "qty": 3350, "pgm": 38.7, "buyers": 1550, "pen":  8.1, "weeklyPA":  6.2, "i90PA": 12.4},
    ],
    "Indian": [
        {"sku": 61234, "productName": "Basmati Rice Extra Long 20lb",   "division": "Pantry",         "rev": 245000, "revPercent": 16.2, "qty": 6125, "pgm": 33.8, "buyers": 3200, "pen": 13.4, "weeklyPA":  2.8, "i90PA":  5.7},
        {"sku": 62456, "productName": "Ghee Amul Clarified Butter 1kg", "division": "Dairy",          "rev": 134000, "revPercent":  8.9, "qty": 2233, "pgm": 41.2, "buyers": 2700, "pen": 11.3, "weeklyPA":  5.4, "i90PA": 10.9},
        {"sku": 63678, "productName": "Red Lentils Masoor Dal 4lb",     "division": "Pantry",         "rev":  89000, "revPercent":  5.9, "qty": 2970, "pgm": 38.6, "buyers": 2400, "pen": 10.1, "weeklyPA":  6.7, "i90PA": 13.5},
        {"sku": 64890, "productName": "Garam Masala Spice Blend 14oz",  "division": "Pantry",         "rev":  67000, "revPercent":  4.4, "qty": 3350, "pgm": 47.3, "buyers": 2100, "pen":  8.8, "weeklyPA":  8.9, "i90PA": 17.8},
        {"sku": 65012, "productName": "Paneer Fresh 14oz",              "division": "Dairy",          "rev": 112000, "revPercent":  7.4, "qty": 3733, "pgm": 36.4, "buyers": 1900, "pen":  8.0, "weeklyPA":  4.3, "i90PA":  8.6},
    ],
}
