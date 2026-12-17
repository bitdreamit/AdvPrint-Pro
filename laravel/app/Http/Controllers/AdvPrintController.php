<?php

/*
 * AdvPrint Pro - the Laravel print controller.
 *
 * Copy to <your-app>/app/Http/Controllers/AdvPrintController.php and
 * register the routes from routes/advprint.php. Every method talks to
 * the CENTER hub (enterpchub) with the X-AdvPrint-Token header - the
 * token stays on the server.
 *
 * Endpoints (after Route::prefix('lab/print')):
 *   POST /lab/print/label                  one or MANY tubes -> ZPL jobs
 *   POST /lab/print/receipt-and-label      PDF receipt + ZPL label at
 *                                          the SAME TIME (/print/combo)
 *   GET  /lab/print/label/{tube}/redirect  one-click: browser opens the
 *                                          hub URL and the label prints
 *   GET  /lab/print/label/{tube}.zpl       serves the raw .zpl text for
 *                                          GET /print/zpl?url=...
 *   GET  /lab/print/printers               hub printer list passthrough
 */

namespace App\Http\Controllers;

use App\Services\AdvPrintZpl;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Http;

class AdvPrintController extends Controller
{
    /* ------------------------------------------------------------
     * hub() - the shared Http client (base URL + token header)
     * ---------------------------------------------------------- */
    private function hub()
    {
        return Http::baseUrl(rtrim((string) config('advprint.hub_url'), '/'))
            ->withHeaders(['X-AdvPrint-Token' => (string) config('advprint.token')])
            ->timeout((int) config('advprint.timeout', 8));
    }

    /* ------------------------------------------------------------
     * GET /lab/print/printers - what can this hub print on?
     * ---------------------------------------------------------- */
    public function printers()
    {
        $res = $this->hub()->get('/printers');
        return response()->json($res->json() ?? ['ok' => false], $res->status());
    }

    /* ------------------------------------------------------------
     * POST /lab/print/label - print ONE or MANY ZPL labels NOW.
     *
     * Body (JSON):
     *   { "tubes": [ {"name":"Rakib Hasan","age":"45y Y M",
     *                 "barcode":"2612141003-2H","code":"2H"}, ... ],
     *     "printer": "ZDesigner ZD230-203dpi ZPL",   // optional
     *     "copies": 1 }                               // optional
     *
     * One hub job PER tube (each tube reprints alone later), every job
     * queue:false = prints IMMEDIATELY, in its own thread.
     * ---------------------------------------------------------- */
    public function label(Request $r)
    {
        $tubes = $r->input('tubes');
        if (!is_array($tubes) || !$tubes) {
            // single-tube shortcut: POST the tube fields directly
            $tubes = [$r->only(['name', 'patient', 'age', 'barcode', 'id', 'code', 'tube', 'title'])];
        }
        $printer = (string) ($r->input('printer') ?: config('advprint.printer_label'));
        $copies = max(1, min(50, (int) $r->input('copies', 1)));

        $results = [];
        foreach (AdvPrintZpl::many($tubes) as $i => $zpl) {
            $res = $this->hub()->asJson()->post('/print', [
                'text' => $zpl,
                'lang' => 'zpl',
                'queue' => false,                    // print immediately
                'title' => AdvPrintZpl::title($tubes[$i]),
                'printer' => $printer,
                'copies' => $copies,
                'source' => 'laravel',
            ]);
            $results[] = $res->json() ?? ['ok' => false, 'error' => 'hub unreachable'];
        }

        $ok = count(array_filter($results, fn ($x) => !empty($x['ok'])));
        return response()->json([
            'ok' => $ok === count($results),
            'submitted' => $ok,
            'total' => count($results),
            'jobs' => $results,
        ]);
    }

    /* ------------------------------------------------------------
     * POST /lab/print/receipt-and-label - THE SAME-TIME COMBO.
     *
     * The lab receipt PDF goes to the laser while the sample label
     * goes to the Zebra - ONE request to the hub's /print/combo, both
     * jobs print AT THE SAME TIME (each in its own thread).
     *
     * multipart form:
     *   pdf          = the receipt PDF file (or pdf_url = a URL)
     *   printer      = receipt printer   (optional, default from config)
     *   tubes        = JSON array of tube fields for the label(s)
     *   label_printer= the Zebra        (optional, default from config)
     * ---------------------------------------------------------- */
    public function receiptAndLabel(Request $r)
    {
        $tubes = $r->json('tubes') ?? $r->input('tubes');
        if (is_string($tubes)) {
            $tubes = json_decode($tubes, true);
        }
        if (!is_array($tubes) || !$tubes) {
            return response()->json([
                'ok' => false,
                'error' => 'send at least one tube: tubes=[{name,age,barcode,code}, ...]',
            ], 400);
        }
        $tubes = array_slice($tubes, 0, 10);          // sane cap per receipt

        $receiptPrinter = (string) ($r->input('printer') ?: config('advprint.printer_receipt'));
        $labelPrinter = (string) ($r->input('label_printer') ?: config('advprint.printer_label'));

        // ---- ONE hub request: receipt PDF + first tube's label ----
        // (extra tubes ride as their own immediate /print jobs)
        $labels = AdvPrintZpl::many($tubes);
        $first = array_shift($labels);

        $combo = $this->hub()->asMultipart()->post('/print/combo', array_values(array_filter([
            ['name' => 'printer', 'contents' => $receiptPrinter],
            ['name' => 'title', 'contents' => 'Lab receipt'],
            ['name' => 'label_printer', 'contents' => $labelPrinter],
            ['name' => 'label_text', 'contents' => $first],
            $r->hasFile('pdf')
                ? ['name' => 'pdf', 'contents' => fopen($r->file('pdf')->getRealPath(), 'rb'),
                   'filename' => 'receipt.pdf', 'headers' => ['Content-Type' => 'application/pdf']]
                : ($r->filled('pdf_url')
                    ? ['name' => 'pdf_url', 'contents' => (string) $r->input('pdf_url')]
                    : null),
        ])));

        $out = $combo->json() ?? ['ok' => false, 'error' => 'hub unreachable'];

        // any EXTRA tubes print right away as their own jobs
        foreach ($labels as $i => $zpl) {
            $this->hub()->asJson()->post('/print', [
                'text' => $zpl,
                'lang' => 'zpl',
                'queue' => false,
                'title' => AdvPrintZpl::title($tubes[$i + 1]),
                'printer' => $labelPrinter,
                'source' => 'laravel',
            ]);
        }

        return response()->json($out, $combo->status());
    }

    /* ------------------------------------------------------------
     * GET /lab/print/label/{tube}/redirect - THE ONE-URL FLOW.
     *
     * Any <a href> / button / QR code points HERE; Laravel 302s the
     * browser to the hub's GET /print/zpl with the token in the query
     * (the hub accepts the token on every GET - browsers cannot send
     * headers). One URL hit = one label printed.
     * ---------------------------------------------------------- */
    public function labelRedirect(Request $r, string $tube)
    {
        $data = $this->tubeData($r, $tube);
        $zpl = AdvPrintZpl::tube($data);
        $hub = rtrim((string) config('advprint.hub_url'), '/');

        $qs = http_build_query([
            'text' => $zpl,
            'lang' => 'zpl',
            'queue' => 'false',
            'title' => AdvPrintZpl::title($data),
            'printer' => $r->query('printer', config('advprint.printer_label')),
            'token' => config('advprint.token'),
        ]);

        return redirect()->away($hub . '/print/zpl?' . $qs);
    }

    /* ------------------------------------------------------------
     * GET /lab/print/label/{tube}.zpl - the .zpl FILE for ?url=.
     *
     * text/plain payload; the hub downloads it when you hit
     *   /print/zpl?url=http://rmcp.glbchamber.com/lab/print/label/123.zpl
     * This keeps LONG labels out of the URL and lets the hub pull the
     * label itself (SSRF-guarded, redirects re-checked).
     * ---------------------------------------------------------- */
    public function zplFile(Request $r, string $tube)
    {
        $data = $this->tubeData($r, $tube);
        $zpl = AdvPrintZpl::tube($data);

        return response($zpl, 200)
            ->header('Content-Type', 'text/plain; charset=utf-8')
            ->header('Content-Disposition', 'inline; filename="label-' . $tube . '.zpl"');
    }

    /* ------------------------------------------------------------
     * shared: build the tube data from the route + query/request
     * (real deployments: load the tube from the DB by $tube id here)
     * ---------------------------------------------------------- */
    private function tubeData(Request $r, string $tube): array
    {
        $src = $r->query() ?: $r->all();
        return [
            'name' => (string) ($src['name'] ?? 'Patient'),
            'age' => (string) ($src['age'] ?? ''),
            'barcode' => (string) ($src['barcode'] ?? $tube),
            'code' => (string) ($src['code'] ?? $tube),
            'title' => (string) ($src['title'] ?? 'Sample label'),
        ];
    }
}
