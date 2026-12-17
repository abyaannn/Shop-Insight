<?php

namespace App\Http\Controllers;

use App\Models\SimulationLog;
use App\Services\AnalyticsService;
use Illuminate\Http\Request;

class SegmentationController extends Controller
{
    protected $analytics;

    public function __construct(AnalyticsService $analytics)
    {
        $this->analytics = $analytics;
    }

    public function index(Request $request)
    {
        $kmeans = $this->analytics->getKmeans();

        $inputs = [
            'total_qty' => $request->input('total_qty', 1),
            'total_weight_gr' => $request->input('total_weight_gr', 500),
            'num_product_categories' => $request->input('num_product_categories', 1),
            'Total Pembayaran' => $request->input('Total Pembayaran', 50000),
        ];
        $inputs['avg_price_per_item'] = $inputs['total_qty'] > 0 ? $inputs['Total Pembayaran'] / $inputs['total_qty'] : 0;

        $prediction = null;
        if ($request->has('total_qty') || $request->has('Total Pembayaran')) {
            $prediction = $this->analytics->predictSegment($inputs);
        }

        $simulationLogs = SimulationLog::where('module', 'kmeans')->latest()->get();

        return view('segmentation.index', compact('kmeans', 'prediction', 'inputs', 'simulationLogs'));
    }
}
