@extends('layouts.app')

@section('title', 'Prediksi Penjualan & Stok Mingguan / XGBoost')
@section('page_title', 'Prediksi Penjualan & Stok Mingguan / XGBoost')

@section('content')
<div class="space-y-8 pb-12">

    <!-- 1. 4 Validation Metric Cards -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <!-- Card 1: R2 -->
        <div class="bg-white rounded-xl border border-slate-200/80 p-6 shadow-xs hover:border-blue-300 transition flex items-center justify-between gap-3">
            <div>
                <p class="text-xs font-semibold uppercase tracking-wider text-gray-400 flex items-center">
                    <span>R² Score (Test Data)</span>
                    <span class="relative inline-flex items-center group cursor-help no-print ml-1.5">
                        <span class="w-4 h-4 rounded-full bg-slate-200 text-slate-600 text-[10px] font-bold flex items-center justify-center">i</span>
                        <span class="absolute top-full left-0 mt-2 pointer-events-none hidden group-hover:block bg-slate-900 text-white text-[11px] leading-relaxed rounded-lg p-2.5 shadow-xl w-56 z-50 normal-case font-normal tracking-normal">
                            Proporsi variasi pola penjualan mingguan yang berhasil dijelaskan oleh model XGBoost (di atas 0,60 berarti model cukup kuat).
                        </span>
                    </span>
                </p>
                <h3 class="text-3xl font-extrabold text-gray-900 mt-2 tabular-nums">{{ number_format($forecast['metrics']['r2'] ?? 0.6471, 4) }}</h3>
                <span class="inline-flex items-center mt-2 px-2.5 py-0.5 rounded-full text-xs font-medium bg-emerald-100 text-emerald-800">
                    Good Fit (> 0.60)
                </span>
            </div>
            <div class="p-3 bg-emerald-50 rounded-xl text-emerald-600 shrink-0">
                <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>
            </div>
        </div>

        <!-- Card 2: MAE -->
        <div class="bg-white rounded-xl border border-slate-200/80 p-6 shadow-xs hover:border-blue-300 transition flex items-center justify-between gap-3">
            <div>
                <p class="text-xs font-semibold uppercase tracking-wider text-gray-400 flex items-center">
                    <span>MAE (Test Data)</span>
                    <span class="relative inline-flex items-center group cursor-help no-print ml-1.5">
                        <span class="w-4 h-4 rounded-full bg-slate-200 text-slate-600 text-[10px] font-bold flex items-center justify-center">i</span>
                        <span class="absolute top-full left-1/2 -translate-x-1/2 mt-2 pointer-events-none hidden group-hover:block bg-slate-900 text-white text-[11px] leading-relaxed rounded-lg p-2.5 shadow-xl w-56 z-50 normal-case font-normal tracking-normal">
                            Mean Absolute Error: rata-rata selisih absolut antara hasil prediksi model dan penjualan aktual dalam satuan unit.
                        </span>
                    </span>
                </p>
                <h3 class="text-3xl font-extrabold text-gray-900 mt-2 tabular-nums">{{ number_format($forecast['metrics']['mae'] ?? 19.25, 2) }} <span class="text-sm font-normal text-gray-500">unit</span></h3>
                <span class="inline-flex items-center mt-2 px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                    Low Deviation
                </span>
            </div>
            <div class="p-3 bg-blue-50 rounded-xl text-blue-600 shrink-0">
                <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6"></path></svg>
            </div>
        </div>

        <!-- Card 3: RMSE -->
        <div class="bg-white rounded-xl border border-slate-200/80 p-6 shadow-xs hover:border-blue-300 transition flex items-center justify-between gap-3">
            <div>
                <p class="text-xs font-semibold uppercase tracking-wider text-gray-400 flex items-center">
                    <span>RMSE (Test Data)</span>
                    <span class="relative inline-flex items-center group cursor-help no-print ml-1.5">
                        <span class="w-4 h-4 rounded-full bg-slate-200 text-slate-600 text-[10px] font-bold flex items-center justify-center">i</span>
                        <span class="absolute top-full left-1/2 -translate-x-1/2 mt-2 pointer-events-none hidden group-hover:block bg-slate-900 text-white text-[11px] leading-relaxed rounded-lg p-2.5 shadow-xl w-56 z-50 normal-case font-normal tracking-normal">
                            Root Mean Square Error: ukuran galat yang memberi bobot lebih besar pada lonjakan permintaan ekstrem.
                        </span>
                    </span>
                </p>
                <h3 class="text-3xl font-extrabold text-gray-900 mt-2 tabular-nums">{{ number_format($forecast['metrics']['rmse'] ?? 30.71, 2) }} <span class="text-sm font-normal text-gray-500">unit</span></h3>
                <span class="inline-flex items-center mt-2 px-2.5 py-0.5 rounded-full text-xs font-medium bg-indigo-100 text-indigo-800">
                    Stable Variance
                </span>
            </div>
            <div class="p-3 bg-indigo-50 rounded-xl text-indigo-600 shrink-0">
                <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 3.055A9.001 9.001 0 1020.945 13H11V3.055z"></path><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20.488 9H15V3.512A9.025 9.025 0 0120.488 9z"></path></svg>
            </div>
        </div>

        <!-- Card 4: Dataset Size -->
        <div class="bg-white rounded-xl border border-slate-200/80 p-6 shadow-xs hover:border-blue-300 transition flex items-center justify-between gap-3">
            <div>
                <p class="text-xs font-semibold uppercase tracking-wider text-gray-400 flex items-center">
                    <span>Train / Test Split</span>
                    <span class="relative inline-flex items-center group cursor-help no-print ml-1.5">
                        <span class="w-4 h-4 rounded-full bg-slate-200 text-slate-600 text-[10px] font-bold flex items-center justify-center">i</span>
                        <span class="absolute top-full right-0 mt-2 pointer-events-none hidden group-hover:block bg-slate-900 text-white text-[11px] leading-relaxed rounded-lg p-2.5 shadow-xl w-56 z-50 normal-case font-normal tracking-normal">
                            Pembagian data latih dan uji (80/20) secara kronologis berdasarkan waktu untuk mencegah kebocoran data masa depan.
                        </span>
                    </span>
                </p>
                <h3 class="text-2xl xl:text-3xl font-extrabold text-gray-900 mt-2 tabular-nums whitespace-nowrap">{{ $forecast['metrics']['n_train'] ?? 780 }} / {{ $forecast['metrics']['n_test'] ?? 190 }}</h3>
                <span class="inline-flex items-center mt-2 px-2.5 py-0.5 rounded-full text-xs font-medium bg-purple-100 text-purple-800">
                    80% / 20% Chronological
                </span>
            </div>
            <div class="p-3 bg-purple-50 rounded-xl text-purple-600 shrink-0">
                <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 7v10c0 2.21 3.582 4 8 4s8-1.79 8-4V7M4 7c0 2.21 3.582 4 8 4s8-1.79 8-4M4 7c0-2.21 3.582-4 8-4s8 1.79 8 4m0 5c0 2.21-3.582 4-8 4s-8-1.79-8-4"></path></svg>
            </div>
        </div>
    </div>

    <!-- Flash Message -->
    @if(session('success'))
        <div class="no-print bg-emerald-50 border border-emerald-200 text-emerald-800 px-4 py-3 rounded-xl text-sm font-medium flex items-center justify-between">
            <span>{{ session('success') }}</span>
            <button type="button" onclick="this.parentElement.remove()" class="text-emerald-600 hover:text-emerald-800">×</button>
        </div>
    @endif

    <!-- 2. Interactive Control Panel & Results Panel -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-8">
        <!-- Control Form (6 cols) -->
        <div class="lg:col-span-6 bg-white rounded-2xl p-6 shadow-xs border border-slate-200/80 flex flex-col justify-between">
            <div>
                <div class="flex items-center justify-between mb-4">
                    <h2 class="text-lg font-bold text-gray-800 flex items-center">
                        <svg class="w-5 h-5 mr-2 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4m6 6v10m6-2a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4"></path></svg>
                        Panel Kontrol Simulasi & Restok
                    </h2>
                    <span class="text-xs text-gray-500">XGBoost Regressor</span>
                </div>

                <!-- 1-Click Scenario Presets -->
                <div class="no-print mb-5 pb-4 border-b border-slate-100">
                    <span class="block text-[11px] font-semibold uppercase tracking-wider text-slate-400 mb-2">Skenario Cepat (1-Klik)</span>
                    <div class="flex flex-wrap gap-2">
                        <button type="button" onclick="applyForecastPreset('normal')" class="px-3 py-1.5 rounded-full text-xs font-medium bg-slate-100 text-slate-700 border border-slate-200 hover:bg-slate-200 transition">
                            Skenario: Stok Normal
                        </button>
                        <button type="button" onclick="applyForecastPreset('promo')" class="px-3 py-1.5 rounded-full text-xs font-medium bg-blue-50 text-blue-700 border border-blue-200 hover:bg-blue-100 transition">
                            Skenario: Promo Tanggal Kembar
                        </button>
                    </div>
                </div>

                <form id="forecastForm" action="{{ route('forecast.index') }}" method="GET" class="space-y-5">
                    <!-- Category Select -->
                    <div>
                        <label class="block text-xs font-semibold text-gray-600 mb-1">Pilih Kategori Produk (Top-10)</label>
                        <select name="category" class="w-full rounded-lg border-gray-300 shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 text-sm p-2.5 border">
                            @foreach($categories as $cat)
                                <option value="{{ $cat }}" {{ $category === $cat ? 'selected' : '' }}>{{ $cat }}</option>
                            @endforeach
                        </select>
                    </div>

                    <!-- Safety Stock Slider -->
                    <div>
                        <div class="flex justify-between items-center mb-1">
                            <label class="text-xs font-semibold text-gray-600">Buffer Safety Stock (%)</label>
                            <span id="safetyVal" class="text-sm font-bold text-blue-600 tabular-nums">{{ $safetyPct }}%</span>
                        </div>
                        <input type="range" name="safety_pct" min="5" max="40" step="1" value="{{ $safetyPct }}" class="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer accent-blue-600" oninput="document.getElementById('safetyVal').innerText = this.value + '%'">
                        <div class="flex justify-between text-[10px] text-gray-400 mt-1">
                            <span>5% (Agresif)</span>
                            <span>20% (Moderat)</span>
                            <span>40% (Konservatif)</span>
                        </div>
                    </div>

                    <!-- Promo Toggle -->
                    <div class="flex items-center justify-between p-4 bg-blue-50/50 rounded-xl border border-blue-100">
                        <div>
                            <span class="text-sm font-bold text-gray-800">Simulasi Promo Tanggal Kembar</span>
                            <p class="text-xs text-gray-500">Menambahkan lonjakan permintaan sebesar +13% pada proyeksi.</p>
                        </div>
                        <label class="relative inline-flex items-center cursor-pointer shrink-0 ml-3">
                            <input type="checkbox" name="promo" value="1" {{ $promo ? 'checked' : '' }} class="sr-only peer">
                            <div class="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-2 peer-focus:ring-blue-500/20 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-blue-600"></div>
                        </label>
                    </div>
                </form>
            </div>

            <div class="mt-5 pt-4 border-t border-slate-100 flex items-center justify-end no-print">
                <button type="submit" form="forecastForm" id="forecastSubmitBtn" class="inline-flex items-center px-6 py-2.5 border border-transparent text-sm font-medium rounded-xl shadow-sm text-white bg-blue-600 hover:bg-blue-700 focus:outline-none transition-all">
                    <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4"></path></svg>
                    Hitung Proyeksi
                </button>
            </div>
        </div>

        <!-- Result & Action Panel (6 cols) -->
        <div class="lg:col-span-6 bg-white rounded-2xl p-6 shadow-xs border border-slate-200/80 flex flex-col justify-between">
            <div>
                <h2 class="text-lg font-bold text-gray-800 mb-4 flex items-center">
                    <svg class="w-5 h-5 mr-2 text-indigo-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"></path></svg>
                    Ringkasan Kebutuhan Restok (4 Minggu)
                </h2>

                @if($result)
                    <div class="space-y-4">
                        <div class="p-4 bg-gray-50 rounded-xl border border-gray-100 flex items-center justify-between gap-2">
                            <div>
                                <span class="text-xs font-semibold text-gray-500 uppercase">Kategori Terpilih</span>
                                <h3 class="text-lg font-black text-gray-900 mt-0.5">{{ $category }}</h3>
                            </div>
                            <span class="shrink-0 px-3 py-1 rounded-full text-xs font-bold bg-blue-100 text-blue-800">
                                {{ $promo ? 'Promo +13% Aktif' : 'Reguler' }}
                            </span>
                        </div>

                        <div class="grid grid-cols-2 gap-4 text-xs tabular-nums">
                            <div class="p-3 bg-gray-50 rounded-xl border border-gray-100">
                                <span class="text-gray-500 block">Total Proyeksi Dasar</span>
                                <span class="text-lg font-extrabold text-gray-800 mt-1 block">{{ number_format($result['total_base'], 2, ',', '.') }} unit</span>
                            </div>
                            <div class="p-3 bg-gray-50 rounded-xl border border-gray-100">
                                <span class="text-gray-500 block">Tambahan Promo (+13%)</span>
                                <span class="text-lg font-extrabold text-emerald-600 mt-1 block">+{{ number_format($result['total_promo_add'], 2, ',', '.') }} unit</span>
                            </div>
                            <div class="p-3 bg-gray-50 rounded-xl border border-gray-100">
                                <span class="text-gray-500 block">Buffer Safety Stock ({{ $safetyPct }}%)</span>
                                <span class="text-lg font-extrabold text-indigo-600 mt-1 block">+{{ number_format($result['safety_stock'], 2, ',', '.') }} unit</span>
                            </div>
                            <div class="p-3 bg-blue-50 rounded-xl border border-blue-200">
                                <span class="text-blue-700 font-bold block">Target Restok Akhir</span>
                                <span class="text-xl font-black text-blue-900 mt-1 block">{{ number_format($result['total_restock'], 2, ',', '.') }} unit</span>
                            </div>
                        </div>
                    </div>
                @endif
            </div>

            <!-- Action Buttons -->
            <div class="no-print mt-5 pt-4 border-t border-slate-100 flex flex-wrap gap-3 items-center justify-between">
                <button type="button" onclick="saveSimulation()" class="inline-flex items-center px-4 py-2.5 border border-slate-300 shadow-xs text-sm font-medium rounded-xl text-slate-700 bg-white hover:bg-slate-50 transition-colors">
                    <svg class="w-4 h-4 mr-2 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7H5a2 2 0 00-2 2v9a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-3m-1 4l-3 3m0 0l-3-3m3 3V4"></path></svg>
                    Simpan ke Riwayat Simulasi
                </button>

                <a href="{{ route('forecast.export', ['category' => $category, 'safety_pct' => $safetyPct, 'promo' => $promo ? 1 : 0]) }}" class="inline-flex items-center px-4 py-2.5 bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-medium rounded-xl shadow-sm transition-colors">
                    <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"></path></svg>
                    Export CSV Jadwal Restok
                </a>
            </div>
        </div>
    </div>

    <!-- 3. Charts Section -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-8">
        <!-- Line Chart: Actual vs Prediction & 4W Forecast (8 cols) -->
        <div class="lg:col-span-8 bg-white rounded-2xl p-6 shadow-xs border border-slate-200/80">
            <div class="flex items-center justify-between mb-4">
                <h3 class="text-base font-bold text-gray-800">Tren Data Aktual vs Prediksi Uji (19 Minggu) & Proyeksi 4 Minggu</h3>
                <span class="text-xs text-gray-500">{{ $category }}</span>
            </div>
            <div class="relative h-80 w-full">
                <canvas id="forecastChart"></canvas>
            </div>
        </div>

        <!-- Horizontal Bar Chart: Feature Importance (4 cols) -->
        <div class="lg:col-span-4 bg-white rounded-2xl p-6 shadow-xs border border-slate-200/80">
            <div class="flex items-center justify-between mb-4">
                <h3 class="text-base font-bold text-gray-800">XGBoost Feature Importance</h3>
                <span class="text-xs text-gray-500">Top Features</span>
            </div>
            <div class="relative h-80 w-full">
                <canvas id="featureChart"></canvas>
            </div>
        </div>
    </div>

    <!-- 4. Weekly Detail Table -->
    <div class="bg-white rounded-2xl p-6 shadow-xs border border-slate-200/80">
        <h3 class="text-base font-bold text-gray-800 mb-4">Rincian Rencana Restok Mingguan (Minggu 1 – 4)</h3>
        <div class="overflow-x-auto">
            <table class="min-w-full divide-y divide-gray-200 text-sm">
                <thead>
                    <tr class="bg-gray-50 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">
                        <th class="px-6 py-3 whitespace-nowrap">Minggu</th>
                        <th class="px-6 py-3 whitespace-nowrap">Tanggal</th>
                        <th class="px-6 py-3">Kategori</th>
                        <th class="px-6 py-3 text-right">Prediksi Dasar (Unit)</th>
                        <th class="px-6 py-3 text-right">Efek Promo (+13%)</th>
                        <th class="px-6 py-3 text-right">Target Net (Unit)</th>
                        <th class="px-6 py-3 text-right">Safety Stock ({{ $safetyPct }}%)</th>
                        <th class="px-6 py-3 text-right font-bold text-blue-600">Target Restok Akhir</th>
                    </tr>
                </thead>
                <tbody class="divide-y divide-gray-200 bg-white tabular-nums">
                    @foreach($result['weeks'] as $i => $w)
                        @php
                            $net = $w['adjusted'];
                            $safetyAlloc = $net * ($safetyPct / 100);
                            $restokFinal = $net + $safetyAlloc;
                        @endphp
                        <tr>
                            <td class="px-6 py-4 font-bold text-gray-900 whitespace-nowrap">Minggu {{ $i + 1 }}</td>
                            <td class="px-6 py-4 text-gray-600 whitespace-nowrap">{{ $w['date'] }}</td>
                            <td class="px-6 py-4 text-gray-800">{{ $category }}</td>
                            <td class="px-6 py-4 text-right text-gray-600">{{ number_format($w['base'], 2, ',', '.') }}</td>
                            <td class="px-6 py-4 text-right text-emerald-600">+{{ number_format($w['promo_add'], 2, ',', '.') }}</td>
                            <td class="px-6 py-4 text-right font-semibold text-gray-900">{{ number_format($net, 2, ',', '.') }}</td>
                            <td class="px-6 py-4 text-right text-indigo-600">+{{ number_format($safetyAlloc, 2, ',', '.') }}</td>
                            <td class="px-6 py-4 text-right font-black text-blue-600">{{ number_format($restokFinal, 2, ',', '.') }}</td>
                        </tr>
                    @endforeach
                </tbody>
                <tfoot class="tabular-nums">
                    <tr class="bg-gray-50 font-bold text-gray-900">
                        <td class="px-6 py-4 whitespace-nowrap" colspan="3">TOTAL 4 MINGGU</td>
                        <td class="px-6 py-4 text-right">{{ number_format($result['total_base'], 2, ',', '.') }}</td>
                        <td class="px-6 py-4 text-right text-emerald-600">+{{ number_format($result['total_promo_add'], 2, ',', '.') }}</td>
                        <td class="px-6 py-4 text-right">{{ number_format($result['total_forecast'], 2, ',', '.') }}</td>
                        <td class="px-6 py-4 text-right text-indigo-600">+{{ number_format($result['safety_stock'], 2, ',', '.') }}</td>
                        <td class="px-6 py-4 text-right text-blue-600 text-base">{{ number_format($result['total_restock'], 2, ',', '.') }}</td>
                    </tr>
                </tfoot>
            </table>
        </div>
    </div>

    <!-- 5. Simulation History -->
    <div class="bg-white rounded-2xl p-6 shadow-xs border border-slate-200/80">
        <div class="flex items-center justify-between mb-4">
            <h3 class="text-base font-bold text-gray-800">Riwayat Simulasi Prediksi Stok</h3>
            <span class="text-xs text-gray-400">Tersimpan di SQLite</span>
        </div>
        @if($simulationLogs->isEmpty())
            <p class="text-sm text-gray-500">Belum ada riwayat simulasi yang disimpan untuk modul ini.</p>
        @else
            <div class="overflow-x-auto">
                <table class="min-w-full divide-y divide-gray-200 text-sm">
                    <thead>
                        <tr class="bg-gray-50 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">
                            <th class="px-6 py-3">Waktu</th>
                            <th class="px-6 py-3">Judul</th>
                            <th class="px-6 py-3">Kategori & Input</th>
                            <th class="px-6 py-3">Hasil Proyeksi & Restok</th>
                            <th class="px-6 py-3 text-right no-print">Aksi</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-gray-200 bg-white tabular-nums">
                        @foreach($simulationLogs as $log)
                            <tr>
                                <td class="px-6 py-4 text-gray-500 text-xs whitespace-nowrap">{{ $log->created_at->format('d M Y, H:i') }} WIB</td>
                                <td class="px-6 py-4 font-bold text-gray-900">{{ $log->title }}</td>
                                <td class="px-6 py-4 text-xs text-gray-600">
                                    Kategori: <strong>{{ $log->inputs['category'] ?? '-' }}</strong><br>
                                    Safety: {{ $log->inputs['safety_pct'] ?? '-' }}% | Promo: {{ !empty($log->inputs['promo']) ? 'Ya' : 'Tidak' }}
                                </td>
                                <td class="px-6 py-4 text-xs text-gray-800">
                                    Total Base: {{ number_format($log->result['total_base'] ?? 0, 1, ',', '.') }} | 
                                    Restok Akhir: <strong>{{ number_format($log->result['total_restock'] ?? 0, 1, ',', '.') }} unit</strong>
                                </td>
                                <td class="px-6 py-4 text-right no-print">
                                    <form action="{{ route('simulations.destroy', $log) }}" method="POST" onsubmit="return confirm('Hapus riwayat simulasi ini?')">
                                        @csrf
                                        @method('DELETE')
                                        <button type="submit" class="text-red-600 hover:text-red-900 text-xs font-semibold">Hapus</button>
                                    </form>
                                </td>
                            </tr>
                        @endforeach
                    </tbody>
                </table>
            </div>
        @endif
    </div>

</div>
@endsection

@section('scripts')
<script>
    // 0. 1-Click Scenario Presets (No Auto-Submit)
    function applyForecastPreset(type) {
        const form = document.getElementById('forecastForm');
        if (!form) return;

        const presets = {
            normal: { category: 'Nampan / Tray',         safety: 15, promo: false },
            promo:  { category: 'Mangkok Sambal / Saus', safety: 30, promo: true }
        };

        const p = presets[type];
        if (!p) return;

        const selectEl = form.querySelector('[name="category"]');
        if (selectEl) {
            const hasOption = Array.from(selectEl.options).some(opt => opt.value === p.category);
            if (hasOption) selectEl.value = p.category;
        }

        const sliderEl = form.querySelector('[name="safety_pct"]');
        if (sliderEl) {
            sliderEl.value = p.safety;
            const labelEl = document.getElementById('safetyVal');
            if (labelEl) labelEl.innerText = p.safety + '%';
        }

        const promoEl = form.querySelector('[name="promo"]');
        if (promoEl) promoEl.checked = p.promo;

        const submitBtn = document.getElementById('forecastSubmitBtn');
        if (submitBtn) {
            submitBtn.classList.add('ring-4', 'ring-blue-400');
            setTimeout(() => {
                submitBtn.classList.remove('ring-4', 'ring-blue-400');
            }, 1200);
        }
    }

    // 1. Line Chart: Test Actual vs Pred (19w) + 4w Future Projection
    const testDates = @json($forecast['test_dates'] ?? []);
    const futureDates = @json($forecast['future_dates'] ?? []);
    const catData = @json($forecast['categories'][$category] ?? []);
    const promoMultiplier = {{ $promo ? 1.13 : 1.0 }};

    const actuals = catData.actual || [];
    const preds = catData.pred || [];
    const futureRaw = catData.future_4w || [];
    const futureAdjusted = futureRaw.map(v => v * promoMultiplier);

    const allLabels = [...testDates, ...futureDates];
    const actualDataset = [...actuals, ...Array(futureDates.length).fill(null)];
    const predDataset = [...preds, ...Array(futureDates.length).fill(null)];
    const forecastDataset = [...Array(testDates.length).fill(null), ...futureAdjusted];

    const ctx = document.getElementById('forecastChart').getContext('2d');
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: allLabels,
            datasets: [
                {
                    label: 'Aktual (Uji)',
                    data: actualDataset,
                    borderColor: '#2563EB',
                    backgroundColor: '#2563EB',
                    borderWidth: 2,
                    pointRadius: 3,
                    tension: 0.2
                },
                {
                    label: 'Prediksi XGBoost (Uji)',
                    data: predDataset,
                    borderColor: '#9333EA',
                    backgroundColor: '#9333EA',
                    borderWidth: 2,
                    borderDash: [4, 4],
                    pointRadius: 3,
                    tension: 0.2
                },
                {
                    label: 'Proyeksi 4 Minggu (Future)',
                    data: forecastDataset,
                    borderColor: '#10B981',
                    backgroundColor: '#10B981',
                    borderWidth: 3,
                    borderDash: [6, 6],
                    pointRadius: 5,
                    tension: 0.2
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: 'index', intersect: false },
            scales: {
                x: { grid: { display: false }, ticks: { font: { size: 10 } } },
                y: { grid: { color: '#F1F5F9' }, title: { display: true, text: 'Jumlah Unit Penjualan' } }
            }
        }
    });

    // 2. Horizontal Bar Chart: Feature Importance
    const featImportance = @json($forecast['feature_importance'] ?? []);
    const featLabels = featImportance.map(f => f.name);
    const featValues = featImportance.map(f => f.val);

    const featCtx = document.getElementById('featureChart').getContext('2d');
    new Chart(featCtx, {
        type: 'bar',
        data: {
            labels: featLabels,
            datasets: [{
                label: 'Importance Value',
                data: featValues,
                backgroundColor: '#3B82F6',
                borderRadius: 6
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { color: '#F1F5F9' } },
                y: { grid: { display: false } }
            }
        }
    });

    // Save Simulation function
    function saveSimulation() {
        const payload = {
            module: 'forecast',
            title: 'Simulasi XGBoost Restok: ' + @json($category),
            inputs: {
                category: @json($category),
                safety_pct: {{ $safetyPct }},
                promo: {{ $promo ? 1 : 0 }}
            },
            result: @json($result),
            notes: 'Proyeksi 4 Minggu & Safety Stock {{ $safetyPct }}%'
        };

        fetch('{{ route("simulations.store") }}', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRF-TOKEN': '{{ csrf_token() }}'
            },
            body: JSON.stringify(payload)
        })
        .then(res => res.json())
        .then(data => {
            alert('Simulasi Prediksi Stok berhasil disimpan ke riwayat!');
            location.reload();
        })
        .catch(err => {
            console.error(err);
            alert('Gagal menyimpan simulasi.');
        });
    }
</script>
@endsection