@extends('layouts.app')

@section('title', 'Risiko Pembatalan / Random Forest')
@section('page_title', 'Risiko Pembatalan / Random Forest')

@section('content')
<div class="space-y-8 pb-12">

    <!-- 1. 4 Metric Cards -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <!-- Card 1: ROC-AUC -->
        <div class="bg-white rounded-xl border border-slate-200/80 p-6 shadow-xs hover:border-blue-300 transition flex items-center justify-between">
            <div>
                <p class="text-xs font-semibold uppercase tracking-wider text-gray-400 flex items-center">
                    <span>ROC-AUC Model</span>
                    <span class="relative inline-flex items-center group cursor-help no-print ml-1">
                        <span class="w-4 h-4 rounded-full bg-gray-200 text-gray-700 text-[10px] font-bold flex items-center justify-center">i</span>
                        <span class="absolute top-full left-0 mt-2 hidden group-hover:block pointer-events-none bg-slate-900 text-white text-[11px] leading-relaxed rounded-lg p-2.5 shadow-xl w-56 z-50 normal-case font-normal tracking-normal">Menjelaskan daya pisah pesanan batal vs selesai. Nilai mendekati 1.0 menandakan model sangat handal.</span>
                    </span>
                </p>
                <h3 class="text-3xl font-extrabold text-gray-900 mt-2 tabular-nums">{{ number_format($rf['metrics_benchmark']['roc_auc'] ?? 0.7497, 4) }}</h3>
                <span class="inline-flex items-center mt-2 px-2.5 py-0.5 rounded-full text-xs font-medium bg-emerald-100 text-emerald-800">
                    High Discrimination
                </span>
            </div>
            <div class="p-3 bg-blue-50 rounded-xl text-blue-600">
                <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6"></path></svg>
            </div>
        </div>

        <!-- Card 2: Akurasi -->
        <div class="bg-white rounded-xl border border-slate-200/80 p-6 shadow-xs hover:border-blue-300 transition flex items-center justify-between">
            <div>
                <p class="text-xs font-semibold uppercase tracking-wider text-gray-400 flex items-center">
                    <span>Akurasi Model</span>
                    <span class="relative inline-flex items-center group cursor-help no-print ml-1">
                        <span class="w-4 h-4 rounded-full bg-gray-200 text-gray-700 text-[10px] font-bold flex items-center justify-center">i</span>
                        <span class="absolute top-full left-1/2 -translate-x-1/2 mt-2 hidden group-hover:block pointer-events-none bg-slate-900 text-white text-[11px] leading-relaxed rounded-lg p-2.5 shadow-xl w-56 z-50 normal-case font-normal tracking-normal">Persentase total prediksi benar (batal maupun selesai) dari keseluruhan data uji.</span>
                    </span>
                </p>
                <h3 class="text-3xl font-extrabold text-gray-900 mt-2 tabular-nums">{{ number_format($rf['metrics_benchmark']['accuracy'] ?? 80.89, 2) }}%</h3>
                <span class="inline-flex items-center mt-2 px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                    Balanced Tuned RF
                </span>
            </div>
            <div class="p-3 bg-indigo-50 rounded-xl text-indigo-600">
                <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>
            </div>
        </div>

        <!-- Card 3: Recall -->
        <div class="bg-white rounded-xl border border-slate-200/80 p-6 shadow-xs hover:border-blue-300 transition flex items-center justify-between">
            <div>
                <p class="text-xs font-semibold uppercase tracking-wider text-gray-400 flex items-center">
                    <span>Recall (Sensitivity)</span>
                    <span class="relative inline-flex items-center group cursor-help no-print ml-1">
                        <span class="w-4 h-4 rounded-full bg-gray-200 text-gray-700 text-[10px] font-bold flex items-center justify-center">i</span>
                        <span class="absolute top-full left-1/2 -translate-x-1/2 mt-2 hidden group-hover:block pointer-events-none bg-slate-900 text-white text-[11px] leading-relaxed rounded-lg p-2.5 shadow-xl w-56 z-50 normal-case font-normal tracking-normal">Persentase kasus pesanan batal aktual yang berhasil tertangkap/terdeteksi oleh model.</span>
                    </span>
                </p>
                <h3 class="text-3xl font-extrabold text-gray-900 mt-2 tabular-nums">{{ number_format($rf['metrics_benchmark']['recall'] ?? 50.18, 2) }}%</h3>
                <span class="inline-flex items-center mt-2 px-2.5 py-0.5 rounded-full text-xs font-medium bg-amber-100 text-amber-800">
                    Cancellation Catch Rate
                </span>
            </div>
            <div class="p-3 bg-amber-50 rounded-xl text-amber-600">
                <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"></path></svg>
            </div>
        </div>

        <!-- Card 4: 5-Fold CV -->
        <div class="bg-white rounded-xl border border-slate-200/80 p-6 shadow-xs hover:border-blue-300 transition flex items-center justify-between">
            <div>
                <p class="text-xs font-semibold uppercase tracking-wider text-gray-400 flex items-center">
                    <span>5-Fold CV ROC-AUC</span>
                    <span class="relative inline-flex items-center group cursor-help no-print ml-1">
                        <span class="w-4 h-4 rounded-full bg-gray-200 text-gray-700 text-[10px] font-bold flex items-center justify-center">i</span>
                        <span class="absolute top-full right-0 mt-2 hidden group-hover:block pointer-events-none bg-slate-900 text-white text-[11px] leading-relaxed rounded-lg p-2.5 shadow-xl w-56 z-50 normal-case font-normal tracking-normal">Stabilitas dan konsistensi performa model ROC-AUC yang diuji silang melalui 5 bagian data berbeda.</span>
                    </span>
                </p>
                <h3 class="text-2xl font-extrabold text-gray-900 mt-2 tabular-nums">{{ number_format($rf['metrics_benchmark']['cv_roc_auc_mean'] ?? 0.7697, 4) }} <span class="text-xs font-normal text-gray-500">±{{ number_format($rf['metrics_benchmark']['cv_roc_auc_std'] ?? 0.0199, 4) }}</span></h3>
                <span class="inline-flex items-center mt-2 px-2.5 py-0.5 rounded-full text-xs font-medium bg-purple-100 text-purple-800">
                    Robust Validation
                </span>
            </div>
            <div class="p-3 bg-purple-50 rounded-xl text-purple-600">
                <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"></path></svg>
            </div>
        </div>
    </div>

    <!-- 2. Simulator & Results Grid -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-8">
        <!-- Simulator Form (7 cols) -->
        <div class="lg:col-span-7 bg-white rounded-2xl p-6 shadow-sm border border-gray-100">
            <div class="flex items-center justify-between mb-6">
                <h2 class="text-lg font-bold text-gray-800 flex items-center">
                    <svg class="w-5 h-5 mr-2 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4"></path></svg>
                    Simulator Pra-Checkout Pesanan
                </h2>
                <span class="text-xs text-gray-500">Real-time Portable RF Inference</span>
            </div>

            <!-- 1-Click Scenario Presets -->
            <div class="mb-4 flex flex-wrap gap-2 items-center no-print">
                <span class="text-xs font-semibold text-gray-500">Preset Skenario:</span>
                <button type="button" onclick="applyPreset('cod')" class="px-3 py-1.5 bg-red-50 hover:bg-red-100 text-red-700 text-xs font-semibold rounded-full border border-red-200 transition">Skenario: COD Risiko Tinggi</button>
                <button type="button" onclick="applyPreset('reguler')" class="px-3 py-1.5 bg-emerald-50 hover:bg-emerald-100 text-emerald-700 text-xs font-semibold rounded-full border border-emerald-200 transition">Skenario: Reguler Aman</button>
            </div>

            <form action="{{ route('cancellation.index') }}" method="GET" class="space-y-4">
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                        <label class="block text-xs font-semibold text-gray-600 mb-1">Metode Pembayaran</label>
                        <select name="metode_pembayaran" class="w-full rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm p-2.5 border">
                            @foreach($featureSchema['pay'] ?? [] as $payOpt)
                                <option value="{{ $payOpt }}" {{ ($inputs['metode_pembayaran'] ?? '') == $payOpt ? 'selected' : '' }}>{{ $payOpt }}</option>
                            @endforeach
                        </select>
                    </div>

                    <div>
                        <label class="block text-xs font-semibold text-gray-600 mb-1">Opsi Pengiriman</label>
                        <select name="opsi_pengiriman" class="w-full rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm p-2.5 border">
                            @foreach($featureSchema['ship'] ?? [] as $shipOpt)
                                <option value="{{ $shipOpt }}" {{ ($inputs['opsi_pengiriman'] ?? '') == $shipOpt ? 'selected' : '' }}>{{ $shipOpt }}</option>
                            @endforeach
                        </select>
                    </div>

                    <div>
                        <label class="block text-xs font-semibold text-gray-600 mb-1">Provinsi Tujuan</label>
                        <select name="provinsi" class="w-full rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm p-2.5 border">
                            @foreach($featureSchema['prov'] ?? [] as $provOpt)
                                <option value="{{ $provOpt }}" {{ ($inputs['provinsi'] ?? '') == $provOpt ? 'selected' : '' }}>{{ $provOpt }}</option>
                            @endforeach
                        </select>
                    </div>

                    <div>
                        <label class="block text-xs font-semibold text-gray-600 mb-1">Kategori Utama Produk</label>
                        <select name="primary_category" class="w-full rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm p-2.5 border">
                            @foreach($featureSchema['primary_cat'] ?? [] as $catOpt)
                                <option value="{{ $catOpt }}" {{ ($inputs['primary_category'] ?? '') == $catOpt ? 'selected' : '' }}>{{ $catOpt }}</option>
                            @endforeach
                        </select>
                    </div>

                    <div>
                        <label class="block text-xs font-semibold text-gray-600 mb-1">Total Qty (Jumlah Item)</label>
                        <input type="number" name="total_qty" min="1" max="100" value="{{ $inputs['total_qty'] ?? 1 }}" class="w-full rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm p-2.5 border">
                    </div>

                    <div>
                        <label class="block text-xs font-semibold text-gray-600 mb-1">Total Berat (gram)</label>
                        <input type="number" name="total_weight_gr" min="10" max="50000" value="{{ $inputs['total_weight_gr'] ?? 500 }}" class="w-full rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm p-2.5 border">
                    </div>

                    <div>
                        <label class="block text-xs font-semibold text-gray-600 mb-1">Perkiraan Ongkir (Rp)</label>
                        <input type="number" name="Perkiraan Ongkos Kirim" min="0" max="1000000" value="{{ $inputs['Perkiraan Ongkos Kirim'] ?? 15000 }}" class="w-full rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm p-2.5 border">
                    </div>

                    <div>
                        <label class="block text-xs font-semibold text-gray-600 mb-1">Total Diskon (Rp)</label>
                        <input type="number" name="Total Diskon" min="0" max="500000" value="{{ $inputs['Total Diskon'] ?? 0 }}" class="w-full rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm p-2.5 border">
                    </div>

                    <div>
                        <label class="block text-xs font-semibold text-gray-600 mb-1">Jam Pesan (0 - 23)</label>
                        <input type="number" name="order_hour" min="0" max="23" value="{{ $inputs['order_hour'] ?? 14 }}" class="w-full rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm p-2.5 border">
                    </div>

                    <div>
                        <label class="block text-xs font-semibold text-gray-600 mb-1">Hari Pesan (0=Senin ... 6=Minggu)</label>
                        <input type="number" name="order_dayofweek" min="0" max="6" value="{{ $inputs['order_dayofweek'] ?? 2 }}" class="w-full rounded-lg border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-sm p-2.5 border">
                    </div>
                </div>

                <div class="pt-4 flex items-center justify-end space-x-3">
                    <button type="submit" class="no-print inline-flex items-center px-6 py-3 border border-transparent text-sm font-medium rounded-xl shadow-sm text-white bg-blue-600 hover:bg-blue-700 focus:outline-none transition-colors">
                        <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"></path></svg>
                        Hitung Prediksi Risiko
                    </button>
                </div>
            </form>
        </div>

        <!-- Prediction Result Panel (5 cols) -->
        <div class="lg:col-span-5 bg-white rounded-2xl p-6 shadow-sm border border-gray-100 flex flex-col justify-between">
            <div>
                <h2 class="text-lg font-bold text-gray-800 mb-4 flex items-center">
                    <svg class="w-5 h-5 mr-2 text-indigo-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"></path></svg>
                    Hasil Analisis & Rekomendasi
                </h2>

                @if($prediction)
                    @php
                        $prob = $prediction['probability'] * 100;
                        $statusClass = $prob >= 60 ? 'bg-red-100 text-red-800 border-red-200' : ($prob >= 30 ? 'bg-amber-100 text-amber-800 border-amber-200' : 'bg-emerald-100 text-emerald-800 border-emerald-200');
                        $statusLabel = $prob >= 60 ? 'Berisiko Tinggi' : ($prob >= 30 ? 'Waspada' : 'Aman');
                    @endphp

                    <div class="space-y-6">
                        <!-- Probability Gauge / Bar -->
                        <div class="bg-gray-50 rounded-xl p-4 border border-gray-100">
                            <div class="flex justify-between items-center mb-2">
                                <span class="text-sm font-semibold text-gray-600">Probabilitas Pembatalan</span>
                                <span class="text-2xl font-black text-gray-900">{{ number_format($prob, 1) }}%</span>
                            </div>
                            <div class="w-full bg-gray-200 rounded-full h-3">
                                <div class="h-3 rounded-full {{ $prob >= 60 ? 'bg-red-600' : ($prob >= 30 ? 'bg-amber-500' : 'bg-emerald-500') }}" style="width: {{ min(100, $prob) }}%"></div>
                            </div>
                            <div class="mt-3 flex items-center justify-between">
                                <span class="text-xs text-gray-500">Status Klasifikasi:</span>
                                <span class="px-3 py-1 rounded-full text-xs font-bold border {{ $statusClass }}">
                                    {{ $prediction['label'] }} ({{ $statusLabel }})
                                </span>
                            </div>
                        </div>

                        <!-- Recommendations -->
                        <div class="space-y-2">
                            <h4 class="text-xs font-bold uppercase tracking-wider text-gray-500">Rekomendasi Tindakan</h4>
                            @if($prob >= 60)
                                <div class="p-3 bg-red-50 border border-red-100 rounded-xl text-xs text-red-700">
                                    ⚠️ <strong>Risiko Batal Sangat Tinggi:</strong> Hindari metode pembayaran COD untuk parameter ini. Disarankan menawarkan Voucher Diskon Tambahan atau konfirmasi via WhatsApp sebelum pengiriman.
                                </div>
                            @elseif($prob >= 30)
                                <div class="p-3 bg-amber-50 border border-amber-100 rounded-xl text-xs text-amber-700">
                                    ⚡ <strong>Waspada:</strong> Perhatikan estimasi ongkir dan pemilihan kurir (beberapa ekspedisi memiliki tingkat retur/batal lebih tinggi). Pastikan resi cepat terupdate.
                                </div>
                            @else
                                <div class="p-3 bg-emerald-50 border border-emerald-100 rounded-xl text-xs text-emerald-750">
                                    ✅ <strong>Aman:</strong> Karakteristik pesanan ini memiliki probabilitas pembatalan rendah. Lanjutkan proses fulfillment standar.
                                </div>
                            @endif
                        </div>
                    </div>
                @else
                    <div class="text-center py-12">
                        <svg class="w-12 h-12 text-gray-300 mx-auto mb-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"></path></svg>
                        <p class="text-sm text-gray-500">Silakan klik tombol "Hitung Prediksi Risiko" di samping untuk menjalankan simulasi.</p>
                    </div>
                @endif
            </div>

            <!-- Save to Simulation History Button -->
            @if($prediction)
                <div class="mt-6 pt-4 border-t border-gray-100">
                    <button onclick="saveSimulation()" class="no-print w-full inline-flex justify-center items-center px-4 py-2.5 border border-gray-300 shadow-sm text-sm font-medium rounded-xl text-gray-700 bg-white hover:bg-gray-50 focus:outline-none transition-colors">
                        <svg class="w-4 h-4 mr-2 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7H5a2 2 0 00-2 2v9a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-3m-1 4l-3 3m0 0l-3-3m3 3V4"></path></svg>
                        Simpan ke Riwayat Simulasi
                    </button>
                </div>
            @endif
        </div>
    </div>

    <!-- 3. Visualizations & Tables Grid -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <!-- Scenario Comparison Table -->
        <div class="bg-white rounded-2xl p-6 shadow-sm border border-gray-100">
            <h3 class="text-base font-bold text-gray-800 mb-4">Perbandingan Skenario Model (Baseline vs SMOTE vs Tuned)</h3>
            <div class="overflow-x-auto">
                <table class="min-w-full divide-y divide-gray-200 text-sm">
                    <thead class="bg-gray-50 text-gray-500 uppercase text-xs">
                        <tr>
                            <th class="px-4 py-3 text-left">Model Skenario</th>
                            <th class="px-4 py-3 text-center">Akurasi</th>
                            <th class="px-4 py-3 text-center">Precision</th>
                            <th class="px-4 py-3 text-center">Recall</th>
                            <th class="px-4 py-3 text-center">ROC-AUC</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-gray-200 bg-white text-gray-700">
                        @foreach($rf['scenarios'] ?? [] as $sc)
                            <tr class="{{ $sc['model'] === 'RF Tuned + Balanced' ? 'bg-blue-50/50 font-semibold' : '' }}">
                                <td class="px-4 py-3">
                                    {{ $sc['model'] }}
                                    @if($sc['model'] === 'RF Tuned + Balanced')
                                        <span class="ml-2 px-2 py-0.5 text-xs bg-blue-600 text-white rounded-full">Selected</span>
                                    @endif
                                </td>
                                <td class="px-4 py-3 text-center">{{ number_format($sc['accuracy'], 2) }}%</td>
                                <td class="px-4 py-3 text-center">{{ number_format($sc['precision'], 2) }}%</td>
                                <td class="px-4 py-3 text-center">{{ number_format($sc['recall'], 2) }}%</td>
                                <td class="px-4 py-3 text-center text-blue-600 font-bold">{{ number_format($sc['roc_auc'], 4) }}</td>
                            </tr>
                        @endforeach
                    </tbody>
                </table>
            </div>
        </div>

        <!-- Feature Importance Chart -->
        <div class="bg-white rounded-2xl p-6 shadow-sm border border-gray-100">
            <h3 class="text-base font-bold text-gray-800 mb-4">Top-12 Feature Importance (Random Forest)</h3>
            <div class="relative h-72">
                <canvas id="featureImportanceChart"></canvas>
            </div>
        </div>
    </div>

    <!-- 4. Rates Tables (Payment & Shipping Cancellation Rates) -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <!-- Payment Rates -->
        <div class="bg-white rounded-2xl p-6 shadow-sm border border-gray-100">
            <h3 class="text-base font-bold text-gray-800 mb-4">Rasio Batal Berdasarkan Metode Pembayaran</h3>
            <div class="overflow-x-auto max-h-80 overflow-y-auto">
                <table class="min-w-full divide-y divide-gray-200 text-xs">
                    <thead class="bg-gray-50 text-gray-500 uppercase sticky top-0">
                        <tr>
                            <th class="px-3 py-2 text-left">Metode Pembayaran</th>
                            <th class="px-3 py-2 text-center">Total Pesanan</th>
                            <th class="px-3 py-2 text-center">Batal</th>
                            <th class="px-3 py-2 text-center">Rasio Batal</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-gray-200 text-gray-700">
                        @foreach($rf['pay_rates'] ?? [] as $pr)
                            <tr>
                                <td class="px-3 py-2 font-medium">{{ $pr['Metode Pembayaran'] }}</td>
                                <td class="px-3 py-2 text-center">{{ number_format($pr['total']) }}</td>
                                <td class="px-3 py-2 text-center text-red-600">{{ number_format($pr['cancelled']) }}</td>
                                <td class="px-3 py-2 text-center font-bold {{ $pr['rate'] > 20 ? 'text-red-600' : 'text-gray-900' }}">
                                    {{ number_format($pr['rate'], 2) }}%
                                </td>
                            </tr>
                        @endforeach
                    </tbody>
                </table>
            </div>
        </div>

        <!-- Shipping Rates -->
        <div class="bg-white rounded-2xl p-6 shadow-sm border border-gray-100">
            <h3 class="text-base font-bold text-gray-800 mb-4">Rasio Batal Berdasarkan Opsi Pengiriman</h3>
            <div class="overflow-x-auto max-h-80 overflow-y-auto">
                <table class="min-w-full divide-y divide-gray-200 text-xs">
                    <thead class="bg-gray-50 text-gray-500 uppercase sticky top-0">
                        <tr>
                            <th class="px-3 py-2 text-left">Opsi Pengiriman</th>
                            <th class="px-3 py-2 text-center">Total Pesanan</th>
                            <th class="px-3 py-2 text-center">Batal</th>
                            <th class="px-3 py-2 text-center">Rasio Batal</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-gray-200 text-gray-700">
                        @foreach($rf['ship_rates'] ?? [] as $sr)
                            <tr>
                                <td class="px-3 py-2 font-medium">{{ $sr['opsi_pengiriman_grp'] }}</td>
                                <td class="px-3 py-2 text-center">{{ number_format($sr['total']) }}</td>
                                <td class="px-3 py-2 text-center text-red-600">{{ number_format($sr['cancelled']) }}</td>
                                <td class="px-3 py-2 text-center font-bold {{ $sr['rate'] > 20 ? 'text-red-600' : 'text-gray-900' }}">
                                    {{ number_format($sr['rate'], 2) }}%
                                </td>
                            </tr>
                        @endforeach
                    </tbody>
                </table>
            </div>
        </div>
    </div>

</div>
@endsection

@section('scripts')
<script>
    function applyPreset(type) {
        const form = document.querySelector('form');
        if (!form) return;
        
        if (type === 'cod') {
            form.querySelector('[name="metode_pembayaran"]').value = 'COD (Bayar di Tempat)';
            form.querySelector('[name="opsi_pengiriman"]').value = 'Hemat Kargo';
            form.querySelector('[name="provinsi"]').value = 'SUMATERA UTARA';
            form.querySelector('[name="primary_category"]').value = 'Celengan';
            form.querySelector('[name="total_qty"]').value = '1';
            form.querySelector('[name="total_weight_gr"]').value = '500';
            form.querySelector('[name="Perkiraan Ongkos Kirim"]').value = '35000';
            form.querySelector('[name="Total Diskon"]').value = '0';
            form.querySelector('[name="order_hour"]').value = '23';
            form.querySelector('[name="order_dayofweek"]').value = '6';
        } else if (type === 'reguler') {
            form.querySelector('[name="metode_pembayaran"]').value = 'Saldo ShopeePay';
            form.querySelector('[name="opsi_pengiriman"]').value = 'Reguler (Cashless)-SPX Standard';
            form.querySelector('[name="provinsi"]').value = 'DKI JAKARTA';
            form.querySelector('[name="primary_category"]').value = 'Lunch Box / Rantang';
            form.querySelector('[name="total_qty"]').value = '3';
            form.querySelector('[name="total_weight_gr"]').value = '1200';
            form.querySelector('[name="Perkiraan Ongkos Kirim"]').value = '9000';
            form.querySelector('[name="Total Diskon"]').value = '5000';
            form.querySelector('[name="order_hour"]').value = '10';
            form.querySelector('[name="order_dayofweek"]').value = '2';
        }

        const submitBtn = form.querySelector('button[type="submit"]');
        if (submitBtn) {
            submitBtn.classList.add('ring-4', 'ring-blue-400', 'transition-all');
            setTimeout(() => {
                submitBtn.classList.remove('ring-4', 'ring-blue-400');
            }, 1200);
        }
    }

    // Feature Importance Chart
    const fiData = @json(array_slice($rf['feature_importance'] ?? [], 0, 12));
    const ctx = document.getElementById('featureImportanceChart').getContext('2d');
    
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: fiData.map(item => item.name),
            datasets: [{
                label: 'Importance Score (%)',
                data: fiData.map(item => item.val),
                backgroundColor: '#2563EB',
                borderRadius: 6
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                x: { grid: { display: false } },
                y: { grid: { display: false } }
            }
        }
    });

    function saveSimulation() {
        const payload = {
            module: 'rf',
            title: 'Simulasi Risiko Pembatalan',
            inputs: @json($inputs),
            result: @json($prediction),
            notes: 'Probabilitas batal: {{ $prediction ? number_format($prediction['probability'] * 100, 1) . '%' : '-' }}'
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
            alert('Simulasi berhasil disimpan ke riwayat!');
        })
        .catch(err => {
            console.error(err);
            alert('Gagal menyimpan simulasi.');
        });
    }
</script>
@endsection
