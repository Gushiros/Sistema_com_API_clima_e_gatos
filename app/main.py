from flask import Flask, render_template, request, Response, make_response 
import requests 
import json 

app = Flask(__name__) 
# --- CONFIGURAÇÕES --- 
OPENWEATHER_API_KEY = '' 
CAT_API_KEY = '' 
# Mapeamento de clima para busca de gato 
WEATHER_MAPPING = { 
    'Clear': 'sunglasses', 
    'Clouds': 'sleepy', 
    'Rain': 'wet', 
    'Drizzle': 'wet', 
    'Snow': 'winter', 
    'Thunderstorm': 'scared', 
    'Mist': 'cute', 
    'Fog': 'cute', 
    'Haze': 'cute' 
} 
 
# --- CLASSES DE ERRO CUSTOMIZADAS --- 
class CityNotFoundError(Exception): 
    """Cidade não encontrada na API""" 
    pass 
 
class APIKeyError(Exception): 
    """Chave de API inválida ou expirada""" 
    pass 
 
class ExternalAPIError(Exception): 
    """Erro ao conectar com serviços externos""" 
    pass 
 
# --- FUNÇÕES AUXILIARES --- 
 
def get_weather_data(city): 
    """ 
    Consulta o clima na OpenWeatherMap. 
    Retorna os dados brutos do clima ou levanta uma exceção. 
    """ 
    url = f"http://api.openweathermap.org/data/2.5/weather" 
    params = { 
        'q': city, 
        'appid': OPENWEATHER_API_KEY, 
        'units': 'metric', 
        'lang': 'pt_br' 
    } 
     
    try: 
        response = requests.get(url, params=params, timeout=10) 
    except requests.exceptions.Timeout: 
        raise ExternalAPIError("Tempo excedido ao conectar com o OpenWeatherMap") 
    except requests.exceptions.ConnectionError: 
        raise ExternalAPIError("Erro de conexão com o OpenWeatherMap.") 
     
    if response.status_code == 404: 
        raise CityNotFoundError(f"Cidade '{city}' não encontrada.") 
    elif response.status_code == 401: 
        raise APIKeyError("Chave de API do OpenWeatherMap inválida.") 
    elif response.status_code != 200: 
        raise ExternalAPIError(f"Erro do OpenWeatherMap: {response.status_code}") 
     
    return response.json() 
 
def get_cat_image(query): 
    """ 
    Consulta uma imagem de gato na TheCatAPI. 
    """ 
    url = f"https://api.thecatapi.com/v1/images/search" 
    params = { 
        'q': query, 
        'api_key': CAT_API_KEY 
    } 
     
    try: 
        response = requests.get(url, params=params, timeout=10) 
    except requests.exceptions.Timeout: 
        raise ExternalAPIError("Tempo excedido ao conectar com TheCatAPI.") 
    except requests.exceptions.ConnectionError: 
        raise ExternalAPIError("Erro de conexão com TheCatAPI.") 
     
    if response.status_code == 401: 
        raise APIKeyError("Chave de API da TheCatAPI inválida.") 
    elif response.status_code != 200: 
        raise ExternalAPIError(f"Erro da TheCatAPI: {response.status_code}") 
     
    data = response.json() 
     
    if not data or len(data) == 0: 
        raise ExternalAPIError("Nenhuma imagem de gato encontrada para este clima.") 
     
    return data[0]['url'] 
 
def process_city(city): 
    """ 
    Orquestra a lógica: Busca clima -> Mapeia -> Busca gato. 
    Retorna um dicionário com todos os dados processados. 
    """ 
    if not city or len(city.strip()) < 2: 
        raise ValueError("Nome da cidade inválido.") 
     
    # 1. Obtém dados do clima 
    weather_raw = get_weather_data(city) 
     
    main_weather = weather_raw['weather'][0]['main'] 
    description = weather_raw['weather'][0]['description'] 
    temp = weather_raw['main']['temp'] 
    humidity = weather_raw['main']['humidity'] 
     
    # 2. Decide a categoria do gato 
    cat_query = WEATHER_MAPPING.get(main_weather, 'cute') 
     
    # 3. Obtém imagem do gato 
    cat_url = get_cat_image(cat_query) 
     
    # Monta o objeto de resposta 
    return { 
        'location': city.strip().capitalize(), 
        'weather': { 
            'temperature': round(temp, 1), 
            'condition': main_weather, 
            'description': description, 
            'humidity': humidity 
        }, 
        'cat': { 
            'image_url': cat_url, 
            'query_used': cat_query 
        }, 
        'source': 'OpenWeatherMap & TheCatAPI', 
        'timestamp': f"{datetime.now().isoformat()}" 
    } 
 
def dict_to_xml(data): 
    """Converte dicionário para XML string""" 
    xml = dicttoxml(data, custom_root='response', attr_type=False) 
    return xml.decode('utf-8') 
 
# Necessário para o timestamp 
from datetime import datetime 
 
# --- ROTAS DO SERVIDOR --- 
 
@app.route('/', methods=['GET', 'POST']) 
def index(): 
    """Rota principal cominterface HTML""" 
    cat_image_url = None 
    weather_data = None 
    error_message = None 
 
    if request.method == 'POST': 
        city = request.form.get('city') 
         
        if city: 
            try: 
                result = process_city(city) 
                cat_image_url = result['cat']['image_url'] 
                weather_data = result 
            except CityNotFoundError as e: 
                error_message = str(e) 
            except APIKeyError as e: 
                error_message = "Erro de autenticação. Verifique suas chaves de API." 
            except (ExternalAPIError, ValueError) as e: 
                error_message = str(e) 
            except Exception as e: 
                error_message = f"Erro inesperado: {str(e)}" 
 
    return render_template('index.html',  
                           cat_image_url=cat_image_url,  
                           weather=weather_data,  
                           error=error_message) 
 
# --- ROTAS DA API (JSON E XML) --- 
 
@app.route('/api/v1/tempo', methods=['GET']) 
def api_weather(): 
    """ 
    API principal que retorna JSON ou XML. 
    Parâmetros: 
        - city: Nome da cidade (obrigatório) 
        - format: 'json' (padrão) ou 'xml' 
    """ 
    city = request.args.get('city') 
    output_format = request.args.get('format', 'json').lower() 
     
    # Validação do parâmetro 'city' 
    if not city: 
        error_resp = {'error': 'Parâmetro "city" é obrigatório.'} 
        return format_response(error_resp, 400, output_format) 
     
    try: 
        data = process_city(city) 
        status_code = 200 
         
    except CityNotFoundError as e: 
        data = {'error': str(e)} 
        status_code = 404 
         
    except APIKeyError as e: 
        data = {'error': 'Erro de autenticação com as APIs.'} 
        status_code = 401 
         
    except (ExternalAPIError, ValueError) as e: 
        data = {'error': str(e)} 
        status_code = 400 
         
    except Exception as e: 
        data = {'error': 'Erro interno no servidor.'} 
        status_code = 500 
 
    return format_response(data, status_code, output_format) 
 
def format_response(data, status_code, format_type): 
    """ 
    Helper para formatar a resposta em JSON ou XML. 
    """ 
    if format_type == 'xml': 
        try: 
            xml_data = dict_to_xml(data) 
            mimetype = 'application/xml' 
            response = Response(xml_data, status=status_code, 
mimetype=mimetype) 
        except Exception: 
            # Se falhar a conversão, retorna JSON como fallback 
            response = make_response(json.dumps(data), status_code) 
            response.headers['Content-Type'] = 'application/json' 
    else: 
        response = make_response(json.dumps(data), status_code) 
        response.headers['Content-Type'] = 'application/json' 
     
    return response 
 
# Rota de health check 
@app.route('/api/v1/status', methods=['GET']) 
def api_status(): 
    return make_response(json.dumps({'status': 'OK', 'service': 'Gato Climático API'}), 200) 
 
if __name__ == '__main__': 
    app.run(debug=True) 