from flask import Flask, jsonify, request, render_template_string
from flask_cors import CORS
import json
import datetime
from typing import Dict, List, Any
import random
import re

app = Flask(__name__)
CORS(app)

# Load app structure
with open('AppStructure.json', 'r') as f:
    app_structure = json.load(f)

# Sample data for different endpoints
SAMPLE_DATA = {
    'yield_prediction': {
        'crop': 'Rice',
        'predicted_yield': 4500,
        'confidence': 85,
        'factors': ['soil_quality', 'weather', 'irrigation', 'fertilizer']
    },
    'satellite_analysis': {
        'ndvi': 0.75,
        'ndre': 0.68,
        'crop_health': 'Good',
        'coverage_area': '15.5 acres'
    },
    'crop_disease': {
        'disease_detected': 'Rice Blast',
        'severity': 'Medium',
        'recommendation': 'Apply fungicide treatment',
        'affected_area': '5%'
    },
    'market_prices': [
        {'crop': 'Rice', 'price': 2500, 'unit': 'per quintal', 'market': 'Delhi'},
        {'crop': 'Wheat', 'price': 2200, 'unit': 'per quintal', 'market': 'Mumbai'},
        {'crop': 'Cotton', 'price': 6500, 'unit': 'per quintal', 'market': 'Chennai'}
    ],
    'weather_data': {
        'temperature': 28,
        'humidity': 65,
        'rainfall': 15,
        'forecast': 'Partly cloudy'
    }
}

# Simple keyword-based prediction system
def predict_agriculture_page(query, top_k=3):
    """Simple keyword-based page prediction"""
    query_lower = query.lower()
    predictions = []
    
    # Define keyword mappings
    keyword_mappings = {
        'yield_prediction': ['yield', 'prediction', 'optimization', 'amount', 'income', 'crop yield', 'predict'],
        'satellite_analysis': ['satellite', 'ndvi', 'cropnutrients', 'ndre', 'farmimage', 'satellite image', 'remote sensing'],
        'crop_disease': ['cropdisease', 'disease', 'yellowleaves', 'yellow', 'yellowleaf', 'sick', 'infected', 'blight'],
        'irrigation_plan': ['irrigation', 'watering', 'plan', 'schedule', 'watermanagement', 'water', 'drip'],
        'crop_recommendation': ['croprecommendation', 'bestcrop', 'suggestion', 'suitablecrop', 'recommend', 'suitable'],
        'fertilizer_pesticide_pedia': ['fertilizer', 'pesticide', 'pedia', 'information', 'chemical', 'nutrient'],
        'simulation_game': ['simulation', 'game', 'practice', 'farmsimulation', 'virtual', 'training'],
        'farming_guide': ['farmingguide', 'tutorial', 'howtofarm', 'agricultureguide', 'riceguide', 'weatguide', 'cottonguide', 'guide', 'learn'],
        'fertilizer_check': ['fertilizercheck', 'verifyfertilizer', 'authenticity', 'quality', 'check', 'verify'],
        'community': ['community', 'farmerscommunity', 'forum', 'discussion', 'chat', 'social'],
        'government_schemes': ['governmentschemes', 'subsidies', 'farmerschemes', 'benefits', 'scheme', 'subsidy'],
        'agri_expert_chatbot': ['chatbot', 'expert', 'askexpert', 'agriculturehelp', 'help', 'ask', 'question'],
        'pest_detection': ['pestdetection', 'insect', 'pestclassification', 'croppest', 'pest', 'insect'],
        'pest_report': ['pestreport', 'pestdata', 'pestsummary', 'croppestreport', 'report'],
        'pest_map': ['pestmap', 'infestationmap', 'pestdistribution', 'croppestmap', 'map'],
        'live_market_price': ['livemarketprice', 'mandirate', 'croprice', 'marketupdates', 'price', 'market'],
        'agriculture_news': ['agriculturenews', 'farmnews', 'cropnews', 'news', 'update', 'latest'],
        'farms_and_tools': ['tools', 'equipment', 'farmingtools', 'machinery', 'tool', 'machine'],
        'farmer_to_farmer_trade': ['farmertrade', 'sellcrop', 'buycrop', 'peertrade', 'farmermarketplace', 'sell', 'buy', 'trade'],
        'farmer_dashboard': ['farmerdashboard', 'profile', 'farmstats', 'farmsummary', 'overview', 'dashboard', 'stats']
    }
    
    # Calculate scores for each page
    page_scores = {}
    for page_name, keywords in keyword_mappings.items():
        score = 0
        matched_keywords = []
        
        for keyword in keywords:
            if keyword in query_lower:
                score += 1
                matched_keywords.append(keyword)
        
        if score > 0:
            page_scores[page_name] = {
                'score': score,
                'matched_keywords': matched_keywords,
                'confidence': min(score / len(keywords), 1.0)
            }
    
    # Sort by score and get top predictions
    sorted_pages = sorted(page_scores.items(), key=lambda x: x[1]['score'], reverse=True)
    
    for page_name, data in sorted_pages[:top_k]:
        # Get page info from app structure
        page_info = None
        for feature in app_structure['features']:
            if feature['page_name'] == page_name:
                page_info = feature
                break
        
        predictions.append({
            'page_name': page_name,
            'confidence': data['confidence'],
            'matched_keywords': data['matched_keywords'],
            'description': page_info['description'] if page_info else '',
            'action_message': page_info['action_message'] if page_info else '',
            'original_query': query
        })
    
    return {
        'status': 'success',
        'query': query,
        'predictions': predictions,
        'total_candidates': len(keyword_mappings),
        'method': 'keyword_matching'
    }

@app.route('/')
def home():
    """Home endpoint with interactive API dashboard"""
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>🌾 Agriculture AI API Dashboard</title>
        <style>
            body { 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                margin: 0; 
                padding: 20px; 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
            }
            .container { 
                max-width: 1200px; 
                margin: 0 auto; 
                background: white; 
                padding: 30px; 
                border-radius: 15px; 
                box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            }
            h1 { 
                color: #2c5530; 
                text-align: center; 
                margin-bottom: 30px; 
                font-size: 2.5em;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
            }
            .subtitle {
                text-align: center;
                color: #666;
                margin-bottom: 40px;
                font-size: 1.2em;
            }
            .input-section {
                background: #f8f9fa;
                padding: 25px;
                border-radius: 10px;
                margin-bottom: 30px;
                border: 2px solid #e9ecef;
            }
            .input-group {
                display: flex;
                gap: 10px;
                margin-bottom: 15px;
            }
            .query-input {
                flex: 1;
                padding: 15px;
                border: 2px solid #ddd;
                border-radius: 8px;
                font-size: 16px;
                transition: border-color 0.3s;
            }
            .query-input:focus {
                outline: none;
                border-color: #28a745;
                box-shadow: 0 0 10px rgba(40, 167, 69, 0.2);
            }
            .predict-btn {
                background: linear-gradient(45deg, #28a745, #20c997);
                color: white;
                padding: 15px 25px;
                border: none;
                border-radius: 8px;
                cursor: pointer;
                font-size: 16px;
                font-weight: bold;
                transition: transform 0.2s;
            }
            .predict-btn:hover {
                transform: translateY(-2px);
                box-shadow: 0 5px 15px rgba(40, 167, 69, 0.3);
            }
            .examples {
                display: flex;
                flex-wrap: wrap;
                gap: 8px;
                margin-top: 15px;
            }
            .example-tag {
                background: #e3f2fd;
                color: #1976d2;
                padding: 5px 12px;
                border-radius: 20px;
                font-size: 12px;
                cursor: pointer;
                transition: background 0.2s;
            }
            .example-tag:hover {
                background: #bbdefb;
            }
            .result-section {
                background: #fff;
                border: 1px solid #ddd;
                border-radius: 10px;
                padding: 20px;
                margin-top: 20px;
                min-height: 100px;
                display: none;
            }
            .prediction-item {
                background: #f8f9fa;
                border-left: 4px solid #28a745;
                padding: 15px;
                margin: 10px 0;
                border-radius: 5px;
                transition: transform 0.2s;
            }
            .prediction-item:hover {
                transform: translateX(5px);
            }
            .prediction-title {
                font-weight: bold;
                color: #2c5530;
                font-size: 1.1em;
                margin-bottom: 5px;
            }
            .confidence-bar {
                background: #e9ecef;
                height: 8px;
                border-radius: 4px;
                overflow: hidden;
                margin: 8px 0;
            }
            .confidence-fill {
                background: linear-gradient(90deg, #28a745, #20c997);
                height: 100%;
                transition: width 0.5s ease;
            }
            .keywords {
                color: #666;
                font-size: 0.9em;
                margin-top: 5px;
            }
            .endpoint { 
                background: #f8f9fa; 
                margin: 15px 0; 
                padding: 20px; 
                border-radius: 8px; 
                border-left: 4px solid #28a745; 
            }
            .method { 
                display: inline-block; 
                padding: 4px 8px; 
                border-radius: 4px; 
                font-weight: bold; 
                margin-right: 10px; 
            }
            .get { background: #d4edda; color: #155724; }
            .post { background: #cce5ff; color: #004085; }
            .endpoint-url { 
                font-family: monospace; 
                background: #e9ecef; 
                padding: 5px 10px; 
                border-radius: 4px; 
            }
            .description { margin-top: 10px; color: #666; }
            .test-btn { 
                background: #007bff; 
                color: white; 
                padding: 8px 16px; 
                border: none; 
                border-radius: 4px; 
                cursor: pointer; 
                margin-top: 10px; 
            }
            .test-btn:hover { background: #0056b3; }
            .response { 
                background: #f8f9fa; 
                border: 1px solid #dee2e6; 
                border-radius: 4px; 
                padding: 10px; 
                margin-top: 10px; 
                font-family: monospace; 
                white-space: pre-wrap; 
                max-height: 300px;
                overflow-y: auto;
            }
            .loading {
                text-align: center;
                color: #666;
                font-style: italic;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🌾 Agriculture AI API Dashboard</h1>
            <p class="subtitle">
                Intelligent page prediction for agriculture applications using AI
            </p>
            
            <!-- Interactive Query Section -->
            <div class="input-section">
                <h3 style="margin-top: 0; color: #2c5530;">🎯 AI Query Predictor</h3>
                <div class="input-group">
                    <input type="text" id="user-query" class="query-input" 
                           placeholder="Enter your agriculture query here... (e.g., 'I want to predict my crop yield')">
                    <button class="predict-btn" onclick="predictPage()">🔍 Predict Page</button>
                </div>
                <div class="examples">
                    <strong>Try these examples:</strong>
                    <span class="example-tag" onclick="setQuery('I want to predict my crop yield')">Predict crop yield</span>
                    <span class="example-tag" onclick="setQuery('My crops have yellow leaves')">Crop disease</span>
                    <span class="example-tag" onclick="setQuery('Show me satellite images')">Satellite analysis</span>
                    <span class="example-tag" onclick="setQuery('What is the market price for rice')">Market prices</span>
                    <span class="example-tag" onclick="setQuery('I need help with irrigation')">Irrigation help</span>
                    <span class="example-tag" onclick="setQuery('Recommend crops for my soil')">Crop recommendation</span>
                    <span class="example-tag" onclick="setQuery('Check fertilizer quality')">Fertilizer check</span>
                    <span class="example-tag" onclick="setQuery('Connect with farmers')">Community</span>
                </div>
            </div>

            <!-- Results Section -->
            <div id="result-section" class="result-section">
                <h3 style="margin-top: 0; color: #2c5530;">🤖 AI Prediction Results</h3>
                <div id="prediction-results"></div>
            </div>

            <!-- API Endpoints Section -->
            <h2 style="color: #2c5530; margin-top: 40px;">📡 API Endpoints</h2>
            
            <div class="endpoint">
                <span class="method post">POST</span>
                <span class="endpoint-url">/api/predict</span>
                <div class="description">🤖 AI-powered page prediction from user input</div>
                <button class="test-btn" onclick="testPredictEndpoint()">Test Endpoint</button>
                <div class="response" id="response-predict" style="display: none;"></div>
            </div>

            <div class="endpoint">
                <span class="method get">GET</span>
                <span class="endpoint-url">/api/features</span>
                <div class="description">Get all available agriculture features</div>
                <button class="test-btn" onclick="testEndpoint('/api/features')">Test Endpoint</button>
                <div class="response" id="response-features" style="display: none;"></div>
            </div>

            <div class="endpoint">
                <span class="method get">GET</span>
                <span class="endpoint-url">/api/yield-prediction</span>
                <div class="description">Get yield prediction data</div>
                <button class="test-btn" onclick="testEndpoint('/api/yield-prediction')">Test Endpoint</button>
                <div class="response" id="response-yield" style="display: none;"></div>
            </div>

            <div class="endpoint">
                <span class="method get">GET</span>
                <span class="endpoint-url">/api/market-prices</span>
                <div class="description">Get live market prices</div>
                <button class="test-btn" onclick="testEndpoint('/api/market-prices')">Test Endpoint</button>
                <div class="response" id="response-market" style="display: none;"></div>
            </div>

            <div class="endpoint">
                <span class="method get">GET</span>
                <span class="endpoint-url">/api/health</span>
                <div class="description">Health check endpoint</div>
                <button class="test-btn" onclick="testEndpoint('/api/health')">Test Endpoint</button>
                <div class="response" id="response-health" style="display: none;"></div>
            </div>
        </div>

        <script>
            function setQuery(query) {
                document.getElementById('user-query').value = query;
            }

            async function predictPage() {
                const queryInput = document.getElementById('user-query');
                const query = queryInput.value.trim();
                
                if (!query) {
                    alert('Please enter a query!');
                    return;
                }
                
                const resultSection = document.getElementById('result-section');
                const resultsDiv = document.getElementById('prediction-results');
                
                resultSection.style.display = 'block';
                resultsDiv.innerHTML = '<div class="loading">🔄 Processing your query...</div>';
                
                try {
                    const response = await fetch('/api/predict', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            query: query,
                            top_k: 3
                        })
                    });
                    
                    const data = await response.json();
                    
                    if (data.status === 'success' && data.predictions) {
                        let html = '';
                        data.predictions.forEach((pred, index) => {
                            const confidence = Math.round(pred.confidence * 100);
                            html += `
                                <div class="prediction-item">
                                    <div class="prediction-title">${index + 1}. ${pred.page_name.replace('_', ' ').toUpperCase()}</div>
                                    <div class="confidence-bar">
                                        <div class="confidence-fill" style="width: ${confidence}%"></div>
                                    </div>
                                    <div style="font-size: 0.9em; color: #666;">
                                        Confidence: ${confidence}% | 
                                        Keywords: ${pred.matched_keywords.join(', ')}
                                    </div>
                                    <div style="margin-top: 8px; font-style: italic; color: #555;">
                                        ${pred.description}
                                    </div>
                                </div>
                            `;
                        });
                        resultsDiv.innerHTML = html;
                    } else {
                        resultsDiv.innerHTML = '<div style="color: red;">❌ Error: ' + (data.error || 'Unknown error') + '</div>';
                    }
                    
                } catch (error) {
                    resultsDiv.innerHTML = '<div style="color: red;">❌ Error: ' + error.message + '</div>';
                }
            }

            async function testPredictEndpoint() {
                try {
                    const response = await fetch('/api/predict', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            query: 'I want to predict my crop yield',
                            top_k: 3
                        })
                    });
                    const data = await response.json();
                    const responseDiv = document.getElementById('response-predict');
                    responseDiv.style.display = 'block';
                    responseDiv.textContent = JSON.stringify(data, null, 2);
                } catch (error) {
                    const responseDiv = document.getElementById('response-predict');
                    responseDiv.style.display = 'block';
                    responseDiv.textContent = 'Error: ' + error.message;
                }
            }

            async function testEndpoint(url) {
                try {
                    const response = await fetch(url);
                    const data = await response.json();
                    const responseDiv = document.getElementById('response-' + url.split('/').pop());
                    responseDiv.style.display = 'block';
                    responseDiv.textContent = JSON.stringify(data, null, 2);
                } catch (error) {
                    const responseDiv = document.getElementById('response-' + url.split('/').pop());
                    responseDiv.style.display = 'block';
                    responseDiv.textContent = 'Error: ' + error.message;
                }
            }

            // Allow Enter key to submit query
            document.getElementById('user-query').addEventListener('keypress', function(e) {
                if (e.key === 'Enter') {
                    predictPage();
                }
            });
        </script>
    </body>
    </html>
    """)

@app.route('/api/predict', methods=['POST'])
def predict():
    """Main prediction endpoint that takes user input"""
    try:
        data = request.get_json()
        query = data.get('query', '')
        top_k = data.get('top_k', 3)
        
        if not query:
            return jsonify({
                'status': 'error',
                'message': 'Query parameter is required',
                'timestamp': datetime.datetime.now().isoformat()
            })
        
        # Get predictions using our simple AI system
        result = predict_agriculture_page(query, top_k)
        
        return jsonify({
            'status': 'success',
            'query': query,
            'predictions': result['predictions'],
            'total_candidates': result['total_candidates'],
            'method': result['method'],
            'timestamp': datetime.datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Prediction failed: {str(e)}',
            'timestamp': datetime.datetime.now().isoformat()
        })

@app.route('/api/features')
def get_features():
    """Get all available features from the app structure"""
    return jsonify({
        'status': 'success',
        'data': app_structure['features'],
        'total_features': len(app_structure['features']),
        'timestamp': datetime.datetime.now().isoformat()
    })

@app.route('/api/yield-prediction')
def yield_prediction():
    """Get yield prediction data"""
    return jsonify({
        'status': 'success',
        'data': SAMPLE_DATA['yield_prediction'],
        'timestamp': datetime.datetime.now().isoformat()
    })

@app.route('/api/satellite-analysis')
def satellite_analysis():
    """Get satellite analysis data"""
    return jsonify({
        'status': 'success',
        'data': SAMPLE_DATA['satellite_analysis'],
        'timestamp': datetime.datetime.now().isoformat()
    })

@app.route('/api/crop-disease')
def crop_disease():
    """Get crop disease detection data"""
    return jsonify({
        'status': 'success',
        'data': SAMPLE_DATA['crop_disease'],
        'timestamp': datetime.datetime.now().isoformat()
    })

@app.route('/api/market-prices')
def market_prices():
    """Get live market prices"""
    return jsonify({
        'status': 'success',
        'data': SAMPLE_DATA['market_prices'],
        'timestamp': datetime.datetime.now().isoformat()
    })

@app.route('/api/weather')
def weather_data():
    """Get weather data"""
    return jsonify({
        'status': 'success',
        'data': SAMPLE_DATA['weather_data'],
        'timestamp': datetime.datetime.now().isoformat()
    })

@app.route('/api/crop-recommendation', methods=['POST'])
def crop_recommendation():
    """Get crop recommendations based on conditions"""
    data = request.get_json()
    
    # Simple recommendation logic
    recommendations = []
    if data.get('soil_type') == 'clay' and data.get('ph_level', 0) > 6:
        recommendations.append('Rice - Suitable for clay soil with good pH')
    if data.get('temperature', 0) > 20 and data.get('rainfall', 0) > 1000:
        recommendations.append('Wheat - Good for moderate temperature and rainfall')
    if data.get('ph_level', 0) < 7:
        recommendations.append('Cotton - Suitable for slightly acidic soil')
    
    return jsonify({
        'status': 'success',
        'data': {
            'input_conditions': data,
            'recommendations': recommendations,
            'confidence': random.randint(75, 95)
        },
        'timestamp': datetime.datetime.now().isoformat()
    })

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Agriculture AI API is running successfully',
        'timestamp': datetime.datetime.now().isoformat()
    })

@app.route('/api/endpoints')
def get_endpoints():
    """Get all available API endpoints"""
    endpoints = [
        {
            'path': '/api/predict',
            'method': 'POST',
            'description': 'AI-powered page prediction from user input',
            'parameters': {
                'query': 'string (required)',
                'top_k': 'number (optional, default: 3)'
            }
        },
        {
            'path': '/api/features',
            'method': 'GET',
            'description': 'Get all available agriculture features',
            'parameters': None
        },
        {
            'path': '/api/yield-prediction',
            'method': 'GET',
            'description': 'Get yield prediction data for crops',
            'parameters': None
        },
        {
            'path': '/api/market-prices',
            'method': 'GET',
            'description': 'Get live market prices for various crops',
            'parameters': None
        },
        {
            'path': '/api/health',
            'method': 'GET',
            'description': 'Health check endpoint',
            'parameters': None
        }
    ]
    
    return jsonify({
        'status': 'success',
        'data': endpoints,
        'total_endpoints': len(endpoints),
        'timestamp': datetime.datetime.now().isoformat()
    })

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') != 'production'
    app.run(debug=debug, host='0.0.0.0', port=port)