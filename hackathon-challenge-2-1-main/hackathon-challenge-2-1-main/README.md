
Traffic cameras have an objectId, latitude, longitude, etc from the API url below.

Main Roads WA API Links to Traffic Camera Sites
```bash
https://trafficmap.mainroads.wa.gov.au/CountSite/GetList?pagenum=6&pagesize=1000

https://trafficmap.mainroads.wa.gov.au/CountSite/GetList?pagenum=5&pagesize=1000

https://trafficmap.mainroads.wa.gov.au/CountSite/GetList?pagenum=4&pagesize=1000

https://trafficmap.mainroads.wa.gov.au/CountSite/GetList?pagenum=3&pagesize=1000

https://trafficmap.mainroads.wa.gov.au/CountSite/GetList?pagenum=2&pagesize=1000

https://trafficmap.mainroads.wa.gov.au/CountSite/GetList?pagenum=1&pagesize=1000
```


You can retrieve Traffic Site data by specifying the traffic camear objectId

Retrieving Site Data
```bash
https://trafficmap.mainroads.wa.gov.au/CountSite/Summary/{objectId-goes-here}
```



