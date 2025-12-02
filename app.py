from flask import Flask, render_template, request, send_file, after_this_request
import yt_dlp
import os
import time
import random

app = Flask(__name__)

DOWNLOAD_FOLDER = 'downloads'
if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/descargar', methods=['POST'])
def descargar_audio():
    url = request.form.get('url')
    if not url: return "Falta la URL", 400

    # 1. LEER SECRETOS DE LA NUBE (Render)
    # Si estamos en tu PC y no configuramos esto, usará valores vacíos
    cookies_content = os.environ.get('YOUTUBE_COOKIES')
    proxy_url = os.environ.get('YOUTUBE_PROXY') 

    print(f"Procesando: {url}")

    # 2. GESTIÓN DE COOKIES TEMPORALES
    # Creamos un archivo de cookies "de usar y tirar" para esta descarga
    temp_cookie_file = f"temp_cookies_{random.randint(1000,9999)}.txt"
    
    # Si Render nos dio las cookies, las escribimos en el archivo
    if cookies_content:
        with open(temp_cookie_file, 'w') as f:
            f.write(cookies_content)

    # 3. CONFIGURACIÓN DE YT-DLP
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': f'{DOWNLOAD_FOLDER}/%(title)s.%(ext)s',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    }

    # Inyectamos Proxy y Cookies si existen
    if proxy_url:
        print("🌍 Usando Proxy configurado en el servidor")
        ydl_opts['proxy'] = proxy_url
    
    if cookies_content:
        ydl_opts['cookiefile'] = temp_cookie_file

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            final_filename = filename.rsplit('.', 1)[0] + '.mp3'
            
            time.sleep(1)

            # Limpieza: Borramos el MP3 y el archivo de cookies temporal
            @after_this_request
            def remove_files(response):
                try:
                    if os.path.exists(final_filename): os.remove(final_filename)
                    if os.path.exists(temp_cookie_file): os.remove(temp_cookie_file)
                except Exception as e:
                    print(f"Error limpieza: {e}")
                return response

            return send_file(final_filename, as_attachment=True)
            
    except Exception as e:
        # Si falla, aseguramos borrar la cookie temporal
        if os.path.exists(temp_cookie_file): os.remove(temp_cookie_file)
        return f"Error: {str(e)}", 500

if __name__ == '__main__':
    app.run(debug=True)