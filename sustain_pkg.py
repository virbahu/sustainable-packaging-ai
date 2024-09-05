import numpy as np

EMISSION_FACTORS = {
    "truck_kg_per_tkm": 0.062, "ocean_kg_per_tkm": 0.008,
    "air_kg_per_tkm": 0.602, "rail_kg_per_tkm": 0.022,
    "electricity_kg_per_kwh": 0.42, "gas_kg_per_m3": 2.0
}

def calculate_scope3(activities):
    """Calculate Scope 3 emissions across supply chain activities."""
    total = 0; breakdown = {}
    for act in activities:
        co2 = 0
        if "transport" in act:
            t = act["transport"]
            ef = EMISSION_FACTORS.get(f"{t['mode']}_kg_per_tkm", 0.05)
            co2 += t["weight_t"] * t["distance_km"] * ef
        if "energy" in act:
            e = act["energy"]
            co2 += e.get("electricity_kwh", 0) * EMISSION_FACTORS["electricity_kg_per_kwh"]
            co2 += e.get("gas_m3", 0) * EMISSION_FACTORS["gas_kg_per_m3"]
        if "process_co2" in act: co2 += act["process_co2"]
        breakdown[act["name"]] = round(co2, 2); total += co2

    return {"total_kg_co2": round(total, 2), "total_t_co2": round(total/1000, 3),
            "breakdown": breakdown, "largest_source": max(breakdown, key=breakdown.get)}

def sbti_pathway(base_emissions, target_pct, target_year, start_year=2025):
    """Generate SBTi-aligned reduction pathway."""
    years = target_year - start_year
    annual_rate = target_pct / years
    pathway = []; e = base_emissions
    for y in range(years + 1):
        pathway.append({"year": start_year + y, "emissions": round(e, 0), "reduction": round((1 - e/base_emissions)*100, 1)})
        e *= (1 - annual_rate/100)
    return pathway

if __name__ == "__main__":
    activities = [
        {"name": "Raw Materials", "transport": {"weight_t": 5, "distance_km": 8000, "mode": "ocean"}, "energy": {"electricity_kwh": 1000}},
        {"name": "Manufacturing", "energy": {"electricity_kwh": 5000, "gas_m3": 200}, "process_co2": 150},
        {"name": "Distribution", "transport": {"weight_t": 3, "distance_km": 500, "mode": "truck"}},
    ]
    result = calculate_scope3(activities)
    print(f"Total: {result['total_t_co2']} tCO2e | Largest: {result['largest_source']}")
    for name, co2 in result["breakdown"].items(): print(f"  {name}: {co2} kgCO2")

    print("\nSBTi Pathway (42% by 2030):")
    for p in sbti_pathway(100000, 42, 2030): print(f"  {p['year']}: {p['emissions']:,.0f} tCO2 ({p['reduction']}% reduced)")
