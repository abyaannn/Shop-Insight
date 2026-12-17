<?php

namespace App\Http\Controllers;

use App\Services\AnalyticsService;
use App\Models\SimulationLog;
use Illuminate\Http\Request;

class OverviewController extends Controller
{
    protected $analytics;

    public function __construct(AnalyticsService $analytics)
    {
        $this->analytics = $analytics;
    }

    public function index()
    {
        $data = $this->analytics->getOverview();
        $meta = $this->analytics->getMeta();
        $recentSimulations = SimulationLog::latest()->take(5)->get();
        
        return view('overview', compact('data', 'meta', 'recentSimulations'));
    }

    public function audit()
    {
        $meta = $this->analytics->getMeta();
        $rf = $this->analytics->getRf();
        $km = $this->analytics->getKmeans();
        $fc = $this->analytics->getForecast();
        
        return view('audit', compact('meta', 'rf', 'km', 'fc'));
    }
}
