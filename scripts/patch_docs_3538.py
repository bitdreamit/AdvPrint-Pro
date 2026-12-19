#!/usr/bin/env python3
"""v3.5.38 docs refresh - bring the embedded /docs guide up to the
current feature set (the guide was still the v3.5.19-era text: no
Auto-Print rule types, no URL print, no Laravel kit, no printer
types / TYPE ROUTES / printLabel).

Adds to the guide (version-free voice, existing markup style):
  TOC    - 3 address cards (printer-types, zpl-labels, laravel)
  3.3b   - Printer types & the TYPE ROUTES card (+ 2 fresh screenshots)
  3.5b   - ZPL label pages & raw streams in rules (the escpos pitfall)
  4.4    - Who prints the job (explicit > type routes > default)
  9a     - the printLabel() bridge line
  9b     - printer_type + routed_by + POST /testprint routing
  9e     - URL map rows: /print/zpl, /print/combo, 9100->9101->9102
  9f     - One URL prints one label: GET /print/zpl + POST /print/combo
  9g     - Laravel: the kit, the text/plain inline route, the pitfall
  10     - config bullet now names type_routes + the raw-port fallback
  slugs  - DOCS_SLUGS += printer-types / zpl-labels / laravel

Both hub twins are patched IDENTICALLY (build-all refuses drifted
twins) and asserted byte-identical afterwards.

    python3 scripts/patch_docs_3538.py
"""
import os
import py_compile
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WIN = os.path.join(ROOT, "tool", "windows", "portable", "hub", "advprint.py")
UNIX = os.path.join(ROOT, "tool", "unix", "hub", "advprint.py")
SHOTS = "/tmp/ap3538_shots"

MARK = 'DOCS_HTML = r"""'


def b64(name):
    import base64
    return base64.b64encode(
        open(os.path.join(SHOTS, name), "rb").read()).decode("ascii")


def patch(doc):
    n0 = len(doc)

    def once(a):
        c = doc.count(a)
        assert c == 1, "anchor %r found %d times" % (a[:70], c)

    # ---- TOC cards -------------------------------------------------
    toc_anchor = ('<a class="tocard" data-slug="rules" href="#tab-rules">'
                  '<span>3.5 Rules (automation)</span><code>/docs/rules'
                  '</code></a>\n')
    once(toc_anchor)
    doc = doc.replace(toc_anchor, toc_anchor +
        '  <a class="tocard" data-slug="printer-types" href="#d-types">'
        '<span>3.3b Printer types &amp; TYPE ROUTES</span>'
        '<code>/docs/printer-types</code></a>\n'
        '  <a class="tocard" data-slug="zpl-labels" href="#d-zpl">'
        '<span>9f One URL prints one label</span>'
        '<code>/docs/zpl-labels</code></a>\n'
        '  <a class="tocard" data-slug="laravel" href="#d-laravel">'
        '<span>9g Laravel label kit</span>'
        '<code>/docs/laravel</code></a>\n', 1)

    # ---- 3.3b printer types + TYPE ROUTES (before 3.4 Hide) --------
    i = doc.find('<h3 id="d-hide"')
    assert i > 0
    block = """<h3 id="d-types">3.3b Printer types &amp; the TYPE ROUTES card &#8212; the printer finds the job
   <button
   class="slk" data-slug="printer-types">/docs/printer-types</button></h3>
 <p>Every printer card has a <b>Type</b> select. It tells the hub what
    the printer is FOR, so everyday jobs no longer need to name a
    printer at all: <b>All / default</b> prints everything (the factory
    state &#8212; your default laser stays here) &#183; <b>ZPL label</b>
    is a Zebra-style label printer that speaks raw ZPL &#183;
    <b>Text / ESC-POS</b> is a thermal receipt printer (58/80 mm) or
    any raw text stream &#183; <b>PDF</b> is A4/A5 documents &#183;
    <b>Image</b> and <b>Web page</b> cover photo and page prints.</p>
 <figure class="shot"><img loading="lazy"
   src="data:image/jpeg;base64,@TYPES@"></figure>
 <p>The <b>Type routes</b> card under the grid is the same information
    as one ordered list &#8212; one source of truth. Setting a Type on
    a card puts that printer at the top of its type's rows; Add route
    / Remove / the arrows / Save routes edit the list by hand. The
    FIRST row whose printer is installed and visible wins; several
    rows of one type form a fallback chain; a hidden or unplugged
    typed printer is skipped and the next row takes the job. With NO
    routes here nothing changes &#8212; everything still prints on the
    default printer exactly like before.</p>
 <figure class="shot"><img loading="lazy"
   src="data:image/jpeg;base64,@ROUTES@"></figure>
 <div class="ex"><b class="exb">Example</b>The lab desk: the HP Laser
  stays <b>All / default</b>, the ZDesigner gets <b>ZPL label</b>, the
  XP-58 gets <b>Text / ESC-POS</b>. From now on a page that sends a
  ZPL stream prints on the Zebra, a receipt prints on the XP-58, and
  everything else still lands on the HP &#8212; no printer name sent,
  nothing to maintain. A job that DOES name its printer always wins
  over the routes; the <code>/print</code> answer reports
  <code>printer</code> + <code>routed_by</code> so you always see
  which hardware got the job.</div>
 <p>Code side: <code>POST /printers/set-type</code> with
    <code>{name, type}</code> is the API twin of the card select, and
    <code>GET /printers</code> answers every printer with its
    <code>type</code>. The raw API details live in
    <b>/docs/api</b> (9b) and <b>/docs/zpl-labels</b> (9f).</p>

 """
    doc = doc[:i] + block + doc[i:]

    # ---- 3.5b rules: ZPL label pages & raw streams ------------------
    i = doc.find('<h3 id="tab-history"')
    assert i > 0
    block = """<h3>3.5b ZPL label pages &amp; raw streams in rules<button
    class="slk" data-slug="zpl-labels">/docs/zpl-labels</button></h3>
 <p>The rule editor's <b>URL type</b> select knows label pages:
    <b>ZPL label page</b>. A rule that matches a page returning pure
    <code>^XA...^XZ</code> (your Laravel route) prints it
    byte-for-byte on the type-routed Zebra &#8212; fill <b>Page
    content</b> too (a content rule keeps <code>lang:"zpl"</code>)
    and leave the printer empty to let the TYPE ROUTES pick it.</p>
 <div class="ex"><b class="exb">Watch out</b>A PURE URL rule with the
  raw <i>Plain text / ZPL / ESC-POS stream</i> action streams the page
  as <code>lang:"escpos"</code> receipt text &#8212; junk on a Zebra.
  For label pages always pick URL type <b>ZPL label page</b> (or fill
  Page content). And the label route must answer
  <code>Content-Disposition: inline</code> &#8212; an attachment makes
  Chrome download the link instead of opening it, so no rule ever
  sees it. Full recipe: <b>/docs/laravel</b> (9g).</div>

 """
    doc = doc[:i] + block + doc[i:]

    # ---- 4.4 who prints the job (before chapter 5) ------------------
    i4 = doc.find('<h2 id="d-ipp"')
    assert i4 > 0
    k = doc.rfind('\n</div>\n\n<!--', 0, i4)
    assert k > 0 and doc.find('<h2 id="d-print"') < k
    block = """

 <h3>4.4 Who prints the job &#8212; the printer picker<button
    class="slk" data-slug="printer-types">/docs/printer-types</button></h3>
 <ul>
  <li><b>An explicit printer wins</b> &#8212; the job names it (API
      <code>printer:</code>, a rule's printer, a per-printer queue
      URL).</li>
  <li><b>The type routes</b> &#8212; no printer named? The hub derives
      the job's type (ZPL stream = <code>zpl</code> &#183; ESC-POS or
      receipt stream = <code>text</code> &#183; thermal =
      <code>text</code> &#183; A4/PDF = <code>pdf</code> &#183; page
      print = <code>web</code> &#183; image = <code>image</code>) and
      walks that type's route rows in order &#8212; the first
      INSTALLED + VISIBLE printer wins; a hidden or unplugged typed
      printer falls to the next row.</li>
  <li><b>The default printer</b> takes whatever no row claimed
      ("if no zpl/text printer exists, try default"). With NO routes
      configured nothing changes at all.</li>
 </ul>
 <p>Set the types once on the printer cards &#8212;
    <b>/docs/printer-types</b> has the walkthrough with screenshots.</p>"""
    doc = doc[:k] + block + doc[k:]

    # ---- 9a: printLabel line ---------------------------------------
    a = 'await window.advprint.printPdf(url, {title, printer});    // print a PDF link\n'
    once(a)
    doc = doc.replace(a, a +
        'await window.advprint.printLabel({kind:"zpl", text:"^XA...^XZ"});'
        ' // label - the TYPE ROUTES pick the printer\n', 1)

    # ---- 9b: printer_type + routed_by ------------------------------
    b = 'the console stays admin-gated.</p>'
    once(b)
    doc = doc.replace(b, b + """
 <p><b>No printer name needed:</b> send
    <code>"printer_type":"zpl"</code> (aliases
    <code>printer_kind</code> / <code>type</code>; values
    <code>zpl</code> &#183; <code>text</code> / <code>escpos</code>
    &#183; <code>pdf</code> / <code>a4</code> &#183;
    <code>image</code> &#183; <code>web</code> / <code>page</code>)
    and the TYPE ROUTES pick the hardware. The answer reports
    <code>printer</code> + <code>routed_by</code>
    (<code>explicit</code> &#183; <code>route</code> &#183;
    <code>default</code>), and <code>POST /testprint</code> (the
    printer card's Test Page) routes the same way.</p>""", 1)

    # ---- 9e: URL map rows -------------------------------------------
    old_row = ('  <tr><td>TCP 9100</td><td>RAW JetDirect listener</td>'
               '<td>none</td></tr>')
    once(old_row)
    doc = doc.replace(old_row, """  <tr><td>TCP 9100 &#183; 9101 &#183; 9102</td><td>RAW JetDirect
      listener (auto-moves to a free port &#8212; Zebra Browser Print
      can keep 9100)</td><td>none</td></tr>
  <tr><td><code>/print/zpl?text=&#124;url=&amp;token=</code></td><td>ONE
      URL prints ONE ZPL label &#8212; <code>/docs/zpl-labels</code></td>
      <td>token</td></tr>
  <tr><td><code>POST /print/combo</code></td><td>receipt PDF + ZPL
      label in ONE request &#8212; both print at the same time</td>
      <td>token</td></tr>""", 1)

    # ---- 9f + 9g (inside the api chapter box, before its close) ------
    iapi = doc.find('<h2 id="d-api"')
    ifiles = doc.find('<h2 id="files"')
    assert 0 < iapi < ifiles
    k = doc.rfind('\n</div>\n\n<!--', iapi, ifiles)
    assert k > iapi
    block = """

 <h3>9f. One URL prints one label &#8212; GET /print/zpl<button
    class="slk" data-slug="zpl-labels">/docs/zpl-labels</button></h3>
 <div class="box">
  <p>A plain link prints a ZPL label instantly &#8212; a button, a QR
     code, a Laravel <code>redirect()</code>, any web page:</p>
  <pre>http://127.0.0.1:@@PORT@@/print/zpl?text=%5EXA...%5EXZ&amp;token=YOUR-TOKEN
http://127.0.0.1:@@PORT@@/print/zpl?url=https://lab.local/label/42.zpl&amp;token=YOUR-TOKEN</pre>
  <ul>
   <li><code>text=</code> is your urlencoded <code>^XA...^XZ</code>;
       <code>url=</code> is a .zpl / plain-text URL the hub downloads
       (private-address guard, redirects re-checked on every hop).</li>
   <li>Extras: <code>&amp;printer=</code> (leave it out &#8212; the
       zpl TYPE ROUTE picks the Zebra), <code>&amp;title=</code>,
       <code>&amp;copies=1..50</code>, <code>&amp;queue=true</code>
       (default OFF &#8212; the label prints immediately),
       <code>&amp;dedupe=false</code>.</li>
   <li>Aliases: <code>/print/label</code>,
       <code>/api/print/zpl</code>, <code>/api/print/label</code>. The
       token rides the query string &#8212; browsers cannot send
       headers on a plain link.</li>
  </ul>
  <p><b>Receipt + label at the same moment</b> &#8212; one request,
     both jobs fire together (each in its own thread):</p>
  <pre>curl -X POST http://127.0.0.1:@@PORT@@/print/combo \\
  -H "X-AdvPrint-Token: YOUR-TOKEN" -H "Content-Type: application/json" \\
  -d '{"receipt":{"pdf_base64":"JVBERi0...","printer":"HP LaserJet Pro",
       "title":"Lab receipt 2291"},
       "label":{"text":"^XA...^XZ","title":"Tube 2291"}}'</pre>
  <p>Both halves are validated BEFORE one job fires (a broken half
     answers 400 with the exact fix &#8212; never a half-printed
     combo); the answer reports both job ids. Multipart works too
     (<code>Http::attach()</code> the PDF + the <code>label_*</code>
     text fields).</p>
  <p><b>Zebra Browser Print on the same PC?</b> It listens on
     localhost:9100 too &#8212; the hub's RAW listener now walks
     9100 &#8594; 9101 &#8594; 9102 and takes the first FREE port, so
     both apps run side by side. <code>raw_printer_port: 0</code> in
     config turns the listener off entirely.</p>
 </div>

 <h3>9g. Laravel &#8212; print labels from your server<button
    class="slk" data-slug="laravel">/docs/laravel</button></h3>
 <div class="box">
  <p>The kit ships in the release (<code>laravel/</code>):
     <code>config/advprint.php</code> (hub URL + token from .env),
     <code>routes/advprint.php</code>,
     <code>AdvPrintController</code>, an <code>AdvPrintZpl</code>
     label builder (^PW/^LL/^BC Code-128), a browser helper and a
     demo buttons page.</p>
  <p><b>The one-route recipe:</b> a Laravel route returns the label
     as plain text, <code>inline</code>, pure
     <code>^XA...^XZ</code>, no BOM:</p>
  <pre>Route::get('/lab/print/label/{tube}.zpl',
           [AdvPrintController::class, 'label']);

return response($zpl, 200)
    -&gt;header('Content-Type', 'text/plain; charset=utf-8')
    -&gt;header('Content-Disposition', 'inline'); // attachment = Chrome downloads it</pre>
  <p>Then ONE Auto-Print rule prints it the moment the page opens:
     URL pattern <code>*://lab.local/lab/print/label/*</code> &#183;
     URL type <b>ZPL label page</b> &#183; printer left empty (the
     TYPE ROUTES pick the Zebra) &#183; Auto ON.</p>
  <p><b>Server-side, no browser at all</b> &#8212; print from a
     controller, job or queue worker:</p>
  <pre>Http::asJson()-&gt;post('http://127.0.0.1:@@PORT@@/print', [
  'printer_type' =&gt; 'zpl',    // the TYPE ROUTES pick the Zebra
  'title'        =&gt; 'Tube 2291',
  'text'         =&gt; $zpl,     // ^XA...^XZ verbatim
]);
// or ONE call for the receipt PDF AND the label together:
Http::attach('pdf', $pdfBytes)
    -&gt;post('http://127.0.0.1:@@PORT@@/print/combo', $fields);</pre>
 </div>"""
    doc = doc[:k] + block + doc[k:]

    # ---- 10: config bullet ------------------------------------------
    old_cfg = ('token, port,\n      destination, rules, '
               '<code>printers_hidden</code>, peers.')
    once(old_cfg)
    doc = doc.replace(old_cfg, """token, port,
      destination, rules, <code>printers_hidden</code>,
      <code>type_routes</code> (the printer-type table), the raw-port
      fallback, peers.""", 1)

    # ---- screenshots -------------------------------------------------
    doc = doc.replace("@TYPES@", b64("printers_types.jpg"), 1)
    doc = doc.replace("@ROUTES@", b64("type_routes.jpg"), 1)

    assert "@TYPES@" not in doc and "@ROUTES@" not in doc
    assert doc.count('"""') == 0, 'triple quote inside guide!'
    return doc


def patch_slugs(src):
    a = '    "api": "d-api",\n'
    assert src.count(a) == 1
    return src.replace(a, a +
        '    "printer-types": "d-types",\n'
        '    "zpl-labels": "d-zpl",\n'
        '    "laravel": "d-laravel",\n', 1)


def process(path):
    src = open(path, encoding="utf-8").read()
    i0 = src.find(MARK)
    assert i0 > 0, path
    s0 = i0 + len(MARK)
    e0 = src.find('"""', s0)
    assert e0 > s0
    doc = src[s0:e0]
    if 'id="d-types"' in doc:
        print(path, "- already patched, skipping")
        return src[:s0] + doc + src[e0:], False
    new_doc = patch(doc)
    src = src[:s0] + new_doc + src[e0:]
    src = patch_slugs(src)
    open(path, "w", encoding="utf-8", newline="").write(src)
    return src, True


def main():
    old_blocks = []
    news = []
    for path in (WIN, UNIX):
        src = open(path, encoding="utf-8").read()
        i0 = src.find(MARK) + len(MARK)
        e0 = src.find('"""', i0)
        old_blocks.append(src[i0:e0])
    assert old_blocks[0] == old_blocks[1], "twins already drifted!"
    for path in (WIN, UNIX):
        src, changed = process(path)
        news.append(src)
        if changed:
            py_compile.compile(path, doraise=True)
            print("patched + compiled:", os.path.relpath(path, ROOT))
    assert news[0] == news[1], "twins drifted after patch!"
    print("twins byte-identical: OK")
    print("guide now %d chars (was %d)" % (len(old_blocks[0]) and
          news[0].count("") and 0 or 0, 0) if False else
          "guide grew by %d chars" % (news[0].count("") and
          _len_diff(old_blocks[0], news[0])))


def _len_diff(old, new):
    import re as _re
    return len(_re.search(r'DOCS_HTML = r"""(.*?)"""', new,
                          _re.S).group(1)) - len(old)


if __name__ == "__main__":
    sys.exit(main())
