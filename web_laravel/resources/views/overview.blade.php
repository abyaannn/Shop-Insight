@extends('layouts.app')

@section('title', 'Ringkasan Eksekutif')
@section('page_title', 'Ringkasan Eksekutif')

@section('content')
<div class="space-y-6">
    <!-- KPI Cards -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div class="bg-white rounded-xl border border-slate-200/80 shadow-xs hover:border-blue-300 transition p-6">
            <div class="flex items-center justify-between">
                <div>
                    <p class="text-sm font-medium text-gray-500">Total Pesanan</p>
                    <p class="text-2xl font-bold text-gray-900 mt-1 tabular-nums">{{ number_format($data['total_orders'] ?? 0, 0, ',', '.') }}</p>
                </div>
                <div class="bg-blue-50 p-3 rounded-xl">
                    <svg class="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z"></path></svg>
                </div>
            </div>
            <p class="text-xs text-gray-400 mt-4 tabular-nums">{{ number_format($data['total_raw_items'] ?? 0, 0, ',', '.') }} baris item mentah</p>
        </div>

        <div class="bg-white rounded-xl border border-slate-200/80 shadow-xs hover:border-blue-300 transition p-6">
            <div class="flex items-center justify-between">
                <div>
                    <p class="text-sm font-medium text-gray-500">Unit Terjual</p>
                    <p class="text-2xl font-bold text-gray-900 mt-1 tabular-nums">{{ number_format($data['total_units_sold'] ?? 0, 0, ',', '.') }}</p>
                </div>
                <div class="bg-green-50 p-3 rounded-xl">
                    <svg class="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4"></path></svg>
                </div>
            </div>
            <p class="text-xs text-green-600 mt-4 tabular-nums">Total Revenue: Rp {{ number_format(($data['total_revenue_completed_idr'] ?? 0) / 1000000, 1, ',', '.') }}jt</p>
        </div>

        <div class="bg-white rounded-xl border border-slate-200/80 shadow-xs hover:border-blue-300 transition p-6">
            <div class="flex items-center justify-between">
                <div>
                    <p class="text-sm font-medium text-gray-500">Rasio Pembatalan</p>
                    <p class="text-2xl font-bold text-red-600 mt-1 tabular-nums">{{ $data['cancel_rate_pct'] ?? '0' }}%</p>
                </div>
                <div class="bg-red-50 p-3 rounded-xl">
                    <svg class="w-6 h-6 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path></svg>
                </div>
            </div>
            <p class="text-xs text-gray-400 mt-4 tabular-nums">{{ number_format($data['cancelled_orders'] ?? 0, 0, ',', '.') }} pesanan dibatalkan</p>
        </div>

        <div class="bg-white rounded-xl border border-slate-200/80 shadow-xs hover:border-blue-300 transition p-6">
            <div class="flex items-center justify-between">
                <div>
                    <p class="text-sm font-medium text-gray-500">Efek Promo</p>
                    <p class="text-2xl font-bold text-indigo-600 mt-1 tabular-nums">{{ $data['promo']['multiplier'] ?? '1.0' }}x</p>
                </div>
                <div class="bg-indigo-50 p-3 rounded-xl">
                    <svg class="w-6 h-6 text-indigo-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6"></path></svg>
                </div>
            </div>
            <p class="text-xs text-indigo-600 mt-4">Lonjakan unit di Tanggal Kembar</p>
        </div>
    </div>

    <!-- Main Charts -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div class="lg:col-span-2 bg-white rounded-2xl shadow-sm border border-gray-100 p-6">
            <div class="flex items-center justify-between mb-6">
                <h3 class="text-lg font-bold text-gray-800">Tren Penjualan 24 Bulan</h3>
                <div class="flex bg-gray-100 p-1 rounded-lg">
                    <button onclick="updateTrend('qty')" id="btn-qty" class="px-3 py-1 text-xs font-medium rounded-md bg-white shadow-sm text-gray-800">Unit</button>
                    <button onclick="updateTrend('rev')" id="btn-rev" class="px-3 py-1 text-xs font-medium rounded-md text-gray-500 hover:text-gray-800">Omzet (Juta)</button>
                </div>
            </div>
            <div class="h-80">
                <canvas id="trendChart"></canvas>
            </div>
        </div>

        <div class="bg-white rounded-2xl shadow-sm border border-gray-100 p-6">
            <h3 class="text-lg font-bold text-gray-800 mb-6">Top 8 Kategori Produk</h3>
            <div class="h-80">
                <canvas id="categoryChart"></canvas>
            </div>
        </div>
    </div>

    <!-- Features & Simulation History -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <!-- Module Access -->
        <div class="space-y-6">
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
                <a href="{{ route('cancellation.index') }}" class="bg-white p-4 rounded-2xl border border-gray-100 hover:border-blue-500 transition-all shadow-sm group">
                    <div class="w-10 h-10 bg-blue-50 rounded-lg flex items-center justify-center text-blue-600 group-hover:bg-blue-600 group-hover:text-white transition-colors mb-4">
                        <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>
                    </div>
                    <h4 class="font-bold text-gray-800 text-sm">Risiko Batal</h4>
                    <p class="text-xs text-gray-500 mt-1">Random Forest</p>
                </a>
                <a href="{{ route('segmentation.index') }}" class="bg-white p-4 rounded-2xl border border-gray-100 hover:border-blue-500 transition-all shadow-sm group">
                    <div class="w-10 h-10 bg-purple-50 rounded-lg flex items-center justify-center text-purple-600 group-hover:bg-purple-600 group-hover:text-white transition-colors mb-4">
                        <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"></path></svg>
                    </div>
                    <h4 class="font-bold text-gray-800 text-sm">Segmentasi</h4>
                    <p class="text-xs text-gray-500 mt-1">K-Means Cluster</p>
                </a>
                <a href="{{ route('forecast.index') }}" class="bg-white p-4 rounded-2xl border border-gray-100 hover:border-blue-500 transition-all shadow-sm group">
                    <div class="w-10 h-10 bg-green-50 rounded-lg flex items-center justify-center text-green-600 group-hover:bg-green-600 group-hover:text-white transition-colors mb-4">
                        <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 12l3-3 3 3 4-4M8 21l4-4 4 4M3 4h18M4 4h16v12a1 1 0 01-1 1H5a1 1 0 01-1-1V4z"></path></svg>
                    </div>
                    <h4 class="font-bold text-gray-800 text-sm">Prediksi Stok</h4>
                    <p class="text-xs text-gray-500 mt-1">XGBoost Regressor</p>
                </a>
            </div>

            <!-- Promo Evidence -->
            <div class="bg-indigo-900 rounded-2xl p-6 text-white shadow-lg overflow-hidden relative">
                <div class="relative z-10">
                    <h3 class="text-lg font-bold">Bukti Empiris: Promo Tanggal Kembar</h3>
                    <p class="text-sm text-indigo-200 mt-2">Audit data menunjukkan rata-rata harian melonjak drastis saat event promo (1.1, 2.2, dst).</p>
                    <div class="grid grid-cols-2 gap-4 mt-6">
                        <div class="bg-white/10 rounded-xl p-4">
                            <p class="text-xs text-indigo-300 uppercase font-bold">Hari Normal</p>
                            <p class="text-xl font-bold tabular-nums">{{ $data['promo']['regular_qty'] ?? 0 }} <span class="text-xs font-normal">unit/hari</span></p>
                        </div>
                        <div class="bg-white/10 rounded-xl p-4 border border-indigo-400/30">
                            <p class="text-xs text-indigo-300 uppercase font-bold text-yellow-400">Tanggal Kembar</p>
                            <p class="text-xl font-bold text-yellow-400 tabular-nums">{{ $data['promo']['double_qty'] ?? 0 }} <span class="text-xs font-normal">unit/hari</span></p>
                        </div>
                    </div>
                </div>
                <svg class="absolute right-0 bottom-0 w-32 h-32 text-white/5 -mb-8 -mr-8" fill="currentColor" viewBox="0 0 24 24"><path d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6"></path></svg>
            </div>
        </div>

        <!-- Simulation History -->
        <div class="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
            <div class="p-6 border-b border-gray-100 flex items-center justify-between">
                <h3 class="text-lg font-bold text-gray-800">Riwayat Simulasi Terbaru</h3>
                <span class="text-xs text-gray-400">SQLite Database</span>
            </div>
            <!-- Filter Capsule Bar -->
            <div class="px-6 py-3 bg-slate-50/50 border-b border-gray-100 flex items-center space-x-2 no-print overflow-x-auto">
                <span class="text-xs font-medium text-slate-500 mr-2">Filter:</span>
                <button onclick="filterSimulation('all')" id="filter-all" class="px-3 py-1 rounded-full text-xs font-medium bg-slate-900 text-white transition">Semua</button>
                <button onclick="filterSimulation('rf')" id="filter-rf" class="px-3 py-1 rounded-full text-xs font-medium bg-slate-100 text-slate-600 hover:bg-slate-200 transition">Risiko Batal</button>
                <button onclick="filterSimulation('kmeans')" id="filter-kmeans" class="px-3 py-1 rounded-full text-xs font-medium bg-slate-100 text-slate-600 hover:bg-slate-200 transition">Segmentasi</button>
                <button onclick="filterSimulation('forecast')" id="filter-forecast" class="px-3 py-1 rounded-full text-xs font-medium bg-slate-100 text-slate-600 hover:bg-slate-200 transition">Prediksi Stok</button>
            </div>
            <div class="overflow-x-auto">
                <table class="w-full text-left">
                    <thead>
                        <tr class="bg-gray-50 text-xs font-bold text-gray-500 uppercase tracking-wider">
                            <th class="px-6 py-4">Modul</th>
                            <th class="px-6 py-4">Judul Simulasi</th>
                            <th class="px-6 py-4">Hasil</th>
                            <th class="px-6 py-4">Waktu</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-gray-100">
                        @forelse($recentSimulations as $sim)
                        <tr class="text-sm hover:bg-gray-50 transition-colors simulation-row" data-module="{{ strtolower($sim->module) }}">
                            <td class="px-6 py-4">
                                <span class="px-2 py-1 rounded text-[10px] font-bold uppercase {{ $sim->module == 'rf' ? 'bg-blue-100 text-blue-700' : ($sim->module == 'kmeans' ? 'bg-purple-100 text-purple-700' : 'bg-green-100 text-green-700') }}">
                                    {{ $sim->module }}
                                </span>
                            </td>
                            <td class="px-6 py-4 font-medium text-gray-700">{{ $sim->title }}</td>
                            <td class="px-6 py-4 text-gray-500 tabular-nums">
                                @php
                                    $res = is_string($sim->result) ? json_decode($sim->result, true) : $sim->result;
                                    if (!is_array($res)) $res = [];
                                @endphp
                                @if($sim->module == 'rf')
                                    Prob. Batal: {{ number_format(($res['probability'] ?? 0) * 100, 1) }}% ({{ $res['label'] ?? '-' }})
                                @elseif($sim->module == 'kmeans')
                                    Klaster {{ $res['cluster'] ?? '-' }}: {{ $res['profile']['name'] ?? ($res['profile']['label'] ?? '-') }}
                                @elseif($sim->module == 'forecast')
                                    Target Restok: {{ number_format($res['total_restock'] ?? 0, 1, ',', '.') }} unit
                                @else
                                    {{ Str::limit(is_string($sim->result) ? $sim->result : json_encode($sim->result), 30) }}
                                @endif
                            </td>
                            <td class="px-6 py-4 text-xs text-gray-400 tabular-nums">{{ $sim->created_at->diffForHumans() }}</td>
                        </tr>
                        @empty
                        <tr>
                            <td colspan="4" class="px-6 py-10 text-center text-gray-400 italic">Belum ada riwayat simulasi.</td>
                        </tr>
                        @endforelse
                        <tr id="empty-filter-row" class="hidden">
                            <td colspan="4" class="px-6 py-10 text-center text-gray-400 italic">Tidak ada riwayat untuk modul ini.</td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
@endsection

@section('scripts')
<script>
    function filterSimulation(module) {
        const filters = ['all', 'rf', 'kmeans', 'forecast'];
        filters.forEach(f => {
            const btn = document.getElementById('filter-' + f);
            if (btn) {
                if (f === module) {
                    btn.className = 'px-3 py-1 rounded-full text-xs font-medium bg-slate-900 text-white transition';
                } else {
                    btn.className = 'px-3 py-1 rounded-full text-xs font-medium bg-slate-100 text-slate-600 hover:bg-slate-200 transition';
                }
            }
        });

        const rows = document.querySelectorAll('.simulation-row');
        let visibleCount = 0;
        rows.forEach(row => {
            const rowModule = row.getAttribute('data-module');
            if (module === 'all' || rowModule === module) {
                row.style.display = '';
                visibleCount++;
            } else {
                row.style.display = 'none';
            }
        });

        const emptyRow = document.getElementById('empty-filter-row');
        if (emptyRow) {
            if (visibleCount === 0) {
                emptyRow.classList.remove('hidden');
            } else {
                emptyRow.classList.add('hidden');
            }
        }
    }

    const monthlyData = {
        months: @json($data['monthly']['months'] ?? []),
        orders: @json($data['monthly']['orders'] ?? []),
        qty: @json($data['monthly']['qty'] ?? []),
        rev_jt: @json($data['monthly']['rev_jt'] ?? [])
    };
    const top8Data = {
        labels: @json($data['top8']['labels'] ?? []),
        values: @json($data['top8']['values'] ?? [])
    };

    let trendChart;
    const ctxTrend = document.getElementById('trendChart').getContext('2d');
    const ctxCat = document.getElementById('categoryChart').getContext('2d');

    function initTrendChart() {
        trendChart = new Chart(ctxTrend, {
            type: 'line',
            data: {
                labels: monthlyData.months,
                datasets: [{
                    label: 'Unit Terjual',
                    data: monthlyData.qty,
                    borderColor: '#2563EB',
                    backgroundColor: 'rgba(37, 99, 235, 0.1)',
                    fill: true,
                    tension: 0.4,
                    borderWidth: 3,
                    pointRadius: 4,
                    pointBackgroundColor: '#fff',
                    pointBorderColor: '#2563EB',
                    pointBorderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: {
                    y: { grid: { borderDash: [5, 5] } },
                    x: { grid: { display: false } }
                }
            }
        });
    }

    function updateTrend(type) {
        const btnQty = document.getElementById('btn-qty');
        const btnRev = document.getElementById('btn-rev');

        if (type === 'qty') {
            trendChart.data.datasets[0].label = 'Unit Terjual';
            trendChart.data.datasets[0].data = monthlyData.qty;
            trendChart.data.datasets[0].borderColor = '#2563EB';
            trendChart.data.datasets[0].backgroundColor = 'rgba(37, 99, 235, 0.1)';
            btnQty.className = 'px-3 py-1 text-xs font-medium rounded-md bg-white shadow-sm text-gray-800';
            btnRev.className = 'px-3 py-1 text-xs font-medium rounded-md text-gray-500 hover:text-gray-800';
        } else {
            trendChart.data.datasets[0].label = 'Omzet (Juta Rp)';
            trendChart.data.datasets[0].data = monthlyData.rev_jt;
            trendChart.data.datasets[0].borderColor = '#059669';
            trendChart.data.datasets[0].backgroundColor = 'rgba(5, 150, 105, 0.1)';
            btnQty.className = 'px-3 py-1 text-xs font-medium rounded-md text-gray-500 hover:text-gray-800';
            btnRev.className = 'px-3 py-1 text-xs font-medium rounded-md bg-white shadow-sm text-gray-800';
        }
        trendChart.update();
    }

    new Chart(ctxCat, {
        type: 'doughnut',
        data: {
            labels: top8Data.labels,
            datasets: [{
                data: top8Data.values,
                backgroundColor: [
                    '#2563EB', '#7C3AED', '#DB2777', '#EA580C', 
                    '#CA8A04', '#16A34A', '#0891B2', '#4B5563'
                ],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'bottom', labels: { boxWidth: 12, padding: 15, font: { size: 10 } } }
            },
            cutout: '70%'
        }
    });

    initTrendChart();
</script>
@endsection
