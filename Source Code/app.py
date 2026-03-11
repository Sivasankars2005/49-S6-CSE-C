import os
import shutil
import uuid
from flask import Flask, request, send_file, render_template, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
from pypdf import PdfReader, PdfWriter
import pdfplumber
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import io

from utils import allowed_file, is_valid_pdf

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'

for folder in [UPLOAD_FOLDER, OUTPUT_FOLDER]:
    if not os.path.exists(folder):
        os.makedirs(folder)

def clear_temp_files():
    """Clear all files in the uploads and outputs folders."""
    for folder in [UPLOAD_FOLDER, OUTPUT_FOLDER]:
        for filename in os.listdir(folder):
            file_path = os.path.join(folder, filename)
            try:
                if os.path.isfile(file_path) or os.path.islink(file_path):
                    os.unlink(file_path)
                elif os.path.isdir(file_path):
                    shutil.rmtree(file_path)
            except Exception as e:
                print(f'Failed to delete {file_path}. Reason: {e}')

# Ensure cleanup only once on startup
initialize_done = False

def initialize():
    global initialize_done
    if not initialize_done:
        clear_temp_files()
        initialize_done = True

@app.route('/')
def index():
    initialize()
    return render_template('index.html')

@app.route('/merge', methods=['POST'])
def merge_pdfs():
    if 'files' not in request.files:
        return jsonify({"error": "No files provided"}), 400
    
    files = request.files.getlist('files')
    writer = PdfWriter()
    
    temp_files = []
    try:
        for file in files:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                unique_name = f"{uuid.uuid4()}_{filename}"
                filepath = os.path.join(UPLOAD_FOLDER, unique_name)
                file.save(filepath)
                temp_files.append(filepath)
                
                if is_valid_pdf(filepath):
                    reader = PdfReader(filepath)
                    for page in reader.pages:
                        writer.add_page(page)
        
        output_filename = f"merged_{uuid.uuid4()}.pdf"
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)
        
        with open(output_path, "wb") as f:
            writer.write(f)
        
        return send_file(output_path, as_attachment=True, download_name="merged_document.pdf")
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/get_info', methods=['POST'])
def get_pdf_info():
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, f"{uuid.uuid4()}_{filename}")
        file.save(filepath)
        
        if is_valid_pdf(filepath):
            reader = PdfReader(filepath)
            return jsonify({"pages": len(reader.pages)})
    
    return jsonify({"error": "Invalid PDF"}), 400

@app.route('/split', methods=['POST'])
def split_pdf():
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    mode = request.form.get('mode', 'range') # 'all' or 'range'
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, f"{uuid.uuid4()}_{filename}")
        file.save(filepath)
        
        if is_valid_pdf(filepath):
            reader = PdfReader(filepath)
            
            if mode == 'all':
                # Create a temporary directory for split pages
                split_dir = os.path.join(OUTPUT_FOLDER, f"split_{uuid.uuid4()}")
                os.makedirs(split_dir)
                
                for i, page in enumerate(reader.pages):
                    writer = PdfWriter()
                    writer.add_page(page)
                    with open(os.path.join(split_dir, f"page_{i+1}.pdf"), "wb") as f:
                        writer.write(f)
                
                # Zip the directory
                zip_path = os.path.join(OUTPUT_FOLDER, f"split_{uuid.uuid4()}")
                shutil.make_archive(zip_path, 'zip', split_dir)
                shutil.rmtree(split_dir)
                
                return send_file(f"{zip_path}.zip", as_attachment=True, download_name="split_all_pages.zip")
            
            else: # range mode
                from_page = int(request.form.get('from_page', 1)) - 1
                to_page = int(request.form.get('to_page', 1))
                
                writer = PdfWriter()
                # Ensure indices are within bounds
                to_page = min(to_page, len(reader.pages))
                for i in range(from_page, to_page):
                    writer.add_page(reader.pages[i])
                
                output_filename = f"split_{uuid.uuid4()}.pdf"
                output_path = os.path.join(OUTPUT_FOLDER, output_filename)
                with open(output_path, "wb") as f:
                    writer.write(f)
                
                return send_file(output_path, as_attachment=True, download_name="split_document.pdf")
    
    return jsonify({"error": "Invalid PDF"}), 400

@app.route('/watermark', methods=['POST'])
def watermark_pdf():
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    text = request.form.get('text', 'CONFIDENTIAL')
    opacity = float(request.form.get('opacity', 0.3))
    font_size = int(request.form.get('font_size', 50))
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, f"{uuid.uuid4()}_{filename}")
        file.save(filepath)
        
        if is_valid_pdf(filepath):
            # Create watermark in memory
            packet = io.BytesIO()
            can = canvas.Canvas(packet, pagesize=letter)
            can.setFont("Helvetica", font_size)
            can.setStrokeColorRGB(0.5, 0.5, 0.5)
            can.setFillColorRGB(0.5, 0.5, 0.5, opacity)
            
            # Draw text diagonally
            can.saveState()
            can.translate(300, 400)
            can.rotate(45)
            can.drawCentredString(0, 0, text)
            can.restoreState()
            can.save()
            
            packet.seek(0)
            watermark_reader = PdfReader(packet)
            watermark_page = watermark_reader.pages[0]
            
            reader = PdfReader(filepath)
            writer = PdfWriter()
            
            for page in reader.pages:
                page.merge_page(watermark_page)
                writer.add_page(page)
            
            output_filename = f"watermarked_{uuid.uuid4()}.pdf"
            output_path = os.path.join(OUTPUT_FOLDER, output_filename)
            with open(output_path, "wb") as f:
                writer.write(f)
            
            return send_file(output_path, as_attachment=True, download_name="watermarked_document.pdf")

    return jsonify({"error": "Invalid PDF"}), 400

@app.route('/extract', methods=['POST'])
def extract_text():
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, f"{uuid.uuid4()}_{filename}")
        file.save(filepath)
        
        if is_valid_pdf(filepath):
            text = ""
            with pdfplumber.open(filepath) as pdf:
                for i, page in enumerate(pdf.pages):
                    text += f"--- Page {i+1} ---\n"
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n\n"
            
            output_filename = f"extracted_{uuid.uuid4()}.txt"
            output_path = os.path.join(OUTPUT_FOLDER, output_filename)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(text)
            
            return jsonify({"text": text, "download_url": f"/download/{output_filename}"})
            
    return jsonify({"error": "Invalid PDF"}), 400

@app.route('/encrypt', methods=['POST'])
def encrypt_pdf():
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    password = request.form.get('password')
    
    if file and allowed_file(file.filename) and password:
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, f"{uuid.uuid4()}_{filename}")
        file.save(filepath)
        
        if is_valid_pdf(filepath):
            reader = PdfReader(filepath)
            writer = PdfWriter()
            
            for page in reader.pages:
                writer.add_page(page)
            
            writer.encrypt(password)
            
            output_filename = f"encrypted_{uuid.uuid4()}.pdf"
            output_path = os.path.join(OUTPUT_FOLDER, output_filename)
            with open(output_path, "wb") as f:
                writer.write(f)
            
            return send_file(output_path, as_attachment=True, download_name="encrypted_document.pdf")

    return jsonify({"error": "Invalid Request"}), 400

@app.route('/download/<filename>')
def download_file(filename):
    return send_file(os.path.join(OUTPUT_FOLDER, filename), as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
