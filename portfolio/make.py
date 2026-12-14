from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor,Color
from pathlib import Path
import argparse
import json
import math
import statistics

import numpy as np
from reportlab.lib.utils import ImageReader
ROOT = Path(__file__).resolve().parent.parent
d = ROOT / "portfolio/assets"
parser = argparse.ArgumentParser(description="Render the Jarvisn’t technical portfolio")
parser.add_argument("--output", type=Path, default=ROOT / "output/pdf/Jarvisnt-Portfolio.pdf")
args = parser.parse_args()
args.output.parent.mkdir(parents=True, exist_ok=True)
evidence = json.loads((d / "evidence.json").read_text())
checkpoints = evidence["checkpoints"]
logs = evidence["logs"]
base = checkpoints["base"]["metadata"]
chat = checkpoints["chat"]["metadata"]
for f in ['body','medium','bold','title']:fm.registerFont(TTFont(f,str(d/(f+'.ttf'))))
fm.registerFont(TTFont('mono','/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf'))
fm.registerFont(TTFont('math','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
W,H=A4
M=43; R=W-M; S=R-M
navy='#071420';white='#FFFFFF';aqua='#62EDDF';soft='#A6C3CF';muted='#466474';ink='#0B2131';body='#213F4C';rule='#C9DADC';teal='#006F73';paper='#F7FAF9'
demo='https://jarvisnt.vercel.app/chat';repo='https://github.com/Riseikou1/Jarvisn-t'; personal='https://temuujn.tech'; mail='mailto:temka4705@gmail.com'
c=Canvas(str(args.output), pagesize=A4, pageCompression=1, initialFontName='body', invariant=1)
c.setCreator('Jarvisnt Portfolio');c.setAuthor('Temuujin Gerelt Och');c.setTitle("Jarvisn't | Language Model Engineering Portfolio");c.setSubject('Training a 1.38 billion parameter Transformer and serving it through a web chat interface')
def col(z):return HexColor(z) if isinstance(z,str) else z
def rect(x,y,w,h,z):
 c.setFillColor(col(z));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def line(x,y,u,v,z,w=0.6):
 c.setLineWidth(w);c.setStrokeColor(col(z));c.line(x,H-y,u,H-v)
def dot(x,y,r,z):
 c.setFillColor(col(z));c.circle(x,H-y,r,stroke=0,fill=1)
def width(t,f,s,sp=0):return fm.stringWidth(t,f,s)+sp*(len(t)-1)
def txt(x,y,t,f='body',s=11,z=ink,sp=0,align='left'):
 w=width(t,f,s,sp)
 if align=='right':x-=w
 if align=='center':x-=w/2
 if x+w>R+1 or x<M-5:
  raise ValueError(f'Text outside margin ({x:.1f}, {x+w:.1f}): {t}')
 b=c.beginText(x,H-y); b.setFont(f,s); b.setFillColor(col(z));b.setCharSpace(sp); b.textOut(t);b.setCharSpace(0);c.drawText(b)
 return x+w
def label(x,y,t,z=teal,s=9,align='left',sp=0.65):
 return txt(x,y,t,'mono',s,z,sp,align)
def link(x,y,t,url,z=teal,s=11.5,right=False):
 w=width(t,'medium',s)+15
 if right:x-=w
 a=txt(x,y,t,'medium',s,z)+5
 line(a,y-1,a+6,y-7,z,1.05);line(a,y-7,a+6,y-7,z,1.05);line(a+6,y-7,a+6,y-1,z,1.05)
 c.linkURL(url,(x,H-y-4,x+w,H-y+s+2),relative=0,thickness=0)
def mark(x,y,z):
 for i,h in enumerate([5,10,17,12,7]):
  rect(x+i*3.4,y-h/2,1.85,h,z)
def interp(a,k):
 a=np.asarray(a)
 b=np.pad(a,[(1,2),(0,0)],mode='edge')
 j=np.arange((len(a)-1)*k+1);i=j//k
 t=(j%k/k)[:,None];q,r,s,u=[b[i+h] for h in range(4)]
 return r+.5*t*(s-q+t*(2*q-5*r+4*s-u+t*(3*(r-s)+u-q)))
def terrain():
 dat = np.array(checkpoints['chat']['value_projection_rms'])
 dat=(dat-dat.min())/(dat.max()-dat.min())
 k,l=10,9
 a = np.clip(interp(interp(dat, k).T, l), 0, 1)
 ny,nx=a.shape
 v,u=np.mgrid[0:ny,0:nx];u=u/(nx-1);v=v/(ny-1)
 x=24+405*u+142*v
 base=441-83*u+175*v
 y=base-175*a
 c.saveState(); c.setLineCap(1);c.setLineJoin(1)
 palette=np.array([[20,60,132],[14,108,228],[19,196,243],[92,245,222],[228,255,233]])/255
 def scale(b):
  q=min(3.9999,max(0,b*4));idx=int(q);t=q-idx;return palette[idx]*(1-t)+palette[idx+1]*t
 for i in range(0,nx,k):
  line(x[0,i],base[0,i],x[-1,i],base[-1,i],'#143445',.45)
 for j in range(0,ny,l):
  line(x[j,0],base[j,0],x[j,-1],base[j,-1],'#143445',.45)
 for j in range(ny):
  p=c.beginPath();p.moveTo(x[j,0],H-base[j,0])
  for xx,yy in zip(x[j],y[j]):p.lineTo(xx,H-yy)
  p.lineTo(x[j,-1],H-base[j,-1]);p.close()
  c.setFillColor(HexColor('#081D30'));c.drawPath(p,fill=1,stroke=0)
  major=j%l==0
  if major:
   for i in [0,nx-1]:
    line(x[j,i],y[j,i],x[j,i],base[j,i],'#215172',.45)
  if j==ny-1:
   for i in range(0,nx,2):
    line(x[j,i],y[j,i],x[j,i],base[j,i],Color(*(scale(a[j,i])*.25)),.4)
  if j>0:
   for i in range(0,nx,2):
    line(x[j-1,i],y[j-1,i],x[j,i],y[j,i],Color(*(scale(a[j,i])*.50)),.34)
  for i in range(nx-1):
   b=scale(a[j,i]*.91+.09)*(1 if major else .79)
   line(x[j,i],y[j,i],x[j,i+1],y[j,i+1],Color(*b),.98 if major else .49)
  if major:
   for i in range(0,nx,k):dot(x[j,i],y[j,i],1.18,'#D4FFF1')
 c.restoreState()

# Shared typographic and diagram primitives. Coordinates run from the top edge.
pale = '#E8F2F1'
blue = '#436B95'
light_teal = '#75C8C1'
dark_rule = '#274153'
edge = '#9BB9BC'
gutter = 24
half = (S - gutter) / 2
right = M + half + gutter
upstream = 'https://github.com/karpathy/nanochat'
source = repo + '/blob/main/'


def paragraph(x, y, text, w=S, size=11.4, leading=16.5, color=body, font='body'):
    rows = []
    for block in text.split('\n'):
        row = ''
        for word in block.split():
            candidate = (row + ' ' + word).strip()
            if row and width(candidate, font, size) > w:
                rows.append(row)
                row = word
            else:
                row = candidate
        rows.append(row)
    for row in rows:
        if width(row, font, size) > w + .5:
            raise ValueError(f'Long word at {y}: {row}')
        txt(x, y, row, font, size, color)
        y += leading
    return y


def page(n, title, section):
    bookmark = f'page-{n:02}'
    c.bookmarkPage(bookmark)
    c.addOutlineEntry(title, bookmark)
    rect(0, 0, W, H, navy if n == 1 else paper)
    accent = aqua if n == 1 else teal
    mark(M, 37, accent)
    txt(M + 26, 41, 'Temuujin Gerelt Och' if n == 1 else "Jarvisn't", 'bold', 11.5,
        white if n == 1 else ink)
    label(R, 40, section.upper(), accent, 8.6, 'right')
    line(M, 57, R, 57, dark_rule if n == 1 else rule)
    line(M, 780, R, 780, dark_rule if n == 1 else rule)
    label(R, 805, f'{n:02} / 12', soft if n == 1 else muted, 8.6, 'right')


def foot(*references, cover=False):
    x = M
    for caption, href in references:
        link(x, 805, caption, href, aqua if cover else teal, 9.4)
        x += width(caption, 'medium', 9.4) + 34


def heading(title, deck):
    txt(M - 1, 113, title, 'title', 36, ink, -.74)
    paragraph(M, 145, deck, S - 9, 12.4, 17, muted)


def sub(x, y, title):
    txt(x, y, title, 'bold', 15, ink, -.16)


def caption(y, number, description):
    label(M, y, number, teal, 8)
    paragraph(M + 52, y, description, S - 52, 9.1, 12.4, muted)


def equation(x, y, value, size=12.6, color=ink):
    txt(x, y, value, 'math', size, color)


def arrow(x, y, u, v, color=teal):
    line(x, y, u, v, color, 1)
    a = math.atan2(v-y, u-x)
    for k in (-.53, .53):
        line(u, v, u - 5 * math.cos(a+k), v - 5 * math.sin(a+k), color, 1)


def node(x, y, w, h, name, detail='', shade=pale, active=False):
    rect(x, y, w, h, shade)
    accent = aqua if active else teal
    rect(x, y, 2, h, accent)
    name_size = min(10.6, (w - 9) / max(1, width(name, 'bold', 1)))
    txt(x + w/2, y + (17 if detail else h/2 + 3.5), name, 'bold', name_size,
        white if active else ink, align='center')
    if detail:
        txt(x + w/2, y + 31, detail, 'mono', 8.2, soft if active else muted, align='center')


def flow(y, names, x=M, span=S):
    gap = 13
    w = (span - gap * (len(names) - 1)) / len(names)
    for index, name in enumerate(names):
        left = x + index * (w + gap)
        if index:
            arrow(left - gap + 1, y + 14, left - 2, y + 14)
        node(left, y, w, 28, name)


def metrics(y, items, dark=False):
    count = len(items)
    for i, (value, name, detail) in enumerate(items):
        x = M + i * S/count
        if i:
            line(x-13, y-30, x-13, y+39, dark_rule if dark else rule)
        txt(x, y, value, 'title', 33, white if dark else ink, -.66)
        txt(x, y+21, name, 'bold', 10.5, soft if dark else teal)
        txt(x, y+37, detail, 'body', 9.5, soft if dark else muted)


def table(x, y, rows, span=half, row=21):
    line(x, y - 13, x+span, y-13, edge)
    for key, val in rows:
        txt(x, y, key, 'medium', 9.65, body)
        txt(x+span, y, val, 'bold', 9.65, ink, align='right')
        line(x, y+6, x+span, y+6, rule, .42)
        y += row


def plot(x, y, w, h, points, bounds, xticks, yticks, color=teal, markers=False):
    x0, x1, y0, y1 = bounds
    xp = lambda val: x + (val-x0) * w/(x1-x0)
    yp = lambda val: y + (y1-val) * h/(y1-y0)
    for val, name in yticks:
        yy = yp(val)
        line(x, yy, x+w, yy, rule, .55)
        txt(x-6, yy+3, name, 'mono', 7.3, muted, align='right')
    for val, name in xticks:
        xx = xp(val)
        line(xx, y+h, xx, y+h+4, edge)
        txt(xx, y+h+15, name, 'mono', 7.3, muted, align='center')
    line(x, y, x, y+h, edge)
    line(x, y+h, x+w, y+h, edge)
    for (a, b), (u, v) in zip(points, points[1:]):
        line(xp(a), yp(b), xp(u), yp(v), color, 1.15)
    if markers:
        for a, b in points:
            dot(xp(a), yp(b), 2.55, color)


def series(stage, key):
    if key == 'loss':
        return sorted((int(step), record['loss']) for step, record in logs['train'][stage].items())
    return sorted((int(step), score) for step, score in logs['validation_bpb'][stage].items())


def photo(x, y, w, h, filename, height_fraction=1):
    from PIL import Image
    with Image.open(d / filename) as original:
        if height_fraction < 1:
            original = original.crop((0, 0, original.width, int(original.height * height_fraction)))
        c.drawImage(ImageReader(original), x, H-y-h, w, h)


cfg = base['model_config']
param_count = checkpoints['chat']['parameters']['total']
total_tokens = base['step'] * base['total_batch_size']
values = checkpoints['chat']['value_projection_rms']
min_rms = min(map(min, values))
max_rms = max(map(max, values))

# 01 / Cover
page(1, "Building a Language Model from Scratch", 'Machine learning portfolio')
txt(M-3, 161, "Jarvisn't", 'title', 103, white, -1)
txt(M, 205, "Building a Language Model from Scratch", 'title', 24, white, -.2)
paragraph(M, 232,
          "I trained a decoder-only Transformer on four NVIDIA H100 GPUs, fine-tuned it for dialogue and built a web app to serve it.",
          width("I trained a decoder-only Transformer on four NVIDIA H100 GPUs,", 'body', 12.7) + 11,
          12.7, 17.5, '#CBE0E7')
label(R, 261, "INDEPENDENT DEVELOPER", soft, 8.3, 'right')
terrain()
for x, y, angle, title in [(81, 541, -51, 'HEADS 01–12'), (367, 590, 11.58, 'LAYERS 01–24')]:
    c.saveState()
    c.translate(x, H-y)
    c.rotate(angle)
    c.setFont('mono', 8.4)
    c.setFillColor(col(soft))
    c.drawString(0, 0, title)
    c.restoreState()
label(M, 632, 'FIG. 01', aqua, 8)
paragraph(M+52, 632,
          f'Chat checkpoint at step {chat["step"]}. Height and color encode the RMS of each head’s learned value-projection weights ({min_rms:.4f}–{max_rms:.4f}, unitless). Dots mark the 288 measurements. The surface depicts weight scale. Attention scores depend on the input.',
          S-52, 9.5, 13, soft)
line(M, 679, R, 679, dark_rule)
metrics(726, [(f'{param_count/1e9:.2f}B','Model parameters','24 decoder blocks'),
              (f'{total_tokens/1e9:.2f}B','Pretraining tokens','5,568 optimizer steps'),
              (f'{cfg["vocab_size"]:,}','Vocabulary entries','Byte pair encoding')], dark=True)
foot(('Live demo', demo), ('Source code', repo), cover=True)
c.showPage()

# 02 / Project scope
page(2, 'Motivation and scope', 'Project scope')
heading('Understanding the whole system', 'I wanted to see what happens between a raw document, a training update and the first token a user reads.')
label(M, 203, 'PROJECT LIFECYCLE')
flow(219, ['Raw text', 'Tokenization', 'Pretraining', 'SFT', 'Evaluation', 'Inference', 'Deployment'])
caption(267, 'FIG. 02', 'The workflow starts with text shards and ends at a browser. The checkpoints connect experiments to the running application.')
line(M, 302, R, 302, rule)
sub(M, 329, 'Why I trained the model')
paragraph(M, 352,
          'Calling an API would have left the most interesting parts opaque: how tokens are packed, where GPU memory goes, and what changes when a text predictor learns to answer a user. Running the pipeline gave me access to the inputs, optimizer state, checkpoints and failure cases.',
          half)
sub(right, 329, 'What the GPU budget changed')
paragraph(right, 352,
          'I used one four-GPU node and a fixed token budget. That made per-device batching, gradient accumulation and the attention window practical design constraints. I checked benchmark scores alongside actual generations because loss alone cannot describe conversational behavior.',
          half)
rect(M, 483, S, 262, pale)
label(M+17, 509, 'PROVENANCE AND INDIVIDUAL WORK')
for y, title, desc in [
    (541, 'Upstream foundation', 'Andrej Karpathy’s nanochat supplied the decoder, optimizer, training and evaluation framework, tokenizer integration and cached generation engine.'),
    (608, 'My adaptation and experiments', 'I configured the d24 run, trained the tokenizer and model, ran supervised fine-tuning and evaluations, and added local identity and personality data.'),
    (675, 'My application and infrastructure', 'I built the Next.js interface, API proxy and RunPod worker around the checkpoint loader and added a local HTTP service, bounded chat history and tests.')]:
    txt(M+17, y, title, 'bold', 12, ink)
    paragraph(M+17, y+19, desc, S-34, 10.6, 14.5)
foot(('nanochat', upstream), ('Jarvisn’t history', repo+'/commits/main/'))
c.showPage()

# 03 / Model architecture
page(3, 'Model architecture', 'Architecture')
heading('Inside the d24 Transformer', 'The decoder maps 2,048 positions to vocabulary logits using 24 blocks, an untied output head and learned value embeddings.')
label(M, 197, 'TOKEN IDS TO LOGITS')
flow(212, ['Token IDs', 'Lookup + RMS', '24 decoder blocks', 'RMS + output head', 'Softcapped logits'])
caption(260, 'FIG. 03', 'Token lookup produces [B, T, 1536]. The output head produces [B, T, 32768]. Layer internals and tensor shapes follow on page 04.')
sub(M, 311, 'Checkpoint configuration')
table(M, 337, [
    ('Learned parameters', f'{param_count:,}'), ('Decoder blocks', '24'),
    ('Hidden width / FFN width', '1,536 / 6,144'), ('Query / key-value heads', '12 / 12'),
    ('Channels per head', '128'), ('Context / vocabulary', '2,048 / 32,768'),
    ('Attention pattern', 'SSSL × 6'), ('Activation', 'Squared ReLU'),
    ('Normalization', 'Affine-free RMSNorm'),
    ('Training precision', 'BF16 + FP8 linears'),
], span=half)
sub(right, 311, 'Architectural details')
p = paragraph(right, 337, 'The run uses one K/V head per query head. The code supports grouped-query attention, but this checkpoint uses ordinary multi-head attention.', half)
p = paragraph(right, p+10, 'Each even-numbered block adds a learned, gated value lookup. A separate gate mixes in the previous embedding. Learned residual scales reintroduce the input at each block and subtract a scaled intermediate state before the final norm.', half)
paragraph(right, p+10, 'The checkpoint stores BF16 embedding tables and FP32 remaining weights. FP8 is a pretraining compute path for eligible linear operations.', half)
line(M, 551, R, 551, rule)
sub(M, 578, 'Where the parameters live')
counts = checkpoints['chat']['parameters']
parts = [
    ('Value embeddings', counts['value_embeds'], teal),
    ('Feed-forward matrices', checkpoints['chat']['ffn_matrix_parameters'], blue),
    ('Attention incl. gates', checkpoints['chat']['attention_matrix_parameters'], light_teal),
    ('Token lookup + output', counts['wte']+counts['lm_head'], '#B5D6DA'),
]
left = M
for name, count, color in parts:
    span = S * count / param_count
    rect(left, 590, span, 18, color)
    left += span
for i, (name, count, color) in enumerate(parts):
    x = M if i % 2 == 0 else right
    y = 631 + 21*(i//2)
    rect(x, y-7, 8, 8, color)
    txt(x+15, y, name, 'medium', 9.9, body)
    txt(x+half, y, f'{count/1e6:.1f}M  /  {count/param_count:.1%}', 'mono', 8.5, muted, align='right')
caption(677, 'FIG. 04', 'Learned tensors counted directly. The 74 residual and embedding-mix parameters are below the figure’s resolution.')
paragraph(M, 722, 'Wider layers make attention and FFN projections grow roughly with width squared. More layers repeat those projections and add activation and cache memory. Value tables account for 43.6% of storage by parameter count while using token lookups.', size=10.75, leading=14.6)
foot(('Transformer implementation', source+'jarvisnt/gpt.py'), ('Training configuration', source+'scripts/base_train.py'))
c.showPage()

# 04 / Transformer math
page(4, 'Transformer mathematics', 'Architecture')
heading('Anatomy of one decoder block', 'For a batch of B sequences with T positions, the residual stream has shape [B, T, 1536] from input to output.')
left = M
stack_w = 160
for i, (name, detail) in enumerate([
    ('Residual input', 'B × T × 1536'), ('RMS normalization', 'B × T × 1536'),
    ('Q, K, V projections', 'B × T × 12 × 128'), ('Masked attention', 'B × T × 12 × 128'),
    ('Output projection + add', 'B × T × 1536'), ('RMSNorm → ReLU² MLP', '1536 → 6144 → 1536'),
    ('Residual add → output', 'B × T × 1536'),
]):
    y = 190 + i*72
    node(left, y, stack_w, 46, name, detail, shade=navy if i in (0, 6) else pale, active=i in (0, 6))
    if i < 6:
        arrow(left+stack_w/2, y+47, left+stack_w/2, y+69)
for top, bottom in [(213, 500), (500, 644)]:
    x = left+stack_w+14
    line(left+stack_w, top, x, top, edge, .8)
    line(x, top, x, bottom, edge, .8)
    arrow(x, bottom, left+stack_w+1, bottom, edge)
mx = M + 192
mw = R-mx
for y, title, math_lines, desc in [
    (201, 'Embedding and normalization', ['x₀(t) = RMS(E[tokenₜ])', 'RMS(x) = x / √(mean(x²) + ε)'],
     'The table E has 32,768 rows. Normalization rescales along the last dimension without learned affine weights.'),
    (300, 'Project, rotate, then normalize', ['Q = XW_Q,   K = XW_K,   V = XW_V', 'qₜ′ = 1.2 · RMS(R₋ₜ qₜ),   kₜ′ = 1.2 · RMS(R₋ₜ kₜ)'],
     'X is the normalized residual input. RoPE rotates pairs of channels by position-dependent angles (base 100,000). Normalizing Q and K before scaling limits variation from their raw norms.'),
    (424, 'Apply the causal mask', ['A = softmax(Q′K′ᵀ / √128 + M)', 'a = concat_heads(AV) W_O'],
     'A is conceptually [B, 12, T, T]. M is zero for allowed keys and −∞ otherwise. Each row weights the values of accessible tokens. On even layers, V also includes a gated value embedding.'),
    (547, 'Update the residual stream', ['u = x + a', 'y = u + ReLU(RMS(u)W₁)² W₂'],
     'W₁ expands the width to 6,144 and W₂ projects back to 1,536. Both branches add their updates to the residual stream.'),
]:
    sub(mx, y, title)
    for index, formula in enumerate(math_lines):
        equation(mx, y+24+index*20, formula, 10.9)
    paragraph(mx, y+63, desc, mw, 10.5, 14.7)
line(M, 715, R, 715, rule)
caption(742, 'FIG. 05', 'The block diagram starts after the model-level input remix. The skip paths carry the stream around attention and the feed-forward branch.')
foot(('GPT source', source+'jarvisnt/gpt.py'), ('RoFormer', 'https://arxiv.org/abs/2104.09864'), ('Transformer paper', 'https://arxiv.org/abs/1706.03762'))
c.showPage()
