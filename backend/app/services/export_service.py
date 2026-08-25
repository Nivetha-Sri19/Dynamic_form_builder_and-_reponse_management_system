import io
from typing import List

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm

from app.models.form import Form
from app.models.form_response import FormResponse


VIOLET = "6D28D9"
VIOLET_LIGHT = "EDE9FE"


# =========================================================
# Build common response table
# =========================================================

def build_response_table(
    form: Form,
    responses: List[FormResponse],
):
    """
    Build headers and rows used by both
    Excel and PDF exports.
    """

    # Get latest form version
    version = (
        max(
            form.versions,
            key=lambda v: v.version_number,
        )
        if form.versions
        else None
    )

    # Get fields
    fields = (
        sorted(
            version.fields,
            key=lambda f: f.display_order,
        )
        if version
        else []
    )

    # Headers
    headers = [
        "Response ID",
        "Submitted At",
        "Submitted By",
    ]

    headers.extend(
        field.label
        for field in fields
    )

    rows = []

    # -----------------------------------------------------
    # Build response rows
    # -----------------------------------------------------

    for response in responses:

        # Your database column is field_value,
        # NOT value.
        value_by_field = {
            detail.field_id: detail.field_value
            for detail in response.details
        }

        # Submitted user
        submitted_by = "Anonymous"

        if response.submitted_by_user:
            submitted_by = (
                response.submitted_by_user.name
            )

        # Submitted date
        submitted_at = ""

        if response.submitted_at:
            submitted_at = (
                response.submitted_at.strftime(
                    "%Y-%m-%d %H:%M"
                )
            )

        row = [
            response.id,
            submitted_at,
            submitted_by,
        ]

        # Add field values
        for field in fields:
            row.append(
                value_by_field.get(
                    field.id,
                    "",
                )
            )

        rows.append(row)

    return headers, rows


# =========================================================
# Excel Export
# =========================================================

def export_responses_to_excel(
    form: Form,
    responses: List[FormResponse],
) -> bytes:

    headers, rows = build_response_table(
        form,
        responses,
    )

    # Create workbook
    workbook = Workbook()

    worksheet = workbook.active
    worksheet.title = "Responses"

    # -----------------------------------------------------
    # Header styling
    # -----------------------------------------------------

    header_fill = PatternFill(
        start_color=VIOLET,
        end_color=VIOLET,
        fill_type="solid",
    )

    header_font = Font(
        color="FFFFFF",
        bold=True,
    )

    # -----------------------------------------------------
    # Write headers
    # -----------------------------------------------------

    for column_index, header in enumerate(
        headers,
        start=1,
    ):

        cell = worksheet.cell(
            row=1,
            column=column_index,
            value=header,
        )

        cell.fill = header_fill
        cell.font = header_font

        cell.alignment = Alignment(
            horizontal="center",
            vertical="center",
        )

    # -----------------------------------------------------
    # Write rows
    # -----------------------------------------------------

    for row_index, row in enumerate(
        rows,
        start=2,
    ):

        for column_index, value in enumerate(
            row,
            start=1,
        ):

            worksheet.cell(
                row=row_index,
                column=column_index,
                value=value,
            )

    # -----------------------------------------------------
    # Column widths
    # -----------------------------------------------------

    for column_index, header in enumerate(
        headers,
        start=1,
    ):

        if rows:
            max_length = max(
                [len(str(header))]
                + [
                    len(
                        str(
                            row[column_index - 1]
                        )
                    )
                    for row in rows
                ]
            )
        else:
            max_length = len(str(header))

        width = min(
            max(
                max_length + 4,
                12,
            ),
            45,
        )

        column_letter = worksheet.cell(
            row=1,
            column=column_index,
        ).column_letter

        worksheet.column_dimensions[
            column_letter
        ].width = width

    # Freeze header row
    worksheet.freeze_panes = "A2"

    # -----------------------------------------------------
    # Create Excel bytes
    # -----------------------------------------------------

    buffer = io.BytesIO()

    workbook.save(buffer)

    buffer.seek(0)

    return buffer.read()


# =========================================================
# PDF Export
# =========================================================

def export_responses_to_pdf(
    form: Form,
    responses: List[FormResponse],
) -> bytes:

    headers, rows = build_response_table(
        form,
        responses,
    )

    buffer = io.BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        leftMargin=1.2 * cm,
        rightMargin=1.2 * cm,
        topMargin=1.2 * cm,
        bottomMargin=1.2 * cm,
    )

    styles = getSampleStyleSheet()

    title_style = styles["Title"]

    title_style.textColor = colors.HexColor(
        f"#{VIOLET}"
    )

    # -----------------------------------------------------
    # PDF content
    # -----------------------------------------------------

    elements = [
        Paragraph(
            f"{form.title} — Response Report",
            title_style,
        ),

        Spacer(
            1,
            0.4 * cm,
        ),

        Paragraph(
            f"Total responses: {len(responses)}",
            styles["Normal"],
        ),

        Spacer(
            1,
            0.5 * cm,
        ),
    ]

    # Convert all cells to strings
    table_data = [
        headers
    ] + [
        [
            str(cell)
            if cell is not None
            else ""
            for cell in row
        ]
        for row in rows
    ]

    table = Table(
        table_data,
        repeatRows=1,
    )

    table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor(
                        f"#{VIOLET}"
                    ),
                ),

                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white,
                ),

                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold",
                ),

                (
                    "FONTSIZE",
                    (0, 0),
                    (-1, -1),
                    8,
                ),

                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.HexColor(
                        "#D1D5DB"
                    ),
                ),

                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [
                        colors.white,
                        colors.HexColor(
                            f"#{VIOLET_LIGHT}"
                        ),
                    ],
                ),

                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "MIDDLE",
                ),
            ]
        )
    )

    elements.append(table)

    # -----------------------------------------------------
    # Build PDF
    # -----------------------------------------------------

    document.build(elements)

    buffer.seek(0)

    return buffer.read()