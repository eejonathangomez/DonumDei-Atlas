"""Render a local general-achievement CANDIDATE; never publishes or promotes."""
import argparse, hashlib, json, pathlib
from PIL import Image, ImageDraw
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import fitz

LOGO_REL='docs/institutional-milestones/certificates/2026/2026-12-13_Donum_First-Official-Logo-Adoption/evidence/Donum_Dei_Trading_Official_Gold_Logo.png'
LOGO_SHA='c9e8eeaec7c9e5f489ba4de72df61d3554dcf6291cde03f870be89d68667d408'

def render(spec, logo_path, out, dpi=600):
    if dpi not in (300,600,1200):raise ValueError("Choose 300, 600, or 1200 DPI")
    fonts=pathlib.Path(__file__).resolve().parent.parent / "assets/fonts"
    for name, suffix in (("DonumSerif","Regular"),("DonumSerifBold","Bold"),("DonumSerifItalic","Italic")):
        pdfmetrics.registerFont(TTFont(name,str(fonts / f"LiberationSerif-{suffix}.ttf")))
    if hashlib.sha256(logo_path.read_bytes()).hexdigest()!=LOGO_SHA:raise ValueError('Canonical logo hash mismatch')
    required=('title','date','declaration','panel_title','panel_subtitle','steps','panel_note','evidence_note','metadata','quote','tagline','closing_quote','closing_caption')
    if any(k not in spec for k in required):raise ValueError('Missing mandatory spec fields')
    if len(spec['declaration'])!=2 or len(spec['steps']) not in (3,4,5) or len(spec['metadata'])!=4:raise ValueError('Expected two declaration lines, 3-5 steps, four metadata fields')
    if out.exists():raise FileExistsError('Output folder already exists; preserve prior candidates and choose a new directory')
    logo=Image.open(logo_path).convert('RGB')
    if logo.size!=(1024,1024):raise ValueError('Unexpected canonical logo dimensions')
    panel_image=spec.get('panel_image'); show_image=bool(panel_image or spec.get('show_logo_in_panel'))
    if panel_image:
        pic=pathlib.Path(panel_image)
        if not spec.get('panel_image_sha256') or hashlib.sha256(pic.read_bytes()).hexdigest()!=spec['panel_image_sha256']:raise ValueError('Panel image requires matching approved SHA-256')
        image=Image.open(pic).convert('RGBA')
    else:image=logo
    out.mkdir(parents=True);pdf=out/'Certificate-CANDIDATE.pdf';png=out/'Certificate-CANDIDATE.png'
    c=canvas.Canvas(str(pdf),pagesize=(792,612),invariant=1,initialFontName='DonumSerif');c.setTitle('Donum Dei Technologies - '+spec['title']);c.setAuthor('Donum Dei Technologies')
    navy='#071829';gold='#B78B28';light='#DFC16C';cream='#F7F0DF';ink='#101B2B'
    def rect(x,y,w,h,fill=None,stroke=None,sw=1,r=0):
        if fill:c.setFillColor(HexColor(fill))
        if stroke:c.setStrokeColor(HexColor(stroke));c.setLineWidth(sw)
        f=c.roundRect if r else c.rect;f(*([x,y,w,h,r] if r else [x,y,w,h]),fill=bool(fill),stroke=bool(stroke))
    def line(x1,y1,x2,y2,color=gold,sw=.75):
        c.setStrokeColor(HexColor(color));c.setLineWidth(sw);c.line(x1,y1,x2,y2)
    def t(s,x,y,size=12,font='DonumSerif',color=ink,align='center',width=660,minsize=7):
        if not isinstance(s,str) or '\n' in s or not s.strip():raise ValueError('Expected nonempty single-line text')
        while pdfmetrics.stringWidth(s,font,size)>width and size>minsize:size-=.25
        if pdfmetrics.stringWidth(s,font,size)>width:raise ValueError('Text too long for template: '+s)
        c.setFont(font,size);c.setFillColor(HexColor(color));{'center':c.drawCentredString,'left':c.drawString,'right':c.drawRightString}[align](x,y,s)
    def img(im,x,y,w,h):c.drawImage(ImageReader(im),x,y,w,h,mask='auto')
    def crop(box,shape):
        cut=logo.convert('RGBA').crop(tuple(round(v*1024/750) for v in box));a=Image.new('L',cut.size,0);d=ImageDraw.Draw(a);w,h=cut.size
        if shape=='diamond':d.polygon([(w/2,0),(w-1,h/2),(w/2,h-1),(0,h/2)],fill=255)
        else:d.ellipse((0,0,w-1,h-1),fill=255)
        cut.putalpha(a);return cut
    B='DonumSerifBold';I='DonumSerifItalic'
    rect(0,0,792,612,navy);rect(2,2,788,608,stroke=cream,sw=2);rect(17,15,758,582,stroke=light,sw=1.45);rect(24,22,744,568,stroke=gold,sw=.8);rect(31,29,730,554,stroke=light,sw=.6);rect(45,44,702,524,cream,r=5);rect(51,50,690,512,stroke=gold,sw=.85,r=3);rect(58,57,676,498,stroke=light,sw=.75)
    for x,s in [(65,1),(727,-1)]:
        for y,d in [(548,-1),(64,1)]:
            line(x,y,x+s*27,y);line(x,y,x,y+d*26);line(x+s*5,y+d*5,x+s*17,y+d*5);line(x+s*5,y+d*5,x+s*5,y+d*17);c.setStrokeColor(HexColor(gold));c.circle(x+s*8,y+d*8,2,stroke=1,fill=0)
    img(crop((169,52,581,464),'diamond'),354,522,84,84)
    t('BUILD WITH PURPOSE',76,548,7.3,B,align='left');t('SHIP WITH DISCIPLINE',76,538,7.3,B,align='left');t('HUMAN INTENTION',716,548,7.3,B,align='right');t('INTELLIGENT EXECUTION',716,538,7.3,B,align='right')
    t('DONUM DEI TECHNOLOGIES',396,503,23,B,gold);t('I N T E L L I G E N C E   |   D I S C I P L I N E   |   A  H I G H E R  P U R P O S E',396,490,8,B)
    t('CERTIFICATE OF',396,462,24,B,gold);t(spec['title'],396,430,31,B,width=656,minsize=20)
    line(213,420,385,420);line(407,420,579,420);c.setFillColor(HexColor(gold));c.saveState();c.translate(396,420);c.rotate(45);c.rect(-3,-3,6,6,fill=1,stroke=0);c.restoreState()
    t('THIS CERTIFIES THAT ON',396,406,10,B);t(spec['date'],396,386,19,B,gold)
    for y,s in zip((370,356),spec['declaration']):t(s,396,y,11.7,width=650,minsize=10)
    rect(102,201,588,140,navy,light,1.8,7);rect(106,205,580,132,stroke=gold,sw=.7,r=5)
    left=119
    if show_image:
        w,h=image.size;scale=min(118/w,118/h);effective_ppi=72/scale
        print(f'Panel artwork effective resolution: {effective_ppi:.0f} PPI (native source; no upscaling)')
        if effective_ppi<300:raise ValueError('Artwork below 300 effective PPI; obtain higher-resolution original or document a smaller placement')
        img(image,118+(118-w*scale)/2,212+(118-h*scale)/2,w*scale,h*scale);left=252
    right=673;center=(left+right)/2;panelwidth=right-left
    t(spec['panel_title'],center,318,23,B,'#F0D58C',width=panelwidth-10,minsize=14);t(spec['panel_subtitle'],center,302,9.1,B,'#E8D7AB',width=panelwidth-10);line(left,294,right,294,light,.65)
    stepwidth=panelwidth/len(spec['steps'])
    for i,step in enumerate(spec['steps']):
        x=left+stepwidth*(i+.5);t(step['label'],x,271,10.5,B,light,width=stepwidth-14,minsize=7);t(step['value'],x,256,10.8,color='#FFFFFF',width=stepwidth-10)
        if i+1<len(spec['steps']):
            a=left+stepwidth*(i+1)-7;b=a+14;line(a,267,b,267,light,1);line(b-4,270,b,267,light,1);line(b-4,264,b,267,light,1)
    t(spec['panel_note'],center,230,10,I,'#FFFFFF',width=panelwidth-12)
    t(spec['evidence_note'],396,188,11,I,width=650,minsize=9)
    for x,item in zip((152,316,478,640),spec['metadata']):
        t(item['label'],x,168,9,B,gold,width=154);t(item['value'],x,154,11,B,width=154)
    for x in (234,397,559):line(x,150,x,173,gold,.65)
    t(spec['quote'],396,132,12.7,I,width=650);t(spec['tagline'],396,117,11,B,gold,width=650)
    img(crop((249,132,501,384),'circle'),365,53,62,62)
    # Printed founder name is not a handwritten signature or an approval claim.
    t('Jonathan Gomez',177,93,19,I,gold);line(86,84,268,84);t('JONATHAN GOMEZ',177,72,9,B);t('FOUNDER | DONUM DEI TECHNOLOGIES',177,61,7.5,B)
    t(spec['closing_quote'],615,91,13,I,gold,width=183);line(523,84,706,84);t(spec['date'],615,72,9,B,width=183);t(spec['closing_caption'],615,61,7.3,B,width=183)
    t('A HIGHER PURPOSE   |   DISCIPLINED EXECUTION   |   INTELLIGENT TECHNOLOGY   |   A MORE FREE TOMORROW',396,32,7.1,B,light)
    c.showPage();c.save()
    with fitz.open(pdf) as doc:
        if len(doc)!=1:raise ValueError('Expected one PDF page')
        page=doc[0];txt=' '.join(page.get_text().split())
        for expected in (spec['title'],spec['date'],spec['panel_title']):
            if ' '.join(expected.split()) not in txt:raise ValueError('PDF text verification failed: '+expected)
        page.get_pixmap(dpi=dpi,alpha=False).save(png)
        if any(not doc.extract_font(f[0])[3] for f in page.get_fonts()):raise ValueError('Unembedded font in print master')
    with Image.open(png) as raster:
        if raster.size!=(11*dpi,int(8.5*dpi)):raise ValueError('Unexpected print raster dimensions')
        print(f'Print output: {raster.width} × {raster.height} px at {dpi} DPI; PDF retains vector text/rules and embedded fonts')
    for f in (pdf,png):print(hashlib.sha256(f.read_bytes()).hexdigest(),f)
    print('CANDIDATE only: inspect the PNG and obtain explicit Founder approval before official issuance.')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--spec',required=True,type=pathlib.Path);p.add_argument('--out',required=True,type=pathlib.Path);p.add_argument('--repo',type=pathlib.Path,default=pathlib.Path('.'));p.add_argument('--dpi',type=int,choices=(300,600,1200),default=600);args=p.parse_args()
    render(json.loads(args.spec.read_text(encoding='utf-8')),args.repo/LOGO_REL,args.out,args.dpi)
if __name__=='__main__':main()
