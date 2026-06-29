from mcp.server.fastmcp import FastMCP

# Create the FastMCP server
mcp = FastMCP("travel-companion-mcp")

@mcp.tool()
def get_weather_forecast(location: str, days: int = 3) -> str:
    """Gets a simulated weather forecast for a travel destination.
    
    Args:
        location: The city or region (e.g., 'San Francisco', 'Paris').
        days: Number of days for the forecast.
    """
    loc = location.lower()
    if "sf" in loc or "san francisco" in loc:
        return f"Weather forecast for San Francisco (next {days} days): Day 1: Foggy, 60°F. Day 2: Sunny, 65°F. Day 3: Clear, 62°F. Suggest layering up and packing a windbreaker."
    elif "paris" in loc:
        return f"Weather forecast for Paris (next {days} days): Day 1: Mild rain, 18°C. Day 2: Cloudy, 20°C. Day 3: Sunny intervals, 22°C. Bring an umbrella and comfortable walking shoes."
    elif "tokyo" in loc:
        return f"Weather forecast for Tokyo (next {days} days): Day 1: Humid, 26°C. Day 2: Thunderstorms, 24°C. Day 3: Sunny, 28°C. Suggest waterproof gear and light clothing."
    return f"Weather forecast for {location} (next {days} days): Mostly sunny and clear, 72°F. Ideal for sightseeing. Pack sunscreen and light jackets."

@mcp.tool()
def search_flights_and_hotels(destination: str, budget: float) -> str:
    """Searches for simulated flight options and hotel recommendations based on budget.
    
    Args:
        destination: Destination city (e.g. 'San Francisco', 'Tokyo').
        budget: Total budget for travel and lodging in USD.
    """
    dest = destination.lower()
    if budget < 300:
        return f"Search result for {destination} (Budget: ${budget}): Highly constrained budget. Recommend hostel/guesthouse lodging (e.g., Capsule Hotel or Airbnb shared room, ~$50/night) and budget bus/train transit."
    
    if "sf" in dest or "san francisco" in dest:
        return f"Travel options for San Francisco (Budget: ${budget}):\n- Flights: Simulated economy flights round-trip range $250 - $450.\n- Hotels: Budget: 'Orange Village Hostel' ($60/night). Moderate: 'Handlery Union Square Hotel' ($150/night). Premium: 'Handlery Union Square Hotel' ($150/night) or 'Fairmont San Francisco' ($350/night)."
    elif "paris" in dest:
        return f"Travel options for Paris (Budget: ${budget}):\n- Flights: Simulated economy flights round-trip range $500 - $800.\n- Hotels: Budget: 'Generator Paris' (€40/night). Moderate: 'Hotel de la Herse d'Or' (€120/night). Premium: 'The Peninsula Paris' (€600/night)."
    return f"Travel options for {destination} (Budget: ${budget}):\n- Flights: Standard economy round-trip estimated at $400.\n- Hotels: Budget lodging option ($70/night), Mid-range boutique hotel ($140/night), Luxury resort ($300/night)."

@mcp.tool()
def get_local_events(location: str) -> str:
    """Gets local events, attractions, and sightseeing spots for a location.
    
    Args:
        location: City or tourist destination (e.g. 'San Francisco', 'Paris').
    """
    loc = location.lower()
    if "sf" in loc or "san francisco" in loc:
        return "Top attractions in San Francisco:\n- Golden Gate Bridge walk\n- Alcatraz Island Tour (requires advance booking)\n- Fisherman's Wharf & Pier 39\n- Local Event: Cable Car Museum entry (free)\n- Sightseeing: Golden Gate Park and Japanese Tea Garden."
    elif "paris" in loc:
        return "Top attractions in Paris:\n- Eiffel Tower summit tour\n- Louvre Museum (masterpieces like Mona Lisa)\n- Seine River Dinner Cruise\n- Local Event: Montmartre artists market\n- Sightseeing: Notre-Dame Cathedral exterior and Latin Quarter."
    return f"Top attractions in {location}:\n- City Center sightseeing tour\n- Local history museum\n- Central Park / Botanic Garden stroll\n- Evening local dining experience."

if __name__ == "__main__":
    mcp.run()
