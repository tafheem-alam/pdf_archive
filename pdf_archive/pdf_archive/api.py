import frappe
import subprocess
import pikepdf
from pikepdf import Name, Dictionary
import os
import uuid
import glob

def convert_to_pdfa(input_file, output_file):

    pdfa_defs = glob.glob("/usr/share/ghostscript/*/lib/PDFA_def.ps")

    if not pdfa_defs:
        frappe.throw("PDFA_def.ps not found. Ghostscript installation incomplete.")

    pdfa_def = pdfa_defs[0]
    icc = "/usr/share/color/icc/ghostscript/srgb.icc"

    subprocess.run([
        "gs",
        "-dPDFA=3",
        "-dBATCH",
        "-dNOPAUSE",
        "-sDEVICE=pdfwrite",
        "-sColorConversionStrategy=RGB",
        "-sProcessColorModel=DeviceRGB",
        "-sPDFACompatibilityPolicy=1",
        f"-sOutputICCProfile={icc}",
        f"-sOutputFile={output_file}",
        pdfa_def,
        input_file
    ], check=True)




import pikepdf
from pikepdf import AttachedFileSpec, Name


def attach_xml_to_pdf(input_pdf_path, xml_content, output_pdf_path):

    # Ensure XML is bytes
    if isinstance(xml_content, str):
        xml_content = xml_content.encode("utf-8")

        with pikepdf.open(input_pdf_path) as pdf:

            fs = AttachedFileSpec(
                pdf,
                xml_content,
                filename="invoice.xml",
                mime_type="application/xml",
                relationship=Name("/Data")
            )

            pdf.attachments["invoice.xml"] = fs

            # Required for PDF/A embedded files
            pdf.Root[Name("/AF")] = [fs.obj]

            pdf.save(output_pdf_path)


@frappe.whitelist()
def generate_zatca_pdf(doctype, name):

    temp_id = str(uuid.uuid4())

    input_pdf = f"/tmp/{temp_id}.pdf"
    pdfa_pdf = f"/tmp/{temp_id}_pdfa.pdf"
    final_pdf = f"/tmp/{temp_id}_final.pdf"

    # 1️⃣ Generate normal PDF
    pdf_content = frappe.get_print(doctype, name, as_pdf=True)

    with open(input_pdf, "wb") as f:
        f.write(pdf_content)

    # 2️⃣ Convert to PDF/A-3
    convert_to_pdfa(input_pdf, pdfa_pdf)

    # 3️⃣ Get already generated XML (important: same one sent to ZATCA)
    xml_content = get_signed_xml_content(name)

    # 4️⃣ Attach XML
    attach_xml_to_pdf(pdfa_pdf, xml_content, final_pdf)

    # 5️⃣ Return to browser
    with open(final_pdf, "rb") as f:
        filedata = f.read()

    frappe.response.filename = f"{name}.pdf"
    frappe.response.filecontent = filedata
    frappe.response.type = "download"

def get_signed_xml_content(invoice_name):

    file_doc = frappe.get_all(
        "File",
        filters={
            "attached_to_doctype": "Sales Invoice",
            "attached_to_name": invoice_name,
            "file_url": ["like", "%.xml"]
        },
        fields=["name", "file_url"],
        order_by="creation desc",
        limit=1
    )

    if not file_doc:
        frappe.throw("Signed XML not found for this invoice.")

    file_obj = frappe.get_doc("File", file_doc[0].name)

    # Try to read from disk safely
    try:
        return file_obj.get_content()
    except Exception:
        frappe.throw(
            "XML file reference exists in database but physical file is missing locally. "
            "Please copy private/files from production."
        )