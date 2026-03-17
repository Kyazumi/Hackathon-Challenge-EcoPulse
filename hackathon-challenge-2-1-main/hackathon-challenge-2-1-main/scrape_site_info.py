import requests
import json
import time
from datetime import datetime

def scrape_traffic_data():
    """
    Scrape traffic data from WA Main Roads API for all sites in sites.json
    """
    url = 'https://trafficmap.mainroads.wa.gov.au/CountSite/Summary/'
    
    # Read sites.json  
    print("Loading sites data...")
    with open('datasets/sites.json', 'r') as f:
        sites_data = json.load(f)
    
    sites = sites_data['sites']
    total_sites = len(sites)
    print(f"Found {total_sites} sites to process")
    
    # Create output files
    output_file = 'datasets/site-traffic-data.json'
    failed_file = 'datasets/failed-traffic-sites.json'
    successful_requests = 0
    failed_requests = 0
    failed_sites = []
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('[\n')  # Start JSON array
        
        for i, site in enumerate(sites):
            try:
                print(f"Processing site {i+1}/{total_sites}: {site['siteNumber']} (ID: {site['objectId']}) - {site['roadname']}")
                
                # Make request to API with proper headers
                headers = {
                    'accept': 'application/json, text/javascript, */*; q=0.01',
                    'accept-encoding': 'gzip, deflate, br, zstd',
                    'accept-language': 'en-US,en;q=0.9',
                    'connection': 'keep-alive',
                    'cookie': '_ga=GA1.1.923694727.1758897310; _fbp=fb.3.1758897310863.932581029117380790; _ga_Q1RWXFSXT6=GS2.1.s1758898640$o1$g0$t1758898646$j54$l0$h0; is=29904278-e1d9-4110-91fb-97cb004df433; iv=91036785-631a-4d82-9cb1-5cd152efb878; _ga_DCR3EKC1Q9=GS2.1.s1758902773$o2$g0$t1758902779$j54$l0$h649141992',
                    'host': 'trafficmap.mainroads.wa.gov.au',
                    'referer': 'https://trafficmap.mainroads.wa.gov.au/map',
                    'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"',
                    'sec-ch-ua-mobile': '?0',
                    'sec-ch-ua-platform': '"Windows"',
                    'sec-fetch-dest': 'empty',
                    'sec-fetch-mode': 'cors',
                    'sec-fetch-site': 'same-origin',
                    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
                    'x-requested-with': 'XMLHttpRequest'
                }
                
                response = requests.get(url + str(site['objectId']), headers=headers)
                
                # Debug: Print response details for first few requests
                if i < 5:
                    print(f"  Debug - Status: {response.status_code}")
                    print(f"  Debug - Content length: {len(response.text)}")
                    print(f"  Debug - Content preview: {response.text[:200]}")
                    print(f"  Debug - Headers: {dict(response.headers)}")
                
                # Check if request was successful
                if response.status_code == 200:
                    # Check if response has content
                    if response.text.strip():
                        try:
                            data = response.json()
                            
                            # Add site metadata to the response
                            result = {
                                'siteNumber': site['siteNumber'],
                                'siteInfo': site,
                                'trafficData': data,
                                'scrapedAt': datetime.now().isoformat()
                            }
                            
                            # Write to file (with proper JSON formatting)
                            if successful_requests > 0:
                                f.write(',\n')
                            f.write(json.dumps(result, indent=2))
                            
                            successful_requests += 1
                            print(f"Success")
                            
                        except json.JSONDecodeError as e:
                            print(f"JSON decode error: {e}")
                            print(f"  Response content: {response.text[:500]}")
                            failed_requests += 1
                            failed_sites.append({
                                'siteNumber': site['siteNumber'],
                                'objectId': site['objectId'],
                                'siteInfo': site,
                                'error': f"JSON decode error: {e}",
                                'responseContent': response.text[:1000],
                                'failedAt': datetime.now().isoformat()
                            })
                    else:
                        print(f"Empty response from API")
                        failed_requests += 1
                        failed_sites.append({
                            'siteNumber': site['siteNumber'],
                            'objectId': site['objectId'],
                            'siteInfo': site,
                            'error': "Empty response from API",
                            'responseContent': "",
                            'failedAt': datetime.now().isoformat()
                        })
                        
                else:
                    print(f"HTTP error {response.status_code}: {response.text[:100]}")
                    failed_requests += 1
                    failed_sites.append({
                        'siteNumber': site['siteNumber'],
                        'objectId': site['objectId'],
                        'siteInfo': site,
                        'error': f"HTTP error {response.status_code}",
                        'responseContent': response.text[:1000],
                        'failedAt': datetime.now().isoformat()
                    })
                    
            except requests.exceptions.RequestException as e:
                print(f"Request error: {e}")
                failed_requests += 1
                failed_sites.append({
                    'siteNumber': site['siteNumber'],
                    'objectId': site['objectId'],
                    'siteInfo': site,
                    'error': f"Request error: {e}",
                    'responseContent': "",
                    'failedAt': datetime.now().isoformat()
                })
                
            except Exception as e:
                print(f"Unexpected error: {e}")
                failed_requests += 1
                failed_sites.append({
                    'siteNumber': site['siteNumber'],
                    'objectId': site['objectId'],
                    'siteInfo': site,
                    'error': f"Unexpected error: {e}",
                    'responseContent': "",
                    'failedAt': datetime.now().isoformat()
                })
            
            # Add small delay to be respectful to the API
            time.sleep(0.5)
            
            # Progress update every 100 sites
            if (i + 1) % 100 == 0:
                print(f"\nProgress: {i+1}/{total_sites} sites processed")
                print(f"Successful: {successful_requests}, Failed: {failed_requests}")
                print("-" * 50)
        
        f.write('\n]')  # End JSON array
    
    # Save failed sites to separate file
    if failed_sites:
        print(f"\nSaving {len(failed_sites)} failed sites to {failed_file}")
        with open(failed_file, 'w', encoding='utf-8') as f:
            json.dump({
                'failedSites': failed_sites,
                'totalFailed': len(failed_sites),
                'failedAt': datetime.now().isoformat()
            }, f, indent=2, ensure_ascii=False)
    
    print(f"\nScraping completed!")
    print(f"Total sites: {total_sites}")
    print(f"Successful requests: {successful_requests}")
    print(f"Failed requests: {failed_requests}")
    print(f"Data saved to: {output_file}")
    if failed_sites:
        print(f"Failed sites saved to: {failed_file}")

if __name__ == "__main__":
    scrape_traffic_data()

