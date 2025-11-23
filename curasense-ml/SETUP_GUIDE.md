# CuraSense Diagnosis with PDF Upload - Setup and Usage Guide

## 🎯 New Features Added

1. **PDF Parsing**: Upload medical report PDFs for automated analysis
2. **Text Input**: Enter symptoms and patient information directly
3. **Modern Web Interface**: Beautiful, responsive frontend with drag-and-drop support
4. **Real-time Processing**: Live feedback and progress indicators

## 📦 Installation

### 1. Install Dependencies

```powershell
pip install -r requirements.txt
```

New dependencies added:
- `uvicorn` - ASGI server for FastAPI
- `python-multipart` - File upload support
- `PyPDF2` - PDF text extraction
- `pdfplumber` - Advanced PDF parsing (fallback method)

### 2. Environment Setup

Make sure your `.env` file contains:

```env
GOOGLE_API_KEY=your_google_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

## 🚀 Running the Application

### Start the Backend Server

```powershell
# Navigate to the project directory
cd curasense-ml

# Start the FastAPI server
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

### Access the Frontend

Open your browser and navigate to:
```
http://localhost:8000
```

## 📝 API Endpoints

### 1. Text Diagnosis
**POST** `/diagnose/text/`

Request body:
```json
{
  "text": "Patient symptoms and information..."
}
```

### 2. PDF Diagnosis
**POST** `/diagnose/pdf/`

Form data:
- `file`: PDF file (multipart/form-data)

### 3. Frontend
**GET** `/`

Serves the HTML interface

## 🎨 Frontend Features

### Text Input Tab
- Enter patient symptoms, medical history, or clinical observations
- Click "Analyze Text" to process

### PDF Upload Tab
- **Click to upload** or **drag and drop** PDF files
- Supports files up to 10MB
- Real-time file validation
- Visual feedback for file selection

### Results Display
- Markdown-formatted reports
- Syntax highlighting for medical terms
- Scrollable content area
- Error handling with clear messages

## 📄 Supported PDF Formats

The system can extract text from:
- Medical reports
- Lab results
- Clinical notes
- Patient records
- Prescription documents

**Note**: PDFs must contain actual text (not scanned images). For image-based PDFs, OCR preprocessing would be needed.

## 🔧 How It Works

### PDF Processing Pipeline

1. **Upload**: User uploads PDF through the web interface
2. **Extraction**: Backend extracts text using pdfplumber (primary) or PyPDF2 (fallback)
3. **Validation**: Checks if extracted text is suitable for analysis
4. **NER Processing**: HuggingFace model extracts medical entities
5. **Agent Processing**: CrewAI agents perform:
   - NER validation
   - Preliminary diagnosis
   - Best practices search (Tavily)
   - Report generation
6. **Display**: Markdown report shown in the browser

### Architecture

```
Frontend (HTML/JS)
    ↓ HTTP Request
FastAPI Backend
    ↓
PDF Parser (src/pdf_parser.py)
    ↓
CDSS Pipeline (flow.py)
    ↓
├─ HuggingFace NER
├─ NER Validation Crew
├─ Preliminary Diagnosis Crew
├─ Best Practices Search (Tavily)
└─ Report Writing Crew
    ↓
Markdown Report
    ↓ HTTP Response
Frontend Display
```

## 🐛 Troubleshooting

### PDF Extraction Fails
- Ensure PDF contains actual text (not just images)
- Check file size (must be < 10MB)
- Verify PDF is not password-protected

### API Key Errors
- Verify `.env` file is in the correct directory
- Check that both `GOOGLE_API_KEY` and `TAVILY_API_KEY` are set
- Restart the server after updating environment variables

### Port Already in Use
```powershell
# Use a different port
uvicorn app:app --reload --port 8001
```

## 📊 Example Usage

### Text Input Example
```
Patient is a 45-year-old male presenting with:
- Chest pain (substernal, radiating to left arm)
- Shortness of breath on exertion
- Elevated blood pressure (150/95 mmHg)
- Medical history: Type 2 diabetes, hypertension
- Lab results: Total cholesterol 240 mg/dL, LDL 160 mg/dL
```

### PDF Upload Example
Upload any medical report PDF containing patient information, symptoms, lab results, or clinical observations.

## 🔐 Security Considerations

For production deployment:

1. **CORS Settings**: Update `allow_origins` in `app.py` to specific domains
2. **File Size Limits**: Adjust max upload size as needed
3. **Authentication**: Add user authentication for sensitive medical data
4. **HTTPS**: Use SSL/TLS certificates
5. **Data Privacy**: Ensure HIPAA compliance for medical data

## 📚 Next Steps

Potential enhancements:
- OCR support for scanned PDFs
- Multi-file batch processing
- User authentication and session management
- Report history and export features
- Integration with EHR systems
