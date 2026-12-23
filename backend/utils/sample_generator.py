"""Helper to create realistic, high-quality Telugu test documents in data/samples/ folder."""

import io
from pathlib import Path
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from PIL import Image, ImageDraw, ImageFont
import pymupdf
from backend.config import SAMPLES_DIR

def get_telugu_font(size: int = 36) -> ImageFont.FreeTypeFont:
    """Finds best available Telugu font on Windows."""
    font_candidates = [
        r"C:\Windows\Fonts\Nirmala.ttc",
        r"C:\Windows\Fonts\NirmalaB.ttc",
        r"C:\Windows\Fonts\gautami.ttf",
    ]
    for path in font_candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                pass
    return ImageFont.load_default()

def create_sample_docx(output_path: Path = SAMPLES_DIR / "telugu_sample.docx") -> Path:
    """Creates a realistic Telugu Agricultural & Technology report Word document."""
    doc = docx.Document()
    
    # Title
    heading = doc.add_heading("ఆంధ్రప్రదేశ్ వ్యవసాయ మరియు సాంకేతిక అభివృద్ధి నివేదిక", level=0)
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    sub = doc.add_paragraph("రైతు సంక్షేమ పథకాలు మరియు ఆధునిక సాగు పద్ధతుల సమగ్ర విశ్లేషణ")
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_heading("1. పథకం యొక్క ముఖ్య ఉద్దేశ్యం", level=1)
    doc.add_paragraph(
        "రాష్ట్రంలో వ్యవసాయ రంగాన్ని ఆధునీకరించేందుకు సరికొత్త సాంకేతిక పరిజ్ఞానాన్ని మరియు "
        "డిజిటల్ సేవలను ప్రవేశపెడుతున్నారు. రైతులకు నాణ్యమైన విత్తనాలు, సమగ్ర ఎరువుల నిర్వహణ "
        "మరియు బిందు సేద్యం విధానాలపై పూర్తి అవగాహన కల్పిస్తున్నారు."
    )
    doc.add_paragraph(
        "డిజిటల్ వ్యవసాయం ద్వారా తాజా వాతావరణ సమాచారం మరియు ఈ-మార్కెటింగ్ సౌకర్యాలను నేరుగా "
        "రైతుల మొబైల్ ఫోన్లలోకి చేరవేస్తున్నారు. దీనివల్ల మధ్యవర్తుల ప్రమేయం లేకుండా ప్రతి రైతుకు "
        "సరైన గిట్టుబాటు ధర లభిస్తుంది."
    )

    doc.add_heading("2. పంటల విస్తీర్ణం మరియు కనీస మద్దతు ధరల వివరాలు", level=1)
    
    table = doc.add_table(rows=1, cols=4)
    table.style = 'Table Grid'
    hdr = table.rows[0].cells
    hdr[0].text = "పంట పేరు"
    hdr[1].text = "సాగు విస్తీర్ణం (ఎకరాలు)"
    hdr[2].text = "దిగుబడి (క్వింటాళ్లు)"
    hdr[3].text = "కనీస మద్దతు ధర (క్వింటాల్ కు)"

    for cell in hdr:
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                run.font.bold = True

    rows_data = [
        ("వరి", "55,000", "28", "రూ. 2,300"),
        ("మిరప", "22,000", "32", "రూ. 17,500"),
        ("పత్తి", "38,000", "19", "రూ. 7,500"),
        ("వేరుశనగ", "18,000", "15", "రూ. 6,800"),
    ]

    for c1, c2, c3, c4 in rows_data:
        row_cells = table.add_row().cells
        row_cells[0].text = c1
        row_cells[1].text = c2
        row_cells[2].text = c3
        row_cells[3].text = c4
        row_cells[0].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
        row_cells[1].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
        row_cells[2].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
        row_cells[3].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT

    doc.add_heading("3. ముగింపు మరియు భవిష్యత్ కార్యాచరణ", level=1)
    doc.add_paragraph(
        "ఈ ఆధునిక విధానాల వల్ల రైతులకు పెట్టుబడి ఖర్చులు తగ్గి, నికర ఆదాయం గణనీయంగా పెరుగుతుంది. "
        "రాబోయే కాలంలో సౌర విద్యుత్ పంపుసెట్లు మరియు డ్రోన్ల ద్వారా పురుగుమందుల పిచికారీ వంటి "
        "సరికొత్త సదుపాయాలను కూడా అందుబాటులోకి తేనున్నారు."
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    return output_path

def create_sample_pdf(output_path: Path = SAMPLES_DIR / "telugu_sample.pdf") -> Path:
    """Creates a clean digital Telugu Official Government Circular PDF."""
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)  # A4 size
    font_path = r"C:\Windows\Fonts\Nirmala.ttc"

    page.insert_font(fontname="te", fontfile=font_path)

    # Outer border
    page.draw_rect(pymupdf.Rect(30, 30, 565, 812), color=(0.2, 0.4, 0.6), width=1.5)

    # Header Box
    page.insert_text((180, 70), "ఆంధ్రప్రదేశ్ ప్రభుత్వం", fontname="te", fontsize=20, color=(0.05, 0.2, 0.5))
    page.insert_text((160, 100), "పాఠశాల విద్యాశాఖ - అమరావతి", fontname="te", fontsize=15, color=(0.1, 0.3, 0.6))
    page.draw_line(pymupdf.Point(40, 115), pymupdf.Point(555, 115), color=(0.1, 0.3, 0.6), width=2)

    # Meta
    page.insert_text((50, 140), "సర్క్యులర్ నంబర్: 2026/SE-89", fontname="te", fontsize=11, color=(0.2, 0.2, 0.2))
    page.insert_text((420, 140), "తేది: 18 మార్చి 2026", fontname="te", fontsize=11, color=(0.2, 0.2, 0.2))
    page.draw_line(pymupdf.Point(50, 155), pymupdf.Point(545, 155), color=(0.8, 0.8, 0.8), width=1)

    # Subject
    page.insert_text((50, 180), "విషయం: ప్రభుత్వ పాఠశాలల్లో డిజిటల్ తరగతుల నిర్వహణ మార్గదర్శకాలు.", fontname="te", fontsize=12, color=(0, 0, 0))

    # Directives
    points = [
        "1. రాష్ట్రంలోని అన్ని ప్రాథమిక, ఉన్నత పాఠశాలల్లో హై-స్పీడ్ ఇంటర్నెట్ సౌకర్యాలు కల్పించాలి.",
        "2. విద్యార్థులకు ఉచితంగా కంప్యూటర్ ఆధారిత బోధన మరియు డిజిటల్ పుస్తకాలు అందించాలి.",
        "3. ఉపాధ్యాయులందరికీ సరికొత్త విద్యా సాంకేతిక సాధనాలపై ప్రత్యేక శిక్షణ ఇవ్వాలి.",
        "4. ప్రతి శనివారం సైన్స్ ప్రయోగాలు మరియు కంప్యూటర్ నైపుణ్యాల ప్రదర్శనలు నిర్వహించాలి.",
        "5. విద్యార్థుల హాజరు మరియు ప్రగతి నివేదికలను ఆన్‌లైన్ పోర్టల్ ద్వారా నమోదు చేయాలి.",
    ]

    y = 220
    for pt in points:
        page.insert_text((50, y), pt, fontname="te", fontsize=11, color=(0.1, 0.1, 0.1))
        y += 35

    page.draw_line(pymupdf.Point(50, y + 10), pymupdf.Point(545, y + 10), color=(0.8, 0.8, 0.8), width=1)
    page.insert_text((50, y + 30), "గమనిక: ఈ నిబంధనలను జిల్లా విద్యాశాఖాధికారులు తప్పనిసరిగా అమలు పరచవలెను.", fontname="te", fontsize=10, color=(0.6, 0.1, 0.1))

    # Signature
    page.insert_text((400, 720), "కమిషనర్, పాఠశాల విద్యాశాఖ", fontname="te", fontsize=11, color=(0.1, 0.1, 0.1))
    page.insert_text((420, 740), "ఆంధ్రప్రదేశ్ ప్రభుత్వం", fontname="te", fontsize=10, color=(0.3, 0.3, 0.3))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    doc.close()
    return output_path

def create_sample_image(output_path: Path = SAMPLES_DIR / "user_news_test.png") -> Path:
    """Creates a clean, highly readable Telugu Weather News clipping image."""
    import subprocess
    import sys

    output_path.parent.mkdir(parents=True, exist_ok=True)

    if sys.platform == "win32":
        ps_script = f'''
Add-Type -AssemblyName PresentationCore, PresentationFramework, WindowsBase

$lines = @(
    "ఆంధ్రప్రదేశ్ వాతావరణ సమాచారం",
    "రాష్ట్రంలో రాబోయే రెండు రోజులు మోస్తరు వర్షాలు కురుస్తాయి",
    "రైతులు పంటల రక్షణకు తగిన జాగ్రత్తలు తీసుకోవాలి",
    "తీర ప్రాంత ప్రజలు అప్రమత్తంగా ఉండాలని అధికారులు సూచించారు"
)

$fontFamily = New-Object System.Windows.Media.FontFamily("Nirmala UI")
$bodyTypeface = New-Object System.Windows.Media.Typeface($fontFamily, [System.Windows.FontStyles]::Normal, [System.Windows.FontWeights]::SemiBold, [System.Windows.FontStretches]::Normal)
$headerTypeface = New-Object System.Windows.Media.Typeface($fontFamily, [System.Windows.FontStyles]::Normal, [System.Windows.FontWeights]::Bold, [System.Windows.FontStretches]::Normal)

$width = 960
$height = 430

$drawingVisual = New-Object System.Windows.Media.DrawingVisual
$drawingContext = $drawingVisual.RenderOpen()
$drawingContext.DrawRectangle([System.Windows.Media.Brushes]::White, $null, (New-Object System.Windows.Rect(0, 0, $width, $height)))
$borderPen = New-Object System.Windows.Media.Pen([System.Windows.Media.Brushes]::SteelBlue, 2.0)
$drawingContext.DrawRectangle($null, $borderPen, (New-Object System.Windows.Rect(1, 1, ($width - 2), ($height - 2))))
$drawingContext.DrawRectangle([System.Windows.Media.Brushes]::DarkSlateBlue, $null, (New-Object System.Windows.Rect(0, 0, $width, 85)))

$hdrFt = New-Object System.Windows.Media.FormattedText(
    $lines[0],
    [System.Globalization.CultureInfo]::GetCultureInfo("te-IN"),
    [System.Windows.FlowDirection]::LeftToRight,
    $headerTypeface,
    30.0,
    [System.Windows.Media.Brushes]::White,
    96.0
)
$drawingContext.DrawText($hdrFt, (New-Object System.Windows.Point(50, 22)))

$y = 125
for ($i = 1; $i -lt $lines.Count; $i++) {{
    $ft = New-Object System.Windows.Media.FormattedText(
        $lines[$i],
        [System.Globalization.CultureInfo]::GetCultureInfo("te-IN"),
        [System.Windows.FlowDirection]::LeftToRight,
        $bodyTypeface,
        25.0,
        [System.Windows.Media.Brushes]::Black,
        96.0
    )
    $drawingContext.DrawText($ft, (New-Object System.Windows.Point(50, $y)))
    
    $yLine = $y + 48
    $pen = New-Object System.Windows.Media.Pen([System.Windows.Media.Brushes]::Gainsboro, 1.0)
    $p1 = New-Object System.Windows.Point(50, $yLine)
    $p2 = New-Object System.Windows.Point(($width - 50), $yLine)
    $drawingContext.DrawLine($pen, $p1, $p2)
    
    $y += 82
}}

$drawingContext.Close()

$renderTarget = New-Object System.Windows.Media.Imaging.RenderTargetBitmap($width, $height, 96, 96, [System.Windows.Media.PixelFormats]::Pbgra32)
$renderTarget.Render($drawingVisual)

$encoder = New-Object System.Windows.Media.Imaging.PngBitmapEncoder
$frame = [System.Windows.Media.Imaging.BitmapFrame]::Create($renderTarget)
$encoder.Frames.Add($frame)

$fs = New-Object System.IO.FileStream(r"{str(output_path)}", [System.IO.FileMode]::Create)
$encoder.Save($fs)
$fs.Close()
'''
        try:
            subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], check=True, capture_output=True)
            return output_path
        except Exception:
            pass

    return output_path

def create_sample_sale_agreement_docx(output_path: Path = SAMPLES_DIR / "telugu_sale_agreement.docx") -> Path:
    """Creates a realistic Telugu Sale Agreement Word Document."""
    doc = docx.Document()
    
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Nirmala UI"
    normal_style.font.size = Pt(11)
    
    heading = doc.add_heading("స్థిరాస్తి విక్రయ ఒప్పంద పత్రం", level=0)
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in heading.runs:
        r.font.name = "Nirmala UI"
        r.font.size = Pt(16)
        r.font.bold = True
        
    sub = doc.add_paragraph("కల్పిత నమూనా — OCR మరియు అనువాద పరీక్షల కోసం మాత్రమే")
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.runs[0].font.italic = True
    sub.runs[0].font.name = "Nirmala UI"
    
    p1 = doc.add_paragraph(
        "2026వ సంవత్సరం సెప్టెంబర్ నెల 30వ తేదీన, ఆంధ్రప్రదేశ్ రాష్ట్రం, నమూనా జిల్లా, నమూనా మండలం, "
        "నమూనాపురం గ్రామంలో ఈ క్రింది ఇరుపక్షాల మధ్య వ్రాసి ఇచ్చుకున్న స్థిరాస్తి విక్రయ ఒప్పంద పత్రం."
    )
    p1.paragraph_format.space_before = Pt(10)
    
    doc.add_heading("మొదటి పక్షము / అమ్మకందారు:", level=2)
    doc.add_paragraph(
        "ఆంధ్రప్రదేశ్ రాష్ట్రం, నమూనా జిల్లా, నమూనా మండలం, నమూనాపురం గ్రామం, ఇంటి నంబరు 1-24 నందు నివసించు, "
        "మాదిరి వెంకటరావు గారి కుమారుడు, సుమారు 48 సంవత్సరముల వయస్సు కలిగిన, వ్యవసాయం వృత్తి గల శ్రీ మాదిరి రామకృష్ణ అను నేను, "
        "ఇకపై ఈ పత్రములో మొదటి పక్షము / అమ్మకందారు అని పిలువబడుదును."
    )
    
    doc.add_heading("రెండవ పక్షము / కొనుగోలుదారు:", level=2)
    doc.add_paragraph(
        "ఆంధ్రప్రదేశ్ రాష్ట్రం, నమూనా జిల్లా, నమూనా మండలం, ఉదాహరణపేట గ్రామం, ఇంటి నంబరు 2-16 నందు నివసించు, "
        "నమూనా శంకరరావు గారి కుమార్తె, సుమారు 36 సంవత్సరముల వయస్సు కలిగిన, ప్రైవేటు ఉద్యోగం చేయుచున్న శ్రీమతి నమూనా సుజాత అను మీరు, "
        "ఇకపై ఈ పత్రములో రెండవ పక్షము / కొనుగోలుదారు అని పిలువబడుదురు."
    )
    
    doc.add_paragraph(
        "మొదటి పక్షమైన నా స్వాధీనానుభవములో ఉన్నదిగా పేర్కొనబడిన, ఈ పత్రము చివర ఆస్తి షెడ్యూలులో వివరించిన సర్వే నంబరు 125/2లోని "
        "1.00 ఎకరం వ్యవసాయ భూమిని మీకు విక్రయించుటకు, రెండవ పక్షమైన మీరు కొనుగోలు చేయుటకు అంగీకరించినందున, "
        "పరస్పర సమ్మతితో ఈ క్రింది షరతులపై ఈ ఒప్పందము వ్రాసి ఇచ్చుకొనడమైనది."
    )
    
    clauses = [
        "1. షెడ్యూలు ఆస్తికి మొత్తం విక్రయ ధర రూ. 12,00,000/- (అక్షరాలా పన్నెండు లక్షల రూపాయలు మాత్రమే)గా ఇరుపక్షాలు నిర్ణయించుకొనడమైనది. ఈ ధరకు ఆస్తిని విక్రయించుటకు మొదటి పక్షము, కొనుగోలు చేయుటకు రెండవ పక్షము అంగీకరించడమైనది.",
        "2. పై విక్రయ ధరలో భాగముగా ఈ రోజున రెండవ పక్షము నుండి రూ. 2,00,000/- (అక్షరాలా రెండు లక్షల రూపాయలు మాత్రమే) ముందస్తు మొత్తముగా బ్యాంకు బదిలీ ద్వారా అందినట్లు మొదటి పక్షము అంగీకరించుచున్నది. మిగిలిన రూ. 10,00,000/- (అక్షరాలా పది లక్షల రూపాయలు మాత్రమే) విక్రయ దస్తావేజు నమోదు సమయమున రెండవ పక్షము చెల్లించవలెను.",
        "3. ఆస్తికి సంబంధించిన యాజమాన్య పత్రాలు, సంబంధిత భూమి రికార్డులు, పన్ను చెల్లింపు రసీదులు మరియు అందుబాటులో ఉన్న ఇతర సంబంధిత పత్రాలను మొదటి పక్షము రెండవ పక్షము పరిశీలనకు అందించవలెను. పత్రాల పరిశీలన పూర్తయిన తరువాత, మిగిలిన ధరను స్వీకరించి, 30 నవంబర్ 2026 నాటికి సంబంధిత సబ్ రిజిస్ట్రార్ కార్యాలయములో రెండవ పక్షము పేరున విక్రయ దస్తావేజు వ్రాసి, నమోదు చేయించుటకు మొదటి పక్షము అంగీకరించుచున్నది.",
        "4. షెడ్యూలు ఆస్తిని ఇతరులకు విక్రయించలేదని, ఇతరులతో విక్రయ ఒప్పందము చేసుకోలేదని మొదటి పక్షము ప్రకటించుచున్నది. ఆస్తిపై తాకట్టు, అప్పులు, వివాదాలు లేదా ఇతరుల హక్కుల దావాలు ఉన్నచో వాటిని రెండవ పక్షమునకు ముందుగానే రాతపూర్వకముగా తెలియజేయవలెను. తెలియజేయని యాజమాన్య సమస్యలు నమోదు కంటే ముందు బయటపడినచో, వాటి పరిష్కారము మరియు తదుపరి చర్యలను ఇరుపక్షాలు రాతపూర్వకముగా నిర్ణయించుకొనవలెను.",
        "5. మొత్తం విక్రయ ధర అందుకొని, విక్రయ దస్తావేజు నమోదు పూర్తయిన రోజున షెడ్యూలు ఆస్తి స్వాధీనమును రెండవ పక్షమునకు అప్పగించవలెను. నమోదు తేదీ వరకు ఆస్తికి సంబంధించిన పన్నులు మరియు ఇతర బకాయిలను మొదటి పక్షము చెల్లించవలెను. ఈ ఒప్పందము ప్రకారము విక్రయ దస్తావేజుకు సంబంధించిన స్టాంపు సుంకము మరియు నమోదు ఖర్చులను రెండవ పక్షము భరించవలెను.",
        "6. నిర్ణయించిన గడువులో ఏ పక్షమైనా తన బాధ్యతలను నెరవేర్చలేని సందర్భములో ఆ విషయమును మరొక పక్షమునకు రాతపూర్వకముగా తెలియజేయవలెను. గడువు పొడిగింపు, ఒప్పంద రద్దు, ముందస్తు మొత్తం తిరిగి చెల్లింపు తదితర అంశములపై ఇరుపక్షాలు రాతపూర్వకముగా నిర్ణయించుకొనవలెను. ఈ పత్రములో మార్పులు ఇరుపక్షాల రాతపూర్వక సమ్మతితో చేయవలెను.",
        "7. ఈ పత్రము భవిష్యత్తులో విక్రయము పూర్తి చేయుటకు ఉద్దేశించిన ఒప్పందము మాత్రమే. ఇది విక్రయ దస్తావేజు కాదు. ఈ పత్రము వ్రాసుకొన్నంత మాత్రమున ఆస్తి యాజమాన్యము బదిలీ అయినట్లుగా భావించరాదు."
    ]
    for c in clauses:
        p = doc.add_paragraph(c)
        p.paragraph_format.space_after = Pt(6)
        
    doc.add_heading("ఆస్తి షెడ్యూలు", level=1)
    doc.add_paragraph(
        "ఆంధ్రప్రదేశ్ రాష్ట్రం, నమూనా జిల్లా, నమూనా మండలం, నమూనాపురం గ్రామ పరిధిలోని సర్వే నంబరు 125/2లో మొత్తం "
        "1.00 ఎకరం వ్యవసాయ భూమి, ఈ క్రింది నాలుగు సరిహద్దుల మధ్య గలది."
    )
    
    table = doc.add_table(rows=4, cols=2)
    table.style = 'Table Grid'
    bounds = [
        ("తూర్పు", "గ్రామ రహదారి"),
        ("పడమర", "మాదిరి మోహన్ భూమి"),
        ("ఉత్తరం", "సాగునీటి కాలువ"),
        ("దక్షిణం", "నమూనా పద్మ భూమి"),
    ]
    for i, (b_dir, b_val) in enumerate(bounds):
        table.rows[i].cells[0].text = b_dir
        table.rows[i].cells[1].text = b_val
        for c in table.rows[i].cells:
            for para in c.paragraphs:
                for r in para.runs:
                    r.font.name = "Nirmala UI"
                    
    doc.add_paragraph("\nపై విషయములు చదివి, అర్థము చేసుకొని, ఇరుపక్షాలు స్వచ్ఛందముగా అంగీకరించి, దిగువ సాక్షుల సమక్షములో ఈ ఒప్పంద పత్రముపై సంతకములు చేయుటకు ఉద్దేశించిన నమూనా ఇది.")
    
    sig = doc.add_table(rows=1, cols=2)
    sig.rows[0].cells[0].text = "మొదటి పక్షము సంతకం:\n_____________________\nమాదిరి రామకృష్ణ"
    sig.rows[0].cells[1].text = "రెండవ పక్షము సంతకం:\n_____________________\nనమూనా సుజాత"
    for c in sig.rows[0].cells:
        for para in c.paragraphs:
            for r in para.runs:
                r.font.name = "Nirmala UI"
                
    doc.add_paragraph("\nసాక్షులు:\n1. పేరు, చిరునామా, సంతకం: ________________________________________\n2. పేరు, చిరునామా, సంతకం: ________________________________________")
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    return output_path


def create_sample_sale_agreement_pdf(output_path: Path = SAMPLES_DIR / "telugu_sale_agreement.pdf") -> Path:
    """Creates a clean digital 2-page Telugu Sale Agreement PDF."""
    doc = pymupdf.open()
    font_path = r"C:\Windows\Fonts\Nirmala.ttc"
    
    # Page 1
    page1 = doc.new_page(width=595, height=842)
    page1.insert_font(fontname="te", fontfile=font_path)
    
    # Header Non-Judicial Box
    page1.draw_rect(pymupdf.Rect(40, 40, 555, 110), color=(0.7, 0.4, 0.1), width=1.5)
    page1.insert_text((160, 75), "భారతీయ గేర్ న్యాయిక్ • ONE HUNDRED RUPEES", fontname="te", fontsize=11, color=(0.6, 0.3, 0.1))
    page1.insert_text((195, 95), "రూ. 100 • INDIA NON JUDICIAL", fontname="te", fontsize=12, color=(0.7, 0.2, 0.1))
    
    page1.insert_text((190, 140), "స్థిరాస్తి విక్రయ ఒప్పంద పత్రం", fontname="te", fontsize=18, color=(0.1, 0.1, 0.1))
    page1.insert_text((150, 160), "కల్పిత నమూనా — OCR మరియు అనువాద పరీక్షల కోసం మాత్రమే", fontname="te", fontsize=9, color=(0.4, 0.4, 0.4))
    
    p1_lines = [
        "2026వ సంవత్సరం సెప్టెంబర్ నెల 30వ తేదీన, ఆంధ్రప్రదేశ్ రాష్ట్రం, నమూనా జిల్లా, నమూనా మండలం, నమూనాపురం",
        "గ్రామంలో ఈ క్రింది ఇరుపక్షాల మధ్య వ్రాసి ఇచ్చుకున్న స్థిరాస్తి విక్రయ ఒప్పంద పత్రం.",
        "",
        "ఆంధ్రప్రదేశ్ రాష్ట్రం, నమూనా జిల్లా, నమూనా మండలం, నమూనాపురం గ్రామం, ఇంటి నంబరు 1-24 నందు నివసించు, మాదిరి",
        "వెంకటరావు గారి కుమారుడు, సుమారు 48 సంవత్సరముల వయస్సు కలిగిన, వ్యవసాయం వృత్తి గల శ్రీ మాదిరి రామకృష్ణ",
        "అను నేను, ఇకపై ఈ పత్రములో మొదటి పక్షము / అమ్మకందారు అని పిలువబడుదును.",
        "",
        "ఆంధ్రప్రదేశ్ రాష్ట్రం, నమూనా జిల్లా, నమూనా మండలం, ఉదాహరణపేట గ్రామం, ఇంటి నంబరు 2-16 నందు నివసించు,",
        "నమూనా శంకరరావు గారి కుమార్తె, సుమారు 36 సంవత్సరముల వయస్సు కలిగిన, ప్రైవేటు ఉద్యోగం చేయుచున్న శ్రీమతి",
        "నమూనా సుజాత అను మీరు, ఇకపై ఈ పత్రములో రెండవ పక్షము / కొనుగోలుదారు అని పిలువబడుదురు.",
        "",
        "మొదటి పక్షమైన నా స్వాధీనానుభవములో ఉన్నదిగా పేర్కొనబడిన, ఈ పత్రము చివర ఆస్తి షెడ్యూలులో వివరించిన సర్వే నంబరు",
        "125/2లోని 1.00 ఎకరం వ్యవసాయ భూమిని మీకు విక్రయించుటకు, రెండవ పక్షమైన మీరు కొనుగోలు చేయుటకు",
        "అంగీకరించినందున, పరస్పర సమ్మతితో ఈ క్రింది షరతులపై ఈ ఒప్పందము వ్రాసి ఇచ్చుకొనడమైనది.",
        "",
        "1. షెడ్యూలు ఆస్తికి మొత్తం విక్రయ ధర రూ. 12,00,000/- (అక్షరాలా పన్నెండు లక్షల రూపాయలు మాత్రమే)గా ఇరుపక్షాలు",
        "నిర్ణయించుకొనడమైనది. ఈ ధరకు ఆస్తిని విక్రయించుటకు మొదటి పక్షము, కొనుగోలు చేయుటకు రెండవ పక్షము",
        "అంగీకరించడమైనది.",
        "",
        "2. పై విక్రయ ధరలో భాగముగా ఈ రోజున రెండవ పక్షము నుండి రూ. 2,00,000/- (అక్షరాలా రెండు లక్షల రూపాయలు",
        "మాత్రమే) ముందస్తు మొత్తముగా బ్యాంకు బదిలీ ద్వారా అందినట్లు మొదటి పక్షము అంగీకరించుచున్నది. మిగిలిన రూ.",
        "10,00,000/- (అక్షరాలా పది లక్షల రూపాయలు మాత్రమే) విక్రయ దస్తావేజు నమోదు సమయమున రెండవ పక్షము",
        "చెల్లించవలెను.",
        "",
        "మొదటి పక్షము సంతకం: ______________       రెండవ పక్షము సంతకం: ______________",
    ]
    y = 190
    for line in p1_lines:
        if line:
            page1.insert_text((50, y), line, fontname="te", fontsize=10, color=(0.1, 0.1, 0.1))
        y += 20
    page1.insert_text((200, 810), "కల్పిత పరీక్షా నమూనా • చట్టపరమైన వినియోగం కోసం కాదు | 1", fontname="te", fontsize=8, color=(0.5, 0.5, 0.5))
    
    # Page 2
    page2 = doc.new_page(width=595, height=842)
    page2.insert_font(fontname="te", fontfile=font_path)
    
    p2_lines = [
        "3. ఆస్తికి సంబంధించిన యాజమాన్య పత్రాలు, సంబంధిత భూమి రికార్డులు, పన్ను చెల్లింపు రసీదులు మరియు అందుబాటులో",
        "ఉన్న ఇతర సంబంధిత పత్రాలను మొదటి పక్షము రెండవ పక్షము పరిశీలనకు అందించవలెను. పత్రాల పరిశీలన పూర్తయిన",
        "తరువాత, మిగిలిన ధరను స్వీకరించి, 30 నవంబర్ 2026 నాటికి సంబంధిత సబ్ రిజిస్ట్రార్ కార్యాలయములో రెండవ పక్షము",
        "పేరున విక్రయ దస్తావేజు వ్రాసి, నమోదు చేయించుటకు మొదటి పక్షము అంగీకరించుచున్నది.",
        "",
        "4. షెడ్యూలు ఆస్తిని ఇతరులకు విక్రయించలేదని, ఇతరులతో విక్రయ ఒప్పందము చేసుకోలేదని మొదటి పక్షము ప్రకటించుచున్నది.",
        "ఆస్తిపై తాకట్టు, అప్పులు, వివాదాలు లేదా ఇతరుల హక్కుల దావాలు ఉన్నచో వాటిని రెండవ పక్షమునకు ముందుగానే",
        "రాతపూర్వకముగా తెలియజేయవలెను. తెలియజేయని యాజమాన్య సమస్యలు నమోదు కంటే ముందు బయటపడినచో, వాటి",
        "పరిష్కారము మరియు తదుపరి చర్యలను ఇరుపక్షాలు రాతపూర్వకముగా నిర్ణయించుకొనవలెను.",
        "",
        "5. మొత్తం విక్రయ ధర అందుకొని, విక్రయ దస్తావేజు నమోదు పూర్తయిన రోజున షెడ్యూలు ఆస్తి స్వాధీనమును రెండవ పక్షమునకు",
        "అప్పగించవలెను. నమోదు తేదీ వరకు ఆస్తికి సంబంధించిన పన్నులు మరియు ఇతర బకాయిలను మొదటి పక్షము చెల్లించవలెను.",
        "ఈ ఒప్పందము ప్రకారము విక్రయ దస్తావేజుకు సంబంధించిన స్టాంపు సుంకము మరియు నమోదు ఖర్చులను రెండవ పక్షము",
        "భరించవలెను.",
        "",
        "6. నిర్ణయించిన గడువులో ఏ పక్షమైనా తన బాధ్యతలను నెరవేర్చలేని సందర్భములో ఆ విషయమును మరొక పక్షమునకు",
        "రాతపూర్వకముగా తెలియజేయవలెను. గడువు పొడిగింపు, ఒప్పంద రద్దు, ముందస్తు మొత్తం తిరిగి చెల్లింపు తదితర అంశములపై",
        "ఇరుపక్షాలు రాతపూర్వకముగా నిర్ణయించుకొనవలెను. ఈ పత్రములో మార్పులు ఇరుపక్షాల రాతపూర్వక సమ్మతితో చేయవలెను.",
        "",
        "7. ఈ పత్రము భవిష్యత్తులో విక్రయము పూర్తి చేయుటకు ఉద్దేశించిన ఒప్పందము మాత్రమే. ఇది విక్రయ దస్తావేజు కాదు. ఈ",
        "పత్రము వ్రాసుకొన్నంత మాత్రమున ఆస్తి యాజమాన్యము బదిలీ అయినట్లుగా భావించరాదు.",
        "",
        "                                     ఆస్తి షెడ్యూలు",
        "ఆంధ్రప్రదేశ్ రాష్ట్రం, నమూనా జిల్లా, నమూనా మండలం, నమూనాపురం గ్రామ పరిధిలోని సర్వే నంబరు 125/2లో మొత్తం",
        "1.00 ఎకరం వ్యవసాయ భూమి, ఈ క్రింది నాలుగు సరిహద్దుల మధ్య గలది.",
        "",
        "తూర్పు : గ్రామ రహదారి",
        "పడమర : మాదిరి మోహన్ భూమి",
        "ఉత్తరం : సాగునీటి కాలువ",
        "దక్షిణం : నమూనా పద్మ భూమి",
        "",
        "పై విషయములు చదివి, అర్థము చేసుకొని, ఇరుపక్షాలు స్వచ్ఛందముగా అంగీకరించి, దిగువ సాక్షుల సమక్షములో ఈ ఒప్పంద",
        "పత్రముపై సంతకములు చేయుటకు ఉద్దేశించిన నమూనా ఇది.",
        "",
        "మొదటి పక్షము సంతకం: ______________       రెండవ పక్షము సంతకం: ______________",
        "మాదిరి రామకృష్ణ                                        నమూనా సుజాత",
        "",
        "సాక్షులు",
        "1. పేరు, చిరునామా, సంతకం: ________________________________________",
        "2. పేరు, చిరునామా, సంతకం: ________________________________________",
    ]
    y = 50
    for line in p2_lines:
        if line:
            page2.insert_text((50, y), line, fontname="te", fontsize=10, color=(0.1, 0.1, 0.1))
        y += 19
    page2.insert_text((200, 810), "కల్పిత పరీక్షా నమూనా • చట్టపరమైన వినియోగం కోసం కాదు | 2", fontname="te", fontsize=8, color=(0.5, 0.5, 0.5))
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    doc.close()
    return output_path


def create_all_samples():
    """Generates all sample documents with rich Telugu content."""
    return {
        "image": create_sample_image(),
        "docx": create_sample_docx(),
        "pdf": create_sample_pdf(),
        "sale_agreement_docx": create_sample_sale_agreement_docx(),
        "sale_agreement_pdf": create_sample_sale_agreement_pdf(),
    }

