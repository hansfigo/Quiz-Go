import os
import requests
from datetime import datetime

class WeatherService:
    def get_weather(self, city):
        api_key = os.getenv('WEATHERAPI_KEY')
        if not city or not api_key:
            return None
            
        url = f"http://api.weatherapi.com/v1/forecast.json?key={api_key}&q={city}&days=3&aqi=no&alerts=no"
        try:
            r = requests.get(url)
            print(r)
            if r.status_code == 200:
                data = r.json()
                forecasts = data.get('forecast', {}).get('forecastday', [])
                
                result = []
                days_indo = {
                    'Monday': 'Senin', 'Tuesday': 'Selasa', 'Wednesday': 'Rabu',
                    'Thursday': 'Kamis', 'Friday': 'Jumat', 'Saturday': 'Sabtu', 'Sunday': 'Minggu'
                }

                # format date
                for day in forecasts:
                    date_obj = datetime.strptime(day['date'], '%Y-%m-%d')
                    day_name = date_obj.strftime('%A')
                    
                    result.append({
                        'day': days_indo.get(day_name, day_name),
                        'date': day['date'],
                        'temp_siang': day['day']['maxtemp_c'],
                        'temp_malam': day['day']['mintemp_c'],
                        'desc': day['day']['condition']['text']
                    })
                return result
        except Exception:
            pass
        return None
