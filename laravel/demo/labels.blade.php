{{-- AdvPrint Pro - demo print buttons (drop into any lab Blade page) --}}
{{-- Requires: the advprint.js helper + the two <meta> tags + the routes. --}}

<div class="advprint-demo" style="font-family:system-ui,sans-serif;max-width:640px">
  <h3 style="margin:4px 0">AdvPrint Pro - print buttons</h3>

  {{-- 1. ONE label, one click, zero page reload --}}
  <button id="ap-one" class="btn btn-primary">Print ONE label</button>

  {{-- 2. MANY labels (every selected tube gets its own instant job) --}}
  <button id="ap-many" class="btn">Print ALL selected labels</button>

  {{-- 3. Receipt PDF + label at the SAME time (two printers) --}}
  <form id="ap-combo-form" enctype="multipart/form-data" style="margin:8px 0">
    <input type="file" name="receipt" accept="application/pdf">
    <button id="ap-combo" class="btn" type="button">Print receipt + label together</button>
  </form>

  {{-- 4. The pure-URL flow: this IS a print command (also QR-able) --}}
  <a href="{{ url('/lab/print/label/2612141003-2H/redirect', ['name' => 'Rakib Hasan', 'age' => '45y Y M', 'code' => '2H']) }}"
     onclick="return AdvPrint.oneClick(this.href)">One-URL print (link = print)</a>

  <p id="ap-status" style="font-size:12px;color:#64748b">hub: checking...</p>
</div>

<script>
  // the label builder the real app uses - same layout as the preview page
  function tubeZpl(t) {
    return ['^XA', '^PW399', '^LL203', '^LS0', '^CF0,26',
            '^FO30,30^FD' + (t.name || '') + '^FS',
            '^CF0,20', '^FO320,30^FD' + (t.age || '') + '^FS',
            '^FO30,58^BCN,70,N,N,N', '^FD' + (t.barcode || '') + '^FS',
            '^CF0,30', '^FO80,132^FD' + (t.code || '') + '^FS', '^XZ'].join('\r\n') + '\r\n';
  }
  var TUBES = [
    {name: 'Rakib Hasan', age: '45y Y M', barcode: '2612141003-2H', code: '2H'},
    {name: 'Rakib Hasan', age: '45y Y M', barcode: '2612141003-R', code: 'R'}
  ];

  // hub status chip
  AdvPrint.status().then(function (s) {
    document.getElementById('ap-status').textContent =
      'hub: ' + (s.ok ? (s.hub_name + ' v' + s.hub_version + ' - connected') : 'offline');
  }).catch(function () {
    document.getElementById('ap-status').textContent = 'hub: offline';
  });

  // 1. ONE label
  document.getElementById('ap-one').onclick = function () {
    AdvPrint.printZpl(tubeZpl(TUBES[0]), {title: 'Sample label'})
      .then(function (r) { alert(r.ok ? 'printing - job #' + r.job_id : 'failed: ' + r.error); });
  };

  // 2. MANY labels
  document.getElementById('ap-many').onclick = function () {
    AdvPrint.printLabels(TUBES.map(function (t) {
      return {zpl: tubeZpl(t), title: 'Sample label'};
    })).then(function (rs) {
      alert('submitted ' + rs.filter(function (r) { return r.ok; }).length + '/' + rs.length);
    });
  };

  // 3. receipt + label at the same time
  document.getElementById('ap-combo').onclick = function () {
    var form = document.getElementById('ap-combo-form');
    var file = form.querySelector('input[type=file]').files[0];
    var pdf = file || '/lab/report/receipt.pdf';   // a Blob OR a pdf_url
    AdvPrint.printCombo(pdf, tubeZpl(TUBES[0]), {
      label_title: 'Sample label'
    }).then(function (r) {
      alert(r.ok ? 'receipt job #' + r.receipt.job_id + ' + label job #' +
            r.label.job_id + ' - both printing' : 'failed: ' + r.error);
    });
  };
</script>
