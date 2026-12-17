<?php

use App\Http\Controllers\OverviewController;
use App\Http\Controllers\CancellationController;
use App\Http\Controllers\SegmentationController;
use App\Http\Controllers\ForecastController;
use App\Http\Controllers\SimulationLogController;
use Illuminate\Support\Facades\Route;

Route::get('/', [OverviewController::class, 'index'])->name('overview');
Route::get('/audit-arsitektur', [OverviewController::class, 'audit'])->name('audit');

Route::get('/risiko-pembatalan', [CancellationController::class, 'index'])->name('cancellation.index');
Route::get('/segmentasi-transaksi', [SegmentationController::class, 'index'])->name('segmentation.index');

Route::prefix('prediksi-stok')->name('forecast.')->group(function () {
    Route::get('/', [ForecastController::class, 'index'])->name('index');
    Route::get('/export-csv', [ForecastController::class, 'exportCsv'])->name('export');
});

Route::post('/simulations', [SimulationLogController::class, 'store'])->name('simulations.store');
Route::delete('/simulations/{simulationLog}', [SimulationLogController::class, 'destroy'])->name('simulations.destroy');
