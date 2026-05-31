import io
import markdown
from typing import Optional

def markdown_to_pdf(md_text: str) -> Optional[bytes]:
    """
    Converts markdown text to HTML, then converts the HTML to a PDF byte stream.
    Tries WeasyPrint first, then falls back to xhtml2pdf.
    """
    # Convert markdown to basic HTML with simple styling
    html_content = markdown.markdown(md_text, extensions=['extra', 'tables', 'codehilite'])
    
    styled_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body {{
                font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
                color: #333333;
                line-height: 1.6;
                padding: 40px;
                font-size: 14px;
            }}
            h1 {{
                font-size: 26px;
                color: #1e293b;
                border-bottom: 2px solid #3b82f6;
                padding-bottom: 8px;
                margin-top: 0;
            }}
            h2 {{
                font-size: 20px;
                color: #2563eb;
                margin-top: 30px;
                border-bottom: 1px solid #e2e8f0;
                padding-bottom: 6px;
            }}
            h3 {{
                font-size: 16px;
                color: #1e3a8a;
            }}
            p, li {{
                margin-bottom: 12px;
            }}
            ul, ol {{
                padding-left: 20px;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 20px;
                margin-bottom: 20px;
            }}
            th, td {{
                border: 1px solid #cbd5e1;
                padding: 10px;
                text-align: left;
            }}
            th {{
                background-color: #f1f5f9;
                font-weight: bold;
            }}
            a {{
                color: #2563eb;
                text-decoration: none;
            }}
            code {{
                background-color: #f8fafc;
                padding: 2px 4px;
                border-radius: 4px;
                font-family: monospace;
            }}
        </style>
    </head>
    <body>
        {html_content}
    </body>
    </html>
    """

    # Method 1: Try WeasyPrint
    try:
        from weasyprint import HTML
        pdf_bytes = HTML(string=styled_html).write_pdf()
        if pdf_bytes:
            print("Successfully compiled PDF using WeasyPrint.")
            return pdf_bytes
    except Exception as e:
        print(f"WeasyPrint not available or failed: {e}. Falling back to xhtml2pdf.")

    # Method 2: Fallback to xhtml2pdf (pure Python, simple installation)
    try:
        from xhtml2pdf import pisa
        pdf_buffer = io.BytesIO()
        pisa_status = pisa.CreatePDF(styled_html, dest=pdf_buffer)
        if not pisa_status.err:
            print("Successfully compiled PDF using xhtml2pdf.")
            return pdf_buffer.getvalue()
    except Exception as e:
        print(f"xhtml2pdf fallback failed: {e}")

    return None
