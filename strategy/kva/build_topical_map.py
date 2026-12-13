"""500-title revenue-weighted topical map for kva-transformer-quotes.com (Koray framework).

Source context: an independent quote network for 1-5,000 kVA transformers. It earns a
supplier referral fee when a buyer purchases (roughly proportional to the unit price)
and retail affiliate commissions on small stock units.

Score = 100 x (deal tier / 5) x intent weight x monetization path weight
Run: python3 strategy/kva/build_topical_map.py  ->  topical-map.csv / topical-map.json
"""
import csv, json, re, os
HERE = os.path.dirname(os.path.abspath(__file__))

# Existing live URLs (from the site's sitemap, Dec 2026). They keep their slugs.
LIVE = {"/sizes/", "/sizes/75-kva-transformer/", "/sizes/75-kva-transformer/price/", "/sizes/75-kva-transformer/brands/",
        "/sizes/500-kva-transformer/", "/sizes/500-kva-transformer/faq/", "/sizes/500-kva-transformer/types/",
        "/sizes/500-kva-transformer/price/", "/sizes/2500-kva-transformer/", "/learn/", "/learn/transformer-lead-times/", "/faq/"}

# Hubs: (key, name, hub slug, hub title)
HUBS = [
 ("size", "Sizes", "/sizes/", "kVA Transformer Sizes: Chart of Standard Ratings, Amps & Uses"),
 ("type", "Types", "/types/", "Transformer Types: Dry-Type, Pad-Mount, Pole-Mount and Specialty Units Compared"),
 ("volt", "Voltages", "/voltages/", "Transformer Voltage Configurations: Primary and Secondary Combinations Explained"),
 ("app", "Applications", "/applications/", "Transformers by Application: Data Centers, EV Charging, Solar and More"),
 ("brand", "Brands", "/brands/", "Transformer Brands: Manufacturers, Catalog Numbers and Lead Times"),
 ("cond", "New, used & surplus", "/used-transformers/", "Used, Reconditioned and Surplus Transformers: How to Buy Safely"),
 ("market", "Lead times & prices", "/learn/transformer-lead-times/", "Transformer Lead Times in 2026 (and How to Get One Faster)"),
 ("calc", "Sizing & calculators", "/calculators/", "Transformer Calculators: kVA, Amps, Breaker, Wire and Fault Current"),
 ("code", "Electrical & code", "/learn/", "Transformer Buying Guides: Lead Times, Sizing & Sourcing"),
 ("buy", "Buying process", "/buying-guide/", "How to Buy a Transformer: From Spec to Energized"),
 ("cmp", "Comparisons", "/compare/", "Transformer Comparisons: Types, Sizes, Materials and Brands"),
 ("state", "States", "/suppliers/", "Transformer Quotes by State: Suppliers, Utilities and Lead Times"),
]
HUBNAME = {k: n for k, n, _, _ in HUBS}

# Intent weight: how close the reader is to requesting a quote.
INTENT = {
 "Hub": 1.00, "Price & for sale": 1.00, "Size guide": 0.90, "State": 0.90, "Type guide": 0.85, "Voltage guide": 0.85,
 "Brand": 0.85, "Lead time": 0.80, "Used & surplus": 0.80, "Application": 0.75, "Comparison": 0.70,
 "Sizing question": 0.65, "Calculator": 0.60, "Buyer guide": 0.60, "FAQ": 0.55, "Market update": 0.50, "Engineering & code": 0.35,
}
CORE = {"Hub", "Price & for sale", "Size guide", "State", "Type guide", "Voltage guide", "Brand", "Lead time", "Used & surplus", "Application", "Comparison"}
INTENT_LABEL = lambda t: ("Transactional" if INTENT[t] >= 0.9 else "Commercial" if INTENT[t] >= 0.7 else "Problem-solving" if INTENT[t] >= 0.55 else "Informational")
# Monetization path: quote request (1.0), quote or retail affiliate link (1.0), retail affiliate only (0.8), no direct path (0.6)
PATH = {"quote": 1.0, "retail": 0.8, "none": 0.6}

def slugify(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower().replace("&", "and").replace(".", "-")).strip("-")[:70].rstrip("-")

rows, seen_t, seen_s = [], set(), set()
def add(title, ptype, hub, deal, slug, attribute, query, path="quote", note="", parent=None):
    if title in seen_t or slug in seen_s:
        return
    seen_t.add(title); seen_s.add(slug)
    iw, pw = INTENT[ptype], PATH[path]
    rows.append(dict(title=title, slug=slug, service=HUBNAME[hub], hub=hub, page_type=ptype,
        section="Core" if ptype in CORE else "Outer", intent=INTENT_LABEL(ptype), attribute=attribute, primary_query=query,
        location=note, local_angle=note, ticket=deal, intent_w=iw, geo_w=pw, path=path,
        score=round(100 * (deal / 5) * iw * pw), status="Live" if slug in LIVE else "Planned", parent_override=parent))

for k, n, s, t in HUBS:
    add(t, "Hub", k, 5 if k in ("size", "type", "volt", "state") else 4, s, "hub", n.lower())

# ------------------------------------------------------------------ sizes
def tier3(k):  # three-phase deal tier by kVA (unit price band)
    return 1 if k <= 45 else 2 if k <= 150 else 3 if k <= 500 else 4 if k <= 1500 else 5
def fmt(k): return ("%g" % k).replace(".", ".")
THREE = [15, 30, 45, 75, 112.5, 150, 225, 300, 500, 750, 1000, 1500, 2000, 2500, 3000, 3750, 5000]
USE = {15: "small panels", 30: "small offices", 45: "tenant spaces", 75: "office floors and kitchens", 112.5: "retail and light industrial",
       150: "restaurants and small plants", 225: "schools and medical offices", 300: "strip centers and shops", 500: "whole buildings",
       750: "plants and large retail", 1000: "hospitals and data halls", 1500: "campuses and factories", 2000: "industrial service",
       2500: "data centers and heavy industry", 3000: "large industrial sites", 3750: "utility-scale solar blocks", 5000: "substations and solar plants"}
for k in THREE:
    f = fmt(k); base = f"/sizes/{f.replace('.', '-')}-kva-transformer/"; t = tier3(k)
    small = k <= 45
    add(f"{f} kVA Transformer: Amps, Breaker & Cable Size, Weight, Dimensions & Price" if k == 500 else
        f"{f} kVA Transformer: Amps, Breaker Size, Weight and Price", "Size guide", "size", t, base, "size", f"{f} kva transformer",
        "retail" if small else "quote", USE[k])
    add(f"{f} kVA Transformer Price", "Price & for sale", "size", t, base + "price/", "price", f"{f} kva transformer price", "retail" if small else "quote", USE[k])
    add(f"{f} kVA Transformer Types", "Type guide", "size", t, base + "types/", "types", f"{f} kva transformer types", "quote", USE[k])
    add(f"{f} kVA Transformers for Sale: New, In Stock and Reconditioned", "Used & surplus", "size", t, base + "for-sale/", "availability", f"{f} kva transformer for sale", "quote", USE[k])
    if k <= 1000:
        add(f"{f} kVA Transformer Brands Compared", "Brand", "size", t, base + "brands/", "brands", f"{f} kva transformer brands", "retail" if small else "quote", USE[k])
    if 75 <= k <= 2500:
        add(f"{f} kVA Transformer FAQ", "FAQ", "size", t, base + "faq/", "questions", f"{f} kva transformer faq", "quote", USE[k])
    if k >= 300:
        add(f"{f} kVA Transformer Lead Time", "Lead time", "size", t, base + "lead-time/", "lead time", f"{f} kva transformer lead time", "quote", USE[k])
    if k >= 225:
        add(f"{f} kVA Transformer Dimensions and Weight", "Size guide", "size", t, base + "dimensions/", "dimensions", f"{f} kva transformer dimensions", "quote", USE[k])
SINGLE = [3, 5, 10, 15, 25, 37.5, 50, 75, 100, 167, 250, 333, 500]
for k in SINGLE:
    f = fmt(k); base = f"/sizes/{f.replace('.', '-')}-kva-single-phase-transformer/"; t = 1 if k <= 50 else 2 if k <= 167 else 3
    add(f"{f} kVA Single-Phase Transformer: Amps, Sizes and Price", "Size guide", "size", t, base, "size", f"{f} kva single phase transformer", "retail" if k <= 25 else "quote")
    add(f"{f} kVA Single-Phase Transformer Price", "Price & for sale", "size", t, base + "price/", "price", f"{f} kva single phase transformer price", "retail" if k <= 25 else "quote")
    if k >= 25:
        add(f"{f} kVA Pole-Mount Transformer for Sale", "Used & surplus", "size", t, base + "pole-mount-for-sale/", "availability", f"{f} kva pole mount transformer for sale")

# ------------------------------------------------------------------ types
TYPES = [  # name, slug, deal tier, path, has price, has lead, has used
 ("Dry-Type Transformers", "dry-type", 2, "quote", 1, 1, 1), ("Pad-Mount Transformers", "pad-mount", 4, "quote", 1, 1, 1),
 ("Pole-Mount Transformers", "pole-mount", 2, "quote", 1, 1, 1), ("Substation Transformers", "substation", 5, "quote", 1, 1, 1),
 ("Unit Substations", "unit-substation", 5, "quote", 1, 1, 0), ("Medium-Voltage Dry-Type Transformers", "medium-voltage-dry-type", 4, "quote", 1, 1, 0),
 ("Cast Resin Transformers", "cast-resin", 4, "quote", 1, 1, 0), ("Solar Step-Up Transformers", "solar-step-up", 5, "quote", 1, 1, 0),
 ("Battery Storage (BESS) Transformers", "bess", 5, "quote", 1, 1, 0), ("K-Rated Transformers", "k-rated", 2, "quote", 1, 0, 0),
 ("Harmonic Mitigating Transformers", "harmonic-mitigating", 2, "quote", 1, 0, 0), ("Drive Isolation Transformers", "drive-isolation", 2, "quote", 1, 0, 0),
 ("Isolation Transformers", "isolation", 1, "retail", 1, 0, 0), ("Buck-Boost Transformers", "buck-boost", 1, "retail", 1, 0, 0),
 ("Control Transformers", "control", 1, "retail", 1, 0, 0), ("NEMA 3R Outdoor Dry-Type Transformers", "nema-3r", 2, "quote", 1, 0, 0),
 ("Mini Power Centers", "mini-power-center", 1, "retail", 1, 0, 0), ("Liquid-Filled Transformers", "liquid-filled", 4, "quote", 1, 1, 1),
 ("Step-Up Transformers", "step-up", 3, "quote", 1, 0, 1), ("Three-Phase Transformers", "three-phase", 3, "quote", 1, 0, 0),
]
for name, s, t, p, pr, lt, us in TYPES:
    base = f"/types/{s}/"; short = name.replace(" Transformers", "").replace("Transformers", "")
    add(f"{name}: Sizes, Prices and Lead Times", "Type guide", "type", t, base, "type", name.lower(), p)
    if pr: add(f"{short} Transformer Price Guide".replace("Unit Substations Transformer", "Unit Substation").replace("Mini Power Centers Transformer", "Mini Power Center"), "Price & for sale", "type", t, base + "price/", "price", f"{name.lower()} price", p)
    if lt: add(f"{short} Transformer Lead Times".replace("Unit Substations Transformer", "Unit Substation"), "Lead time", "type", t, base + "lead-time/", "lead time", f"{name.lower()} lead time", p)
    if us: add(f"Used and Reconditioned {name}", "Used & surplus", "type", t, base + "used/", "condition", f"used {name.lower()}", p)
# type x size where buyers search both
for k in [225, 300, 500, 750, 1000, 1500, 2000, 2500]:
    f = fmt(k)
    add(f"{f} kVA Pad-Mount Transformer", "Type guide", "type", tier3(k), f"/types/pad-mount/{f}-kva/", "type x size", f"{f} kva pad mount transformer")
for k in [75, 112.5, 150, 225, 300, 500]:
    f = fmt(k)
    add(f"{f} kVA Dry-Type Transformer", "Type guide", "type", tier3(k), f"/types/dry-type/{f.replace('.', '-')}-kva/", "type x size", f"{f} kva dry type transformer")
for k in [1000, 2000, 2500, 3000, 3750, 5000]:
    f = fmt(k)
    add(f"{f} kVA Solar Step-Up Transformer", "Type guide", "type", 5, f"/types/solar-step-up/{f}-kva/", "type x size", f"{f} kva solar transformer")

# ------------------------------------------------------------------ voltages
VOLTS = [("480V to 208Y/120V Transformer", 2, 1), ("480V to 240/120V Transformer", 2, 1), ("208V to 480V Step-Up Transformer", 2, 1),
 ("240V to 480V Step-Up Transformer", 2, 0), ("600V to 208Y/120V Transformer", 2, 0), ("480V to 600V Transformer", 2, 0),
 ("12.47 kV to 480Y/277V Transformer", 4, 1), ("13.2 kV to 480Y/277V Transformer", 4, 1), ("13.8 kV to 480Y/277V Transformer", 4, 0),
 ("4,160V to 480V Transformer", 4, 1), ("24.94 kV to 480Y/277V Transformer", 4, 0), ("34.5 kV to 480Y/277V Transformer", 5, 0),
 ("34.5 kV to 690V Solar Transformer", 5, 1), ("480V to 120/240V Single-Phase Transformer", 1, 0), ("277V to 120V Transformer", 1, 0),
 ("480Y/277V to 208Y/120V Transformer", 2, 0), ("4,160V to 13.8 kV Step-Up Transformer", 5, 0), ("12.47 kV to 208Y/120V Transformer", 3, 1)]
for name, t, pr in VOLTS:
    s = slugify(name.replace(" Transformer", "")); base = f"/voltages/{s}/"
    add(name, "Voltage guide", "volt", t, base, "voltage", name.lower(), "retail" if t == 1 else "quote")
    if pr: add(name.replace("Transformer", "Transformer Price"), "Price & for sale", "volt", t, base + "price/", "price", name.lower() + " price")

# ------------------------------------------------------------------ applications
APPS = [("Data Centers", 5), ("EV Fast Charging", 4), ("Utility-Scale Solar", 5), ("Battery Energy Storage", 5), ("Commercial Solar", 4),
 ("Crypto Mining", 5), ("Hydrogen Electrolyzers", 5), ("Wind Farms", 5), ("Hospitals", 4), ("Manufacturing Plants", 4), ("Oil and Gas Sites", 4),
 ("Water and Wastewater Plants", 4), ("Mines", 4), ("Airports", 4), ("Cannabis Grow Facilities", 3), ("Cold Storage Warehouses", 3), ("Schools", 3),
 ("Multifamily Buildings", 3), ("Office Buildings", 3), ("Retail Centers", 3), ("Warehouses and Distribution Centers", 3), ("Farms and Irrigation", 3),
 ("Construction Temporary Power", 2), ("RV Parks and Campgrounds", 2), ("Marinas", 2), ("Car Washes", 2), ("Restaurants", 2), ("Film and Event Power", 2)]
for name, t in APPS:
    add(f"Transformers for {name}: Sizes, Types and Prices", "Application", "app", t, f"/applications/{slugify(name)}/", "application", f"transformer for {name.lower()}")
QS = [("What Size Transformer for a DC Fast Charger?", 4), ("What Size Transformer for 10 Level 2 EV Chargers?", 3), ("Transformer Size for a 1 MW Solar Array", 5),
 ("Transformer Size for a 5 MW Solar Farm", 5), ("Transformer Size for a 2 MWh Battery System", 5), ("Transformer Size for 100 Bitcoin Miners", 5),
 ("Transformer Size for a 5 MW Data Hall", 5), ("What Size Transformer for a 100 HP Motor?", 2), ("What Size Transformer for a 400 A Panel?", 2),
 ("What Size Transformer for a 200 A Service?", 2), ("What Size Transformer for a CNC Machine?", 1), ("What Size Transformer for a Welder?", 1),
 ("What Size Transformer for a Chiller?", 3), ("Transformer Size for a 50-Unit Apartment Building", 3), ("Transformer Size for a Commercial Kitchen", 2),
 ("Transformer for an MRI or Imaging Suite", 3), ("Transformer Size for a Grain Dryer", 2), ("Transformer Size for an Elevator", 2),
 ("Transformer Size for a Server Room", 2), ("Transformer Size for a Pump Station", 3), ("Transformer Size for a Car Wash", 2), ("Transformer Size for a Cannabis Grow Room", 3)]
for q, t in QS:
    add(q, "Sizing question", "app", t, f"/learn/{slugify(q)}/", "sizing", q.lower().rstrip("?"))

# ------------------------------------------------------------------ brands (identification only; not affiliated)
BRANDS = [("Square D", 2), ("Eaton", 3), ("Siemens", 3), ("Hitachi Energy", 5), ("Prolec GE", 4), ("Howard Industries", 3), ("ERMCO", 3),
 ("Acme Electric", 1), ("Hammond Power Solutions", 2), ("Federal Pacific", 2), ("Marcus Transformer", 1), ("Jefferson Electric", 1),
 ("Olsun Electrics", 3), ("Virginia Transformer", 5), ("JST Power Equipment", 4), ("Pioneer Power Solutions", 4), ("WEG", 4), ("Maddox Transformer", 3)]
for b, t in BRANDS:
    s = slugify(b)
    add(f"{b} Transformers: Sizes, Catalog Numbers and Lead Times", "Brand", "brand", t, f"/brands/{s}/", "brand", f"{b.lower()} transformer", "retail" if t == 1 else "quote")
    if t >= 2:
        add(f"{b} Transformer Price List", "Price & for sale", "brand", t, f"/brands/{s}/price/", "price", f"{b.lower()} transformer price")
for a, b, t in [("Square D", "Eaton", 2), ("Eaton", "Siemens", 3), ("Hammond", "Acme", 1), ("Howard", "ERMCO", 3), ("Virginia Transformer", "Hitachi Energy", 5), ("Prolec GE", "Howard", 4)]:
    add(f"{a} vs {b} Transformers", "Comparison", "brand", t, f"/compare/{slugify(a)}-vs-{slugify(b)}/", "brand comparison", f"{a.lower()} vs {b.lower()} transformer")

# ------------------------------------------------------------------ condition & sourcing
COND = [("New vs Reconditioned vs Surplus Transformers", 3), ("How to Buy a Used Transformer Without Buying Its Problems", 3), ("Transformer Rental: When Renting Beats Buying", 3),
 ("Sell Your Used Transformer: How Buyback Pricing Works", 3), ("Remanufactured Transformer Testing: What a Rebuild Should Include", 3),
 ("New Old Stock Transformers Explained", 3), ("Surplus Transformer Prices", 3), ("Refurbished vs Remanufactured Transformers", 3),
 ("PCB Testing for Used Oil-Filled Transformers", 3), ("Transformer Warranties: New vs Reconditioned", 3), ("Emergency Transformer Replacement", 4),
 ("Spare Transformer Strategy for Critical Facilities", 4), ("Buy America and BABA Rules for Transformers", 4), ("Imported vs Domestic Transformers", 3),
 ("Used Transformer Inspection Checklist", 3), ("In-Stock Transformers: How to Find Units Ready to Ship", 4), ("Transformer Leasing vs Buying", 3),
 ("Do Reconditioned Transformers Meet DOE Efficiency Rules?", 3)]
for t, d in COND:
    add(t, "Used & surplus", "cond", d, f"/learn/{slugify(t.split(':')[0])}/", "condition", t.lower().split(":")[0])

# ------------------------------------------------------------------ lead times & prices (market)
MKT = [("Pad-Mount Transformer Lead Times", "Lead time", 4), ("Why Is There a Transformer Shortage?", "Market update", 4),
 ("Transformer Price Increases Since 2020", "Market update", 4), ("Transformer Price Index: Quarterly Update", "Market update", 4),
 ("Grain-Oriented Electrical Steel and Transformer Supply", "Market update", 4), ("How to Get a Transformer Faster", "Lead time", 4),
 ("Utility-Owned vs Customer-Owned Transformer Delays", "Lead time", 4), ("DOE Distribution Transformer Efficiency Rules and Prices", "Market update", 3),
 ("Transformer Lead Times by Size", "Lead time", 4), ("Transformer Market Outlook for 2027", "Market update", 4),
 ("Budget Pricing vs Firm Transformer Quotes", "Buyer guide", 3), ("Transformer Price Escalation Clauses", "Buyer guide", 4)]
for t, p, d in MKT:
    add(t, p, "market", d, f"/learn/{slugify(t)}/", "market", t.lower())

# ------------------------------------------------------------------ calculators & sizing
CALC = [("kVA Sizing Calculator", "Calculator", 3), ("Transformer Amps Calculator", "Calculator", 2), ("kVA to kW Calculator", "Calculator", 2),
 ("kW to kVA Calculator", "Calculator", 2), ("kVA to Amps Chart", "Calculator", 2), ("Transformer Breaker Size Calculator", "Calculator", 2),
 ("Transformer Wire Size Calculator", "Calculator", 2), ("Transformer Fault Current Calculator", "Calculator", 3), ("Primary Fuse Size Calculator", "Calculator", 3),
 ("Buck-Boost Transformer Calculator", "Calculator", 1), ("Voltage Drop Calculator for Transformer Feeders", "Calculator", 2), ("Transformer Losses and Running Cost Calculator", "Calculator", 3),
 ("How to Size a Transformer", "Sizing question", 3), ("How to Calculate Transformer kVA for Your Load", "Sizing question", 3), ("Sizing a Transformer for Motor Loads", "Sizing question", 3),
 ("Sizing for Harmonic Loads and K-Factor", "Sizing question", 2), ("The 80% Rule for Transformer Loading", "Sizing question", 2), ("Is an Oversized Transformer a Problem?", "Sizing question", 2),
 ("Signs Your Transformer Is Undersized", "Sizing question", 3), ("Single-Phase Loads on a Three-Phase Transformer", "Sizing question", 2), ("Standard kVA Ratings Explained", "Sizing question", 3),
 ("Demand Factor and Diversity in Transformer Sizing", "Sizing question", 3), ("Sizing a Transformer for Future Growth", "Sizing question", 3), ("Altitude and Temperature Derating for Transformers", "Sizing question", 2)]
for t, p, d in CALC:
    add(t, p, "calc", d, f"/calculators/{slugify(t)}/" if p == "Calculator" else f"/learn/{slugify(t)}/", "sizing", t.lower(), "quote" if d >= 2 else "retail")

# ------------------------------------------------------------------ electrical & code (outer)
CODE = ["NEC 450.3: Transformer Overcurrent Protection", "Transformer Secondary Conductor Tap Rules (NEC 240.21(C))", "Grounding a Separately Derived System (NEC 250.30)",
 "Transformer Clearances and Working Space", "Transformer Vaults: When They Are Required", "Transformer Impedance (%Z) Explained", "Available Fault Current at the Transformer",
 "K-Factor Explained", "Harmonics and Transformer Heating", "Temperature Rise Ratings: 80, 115 and 150 °C", "BIL Ratings Explained", "Transformer Taps: How to Adjust Voltage",
 "Delta-Wye vs Wye-Wye Connections", "Transformer Vector Groups", "FR3 Natural Ester vs Mineral Oil", "No-Load and Load Losses", "Transformer Inrush Current",
 "Paralleling Transformers", "How to Read a Transformer Nameplate", "Copper vs Aluminum Windings", "Transformer Cooling Classes: ONAN, ONAF and AA/FA",
 "Transformer Sound Levels", "Seismic Ratings for Transformers", "NEMA Enclosure Types for Transformers", "UL 1561 and UL 1562 Listings", "IEEE C57.12.00 Basics",
 "Loop-Feed vs Radial-Feed Pad-Mounts", "Dead-Front vs Live-Front Pad-Mounts", "Bay-O-Net Fuses and Current-Limiting Fuses", "Dissolved Gas Analysis (DGA) for Transformers",
 "Transformer Turns Ratio (TTR) Testing", "Insulation Resistance Testing", "Transformer Commissioning Checklist", "How Long Do Transformers Last?",
 "Overloading a Transformer: IEEE C57.91 Guide", "Why Transformers Hum", "Why Transformers Overheat", "Common Causes of Transformer Failure", "Transformer Maintenance Schedule",
 "Oil Spill Containment (SPCC) for Transformers", "Fire Separation for Oil-Filled Transformers", "Transformer Pad and Foundation Requirements", "Grounding Pad-Mount Transformers",
 "Three-Phase Transformer Banks from Single-Phase Units", "Autotransformers vs Isolation Transformers Explained"]
for t in CODE:
    add(t, "Engineering & code", "code", 3, f"/learn/{slugify(t.split(':')[0])}/", "concept", t.lower().split(":")[0], "none")

# ------------------------------------------------------------------ buying process
BUY = ["What to Include in a Transformer Quote Request", "How to Read a Transformer Quote", "Transformer Submittals: What Engineers Check", "\"Or Equal\" Substitutions on Transformer Specs",
 "Utility Service Requirements for Customer-Owned Transformers", "Who Pays for the Transformer: Utility or Owner?", "Transformer Installation Cost", "Transformer Freight, Rigging and Crane Costs",
 "Receiving and Inspecting a Transformer on Delivery", "How to Store a Transformer Before Installation", "Transformer Warranty Claims", "Payment Terms on Transformer Orders",
 "Planning an Energize Date Around Transformer Lead Times", "Bidding Transformer Jobs as an Electrical Contractor", "How Engineers Specify Transformers", "Transformer Procurement Checklist",
 "Transformer Permits and Inspections", "How Utility Pad-Mount Installation Works", "Tariffs and Transformer Prices", "Insurance for Transformer Shipments"]
for t in BUY:
    add(t, "Buyer guide", "buy", 3, f"/buying-guide/{slugify(t)}/", "buying step", t.lower())

# ------------------------------------------------------------------ comparisons
CMP = [("Dry-Type vs Liquid-Filled Transformers", 3), ("Pad-Mount vs Pole-Mount Transformers", 3), ("Pad-Mount Transformer vs Unit Substation", 5),
 ("Copper vs Aluminum Transformers: Price and Performance", 2), ("Single-Phase vs Three-Phase Transformers", 2), ("Cast Resin vs VPI Dry-Type Transformers", 4),
 ("K-4 vs K-13 Transformers", 2), ("Buck-Boost vs Isolation Transformers", 1), ("Mineral Oil vs FR3 Transformers", 4), ("Step-Up vs Step-Down Transformers", 2),
 ("Indoor vs Outdoor Transformers", 2), ("Transformer vs Generator for Temporary Power", 2)]
SIZES_CMP = [(45, 75), (75, 112.5), (112.5, 150), (150, 225), (225, 300), (300, 500), (500, 750), (750, 1000), (1000, 1500), (1500, 2000), (2000, 2500), (2500, 3000)]
for t, d in CMP:
    add(t, "Comparison", "cmp", d, f"/compare/{slugify(t.split(':')[0])}/", "comparison", t.lower().split(":")[0])
for a, b in SIZES_CMP:
    add(f"{fmt(a)} kVA vs {fmt(b)} kVA Transformer", "Comparison", "cmp", tier3(b), f"/compare/{fmt(a).replace('.', '-')}-vs-{fmt(b).replace('.', '-')}-kva-transformer/", "size comparison", f"{fmt(a)} vs {fmt(b)} kva transformer")

# ------------------------------------------------------------------ states (utility angle)
STATES = [("Texas", "Oncor and CenterPoint service rules; ERCOT solar and storage build-out"), ("California", "PG&E, SCE and SDG&E service requirements; solar and storage"),
 ("Florida", "FPL and Duke Energy Florida requirements; hurricane-rated pads"), ("Arizona", "APS, SRP and TEP rules; data center and solar demand"),
 ("Georgia", "Georgia Power requirements; data center growth"), ("North Carolina", "Duke Energy requirements; solar build-out"), ("Ohio", "AEP Ohio and FirstEnergy rules; data centers and manufacturing"),
 ("Virginia", "Dominion Energy requirements; the largest US data center market"), ("Illinois", "ComEd and Ameren requirements; data centers and industry"),
 ("New York", "Con Edison network rules and National Grid requirements"), ("Pennsylvania", "PECO and PPL requirements; manufacturing and data centers"), ("Nevada", "NV Energy rules; solar and data centers"),
 ("Colorado", "Xcel Energy requirements; solar and EV charging"), ("Washington", "PSE and Seattle City Light requirements; data centers"), ("Michigan", "DTE and Consumers Energy requirements; EV manufacturing")]
for st, angle in STATES:
    add(f"Transformer Quotes in {st}: Suppliers, Lead Times and Utility Requirements", "State", "state", 3, f"/suppliers/{slugify(st)}/", "service area", f"transformer suppliers {st.lower()}", "quote", angle)

# ------------------------------------------------------------------ existing pages not generated above
add("Transformer Lead Times in 2026 (and How to Get One Faster)", "Lead time", "market", 4, "/learn/transformer-lead-times-hub-dup/", "lead time", "transformer lead times")  # hub already added; dup guard
rows = [r for r in rows if not r["slug"].endswith("-hub-dup/")]
add("Transformer FAQ", "FAQ", "code", 3, "/faq/", "questions", "transformer faq")

# ------------------------------------------------------------------ trim to 500 (never drop live pages or hubs)
keep = [r for r in rows if r["status"] == "Live" or r["page_type"] == "Hub"]
rest = sorted([r for r in rows if r not in keep], key=lambda r: (-r["score"], r["title"]))
rows = keep + rest[:500 - len(keep)]
assert len(rows) == 500, len(rows)

# ------------------------------------------------------------------ hierarchy, bridges, waves
hub_slug = {k: s for k, _, s, _ in HUBS}
by_slug = {r["slug"]: r for r in rows}
def parent_of(r):
    if r["page_type"] == "Hub":
        return "/"
    s = r["slug"]
    if s.startswith("/sizes/") and s.count("/") > 3:   # size child -> size guide
        return "/".join(s.split("/")[:3]) + "/"
    if s.startswith("/types/") and s.count("/") > 3:
        return "/".join(s.split("/")[:3]) + "/"
    if s.startswith("/voltages/") and s.count("/") > 3:
        return "/".join(s.split("/")[:3]) + "/"
    if s.startswith("/brands/") and s.count("/") > 3:
        return "/".join(s.split("/")[:3]) + "/"
    return hub_slug[r["hub"]]
for r in rows:
    p = parent_of(r)
    r["parent"] = p if p in by_slug or p == "/" else hub_slug[r["hub"]]
# Every outer or question page bridges to a money page: the price page of the size it implies, else the quote form.
price_pages = [r for r in rows if r["page_type"] == "Price & for sale"]
def bridge(r):
    m = re.search(r"(\d[\d.,]*) ?(kVA|MW)", r["title"])
    if m and m.group(2) == "kVA":
        k = m.group(1).replace(",", "")
        s = f"/sizes/{k.replace('.', '-')}-kva-transformer/price/"
        if s in by_slug and s != r["slug"]:
            return s
    if r["hub"] in ("code", "calc", "app", "buy", "market", "cond", "cmp"):
        return "/#quote"
    return ""
for r in rows:
    links = [r["parent"]] if r["parent"] != "/" else []
    b = bridge(r)
    if b and b not in links:
        links.append(b)
    r["links_to"] = " ".join(links)

live = [r for r in rows if r["status"] == "Live"]
planned = [r for r in rows if r["status"] != "Live"]
# Wave 1: missing hubs + core size guides and price pages for the most bought sizes, then score.
seed_sizes = {"/sizes/%s-kva-transformer/%s" % (k, c) for k in ["45", "112-5", "150", "225", "300", "750", "1000", "1500", "2000", "3000"] for c in ("", "price/")}
seed = [r for r in planned if r["page_type"] == "Hub" or r["slug"] in seed_sizes or r["slug"] in {"/types/pad-mount/", "/types/dry-type/", "/types/pole-mount/", "/types/substation/", "/calculators/kva-sizing-calculator/"}]
seed_ids = {id(r) for r in seed}
ranked = sorted(seed, key=lambda r: (r["page_type"] != "Hub", -r["score"])) + sorted([r for r in planned if id(r) not in seed_ids], key=lambda r: (-r["score"], r["title"]))
WAVES = [(1, 80), (2, 120), (3, 140), (4, 10 ** 6)]
i = 0
for w, n in WAVES:
    for r in ranked[i:i + n]:
        r["wave"] = w
    i += n
for r in live:
    r["wave"] = 0
order = {id(r): j for j, r in enumerate(live + ranked)}
rows.sort(key=lambda r: (r["wave"], order[id(r)]))
for j, r in enumerate(rows, 1):
    r["id"] = j
    r["priority"] = "P1" if r["score"] >= 60 else "P2" if r["score"] >= 40 else "P3" if r["score"] >= 20 else "P4"
    r["funnel"] = {"Transactional": "Decision", "Commercial": "Consideration"}.get(r["intent"], "Awareness")

cols = ["id", "title", "slug", "status", "service", "page_type", "section", "intent", "funnel", "attribute", "primary_query",
        "location", "local_angle", "ticket", "intent_w", "geo_w", "path", "score", "priority", "wave", "parent", "links_to"]
with open(os.path.join(HERE, "topical-map.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
with open(os.path.join(HERE, "topical-map.json"), "w", encoding="utf-8") as f:
    f.write("[\n" + ",\n".join(json.dumps({c: r[c] for c in cols}, ensure_ascii=False) for r in rows) + "\n]\n")

from collections import Counter
tot = sum(r["score"] for r in rows)
print("rows", len(rows), "live", len(live), "trimmed", len(keep) + len(rest) - 500)
for w in range(5):
    x = [r for r in rows if r["wave"] == w]
    print("wave", w, len(x), "share %d%%" % round(100 * sum(r["score"] for r in x) / tot), Counter(r["page_type"] for r in x).most_common(4))
print("hubs", Counter(r["service"] for r in rows))
print("section", Counter(r["section"] for r in rows))
