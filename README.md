# Agriculture API Template

A comprehensive Flask API template for agricultural data and analysis with built-in endpoint visualization.

## Features

- 🌾 **Yield Prediction**: Get crop yield predictions with confidence levels
- 🛰️ **Satellite Analysis**: NDVI, NDRE, and crop health analysis
- 🦠 **Crop Disease Detection**: Disease identification and treatment recommendations
- 💰 **Market Prices**: Live market prices for various crops
- 🌤️ **Weather Data**: Current weather conditions and forecasts
- 🌱 **Crop Recommendations**: AI-powered crop suggestions based on soil and weather
- 🤖 **Agriformer AI**: Advanced sentence transformer model for intelligent page prediction
- 📊 **Interactive Dashboard**: Built-in web interface to test and visualize all endpoints

## Quick Start

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**
   ```bash
   python app.py
   ```

3. **Access the Dashboard**
   Open your browser and go to: `http://localhost:5000`

## API Endpoints

### Core Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Interactive API dashboard |
| `/api/health` | GET | Health check |
| `/api/features` | GET | Get all app features |
| `/api/endpoints` | GET | List all API endpoints |

### Data Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/yield-prediction` | GET | Crop yield predictions |
| `/api/satellite-analysis` | GET | Satellite imagery analysis |
| `/api/crop-disease` | GET | Disease detection results |
| `/api/market-prices` | GET | Live market prices |
| `/api/weather` | GET | Weather data and forecast |

### Interactive Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/crop-recommendation` | POST | Get crop recommendations |

### AI-Powered Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/predict-page` | POST | 🤖 AI page prediction using Agriformer |
| `/api/model-info` | GET | Get Agriformer model information |
| `/api/feature/<name>` | GET | Get detailed feature information |

## Example Usage

### Get Yield Prediction
```bash
curl http://localhost:5000/api/yield-prediction
```

### Get Crop Recommendations
```bash
curl -X POST http://localhost:5000/api/crop-recommendation \
  -H "Content-Type: application/json" \
  -d '{
    "soil_type": "clay",
    "ph_level": 6.5,
    "temperature": 25,
    "rainfall": 1200
  }'
```

## Response Format

All API responses follow this format:
```json
{
  "status": "success",
  "data": { ... },
  "timestamp": "2024-01-01T12:00:00.000000"
}
```

## Dashboard Features

The built-in dashboard provides:
- 📋 **Endpoint Documentation**: Complete API reference
- 🧪 **Interactive Testing**: Test endpoints directly from the browser
- 📊 **Response Visualization**: Pretty-printed JSON responses
- 🎨 **Modern UI**: Clean, responsive design

## Project Structure

```
SIH/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── AppStructure.json      # App feature definitions
├── my_data (1).pkl       # Sample data file
└── README.md             # This file
```

## Development

### Adding New Endpoints

1. Add the endpoint function in `app.py`
2. Update the dashboard HTML template
3. Add test button functionality
4. Update the `/api/endpoints` response

### Customizing Data

Modify the `SAMPLE_DATA` dictionary in `app.py` to customize the response data for each endpoint.

## Technologies Used

- **Flask**: Web framework
- **Flask-CORS**: Cross-origin resource sharing
- **HTML/CSS/JavaScript**: Dashboard frontend
- **JSON**: Data exchange format

## License

This project is open source and available under the MIT License.
