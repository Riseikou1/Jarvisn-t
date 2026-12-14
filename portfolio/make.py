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
parser.add_argument("--mono-font", type=Path,
                    default=Path("/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf"))
parser.add_argument("--math-font", type=Path,
                    default=Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
args = parser.parse_args()
args.output.parent.mkdir(parents=True, exist_ok=True)
evidence = json.loads((d / "evidence.json").read_text())
checkpoints = evidence["checkpoints"]
logs = evidence["logs"]
base = checkpoints["base"]["metadata"]
chat = checkpoints["chat"]["metadata"]
for f in ['body','medium','bold','title']:fm.registerFont(TTFont(f,str(d/(f+'.ttf'))))
fm.registerFont(TTFont('mono', str(args.mono_font)))
fm.registerFont(TTFont('math', str(args.math_font)))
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
 glyphs = fm.getFont(f).face.charToGlyph
 missing = sorted({ch for ch in t if not glyphs.get(ord(ch))})
 if missing:
  raise ValueError(f"Unsupported glyphs {missing} in {f}: {t}")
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
 y=base-165*a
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
    size = min(36, (S+.74*(len(title)-1)) / fm.stringWidth(title, 'title', 1))
    txt(M - 1, 113, title, 'title', size, ink, -.74)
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
          'I trained the model to inspect how tokens are packed, where GPU memory goes and what changes when a text predictor learns to answer a user. Running the pipeline gave me access to the inputs, optimizer state, checkpoints and failure cases an API call would hide.',
          half)
sub(right, 329, 'What the GPU budget changed')
paragraph(right, 352,
          'I used one four-GPU node and a fixed token budget. That made per-device batching, gradient accumulation and the attention window practical design constraints. I checked benchmark scores alongside actual generations because loss alone cannot describe conversational behavior.',
          half)
rect(M, 483, S, 262, pale)
label(M+17, 509, 'PROVENANCE AND INDIVIDUAL WORK')
for y, title, desc in [
    (541, 'Upstream foundation', 'Andrej Karpathy’s nanochat supplied the decoder, optimizer, training and evaluation framework, tokenizer integration and cached generation engine.'),
    (608, 'My adaptation and experiments', 'I configured the d24 run for four GPUs, trained the tokenizer and weights, and ran SFT and evaluations. I wired in a local JSONL loader for the identity and personality data I wrote.'),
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
p = paragraph(right, 337, 'The checkpoint uses ordinary multi-head attention, with one K/V head per query head.', half)
p = paragraph(right, p+10, 'Even-numbered blocks add a gated value lookup. A separate gate mixes in the previous token’s embedding. Learned scales blend in the input before each block and subtract a mid-layer state before the final norm.', half)
paragraph(right, p+10, 'The checkpoint stores embeddings in BF16 and other weights in FP32. FP8 applies to eligible linears during pretraining.', half)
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
    ('Output projection + add', 'B × T × 1536'), ('RMSNorm + ReLU² MLP', '1536 → 6144 → 1536'),
    ('Residual add', 'B × T × 1536'),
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
     'A is conceptually [B, 12, T, T]. M adds zero to allowed scores and masks all other keys. Each row weights the values of accessible tokens. On even layers, V also includes a gated value embedding.'),
    (547, 'Update the residual stream', ['u = x + a', 'y = u + ReLU(RMS(u)W₁)² W₂'],
     'The first matrix expands the width to 6,144. The second projects back to 1,536. Both branches add their updates to the residual stream.'),
]:
    sub(mx, y, title)
    for index, formula in enumerate(math_lines):
        equation(mx, y+24+index*20, formula, 10.9)
    paragraph(mx, y+63, desc, mw, 10.5, 14.7)
equation(mx, 663, 'θ(t,j) = t · 100000⁻²ʲ⁄¹²⁸    for j = 0…63', 10.6)
paragraph(mx, 683, 'The code rotates each pair by the negative of this angle. Q and K dot products then depend on the relative rotation between positions.', mw, 10.2, 14)
line(M, 715, R, 715, rule)
caption(742, 'FIG. 05', 'The block diagram starts after the model-level input remix. The skip paths carry the stream around attention and the feed-forward branch.')
foot(('GPT source', source+'jarvisnt/gpt.py'), ('RoFormer', 'https://arxiv.org/abs/2104.09864'), ('Transformer paper', 'https://arxiv.org/abs/1706.03762'))
c.showPage()

# 05 / Context processing
page(5, 'Efficient attention and context', 'Architecture')
heading('Where each token can look', 'Three short layers and one full causal layer form a repeating pattern across all 24 blocks.')
label(M, 194, 'ATTENTION BY DECODER LAYER')
windows = checkpoints['base']['windows']
cell = S / len(windows)
for i, window in enumerate(windows):
    x = M + i * cell
    full = window == cfg['sequence_len']
    rect(x, 210, cell-2, 26, teal if full else pale)
    txt(x+(cell-2)/2, 227, str(i+1), 'mono', 8.3, white if full else ink, align='center')
txt(M, 251, 'Light  512 previous positions + self', 'mono', 8.7, muted)
txt(R, 251, 'Dark  all preceding positions + self', 'mono', 8.7, teal, align='right')

def attention_mask(x, y, title, lookback, size=148):
    n = 24
    step = size / n
    txt(x, y-14, title, 'bold', 11.3, ink)
    for q in range(n):
        for k in range(n):
            allowed = k <= q and q-k <= lookback
            rect(x+k*step, y+q*step, step-.45, step-.45, teal if allowed else '#E3ECEC')
    txt(x+size/2, y+size+14, 'Key position →', 'math', 8.3, muted, align='center')
    c.saveState()
    c.translate(x-9, H-y-size/2)
    c.rotate(90)
    c.setFont('math', 8.3)
    c.setFillColor(col(muted))
    c.drawCentredString(0, 0, '← Query position')
    c.restoreState()


attention_mask(M+21, 294, 'Full context', 23)
attention_mask(M+203, 294, 'Local window', 6)
mask_x = M+380
p = paragraph(mask_x, 302, 'A colored cell marks an allowed query–key pair. A query can read its own token and earlier tokens only.', R-mask_x, 10.3, 14)
paragraph(mask_x, p+12, 'Matrices are schematic. The local mask clips the left edge of the causal triangle.', R-mask_x, 10.3, 14)
caption(486, 'FIG. 06', 'Local layers restrict direct interactions. A full layer reads the entire prefix and passes those contextual states to later layers.')
line(M, 521, R, 521, rule)
sub(M, 553, 'Counting attention interactions')
equation(M, 580, 'M(i,j) = 0 if 0 ≤ i−j ≤ w, and −∞ otherwise', 11.8)
equation(M, 604, 'Full  T(T+1)/2     Local  Σ min(i+1, w+1)    for i = 0…T−1', 11.8)
p = paragraph(M, 627, 'For T = 2,048 and a left radius w = 512, one head has 2,098,176 full pairs or 919,296 local pairs. Eighteen local and six full layers use 42.1% fewer allowed pairs than 24 full layers. Pairwise attention work scales as O(T²) or O(Tw), for fixed head size.', size=10.9, leading=15.3)
paragraph(M, p+11, 'This calculation excludes projections, FFNs and kernel overhead. A dense score matrix scales as O(T²) in storage. FlashAttention-3 tiles the computation to avoid writing the full score matrix to GPU memory. The PyTorch SDPA fallback can build an explicit local mask. The active training kernel was unrecorded in the saved log.', size=10.9, leading=15.3)
foot(('Attention kernels', source+'jarvisnt/flash_attention.py'), ('FlashAttention-3 paper', 'https://arxiv.org/abs/2407.08608'))
c.showPage()

# 06 / Tokenizer
page(6, 'Tokenization and training data', 'Data')
heading('From text to training batches', 'A byte-level BPE tokenizer turns ClimbMix documents into a shared vocabulary for the base and chat checkpoints.')
tokenizer = evidence['tokenizer']
sub(M, 202, 'The checkpoint tokenizer in action')
txt(M, 229, f'“{tokenizer["sentence"]}”', 'medium', 15, ink)
tw = S / len(tokenizer['ids'])
for i, (piece, token_id) in enumerate(zip(tokenizer['pieces'], tokenizer['ids'])):
    x = M + i * tw
    rect(x, 243, tw-3, 50, pale)
    txt(x+9, 263, piece.replace(' ', '·'), 'mono', 10, ink)
    txt(x+9, 281, str(token_id), 'mono', 9, teal)
caption(318, 'FIG. 07', 'The centered dot represents a leading space. Decoding the eight IDs reconstructs the input exactly.')
line(M, 349, R, 349, rule)
sub(M, 377, 'Preparing a pretraining batch')
flow(392, ['Parquet rows', 'Regex + BPE', 'Prepend BOS', 'Best-fit pack', 'Shift targets'])
caption(441, 'FIG. 08', 'Each rank reads distinct parquet row groups. A packed row has 2,049 tokens for 2,048 input/target pairs, with one token of shift.')
p = paragraph(M, 480, 'The base loader uses nanochat’s shuffled ClimbMix release, repackaged from NVIDIA Nemotron-ClimbMix. The loader holds out the last sorted shard and trains on the others. It packs complete documents from a lookahead buffer, cropping a document to fill a gap when needed. There is no padding in the resulting base batches.', size=10.9, leading=15.1)
line(M, 561, R, 561, rule)
sub(M, 589, 'How the vocabulary is built')
paragraph(M, 612, 'RustBPE learns frequent adjacent byte merges within regex pieces. The training recipe caps each document at 10,000 characters and reads about 2 billion characters from the train split. It installs 32,759 ordinary entries and nine special IDs in a tiktoken encoding.', half, 10.7, 15)
sub(right, 589, 'What the vocabulary controls')
paragraph(right, 612, 'More merges can encode common strings in fewer positions, while a larger vocabulary widens the embedding tables and logits. BOS is 32759. User, assistant, tool and tool-output boundaries occupy 32760–32767. Chat reuses this tokenizer with role formatting and its own dataset mixture (page 09).', half, 10.7, 15)
paragraph(M, 730, 'An initial SFT launch failed on malformed identity JSONL. The successful run used the repaired archive copy, which differs from the checked-in file.', size=9.6, leading=13, color=muted)
foot(('ClimbMix shards', 'https://huggingface.co/datasets/karpathy/climbmix-400b-shuffle'), ('Tokenizer', source+'jarvisnt/tokenizer.py'), ('Data loader', source+'jarvisnt/dataloader.py'))
c.showPage()

# 07 / Pretraining
page(7, 'Large-scale pretraining', 'Training')
heading('Learning the next token', 'I initialized the d24 model from scratch and optimized a causal prediction objective over packed ClimbMix sequences.')
equation(M, 196, 'p(x₁,…,xₜ) = ∏ p(xᵢ | prefix before i)     for i = 1…T', 12.5)
equation(M, 223, 'ℒ = − mean ln p(target | prefix)       BPB = Σ NLL / (ln 2 × Σ bytes)', 12.5)
paragraph(M, 248, 'Cross-entropy averages the negative log-likelihood (NLL) of each target token. Validation BPB converts total NLL from nats to bits and divides by the corresponding text bytes, excluding special and ignored targets.', size=10.75, leading=14.4)
flow(287, ['Shifted batch', 'Forward + loss', 'Backward', 'Accumulate ×8', 'Optimizer step'])
sub(M, 351, 'Smoothed training loss')
sub(right, 351, 'Held-out ClimbMix')
label(M, 369, 'NATS / TOKEN', s=7.6)
label(right, 369, 'BITS / BYTE', s=7.6)
plot(M+36, 385, half-50, 104, series('base', 'loss'), (5465, 5567, 2.31, 2.44),
     [(5465,'5,465'),(5500,'5,500'),(5535,'5,535'),(5567,'5,567')],
     [(2.32,'2.32'),(2.36,'2.36'),(2.40,'2.40'),(2.44,'2.44')])
plot(right+43, 385, half-57, 104, series('base', 'validation'), (5490, 5578, .7188, .72),
     [(5500,'5,500'),(5568,'5,568')],[(.719,'0.7190'),(.7195,'0.7195'),(.72,'0.7200')], markers=True)
caption(525, 'FIG. 09', 'Optimizer step on both axes. The saved log covers the final 103 training steps and two validation readings. It supports a late-run view of stability.')
line(M, 559, R, 559, rule)
sub(M, 585, 'Two optimizers, one update')
paragraph(M, 609, 'Muon updates block matrices using momentum and a five-step polynomial orthogonalization. AdamW handles the token and value embeddings, output head and residual or mixing groups. The configured base matrix rate is 0.02. The schedule warms up for 40 steps, holds steady and decays over the last 65% to 5% of each initial rate.', half, 10.55, 14.5)
sub(right, 585, 'Validation and checkpointing')
paragraph(right, 609, 'Every 250 steps and at completion, the run evaluated 41.94M token positions. The terminal checkpoint records 0.719038 BPB after 5,568 updates, or 5,838,471,168 processed positions. The model tensors, run metadata and rank-local optimizer states were saved for reuse. Earlier loss telemetry is unavailable.', half, 10.55, 14.5)
foot(('Training loop', source+'scripts/base_train.py'), ('Muon and AdamW', source+'jarvisnt/optim.py'), ('BPB evaluator', source+'jarvisnt/loss_eval.py'))
c.showPage()

# 08 / Distributed training
page(8, 'Distributed GPU training', 'Training')
heading('One node, four H100s', 'Four NVIDIA H100 80 GB HBM3 GPUs process different token rows and reconstruct the same updated model after every optimizer step.')
label(M, 195, 'DATA PARALLEL REPLICAS WITH SHARDED OPTIMIZER STATE')
node(M, 209, S, 27, 'Packed rows distributed by rank')
gap = 12
gw = (S-3*gap)/4
for i in range(4):
    x = M+i*(gw+gap)
    mid = x + gw/2
    arrow(mid, 238, mid, 252)
    node(x, 256, gw, 45, f'H100 · rank {i}', '16 × 2048', shade=navy, active=True)
    arrow(mid, 303, mid, 319)
node(M, 322, S, 26, 'Accumulate eight microbatches per rank')
arrow(M+S/2, 351, M+S/2, 366)
node(M, 369, S, 27, 'Average gradients, update shards, then all-gather weights')
caption(420, 'FIG. 10', '16 × 2,048 × 4 × 8 = 1,048,576 tokens per update. NCCL reduce-scatters large gradients and all-reduces small groups through PyTorch.')
line(M, 456, R, 456, rule)
sub(M, 481, 'Recorded run measurements')
base_rate = statistics.median(row['tokens_per_second'] for row in logs['train']['base'].values())
chat_rate = statistics.median(row['tokens_per_second'] for step, row in logs['train']['chat'].items() if int(step)>10)
for i, (name, b, s) in enumerate([
    ('Optimizer-loop time', f'{base["loop_state"]["total_training_time"]/60:.2f} min', '19.00 min'),
    ('Median aggregate throughput', f'{base_rate/1000:.1f}k tok/s', f'{chat_rate/1000:.1f}k tok/s'),
    ('Peak GPU allocation (logged rank)', *[f'{value/1024:.2f} GiB' for value in logs['peak_allocated_mib']]),
    ('GPU-hours (4 × loop hours)', f'{4*base["loop_state"]["total_training_time"]/3600:.2f}', f'{4*19/60:.2f}')
]):
    if i == 0:
        label(R-109, 505, 'PRETRAIN', s=8, align='right')
        label(R, 505, 'CHAT SFT', s=8, align='right')
    y = 527+i*22
    line(M, y+6, R, y+6, rule)
    txt(M, y, name, 'medium', 10.2, body)
    txt(R-109, y, b, 'mono', 9.8, ink, align='right')
    txt(R, y, s, 'mono', 9.8, ink, align='right')
paragraph(M, 624, 'Throughput counts packed positions in the base tail and available SFT steps after step 10. Loop time omits startup and evaluation. The logs provide allocation figures and an MFU proxy. Hardware utilization and actual rental cost are unavailable.', size=10.15, leading=14.2)
sub(M, 676, 'Compute and memory trade-offs')
paragraph(M, 698, 'The run used BF16 activations, eligible tensorwise FP8 linears and sharded optimizer state. Each weight file is 4.23 GB. The current estimator counts 6 FLOPs per matmul weight per token plus window-capped attention.', size=10.1, leading=13.1)
equation(M, 742, 'Current estimate  ≈2.79 × 10¹⁹ FLOPs      Archived counter  2.31 × 10¹⁸ FLOPs', 10.05)
paragraph(M, 761, 'The retained log does not explain the discrepancy. Both figures are software estimates.', size=9.3, leading=12, color=muted)
foot(('Distributed optimizer', source+'jarvisnt/optim.py'), ('Launch recipe', source+'runs/speedrun.sh'), ('FLOPs estimator', source+'jarvisnt/gpt.py'))
c.showPage()

# 09 / Supervised fine-tuning
page(9, 'Supervised fine-tuning', 'Post-training')
heading('Turning completion into dialogue', 'I initialized chat SFT from base step 5,568, reused optimizer buffers, reset learning rates and saved the final chat checkpoint at step 467.')
col_left, col_right = M+108, M+308
label(col_left, 195, 'BASE PRETRAINING', s=8.3)
label(col_right, 195, 'CHAT SUPERVISION', s=8.3)
for i, (key, old, new) in enumerate([
    ('Input', 'BOS-delimited documents', 'Role-delimited conversations'),
    ('Loss targets', 'Next token at each position', 'Assistant text, calls and ending'),
    ('Initialization', 'Randomly initialized weights', 'Base weights + optimizer buffers'),
    ('Validation', 'Held-out ClimbMix shard', 'Held-out mixed chat splits'),
]):
    y = 218 + i*23
    line(M, y+6, R, y+6, rule)
    txt(M, y, key, 'bold', 9.7, ink)
    txt(col_left, y, old, 'body', 9.6, body)
    txt(col_right, y, new, 'body', 9.6, body)
caption(318, 'FIG. 11', 'The same language-model loss now ignores user tokens, assistant start markers, tool outputs and padding. System text is merged into the first user turn.')
line(M, 352, R, 352, rule)
sub(M, 379, 'The conversation mixture')
paragraph(M, 402, f'The run logged {logs["chat_training_rows"]:,} training rows after mixing SmolTalk train, MMLU auxiliary train (×3), GSM8K train (×4), and my identity (164 × 8) and personality (534 × 4) conversations. My local JSONL files targeted names, tone and persona.', half, 10.35, 14.1)
sample = evidence['datasets']['example']
label(M, 502, sample['id'].upper(), s=8)
paragraph(M, 521, f'User  “{sample["messages"][0]["content"]}”\nAssistant  “{sample["messages"][1]["content"]}”', half, 10.3, 14.3)
sub(right, 379, 'Chat training and validation')
label(right, 399, 'SMOOTHED LOSS · NATS / TOKEN', s=7.1)
plot(right+34, 408, half-46, 48, series('chat', 'loss'), (0, 467, .7, 1.4), [],
     [(.8, '0.8'), (1.1, '1.1'), (1.4, '1.4')], blue)
label(right, 479, 'VALIDATION · 0.4419 TO 0.2730 BPB', s=7.1)
plot(right+34, 488, half-46, 47, series('chat','validation'), (0, 467, .25, .45),
     [(0,'0'),(200,'200'),(400,'400'),(467,'467')],
     [(.25,'0.25'),(.35,'0.35'),(.45,'0.45')], markers=True)
paragraph(right, 566, 'Optimizer steps. Validation uses SmolTalk test, 5,200 MMLU test and 420 GSM8K test items.', half, 9.4, 11.8, muted)
line(M, 584, R, 584, rule)
sub(M, 608, 'Same prompt, two local checkpoints')
gravity_base = json.loads((d / 'probes/base-gravity.json').read_text())
gravity_chat = json.loads((d / 'probes/chat-gravity.json').read_text())
txt(M, 630, f'“{gravity_base["prompt"]}”', 'medium', 11.4, body)
for x, name, probe in [(M, 'BASE · 5568', gravity_base), (right, 'CHAT · 467', gravity_chat)]:
    label(x, 652, name, s=8.2)
    paragraph(x, 672, '“'+probe['response'].strip()+' […]”', half, 10.2, 13.5)
paragraph(M, 752, 'Greedy CPU decoding, 32-token cap. Base uses BOS + plain text. Chat uses assistant-turn formatting.', size=9.2, leading=12, color=muted)
foot(('SFT runner', source+'scripts/chat_sft.py'), ('Custom conversations', repo+'/tree/main/sft_dataset'), ('Conversation formatting', source+'jarvisnt/tokenizer.py'))
c.showPage()

# 10 / Evaluation
page(10, 'Evaluation and experimental results', 'Evaluation')
heading('What the model learned', 'Held-out likelihood, task accuracy and manual generations answer different questions about the same training run.')
sub(M, 195, 'Base model · step 5,568')
sub(right, 195, 'Chat model · step 467')
label(M, 216, 'SELECTED CORE ACCURACY', s=7.8)
label(right, 216, 'CHAT TASK ACCURACY', s=7.8)

def score_row(x, y, name, value, detail, color):
    txt(x, y, name, 'medium', 10.2, body)
    txt(x+half, y, f'{value:.1%}  {detail}', 'mono', 8.15, ink, align='right')
    rect(x, y+7, half, 6, '#E2EBEB')
    if value:
        rect(x, y+7, half * value, 6, color)


for i, (caption_text, key, context) in enumerate([
    ('ARC-Easy', 'arc_easy', '10-shot'),
    ('HellaSwag', 'hellaswag_zeroshot', '0-shot'),
    ('SQuAD', 'squad', '10-shot'),
    ('CoQA', 'coqa', '0-shot'),
    ('Repeat Copy Logic', 'bigbench_repeat_copy_logic', '10-shot'),
]):
    score_row(M, 239+i*31, caption_text, logs['base_metrics'][key]['accuracy'], context, blue)
for i, (name, result) in enumerate(logs['chat_metrics'].items()):
    correct, count = result['correct'], result['count']
    score_row(right, 239+i*31, name, correct/count, f'{correct:,}/{count:,}', teal)
caption(389, 'FIG. 12', 'Bars express raw accuracy on a 0–100% scale. Base uses nanochat’s completion harness. Chat uses role-formatted prompts, next-token choice scoring or one greedy generation per item.')
line(M, 424, R, 424, rule)
sub(M, 450, 'Interpreting the evaluations')
p = paragraph(M, 473, f'The standalone base sweep reports CORE {logs["base_metrics"]["CORE"]["centered"]:.4f} and {logs["base_standalone_bpb"]["validation"]:.6f} validation BPB. The in-run evaluator reports CORE {logs["base_in_run_core"]:.4f} with a 500-item/task cap and {base["val_bpb"]:.6f} BPB. Chat reports ChatCORE {logs["chatcore"]:.4f} and {chat["val_bpb"]:.4f} BPB on assistant targets from a different validation mixture.', size=10.55, leading=14.1)
paragraph(M, p+8, 'MMLU and GSM8K use separate training and test splits, but chat BPB includes test subsets that overlap the benchmark pool. The ClimbMix run had no documented exact or near-duplicate contamination audit. GSM8K and HumanEval each cover only 24 items here. Reported accuracy is specific to these protocols.', size=10.55, leading=14.1)
line(M, 604, R, 604, rule)
sub(M, 631, 'A correct answer can still introduce errors')
mongolia = json.loads((d / 'probes/chat-mongolia.json').read_text())
excerpt = mongolia['response'].split('. It is')[0]+'. It is'+mongolia['response'].split('. It is')[1].split('. ')[0]+'.'
paragraph(M, 656, '“'+excerpt+'”', half, 10.35, 14.3)
paragraph(M, 721, 'Local greedy probe, chat step 467. The capital is correct. The Gobi Desert claim is false.', half, 9.7, 13.3, muted)
paragraph(right, 656, f'A separate CLI trace lost track of the correction “i ate 4 of them.” The model replied, “{logs["chat_cli_arithmetic_response"]}”', half, 10.35, 14.3)
paragraph(right, 721, 'Chat step 467. The reply carries over an incorrect total and computes the subtraction incorrectly.', half, 9.7, 13.3, muted)
foot(('Base evaluator', source+'scripts/base_eval.py'), ('Chat evaluator', source+'scripts/chat_eval.py'), ('Benchmark task adapters', repo+'/tree/main/tasks'))
c.showPage()

# 11 / Serving
page(11, 'Inference and production deployment', 'Serving')
heading('From weights to a web response', 'The engine prefills from the prompt, then decodes one step at a time. The web application sends each turn to a serverless GPU worker.')
label(M, 193, 'AUTOREGRESSIVE DECODING')
flow(210, ['Prompt', 'Tokenizer', 'Transformer', 'Logits', 'Select token', 'Decode text'])
x_in, x_out = M+211, M+386
line(x_out, 239, x_out, 268, teal)
arrow(x_out, 268, x_in, 268)
arrow(x_in, 268, x_in, 240)
txt((x_in+x_out)/2, 261, 'Append token · extend KV cache', 'mono', 8.05, teal, align='center')
paragraph(M, 296, 'Prefill computes each layer’s keys and values for the prompt. Decode projects the latest token and reads cached K/V for the earlier tokens. Sampling uses softmax(logits / temperature) over the top k candidates. The web defaults are 0.6 and k = 50.', size=10.45, leading=14)
equation(M, 352, 'Cache bytes = 2 × layers × batch × cached tokens × KV heads × head dim × bytes', 10.7)
paragraph(M, 371, 'At batch 1 and 2,048 positions, the BF16 cache tensors total 288 MiB. Local layers read a shorter prefix while this implementation allocates a common capacity for each layer.', size=10.1, leading=13.4)
line(M, 404, R, 404, rule)
label(M, 431, 'PRODUCTION REQUEST PATH')
flow(445, ['Browser', 'Next.js API', 'RunPod worker', 'd24 SFT 467', 'JSON response'])
paragraph(M, 493, 'The Docker worker downloads a private Hugging Face snapshot and loads the checkpoint once. Warm requests reuse the model. A cold request can wait for scheduling, artifact retrieval and initialization. Keeping workers warm trades idle GPU charges for lower startup latency.', size=10.2, leading=13.7)
photo(M, 551, 299, 155, 'deployed-chat.png', height_fraction=.815)
link(M, 723, 'Deployed Vercel interface', demo, s=9.5)
paragraph(M, 741, 'Live landing screen. Outputs on pages 09–10 are local.', w=305, size=8.9, leading=11.6, color=muted)
side = M+316
p = paragraph(side, 555, 'The service keeps three previous exchanges. It caps conversation tokens at 2,048 before appending the assistant marker. The proxy handles worker and timeout errors.', R-side, 10, 13.2)
p = paragraph(side, p+8, 'The local suite passed 66 tests and skipped 14 that require CUDA or FA3. Controlled service latency and throughput were unavailable.', R-side, 10, 13.2)
foot(('Generation engine', source+'jarvisnt/engine.py'), ('API proxy', source+'web/app/api/chat/route.ts'), ('RunPod worker', source+'runpod_worker/handler.py'))
c.showPage()

# 12 / Closing
page(12, 'Contributions, limitations and future research', 'Reflection')
heading('What training taught me', 'A model is a chain of engineering decisions. I could see the consequences at every stage, from packing text to handling a cold request.')
line(M, 184, R, 184, rule)
sub(M, 211, 'My work')
work_span = (S-24)/2
for idx, (name, text) in enumerate([
    ('Model adaptation', 'Configured the d24 decoder and kept the upstream architecture traceable.'),
    ('Tokenizer and data', 'Trained the BPE tokenizer and wrote identity and personality JSONL data.'),
    ('Distributed training', 'Ran four ranks, accumulated gradients and retained checkpoint state.'),
    ('Experimental evaluation', 'Ran base and chat suites and inspected manual failure cases.'),
    ('Supervised fine-tuning', 'Integrated the local conversations and trained the chat and custom variants.'),
    ('Inference engineering', 'Added local HTTP inference and bounded conversational history.'),
    ('Full-stack development', 'Built the Next.js chat interface and server-side API proxy.'),
    ('Production deployment', 'Implemented a containerized RunPod worker and checkpoint loading path.'),
]):
    x = M if idx%2 == 0 else right
    y = 240 + idx//2*55
    txt(x, y, name, 'bold', 10.7, ink)
    paragraph(x, y+16, text, work_span, 9.75, 12.6)
line(M, 445, R, 445, rule)
sub(M, 473, 'Limits I observed')
paragraph(M, 497, 'The model’s 5.84B-token budget and 2,048-token training context constrain what I can study with this run. Factual confabulation and arithmetic or dialogue errors persist after SFT. The benchmark coverage is uneven. A sleeping worker adds startup delay, while an always-warm worker adds idle cost.', half, 10.25, 14)
sub(right, 473, 'Research I would do next')
paragraph(right, 497, 'I would first decontaminate an evaluation set and measure consistency across paraphrases. Then I would ablate the local/full pattern under equal token budgets and profile quantized decoding on fixed hardware. For post-training, I would compare more carefully curated conversations and report changes per task.', half, 10.25, 14)
rect(M, 610, S, 119, pale)
label(M+15, 634, 'JARVISN’T D24')
txt(M+15, 654, '1.384B parameters  /  24 layers  /  2,048 context  /  32,768 vocabulary', 'medium', 10.8, ink)
txt(M+15, 675, 'PyTorch · RustBPE · tiktoken · NCCL · Docker · Hugging Face · RunPod · Next.js', 'body', 9.9, body)
paragraph(M+15, 696, 'Andrej Karpathy’s nanochat supplied the model, tokenizer integration, training, evaluation and generation foundation. Jarvisn’t builds on those implementations and the work cited below.', S-30, 9.6, 12.4)
links = [
    ('Source code', repo), ('Live application', demo), ('Personal portfolio', personal), ('Email', mail),
]
for i, (name, url) in enumerate(links):
    link(M+i*S/4, 754, name, url, s=10.2)
foot(('nanochat', upstream), ('Transformer', 'https://arxiv.org/abs/1706.03762'),
     ('RMSNorm', 'https://arxiv.org/abs/1910.07467'), ('RoPE', 'https://arxiv.org/abs/2104.09864'),
     ('FlashAttention-3', 'https://arxiv.org/abs/2407.08608'))
c.showPage()
c.save()
