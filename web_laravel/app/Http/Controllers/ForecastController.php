<?php

namespace App\Http\Controllers;

use App\Models\SimulationLog;
use App\Services\AnalyticsService;
use Illuminate\Http\Request;

class ForecastController extends Controller
{
    protected $analytics;

    public function __construct(AnalyticsService $analytics)
    {
        $this->analytics = $analytics;
    }

    public function index(Request $request)
    {
        $forecast = $this->analytics->getForecast();
        $categories = array_keys($forecast['categories'] ?? []);
        
        $category = $request->input('category', $categories[0] ?? 'Nampan / Tray');
        if (!in_array($category, $categories)) {
            $category = $categories[0] ?? 'Nampan / Tray';
        }

        $safetyPct = (int) $request->input('safety_pct', 15);
        if ($safetyPct < 5) $safetyPct = 5;
        if ($safetyPct > 40) $safetyPct = 40;

        $promo = $request->boolean('promo');

        $result = $this->analytics->calculateForecast($category, $safetyPct, $promo);
        $simulationLogs = SimulationLog::where('module', 'forecast')->latest()->get();

        return view('forecast.index', compact(
            'forecast',
            'categories',
            'category',
            'safetyPct',
            'promo',
            'result',
            'simulationLogs'
        ));
    }

    public function exportCsv(Request $request)
    {
        $forecast = $this->analytics->getForecast();
        $categories = array_keys($forecast['categories'] ?? []);
        
        $category = $request->input('category', $categories[0] ?? 'Nampan / Tray');
        $safetyPct = (int) $request->input('safety_pct', 15);
        $promo = $request->boolean('promo');

        $result = $this->analytics->calculateForecast($category, $safetyPct, $promo);
        if (!$result) {
            abort(404, 'Data kategori tidak ditemukan.');
        }

        $filename = 'jadwal_restok_' . preg_replace('/[^a-zA-Z0-9]/', '_', $category) . '_' . date('Ymd_His') . '.csv';

        $headers = [
            'Content-Type' => 'text/csv',
            'Content-Disposition' => 'attachment; filename="' . $filename . '"',
        ];

        $callback = function() use ($result, $category, $safetyPct) {
            $file = fopen('php://output', 'w');
            // BOM for UTF-8 Excel
            fprintf($file, chr(0xEF).chr(0xBB).chr(0xBF));

            fputcsv($file, [
                'Minggu',
                'Tanggal',
                'Kategori',
                'Prediksi Dasar (Unit)',
                'Efek Promo +13% (Unit)',
                'Target Restok Bersih (Unit)',
                'Safety Stock Buffer (' . $safetyPct . '%)',
                'Target Restok Akhir (Unit)'
            ]);

            $totalBase = 0;
            $totalPromo = 0;
            $totalNet = 0;
            $totalSafety = 0;
            $totalRestock = 0;

            foreach ($result['weeks'] as $i => $week) {
                $weekNum = 'Minggu ' . ($i + 1);
                $date = $week['date'];
                $base = round($week['base'], 2);
                $promoAdd = round($week['promo_add'], 2);
                $net = round($week['adjusted'], 2);
                $safetyAlloc = round($net * ($safetyPct / 100), 2);
                $restockFinal = round($net + $safetyAlloc, 2);

                fputcsv($file, [
                    $weekNum,
                    $date,
                    $category,
                    $base,
                    $promoAdd,
                    $net,
                    $safetyAlloc,
                    $restockFinal
                ]);

                $totalBase += $base;
                $totalPromo += $promoAdd;
                $totalNet += $net;
                $totalSafety += $safetyAlloc;
                $totalRestock += $restockFinal;
            }

            fputcsv($file, [
                'TOTAL',
                '-',
                $category,
                round($totalBase, 2),
                round($totalPromo, 2),
                round($totalNet, 2),
                round($totalSafety, 2),
                round($totalRestock, 2)
            ]);

            fclose($file);
        };

        return response()->stream($callback, 200, $headers);
    }
}
