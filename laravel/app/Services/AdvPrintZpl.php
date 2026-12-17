<?php

/*
 * AdvPrint Pro - the ZPL label builder.
 *
 * ONE place that turns tube data into a ZPL II label (^XA...^XZ) for the
 * ZDesigner ZD230-203dpi ZPL. The layout mirrors the labels the lab
 * preview page already prints:
 *   - patient name, top-left, 26 dots
 *   - age + gender, top-right, 20 dots
 *   - Code-128 barcode of the barcode value (e.g. 2612141003-2H), 70 dots
 *   - tube / test code, bottom, 30 dots
 *
 * 203 dpi => 8 dots per mm; ^PW399 x ^LL203 = a 50 x 25 mm label.
 *
 * SECURITY: every dynamic value goes through zplEscape() - ZPL control
 * characters (^, ~ and the format-prefix \) coming from user data can
 * never inject printer commands.
 */

namespace App\Services;

class AdvPrintZpl
{
    /** ZPL label dimensions for a 203 dpi 50x25 mm label. */
    private const WIDTH = 399;   // ^PW
    private const HEIGHT = 203;  // ^LL

    /**
     * Escape a dynamic value for a ^FD field.
     * ^FD data ends at ^FS (or ^XZ), so ^ and ~ and \ must be neutralized.
     */
    public static function zplEscape(?string $value): string
    {
        $value = str_replace("\r\n", ' ', (string) $value);
        $value = str_replace(["\r", "\n"], ' ', $value);
        return str_replace(['\\', '^', '~'], ['\\\\', '\^', '\~'], $value);
    }

    /**
     * One label for one sample tube.
     *
     * $tube accepts whatever the lab flow has:
     *   [
     *     'name'    => 'Rakib Hasan',        // patient name
     *     'age'     => '45y Y M',            // age + gender (top right)
     *     'barcode' => '2612141003-2H',      // Code-128 content
     *     'code'    => '2H',                 // tube / test code (bottom)
     *     'title'   => 'Sample label',       // optional job title
     *   ]
     */
    public static function tube(array $tube): string
    {
        $name = self::zplEscape($tube['name'] ?? $tube['patient'] ?? '');
        $age = self::zplEscape($tube['age'] ?? '');
        $barcode = self::zplEscape($tube['barcode'] ?? $tube['id'] ?? '');
        $code = self::zplEscape($tube['code'] ?? $tube['tube'] ?? '');

        $z = [];
        $z[] = '^XA';
        $z[] = '^PW' . self::WIDTH;
        $z[] = '^LL' . self::HEIGHT;
        $z[] = '^LS0';
        $z[] = '^CF0,26';
        $z[] = '^FO30,30^FD' . $name . '^FS';
        if ($age !== '') {
            $z[] = '^CF0,20';
            $z[] = '^FO320,30^FD' . $age . '^FS';
        }
        $z[] = '^FO30,58^BCN,70,N,N,N';
        $z[] = '^FD' . $barcode . '^FS';
        $z[] = '^CF0,30';
        $z[] = '^FO80,132^FD' . $code . '^FS';
        $z[] = '^XZ';

        return implode("\r\n", $z) . "\r\n";
    }

    /**
     * MANY labels from MANY tubes. Returns an ARRAY of ZPL strings -
     * one job per tube, so the hub history shows every tube separately
     * and a failed tube can be reprinted alone.
     *
     * (If you prefer ONE spool job with all labels, join them:
     *  implode('', $labels) - the printer still prints every label.)
     */
    public static function many(array $tubes): array
    {
        $labels = [];
        foreach ($tubes as $tube) {
            if (is_array($tube)) {
                $labels[] = self::tube($tube);
            }
        }
        return $labels;
    }

    /** The job title the hub history should show for a tube. */
    public static function title(array $tube): string
    {
        return (string) ($tube['title'] ?? 'Sample label');
    }
}
