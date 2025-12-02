import os
from flask import Flask, render_template_string, request, send_file
import yt_dlp

app = Flask(__name__)

# --- HTML BÁSICO PARA LA INTERFAZ ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Descargador YouTube</title>
    <style>
        body { font-family: sans-serif; display: flex; justify-content: center; align-items: center; height: 100vh; background-color: #f0f0f0; }
        .container { background: white; padding: 2rem; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); text-align: center; }
        input { padding: 10px; width: 80%; margin-bottom: 10px; border: 1px solid #ccc; border-radius: 5px; }
        button { padding: 10px 20px; background-color: #ff0000; color: white; border: none; border-radius: 5px; cursor: pointer; font-weight: bold; }
        button:hover { background-color: #cc0000; }
    </style>
</head>
<body>
    <div class="container">
        <h2>Descargador de Videos</h2>
        <form action="/descargar" method="post">
            <input type="text" name="url" placeholder="Pega el link de YouTube aquí" required>
            <br>
            <button type="submit">Descargar Video</button>
        </form>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/descargar', methods=['POST'])
def descargar():
    url = request.form['url']
    
    # --- AQUÍ ESTÁ LA MODIFICACIÓN CLAVE ---
    ydl_opts = {
        'format': 'best',  # Mejor calidad disponible (video + audio)
        'outtmpl': '%(title)s.%(ext)s',  # Plantilla de nombre
        'cookiefile': 'cookies.txt',     # <--- ESTO SOLUCIONA EL BLOQUEO
        'noplaylist': True,              # Evita descargar listas enteras por error
        'quiet': True,                   # Menos ruido en los logs
    }

    try:
        # Descargar el video
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
        
        # Enviar el archivo al usuario
        return send_file(filename, as_attachment=True)

    except Exception as e:
        return f"Ocurrió un error: {str(e)}"

if __name__ == '__main__':
    # Esto es para probar en local, en Render se usa Gunicorn
    app.run(host='0.0.0.0', port=10000)
