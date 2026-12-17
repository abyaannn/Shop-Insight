<?php

namespace App\Services;

use Illuminate\Support\Facades\Storage;
use Illuminate\Support\Facades\Cache;

class AnalyticsService
{
    protected $dataPath = 'data/dashboard_data.json';

    public function getData()
    {
        return Cache::remember('dashboard_data', 3600, function () {
            $path = storage_path('app/data/dashboard_data.json');
            if (!file_exists($path)) {
                return null;
            }
            return json_decode(file_get_contents($path), true);
        });
    }

    public function getOverview() { return $this->getData()['overview'] ?? []; }
    public function getRf() { return $this->getData()['rf'] ?? []; }
    public function getKmeans() { return $this->getData()['kmeans'] ?? []; }
    public function getForecast() { return $this->getData()['forecast'] ?? []; }
    public function getMeta() { return $this->getData()['meta'] ?? []; }

    /**
     * RF Inference - Portable Tree Logic
     */
    public function predictCancellation(array $inputs)
    {
        $rf = $this->getRf();
        if (empty($rf['trees'])) return null;

        $votes = [];
        foreach ($rf['trees'] as $tree) {
            $nodeIdx = 0;
            $steps = 0;
            while ($steps < 100) {
                $featureIdx = $tree['f'][$nodeIdx] ?? -2;
                $leftChild = $tree['l'][$nodeIdx] ?? -1;

                // Leaf node pada scikit-learn ditandai f = -2 atau l = -1
                if ($featureIdx < 0 || $leftChild < 0) {
                    $votes[] = (float) ($tree['p'][$nodeIdx] ?? 0.0);
                    break;
                }

                $threshold = (float) ($tree['t'][$nodeIdx] ?? 0.0);
                $val = (float) ($inputs[$featureIdx] ?? 0.0);

                $nodeIdx = ($val <= $threshold) ? $tree['l'][$nodeIdx] : $tree['r'][$nodeIdx];
                $steps++;
            }
        }

        $avgProb = count($votes) > 0 ? array_sum($votes) / count($votes) : 0.0;
        return [
            'probability' => $avgProb,
            'prediction' => $avgProb >= 0.5 ? 1 : 0,
            'label' => $avgProb >= 0.5 ? 'Bakal Batal' : 'Bakal Selesai'
        ];
    }

    /**
     * K-Means Inference - Euclidean distance to centroids
     */
    public function predictSegment(array $inputs)
    {
        $km = $this->getKmeans();
        if (empty($km['centroids'])) return null;

        // 1. Capping & Log1p & Scale
        $scaled = [];
        foreach ($km['features'] as $idx => $fName) {
            $val = $inputs[$fName] ?? 0;
            // Capping
            $cap = $km['cap_limits'][$fName] ?? $val;
            if ($val > $cap) $val = $cap;
            // Log1p
            $val = log1p($val);
            // Scaling
            $mean = $km['scaler_mean'][$idx];
            $std = $km['scaler_std'][$idx];
            $scaled[] = ($val - $mean) / ($std ?: 1);
        }

        // 2. Find closest centroid and calculate distances
        $minDist = INF;
        $cluster = 0;
        $distances = [];
        foreach ($km['centroids'] as $cIdx => $centroid) {
            $dist = 0;
            foreach ($scaled as $i => $sVal) {
                $dist += pow($sVal - $centroid[$i], 2);
            }
            $d = sqrt($dist);
            $distances[$cIdx] = $d;
            if ($dist < $minDist) {
                $minDist = $dist;
                $cluster = $cIdx;
            }
        }

        // 3. PCA Projection (for visualization)
        $pca = [0, 0];
        foreach ($scaled as $i => $sVal) {
            $valCentered = $sVal - $km['pca_mean'][$i];
            $pca[0] += $valCentered * $km['pca_components'][0][$i];
            $pca[1] += $valCentered * $km['pca_components'][1][$i];
        }

        return [
            'cluster' => $cluster,
            'profile' => $km['profiles'][$cluster] ?? [],
            'distances' => $distances,
            'pca' => $pca
        ];
    }

    /**
     * Forecast Calculator
     */
    public function calculateForecast(string $category, int $safetyPct, bool $promoActive)
    {
        $fc = $this->getForecast();
        $catData = $fc['categories'][$category] ?? null;
        if (!$catData) return null;

        $multiplier = $promoActive ? 1.13 : 1.0;
        $weeks = [];
        $totalBase = 0;
        $totalForecast = 0;
        $totalPromoAdd = 0;

        foreach ($catData['future_4w'] as $i => $val) {
            $adjusted = $val * $multiplier;
            $promoAdd = $adjusted - $val;
            $weeks[] = [
                'date' => $fc['future_dates'][$i] ?? 'Minggu ' . ($i + 1),
                'base' => $val,
                'adjusted' => $adjusted,
                'promo_add' => $promoAdd,
            ];
            $totalBase += $val;
            $totalForecast += $adjusted;
            $totalPromoAdd += $promoAdd;
        }

        $safetyStock = $totalForecast * ($safetyPct / 100);
        $totalRestock = $totalForecast + $safetyStock;

        return [
            'weeks' => $weeks,
            'total_base' => $totalBase,
            'total_forecast' => $totalForecast,
            'total_promo_add' => $totalPromoAdd,
            'safety_stock' => $safetyStock,
            'total_restock' => $totalRestock,
            'multiplier' => $multiplier
        ];
    }
}
