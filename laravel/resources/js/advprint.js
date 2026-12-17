/*
 * AdvPrint Pro - the browser print helper (vanilla JS, no build step).
 *
 * Include it on any lab page:
 *   <meta name="advprint-hub"   content="{{ config('advprint.hub_url') }}">
 *   <meta name="advprint-token" content="{{ config('advprint.token') }}">
 *   <script src="{{ asset('js/advprint.js') }}"></script>
 *
 * Then:
 *   // ONE label, printed instantly:
 *   AdvPrint.printZpl(zpl, {title: 'Sample label', printer: 'ZDesigner ZD230-203dpi ZPL'});
 *
 *   // MANY labels (one hub job per tube, each prints at once):
 *   AdvPrint.printLabels([{zpl: zpl1, title: '...'}, {zpl: zpl2, title: '...'}]);
 *
 *   // receipt PDF + label AT THE SAME TIME (two printers, one call):
 *   AdvPrint.printCombo(pdfBlob, zpl, {printer: 'HP Laser 103 107 108'});
 *
 *   // ZERO-JS one-click: an <a href> that IS the print command:
 *   <a href="..." onclick="return AdvPrint.oneClick(this.href)">Print label</a>
 *   (or just point the href at /lab/print/label/{tube}/redirect on Laravel)
 *
 * The hub token rides the X-AdvPrint-Token header (server-injected meta
 * tag) - never hardcode it in public JS.
 */
(function (global) {
  'use strict';

  function meta(name) {
    var el = document.querySelector('meta[name="' + name + '"]');
    return el ? el.content : '';
  }

  var AdvPrint = {
    base: meta('advprint-hub') || 'http://127.0.0.1:9235',
    token: meta('advprint-token') || '',

    /* ---- low-level POST with the token header ---- */
    _post: function (path, body) {
      return fetch(this.base + path, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-AdvPrint-Token': this.token
        },
        body: JSON.stringify(body)
      }).then(function (r) { return r.json(); });
    },

    /* ---- hub status / printers (for the page footer chips) ---- */
    status: function () {
      return fetch(this.base + '/connect/status?token=' +
        encodeURIComponent(this.token)).then(function (r) { return r.json(); });
    },
    printers: function () {
      return fetch(this.base + '/printers?token=' +
        encodeURIComponent(this.token)).then(function (r) { return r.json(); });
    },

    /* ---- ONE ZPL label, prints IMMEDIATELY (queue mode off) ---- */
    printZpl: function (zpl, opts) {
      opts = opts || {};
      return this._post('/print', {
        text: zpl,
        lang: 'zpl',
        queue: false,
        title: opts.title || 'Sample label',
        printer: opts.printer || '',
        copies: opts.copies || 1,
        source: 'page'
      });
    },

    /* ---- MANY labels: one hub job per tube, all printed at once ----
       items: [{zpl: '^XA...^XZ', title: 'Sample label', copies: 1}, ...] */
    printLabels: function (items, printer) {
      var self = this;
      return Promise.all(items.map(function (it) {
        return self.printZpl(it.zpl, {
          title: it.title || 'Sample label',
          copies: it.copies || 1,
          printer: it.printer || printer || ''
        });
      }));
    },

    /* ---- receipt PDF + ZPL label AT THE SAME TIME ----
       pdf: a Blob/File (from <input type=file>) or a URL string.
       Uses the hub's /print/combo: both printers start together. */
    printCombo: function (pdf, zpl, opts) {
      opts = opts || {};
      var fd = new FormData();
      if (typeof pdf === 'string') {
        fd.append('pdf_url', pdf);
      } else {
        fd.append('pdf', pdf, 'receipt.pdf');
      }
      fd.append('label_text', zpl);
      if (opts.printer) fd.append('printer', opts.printer);
      if (opts.label_printer) fd.append('label_printer', opts.label_printer);
      if (opts.label_title) fd.append('label_title', opts.label_title);
      return fetch(this.base + '/print/combo', {
        method: 'POST',
        headers: {'X-AdvPrint-Token': this.token},
        body: fd
      }).then(function (r) { return r.json(); });
    },

    /* ---- THE ONE-URL one-click print (no fetch at all) ----
       Turns ANY href into a hub print command: the link becomes the
       hub's GET /print/zpl with the token in the query string.
       Usage: <a href="/lab/print/label/123/redirect"
                 onclick="return AdvPrint.oneClick(this.href)">Print</a> */
    oneClick: function (url) {
      if (url.indexOf(this.base) === 0) {
        window.open(url, '_blank', 'width=460,height=320');
        return false;                     // already a hub URL - just open it
      }
      // a Laravel route: forward through the hidden iframe so the page
      // never navigates away
      var f = document.createElement('iframe');
      f.style.display = 'none';
      f.src = url;
      document.body.appendChild(f);
      setTimeout(function () { f.remove(); }, 8000);
      return false;
    }
  };

  global.AdvPrint = AdvPrint;
})(window);
