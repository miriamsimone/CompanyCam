import anthropic
from typing import Dict, Any
from datetime import datetime
import uuid
import os
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, PageBreak, Table, TableStyle
from reportlab.lib import colors
from PIL import Image, ImageDraw, ImageFont


class ReportGenerator:
    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)

    def _format_detections_for_prompt(self, analysis_data: Dict[str, Any]) -> str:
        """Format detection data for the prompt."""
        detections_text = ""
        for i, detection in enumerate(analysis_data.get("detections", []), 1):
            detections_text += f"\n{i}. **{detection['damage_type'].replace('_', ' ').title()}** ({detection['severity'].title()} Severity)\n"
            detections_text += f"   - Location: Grid {detection['grid_location']['row']},{detection['grid_location']['col']}\n"
            detections_text += f"   - Confidence: {int(detection['confidence'] * 100)}%\n"
            detections_text += f"   - Description: {detection['description']}\n"

        return detections_text if detections_text else "No damage detected."

    def _format_materials_for_prompt(self, analysis_data: Dict[str, Any]) -> str:
        """Format material data for the prompt."""
        materials_text = ""
        for material in analysis_data.get("materials", []):
            materials_text += f"\n- **{material['material_type'].replace('_', ' ').title()}:** {material['quantity']} {material['unit']}\n"
            materials_text += f"  Location: Grid {material['grid_location']['row']},{material['grid_location']['col']}\n"

        return materials_text if materials_text else "No materials identified."

    def generate_insurance_report(self, analysis_data: Dict[str, Any]) -> str:
        """Generate an insurance claim report."""
        prompt = f"""Generate a professional insurance claim report based on this roof damage analysis:

**Damage Findings:**
{self._format_detections_for_prompt(analysis_data)}

**Materials Identified:**
{self._format_materials_for_prompt(analysis_data)}

**Overall Summary:** {analysis_data.get('summary', 'N/A')}

Create a comprehensive insurance claim report in markdown format that includes:
1. Executive Summary
2. Detailed damage findings with severity assessments
3. Material assessment
4. Recommendations for repair
5. Next steps for the insurance claim process

Make it professional, detailed, and suitable for submission to an insurance company. Include appropriate disclaimers about professional inspection."""

        message = self.client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}]
        )

        return message.content[0].text

    def generate_delivery_report(self, analysis_data: Dict[str, Any]) -> str:
        """Generate a material delivery verification report."""
        prompt = f"""Generate a material delivery verification report based on this construction site analysis:

**Materials Identified:**
{self._format_materials_for_prompt(analysis_data)}

**Site Conditions:**
{self._format_detections_for_prompt(analysis_data)}

Create a delivery documentation report in markdown format that includes:
1. Materials identified and quantities
2. Delivery checklist
3. Site condition notes that may affect material delivery/storage
4. Recommendations for material handling

Make it practical and useful for delivery drivers and site managers."""

        message = self.client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}]
        )

        return message.content[0].text

    def generate_estimate_report(self, analysis_data: Dict[str, Any]) -> str:
        """Generate a repair estimate report."""
        prompt = f"""Generate a repair estimate report based on this roof damage analysis:

**Damage Areas:**
{self._format_detections_for_prompt(analysis_data)}

**Materials Needed:**
{self._format_materials_for_prompt(analysis_data)}

**Overall Assessment:** {analysis_data.get('summary', 'N/A')}

Create a detailed repair estimate report in markdown format that includes:
1. Scope of work for each damaged area
2. Estimated labor hours per area
3. Material requirements (with waste factor)
4. Timeline considerations
5. Priority level assessment
6. Additional recommendations

Make it detailed enough for contractors to provide accurate pricing. Include appropriate disclaimers about final pricing requiring on-site inspection."""

        message = self.client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}]
        )

        return message.content[0].text

    def _add_grid_overlay_to_image(self, photo_path: str, analysis_data: Dict[str, Any]) -> str:
        """
        Create a copy of the image with grid overlay showing detections and materials.
        Returns path to the annotated image.
        """
        # Open the image
        img = Image.open(photo_path)
        draw = ImageDraw.Draw(img, 'RGBA')
        width, height = img.size

        # Grid is 2x2
        cell_width = width / 2
        cell_height = height / 2

        # Draw grid lines
        line_color = (255, 255, 255, 180)  # Semi-transparent white
        line_width = 3

        # Vertical line
        draw.line([(cell_width, 0), (cell_width, height)], fill=line_color, width=line_width)
        # Horizontal line
        draw.line([(0, cell_height), (width, cell_height)], fill=line_color, width=line_width)

        # Track which cells have damage/materials
        damage_cells = set()
        material_cells = set()

        for detection in analysis_data.get('detections', []):
            row = detection['grid_location']['row']
            col = detection['grid_location']['col']
            damage_cells.add((row, col))

        for material in analysis_data.get('materials', []):
            # Handle multi-cell materials
            if material.get('grid_locations'):
                for loc in material['grid_locations']:
                    material_cells.add((loc['row'], loc['col']))
            else:
                row = material['grid_location']['row']
                col = material['grid_location']['col']
                material_cells.add((row, col))

        # Draw overlays for each cell
        for row in range(1, 3):
            for col in range(1, 3):
                x1 = (col - 1) * cell_width
                y1 = (row - 1) * cell_height
                x2 = col * cell_width
                y2 = row * cell_height

                has_damage = (row, col) in damage_cells
                has_material = (row, col) in material_cells

                # Draw colored border instead of fill for better visibility
                if has_damage:
                    border_color = (255, 0, 0, 255)  # Solid red border
                    # Draw thick border
                    draw.rectangle([x1, y1, x2, y2], outline=border_color, width=8)

                if has_material:
                    border_color = (0, 100, 255, 255)  # Solid blue border
                    # Draw thick border
                    draw.rectangle([x1, y1, x2, y2], outline=border_color, width=8)

                # Draw cell label
                label = f"{row},{col}"
                # Use a larger font size for visibility
                try:
                    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 24)
                except:
                    font = ImageFont.load_default()

                # Calculate text size and position
                bbox = draw.textbbox((0, 0), label, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]

                text_x = x1 + 10
                text_y = y1 + 10

                # Draw background for text
                padding = 4
                draw.rectangle(
                    [text_x - padding, text_y - padding,
                     text_x + text_width + padding, text_y + text_height + padding],
                    fill=(0, 0, 0, 150)
                )

                # Draw text
                draw.text((text_x, text_y), label, fill=(255, 255, 255, 255), font=font)

        # Save annotated image
        # Split the path to insert '_annotated' before the file extension
        path_parts = photo_path.rsplit('.', 1)
        if len(path_parts) == 2:
            annotated_path = f"{path_parts[0]}_annotated.{path_parts[1]}"
        else:
            annotated_path = f"{photo_path}_annotated.jpg"
        img.save(annotated_path)
        return annotated_path

    def generate_insurance_pdf(self, analysis_data: Dict[str, Any], photo_id: str, photo_path: str) -> bytes:
        """
        Generate a PDF insurance report with the analyzed photo included.
        Returns PDF bytes.
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=72, leftMargin=72,
                              topMargin=72, bottomMargin=18)

        # Container for PDF elements
        story = []
        styles = getSampleStyleSheet()

        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1f2937'),
            spaceAfter=30,
            alignment=TA_CENTER
        )

        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#374151'),
            spaceAfter=12,
            spaceBefore=12
        )

        # Title
        story.append(Paragraph("INSURANCE CLAIM REPORT", title_style))
        story.append(Paragraph(f"Photo ID: {photo_id}", styles['Normal']))
        story.append(Paragraph(f"Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", styles['Normal']))
        story.append(Spacer(1, 0.3*inch))

        # Add photo with grid overlay if available
        annotated_path = None
        if os.path.exists(photo_path):
            # Create annotated version with grid overlay
            annotated_path = self._add_grid_overlay_to_image(photo_path, analysis_data)

            img = Image.open(annotated_path)
            img_width, img_height = img.size
            aspect = img_height / float(img_width)

            # Resize to fit page width
            max_width = 6.5 * inch
            display_width = min(max_width, img_width)
            display_height = display_width * aspect

            if display_height > 4.5 * inch:
                display_height = 4.5 * inch
                display_width = display_height / aspect

            rl_img = RLImage(annotated_path, width=display_width, height=display_height)
            story.append(rl_img)
            story.append(Spacer(1, 0.3*inch))

        # Summary
        story.append(Paragraph("Executive Summary", heading_style))
        story.append(Paragraph(analysis_data.get('summary', 'No summary available.'), styles['Normal']))
        story.append(Spacer(1, 0.2*inch))

        # Damage Findings
        detections = analysis_data.get('detections', [])
        if detections:
            story.append(Paragraph("Damage Findings", heading_style))

            # Create table data
            table_data = [['#', 'Damage Type', 'Severity', 'Description']]

            for i, detection in enumerate(detections, 1):
                damage_type = detection['damage_type'].replace('_', ' ').title()
                severity = detection['severity'].title()
                # Wrap description in Paragraph for multi-line support
                description = Paragraph(detection['description'], styles['Normal'])

                table_data.append([str(i), damage_type, severity, description])

            # Create table with adjusted column widths
            table = Table(table_data, colWidths=[0.3*inch, 1.5*inch, 1.0*inch, 4.0*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3b82f6')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('TOPPADDING', (0, 1), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ]))

            story.append(table)
            story.append(Spacer(1, 0.2*inch))

        # Materials (if any)
        materials = analysis_data.get('materials', [])
        if materials:
            story.append(Paragraph("Materials Identified", heading_style))
            for material in materials:
                mat_text = f"<b>{material['material_type'].replace('_', ' ').title()}:</b> {material['quantity']} {material['unit']}"
                if material.get('estimated_volume_cubic_yards'):
                    mat_text += f" (Est. Volume: ~{material['estimated_volume_cubic_yards']} cubic yards)"
                story.append(Paragraph(mat_text, styles['Normal']))
            story.append(Spacer(1, 0.2*inch))

        # Repair Estimate Section
        if detections:
            story.append(PageBreak())
            story.append(Paragraph("Repair Estimate & Scope of Work", heading_style))

            # Generate estimate using Claude
            estimate_prompt = f"""Based on this roof damage assessment, provide a detailed repair estimate:

**Damage Areas:**
{self._format_detections_for_prompt(analysis_data)}

Generate a professional repair estimate that includes:
1. Detailed scope of work for each damaged area
2. Estimated labor hours (use industry standard rates)
3. Material requirements (include 10% waste factor)
4. Approximate cost ranges (low-high estimates)
5. Timeline estimate
6. Priority levels (urgent, high, medium, low)

Format as clear, professional text suitable for an insurance claim."""

            try:
                message = self.client.messages.create(
                    model="claude-3-haiku-20240307",
                    max_tokens=1500,
                    messages=[{"role": "user", "content": estimate_prompt}]
                )
                estimate_content = message.content[0].text

                # Add estimate content
                for line in estimate_content.split('\n'):
                    if line.strip():
                        if line.startswith('#'):
                            # It's a heading
                            story.append(Paragraph(line.replace('#', '').strip(), heading_style))
                        else:
                            story.append(Paragraph(line, styles['Normal']))
                story.append(Spacer(1, 0.2*inch))
            except Exception as e:
                print(f"Error generating repair estimate: {e}")
                story.append(Paragraph("Detailed estimate requires on-site inspection by qualified contractor.", styles['Normal']))
                story.append(Spacer(1, 0.2*inch))

        # Recommendations
        story.append(Paragraph("Recommendations", heading_style))
        if detections:
            story.append(Paragraph("Based on the damage assessment, we recommend:", styles['Normal']))
            story.append(Paragraph("• Contact licensed roofing contractor for detailed on-site inspection", styles['Normal']))
            story.append(Paragraph("• Document all damage with additional photos if needed", styles['Normal']))
            story.append(Paragraph("• Implement temporary repairs to prevent further water damage", styles['Normal']))
            story.append(Paragraph("• Submit claim to insurance carrier with this report", styles['Normal']))
            story.append(Paragraph("• Obtain multiple bids from qualified contractors", styles['Normal']))
        else:
            story.append(Paragraph("No significant damage detected. Routine maintenance recommended.", styles['Normal']))

        story.append(Spacer(1, 0.3*inch))

        # Disclaimer
        disclaimer_style = ParagraphStyle(
            'Disclaimer',
            parent=styles['Normal'],
            fontSize=8,
            textColor=colors.HexColor('#6b7280'),
            leftIndent=20,
            rightIndent=20
        )
        story.append(Paragraph("<b>Disclaimer:</b> This report is generated using AI-powered image analysis "
                             "and should be verified by a licensed professional. This assessment is not a "
                             "substitute for a professional inspection and should not be used as the sole "
                             "basis for insurance claims or repair decisions.", disclaimer_style))

        # Build PDF
        doc.build(story)

        pdf_bytes = buffer.getvalue()
        buffer.close()

        # Clean up annotated image file
        if annotated_path and os.path.exists(annotated_path):
            try:
                os.remove(annotated_path)
            except:
                pass  # Ignore cleanup errors

        return pdf_bytes

    def generate_delivery_discrepancy_pdf(self, analysis_data: Dict[str, Any], photo_id: str, photo_path: str, expected_materials: Dict[str, Any]) -> bytes:
        """
        Generate a PDF delivery discrepancy report comparing expected vs actual materials.
        Returns PDF bytes.
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=72, leftMargin=72,
                              topMargin=72, bottomMargin=18)

        # Container for PDF elements
        story = []
        styles = getSampleStyleSheet()

        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1f2937'),
            spaceAfter=30,
            alignment=TA_CENTER
        )

        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#374151'),
            spaceAfter=12,
            spaceBefore=12
        )

        # Title
        story.append(Paragraph("MATERIAL DELIVERY DISCREPANCY NOTICE", title_style))
        story.append(Paragraph(f"Date: {datetime.now().strftime('%B %d, %Y')}", styles['Normal']))
        story.append(Paragraph(f"Reference: {photo_id}", styles['Normal']))
        story.append(Spacer(1, 0.3*inch))

        # Introduction
        intro_text = ("This notice documents discrepancies between the materials ordered and the materials "
                     "received on the delivery date specified above. Please review the details below and "
                     "contact us immediately to resolve this issue as it is impacting our construction schedule.")
        story.append(Paragraph(intro_text, styles['Normal']))
        story.append(Spacer(1, 0.2*inch))

        # Add photo with grid overlay if available
        annotated_path = None
        if os.path.exists(photo_path):
            # Create annotated version with grid overlay
            annotated_path = self._add_grid_overlay_to_image(photo_path, analysis_data)

            img = Image.open(annotated_path)
            img_width, img_height = img.size
            aspect = img_height / float(img_width)

            # Resize to fit page width
            max_width = 6.5 * inch
            display_width = min(max_width, img_width)
            display_height = display_width * aspect

            if display_height > 4.5 * inch:
                display_height = 4.5 * inch
                display_width = display_height / aspect

            rl_img = RLImage(annotated_path, width=display_width, height=display_height)
            story.append(rl_img)
            story.append(Spacer(1, 0.3*inch))

        # Materials comparison table
        materials = analysis_data.get('materials', [])
        if materials or expected_materials:
            story.append(Paragraph("Delivery Details", heading_style))

            # Create table data
            table_data = [['Material Type', 'Expected Qty', 'Actual Qty', 'Discrepancy', 'Status']]

            # Create a map of actual materials by type
            actual_map = {}
            for material in materials:
                mat_type = material['material_type']

                # For gravel, use cubic yards if available
                if 'gravel' in mat_type.lower() and material.get('estimated_volume_cubic_yards'):
                    quantity = material['estimated_volume_cubic_yards']
                    unit = 'cubic yards'
                else:
                    quantity = material['quantity']
                    unit = material['unit']

                if mat_type in actual_map:
                    actual_map[mat_type]['quantity'] += quantity
                else:
                    actual_map[mat_type] = {
                        'quantity': quantity,
                        'unit': unit
                    }

            # Combine expected and actual materials
            all_material_types = set(expected_materials.keys()) | set(actual_map.keys())

            for mat_type in sorted(all_material_types):
                expected = expected_materials.get(mat_type, {})
                actual = actual_map.get(mat_type, {})

                expected_qty = expected.get('quantity', 0)
                actual_qty = actual.get('quantity', 0)
                unit = expected.get('unit', actual.get('unit', 'units'))

                discrepancy = actual_qty - expected_qty

                # Determine status
                if abs(discrepancy) < 0.01:  # Allow small floating point differences
                    status = Paragraph('<font color="green">✓ Match</font>', styles['Normal'])
                elif discrepancy > 0:
                    status = Paragraph('<font color="blue">Overage</font>', styles['Normal'])
                else:
                    status = Paragraph('<font color="red">Shortage</font>', styles['Normal'])

                mat_type_display = mat_type.replace('_', ' ').title()

                # Format quantities based on type (float for cubic yards, int for others)
                if 'cubic yard' in unit.lower():
                    expected_str = f"{expected_qty:.1f} {unit}"
                    actual_str = f"{actual_qty:.1f} {unit}"
                    discrepancy_str = f"{discrepancy:+.1f} {unit}"
                else:
                    expected_str = f"{int(expected_qty)} {unit}"
                    actual_str = f"{int(actual_qty)} {unit}"
                    discrepancy_str = f"{int(discrepancy):+d} {unit}"

                table_data.append([
                    mat_type_display,
                    expected_str,
                    actual_str,
                    discrepancy_str,
                    status
                ])

            # Create table
            table = Table(table_data, colWidths=[2.0*inch, 1.3*inch, 1.3*inch, 1.3*inch, 1.0*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3b82f6')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('TOPPADDING', (0, 1), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ]))

            story.append(table)
            story.append(Spacer(1, 0.3*inch))

        # Summary of discrepancies
        has_discrepancy = False
        shortage_items = []
        overage_items = []

        for mat_type in sorted(all_material_types):
            expected = expected_materials.get(mat_type, {})
            actual = actual_map.get(mat_type, {})
            expected_qty = expected.get('quantity', 0)
            actual_qty = actual.get('quantity', 0)
            unit = expected.get('unit', actual.get('unit', 'units'))
            discrepancy = actual_qty - expected_qty

            if abs(discrepancy) >= 0.01:
                has_discrepancy = True
                mat_display = mat_type.replace('_', ' ').title()
                if 'cubic yard' in unit.lower():
                    disc_str = f"{mat_display}: {abs(discrepancy):.1f} {unit}"
                else:
                    disc_str = f"{mat_display}: {int(abs(discrepancy))} {unit}"

                if discrepancy < 0:
                    shortage_items.append(disc_str)
                else:
                    overage_items.append(disc_str)

        # Discrepancy summary section
        if has_discrepancy:
            story.append(Paragraph("Discrepancy Summary", heading_style))

            if shortage_items:
                story.append(Paragraph("<b>Shortages (Items Not Delivered):</b>", styles['Normal']))
                for item in shortage_items:
                    story.append(Paragraph(f"• {item}", styles['Normal']))
                story.append(Spacer(1, 0.1*inch))

            if overage_items:
                story.append(Paragraph("<b>Overages (Extra Items Delivered):</b>", styles['Normal']))
                for item in overage_items:
                    story.append(Paragraph(f"• {item}", styles['Normal']))
                story.append(Spacer(1, 0.1*inch))

            story.append(Spacer(1, 0.2*inch))
        else:
            story.append(Paragraph("Discrepancy Summary", heading_style))
            story.append(Paragraph("All materials were delivered as ordered. No discrepancies found.", styles['Normal']))
            story.append(Spacer(1, 0.2*inch))

        # Required Response section
        story.append(Paragraph("Required Response", heading_style))
        if has_discrepancy:
            story.append(Paragraph("<b>URGENT:</b> Please contact us immediately to resolve these discrepancies. "
                                 "Our construction schedule is impacted and we need immediate resolution. "
                                 "Your response should include:", styles['Normal']))
            story.append(Spacer(1, 0.1*inch))
            story.append(Paragraph("• Acknowledgment of the discrepancies listed above", styles['Normal']))
            story.append(Paragraph("• Proposed resolution (credit, replacement delivery, or other)", styles['Normal']))
            story.append(Paragraph("• Timeline for resolution implementation", styles['Normal']))
            story.append(Paragraph("• Any supporting documentation (delivery tickets, weight slips, etc.)", styles['Normal']))
        else:
            story.append(Paragraph("No response required. This notice serves as confirmation that the delivery was "
                                 "complete and accurate.", styles['Normal']))

        story.append(Spacer(1, 0.3*inch))

        # Disclaimer
        disclaimer_style = ParagraphStyle(
            'Disclaimer',
            parent=styles['Normal'],
            fontSize=8,
            textColor=colors.HexColor('#6b7280'),
            leftIndent=20,
            rightIndent=20
        )
        # Contact information section
        story.append(Paragraph("Contact Information", heading_style))
        story.append(Paragraph("For questions or to provide your response to this notice, please contact:", styles['Normal']))
        story.append(Paragraph("<b>ABC Construction Services</b>", styles['Normal']))
        story.append(Paragraph("Materials Management Department", styles['Normal']))
        story.append(Paragraph("Phone: (555) 789-4500", styles['Normal']))
        story.append(Paragraph("Email: materials@abcconstruction.com", styles['Normal']))
        story.append(Spacer(1, 0.3*inch))

        # Note about AI analysis
        story.append(Paragraph("<b>Note:</b> Material quantities in this report are based on AI-powered image analysis "
                             "and photographic documentation. The attached photo provides visual verification of the "
                             "delivery. If you dispute these findings, please provide supporting documentation with your response.",
                             disclaimer_style))

        # Build PDF
        doc.build(story)

        pdf_bytes = buffer.getvalue()
        buffer.close()

        # Clean up annotated image file
        if annotated_path and os.path.exists(annotated_path):
            try:
                os.remove(annotated_path)
            except:
                pass  # Ignore cleanup errors

        return pdf_bytes

    def generate_report(self, analysis_data: Dict[str, Any], report_type: str, photo_id: str) -> Dict[str, Any]:
        """
        Generate a report based on analysis data and report type.

        Args:
            analysis_data: The photo analysis results
            report_type: Type of report (insurance, delivery, estimate)
            photo_id: ID of the analyzed photo

        Returns:
            Generated report with metadata
        """
        report_id = f"rpt-{uuid.uuid4()}"
        generated_at = datetime.utcnow().isoformat() + "Z"

        # Generate appropriate report
        if report_type == "insurance":
            content = self.generate_insurance_report(analysis_data)
        elif report_type == "delivery":
            content = self.generate_delivery_report(analysis_data)
        elif report_type == "estimate":
            content = self.generate_estimate_report(analysis_data)
        else:
            raise ValueError(f"Unknown report type: {report_type}")

        return {
            "report_id": report_id,
            "photo_id": photo_id,
            "report_type": report_type,
            "generated_at": generated_at,
            "format": "markdown",
            "content": content
        }
