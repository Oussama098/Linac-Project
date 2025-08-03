 # modules/pdf_generator.py


import os

import datetime

from reportlab.lib.pagesizes import letter

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak

from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from reportlab.lib.enums import TA_LEFT, TA_CENTER

from reportlab.lib.units import inch

from reportlab.lib.colors import black, lightgrey


def generate_report_pdf(installation_id, connection, filename="report.pdf"):

    cursor = connection.cursor()

    installation_info = cursor.execute("SELECT project_title, date_started, status FROM installations WHERE id = ?", (installation_id,)).fetchone()

    if not installation_info:

        print("Error: Installation not found for PDF generation.")

        return None


    # Define a reports directory (create if it doesn't exist)

    reports_dir = "reports"

    if not os.path.exists(reports_dir):

        os.makedirs(reports_dir)

    output_filepath = os.path.join(reports_dir, filename)


    doc = SimpleDocTemplate(output_filepath, pagesize=letter)

    elements = []

    styles = getSampleStyleSheet()


    # --- Custom Styles (Avoiding conflicts with existing names) ---

    # We will use existing 'Normal' for general body text and define custom ones

    # for specific needs like titles, headings, and captions.


    styles.add(ParagraphStyle(name='ReportTitle',

                               fontSize=28,

                               leading=32,

                               alignment=TA_CENTER,

                               spaceAfter=24,

                               fontName='Helvetica-Bold'))


    styles.add(ParagraphStyle(name='SectionHeading',

                               fontSize=18,

                               leading=22,

                               alignment=TA_LEFT,

                               spaceBefore=18,

                               spaceAfter=10,

                               fontName='Helvetica-Bold',

                               textColor=black))


    styles.add(ParagraphStyle(name='StepHeading',

                               fontSize=14,

                               leading=18,

                               alignment=TA_LEFT,

                               spaceBefore=12,

                               spaceAfter=6,

                               fontName='Helvetica-BoldOblique'))


    styles.add(ParagraphStyle(name='CaptionText',

                               fontSize=9,

                               leading=10,

                               alignment=TA_CENTER,

                               spaceBefore=4,

                               spaceAfter=12,

                               fontName='Helvetica-Oblique',

                               textColor=lightgrey))


    # --- Report Header ---

    elements.append(Paragraph("LINAC Installation Report", styles['ReportTitle']))

    # Use styles['Normal'] or a newly defined 'DateText' style if you want specific styling

    # elements.append(Paragraph(f"Generated on: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))

    elements.append(Spacer(1, 0.4 * inch))


    # --- Project Information ---

    elements.append(Paragraph("Project Details", styles['SectionHeading']))

    elements.append(Paragraph(f"<b>Project Title:</b> {installation_info[0]}", styles['Normal']))

    elements.append(Paragraph(f"<b>Date Started:</b> {installation_info[1]}", styles['Normal']))

    elements.append(Paragraph(f"<b>Current Status:</b> {installation_info[2]}", styles['Normal']))

    elements.append(Spacer(1, 0.3 * inch))


    # --- Installation Steps ---

    elements.append(Paragraph("Installation Steps & Progress", styles['SectionHeading']))

    steps_data = cursor.execute("SELECT step_description, is_completed, technician_comments, timestamp FROM steps WHERE installation_id = ?",

                                 (installation_id,)).fetchall()


    for i, (desc, completed, comments, ts) in enumerate(steps_data):

        elements.append(Paragraph(f"Step {i+1}: {desc}", styles['StepHeading']))

        elements.append(Paragraph(f"<b>Completed:</b> {'Yes' if completed else 'No'}", styles['Normal']))

        elements.append(Paragraph(f"<b>Comments:</b> {comments if comments else 'N/A'}", styles['Normal']))

        elements.append(Paragraph(f"<b>Last Updated:</b> {ts}", styles['Normal']))

        elements.append(Spacer(1, 0.1 * inch))


        # Add photos

        step_id_for_photos_cursor = cursor.execute("SELECT id FROM steps WHERE installation_id = ? AND step_description = ?",

                                                   (installation_id, desc))

        step_id_for_photos_result = step_id_for_photos_cursor.fetchone()


        if step_id_for_photos_result:

            step_id_for_photos = step_id_for_photos_result[0]

            photos_for_step = cursor.execute("SELECT photo_path FROM photos WHERE step_id = ?", (step_id_for_photos,)).fetchall()

            if photos_for_step:

                elements.append(Paragraph("<b>Photos:</b>", styles['Normal']))

                for photo_path, in photos_for_step:

                    if os.path.exists(photo_path):

                        try:

                            img = Image(photo_path)


                            # --- Image Scaling Logic ---

                            max_img_width = 10.0 * inch

                            max_img_height = 4.0 * inch


                            original_width = img.drawWidth

                            original_height = img.drawHeight


                            if original_width > max_img_width or original_height > max_img_height:

                                width_ratio = max_img_width / original_width

                                height_ratio = max_img_height / original_height

                                scale_factor = min(width_ratio, height_ratio)


                                img.drawWidth = original_width * scale_factor

                                img.drawHeight = original_height * scale_factor

                            img.hAlign = 'CENTER' # Center the image


                            elements.append(img)

                            # Using a more robust way to number figures, though it will just be sequential per report.

                            elements.append(Paragraph(f"Figure {len([e for e in elements if isinstance(e, Image)])}: {os.path.basename(photo_path)}", styles['CaptionText']))

                            elements.append(Spacer(1, 0.1 * inch))


                        except Exception as e:

                            elements.append(Paragraph(f"<i>Could not load image: {os.path.basename(photo_path)} ({e})</i>", styles['Normal']))

                            print(f"Error loading image {photo_path} for PDF: {e}")

                    else:

                        elements.append(Paragraph(f"<i>Photo file not found on server: {os.path.basename(photo_path)}</i>", styles['Normal']))

            else:

                elements.append(Paragraph("<i>No photos for this step.</i>", styles['Normal']))


        elements.append(Spacer(1, 0.3 * inch))

        if i < len(steps_data) - 1:

            elements.append(PageBreak())


    try:

        doc.build(elements)

        print(f"PDF report successfully generated at: {output_filepath}")

        return output_filepath

    except Exception as e:

        print(f"Error generating PDF: {e}")

        return None 