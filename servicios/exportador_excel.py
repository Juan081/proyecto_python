from xml.sax.saxutils import escape
import zipfile


def _letra_columna(indice_1):
    """Convierte índice base 1 (1, 2, ..., 27) en letra de columna Excel (A, B, ..., AA)."""
    letras = ''
    n = indice_1
    while n > 0:
        n, resto = divmod(n - 1, 26)
        letras = chr(65 + resto) + letras
    return letras


def _estilos_xml():
    """Define fuentes, rellenos, bordes y estilos de celda nativos para Excel."""
    return '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <numFmts count="1">
    <numFmt numFmtId="164" formatCode="0.00"/>
  </numFmts>
  <fonts count="5">
    <font><sz val="10"/><color rgb="FF0F172A"/><name val="Segoe UI"/></font>
    <font><b/><sz val="10"/><color rgb="FFFFFFFF"/><name val="Segoe UI"/></font>
    <font><b/><sz val="13"/><color rgb="FF1E3A8A"/><name val="Segoe UI"/></font>
    <font><b/><sz val="10"/><color rgb="FF15803D"/><name val="Segoe UI"/></font>
    <font><b/><sz val="10"/><color rgb="FFB91C1C"/><name val="Segoe UI"/></font>
  </fonts>
  <fills count="6">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF1E3A8A"/><bgColor indexed="64"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFF8FAFC"/><bgColor indexed="64"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFDCFCE7"/><bgColor indexed="64"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFFEE2E2"/><bgColor indexed="64"/></patternFill></fill>
  </fills>
  <borders count="2">
    <border><left/><right/><top/><bottom/><diagonal/></border>
    <border>
      <left style="thin"><color rgb="FFCBD5E1"/></left>
      <right style="thin"><color rgb="FFCBD5E1"/></right>
      <top style="thin"><color rgb="FFCBD5E1"/></top>
      <bottom style="thin"><color rgb="FFCBD5E1"/></bottom>
      <diagonal/>
    </border>
  </borders>
  <cellStyleXfs count="1">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0"/>
  </cellStyleXfs>
  <cellXfs count="8">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyFont="1" applyBorder="1" applyAlignment="1"><alignment vertical="center"/></xf>
    <xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="0" fontId="2" fillId="0" borderId="0" xfId="0" applyFont="1" applyAlignment="1"><alignment vertical="center"/></xf>
    <xf numFmtId="0" fontId="0" fillId="3" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center"/></xf>
    <xf numFmtId="164" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="164" fontId="0" fillId="3" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="0" fontId="3" fillId="4" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="0" fontId="4" fillId="5" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
  </cellXfs>
</styleSheet>'''


def _generar_hoja_xml(titulo, encabezados, filas):
    """Construye el XML de una hoja Excel con autoajuste de columnas y colores condicionales."""
    num_cols = max(1, len(encabezados))
    anchos = [max(12, len(str(h)) + 4) for h in encabezados]
    for fila in filas:
        for idx, val in enumerate(fila[:num_cols]):
            anchos[idx] = min(42, max(anchos[idx], len(str(val if val is not None else '')) + 4))

    cols_xml = ['<cols>']
    for idx, ancho in enumerate(anchos, start=1):
        cols_xml.append(f'<col min="{idx}" max="{idx}" width="{ancho}" customWidth="1"/>')
    cols_xml.append('</cols>')

    filas_xml = ['<sheetData>']
    # Fila 1: Título de la hoja
    t_esc = escape(str(titulo))
    filas_xml.append(
        f'<row r="1" ht="24" customHeight="1">'
        f'<c r="A1" s="2" t="inlineStr"><is><t>{t_esc}</t></is></c>'
        f'</row>'
    )
    # Fila 2: Vacía separadora
    filas_xml.append('<row r="2" ht="8" customHeight="1"/>')

    # Fila 3: Encabezados
    celdas_head = []
    for c_idx, h in enumerate(encabezados, start=1):
        ref = f'{_letra_columna(c_idx)}3'
        celdas_head.append(f'<c r="{ref}" s="1" t="inlineStr"><is><t>{escape(str(h))}</t></is></c>')
    filas_xml.append(f'<row r="3" ht="22" customHeight="1">{"".join(celdas_head)}</row>')

    # Filas de datos (desde fila 4)
    positivos = {'Aprobado', 'Asistió', 'A'}
    negativos = {'Desaprobado', 'En riesgo académico', 'Falta', 'F'}
    for r_offset, fila in enumerate(filas):
        num_fila = 4 + r_offset
        es_impar = r_offset % 2 == 1
        celdas = []
        for c_idx in range(1, num_cols + 1):
            val = fila[c_idx - 1] if c_idx - 1 < len(fila) else ''
            ref = f'{_letra_columna(c_idx)}{num_fila}'
            if isinstance(val, (int, float)) and not isinstance(val, bool):
                estilo = 5 if es_impar else 4
                if isinstance(val, int):
                    estilo = 3 if es_impar else 0
                celdas.append(f'<c r="{ref}" s="{estilo}"><v>{val}</v></c>')
            else:
                txt = str(val if val is not None else '')
                if txt in positivos:
                    estilo = 6
                elif txt in negativos:
                    estilo = 7
                else:
                    estilo = 3 if es_impar else 0
                celdas.append(
                    f'<c r="{ref}" s="{estilo}" t="inlineStr"><is><t xml:space="preserve">{escape(txt)}</t></is></c>'
                )
        filas_xml.append(f'<row r="{num_fila}" ht="19" customHeight="1">{"".join(celdas)}</row>')

    filas_xml.append('</sheetData>')
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        + ''.join(cols_xml)
        + ''.join(filas_xml)
        + '</worksheet>'
    )


def guardar_libro_excel(ruta_archivo, hojas):
    """
    Genera un archivo .xlsx compatible con Microsoft Excel sin dependencias externas.
    `hojas`: lista de diccionarios {'nombre': str, 'titulo': str, 'encabezados': list, 'filas': list[list]}
    """
    content_types = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '<Default Extension="xml" ContentType="application/xml"/>',
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>',
    ]
    wb_sheets = []
    wb_rels = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
    ]

    for i, h in enumerate(hojas, start=1):
        nombre_limpio = ''.join(ch for ch in h['nombre'] if ch not in ':\\/?*[]')[:31] or f'Hoja{i}'
        content_types.append(
            f'<Override PartName="/xl/worksheets/sheet{i}.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        )
        wb_sheets.append(f'<sheet name="{escape(nombre_limpio)}" sheetId="{i}" r:id="rId{i}"/>')
        wb_rels.append(
            f'<Relationship Id="rId{i}" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
            f'Target="worksheets/sheet{i}.xml"/>'
        )

    wb_rels.append(
        f'<Relationship Id="rId{len(hojas) + 1}" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" '
        'Target="styles.xml"/>'
    )
    wb_rels.append('</Relationships>')
    content_types.append('</Types>')

    rels_raiz = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="xl/workbook.xml"/>'
        '</Relationships>'
    )

    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f'<sheets>{"".join(wb_sheets)}</sheets>'
        '</workbook>'
    )

    with zipfile.ZipFile(ruta_archivo, 'w', zipfile.ZIP_DEFLATED) as zf:
        zf.writestr('[Content_Types].xml', ''.join(content_types))
        zf.writestr('_rels/.rels', rels_raiz)
        zf.writestr('xl/workbook.xml', workbook_xml)
        zf.writestr('xl/_rels/workbook.xml.rels', ''.join(wb_rels))
        zf.writestr('xl/styles.xml', _estilos_xml())
        for i, h in enumerate(hojas, start=1):
            zf.writestr(
                f'xl/worksheets/sheet{i}.xml',
                _generar_hoja_xml(h['titulo'], h['encabezados'], h['filas']),
            )
    return ruta_archivo
