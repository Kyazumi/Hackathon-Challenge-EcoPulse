import folium
import json

def create_map():
    """
    Create a map of the traffic camera sites
    """
    map = folium.Map(
    location=[-26.0, 121.0],  # Center of WA
    zoom_start=6,
    tiles='Australia'
)
    
if __name__ == "__main__":
    create_map()
