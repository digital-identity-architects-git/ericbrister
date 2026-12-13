"""Build a 500-title, revenue-weighted topical map (Koray semantic SEO framework).

Example business: a New York foundation & structural contractor.
Edit SERVICES (ticket tiers), LOCATIONS and the title lists, then run:
    python3 strategy/build_topical_map.py
Outputs strategy/topical-map.csv and strategy/topical-map.json.
"""
import csv, json, re, os

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- inputs
# key: (display name, ticket tier 1-5, typical job value - an assumption to replace)
SERVICES = {
    "helical":   ("Helical piles", 5, "$25k–$150k"),
    "micro":     ("Micropiles", 5, "$40k–$250k"),
    "driven":    ("Driven piles", 5, "$75k–$500k"),
    "underpin":  ("Underpinning", 5, "$30k–$200k"),
    "seawall":   ("Seawalls & bulkheads", 5, "$40k–$300k"),
    "shoring":   ("Shoring & excavation support", 4, "$20k–$150k"),
    "repair":    ("Foundation repair", 4, "$8k–$60k"),
    "retain":    ("Retaining walls", 3, "$10k–$80k"),
    "water":     ("Basement waterproofing", 3, "$5k–$30k"),
    "geo":       ("Geotechnical soil testing", 3, "$3k–$25k, gateway to pile work"),
    "loadtest":  ("Pile load testing", 3, "$10k–$60k"),
    "crack":     ("Foundation crack repair", 2, "$800–$8k"),
    "slab":      ("Slab lifting & leveling", 2, "$1.5k–$12k"),
}

# Search-intent weight: how close the reader is to calling.
INTENT = {
    "Service hub": (1.00, "Transactional", "Decision"),
    "Service × location": (1.00, "Transactional", "Decision"),
    "Cost guide": (0.90, "Commercial", "Decision"),
    "Comparison": (0.80, "Commercial", "Consideration"),
    "Property type": (0.80, "Commercial", "Consideration"),
    "Problem & symptom": (0.70, "Problem-aware", "Consideration"),
    "Case study": (0.65, "Commercial", "Consideration"),
    "Buyer guide": (0.60, "Commercial", "Consideration"),
    "Process": (0.55, "Informational", "Awareness"),
    "Permits & code": (0.55, "Informational", "Awareness"),
    "Soil & site": (0.45, "Informational", "Awareness"),
    "Engineering basics": (0.35, "Informational", "Awareness"),
    "Seasonal": (0.35, "Informational", "Awareness"),
}
CORE_TYPES = {"Service hub", "Service × location", "Cost guide", "Comparison", "Property type", "Problem & symptom", "Case study"}

# Geo weight: core market 1.0, secondary 0.8, no location 0.9.
LOCATIONS = {
    "Manhattan": (1.0, "Shallow schist bedrock in Midtown and Downtown; deep fill and tight lot lines"),
    "Brooklyn": (1.0, "Brownstone row houses on shared party walls; fill soils near the waterfront"),
    "Queens": (1.0, "Glacial outwash sands; high water table in southeast Queens"),
    "The Bronx": (1.0, "Rock outcrops beside deep soft soils; pre-war masonry buildings"),
    "Staten Island": (1.0, "Post-Sandy rebuilding and flood-zone elevation on the East Shore"),
    "Nassau County": (1.0, "South Shore flood zones and bulkheads; North Shore slopes and clay"),
    "Suffolk County": (1.0, "Sandy glacial soils, bay-front bulkheads and East End estates"),
    "Westchester County": (0.8, "Shallow rock and sloped lots; retaining walls and drainage"),
}
LI_TOWNS = [
    ("Hempstead", "South Shore canals and high groundwater"), ("Oyster Bay", "North Shore bluffs and estate homes"),
    ("North Hempstead", "Peninsula slopes and older colonials"), ("Huntington", "Harbor-front homes and hillside lots"),
    ("Babylon", "Canal-front homes in flood zones"), ("Islip", "Great South Bay bulkheads"),
    ("Brookhaven", "Largest town by area; mixed soils from North to South Shore"),
    ("Smithtown", "Nissequogue River valley and steep lots"), ("Southampton", "Oceanfront and bayfront estates"),
    ("East Hampton", "Dune-side construction rules and large new builds"), ("Long Beach", "Barrier-island homes rebuilt after Sandy"),
    ("Glen Cove", "Waterfront redevelopment and older foundations"),
    ("Freeport", "Nautical Mile canals and flood-zone homes"), ("Massapequa", "South Shore canals and post-Sandy elevations"),
    ("Port Washington", "Manhasset Bay waterfront and hillside lots"), ("Great Neck", "Older brick homes on sloped North Shore lots"),
    ("Garden City", "Pre-war homes on sandy outwash soils"), ("Riverhead", "Peconic River and North Fork farm-to-residential sites"),
]
NASSAU = {"Hempstead", "Oyster Bay", "North Hempstead", "Long Beach", "Glen Cove", "Freeport", "Massapequa", "Port Washington", "Great Neck", "Garden City"}
def county_of(town):
    if town in LOCATIONS or not town:
        return ""
    if town in {t for t, _ in WESTCHESTER_TOWNS}:
        return "Westchester County"
    return "Nassau County" if town in NASSAU else "Suffolk County"
WESTCHESTER_TOWNS = [
    ("Yonkers", "Steep Hudson-side lots and shallow rock"), ("New Rochelle", "Long Island Sound waterfront and rock outcrops"),
    ("White Plains", "Commercial redevelopment over mixed fill"), ("Scarsdale", "Large older homes with stone foundations"),
]

def slug(t):
    s = re.sub(r"[^a-z0-9]+", "-", t.lower().replace("&", "and").replace("×", "x")).strip("-")
    return "/" + s[:70].rstrip("-") + "/"

rows, seen = [], set()
def add(title, ptype, cluster, attribute, query, location="", geo=0.9, ticket=None, angle=""):
    if title in seen:
        return
    seen.add(title)
    t = ticket if ticket is not None else SERVICES[cluster][1]
    iw, intent, funnel = INTENT[ptype]
    score = round(100 * (t / 5) * iw * geo)
    rows.append(dict(title=title, slug=slug(title), cluster=cluster, service=SERVICES[cluster][0], page_type=ptype,
                     section="Core" if ptype in CORE_TYPES else "Outer", intent=intent, funnel=funnel,
                     attribute=attribute, primary_query=query, location=location, local_angle=angle,
                     ticket=t, intent_w=iw, geo_w=geo, score=score))

# ---------------------------------------------------------------- service attribute pages
# (title, page type, EAV attribute, primary query)
ATTR = {
 "helical": [
  ("Helical Pile Contractors in New York", "Service hub", "provider", "helical pile contractors ny"),
  ("Helical Piles Cost in New York: Price per Pile and per Project", "Cost guide", "cost", "helical piles cost"),
  ("How Helical Piles Are Installed, Step by Step", "Process", "installation process", "how are helical piles installed"),
  ("Helical Pile Load Capacity: How Torque Predicts Strength", "Engineering basics", "load capacity", "helical pile load capacity"),
  ("How Deep Do Helical Piles Go?", "Process", "depth", "how deep do helical piles go"),
  ("Helical Piles for Home Additions and Decks", "Property type", "use case", "helical piles for additions"),
  ("Helical Piles for Underpinning an Existing Foundation", "Property type", "use case", "helical pier underpinning"),
  ("How Long Do Helical Piles Last? Corrosion and Lifespan", "Engineering basics", "lifespan", "how long do helical piles last"),
  ("Helical Pile Inspection and Special Inspection Requirements in NYC", "Permits & code", "inspection", "helical pile inspection nyc"),
  ("Pros and Cons of Helical Piles", "Comparison", "advantages", "helical piles pros and cons"),
 ],
 "micro": [
  ("Micropile Contractors in New York", "Service hub", "provider", "micropile contractors ny"),
  ("Micropiles Cost Guide: What to Expect and How to Estimate Your Project", "Cost guide", "cost", "micropiles cost"),
  ("How Micropiles Are Drilled and Grouted", "Process", "installation process", "micropile installation"),
  ("Micropiles in Tight-Access and Low-Headroom Spaces", "Property type", "use case", "low headroom micropiles"),
  ("Micropiles for Building Additions on Existing Foundations", "Property type", "use case", "micropiles for building additions"),
  ("Micropile Design Basics: Bond Zone, Casing and Capacity", "Engineering basics", "design", "micropile design"),
  ("When Are Micropiles the Right Foundation Choice?", "Problem & symptom", "selection criteria", "when to use micropiles"),
  ("Micropile Load Testing Requirements", "Permits & code", "testing", "micropile load test"),
  ("Micropiles for Seismic and Uplift Loads", "Engineering basics", "load type", "micropiles uplift"),
 ],
 "driven": [
  ("Driven Pile Contractors in New York", "Service hub", "provider", "pile driving contractors ny"),
  ("Driven Piles Cost in New York", "Cost guide", "cost", "pile driving cost"),
  ("How Pile Driving Works", "Process", "installation process", "how does pile driving work"),
  ("Timber, Steel H-Pile and Concrete Piles Compared", "Comparison", "material", "types of driven piles"),
  ("Pile Driving Vibration Monitoring Near Neighboring Buildings", "Permits & code", "vibration", "pile driving vibration monitoring"),
  ("Driven Piles for Commercial and Multifamily Buildings", "Property type", "use case", "driven piles commercial building"),
  ("Pile Driving Noise Rules in NYC", "Permits & code", "noise", "pile driving noise nyc"),
  ("How Pile Refusal and Set Criteria Work", "Engineering basics", "termination criteria", "pile refusal criteria"),
 ],
 "underpin": [
  ("Underpinning Contractors in New York", "Service hub", "provider", "underpinning contractors nyc"),
  ("Underpinning Cost in NYC: Per Linear Foot and Per Project", "Cost guide", "cost", "underpinning cost nyc"),
  ("How Underpinning Works: Pins, Sequence and Shoring", "Process", "process", "how does underpinning work"),
  ("Signs Your Foundation Needs Underpinning", "Problem & symptom", "symptoms", "signs you need underpinning"),
  ("Underpinning to Lower a Basement: Adding Ceiling Height", "Property type", "use case", "basement lowering underpinning"),
  ("Underpinning Permits and DOB Requirements in NYC", "Permits & code", "permits", "underpinning permit nyc"),
  ("Mass Concrete vs Pier and Beam Underpinning", "Comparison", "method", "types of underpinning"),
  ("How Long Does Underpinning Take?", "Process", "duration", "how long does underpinning take"),
  ("Protecting the Building Next Door During Underpinning", "Permits & code", "adjacent protection", "underpinning adjacent building"),
  ("Does Underpinning Affect Property Value?", "Buyer guide", "property value", "underpinning property value"),
 ],
 "seawall": [
  ("Seawall and Bulkhead Contractors on Long Island", "Service hub", "provider", "bulkhead contractors long island"),
  ("Bulkhead Replacement Cost on Long Island", "Cost guide", "cost", "bulkhead replacement cost"),
  ("Seawall Construction Cost per Linear Foot", "Cost guide", "cost per foot", "seawall cost per foot"),
  ("Signs Your Bulkhead Is Failing", "Problem & symptom", "failure signs", "bulkhead failing signs"),
  ("Vinyl vs Timber vs Steel Bulkheads", "Comparison", "material", "vinyl vs wood bulkhead"),
  ("Bulkhead Permits: NYS DEC, Army Corps and Town Approvals", "Permits & code", "permits", "bulkhead permit long island"),
  ("How Bulkhead Replacement Works", "Process", "process", "bulkhead replacement process"),
  ("Bulkhead vs Living Shoreline vs Riprap", "Comparison", "alternatives", "living shoreline vs bulkhead"),
  ("How Long Does a Bulkhead Last?", "Engineering basics", "lifespan", "how long does a bulkhead last"),
  ("Raising a Bulkhead for Sea Level Rise", "Property type", "elevation", "raise bulkhead height"),
 ],
 "shoring": [
  ("Shoring and Excavation Support Contractors in NYC", "Service hub", "provider", "excavation support contractors nyc"),
  ("Excavation Shoring Cost in New York", "Cost guide", "cost", "shoring cost"),
  ("Soldier Pile and Lagging Walls Explained", "Engineering basics", "method", "soldier pile and lagging"),
  ("Sheet Piling vs Soldier Pile Walls", "Comparison", "method", "sheet pile vs soldier pile"),
  ("SOE Plans: What NYC DOB Requires for Support of Excavation", "Permits & code", "permits", "support of excavation nyc dob"),
  ("Dewatering During Excavation in High Water Table Areas", "Soil & site", "groundwater", "construction dewatering"),
  ("Excavation Monitoring for Adjacent Buildings", "Permits & code", "monitoring", "adjacent building monitoring"),
 ],
 "repair": [
  ("Foundation Repair Contractors in New York", "Service hub", "provider", "foundation repair ny"),
  ("Foundation Repair Cost in New York", "Cost guide", "cost", "foundation repair cost"),
  ("Signs of Foundation Problems in a House", "Problem & symptom", "symptoms", "signs of foundation problems"),
  ("How Foundation Repair Works, From Inspection to Warranty", "Process", "process", "foundation repair process"),
  ("Does Homeowners Insurance Cover Foundation Repair?", "Buyer guide", "insurance", "does insurance cover foundation repair"),
  ("Foundation Repair Warranties: What They Cover", "Buyer guide", "warranty", "foundation repair warranty"),
  ("Selling a House With Foundation Problems", "Buyer guide", "home sale", "selling house with foundation problems"),
  ("Pier and Beam Foundation Repair", "Property type", "foundation type", "pier and beam foundation repair"),
  ("Stone and Rubble Foundation Repair for Older Homes", "Property type", "foundation type", "stone foundation repair"),
  ("Foundation Repair Financing Options", "Buyer guide", "financing", "foundation repair financing"),
 ],
 "retain": [
  ("Retaining Wall Contractors in New York", "Service hub", "provider", "retaining wall contractors"),
  ("Retaining Wall Cost per Square Foot", "Cost guide", "cost", "retaining wall cost"),
  ("Signs a Retaining Wall Is Failing", "Problem & symptom", "failure signs", "retaining wall failing"),
  ("Concrete vs Block vs Stone Retaining Walls", "Comparison", "material", "retaining wall materials"),
  ("Does a Retaining Wall Need an Engineer or a Permit?", "Permits & code", "permits", "retaining wall permit"),
  ("Retaining Wall Drainage: Why Walls Fail", "Engineering basics", "drainage", "retaining wall drainage"),
  ("Retaining Walls for Sloped Lots", "Property type", "use case", "retaining wall sloped yard"),
 ],
 "water": [
  ("Basement Waterproofing Contractors in New York", "Service hub", "provider", "basement waterproofing ny"),
  ("Basement Waterproofing Cost", "Cost guide", "cost", "basement waterproofing cost"),
  ("Interior vs Exterior Basement Waterproofing", "Comparison", "method", "interior vs exterior waterproofing"),
  ("Why Is Water Coming Into My Basement After Rain?", "Problem & symptom", "cause", "water in basement after rain"),
  ("Sump Pump Installation and Backup Options", "Process", "system", "sump pump installation"),
  ("French Drains for Basements", "Engineering basics", "system", "french drain basement"),
  ("Efflorescence on Basement Walls: What It Means", "Problem & symptom", "symptom", "efflorescence basement"),
  ("Waterproofing Below-Grade Walls in New Construction", "Property type", "use case", "below grade waterproofing"),
 ],
 "geo": [
  ("Geotechnical Soil Testing in Long Island, Brooklyn & Queens", "Service hub", "provider", "geotechnical soil testing long island"),
  ("Geotechnical Investigation Cost", "Cost guide", "cost", "geotechnical report cost"),
  ("What a Geotechnical Report Includes", "Engineering basics", "deliverable", "geotechnical report"),
  ("Soil Borings vs Test Pits", "Comparison", "method", "soil boring vs test pit"),
  ("When Do You Need a Soil Test Before Building?", "Permits & code", "requirement", "soil test before building"),
  ("How to Read a Boring Log", "Engineering basics", "data", "how to read boring log"),
  ("Percolation Tests vs Geotechnical Tests", "Comparison", "test type", "perc test vs geotechnical"),
 ],
 "loadtest": [
  ("Pile Load Test Guide to Strong Foundations in New York", "Service hub", "provider", "pile load test"),
  ("Pile Load Test Cost", "Cost guide", "cost", "pile load test cost"),
  ("Static vs Dynamic Pile Load Testing", "Comparison", "method", "static vs dynamic load test"),
  ("Compression, Tension and Lateral Load Tests Explained", "Engineering basics", "test type", "pile load test types"),
  ("When NYC Requires a Pile Load Test", "Permits & code", "requirement", "pile load test requirement nyc"),
 ],
 "crack": [
  ("Foundation Crack Repair in New York", "Service hub", "provider", "foundation crack repair"),
  ("Foundation Crack Repair Cost", "Cost guide", "cost", "foundation crack repair cost"),
  ("Horizontal vs Vertical vs Stair-Step Foundation Cracks", "Problem & symptom", "crack type", "types of foundation cracks"),
  ("Are Hairline Foundation Cracks Normal?", "Problem & symptom", "severity", "hairline foundation cracks"),
  ("Epoxy vs Polyurethane Crack Injection", "Comparison", "method", "epoxy vs polyurethane crack injection"),
  ("How to Measure and Monitor a Foundation Crack", "Process", "monitoring", "monitor foundation crack"),
 ],
 "slab": [
  ("Slab Lifting and Concrete Leveling in New York", "Service hub", "provider", "concrete leveling"),
  ("Concrete Leveling Cost", "Cost guide", "cost", "concrete leveling cost"),
  ("Mudjacking vs Polyurethane Foam Lifting", "Comparison", "method", "mudjacking vs foam"),
  ("Why Concrete Slabs Sink", "Problem & symptom", "cause", "why do concrete slabs sink"),
  ("Sunken Garage Floor Repair", "Property type", "use case", "sunken garage floor"),
  ("Leveling a Sinking Patio, Walkway or Pool Deck", "Property type", "use case", "sinking patio repair"),
 ],
}
for k, items in ATTR.items():
    for title, ptype, attr, q in items:
        add(title, ptype, k, attr, q)

# ---------------------------------------------------------------- service × location
LOC_SERVICES = {
    "helical": "Helical Pile Contractors in {L}",
    "micro": "Micropile Contractors in {L}",
    "underpin": "Underpinning Contractors in {L}",
    "repair": "Foundation Repair in {L}",
    "water": "Basement Waterproofing in {L}",
    "shoring": "Excavation Support Contractors in {L}",
    "geo": "Geotechnical Soil Testing in {L}",
}
for k, pat in LOC_SERVICES.items():
    for L, (g, angle) in LOCATIONS.items():
        add(pat.format(L=L), "Service × location", k, "service area", pat.format(L=L).lower(), L, g, angle=angle)
for L in ["Staten Island", "Nassau County", "Suffolk County", "Brooklyn", "Queens"]:
    g, angle = LOCATIONS[L]
    add(f"Bulkhead and Seawall Contractors in {L}", "Service × location", "seawall", "service area", f"bulkhead contractors {L.lower()}", L, g, angle=angle)
for L in ["Nassau County", "Suffolk County", "Westchester County", "Staten Island"]:
    g, angle = LOCATIONS[L]
    add(f"Retaining Wall Contractors in {L}", "Service × location", "retain", "service area", f"retaining wall {L.lower()}", L, g, angle=angle)
# Town-level pages only for the services with the most local demand
for town, angle in LI_TOWNS:
    for k, pat in [("repair", "Foundation Repair in {T}, NY"), ("water", "Basement Waterproofing in {T}, NY"), ("helical", "Helical Piles in {T}, NY")]:
        add(pat.format(T=town), "Service × location", k, "service area", pat.format(T=town).lower(), town, 1.0, angle=angle)
for town, angle in LI_TOWNS[:8] + LI_TOWNS[9:14] + [LI_TOWNS[15]]:
    add(f"Bulkhead Replacement in {town}, NY", "Service × location", "seawall", "service area", f"bulkhead replacement {town.lower()}", town, 1.0, angle=angle)

for town, angle in WESTCHESTER_TOWNS:
    for k, pat in [("repair", "Foundation Repair in {T}, NY"), ("retain", "Retaining Wall Contractors in {T}, NY")]:
        add(pat.format(T=town), "Service × location", k, "service area", pat.format(T=town).lower(), town, 0.8, angle=angle)

# Cost × location (high intent, high ticket)
for L in ["Manhattan", "Brooklyn", "Queens", "Nassau County", "Suffolk County"]:
    g, angle = LOCATIONS[L]
    add(f"Underpinning Cost in {L}", "Cost guide", "underpin", "cost", f"underpinning cost {L.lower()}", L, g, angle=angle)
    add(f"Foundation Repair Cost in {L}", "Cost guide", "repair", "cost", f"foundation repair cost {L.lower()}", L, g, angle=angle)
for L in ["Nassau County", "Suffolk County", "Staten Island"]:
    g, angle = LOCATIONS[L]
    add(f"Bulkhead Replacement Cost in {L}", "Cost guide", "seawall", "cost", f"bulkhead cost {L.lower()}", L, g, angle=angle)

# ---------------------------------------------------------------- comparisons (cross-service bridges)
COMP = [
 ("Helical Piles vs Micropiles", "helical"), ("Helical Piles vs Driven Piles", "helical"), ("Micropiles vs Driven Piles", "micro"),
 ("Helical Piles vs Concrete Footings", "helical"), ("Underpinning vs Helical Piers", "underpin"), ("Underpinning vs Micropiles", "underpin"),
 ("Push Piers vs Helical Piers", "repair"), ("Foundation Repair vs Foundation Replacement", "repair"),
 ("Slab Jacking vs Foundation Piers", "slab"), ("Crack Injection vs Exterior Excavation", "crack"),
 ("Waterproofing vs Damp-Proofing", "water"), ("Sump Pump vs French Drain", "water"), ("Wall Anchors vs Wall Braces for Bowing Walls", "repair"),
 ("Carbon Fiber Straps vs Steel Beams for Bowing Walls", "repair"), ("Seawall vs Revetment", "seawall"), ("Bulkhead Repair vs Replacement", "seawall"),
 ("Steel Sheet Piles vs Vinyl Sheet Piles", "seawall"), ("Gravity vs Cantilever Retaining Walls", "retain"), ("Geotechnical Engineer vs Structural Engineer", "geo"),
 ("Structural Engineer vs Foundation Contractor: Who to Call First", "repair"), ("Shallow vs Deep Foundations", "helical"),
 ("Pile Foundations vs Mat Foundations", "driven"), ("Drilled Shafts vs Driven Piles", "driven"), ("Static Load Test vs PDA Testing", "loadtest"),
 ("Grade Beams vs Pile Caps", "driven"), ("Polyurethane Foam vs Cement Grout for Voids", "slab"), ("Interior Drain Tile vs Exterior Membrane", "water"),
 ("Timber Bulkheads vs Vinyl Bulkheads: 30-Year Cost", "seawall"), ("Helical Tiebacks vs Soil Nails", "shoring"), ("Secant Pile Walls vs Sheet Piling", "shoring"),
]
for t, k in COMP:
    add(t, "Comparison", k, "comparison", t.lower())

# ---------------------------------------------------------------- problems & symptoms
PROB = [
 ("Sticking Doors and Windows: Is It Your Foundation?", "repair"), ("Sloping Floors: Causes and Fixes", "repair"), ("Gaps Between Walls and Ceiling", "repair"),
 ("Bowing Basement Walls: Causes and Repair Options", "repair"), ("Leaning Chimney: Foundation or Masonry Problem?", "repair"),
 ("Sinking Front Stoop or Porch", "repair"), ("Cracks in Brick Veneer Above Windows", "repair"), ("House Settling vs Foundation Failure", "repair"),
 ("Foundation Damage After a Flood", "repair"), ("Foundation Problems From Tree Roots", "repair"), ("Water Main Break Under a Foundation", "repair"),
 ("Neighbor's Excavation Cracked My Foundation: What to Do", "underpin"), ("Sagging Floor Joists and Girders", "repair"), ("Spalling Concrete Foundation Walls", "crack"),
 ("Cracked Basement Floor Slab", "crack"), ("Wet Basement Smell and Mold", "water"), ("Basement Floods Only in Heavy Storms", "water"), ("Hydrostatic Pressure on Basement Walls", "water"),
 ("Leaning Retaining Wall", "retain"), ("Sinkholes Behind a Bulkhead", "seawall"), ("Bulkhead Leaning Toward the Water", "seawall"), ("Rotting Bulkhead Pilings", "seawall"),
 ("Sinking Driveway or Garage Apron", "slab"), ("Uneven Sidewalk Slabs and Trip Hazards", "slab"), ("Settling Addition Pulling Away From the House", "helical"),
 ("Deck Footings Sinking", "helical"), ("Cracks After Nearby Pile Driving", "driven"), ("Party Wall Cracks in Row Houses", "underpin"),
 ("Foundation Heaving From Frost", "repair"), ("Crumbling Mortar in Stone Foundations", "repair"), ("Basement Wall Bulging Inward", "repair"),
 ("Building Leaning After Adjacent Construction", "underpin"), ("Floor Cracks Over a Filled-In Basement", "slab"), ("Pool Deck Separating From the Pool", "slab"),
 ("Seawall Cracks and Exposed Rebar", "seawall"), ("Soil Erosion Under a Foundation", "repair"), ("Rising Damp in Old Brick Foundations", "water"),
 ("Interior Wall Cracks That Keep Coming Back", "repair"), ("Water Seeping Through Foundation Cracks", "crack"), ("Basement Window Well Leaks", "water"),
]
for t, k in PROB:
    add(t, "Problem & symptom", k, "symptom", t.lower().split(":")[0])

# ---------------------------------------------------------------- property types
PROP = [
 ("Brownstone Underpinning in Brooklyn and Manhattan", "underpin"), ("Row House Foundation Repair", "repair"), ("Co-op and Condo Foundation Repairs: Who Pays?", "repair"),
 ("Foundation Work on Landmarked Buildings", "underpin"), ("Commercial Building Foundation Repair", "repair"), ("Multifamily Building Underpinning", "underpin"),
 ("Waterfront Home Foundations on Long Island", "helical"), ("Elevating a House in a Flood Zone", "helical"), ("Foundations for Modular Homes", "helical"),
 ("Foundations for Second-Story Additions", "micro"), ("Rear Extension Foundations in NYC", "helical"), ("Foundations for Pools Near the Shoreline", "helical"),
 ("Foundations for Solar Arrays and Carports", "helical"), ("Garage Foundation Repair", "repair"), ("Church and Institutional Building Foundations", "underpin"),
 ("Warehouse Slab Repair", "slab"), ("Restaurant and Storefront Basement Waterproofing", "water"), ("Townhouse Basement Lowering", "underpin"),
 ("Pre-War Building Foundation Assessment", "repair"), ("Beach House Pile Foundations", "driven"), ("Docks and Piers: Marine Pile Installation", "driven"),
 ("Foundations for Elevators and Lift Pits", "micro"), ("Foundations for Rooftop Equipment Additions", "micro"), ("Bay-Front Home Bulkheads", "seawall"),
 ("Estate Property Retaining Walls", "retain"), ("Mixed-Use Building Shoring", "shoring"), ("New Construction Geotechnical Reports", "geo"),
 ("Hillside Homes: Foundations on Slopes", "helical"), ("Historic Stone Foundations on the North Shore", "repair"), ("Basement Apartments: Waterproofing for Legal Units", "water"),
]
for t, k in PROP:
    add(t, "Property type", k, "property type", t.lower().split(":")[0])

# ---------------------------------------------------------------- permits & code
PERM = [
 ("NYC Building Code Chapter 18: Soils and Foundations Explained", "geo"), ("Special Inspections for Foundation Work in NYC", "underpin"),
 ("Notifying Adjoining Owners Before Excavation in NYC", "underpin"), ("DOB Permits for Foundation Repair in NYC", "repair"),
 ("Do You Need a Permit for Foundation Repair on Long Island?", "repair"), ("FEMA Flood Zones and Foundation Requirements", "helical"),
 ("Elevation Certificates Explained for Homeowners", "helical"), ("Landmarks Preservation Commission Approvals for Foundation Work", "underpin"),
 ("Stop-Work Orders: Why Foundation Jobs Get Shut Down", "shoring"), ("Coastal Erosion Hazard Areas on Long Island", "seawall"),
 ("NYS DEC Tidal Wetlands Permits for Waterfront Work", "seawall"), ("Army Corps of Engineers Permits for Bulkheads", "seawall"),
 ("Who Needs a Licensed Engineer's Stamp for Foundation Work?", "repair"), ("Certificate of Occupancy and Foundation Changes", "underpin"),
 ("Construction Insurance Requirements for NYC Foundation Contractors", "shoring"), ("Site Safety Plans for Excavation in NYC", "shoring"),
 ("Retaining Wall Height Limits Without a Permit", "retain"), ("Building Over Fill Soil: What Code Requires", "geo"),
 ("Waterproofing Requirements for Basement Apartments", "water"), ("Pile Installation Records and Close-Out Documents", "driven"),
]
for t, k in PERM:
    add(t, "Permits & code", k, "regulation", t.lower().split(":")[0])

# ---------------------------------------------------------------- buyer guides
BUY = [
 ("How to Hire a Foundation Contractor in New York", "repair"), ("Questions to Ask a Foundation Repair Company", "repair"),
 ("How to Compare Foundation Repair Quotes", "repair"), ("What a Foundation Inspection Costs and Includes", "repair"),
 ("Foundation Repair Red Flags and Scams", "repair"), ("Should You Buy a House With Foundation Issues?", "repair"),
 ("Who Pays for Bulkhead Repair Between Neighbors?", "seawall"), ("Financing a Bulkhead Replacement", "seawall"),
 ("How to Plan an Underpinning Project Budget", "underpin"), ("Choosing a Pile Contractor for a Commercial Project", "driven"),
 ("Design-Build vs Engineer-Led Foundation Projects", "micro"), ("What to Expect on Foundation Repair Day", "repair"),
 ("How to Prepare Your Basement for Waterproofing", "water"), ("Getting a Geotechnical Report Before Buying Land", "geo"),
 ("Foundation Repair Before Selling: Is It Worth It?", "repair"), ("Insurance Claims for Sudden Foundation Damage", "repair"),
 ("Grants and Programs for Flood-Proofing Homes in NY", "helical"), ("How Long Will My Home Be Disrupted During Underpinning?", "underpin"),
 ("Retaining Wall Quotes: What Should Be Included", "retain"), ("How to Read a Pile Contractor's Proposal", "driven"),
]
for t, k in BUY:
    add(t, "Buyer guide", k, "buying decision", t.lower())

# ---------------------------------------------------------------- soil & site (outer, local-entity rich)
SOIL = [
 ("Long Island Soil Types and What They Mean for Foundations", "geo"), ("NYC Bedrock Depth by Borough", "geo"), ("Manhattan Schist and Building Foundations", "geo"),
 ("Fill Soils in Brooklyn and Queens", "geo"), ("Groundwater Levels on Long Island's South Shore", "water"), ("Frost Depth for Footings in New York", "repair"),
 ("Glacial Till vs Outwash Sand", "geo"), ("Clay Soils and Foundation Movement", "repair"), ("Organic Soils and Marsh Deposits Under Waterfront Homes", "helical"),
 ("How Sea Level Rise Affects Long Island Foundations", "seawall"), ("Storm Surge Loads on Coastal Foundations", "seawall"), ("Soil Bearing Capacity Explained", "geo"),
 ("Liquefaction Risk in New York City", "geo"), ("Erosion on North Shore Bluffs", "retain"), ("Why Coastal Soils Corrode Steel Piles", "helical"),
 ("Hurricane Sandy's Lasting Effects on Foundations", "repair"), ("Drainage and Grading Around a Foundation", "water"), ("Underground Utilities and Excavation Risk in NYC", "shoring"),
 ("Old Foundations Under New Buildings: Obstructions When Piling", "driven"), ("Soil Compaction Testing for New Slabs", "slab"),
]
for t, k in SOIL:
    add(t, "Soil & site", k, "site condition", t.lower())

# ---------------------------------------------------------------- engineering basics (outer)
ENG = [
 ("What Is a Deep Foundation?", "driven"), ("End Bearing vs Skin Friction Piles", "driven"), ("What Is a Pile Cap?", "driven"), ("What Is a Grade Beam?", "driven"),
 ("Pile Group Efficiency Explained", "driven"), ("Lateral Loads on Piles", "driven"), ("Negative Skin Friction (Downdrag)", "driven"), ("What Is Pile Splicing?", "driven"),
 ("What Is a Tieback Anchor?", "shoring"), ("Soil Nail Walls Explained", "shoring"), ("Active vs Passive Earth Pressure", "retain"), ("Why Retaining Walls Need Weep Holes", "retain"),
 ("What Is Differential Settlement?", "repair"), ("Consolidation Settlement in Clay", "geo"), ("What Is a Footing?", "repair"), ("Strip vs Spread vs Mat Footings", "repair"),
 ("Load Path: How a Building Carries Weight to the Ground", "repair"), ("Dead Load vs Live Load", "repair"), ("What Is a Load Test Reaction Frame?", "loadtest"),
 ("Factor of Safety in Foundation Design", "loadtest"), ("Hot-Dip Galvanizing on Steel Piles", "helical"), ("Helix Plate Spacing and Sizing", "helical"),
 ("Grout Types Used in Micropiles", "micro"), ("Casing vs Uncased Micropiles", "micro"), ("What Is Permeation Grouting?", "slab"),
 ("Concrete Curing and Foundation Strength", "crack"), ("Why Concrete Cracks: Shrinkage, Settlement and Load", "crack"), ("Vapor Barriers Under Slabs", "water"),
 ("Hydrostatic vs Capillary Moisture", "water"), ("Tie Rods and Deadman Anchors in Bulkheads", "seawall"), ("Sheet Pile Corrosion Rates in Salt Water", "seawall"),
 ("Wave Loads on Seawalls", "seawall"), ("Timber Pile Decay and Marine Borers", "seawall"), ("How Underpinning Pits Are Sequenced", "underpin"),
 ("Needle Beams and Temporary Support", "underpin"), ("Dry-Packing Underpinning Pins", "underpin"), ("Inclinometers and Settlement Monitoring Points", "shoring"),
 ("Crack Gauges: Reading and Recording Movement", "crack"), ("Standard Penetration Test (SPT) Explained", "geo"), ("Cone Penetration Test (CPT) Explained", "geo"),
]
for t, k in ENG:
    add(t, "Engineering basics", k, "concept", t.lower())

# ---------------------------------------------------------------- case studies (publish only real projects)
CASE = [
 ("Case Study: Underpinning a Brooklyn Brownstone Party Wall", "underpin"), ("Case Study: Helical Piles for a Rear Extension in Queens", "helical"),
 ("Case Study: Micropiles Inside an Occupied Manhattan Basement", "micro"), ("Case Study: Bulkhead Replacement on a Long Island Canal", "seawall"),
 ("Case Study: Lifting a Sunken Garage Slab", "slab"), ("Case Study: Stabilizing a Bowing Basement Wall", "repair"),
 ("Case Study: Support of Excavation Beside a Pre-War Building", "shoring"), ("Case Study: Pile Load Test on a Commercial Site", "loadtest"),
 ("Case Study: Waterproofing a Below-Grade Retail Space", "water"), ("Case Study: Retaining Wall Rebuild on a North Shore Slope", "retain"),
 ("Case Study: Elevating a Flood-Damaged Home on Helical Piles", "helical"), ("Case Study: Soil Testing That Changed a Foundation Design", "geo"),
 ("Case Study: Pedestrian Bridge Foundations on Long Island", "driven"), ("Case Study: Crack Repair in a 1920s Stone Foundation", "crack"),
]
for t, k in CASE:
    add(t, "Case study", k, "proof", t.lower().replace("case study: ", ""))

# ---------------------------------------------------------------- direct questions (answer-first pages)
QA = [
 ("How Much Weight Can a Helical Pile Hold?", "helical", "Engineering basics"), ("Can Helical Piles Be Installed Inside a Basement?", "helical", "Process"),
 ("How Many Helical Piles Does a House Need?", "helical", "Process"), ("Are Micropiles Stronger Than Helical Piles?", "micro", "Comparison"),
 ("How Close to a Neighbor Can You Drive Piles?", "driven", "Permits & code"), ("Is Underpinning Worth It for a Brownstone?", "underpin", "Buyer guide"),
 ("Can You Live in a House During Underpinning?", "underpin", "Process"), ("How Much Does It Cost to Lower a Basement in NYC?", "underpin", "Cost guide"),
 ("How Long Does Foundation Repair Take?", "repair", "Process"), ("Is Foundation Repair Covered by a Home Warranty?", "repair", "Buyer guide"),
 ("When Is a Foundation Crack Serious?", "crack", "Problem & symptom"), ("Can You Fix Foundation Cracks Yourself?", "crack", "Buyer guide"),
 ("Do Bulkheads Need Permits to Repair?", "seawall", "Permits & code"), ("How Often Should a Bulkhead Be Inspected?", "seawall", "Process"),
 ("Does a Bulkhead Increase Waterfront Property Value?", "seawall", "Buyer guide"), ("How Tall Can a Retaining Wall Be Without an Engineer?", "retain", "Permits & code"),
 ("Is Basement Waterproofing Worth It?", "water", "Buyer guide"), ("How Long Does Basement Waterproofing Last?", "water", "Engineering basics"),
 ("Does Waterproofing Stop Basement Mold?", "water", "Problem & symptom"), ("How Long Does a Geotechnical Report Take?", "geo", "Process"),
 ("Who Orders the Geotechnical Report: Owner or Contractor?", "geo", "Buyer guide"), ("How Long Does a Pile Load Test Take?", "loadtest", "Process"),
 ("How Long Does Polyurethane Slab Lifting Last?", "slab", "Engineering basics"), ("Can a Sinking Foundation Be Fixed?", "repair", "Problem & symptom"),
 ("How Much Does Excavation Shoring Add to a Project?", "shoring", "Cost guide"), ("What Is the Cheapest Way to Fix a Sinking Foundation?", "repair", "Cost guide"),
]
for t, k, ptype in QA:
    add(t, ptype, k, "question", t.lower().rstrip("?"))

# ---------------------------------------------------------------- seasonal
SEAS = [
 ("Spring Foundation Checklist for New York Homeowners", "repair"), ("Preparing Your Basement for Hurricane Season", "water"), ("Winterizing a Bulkhead", "seawall"),
 ("Can Foundation Work Be Done in Winter?", "repair"), ("Freeze-Thaw Damage to Concrete Steps", "crack"), ("Nor'easter Damage to Seawalls: What to Inspect", "seawall"),
 ("Fall Drainage Checklist Before the Rainy Season", "water"), ("Best Time of Year to Install Piles", "helical"),
]
for t, k in SEAS:
    add(t, "Seasonal", k, "timing", t.lower())

# ---------------------------------------------------------------- trim to exactly 500 by lowest score
rows.sort(key=lambda r: (-r["score"], r["title"]))
assert len(rows) >= 500, len(rows)
rows = rows[:500]

# Hubs, priority, waves, bridges
hub = {k: next(r for r in rows if r["cluster"] == k and r["page_type"] == "Service hub") for k in SERVICES}
cost = {k: next((r for r in rows if r["cluster"] == k and r["page_type"] == "Cost guide" and not r["location"]), None) for k in SERVICES}
# Waves: hubs first, then by revenue score. Sizes = pages per wave.
WAVES = [(1, 80), (2, 120), (3, 150), (4, 150)]
# Wave 1 is the minimum viable topical map: every hub, plus each service's top 3
# attribute pages (non-location core pages), so location pages have a cluster to
# sit in. Everything else follows by revenue score.
seed = []
for k in SERVICES:
    attr = sorted([r for r in rows if r["cluster"] == k and r["section"] == "Core" and not r["location"]
                   and r["page_type"] != "Service hub"], key=lambda r: -r["score"])
    seed += [r for r in rows if r["cluster"] == k and r["page_type"] == "Service hub"] + attr[:3]
seed_ids = {id(r) for r in seed}
ranked = sorted(seed, key=lambda r: (r["page_type"] != "Service hub", -r["score"])) + \
         sorted([r for r in rows if id(r) not in seed_ids], key=lambda r: (-r["score"], bool(county_of(r["location"])), r["title"]))
i = 0
for wave, size in WAVES:
    for r in ranked[i:i + size]:
        r["wave"] = wave
    i += size
for r in rows:
    s = r["score"]
    r["priority"] = "P1" if s >= 60 else "P2" if s >= 40 else "P3" if s >= 20 else "P4"
    h = hub[r["cluster"]]
    r["parent"] = "/" if r is h else h["slug"]
    cty = county_of(r["location"])
    if cty:  # contextual hierarchy: town page -> county page -> hub
        up = next((x for x in rows if x["cluster"] == r["cluster"] and x["location"] == cty and x["page_type"] == "Service × location"), None)
        if up:
            r["parent"] = up["slug"]
    links = []
    if r is not h:
        links.append(r["parent"])
        if r["parent"] != h["slug"]:
            links.append(h["slug"])
    c = cost[r["cluster"]]
    if c and c is not r and r["page_type"] != "Cost guide":
        links.append(c["slug"])
    if r["page_type"] in ("Problem & symptom", "Engineering basics", "Soil & site", "Process", "Permits & code", "Seasonal", "Buyer guide"):
        # bridge the outer section to the highest-scoring money page in the same cluster
        core = sorted([x for x in rows if x["cluster"] == r["cluster"] and x["section"] == "Core" and not x["location"]
                       and x["page_type"] not in ("Service hub", "Cost guide")], key=lambda x: -x["score"])
        if core:
            links.append(core[0]["slug"])
    r["links_to"] = " ".join(dict.fromkeys(links))

order = {id(r): i for i, r in enumerate(ranked)}
rows.sort(key=lambda r: (r["wave"], r["page_type"] != "Service hub", order[id(r)]))
for i, r in enumerate(rows, 1):
    r["id"] = i

cols = ["id", "title", "slug", "service", "page_type", "section", "intent", "funnel", "attribute", "primary_query",
        "location", "local_angle", "ticket", "intent_w", "geo_w", "score", "priority", "wave", "parent", "links_to"]
with open(os.path.join(HERE, "topical-map.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
with open(os.path.join(HERE, "topical-map.json"), "w", encoding="utf-8") as f:
    f.write("[\n" + ",\n".join(json.dumps({c: r[c] for c in cols}, ensure_ascii=False) for r in rows) + "\n]\n")

# Summary
from collections import Counter
print("rows", len(rows))
print("by wave", sorted(Counter(r["wave"] for r in rows).items()))
print("by priority", sorted(Counter(r["priority"] for r in rows).items()))
print("by type", Counter(r["page_type"] for r in rows).most_common())
print("by section", Counter(r["section"] for r in rows))
tot = sum(r["score"] for r in rows)
top = sorted(rows, key=lambda r: -r["score"]); cut = top[:100]
print("top 100 share of total score %.0f%%" % (100 * sum(r["score"] for r in cut) / tot))
print("services", json.dumps({k: [v[0], v[1], v[2]] for k, v in SERVICES.items()}))
