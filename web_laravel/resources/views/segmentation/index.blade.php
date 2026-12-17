@extends('layouts.app')

@section('title', 'Segmentasi Profil Transaksi / K-Means')
@section('page_title', 'Segmentasi Profil Transaksi / K-Means')

@section('content')
<div class="space-y-8 pb-12">

    <!-- 1. 4 Validation Metric Cards -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <!-- Card 1: Sample Size -->
        <div class="bg-white rounded-xl border border-slate-200/80 p-6 shadow-xs hover:border-blue-300 transition flex items-center justify-between">
            <div>
                <p class="text-xs font-semibold uppercase tracking-wider text-gray-400 flex items-center">
                    <span>Total Sampel Transaksi</span>
                    <span class="relative inline-flex items-center group cursor-help no-print ml-1.5">
                        <span class="w-4 h-4 rounded-full bg-slate-200 text-slate-600 text-[10px] font-bold flex items-center justify-center">i</span>
                        <span class="absolute top-full left-0 mt-2 pointer-events-none hidden group-hover:block bg-slate-900 text-white text-[11px] leading-relaxed rounded-lg p-2.5 shadow-xl w-56 z-50 normal-case font-normal tracking-normal">
                            Total transaksi valid yang telah dibersihkan untuk melatih klasterisasi K-Means.
                        </span>
                    </span>
                </p>
                <h3 class="text-3xl font-extrabold text-gray-900 mt-2 tabular-nums">{{ number_format($kmeans['n_samples'] ?? 17594, 0, ',', '.') }}</h3>
                <span class="inline-flex items-center mt-2 px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                    Cleaned & Filtered
                </span>
            </div>
            <div class="p-3 bg-blue-50 rounded-xl text-blue-600 shrink-0">
                <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"></path></svg>
            </div>
        </div>

        <!-- Card 2: K Optimal -->
        <div class="bg-white rounded-xl border border-slate-200/80 p-6 shadow-xs hover:border-blue-300 transition flex items-center justify-between">
            <div>
                <p class="text-xs font-semibold uppercase tracking-wider text-gray-400 flex items-center">
                    <span>Klaster Optimal (K)</span>
                    <span class="relative inline-flex items-center group cursor-help no-print ml-1.5">
                        <span class="w-4 h-4 rounded-full bg-slate-200 text-slate-600 text-[10px] font-bold flex items-center justify-center">i</span>
                        <span class="absolute top-full left-1/2 -translate-x-1/2 mt-2 pointer-events-none hidden group-hover:block bg-slate-900 text-white text-[11px] leading-relaxed rounded-lg p-2.5 shadow-xl w-56 z-50 normal-case font-normal tracking-normal">
                            Jumlah segmen pelanggan paling optimal hasil evaluasi metode Elbow & Silhouette.
                        </span>
                    </span>
                </p>
                <h3 class="text-3xl font-extrabold text-gray-900 mt-2 tabular-nums">K = {{ $kmeans['k_optimal'] ?? 4 }}</h3>
                <span class="inline-flex items-center mt-2 px-2.5 py-0.5 rounded-full text-xs font-medium bg-indigo-100 text-indigo-800">
                    Elbow & Silhouette Validated
                </span>
            </div>
            <div class="p-3 bg-indigo-50 rounded-xl text-indigo-600 shrink-0">
                <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z"></path></svg>
            </div>
        </div>

        <!-- Card 3: Silhouette Score -->
        <div class="bg-white rounded-xl border border-slate-200/80 p-6 shadow-xs hover:border-blue-300 transition flex items-center justify-between">
            <div>
                <p class="text-xs font-semibold uppercase tracking-wider text-gray-400 flex items-center">
                    <span>Silhouette Score (K=4)</span>
                    <span class="relative inline-flex items-center group cursor-help no-print ml-1.5">
                        <span class="w-4 h-4 rounded-full bg-slate-200 text-slate-600 text-[10px] font-bold flex items-center justify-center">i</span>
                        <span class="absolute top-full left-1/2 -translate-x-1/2 mt-2 pointer-events-none hidden group-hover:block bg-slate-900 text-white text-[11px] leading-relaxed rounded-lg p-2.5 shadow-xl w-56 z-50 normal-case font-normal tracking-normal">
                            Mengukur seberapa padat dan terpisah antar klaster. Nilai mendekati 1 menandakan pemisahan segmen makin baik.
                        </span>
                    </span>
                </p>
                <h3 class="text-3xl font-extrabold text-gray-900 mt-2 tabular-nums">{{ number_format($kmeans['silhouette_k4'] ?? 0.4447, 4) }}</h3>
                <span class="inline-flex items-center mt-2 px-2.5 py-0.5 rounded-full text-xs font-medium bg-emerald-100 text-emerald-800">
                    Reasonable Structure
                </span>
            </div>
            <div class="p-3 bg-emerald-50 rounded-xl text-emerald-600 shrink-0">
                <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>
            </div>
        </div>

        <!-- Card 4: DBI -->
        <div class="bg-white rounded-xl border border-slate-200/80 p-6 shadow-xs hover:border-blue-300 transition flex items-center justify-between">
            <div>
                <p class="text-xs font-semibold uppercase tracking-wider text-gray-400 flex items-center">
                    <span>Davies-Bouldin (DBI)</span>
                    <span class="relative inline-flex items-center group cursor-help no-print ml-1.5">
                        <span class="w-4 h-4 rounded-full bg-slate-200 text-slate-600 text-[10px] font-bold flex items-center justify-center">i</span>
                        <span class="absolute top-full right-0 mt-2 pointer-events-none hidden group-hover:block bg-slate-900 text-white text-[11px] leading-relaxed rounded-lg p-2.5 shadow-xl w-56 z-50 normal-case font-normal tracking-normal">
                            Mengukur tingkat tumpang tindih antar klaster. Semakin kecil nilainya, semakin tegas batas antar segmen.
                        </span>
                    </span>
                </p>
                <h3 class="text-3xl font-extrabold text-gray-900 mt-2 tabular-nums">{{ number_format($kmeans['dbi_k4'] ?? 0.9207, 4) }}</h3>
                <span class="inline-flex items-center mt-2 px-2.5 py-0.5 rounded-full text-xs font-medium bg-purple-100 text-purple-800">
                    Compact & Well Separated
                </span>
            </div>
            <div class="p-3 bg-purple-50 rounded-xl text-purple-600 shrink-0">
                <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6"></path></svg>
            </div>
        </div>
    </div>

    <!-- 2. Simulator & Result Panel -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-8">
        <!-- Simulator Form (7 cols) -->
        <div class="lg:col-span-7 bg-white rounded-2xl p-6 shadow-xs border border-slate-200/80 flex flex-col justify-between">
            <div>
                <div class="flex items-center justify-between mb-4">
                    <h2 class="text-lg font-bold text-gray-800 flex items-center">
                        <svg class="w-5 h-5 mr-2 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4"></path></svg>
                        Simulator Profil Klaster Transaksi
                    </h2>
                    <span class="text-xs text-gray-500">Euclidean Centroid Inference</span>
                </div>

                <!-- 1-Click Scenario Presets -->
                <div class="no-print mb-5 pb-4 border-b border-slate-100">
                    <span class="block text-[11px] font-semibold uppercase tracking-wider text-slate-400 mb-2">Skenario Cepat (1-Klik)</span>
                    <div class="flex flex-wrap gap-2">
                        <button type="button" onclick="applySegmentPreset('eceran')" class="px-3 py-1.5 rounded-full text-xs font-medium bg-blue-50 text-blue-700 border border-blue-200 hover:bg-blue-100 transition">
                            Eceran Ringan
                        </button>
                        <button type="button" onclick="applySegmentPreset('campuran')" class="px-3 py-1.5 rounded-full text-xs font-medium bg-purple-50 text-purple-700 border border-purple-200 hover:bg-purple-100 transition">
                            Keranjang Campuran
                        </button>
                        <button type="button" onclick="applySegmentPreset('grosir')" class="px-3 py-1.5 rounded-full text-xs font-medium bg-emerald-50 text-emerald-700 border border-emerald-200 hover:bg-emerald-100 transition">
                            Grosir Ekonomis
                        </button>
                        <button type="button" onclick="applySegmentPreset('premium')" class="px-3 py-1.5 rounded-full text-xs font-medium bg-amber-50 text-amber-700 border border-amber-200 hover:bg-amber-100 transition">
                            Transaksi Premium
                        </button>
                    </div>
                </div>

                <form id="segmentForm" action="{{ route('segmentation.index') }}" method="GET" class="space-y-4">
                    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div>
                            <label class="block text-xs font-semibold text-gray-600 mb-1">Total Qty (Jumlah Item)</label>
                            <input type="number" name="total_qty" min="1" max="100" value="{{ $inputs['total_qty'] ?? 1 }}" class="w-full rounded-lg border-gray-300 shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 text-sm p-2.5 border tabular-nums" required>
                        </div>

                        <div>
                            <label class="block text-xs font-semibold text-gray-600 mb-1">Total Berat (gram)</label>
                            <input type="number" name="total_weight_gr" min="10" max="50000" value="{{ $inputs['total_weight_gr'] ?? 500 }}" class="w-full rounded-lg border-gray-300 shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 text-sm p-2.5 border tabular-nums" required>
                        </div>

                        <div>
                            <label class="block text-xs font-semibold text-gray-600 mb-1">Jumlah Kategori Produk</label>
                            <input type="number" name="num_product_categories" min="1" max="10" value="{{ $inputs['num_product_categories'] ?? 1 }}" class="w-full rounded-lg border-gray-300 shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 text-sm p-2.5 border tabular-nums" required>
                        </div>

                        <div>
                            <label class="block text-xs font-semibold text-gray-600 mb-1">Total Pembayaran (Rp)</label>
                            <input type="number" name="Total Pembayaran" min="5000" max="10000000" value="{{ $inputs['Total Pembayaran'] ?? 50000 }}" class="w-full rounded-lg border-gray-300 shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 text-sm p-2.5 border tabular-nums" required>
                        </div>
                    </div>

                    <div class="pt-5 mt-5 border-t border-slate-100 flex items-center justify-between gap-4">
                        <span class="text-xs text-gray-500">*Harga rata-rata per item dihitung otomatis dari Total Pembayaran & Qty.</span>
                        <button type="submit" id="segmentSubmitBtn" class="no-print shrink-0 inline-flex items-center px-6 py-2.5 border border-transparent text-sm font-medium rounded-xl shadow-sm text-white bg-blue-600 hover:bg-blue-700 focus:outline-none transition-all">
                            <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"></path></svg>
                            Prediksi Klaster
                        </button>
                    </div>
                </form>
            </div>
        </div>

        <!-- Result Panel (5 cols) -->
        <div class="lg:col-span-5 bg-white rounded-2xl p-6 shadow-xs border border-slate-200/80 flex flex-col justify-between">
            <div>
                <h2 class="text-lg font-bold text-gray-800 mb-4 flex items-center">
                    <svg class="w-5 h-5 mr-2 text-indigo-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"></path></svg>
                    Hasil Segmentasi Klaster
                </h2>

                @if($prediction)
                    @php
                        $clusterId = $prediction['cluster'];
                        $profile = $prediction['profile'];
                        $colors = [
                            0 => 'bg-blue-100 text-blue-800 border-blue-200',
                            1 => 'bg-purple-100 text-purple-800 border-purple-200',
                            2 => 'bg-emerald-100 text-emerald-800 border-emerald-200',
                            3 => 'bg-amber-100 text-amber-800 border-amber-200',
                        ];
                        $badgeClass = $colors[$clusterId] ?? 'bg-gray-100 text-gray-800 border-gray-200';
                    @endphp

                    <div class="space-y-4">
                        <div class="p-4 bg-gray-50 rounded-xl border border-gray-100 flex items-center justify-between gap-2">
                            <div>
                                <span class="text-xs font-semibold text-gray-500 uppercase">Klaster Terpilih</span>
                                <h3 class="text-xl font-black text-gray-900 mt-0.5">Klaster {{ $clusterId }}: {{ $profile['name'] ?? '-' }}</h3>
                            </div>
                            <span class="shrink-0 px-3 py-1 rounded-full text-xs font-bold border tabular-nums {{ $badgeClass }}">
                                {{ $profile['pct'] ?? 0 }}% Populasi
                            </span>
                        </div>

                        <!-- Euclidean distances -->
                        <div>
                            <h4 class="text-xs font-bold uppercase tracking-wider text-gray-500 mb-2">Jarak Euclidean ke Centroid</h4>
                            <div class="grid grid-cols-2 gap-2 text-xs tabular-nums">
                                @foreach($prediction['distances'] as $cIdx => $dist)
                                    <div class="p-2 rounded-lg border {{ $cIdx == $clusterId ? 'bg-blue-50 border-blue-200 font-bold text-blue-900' : 'bg-gray-50 border-gray-100 text-gray-600' }}">
                                        Klaster {{ $cIdx }}: <strong>{{ number_format($dist, 3) }}</strong>
                                    </div>
                                @endforeach
                            </div>
                        </div>

                        <!-- Strategy -->
                        <div>
                            <h4 class="text-xs font-bold uppercase tracking-wider text-gray-500 mb-1">Strategi Pemasaran</h4>
                            <p class="text-xs text-gray-700 bg-indigo-50/50 p-3 rounded-xl border border-indigo-100/50 leading-relaxed">
                                {{ $profile['strategy'] ?? '-' }}
                            </p>
                        </div>
                    </div>
                @else
                    <div class="py-12 text-center text-gray-400 text-sm">
                        Silakan pilih skenario cepat atau masukkan parameter transaksi lalu klik "Prediksi Klaster".
                    </div>
                @endif
            </div>

            @if($prediction)
                <div class="mt-5 pt-4 border-t border-slate-100 no-print">
                    <button type="button" onclick="saveSimulation()" class="w-full inline-flex justify-center items-center px-4 py-2.5 border border-slate-300 shadow-xs text-sm font-medium rounded-xl text-slate-700 bg-white hover:bg-slate-50 focus:outline-none transition-colors">
                        <svg class="w-4 h-4 mr-2 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7H5a2 2 0 00-2 2v9a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-3m-1 4l-3 3m0 0l-3-3m3 3V4"></path></svg>
                        Simpan ke Riwayat Simulasi
                    </button>
                </div>
            @endif
        </div>
    </div>

    <!-- 3. Evaluation Charts & Cluster Profiles -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <!-- Chart A: Elbow & Silhouette/DBI Evaluation -->
        <div class="bg-white rounded-2xl p-6 shadow-xs border border-slate-200/80">
            <div class="flex items-center justify-between mb-4">
                <h3 class="text-base font-bold text-gray-800">Evaluasi K (2 s.d. 10) — WCSS & Silhouette</h3>
                <span class="text-xs text-gray-400">Optimal K=4</span>
            </div>
            <div class="relative h-72">
                <canvas id="evalChart"></canvas>
            </div>
        </div>

        <!-- Chart B: 2D PCA Scatter Plot -->
        <div class="bg-white rounded-2xl p-6 shadow-xs border border-slate-200/80">
            <div class="flex items-center justify-between mb-4">
                <h3 class="text-base font-bold text-gray-800">Scatter Plot 2D (PCA Projection)</h3>
                <span class="text-xs text-gray-400">200 Sampel + Titik Simulasi</span>
            </div>
            <div class="relative h-72">
                <canvas id="scatterChart"></canvas>
            </div>
        </div>
    </div>

    <!-- 4. 4 Cluster Profile Cards -->
    <div class="space-y-4">
        <h3 class="text-lg font-bold text-gray-800">Profil Rinci 4 Klaster Transaksi</h3>
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            @foreach($kmeans['profiles'] as $prof)
                @php
                    $cardColors = [
                        0 => 'border-blue-200 bg-blue-50/30 text-blue-900',
                        1 => 'border-purple-200 bg-purple-50/30 text-purple-900',
                        2 => 'border-emerald-200 bg-emerald-50/30 text-emerald-900',
                        3 => 'border-amber-200 bg-amber-50/30 text-amber-900',
                    ];
                    $cardClass = $cardColors[$prof['id']] ?? 'border-gray-200 bg-white text-gray-900';
                @endphp
                <div class="bg-white rounded-2xl p-6 shadow-xs border {{ $cardClass }} flex flex-col justify-between">
                    <div>
                        <div class="flex items-center justify-between mb-3">
                            <span class="px-2.5 py-0.5 rounded-full text-xs font-bold bg-white shadow-sm border">
                                Klaster {{ $prof['id'] }}
                            </span>
                            <span class="text-sm font-extrabold text-gray-700 tabular-nums">{{ $prof['pct'] }}% ({{ number_format($prof['count'], 0, ',', '.') }})</span>
                        </div>
                        <h4 class="text-base font-bold text-gray-900 mb-2">{{ $prof['name'] }}</h4>
                        <div class="space-y-1.5 text-xs text-gray-600 mb-4 tabular-nums">
                            <div class="flex justify-between">
                                <span class="text-gray-400">Rata-rata Qty:</span>
                                <span class="font-semibold">{{ $prof['mean_qty'] }} item</span>
                            </div>
                            <div class="flex justify-between">
                                <span class="text-gray-400">Rata-rata Berat:</span>
                                <span class="font-semibold">{{ number_format($prof['mean_wt'], 0, ',', '.') }} gr</span>
                            </div>
                            <div class="flex justify-between">
                                <span class="text-gray-400">Rata-rata Kategori:</span>
                                <span class="font-semibold">{{ $prof['mean_cats'] }}</span>
                            </div>
                            <div class="flex justify-between">
                                <span class="text-gray-400">Rata-rata Pembayaran:</span>
                                <span class="font-semibold">Rp{{ number_format($prof['mean_pay'], 0, ',', '.') }}</span>
                            </div>
                            <div class="flex justify-between">
                                <span class="text-gray-400">Top Pembayaran:</span>
                                <span class="font-semibold truncate max-w-[120px]">{{ $prof['top_payment'] }}</span>
                            </div>
                            <div class="flex justify-between">
                                <span class="text-gray-400">Top Provinsi:</span>
                                <span class="font-semibold">{{ $prof['top_province'] }}</span>
                            </div>
                        </div>
                    </div>
                    <div class="bg-slate-50 border border-slate-100 rounded-lg p-3 text-xs leading-relaxed text-slate-600">
                        "{{ $prof['strategy'] }}"
                    </div>
                </div>
            @endforeach
        </div>
    </div>

    <!-- 5. Simulation History Table -->
    <div class="bg-white rounded-2xl shadow-xs border border-slate-200/80 overflow-hidden">
        <div class="p-6 border-b border-gray-100 flex items-center justify-between">
            <h3 class="text-lg font-bold text-gray-800">Riwayat Simulasi K-Means</h3>
            <span class="text-xs text-gray-400">Tersimpan di SQLite</span>
        </div>
        <div class="overflow-x-auto">
            <table class="w-full text-left">
                <thead>
                    <tr class="bg-gray-50 text-xs font-bold text-gray-500 uppercase tracking-wider">
                        <th class="px-6 py-4">Judul</th>
                        <th class="px-6 py-4">Input Parameter</th>
                        <th class="px-6 py-4">Hasil Klaster</th>
                        <th class="px-6 py-4">Waktu</th>
                    </tr>
                </thead>
                <tbody class="divide-y divide-gray-100">
                    @forelse($simulationLogs as $sim)
                    <tr class="text-sm hover:bg-gray-50 transition-colors">
                        <td class="px-6 py-4 font-medium text-gray-700">{{ $sim->title }}</td>
                        <td class="px-6 py-4 text-xs text-gray-500 tabular-nums">
                            Qty: {{ $sim->inputs['total_qty'] ?? '-' }}, Berat: {{ $sim->inputs['total_weight_gr'] ?? '-' }}gr, Bayar: Rp{{ number_format($sim->inputs['Total Pembayaran'] ?? 0, 0, ',', '.') }}
                        </td>
                        <td class="px-6 py-4">
                            <span class="px-2.5 py-1 rounded-full text-xs font-bold bg-purple-100 text-purple-700">
                                Klaster {{ $sim->result['cluster'] ?? '-' }}: {{ $sim->result['profile']['name'] ?? '-' }}
                            </span>
                        </td>
                        <td class="px-6 py-4 text-xs text-gray-400 whitespace-nowrap">{{ $sim->created_at->diffForHumans() }}</td>
                    </tr>
                    @empty
                    <tr>
                        <td colspan="4" class="px-6 py-10 text-center text-gray-400 italic">Belum ada riwayat simulasi K-Means.</td>
                    </tr>
                    @endforelse
                </tbody>
            </table>
        </div>
    </div>

</div>
@endsection

@section('scripts')
<script>
    // 0. 1-Click Scenario Presets (No Auto-Submit)
    function applySegmentPreset(type) {
        const form = document.getElementById('segmentForm');
        if (!form) return;

        const presets = {
            eceran:   { qty: 1, weight: 400,  cats: 1, pay: 22000 },
            campuran: { qty: 5, weight: 6500, cats: 3, pay: 75000 },
            grosir:   { qty: 8, weight: 3500, cats: 1, pay: 95000 },
            premium:  { qty: 1, weight: 4500, cats: 1, pay: 250000 }
        };

        const p = presets[type];
        if (!p) return;

        form.querySelector('[name="total_qty"]').value = p.qty;
        form.querySelector('[name="total_weight_gr"]').value = p.weight;
        form.querySelector('[name="num_product_categories"]').value = p.cats;
        form.querySelector('[name="Total Pembayaran"]').value = p.pay;

        const submitBtn = document.getElementById('segmentSubmitBtn');
        if (submitBtn) {
            submitBtn.classList.add('ring-4', 'ring-blue-400');
            setTimeout(() => {
                submitBtn.classList.remove('ring-4', 'ring-blue-400');
            }, 1200);
        }
    }

    // 1. Evaluation Chart (WCSS & Silhouette)
    const evalCtx = document.getElementById('evalChart').getContext('2d');
    const evalData = @json($kmeans);
    
    new Chart(evalCtx, {
        type: 'line',
        data: {
            labels: evalData.eval_k,
            datasets: [
                {
                    label: 'Silhouette Score',
                    data: evalData.eval_sil,
                    borderColor: '#2563EB',
                    backgroundColor: '#2563EB',
                    yAxisID: 'y',
                    tension: 0.1
                },
                {
                    label: 'DBI (Davies-Bouldin)',
                    data: evalData.eval_dbi,
                    borderColor: '#10B981',
                    backgroundColor: '#10B981',
                    yAxisID: 'y1',
                    tension: 0.1
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { grid: { display: false } },
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: { display: true, text: 'Silhouette Score' }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    grid: { drawOnChartArea: false },
                    title: { display: true, text: 'DBI (Lower is better)' }
                }
            }
        }
    });

    // 2. Scatter Plot 2D (PCA Projection)
    const scatterCtx = document.getElementById('scatterChart').getContext('2d');
    const rawScatter = @json($kmeans['scatter']);
    const userPCA = @json($prediction['pca'] ?? null);
    const userCluster = @json($prediction['cluster'] ?? null);

    // Group scatter points by cluster
    const clusterColors = ['#3B82F6', '#8B5CF6', '#10B981', '#F59E0B'];
    const datasets = [];

    for (let c = 0; c < 4; c++) {
        const points = rawScatter
            .filter(pt => pt.cluster === c)
            .map(pt => ({ x: pt.pc1, y: pt.pc2 }));
        
        datasets.push({
            label: 'Klaster ' + c,
            data: points,
            backgroundColor: clusterColors[c],
            pointRadius: 4,
            pointHoverRadius: 6
        });
    }

    if (userPCA) {
        datasets.push({
            label: 'Simulasi Anda (Klaster ' + userCluster + ')',
            data: [{ x: userPCA[0], y: userPCA[1] }],
            backgroundColor: '#DC2626',
            borderColor: '#000000',
            borderWidth: 2,
            pointRadius: 10,
            pointStyle: 'star'
        });
    }

    new Chart(scatterCtx, {
        type: 'scatter',
        data: { datasets: datasets },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { title: { display: true, text: 'Principal Component 1 (PC1)' }, grid: { display: false } },
                y: { title: { display: true, text: 'Principal Component 2 (PC2)' }, grid: { display: false } }
            }
        }
    });

    function saveSimulation() {
        const payload = {
            module: 'kmeans',
            title: 'Simulasi Segmentasi Klaster K-Means',
            inputs: @json($inputs),
            result: @json($prediction),
            notes: 'Klaster {{ $prediction ? $prediction['cluster'] . ': ' . $prediction['profile']['name'] : '-' }}'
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
            alert('Simulasi K-Means berhasil disimpan ke riwayat!');
            location.reload();
        })
        .catch(err => {
            console.error(err);
            alert('Gagal menyimpan simulasi.');
        });
    }
</script>
@endsection