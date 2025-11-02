import { Cloud, CloudRain, Sun, Wind, Droplets, Eye, Gauge } from 'lucide-react';
import { Card } from '@/components/ui/card';

const WeatherCard = ({ weather, city }) => {
  if (!weather) return null;

  const temp = Math.round(weather.main.temp);
  const feelsLike = Math.round(weather.main.feels_like);
  const condition = weather.weather[0].main;
  const description = weather.weather[0].description;
  const humidity = weather.main.humidity;
  const windSpeed = weather.wind.speed;
  const visibility = (weather.visibility / 1000).toFixed(1);
  const pressure = weather.main.pressure;

  const getWeatherIcon = () => {
    switch (condition.toLowerCase()) {
      case 'rain':
      case 'drizzle':
        return <CloudRain className="w-24 h-24 text-blue-600" />;
      case 'clouds':
        return <Cloud className="w-24 h-24 text-gray-600" />;
      case 'clear':
        return <Sun className="w-24 h-24 text-yellow-500" />;
      default:
        return <Cloud className="w-24 h-24 text-gray-600" />;
    }
  };

  return (
    <Card className="glass p-8 fade-in" data-testid="weather-card">
      <div className="grid md:grid-cols-2 gap-8">
        {/* Main Weather */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-4xl font-bold text-[#342721]" data-testid="city-name">{city}</h2>
              <p className="text-lg text-[#5a453a] capitalize" data-testid="weather-description">{description}</p>
            </div>
            <div data-testid="weather-icon">{getWeatherIcon()}</div>
          </div>
          
          <div className="mt-6">
            <div className="text-7xl font-bold text-[#342721]" data-testid="temperature">
              {temp}°C
            </div>
            <p className="text-xl text-[#5a453a] mt-2" data-testid="feels-like">
              Feels like {feelsLike}°C
            </p>
          </div>
        </div>

        {/* Weather Details */}
        <div className="grid grid-cols-2 gap-4">
          <div className="bg-white/30 p-4 rounded-lg backdrop-blur-sm" data-testid="humidity-card">
            <div className="flex items-center space-x-2 mb-2">
              <Droplets className="w-5 h-5 text-[#342721]" />
              <span className="text-sm text-[#5a453a]">Humidity</span>
            </div>
            <p className="text-2xl font-bold text-[#342721]" data-testid="humidity-value">{humidity}%</p>
          </div>

          <div className="bg-white/30 p-4 rounded-lg backdrop-blur-sm" data-testid="wind-card">
            <div className="flex items-center space-x-2 mb-2">
              <Wind className="w-5 h-5 text-[#342721]" />
              <span className="text-sm text-[#5a453a]">Wind Speed</span>
            </div>
            <p className="text-2xl font-bold text-[#342721]" data-testid="wind-value">{windSpeed} m/s</p>
          </div>

          <div className="bg-white/30 p-4 rounded-lg backdrop-blur-sm" data-testid="visibility-card">
            <div className="flex items-center space-x-2 mb-2">
              <Eye className="w-5 h-5 text-[#342721]" />
              <span className="text-sm text-[#5a453a]">Visibility</span>
            </div>
            <p className="text-2xl font-bold text-[#342721]" data-testid="visibility-value">{visibility} km</p>
          </div>

          <div className="bg-white/30 p-4 rounded-lg backdrop-blur-sm" data-testid="pressure-card">
            <div className="flex items-center space-x-2 mb-2">
              <Gauge className="w-5 h-5 text-[#342721]" />
              <span className="text-sm text-[#5a453a]">Pressure</span>
            </div>
            <p className="text-2xl font-bold text-[#342721]" data-testid="pressure-value">{pressure} hPa</p>
          </div>
        </div>
      </div>
    </Card>
  );
};

export default WeatherCard;