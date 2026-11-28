#!/usr/bin/env python3
"""v3.5.18 follow-up - the OS-connection illustrations for the /docs
CONNECT walkthrough.

The real hub screenshots (printer URL chip, IPP QR dialog) come from
shoot_v3518.py. The OS dialogs cannot be photographed inside this build
sandbox, so each platform gets a CLEAN ILLUSTRATED DIALOG - the exact
screen the user sees, simplified, with the control to click ringed in
red and numbered to match the guide steps. The guide captions label
them "(illustrated dialog)" so nobody mistakes them for vendor art.

Highlight technique: the control to press is wrapped in an inline
<div class="hl"> that draws its own ring + step number as CHILDREN, so
the callout always sits exactly on the control (no hand-measured
coordinates).

Output: /tmp/ap3518_shots/{win11_add,win11_ipp,win10_ipp,mac_add,
ubuntu_add,android_print,ios_airprint}.png
"""
import os
import sys

OUT = "/tmp/ap3518_shots"

BASE_CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{background:#eef2f7;font-family:'Segoe UI','DejaVu Sans',Arial,sans-serif}
.stage{position:relative;overflow:hidden}
.hl{position:relative;display:inline-block}
.hl .ring{position:absolute;inset:-5px;border:3px solid #ef4444;
         border-radius:10px;box-shadow:0 0 0 5px rgba(239,68,68,.13);
         pointer-events:none}
.hl .bn{position:absolute;top:-14px;right:-14px;width:26px;height:26px;
        background:#ef4444;color:#fff;border-radius:999px;
        font:800 14px/26px Arial;text-align:center;
        box-shadow:0 2px 6px rgba(0,0,0,.35);z-index:9}
.cap{position:absolute;left:0;right:0;bottom:0;background:rgba(15,23,42,.92);
     color:#e2e8f0;font:600 15px/1.4 'Segoe UI','DejaVu Sans',Arial;
     padding:10px 18px;text-align:center}
.cap b{color:#93c5fd}
"""

def hl(n, inner, cls=""):
    return ("<span class='hl %s'><span class='ring'></span>"
            "<span class='bn'>%s</span>%s</span>" % (cls, n, inner))


def stage(inner, w, h, cap):
    return ("<div class='stage' style='width:%dpx;height:%dpx'>%s"
            "<div class='cap'>%s</div></div>" % (w, h, inner, cap))

WIN11_ADD = """
<div style="position:absolute;inset:0 0 46px 0;background:#f3f3f3">
 <div style="position:absolute;top:0;left:0;right:0;height:40px;background:#f9f9f9;
   display:flex;align-items:center;padding:0 14px;gap:10px">
   <span style="font:800 15px Arial;color:#1d4ed8">&#9664;</span>
   <span style="font:600 14px 'Segoe UI','DejaVu Sans';color:#111">Bluetooth &amp; devices &#8250; Printers &amp; scanners</span>
 </div>
 <div style="padding:64px 40px 0">
  <div style="font:700 24px 'Segoe UI','DejaVu Sans';color:#111">Printers &amp; scanners</div>
  <div style="font:400 13px 'Segoe UI','DejaVu Sans';color:#555;margin-top:6px">
    Add a printer or scanner</div>
  <div style="margin-top:16px;background:#fff;border:1px solid #e2e8f0;border-radius:8px;
    padding:18px 20px;display:flex;align-items:center;gap:16px;width:660px">
    <div style="width:38px;height:38px;border:2px dashed #94a3b8;border-radius:8px"></div>
    <div style="flex:1">
      <div style="font:600 14px 'Segoe UI','DejaVu Sans';color:#333">
        Searching for printers and scanners&#8230;</div>
      <div style="font:400 12px 'Segoe UI','DejaVu Sans';color:#777;margin-top:3px">
        <i>AdvPrint Pro (the hub PC) appears here by itself while
        AirPrint / mDNS discovery is ON</i></div>
    </div>
    <span style="background:#1d4ed8;color:#fff;font:600 13.5px 'Segoe UI','DejaVu Sans';
      padding:8px 20px;border-radius:6px">Add device</span>
  </div>
  <div style="margin-top:22px;width:660px;background:#fff;
    border:1px solid #e2e8f0;border-radius:8px;padding:14px 20px">
    <div style="font:600 13.5px 'Segoe UI','DejaVu Sans';color:#333">
      The printer that I want isn&#8217;t listed</div>
  </div>
  <div style="margin-top:26px">
    """ + hl("4", "<span style='display:inline-block;background:#fff;border:1px solid #e2e8f0;border-radius:8px;"
               "padding:11px 26px;font:600 13.5px 'Segoe UI','DejaVu Sans';color:#333;width:150px;text-align:center'>Add manually</span>") + """
  </div>
 </div>
</div>
"""

WIN11_IPP = """
<div style="position:absolute;inset:0 0 46px 0;background:#f3f3f3">
 <div style="position:absolute;top:0;left:0;right:0;height:40px;background:#f9f9f9;
   display:flex;align-items:center;padding:0 14px;gap:10px">
   <span style="font:600 14px 'Segoe UI','DejaVu Sans';color:#111">Add a printer</span>
   <span style="font:400 12px 'Segoe UI','DejaVu Sans';color:#888;margin-left:auto">Step 2 of 2</span>
 </div>
 <div style="padding:62px 40px 0">
  <div style="font:700 20px 'Segoe UI','DejaVu Sans';color:#111">
    Type the printer information</div>
  <div style="font:400 12.5px 'Segoe UI','DejaVu Sans';color:#555;margin:6px 0 18px">
    Choose the device type and paste the hub&#8217;s printer URL</div>
  <div style="width:700px;background:#fff;border:1px solid #e2e8f0;border-radius:8px;padding:18px 22px">
    <div style="display:flex;align-items:center;gap:10px;margin-bottom:18px">
      <div style="width:150px;font:600 13.5px 'Segoe UI','DejaVu Sans';color:#333">Device type:</div>
      """ + hl("6", "<span style='display:inline-flex;justify-content:space-between;width:280px;border:1px solid #cbd5e1;border-radius:6px;"
                "padding:8px 12px;font:600 13.5px 'Segoe UI','DejaVu Sans';color:#111;background:#fff'>"
                "<b>IPP Device</b><span style='color:#64748b'>&#9662;</span></span>") + """
    </div>
    <div style="display:flex;align-items:center;gap:10px;margin-bottom:14px">
      <div style="width:150px;font:600 13.5px 'Segoe UI','DejaVu Sans';color:#333">Address:</div>
      """ + hl("6", "<span style='display:inline-block;width:430px;border:2px solid #1d4ed8;border-radius:6px;padding:9px 12px;"
                "font:600 13.5px Consolas,'DejaVu Sans Mono',monospace;color:#0f172a;background:#eff6ff'>"
                "http://192.168.1.10:9235/ipp/print</span>") + """
    </div>
    <div style="display:flex;align-items:flex-start;gap:10px">
      <div style="width:150px"></div>
      <div style="font:400 12px 'Segoe UI','DejaVu Sans';color:#555">
        &#10003; Query the printer and automatically select the driver to use</div>
    </div>
  </div>
  <div style="margin-top:20px;display:flex;gap:10px">
    <span style="background:#fff;border:1px solid #cbd5e1;border-radius:6px;padding:8px 22px;
      font:600 13.5px 'Segoe UI','DejaVu Sans';color:#333">Back</span>
    <span style="background:#1d4ed8;color:#fff;border-radius:6px;padding:8px 26px;
      font:600 13.5px 'Segoe UI','DejaVu Sans'">Next</span>
  </div>
  <div style="margin-top:18px;font:400 12px 'Segoe UI','DejaVu Sans';color:#555;width:700px">
    Windows installs it with the built-in <b>Microsoft IPP Class Driver</b>
    &#8212; no download, no disk. Then: <b>Print a test page</b>.</div>
 </div>
</div>
"""

WIN10_IPP = """
<div style="position:absolute;inset:0 0 46px 0;background:#efefef">
 <div style="position:absolute;top:0;left:0;right:0;height:34px;background:#fff;border-bottom:1px solid #dcdcdc;
   display:flex;align-items:center;padding:0 14px">
   <span style="font:400 13.5px 'Segoe UI','DejaVu Sans';color:#111">Add Printer</span>
 </div>
 <div style="padding:56px 40px 0">
  <div style="width:660px;background:#fff;border:1px solid #dcdcdc;padding:16px 22px">
   <div style="font:400 12px 'Segoe UI','DejaVu Sans';color:#777;margin-bottom:12px">
     Choose a printer option:</div>
   <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px">
     <div style="width:15px;height:15px;border:1px solid #888;border-radius:999px"></div>
     <span style="font:400 13.5px 'Segoe UI','DejaVu Sans';color:#333">My printer is a little older. Make my computer searchable.</span>
   </div>
   <div style="display:inline-block">
     """ + hl("4", "<span style='display:flex;align-items:center;gap:10px;padding:9px 14px;background:#e8f0fe;border:2px solid #1d4ed8;border-radius:4px'>"
               "<span style='width:15px;height:15px;border:6px solid #1d4ed8;background:#fff;border-radius:999px'></span>"
               "<span style='font:600 13.5px 'Segoe UI','DejaVu Sans';color:#111'>Add a printer using an IP address or hostname</span></span>") + """
   </div>
   <div style="display:flex;align-items:center;gap:10px;margin-top:10px">
     <div style="width:15px;height:15px;border:1px solid #888;border-radius:999px"></div>
     <span style="font:400 13.5px 'Segoe UI','DejaVu Sans';color:#333">Add a Bluetooth, wireless or network discoverable printer</span>
   </div>
  </div>
  <div style="margin-top:22px;width:660px;background:#fff;border:1px solid #dcdcdc;padding:16px 22px">
   <div style="font:700 16px 'Segoe UI','DejaVu Sans';color:#111;margin-bottom:12px">
     Type the printer information</div>
   <div style="display:flex;align-items:center;gap:10px;margin-bottom:12px">
     <div style="width:130px;font:400 13px 'Segoe UI','DejaVu Sans';color:#333">Device type:</div>
     <span style="width:240px;border:1px solid #aaa;padding:6px 10px;font:600 13px 'Segoe UI','DejaVu Sans';color:#111;background:#fff">
       IPP Device &#9662;</span>
   </div>
   <div style="display:flex;align-items:center;gap:10px">
     <div style="width:130px;font:400 13px 'Segoe UI','DejaVu Sans';color:#333">Address:</div>
     """ + hl("5", "<span style='display:inline-block;width:420px;border:1px solid #1d4ed8;padding:7px 10px;"
               "font:600 13px Consolas,'DejaVu Sans Mono',monospace;color:#0f172a;background:#eff6ff'>"
               "http://192.168.1.10:9235/ipp/print</span>") + """
   </div>
  </div>
 </div>
</div>
"""

MAC_ADD = """
<div style="position:absolute;inset:0 0 46px 0;background:#ececec">
 <div style="position:absolute;top:0;left:0;right:0;height:42px;background:#e6e6e6;
   border-bottom:1px solid #d0d0d0;display:flex;align-items:center;padding:0 16px">
   <span style="font:700 14px 'Helvetica Neue','DejaVu Sans';color:#333">Add Printer</span>
 </div>
 <div style="position:absolute;top:42px;left:0;right:0;height:36px;background:#f1f1f1;
   border-bottom:1px solid #d0d0d0;display:flex;align-items:center;gap:26px;padding:0 20px">
   <span style="font:400 13px 'Helvetica Neue','DejaVu Sans';color:#666">Default</span>
   <span style="font:400 13px 'Helvetica Neue','DejaVu Sans';color:#666">Fax</span>
   <span style="background:#fff;border:1px solid #c9c9c9;border-bottom:0;border-radius:6px 6px 0 0;
     padding:5px 18px;font:600 13px 'Helvetica Neue','DejaVu Sans';color:#111">IP</span>
 </div>
 <div style="padding:92px 40px 0">
  <div style="width:680px;background:#fff;border:1px solid #d0d0d0;border-radius:10px;padding:20px 24px">
   <div style="display:flex;align-items:center;gap:12px;margin-bottom:15px">
     <div style="width:120px;font:600 13px 'Helvetica Neue','DejaVu Sans';color:#333;text-align:right">Protocol:</div>
     <span style="width:200px;border:1px solid #c9c9c9;border-radius:6px;padding:7px 12px;
       font:600 13px 'Helvetica Neue','DejaVu Sans';color:#111;background:#fff;display:inline-block">IPP &#9662;</span>
   </div>
   <div style="display:flex;align-items:center;gap:12px;margin-bottom:15px">
     <div style="width:120px;font:600 13px 'Helvetica Neue','DejaVu Sans';color:#333;text-align:right">Address:</div>
     """ + hl("4", "<span style='display:inline-block;width:300px;border:2px solid #1d4ed8;border-radius:6px;padding:8px 12px;"
               "font:600 13.5px Consolas,'DejaVu Sans Mono',monospace;color:#0f172a;background:#eff6ff'>"
               "192.168.1.10:9235</span>") + """
   </div>
   <div style="display:flex;align-items:center;gap:12px;margin-bottom:15px">
     <div style="width:120px;font:600 13px 'Helvetica Neue','DejaVu Sans';color:#333;text-align:right">Queue:</div>
     """ + hl("4", "<span style='display:inline-block;width:300px;border:2px solid #1d4ed8;border-radius:6px;padding:8px 12px;"
               "font:600 13.5px Consolas,'DejaVu Sans Mono',monospace;color:#0f172a;background:#eff6ff'>"
               "ipp/print</span>") + """
   </div>
   <div style="display:flex;align-items:center;gap:12px;margin-bottom:15px">
     <div style="width:120px;font:600 13px 'Helvetica Neue','DejaVu Sans';color:#333;text-align:right">Name:</div>
     <span style="width:300px;border:1px solid #c9c9c9;border-radius:6px;padding:8px 12px;
       font:400 13px 'Helvetica Neue','DejaVu Sans';color:#111;display:inline-block">Office hub</span>
   </div>
   <div style="display:flex;align-items:center;gap:12px">
     <div style="width:120px;font:600 13px 'Helvetica Neue','DejaVu Sans';color:#333;text-align:right">Use:</div>
     <span style="width:340px;border:1px solid #c9c9c9;border-radius:6px;padding:7px 12px;
       font:400 13px 'Helvetica Neue','DejaVu Sans';color:#111;display:inline-block">Generic PostScript Printer &#9662;</span>
   </div>
  </div>
  <div style="margin-top:18px;display:flex;justify-content:flex-end;width:680px;gap:10px">
    <span style="background:#fff;border:1px solid #c9c9c9;border-radius:6px;padding:6px 20px;
      font:600 13px 'Helvetica Neue','DejaVu Sans';color:#333">Cancel</span>
    <span style="background:#1d4ed8;color:#fff;border-radius:6px;padding:6px 26px;
      font:600 13px 'Helvetica Neue','DejaVu Sans'">Add</span>
  </div>
 </div>
</div>
"""

UBUNTU_ADD = """
<div style="position:absolute;inset:0 0 46px 0;background:#e8e8e8">
 <div style="position:absolute;top:0;left:0;right:0;height:44px;background:#2d2d2d;
   display:flex;align-items:center;padding:0 16px">
   <span style="font:700 15px 'DejaVu Sans';color:#eee">Printers &#8212; Add Printer</span>
   <span style="margin-left:auto;background:#3584e4;color:#fff;border-radius:6px;
     padding:5px 16px;font:600 12.5px 'DejaVu Sans'">Add</span>
 </div>
 <div style="padding:62px 40px 0">
  <div style="width:660px;background:#fff;border:1px solid #d5d5d5;border-radius:10px;padding:18px 22px">
   <div style="border:1px solid #c9c9c9;border-radius:6px;padding:8px 12px;margin-bottom:14px;
     font:400 13px 'DejaVu Sans';color:#888">Search for a printer&#8230;</div>
   <div style="border:1px solid #e0e0e0;border-radius:6px;overflow:hidden">
    <div style="display:flex;align-items:center;gap:12px;padding:11px 14px;border-bottom:1px solid #eee">
      <div style="width:26px;height:26px;background:#f1f5f9;border:1px solid #cbd5e1;border-radius:5px"></div>
      <div><div style="font:600 13px 'DejaVu Sans';color:#111">AdvPrint Pro</div>
        <div style="font:400 11.5px 'DejaVu Sans';color:#777">found on the network (mDNS) &#8212; select and press Add</div></div>
    </div>
    <div style="display:inline-block">
      """ + hl("2", "<span style='display:flex;align-items:center;gap:12px;padding:11px 16px;background:#eaf2fb'>"
                "<span style='width:26px;height:26px;background:#fff;border:1px solid #cbd5e1;border-radius:5px'></span>"
                "<span><span style='display:block;font:600 13px 'DejaVu Sans';color:#111'>Enter device URI</span>"
                "<span style='display:block;font:400 11.5px 'DejaVu Sans';color:#777'>manual connect &#8212; paste the address from the COPY chip</span></span></span>") + """
    </div>
   </div>
   <div style="margin-top:14px">
     <div style="font:600 12px 'DejaVu Sans';color:#555;margin-bottom:5px">Device URI:</div>
     """ + hl("2", "<span style='display:inline-block;border:2px solid #3584e4;border-radius:6px;padding:9px 12px;"
               "font:600 13.5px Consolas,'DejaVu Sans Mono',monospace;color:#0f172a;background:#f2f8fd'>"
               "ipp://192.168.1.10:9235/ipp/print</span>") + """
   </div>
   <div style="margin-top:14px;font:400 11.5px 'DejaVu Sans';color:#777">
     Continue &#8594; pick <b>Generic</b> / driverless &#8594; <b>Add</b>. CUPS users: the same URI in
     <b>http://localhost:631</b> &#8594; Administration &#8594; Add Printer.</div>
  </div>
 </div>
</div>
"""

ANDROID_PRINT = """
<div style="position:absolute;inset:0 0 46px 0;background:#eef2f7;display:flex;gap:34px;justify-content:center;padding-top:16px">
 <div style="width:360px;background:#fff;border-radius:22px;border:8px solid #1f2937;position:relative;height:600px">
  <div style="height:30px;background:#fff;display:flex;justify-content:center;align-items:center">
    <div style="width:90px;height:12px;background:#1f2937;border-radius:8px;margin-top:-2px"></div></div>
  <div style="background:#f5f5f5;padding:10px 16px;display:flex;align-items:center">
    <span style="font:600 13px 'DejaVu Sans';color:#333">&#9664; Settings</span>
    <span style="font:700 14px 'DejaVu Sans';color:#111;margin-left:14px">Printing</span></div>
  <div style="padding:14px 16px">
   <div style="background:#f5f5f5;border-radius:12px;padding:13px 16px;display:flex;align-items:center;gap:10px">
     <div style="flex:1"><div style="font:600 13.5px 'DejaVu Sans';color:#111">Default Print Service</div>
       <div style="font:400 11px 'DejaVu Sans';color:#777">finds network printers</div></div>
     <div style="position:relative;width:44px;height:24px;background:#1a73e8;border-radius:999px">
       <div style="position:absolute;right:2px;top:2px;width:20px;height:20px;background:#fff;border-radius:999px"></div></div>
   </div>
   <div style="margin-top:12px;background:#f5f5f5;border-radius:12px;padding:13px 16px">
     <div style="font:600 13.5px 'DejaVu Sans';color:#111">AdvPrint Pro</div>
     <div style="font:400 11px 'DejaVu Sans';color:#777">discovered &#8212; ready to print</div></div>
   <div style="margin-top:26px;background:#f5f5f5;border-radius:12px;padding:13px 16px;color:#888;
     font:400 12px 'DejaVu Sans'">More &#8942; &#8594; Add printer</div>
  </div>
  <div style="position:absolute;left:8px;right:8px;top:100px;height:78px;display:flex;justify-content:flex-end;align-items:flex-start">
    """ + hl("1", "<span style='display:inline-block;width:46px;height:24px;background:#1a73e8;border-radius:999px'></span>") + """
  </div>
 </div>
 <div style="width:360px;background:#fff;border-radius:22px;border:8px solid #1f2937;position:relative;height:600px">
  <div style="height:30px;background:#fff;display:flex;justify-content:center;align-items:center">
    <div style="width:90px;height:12px;background:#1f2937;border-radius:8px;margin-top:-2px"></div></div>
  <div style="background:#f5f5f5;padding:10px 16px">
    <span style="font:600 13px 'DejaVu Sans';color:#333">&#9664; Default Print Service</span>
    <span style="font:700 13.5px 'DejaVu Sans';color:#111;margin-left:8px">Add printer &#8212; by IP address</span></div>
  <div style="padding:16px">
   <div style="font:400 12px 'DejaVu Sans';color:#777;margin-bottom:6px">Host</div>
   """ + hl("3", "<span style='display:inline-block;width:312px;border:2px solid #1a73e8;border-radius:8px;padding:10px 12px;"
            "font:600 14px Consolas,'DejaVu Sans Mono',monospace;color:#0f172a;background:#e8f0fe'>"
            "192.168.1.10</span>") + """
   <div style="font:400 12px 'DejaVu Sans';color:#777;margin:14px 0 6px">Port</div>
   <div style="width:312px;border:2px solid #1a73e8;border-radius:8px;padding:10px 12px;
     font:600 14px Consolas,'DejaVu Sans Mono',monospace;color:#0f172a;background:#e8f0fe">631</div>
   <div style="font:400 12px 'DejaVu Sans';color:#777;margin:14px 0 6px">Path</div>
   <div style="width:312px;border:1px solid #dadce0;border-radius:8px;padding:10px 12px;
     font:600 14px Consolas,'DejaVu Sans Mono',monospace;color:#0f172a;background:#f8fafc">/ipp/print</div>
   <div style="margin-top:16px;background:#1a73e8;color:#fff;border-radius:8px;padding:10px 0;width:312px;
     text-align:center;font:600 13.5px 'DejaVu Sans'">Save printer</div>
   <div style="margin-top:14px;font:400 11px 'DejaVu Sans';color:#777;line-height:1.5;width:312px">
     or paste the whole URI from the hub&#8217;s QR tile:<br>
     <b style="font-family:Consolas,'DejaVu Sans Mono',monospace">ipp://192.168.1.10:631/ipp/print</b></div>
  </div>
 </div>
</div>
"""

IOS_AIRPRINT = """
<div style="position:absolute;inset:0 0 46px 0;background:#eef2f7;display:flex;gap:34px;justify-content:center;padding-top:16px">
 <div style="width:330px;background:#fff;border-radius:34px;border:8px solid #1f2937;position:relative;height:620px">
  <div style="height:28px;display:flex;justify-content:center"><div style="width:86px;height:12px;background:#1f2937;border-radius:8px;margin-top:-2px"></div></div>
  <div style="padding:8px 14px;display:flex;justify-content:space-between;font:600 12px 'Helvetica Neue','DejaVu Sans';color:#333">
    <span>9:41</span><span>Wi-Fi &#9679;&#9679;&#9679;</span></div>
  <div style="padding:10px 16px">
    <div style="font:700 17px 'Helvetica Neue','DejaVu Sans';color:#111;margin-bottom:8px">Patient report</div>
    <div style="height:230px;background:#f1f5f9;border:1px solid #e2e8f0;border-radius:10px"></div>
    <div style="margin-top:14px;font:600 13px 'Helvetica Neue','DejaVu Sans';color:#555">Share</div>
    <div style="margin-top:8px;background:#f2f2f7;border-radius:14px;padding:12px 14px">
      <div style="display:flex;align-items:center;gap:12px">
        <div style="width:34px;height:34px;background:#fff;border:1px solid #d1d1d6;border-radius:8px"></div>
        <div style="font:600 13.5px 'Helvetica Neue','DejaVu Sans';color:#111">&#8599; Share</div>
      </div>
    </div>
    <div style="margin-top:10px;width:120px">
      """ + hl("2", "<span style='display:block;background:#f2f2f7;border-radius:14px;padding:12px 18px;"
                "font:600 13.5px 'Helvetica Neue','DejaVu Sans';color:#111'>Print</span>") + """
    </div>
  </div>
 </div>
 <div style="width:330px;background:#fff;border-radius:34px;border:8px solid #1f2937;position:relative;height:620px">
  <div style="height:28px;display:flex;justify-content:center"><div style="width:86px;height:12px;background:#1f2937;border-radius:8px;margin-top:-2px"></div></div>
  <div style="padding:8px 14px;display:flex;justify-content:space-between;font:600 12px 'Helvetica Neue','DejaVu Sans';color:#333">
    <span>9:41</span><span>Wi-Fi &#9679;&#9679;&#9679;</span></div>
  <div style="padding:16px">
    <div style="font:700 16px 'Helvetica Neue','DejaVu Sans';color:#111;margin-bottom:12px">Print Options</div>
    <div style="display:flex;justify-content:space-between;font:400 13.5px 'Helvetica Neue','DejaVu Sans';color:#333;padding:9px 0;border-bottom:1px solid #ececf0">
      <span>Printer</span>
      """ + hl("3", "<span style='font-weight:700;color:#1d4ed8'>AdvPrint Pro</span>") + """
    </div>
    <div style="display:flex;justify-content:space-between;font:400 13.5px 'Helvetica Neue','DejaVu Sans';color:#333;padding:9px 0;border-bottom:1px solid #ececf0">
      <span>Copies</span><span>1</span></div>
    <div style="margin-top:22px;background:#1d4ed8;color:#fff;border-radius:10px;padding:11px 0;width:100%;
      text-align:center;font:600 14px 'Helvetica Neue','DejaVu Sans'">Print</div>
    <div style="margin-top:16px;font:400 11.5px 'Helvetica Neue','DejaVu Sans';color:#777;line-height:1.5">
      Appears BY ITSELF while the hub&#8217;s AirPrint / mDNS discovery is ON
      &#8212; same Wi-Fi, no address to type, nothing to install.</div>
  </div>
 </div>
</div>
"""

SHOTS = [
    ("win11_add", 920, 640, WIN11_ADD,
     "<b>Windows 11</b> &#183; steps 3&#8211;4: Settings &#8594; Bluetooth &amp; devices "
     "&#8594; Printers &amp; scanners &#8594; <b>Add device</b> (the hub appears while "
     "mDNS is on) or <b>Add manually</b> &#183; illustrated dialog"),
    ("win11_ipp", 920, 620, WIN11_IPP,
     "<b>Windows 11</b> &#183; step 6: <b>IPP Device</b> + paste the hub URL "
     "(the http:// form from the COPY chip) &#8594; Next &#8594; built-in "
     "Microsoft IPP Class Driver &#183; illustrated dialog"),
    ("win10_ipp", 920, 660, WIN10_IPP,
     "<b>Windows 10</b> &#183; steps 4&#8211;5: The printer that I want isn't listed "
     "&#8594; <b>Add a printer using an IP address</b> &#8594; IPP Device + the "
     "hub URL &#183; illustrated dialog"),
    ("mac_add", 920, 700, MAC_ADD,
     "<b>macOS</b> &#183; steps 3&#8211;4: Printers &amp; Scanners &#8594; Add Printer "
     "&#8594; <b>IP</b> tab &#8594; Protocol <b>IPP</b>, Address "
     "<b>192.168.1.10:9235</b>, Queue <b>ipp/print</b> &#183; illustrated dialog"),
    ("ubuntu_add", 920, 600, UBUNTU_ADD,
     "<b>Ubuntu / Linux</b> &#183; steps 1&#8211;2: Settings &#8594; Printers &#8594; "
     "Add Printer &#8594; the hub appears (mDNS) or <b>Enter device URI</b>: "
     "ipp://&#8230;/ipp/print &#183; illustrated dialog"),
    ("android_print", 900, 680, ANDROID_PRINT,
     "<b>Android</b> &#183; steps 1&#8211;3: Default Print Service <b>ON</b>, the hub "
     "appears in the print list, or &#8942; &#8594; Add printer &#8594; <b>Add by IP "
     "address</b> (host + port 631, or the full ipp:// URI) &#183; illustrated"),
    ("ios_airprint", 880, 700, IOS_AIRPRINT,
     "<b>iPhone / iPad</b> &#183; steps 2&#8211;3: Share &#8599; &#8594; <b>Print</b> &#8594; "
     "<b>AdvPrint Pro</b> appears by itself (AirPrint) &#8594; Print &#183; "
     "illustrated"),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": 1100, "height": 820},
                        device_scale_factor=2)
        for name, w, h, inner, cap in SHOTS:
            html = ("<html><head><meta charset='utf-8'><style>%s</style>"
                    "</head><body>%s</body></html>"
                    % (BASE_CSS, stage(inner, w, h, cap)))
            pg.set_content(html)
            pg.wait_for_timeout(120)
            el = pg.query_selector(".stage")
            path = os.path.join(OUT, name + ".png")
            el.screenshot(path=path)
            print(name, os.path.getsize(path))
        b.close()
    print("OS ILLUSTRATIONS DONE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
