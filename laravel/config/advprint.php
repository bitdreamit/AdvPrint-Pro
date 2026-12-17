<?php

/*
 * AdvPrint Pro - Laravel configuration.
 *
 * Copy this file to <your-app>/config/advprint.php, then put the real
 * values in your .env:
 *
 *   ADVPRINT_HUB_URL=http://enterpchub:9235      # the CENTER PC
 *   ADVPRINT_HUB_TOKEN=xxxxxxxxxxxxxxxx          # hub console > Token chip
 *   ADVPRINT_PRINTER_LABEL="ZDesigner ZD230-203dpi ZPL"
 *   ADVPRINT_PRINTER_RECEIPT="HP Laser 103 107 108"
 *
 * The hub token is a SECRET: keep it on the SERVER (this config) - never
 * embed it in public page HTML. The browser JS helper (advprint.js) gets
 * the values from Blade <meta> tags injected by YOUR server, so the page
 * never hardcodes anything.
 */

return [

    /*
    |--------------------------------------------------------------
    | The hub base URL (no trailing slash)
    |--------------------------------------------------------------
    | The CENTER PC that runs `python advprint.py serve`. From the
    | Laravel server you can use the hostname (enterpchub) or the IP;
    | from BROWSER JS the address must be reachable from the OPERATOR
    | PC too (use the IP or a DNS name, never localhost).
    */
    'hub_url' => env('ADVPRINT_HUB_URL', 'http://127.0.0.1:9235'),

    /*
    |--------------------------------------------------------------
    | The hub pairing token (console > Token chip, or
    | GET http://127.0.0.1:9235/api/local-token on the hub PC)
    |--------------------------------------------------------------
    */
    'token' => env('ADVPRINT_HUB_TOKEN', ''),

    /*
    |--------------------------------------------------------------
    | Default printers
    |--------------------------------------------------------------
    */
    'printer_label' => env('ADVPRINT_PRINTER_LABEL', 'ZDesigner ZD230-203dpi ZPL'),
    'printer_receipt' => env('ADVPRINT_PRINTER_RECEIPT', 'HP Laser 103 107 108'),

    /*
    |--------------------------------------------------------------
    | HTTP timeout (seconds) for the hub calls
    |--------------------------------------------------------------
    */
    'timeout' => (int) env('ADVPRINT_TIMEOUT', 8),

    /*
    |--------------------------------------------------------------
    | Browser printing
    |--------------------------------------------------------------
    | 'direct'  - the page JS talks to the hub itself (instant, needs
    |             the hub to allow your site origin: console > Settings
    |             > Allowed origins, or the empty list = allow all).
    | 'server'  - the page calls YOUR Laravel routes and the controller
    |             forwards to the hub (works everywhere, one extra hop).
    */
    'browser_mode' => env('ADVPRINT_BROWSER_MODE', 'direct'),
];
