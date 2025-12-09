# app.py
from flask import Flask, render_template, request, send_file, redirect, url_for, flash
from werkzeug.utils import secure_filename
from stego import encode_message_in_image, decode_message_from_image
import os, io

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.secret_key = 'replace-with-a-secure-secret'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/encode', methods=['POST'])
def encode():
    f = request.files.get('image')
    message = request.form.get('message', '')
    if not f or message == '':
        flash('Image and message required.')
        return redirect(url_for('index'))
    filename = secure_filename(f.filename)
    data = f.read()
    out_bytes = encode_message_in_image(data, message)
    if out_bytes is None:
        flash('Encoding failed. Image too small or unsupported format.')
        return redirect(url_for('index'))
    return send_file(io.BytesIO(out_bytes),
                     as_attachment=True,
                     download_name=f'stego_{filename}',
                     mimetype='image/png')

@app.route('/decode', methods=['POST'])
def decode():
    f = request.files.get('image')
    if not f:
        flash('Image required for decoding.')
        return redirect(url_for('index'))
    data = f.read()
    message = decode_message_from_image(data)
    if message is None:
        flash('No hidden message found or decode failed.')
        return redirect(url_for('index'))
    return render_template('result.html', message=message)

if __name__ == '__main__':
    app.run(debug=True)
    