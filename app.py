"""Flask application for AI-Powered Fake Job Detection."""

import csv
import io
import os
from datetime import datetime

import pytesseract

from flask import (
  Flask,
  flash,
  jsonify,
  make_response,
  redirect,
  render_template,
  request,
  url_for,
)

# Point pytesseract to Tesseract installation on Windows
# Update this path if Tesseract is installed in a different location
if os.name == 'nt':  # Windows
  pytesseract.pytesseract.pytesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from config import Config
from models.predict import analyze_job, get_predictor
from services.ocr_service import extract_text_from_upload
from utils.database import (
  get_all_predictions,
  get_prediction_by_id,
  get_recent_predictions,
  init_db,
  save_prediction,
)


def create_app() -> Flask:
  """Application factory."""
  app = Flask(__name__)
  app.config.from_object(Config)

  init_db()

  @app.context_processor
  def inject_globals():
    return {
      'project_name': Config.PROJECT_NAME,
      'developer_name': Config.DEVELOPER_NAME,
      'github_url': Config.GITHUB_URL,
      'current_year': Config.CURRENT_YEAR,
    }

  @app.route('/')
  def index():
    recent = get_recent_predictions(limit=8)
    model_ready = os.path.exists(Config.MODEL_PATH)
    return render_template('index.html', recent_predictions=recent, model_ready=model_ready)

  @app.route('/about')
  def about():
    return render_template('about.html')

  @app.route('/predict', methods=['POST'])
  def predict():
    company = request.form.get('company_name', '').strip()
    job_title = request.form.get('job_title', '').strip()
    email = request.form.get('email', '').strip()
    website = request.form.get('website', '').strip()
    salary = request.form.get('salary', '').strip()
    location = request.form.get('location', '').strip()
    description = request.form.get('description', '').strip()

    # For offer/url/upload modes, company and job_title may be empty (will be extracted)
    if not description:
      flash('Job description or content is required.', 'warning')
      return redirect(url_for('index'))

    if len(description) < 20:
      flash('Please provide a more detailed job description (at least 20 characters).', 'warning')
      return redirect(url_for('index'))

    if not os.path.exists(Config.MODEL_PATH):
      flash('ML model not trained yet. Please run models/train_model.py first.', 'danger')
      return redirect(url_for('index'))

    # If user uploaded a file, extract text from it for analysis.
    job_file = request.files.get('job_file')
    if job_file and job_file.filename:
      try:
        extracted_text = extract_text_from_upload(job_file).strip()
        if not extracted_text:
          flash('Uploaded file did not contain readable text. Please try another image or PDF.', 'warning')
          return redirect(url_for('index'))
        description = extracted_text
      except Exception as exc:
        flash(f'OCR extraction failed: {str(exc)}', 'warning')
        return redirect(url_for('index'))

    job_data = {
      'company_name': company,
      'job_title': job_title,
      'email': email,
      'website': website,
      'salary': salary,
      'location': location,
      'description': description,
    }

    try:
      result = analyze_job(job_data)
    except Exception as exc:
      flash(f'Prediction error: {str(exc)}', 'danger')
      return redirect(url_for('index'))

    # Use extracted company if form company was empty
    final_company = company or result.get('job_data', {}).get('company_name', 'Unknown')
    final_job_title = job_title or result.get('job_data', {}).get('job_title', 'Job Opportunity')
    print(f"[APP] Stage 1 - Form company: '{company}'")
    print(f"[APP] Stage 2 - Extracted company from result: '{result.get('job_data', {}).get('company_name')}'")
    print(f"[APP] Stage 3 - Final company to save: '{final_company}'")

    # Prepare persistence values (trust-based)
    reasons_text = '; '.join(result.get('detailed_explanation', []) or [])
    recommendations_text = '; '.join(result.get('recommendations', []) or [])
    prediction_id = save_prediction(
      company=final_company,
      job_title=final_job_title,
      prediction=result.get('risk_level', ''),
      confidence=0.0,
      trust_score=int(result.get('trust_score', 0)),
      risk_level=result.get('risk_level', ''),
      detailed_explanation=reasons_text,
      recommendations=recommendations_text,
      email=email,
      website=website,
      salary=salary,
      location=location,
      reasons=reasons_text,
    )
    result['prediction_id'] = prediction_id

    return render_template('result.html', result=result)

  @app.route('/api/predict', methods=['POST'])
  def api_predict():
    data = request.get_json(silent=True) or {}
    company = data.get('company_name', '').strip()
    job_title = data.get('job_title', '').strip()
    description = data.get('description', '').strip()

    if not description:
      return jsonify({'error': 'description is required'}), 400

    if len(description) < 20:
      return jsonify({'error': 'description must be at least 20 characters'}), 400

    if not os.path.exists(Config.MODEL_PATH):
      return jsonify({'error': 'Model not trained'}), 503

    job_data = {
      'company_name': company,
      'job_title': data.get('job_title', ''),
      'email': data.get('email', ''),
      'website': data.get('website', ''),
      'salary': data.get('salary', ''),
      'location': data.get('location', ''),
      'description': description,
    }

    try:
      result = analyze_job(job_data)
      # Use extracted company/job_title if form values are empty
      final_company = company or result.get('job_data', {}).get('company_name', 'Unknown')
      final_job_title = job_title or result.get('job_data', {}).get('job_title', 'Job Opportunity')
      print(f"[API] Final company to save: '{final_company}'")
      print(f"[API] Final job_title to save: '{final_job_title}'")
      
      recommendations_text = '; '.join(result.get('recommendations', []) or [])
      reasons_text = '; '.join(result.get('detailed_explanation', []) or [])
      save_prediction(
        company=final_company,
        job_title=final_job_title,
        prediction=result.get('risk_level', ''),
        confidence=0.0,
        trust_score=int(result.get('trust_score', 0)),
        risk_level=result.get('risk_level', ''),
        detailed_explanation=reasons_text,
        recommendations=recommendations_text,
        email=job_data['email'],
        website=job_data['website'],
        salary=job_data['salary'],
        location=job_data['location'],
        reasons=reasons_text,
      )
      return jsonify(result)
    except Exception as exc:
      return jsonify({'error': str(exc)}), 500

  @app.route('/export/csv')
  def export_csv():
    predictions = get_all_predictions()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
      'ID', 'Company', 'Job Title', 'Email', 'Website', 'Salary',
      'Location', 'Risk Level', 'Trust Score', 'Reasons', 'Timestamp',
    ])
    for row in predictions:
      writer.writerow([
        row['id'], row['company'], row['job_title'], row['email'],
        row['website'], row['salary'], row['location'], row.get('risk_level', ''),
        row.get('trust_score', ''), row.get('reasons', ''), row['created_at'],
      ])

    response = make_response(output.getvalue())
    response.headers['Content-Disposition'] = 'attachment; filename=prediction_history.csv'
    response.headers['Content-Type'] = 'text/csv'
    return response

  @app.route('/download/pdf/<int:prediction_id>')
  def download_pdf(prediction_id: int):
    record = get_prediction_by_id(prediction_id)
    if not record:
      flash('Prediction record not found.', 'warning')
      return redirect(url_for('index'))

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.75 * inch)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
      'CustomTitle',
      parent=styles['Heading1'],
      fontSize=18,
      spaceAfter=12,
      textColor=colors.HexColor('#1e3a5f'),
    )
    elements = []

    elements.append(Paragraph('Job Scam Detection Report', title_style))
    elements.append(Paragraph(
      f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}',
      styles['Normal'],
    ))
    elements.append(Spacer(1, 0.3 * inch))

    data = [
      ['Company', record['company']],
      ['Job Title', record['job_title']],
      ['Email', record['email'] or 'N/A'],
      ['Website', record['website'] or 'N/A'],
      ['Salary', record['salary'] or 'N/A'],
      ['Location', record['location'] or 'N/A'],
      ['Risk Level', record.get('risk_level', 'N/A')],
      ['Trust Score', f"{record.get('trust_score', 0)}%"],
      ['Analyzed At', record['created_at']],
    ]
    table = Table(data, colWidths=[2 * inch, 4.5 * inch])
    table.setStyle(TableStyle([
      ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#1e3a5f')),
      ('TEXTCOLOR', (0, 0), (0, -1), colors.white),
      ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
      ('FONTSIZE', (0, 0), (-1, -1), 10),
      ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
      ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
      ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(table)

    if record.get('reasons'):
      elements.append(Spacer(1, 0.3 * inch))
      elements.append(Paragraph('Analysis Reasons', styles['Heading2']))
      for reason in record['reasons'].split(';'):
        if reason.strip():
          elements.append(Paragraph(f'• {reason.strip()}', styles['Normal']))

    doc.build(elements)
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = (
      f'attachment; filename=job_analysis_{prediction_id}.pdf'
    )
    return response

  @app.errorhandler(404)
  def not_found(error):
    return render_template('404.html'), 404

  @app.errorhandler(500)
  def server_error(error):
    return render_template('404.html', error_message='Internal server error'), 500

  return app


app = create_app()

if __name__ == '__main__':
  if os.path.exists(Config.MODEL_PATH):
    get_predictor()
  app.run(debug=Config.DEBUG, host='0.0.0.0', port=5000)
