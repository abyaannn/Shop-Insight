<?php

namespace App\Http\Controllers;

use App\Models\SimulationLog;
use App\Services\AnalyticsService;
use Illuminate\Http\Request;

class CancellationController extends Controller
{
    protected $analytics;

    public function __construct(AnalyticsService $analytics)
    {
        $this->analytics = $analytics;
    }

    public function index(Request $request)
    {
        $rf = $this->analytics->getRf();
        $featureSchema = $rf['feature_schema'] ?? [];
        
        $prediction = null;
        $inputs = [
            'total_qty' => $request->input('total_qty', 1),
            'total_weight_gr' => $request->input('total_weight_gr', 500),
            'Perkiraan Ongkos Kirim' => $request->input('Perkiraan_Ongkos_Kirim', $request->input('Perkiraan Ongkos Kirim', 10000)),
            'Total Diskon' => $request->input('Total_Diskon', $request->input('Total Diskon', 0)),
            'num_product_categories' => $request->input('num_product_categories', 1),
            'order_hour' => $request->input('order_hour', 12),
            'order_dayofweek' => $request->input('order_dayofweek', 2),
            'metode_pembayaran' => $request->input('metode_pembayaran', 'COD (Bayar di Tempat)'),
            'opsi_pengiriman' => $request->input('opsi_pengiriman', 'Hemat Kargo-SPX Hemat'),
            'provinsi' => $request->input('provinsi', 'JAWA BARAT'),
            'primary_category' => $request->input('primary_category', 'Celengan'),
        ];

        if ($request->has('total_qty') || $request->isMethod('post')) {
            $vector = $this->buildVector($inputs, $rf);
            $prediction = $this->analytics->predictCancellation($vector);
        }

        $simulationLogs = SimulationLog::where('module', 'rf')->latest()->get();

        return view('cancellation.index', compact('rf', 'featureSchema', 'prediction', 'inputs', 'simulationLogs'));
    }

    protected function buildVector(array $inputs, array $rf)
    {
        $columns = $rf['feature_schema']['columns'] ?? [];
        
        $totalQty = max(1, (float)$inputs['total_qty']);
        $totalWeight = (float)$inputs['total_weight_gr'];
        $ongkir = (float)$inputs['Perkiraan Ongkos Kirim'];
        $diskon = (float)$inputs['Total Diskon'];
        $numCat = (int)$inputs['num_product_categories'];
        $hour = (int)$inputs['order_hour'];
        $dow = (int)$inputs['order_dayofweek'];
        
        $avgWeight = $totalWeight / $totalQty;
        $estShipping = $ongkir / $totalQty;
        $isWeekend = ($dow >= 5) ? 1 : 0;
        
        $rawMap = [
            'total_qty' => $totalQty,
            'total_weight_gr' => $totalWeight,
            'Total Diskon' => $diskon,
            'num_product_categories' => $numCat,
            'Perkiraan Ongkos Kirim' => $ongkir,
            'avg_weight_per_item' => $avgWeight,
            'est_shipping_per_qty' => $estShipping,
            'is_missing_time' => 0,
            'order_hour' => $hour,
            'order_dayofweek' => $dow,
            'is_weekend' => $isWeekend,
        ];

        $pay = $inputs['metode_pembayaran'] ?? '';
        $ship = $inputs['opsi_pengiriman'] ?? '';
        $prov = $inputs['provinsi'] ?? '';
        $cat = $inputs['primary_category'] ?? '';

        $vector = [];
        foreach ($columns as $col) {
            if (isset($rawMap[$col])) {
                $vector[] = $rawMap[$col];
            } else {
                $matched = 0;
                if ($col === "Metode Pembayaran_{$pay}" || 
                    $col === "opsi_pengiriman_grp_{$ship}" || 
                    $col === "provinsi_grp_{$prov}" || 
                    $col === "primary_category_grp_{$cat}") {
                    $matched = 1;
                }
                $vector[] = $matched;
            }
        }
        return $vector;
    }
}
