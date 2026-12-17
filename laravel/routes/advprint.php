<?php

/*
 * AdvPrint Pro - Laravel routes.
 *
 * Copy the folder contents to <your-app>/routes/ and include from
 * routes/web.php (Laravel 10/11 style):
 *
 *   // routes/web.php  (top of file)
 *   require __DIR__ . '/advprint.php';
 *
 * Then restart `php artisan serve` / your web server and every button
 * below works from ANY page of the lab app.
 */

use App\Http\Controllers\AdvPrintController;
use Illuminate\Support\Facades\Route;

Route::prefix('lab/print')->group(function () {

    // what can the hub print on? (JSON)
    Route::get('printers', [AdvPrintController::class, 'printers']);

    // ONE or MANY labels, printed immediately:
    //   POST /lab/print/label  {tubes:[{name,age,barcode,code},...]}
    Route::post('label', [AdvPrintController::class, 'label']);

    // receipt PDF + ZPL label AT THE SAME TIME (multipart):
    //   POST /lab/print/receipt-and-label  pdf=<file>&tubes=[...]
    Route::post('receipt-and-label', [AdvPrintController::class, 'receiptAndLabel']);

    // THE ONE-URL FLOW - an <a href> / button / QR prints the label:
    //   GET /lab/print/label/2612141003-2H/redirect?name=Rakib+Hasan&age=45y&code=2H
    Route::get('label/{tube}/redirect', [AdvPrintController::class, 'labelRedirect'])
        ->where('tube', '[A-Za-z0-9._-]+');

    // the raw .zpl file the hub can pull itself:
    //   GET /lab/print/label/2612141003-2H.zpl?name=...&code=...
    //   -> then hit hub /print/zpl?url=<that address>
    Route::get('label/{tube}.zpl', [AdvPrintController::class, 'zplFile'])
        ->where('tube', '[A-Za-z0-9._-]+');
    Route::get('label/{tube}/file', [AdvPrintController::class, 'zplFile'])
        ->where('tube', '[A-Za-z0-9._-]+');
});
