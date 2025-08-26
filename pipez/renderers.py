from django.http import HttpResponse
from django.template.loader import render_to_string
from weasyprint import HTML

def html_to_pdf_response(request, template_name, context):
    html_content = render_to_string(template_name, context)
    html = HTML(string=html_content, base_url=request.build_absolute_uri())
    pdf_bytes = html.write_pdf()
    return HttpResponse(pdf_bytes, content_type='application/pdf')