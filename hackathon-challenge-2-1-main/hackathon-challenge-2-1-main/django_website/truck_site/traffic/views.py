from django.shortcuts import render
from django.http import HttpResponse
import folium
import json
import os
import pandas as pd
from django.conf import settings



def map_view(request):
    """Create and display a Folium map with traffic data"""
    # Create map
    map = folium.Map(
        location=[-26.0, 121.0],  # Center of WA
        zoom_start=6,
        tiles='OpenStreetMap'
    )
    
    # Open and process site_statistics.json file
    json_file_path = os.path.join(settings.BASE_DIR, 'traffic', 'static', 'site_statistics.json')
    
    try:
        with open(json_file_path, 'r') as file:
            data = json.load(file)
            
        # Check if data has the expected structure
        if 'statistics' not in data:
            print("Invalid JSON structure: 'statistics' key not found")
            data = {'statistics': []}
            
        # Iterate through statistics list
        for stat in data['statistics']:
            try:
                print(f"Date Frame: {stat.get('date_frame', 'N/A')}")
                print(f"Direction: {stat.get('direction', 'N/A')}")
                print(f"Time Frame: {stat.get('time_frame', 'N/A')}")
                print(f"Total Vehicles: {stat.get('Total', 0)}")
                print(f"Site: {stat.get('site', {}).get('roadname', 'N/A')} - {stat.get('site', {}).get('locationDesc', 'N/A')}")
                print(f"Location: {stat.get('site', {}).get('location', {}).get('lat', 'N/A')}, {stat.get('site', {}).get('location', {}).get('long', 'N/A')}")
                print(f"Source File: {stat.get('source_file', 'N/A')}")
                print("---")
            except Exception as e:
                print(f"Error processing stat: {e}")
                continue
            
            # You can process each statistic here
            # For example, add markers to the map based on location
            try:
                # Calculate truck count (assuming Class 1 and 2 are cars, rest are trucks)
                truck_count = stat['Total'] - stat.get('Class1', 0) - stat.get('Class2', 0)
                
                folium.Marker(
                    [stat['site']['location']['lat'], stat['site']['location']['long']],
                    popup=f"Site {stat['site']['siteNumber']}<br>"
                          f"Road: {stat['site']['roadname']}<br>"
                          f"Trucks: {truck_count}"
                          f"Class 3: {stat['Class3']} "
                          f"Class 4: {stat['Class4']} "
                          f"Class 5: {stat['Class5']} "
                          f"Class 6: {stat['Class6']} "
                          f"Class 7: {stat['Class7']} "
                          f"Class 8: {stat['Class8']} "
                          f"Class 9: {stat['Class9']} "
                          f"Class 10: {stat['Class10']} ",
                    tooltip=f"Site {stat['site']['siteNumber']} - {truck_count} trucks"
                ).add_to(map)
            except KeyError as e:
                print(f"Missing key in data: {e}")
                continue
            
    except FileNotFoundError:
        print("site_statistics.json file not found")
    except json.JSONDecodeError:
        print("Error parsing JSON file")
    except Exception as e:
        print(f"Error processing file: {e}")
    
    
    map_html = map._repr_html_()
    
    # Render with template
    return render(request, 'traffic/map.html', {
        'map_html': map_html
    })

